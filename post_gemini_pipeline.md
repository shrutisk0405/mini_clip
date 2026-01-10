# 📘 AI Stylist — Post-Gemini Processing Pipeline

## Purpose

This document defines **exactly what the system must do after receiving a Gemini palette analysis** and how that information is translated into CLIP-based outfit selection.

The goal is to ensure:
- correct use of Gemini’s structured reasoning
- correct use of CLIP’s semantic capabilities
- stylistically accurate, explainable results

This document is the **source of truth** for post-Gemini logic.

---

## 1. Input Contract: Gemini Response

Gemini returns a structured JSON object containing:

### 1.1 Skin & Seasonal Analysis
- Skin tone
- Undertone
- Seasonal category (Spring / Autumn / etc.)
- Confidence

> This section provides **context only** and is not directly consumed by CLIP.

---

### 1.2 Color Palette (Core Input)

The palette is divided into **color roles**, not just colors:

- **Primary colors** (hero colors)
- **Accent colors**
- **Neutral colors**
- **Colors to avoid**

Each color includes:
- `name` (natural language)
- `hex` (UI & future pixel analysis)
- `reasoning` (human explanation)

---

## 2. First Rule (Non-Negotiable)

> **Do NOT feed Gemini colors directly into CLIP as flat labels.**

Gemini reasons in **styling roles**.  
CLIP reasons in **visual semantics**.

The system must translate:
Color role → Visual question → CLIP prompt

yaml
Copy code

---

## 3. Step 1 — Normalize Gemini Output

Immediately after receiving Gemini JSON:

### 3.1 Extract Color Roles

Internally separate colors into:

- `PRIMARY_COLORS`
- `ACCENT_COLORS`
- `NEUTRAL_COLORS`
- `AVOID_COLORS`

These roles **must never be merged** downstream.

---

### 3.2 Hex Codes Are Not for CLIP

- CLIP does **not** understand hex values.
- Hex codes are reserved for:
  - UI rendering
  - future pixel-level color extraction

CLIP operates purely on **language + visual semantics**.

---

## 4. Step 2 — Define Role-Aware CLIP Questions

Each role maps to a **different question**:

| Role | CLIP Question |
|----|--------------|
| Primary | Is this color visually dominant near the face? |
| Accent | Is this color present in small styling details? |
| Neutral | Is this color used as a base/background? |
| Avoid | Is this color dominating the outfit, especially near the face? |

These questions are encoded via **natural language prompts**, not numeric rules.

---

## 5. Step 3 — Build Role-Specific Text Embeddings

For each color role:

1. Generate **role-aware prompts** (e.g. “top near the face”, “neutral base”, etc.)
2. Encode prompts using CLIP text encoder
3. Average embeddings per color

This produces:
- Primary color embeddings
- Accent color embeddings
- Neutral color embeddings
- Avoid color embeddings

This forms a **semantic palette representation**.

---

## 6. Step 4 — Encode Outfit Images (Once)

For each outfit image:

1. Encode using CLIP image encoder
2. Normalize the embedding
3. Cache the result

> Image embeddings are independent of Gemini and reusable.

---

## 7. Step 5 — Compute Role-Based Similarities

For each image embedding, compute similarity against:

- Primary color embeddings
- Accent color embeddings
- Neutral color embeddings
- Avoid color embeddings

This yields **four similarity groups per image**.

---

## 8. Step 6 — Classify Each Image into ONE Role

Each image must belong to **exactly one styling role**.

### Decision Order (Important)

1. **PRIMARY**
   - if any primary color score ≥ `PRIMARY_THRESHOLD`
2. **ACCENT**
   - else if any accent color score ≥ `ACCENT_THRESHOLD`
3. **NEUTRAL**
   - else if any neutral color score ≥ `NEUTRAL_THRESHOLD`
4. **DISCARD**
   - if none qualify

Priority matters:
Primary > Accent > Neutral

yaml
Copy code

---

## 9. Step 7 — Apply Avoid Color Penalties

Avoid colors are **not a category**.

They are used only to:
- penalize scores
- reject outfits when dominance is detected

This reflects real styling rules:
> “Black shoes are acceptable; black tops near the face may not be.”

---

## 10. Step 8 — Final Output Structure

The final system output is **segmented**, not ranked:

```json
{
  "primary": [ ... ],
  "accent": [ ... ],
  "neutral": [ ... ]
}
Each entry contains:

image filename

matched color

similarity score

assigned role

This mirrors how human stylists think.

11. Step 9 — Explanation Layer (Optional but Recommended)
Combine:

Gemini’s reasoning

CLIP’s role match

Example:

“This outfit works as a neutral base for your Spring palette and can be elevated with coral or aqua accessories.”

This improves:

trust

clarity

user experience

12. What This System Explicitly Does NOT Do
By design, this system:

❌ does not perform literal RGB color detection

❌ does not map hex codes to CLIP embeddings

❌ does not label neutrals as hero colors

Literal color detection is handled later via pixel-level analysis if required.

13. Why This Design Is Correct
Matches real stylist decision-making

Uses CLIP for semantic understanding

Preserves Gemini’s structured reasoning

Avoids false precision

Scales cleanly


Final Principle

Gemini decides what colors matter.
CLIP decides how images visually behave.
The system decides how fashion rules apply.


---

If you want next, I can:
- map each section to your actual code files
- add a short **architecture diagram**
- generate test cases for each role
- convert this into a README-ready version

Just tell me the next step.