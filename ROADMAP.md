# mini_clip → AIStylist Integration Roadmap

## Overview

This document explains how to use the `mini_clip` module inside the main `AIStylist` project. It maps the flow from Gemini (reasoning) outputs into the visual grounding performed by `mini_clip` (CLIP-based perception), lists what is already implemented, and provides a prioritized TODO list for completing integration.

> Short summary: Gemini decides *what* should suit the user; `mini_clip` verifies *whether real outfit images* visually align with Gemini's decisions.

---

## High-level system architecture

AIStylist (Orchestrator)
- User input (photo, preferences, context)
- Gemini (reasoning layer)
- Palette storage (JSON/DB)
- mini_clip (visual grounding layer)
- Final recommendations (UI / API)

mini_clip internals (important files)
- `reasoning/base.py` — PaletteReasoner interface
- `reasoning/mock_reasoner.py` — Gemini stand-in used for development
- `clip_core/prompt_gen.py` — prompt generation from Gemini colors
- `clip_core/text_encoder.py` — CLIP text encoder
- `clip_core/image_encoder.py` — CLIP image encoder
- `clip_core/matcher.py` — similarity + filtering logic
- `experiments/palette_demo.py` — example orchestration / demo

---

## What mini_clip is responsible for

- Encoding Gemini concepts (colors, style keywords) into CLIP text embeddings
- Encoding outfit images into CLIP image embeddings
- Computing semantic similarity (text ↔ image)
- Filtering and ranking images by Gemini constraints
- Producing explainable results (matched label + similarity score)

mini_clip is NOT responsible for:
- Deciding user palette (Gemini does that)
- Literal pixel-level color extraction (separate module if needed)
- Business logic, persistence, UI rendering

---

## Gemini → mini_clip Data Contract

Gemini (or a mock reasoner) must output a stable, structured JSON-like result that mini_clip reads and consumes. Example:

```json
{
  "palette_type": "Warm Autumn",
  "accepted_colors": [
    "olive green",
    "rust orange",
    "mustard yellow"
  ],
  "rejected_colors": ["cool grey", "icy blue"],
  "style_keywords": ["earthy","soft","natural"],
  "occasion": "casual"
}
```

Guidelines:
- Persist Gemini output (JSON file or DB record) and pass the persisted result to `mini_clip`.
- Ensure fields are stable and validated before calling `mini_clip`.

---

## Current mini_clip flow (what exists today)

1. Load Gemini output (from JSON or DB)
2. `prompt_gen` converts each accepted color and style keyword into 1–4 natural-language prompts
3. `text_encoder` encodes prompts into normalized CLIP embeddings (averaging multiple prompts per color)
4. `image_encoder` encodes outfit images into normalized CLIP embeddings (cached where possible)
5. `matcher` computes cosine similarity for every image vs. every accepted-color embedding
6. Apply per-color thresholds and select best matched color per image
7. Produce results: image filename, matched color, similarity score

This pipeline is implemented, with a mock reasoner and demo orchestration available in `experiments/palette_demo.py`.

---

## How AIStylist should call mini_clip (integration guide)

1. Run Gemini analysis (or use the mock for development):

```py
from reasoning.mock_reasoner import MockPaletteReasoner
from clip_core import orchestration  # example module

palette_result = gemini.analyze_user(user_data)
save_palette(palette_result)  # JSON or DB

# Later, evaluate outfits
palette = load_palette(user_id)
results = orchestration.evaluate_outfits(palette, image_directory="outfits/")
```

2. Input contract to `mini_clip`:
- `palette` should be the persisted Gemini JSON/record
- `image_directory` or explicit list of image paths

3. Output from `mini_clip` (example):

```json
[
  {"image":"gt1.jpg","matched_color":"mustard yellow","similarity":0.298},
  {"image":"rt1.jpeg","matched_color":"rust orange","similarity":0.277}
]
```

