# compressor/train.py
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
from tqdm import tqdm
import os

from compressor.model import ConvAutoencoder

# === SETTINGS ===
EPOCHS = 10
BATCH_SIZE = 16
LEARNING_RATE = 1e-4
LATENT_DIM = 512
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# === DATASET ===p[;]
transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
])

# You can use any folder with images for this
# Example: "dataset/images" (put some .jpg or .png files inside)
dataset_path = "dataset/images"
if not os.path.exists(dataset_path):
    os.makedirs(dataset_path)
    print(f" Put some images in {dataset_path} before training!")

dataset = datasets.CIFAR10(root="dataset", download=True, transform=transform)
loader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

# === MODEL, LOSS, OPTIMIZER ===
model = ConvAutoencoder(latent_dim=LATENT_DIM).to(DEVICE)
criterion = nn.MSELoss()
optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)

# === TRAINING LOOP ===
for epoch in range(EPOCHS):
    model.train()
    total_loss = 0
    for imgs, _ in tqdm(loader, desc=f"Epoch {epoch+1}/{EPOCHS}"):
        imgs = imgs.to(DEVICE)
        outputs = model(imgs)
        loss = criterion(outputs, imgs)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    print(f"Epoch [{epoch+1}/{EPOCHS}], Loss: {total_loss/len(loader):.6f}")

# === SAVE MODEL ===
os.makedirs("compressor/saved_models", exist_ok=True)
torch.save(model.state_dict(), "compressor/saved_models/autoencoder.pth")
print("Model saved to compressor/saved_models/autoencoder.pth")
