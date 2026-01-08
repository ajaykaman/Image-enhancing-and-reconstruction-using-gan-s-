# Install dependencies first (run in terminal or Colab)
# !pip install torch torchvision pillow numpy dnnlib legacy
import sys
sys.path.append(r"C:\Users\Ajay Kamani\Desktop\MAJOR PROJECT\stylegan2-ada-pytorch")
import torch
import numpy as np
from PIL import Image
import os
import dnnlib
import legacy

# Load pre-trained StyleGAN2 model (FFHQ for faces, you can replace with another)
network_pkl = "https://nvlabs-fi-cdn.nvidia.com/stylegan2-ada-pytorch/pretrained/ffhq.pkl"

print("Loading networks from %s..." % network_pkl)
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

with dnnlib.util.open_url(network_pkl) as f:
    G = legacy.load_network_pkl(f)['G_ema'].to(device)  # type: ignore

# Function to generate a random latent vector similar to input
def generate_similar_image(input_image_path, truncation_psi=0.7):
    # Step 1: Load and preprocess input image (not strictly needed for random generation)
    img = Image.open(input_image_path).convert('RGB')
    img = img.resize((1024, 1024))  # StyleGAN2 default size

    # Step 2: Generate a random latent vector
    z = torch.from_numpy(np.random.randn(1, G.z_dim)).to(device)

    # Step 3: Generate fake image
    img_tensor = G(z, None, truncation_psi=truncation_psi, noise_mode='const')

    # Step 4: Convert to PIL image
    img_np = (img_tensor.clamp(-1, 1) + 1) * (255 / 2)
    img_np = img_np.permute(0, 2, 3, 1).cpu().numpy().astype(np.uint8)[0]
    fake_img = Image.fromarray(img_np)

    return fake_img

# Example usage
input_path = r"C:\Users\Ajay Kamani\Desktop\MAJOR PROJECT\Real-ESRGAN\assets\input\output.png"  # Input image
output_folder = r"C:\Users\Ajay Kamani\Desktop\MAJOR PROJECT\Real-ESRGAN\assets\output"
os.makedirs(output_folder, exist_ok=True)  # Create output folder if not exists

output_path = os.path.join(output_folder, "generated_fake.png")

fake_image = generate_similar_image(input_path)
fake_image.save(output_path)
print(f"✅ Generated image saved at: {output_path}")
