from django.db import models

# compressor/model.py
import torch
import torch.nn as nn
from django.contrib.auth.models import User

class ConvAutoencoder(nn.Module):
    def __init__(self, latent_dim=256):
        super().__init__()

        # Encoder: downsample + increase channels
        self.encoder = nn.Sequential(
            # in: 3 x 256 x 256
            nn.Conv2d(3, 32, kernel_size=4, stride=2, padding=1),  # 32 x 128 x 128
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 64, kernel_size=4, stride=2, padding=1),  # 64 x 64 x 64
            nn.ReLU(inplace=True),
            nn.Conv2d(64, 128, kernel_size=4, stride=2, padding=1), # 128 x 32 x 32
            nn.ReLU(inplace=True),
            nn.Conv2d(128, 256, kernel_size=4, stride=2, padding=1),# 256 x 16 x 16
            nn.ReLU(inplace=True),
            nn.Flatten(),                                           # 256*16*16
            nn.Linear(256*16*16, latent_dim),
            nn.ReLU(inplace=True),
        )

        # Decoder: map latent back to image
        self.decoder_fc = nn.Sequential(
            nn.Linear(latent_dim, 256*16*16),
            nn.ReLU(inplace=True),
        )

        self.decoder_conv = nn.Sequential(
            # reshape to 256 x 16 x 16
            nn.ConvTranspose2d(256, 128, kernel_size=4, stride=2, padding=1), # 128 x 32 x 32
            nn.ReLU(inplace=True),
            nn.ConvTranspose2d(128, 64, kernel_size=4, stride=2, padding=1),  # 64 x 64 x 64
            nn.ReLU(inplace=True),
            nn.ConvTranspose2d(64, 32, kernel_size=4, stride=2, padding=1),   # 32 x 128 x 128
            nn.ReLU(inplace=True),
            nn.ConvTranspose2d(32, 3, kernel_size=4, stride=2, padding=1),    # 3 x 256 x 256
            nn.Sigmoid()  # output in [0,1]
        )

    def encode(self, x):
        return self.encoder(x)

    def decode(self, z):
        x = self.decoder_fc(z)
        x = x.view(-1, 256, 16, 16)
        x = self.decoder_conv(x)
        return x

    def forward(self, x):
        z = self.encode(x)
        out = self.decode(z)
        return out
    
class FileMetadata(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    original_filename = models.CharField(max_length=255)
    compressed_filename = models.CharField(max_length=255)
    original_size = models.FloatField()
    compressed_size = models.FloatField()
    compression_ratio = models.FloatField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.original_filename} ({self.user.username})"


class CompressionResult(models.Model):
    file = models.ForeignKey(FileMetadata, on_delete=models.CASCADE)
    psnr = models.FloatField(null=True, blank=True)
    ssim = models.FloatField(null=True, blank=True)
    mse = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Results for {self.file.original_filename}"