Notes:
- Do not call Gemini from inside `mini_clip` (keep reasoning and perception decoupled).
- Persist Gemini outputs to reproduce behavior and for debugging.

---

## Important conceptual clarifications

- CLIP performs semantic matching, not literal pixel color detection. A visually relevant outfit may match a Gemini color semantically without containing that exact RGB value.
- If you need literal color correctness, add a separate dominant-color extractor (LAB/HSV) and combine its score with CLIP similarity.

---

## Integration detail you specified (routing Gemini through modules)

You noted the chain: derive Gemini response and redirect it to `mock_reasoner -> prompt_gen -> text_encoder -> gemini_reasoner -> base.py` so each response becomes the base for CLIP calculation.

Recommended mapping (practical):

- Gemini output (persisted JSON) → loaded by `reasoning/mock_reasoner` (or `gemini_reasoner` implementation)
- The reasoner interface in `reasoning/base.py` should expose a method like `to_prompt_bank()` that returns prompts and metadata for `prompt_gen`
- `prompt_gen` produces natural-language prompts for `text_encoder`
- `text_encoder` returns color embeddings to `matcher`
- `matcher` combines embeddings, image embeddings, and Gemini parameters (thresholds, style keywords, penalties) to compute final scores

Modification note: Update `matcher` to accept an extended scoring config that includes all Gemini-returned parameters (e.g., priority weights for colors, style keywords, occasion flags). This will allow `clip`-level scoring to respect Gemini's priorities during ranking.

---

## What has been completed (status so far)

- CLIP model loading and shared backbone
- `text_encoder` (color & concept embedding)
- `image_encoder`
- `prompt_gen`
- `matcher` logic for per-color similarity
- `reasoning/base.py` interface and `mock_reasoner.py`
- `experiments/palette_demo.py` orchestration example

---

## TODO (prioritized)

Phase A — Immediate (high priority)
- Implement `GeminiPaletteReasoner` adapter that converts Gemini JSON to `PaletteReasoner` interface (reasoning/gemini adapter)
- Add JSON schema validation for Gemini outputs before processing
- Update `matcher` to accept Gemini scoring parameters (weights, thresholds, style keywords)
- Add a small integration wrapper (e.g., `clip_core/orchestration.py`) that AIStylist can call directly

Phase B — Medium term
- Persist embeddings to disk or vector DB for faster repeated queries
- Add optional literal color extraction (dominant color) and a combined scoring function
- Add unit tests for prompt generation, text/image encoders, and matcher thresholds

Phase C — Nice to have / production hardening
- API wrapper around `mini_clip` (Flask/FastAPI) for remote calls
- Batch encoding utilities and worker for large image sets
- Explainability UI module that shows matched regions / prompt contributions

---

## Quick start (developer, local)

1. Ensure dependencies from `requirements.txt` are installed
2. Use the mock reasoner for development:

```py
python -c "from experiments.palette_demo import run_demo; run_demo()"
```

3. To integrate with AIStylist, call the new orchestration wrapper from your app after saving Gemini output.

---

## Design principles to preserve

- Keep reasoning (Gemini) and perception (`mini_clip`) decoupled
- Keep `mini_clip` stateless; accept input and return results
- CLIP is for alignment; do not use it as a rules engine
- Provide explainability via similarity scores and matched labels

---



## Short system summary

Gemini reasons about style; `mini_clip` grounds those decisions against real images; AIStylist orchestrates and presents the result.

---

## End-to-End Data Flow

[ User Input ]
      │
      ▼
[ Gemini Reasoning ]
      │
      ▼
[ Palette JSON / DB ]
      │
      ▼
[ mini_clip Prompt Generator ]
      │
      ▼
[ CLIP Text Encoder ]
      │
      ├─────────────┐
      │             │
      ▼             ▼
[ CLIP Image Encoder ] ←── Outfit Images
      │
      ▼
[ Matcher Logic ]
      │
      ▼
[ Accepted / Ranked Outfits ]
      │
      ▼
[ AIStylist UI / API ]
