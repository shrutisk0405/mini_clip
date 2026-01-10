import clip
import torch
import numpy as np
from PIL import Image
import os

# Load model
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)

def image_embedding(path):
    image = preprocess(Image.open(path)).unsqueeze(0).to(device)
    with torch.no_grad():
        emb = model.encode_image(image)
    return emb / emb.norm(dim=-1, keepdim=True)

def text_embedding(text):
    text = clip.tokenize([text]).to(device)
    with torch.no_grad():
        emb = model.encode_text(text)
    return emb / emb.norm(dim=-1, keepdim=True)

# User input
query = input("Describe outfit: ")

text_vec = text_embedding(query)

results = []

for img in os.listdir("images"):
    img_path = f"images/{img}"
    img_vec = image_embedding(img_path)
    score = (text_vec @ img_vec.T).item()
    results.append((img, score))

results.sort(key=lambda x: x[1], reverse=True)

print("\nBest matches:")
for img, score in results:
    print(f"{img} → {score:.3f}")
