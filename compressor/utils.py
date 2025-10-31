import torch
from torchvision import transforms
from PIL import Image
import io
from .model import ConvAutoencoder

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Load model
model = ConvAutoencoder().to(device)
try:
    model.load_state_dict(torch.load('compressor/autoencoder_weights.pth', map_location=device))
except FileNotFoundError:
    print("model weights not found, skipping load for now")
model.eval()

def compress_image(uploaded_file):
    image = Image.open(uploaded_file).convert('RGB')
    transform = transforms.Compose([
        transforms.Resize((128, 128)),
        transforms.ToTensor(),
    ])
    input_tensor = transform(image).unsqueeze(0).to(device)

    with torch.no_grad():
        reconstructed = model(input_tensor)

    # Convert back to image
    recon_image = reconstructed.squeeze().permute(1, 2, 0).cpu().numpy()
    recon_image = (recon_image * 255).astype('uint8')
    recon_pil = Image.fromarray(recon_image)

    # Save to memory
    output_buffer = io.BytesIO()
    recon_pil.save(output_buffer, format='JPEG')
    output_buffer.seek(0)

    return output_buffer
