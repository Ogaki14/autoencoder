from django.urls import path
from . import views

urlpatterns = [
    path('api/compress/', views.api_compress_image, name='api_compress_image'),
]
