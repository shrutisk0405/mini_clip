# 🛠️ mini_clip — Local Setup & Usage Guide

This document explains **how to set up, run, and use `mini_clip` on your own machine** and how to plug it into the **AIStylist** project.

It is written so that **someone seeing the repo for the first time** can follow it end-to-end.

---

## 1️⃣ Prerequisites

### System Requirements
- Python **3.10+** (3.11 recommended)
- Git
- Stable internet connection (first run downloads CLIP weights)

### Hardware (Optional but Recommended)
- GPU with CUDA support (NVIDIA)
- CPU-only also works (slower)

---

## 2️⃣ Clone the Repository

```bash
git clone <your-repo-url>
cd mini_clip
```

Expected structure:

```
mini_clip/
├── clip_core/
├── reasoning/
├── experiments/
├── images/
└── venv/ (optional)
```

## 3️⃣ Create & Activate Virtual Environment (Recommended)

Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

You should now see (venv) in your terminal.

## 4️⃣ Install Dependencies

```bash
pip install --upgrade pip
pip install torch torchvision transformers pillow numpy
```

Optional (Performance Improvement)

```bash
pip install huggingface_hub[hf_xet]
```

This speeds up large model downloads on Windows.

## 5️⃣ Verify CLIP Installation

The first run will automatically download the CLIP model:

```py
from transformers import CLIPModel, CLIPProcessor

model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
```

✔ If no error occurs, CLIP is installed correctly.

## 6️⃣ Project Configuration

Image Directory

Place outfit images inside:

`mini_clip/images/`

Example:

```
images/
├── outfit1.jpg
├── outfit2.png
├── dress_red.jpeg
```

These filenames will be used as outfit identifiers.

## 7️⃣ Understanding the Current Reasoning Setup

At present, mini_clip uses a mock Gemini reasoner.

File:

`reasoning/mock_reasoner.py`

Example output:

```json
{
  "palette_type": "Warm Autumn",
  "accepted_colors": ["olive green", "rust orange", "mustard yellow"],
  "rejected_colors": ["cool grey", "icy blue"]
}
```

👉 This simulates what Gemini will later provide.

No Gemini API key is required for now.

## 8️⃣ Running the Demo Pipeline

The main demo script is:

`experiments/palette_demo.py`

Run it using module mode (important for imports):

```bash
python -m experiments.palette_demo
```

## 9️⃣ What Happens When You Run It

The script performs the following steps:

- Loads CLIP (text + image encoders)
- Calls MockPaletteReasoner
- Generates text prompts for accepted colors
- Encodes colors using CLIP text encoder
- Encodes all images using CLIP image encoder
- Computes semantic similarity
- Filters images using thresholds
- Prints final acceptable outfit images

Example output:

```
gt1.jpg | matched_color: mustard yellow | similarity: 0.298
rt1.jpeg | matched_color: rust orange | similarity: 0.277
```

🔍 Important Conceptual Note (Read This)

CLIP performs semantic similarity, not pixel-level color detection.

This means:

- Neutral or dark outfits may still match warm palettes

Results reflect styling compatibility, not literal color presence

This behavior is expected.

## 🔌 Using mini_clip Inside AIStylist

Recommended Flow

- AIStylist runs Gemini analysis
- Gemini result is saved (JSON / DB)
- mini_clip is called with:
  - stored palette result
  - outfit image directory
- mini_clip returns filtered / ranked images
- AIStylist presents results

mini_clip should never call Gemini directly in production.

## 10️⃣ Common Issues & Fixes

❌ ModuleNotFoundError: clip_core

✅ Always run scripts as a module:

```bash
python -m experiments.palette_demo
```

❌ HuggingFace 403 / download errors

Check internet connection

Retry (downloads are resumable)

Optional: install hf_xet for stability

❌ Slow performance

CPU-only is expected to be slower

Batch encoding and caching will be added later

## 11️⃣ What You Do NOT Need to Do

❌ Do not train any model

❌ Do not label data

❌ Do not modify CLIP internals

❌ Do not merge Gemini + CLIP logic

The architecture is already correct.

## 12️⃣ Next Steps (Optional, Later)

- Replace MockPaletteReasoner with GeminiPaletteReasoner
- Persist palette outputs to disk
- Improve prompt specificity
- Add optional literal color detection
- Add API wrapper for AIStylist

✅ Setup Complete

If:

- the demo runs
- images are processed
- outputs are printed

Then your local setup is complete and correct.

Final Reminder

mini_clip is a visual grounding engine.
It does not decide style rules — it enforces them.

You are now ready to integrate it into AIStylist.
