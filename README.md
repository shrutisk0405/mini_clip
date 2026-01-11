# mini_clip 📘 — AI Stylist (CLIP-Based Palette Matching System)

A modular, explainable, zero-shot system that recommends outfit images based on a user's personal color palette (e.g., Warm Autumn, Cool Winter). The pipeline separates reasoning (LLM) from vision (CLIP) and applies explicit matcher logic to enforce stylist rules.

---

## Table of contents

- [Project Goal](#project-goal)
- [High-Level Architecture](#high-level-architecture)
- [Folder Structure](#folder-structure)
- [PaletteReasoner (LLM abstraction)](#palettereasoner-llm-abstraction)
  - [Interface contract](#interface-contract)
  - [Mock implementation](#mock-implementation)
- [CLIP usage](#clip-usage)
  - [Text encoding (colors & concepts)](#text-encoding-colors--concepts)
  - [Image encoding (outfits)](#image-encoding-outfits)
- [Matcher logic](#matcher-logic)
  - [Per-color similarity](#per-color-similarity)
  - [Acceptance rule](#acceptance-rule)
- [Debug & explainability](#debug--explainability)
- [Critical observation](#critical-observation)
- [Conceptual boundary](#conceptual-boundary)
- [Current status & next steps](#current-status--next-steps)

---

## Project Goal

Recommend outfits to a user based on personal color palette analysis using:

- LLM reasoning (Gemini, later) to decide suitable colors.
- CLIP to decide what outfits are visually compatible with those colors.
- A logical matching layer to enforce stylist rules.

Design principles: modular, pluggable (LLM-independent), explainable, and zero-shot (no model training required).

---

## High-Level Architecture

User input  
↓  
PaletteReasoner (LLM / Mock)  
↓  
Accepted / Rejected colors (text)  
↓  
CLIP text encoder → Color embeddings  
↓  
CLIP image encoder → Outfit embeddings  
↓  
Matcher logic (similarity + thresholds)  
↓  
Final list of outfit image filenames

Key principle: Gemini decides suitability. CLIP decides visual similarity. The system enforces logic.

---

## Folder Structure (as implemented)

```text
mini_clip/
│
├── clip_core/
│   ├── model.py           # Loads CLIP model + processor
│   ├── text_encoder.py    # Text → CLIP embeddings
│   ├── image_encoder.py   # Image → CLIP embeddings
│   ├── matcher.py         # Similarity & filtering logic
│   └── __init__.py
│
├── reasoning/
│   ├── base.py            # PaletteReasoner interface
│   ├── mock_reasoner.py   # Mock Gemini output
│   ├── gemini_reasoner.py # (Stub for future real Gemini)
│   └── __init__.py
│
├── experiments/
│   └── palette_demo.py    # End-to-end pipeline runner
│
├── images/                # Outfit images (filenames = IDs)
├── venv/
└── requirements.txt
```

---

## PaletteReasoner (LLM Abstraction Layer)

Purpose: separate reasoning from vision so CLIP never depends directly on a specific LLM.

### Interface (reasoning/base.py)

The reasoner must implement an `analyze_user` method that returns a dict with the following contract:

```python
{
  "palette_type": "Warm Autumn",
  "accepted_colors": ["olive green", "rust orange", "mustard yellow"],
  "rejected_colors": ["cool grey", "icy blue"]
}
```

This output is used downstream as the ground-truth color set for matching.

### Mock implementation (reasoning/mock_reasoner.py)

Used for initial development and testing:

```python
class MockPaletteReasoner(PaletteReasoner):
    def analyze_user(self, user_input: dict) -> dict:
        return {
            "palette_type": "Warm Autumn",
            "accepted_colors": [
                "olive green",
                "rust orange",
                "mustard yellow"
            ],
            "rejected_colors": [
                "cool grey",
                "icy blue"
            ]
        }
```

The mock allows validating the CLIP pipeline before integrating a real LLM (e.g., Gemini).

---

## CLIP usage (Core technical design)

### Text encoding (colors & concepts)

- The CLIP text encoder converts natural-language prompts into 512-D vectors.
- Multiple prompts per color (e.g., "a solid olive green outfit", "a fashion outfit dominated by olive green") are encoded and averaged for robustness.
- Result: semantic color embeddings (not RGB).

### Image encoding (outfits)

- Each image is encoded once via the CLIP image encoder.
- Output: normalized 512-D vector representing global visual semantics of the outfit.
- Important: CLIP captures semantics and co-occurrence, not literal pixel-level hue.

---

## Matcher logic (What the system actually does)

### Per-color similarity

For each image, compute:
- similarity(image_embedding, color_embedding)

This answers: "How similar is this image to outfits typically described with this color?"

### Hard acceptance rule (current version)

An image is considered acceptable if:

max_similarity(image, accepted_color_embeddings) ≥ COLOR_MATCH_THRESHOLD

- COLOR_MATCH_THRESHOLD chosen empirically (~0.23).
- Filenames are used as outfit identifiers.
- Output is a filtered list (not ranked).

Example output:
```text
gt1.jpg | matched_color: olive green | similarity: 0.298
rt1.jpeg | matched_color: rust orange | similarity: 0.277
```

---

## Debug & explainability layer

To make CLIP behavior understandable, the pipeline includes:
- Per-color similarity breakdown per image.
- Best-matched color per image.
- Optional debug prints for top images.

This explainability helps reveal why certain images were selected and aids tuning.

---

## Critical observation (very important)

❗ CLIP DOES NOT PERFORM LITERAL COLOR DETECTION

Observed behavior:
- Black pants, red tops, and neutral outfits were sometimes matched to labels like "olive green", "rust orange", or "mustard yellow".
- This is expected because CLIP learns from image–text pairs on the internet and captures styling context, co-occurrence, and semantic clusters — not pixel hue.

CLIP answers: "Does this image belong to the visual cluster of olive-green outfits?"  
It does not answer: "Is this image literally olive green?"

---

## Conceptual boundary discovered

| Task                      | Tool                |
|---------------------------|---------------------|
| Palette reasoning         | Gemini / LLM        |
| Semantic outfit compatibility | CLIP            |
| Literal color presence    | ❌ NOT CLIP (classical CV) |

This was an intentional design decision, not a bug. Literal color detection (dominant hue, segmentation) is a separate CV task.

---

## Current system behavior (before real Gemini)

What the system correctly does:
- Enforces Gemini-approved palette constraints (via the reasoner abstraction).
- Uses CLIP for semantic matching.
- Outputs explainable, justified results.
- Works zero-shot, with no additional training.

What it intentionally does not do yet:
- Literal color extraction (dominant hue).
- Object-level segmentation.
- Pixel-level verification.

---

## Status at pause point

- ✅ Architecture validated
- ✅ CLIP pipeline stable
- ✅ LLM abstraction complete
- ✅ Explainability added
- 🟡 Literal color detection deferred
- ⏸ Gemini integration paused

---

## Planned extensions (possible next work)

- Add dominant color detection (classical CV)
- Redefine or add ranking to "acceptable outfit" logic
- Integrate a real LLM (Gemini)
- Convert output to UI-ready JSON
- Add occasion/style constraints
- Add diagrams and richer documentation for collaborators

---

## Final takeaway

This system deliberately asks: "Does this outfit belong to a green-compatible style space?" rather than "Is this outfit literally green?" — that distinction is the foundation of the project's design and explains observed CLIP behavior.

---
