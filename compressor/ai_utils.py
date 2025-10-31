# compressor/ai_utils.py
import torch
from torchvision import transforms
from PIL import Image
from io import BytesIO
from .model import ConvAutoencoder
import os

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
MODEL_PATH = os.path.join("compressor", "saved_models", "autoencoder.pth")

print(f"[Autoencoder] Using device: {DEVICE}")
print(f"[Autoencoder] Looking for model at: {MODEL_PATH}")

model = ConvAutoencoder(latent_dim=512).to(DEVICE)

if os.path.exists(MODEL_PATH):
    model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
    model.eval()
    print("[Autoencoder] Model loaded successfully ")
else:
    print("[Autoencoder] Model file not found ")

transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
])

def compress_with_autoencoder(uploaded_image):
    try:
        image = Image.open(uploaded_image).convert("RGB")
        tensor = transform(image).unsqueeze(0).to(DEVICE)

        with torch.no_grad():
            compressed = model(tensor)

        compressed = compressed.squeeze(0).cpu().clamp(0, 1)
        compressed_img = transforms.ToPILImage()(compressed)

        buffer = BytesIO()
        compressed_img.save(buffer, format="JPEG", quality=90)
        buffer.seek(0)

        print(" Compression complete ")

        return buffer
    except Exception as e:
        print(f"Error during compression: {e}")
        return None
