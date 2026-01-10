import torch
from .model import model, processor, DEVICE
from .prompt_gen import generate_color_prompts

@torch.no_grad()
def encode_color(color: str):
    prompts = generate_color_prompts(color)

    inputs = processor(
        text=prompts,
        return_tensors="pt",
        padding=True
    ).to(DEVICE)

    text_features = model.get_text_features(**inputs)

    text_features = text_features / text_features.norm(dim=-1, keepdim=True)

    color_embedding = text_features.mean(dim=0)
    color_embedding = color_embedding / color_embedding.norm()

    return color_embedding.cpu()

@torch.no_grad()
def encode_text_concept(prompt: str):
    inputs = processor(
        text=[prompt],
        return_tensors="pt",
        padding=True
    ).to(DEVICE)

    features = model.get_text_features(**inputs)
    features = features / features.norm(dim=-1, keepdim=True)

    return features[0].cpu()

