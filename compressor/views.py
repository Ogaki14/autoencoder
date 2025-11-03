import os
import time
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.models import User
from .ai_utils import compress_with_autoencoder
from .model import FileMetadata, CompressionResult


@api_view(['POST'])
def signup(request):
    username = request.data.get('username')
    password = request.data.get('password')
    if not username or not password:
        return Response({'error': 'Username and password required'}, status=400)
    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already exists'}, status=400)
    User.objects.create_user(username=username, password=password)
    return Response({'message': 'User created successfully'}, status=201)


@api_view(['POST'])
def api_compress_image(request):
    if 'image' not in request.FILES:
        return JsonResponse({"error": "No image uploaded"}, status=400)

    uploaded_image = request.FILES['image']
    fs = FileSystemStorage(location=settings.MEDIA_ROOT, base_url=settings.MEDIA_URL)

    # Save original
    original_filename = fs.save(uploaded_image.name, uploaded_image)
    original_path = os.path.join(settings.MEDIA_ROOT, original_filename)

    start_time = time.time()
    output_buffer = compress_with_autoencoder(uploaded_image)
    compression_time = time.time() - start_time

    if output_buffer is None:
        return JsonResponse({"error": "Compression failed (model issue)."}, status=500)

    # Save compressed
    compressed_filename = f"compressed_{uploaded_image.name}"
    compressed_path = fs.save(compressed_filename, output_buffer)
    compressed_full_path = os.path.join(settings.MEDIA_ROOT, compressed_path)

    # Calculate metrics
    original_size = os.path.getsize(original_path)
    compressed_size = os.path.getsize(compressed_full_path)
    compression_ratio = original_size / compressed_size if compressed_size > 0 else 0
    size_reduction = original_size - compressed_size
    savings_percentage = (1 - (compressed_size / original_size)) * 100 if original_size > 0 else 0

    # Store in DB
    file_record = FileMetadata.objects.create(
        user=None,
        original_filename=original_filename,
        compressed_filename=compressed_filename,
        original_size=original_size,
        compressed_size=compressed_size,
        compression_ratio=compression_ratio,
    )

    CompressionResult.objects.create(file=file_record, mse=None, psnr=None, ssim=None)

    # Convert to human readable
    def human_readable(size_bytes):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} TB"

    return JsonResponse({
        "original_image": fs.url(original_filename),
        "compressed_image": fs.url(compressed_filename),
        "original_size": human_readable(original_size),
        "compressed_size": human_readable(compressed_size),
        "size_reduction": human_readable(size_reduction),
        "compression_ratio": f"{compression_ratio:.2f}:1",
        "savings_percentage": f"{savings_percentage:.2f}%",
        "compression_time": f"{compression_time:.2f} s",
    })


@login_required(login_url='/accounts/login/')
def home(request):
    context = {
        'original_image_url': None,
        'compressed_image_url': None,
        'original_size': '--',
        'compressed_size': '--',
        'compression_ratio': '--',
        'compression_time': '--',
        'compressed_filename': None,
    }

    if request.method == 'POST' and 'image' in request.FILES:
        uploaded_image = request.FILES['image']
        fs = FileSystemStorage(location=settings.MEDIA_ROOT, base_url=settings.MEDIA_URL)
        original_filename = fs.save(uploaded_image.name, uploaded_image)
        original_image_url = fs.url(original_filename)
        original_path = os.path.join(settings.MEDIA_ROOT, original_filename)
        original_size = os.path.getsize(original_path)

        start_time = time.time()
        output_buffer = compress_with_autoencoder(uploaded_image)
        elapsed_time = time.time() - start_time

        if output_buffer is None:
            context['error'] = "Compression failed (model issue)."
            return render(request, 'compressor/home.html', context)

        compressed_filename = f"compressed_{uploaded_image.name}"
        compressed_path = fs.save(compressed_filename, output_buffer)
        compressed_image_url = fs.url(compressed_path)
        compressed_full_path = os.path.join(settings.MEDIA_ROOT, compressed_path)
        compressed_size = os.path.getsize(compressed_full_path)
        compression_ratio = original_size / compressed_size if compressed_size > 0 else 0

        file_record = FileMetadata.objects.create(
            user=request.user,
            original_filename=uploaded_image.name,
            compressed_filename=compressed_filename,
            original_size=original_size,
            compressed_size=compressed_size,
            compression_ratio=compression_ratio,
        )

        CompressionResult.objects.create(file=file_record, mse=None, psnr=None, ssim=None)

        def human_readable(size_bytes):
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size_bytes < 1024:
                    return f"{size_bytes:.2f} {unit}"
                size_bytes /= 1024
            return f"{size_bytes:.2f} TB"

        context.update({
            'original_image_url': original_image_url,
            'compressed_image_url': compressed_image_url,
            'original_size': human_readable(original_size),
            'compressed_size': human_readable(compressed_size),
            'compression_ratio': f"{compression_ratio:.2f}:1",
            'compression_time': f"{elapsed_time:.2f} s",
            'compressed_filename': compressed_filename,
        })

    return render(request, 'compressor/home.html', context)
