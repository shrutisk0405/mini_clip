import torch
from PIL import Image
from .model import model, processor, DEVICE

@torch.no_grad()
def encode_image(image_path: str):
    image = Image.open(image_path).convert("RGB")

    inputs = processor(
        images=image,
        return_tensors="pt"
    ).to(DEVICE)

    image_features = model.get_image_features(**inputs)

    image_features = image_features / image_features.norm(dim=-1, keepdim=True)

    return image_features[0].cpu()
