from reasoning.mock_reasoner import MockPaletteReasoner
from clip_core.text_encoder import encode_color, encode_text_concept
from clip_core.image_encoder import encode_image
from clip_core.matcher import score_outfit, is_clothing_outfit,score_outfit_per_color

import os

OUTFIT_THRESHOLD = 0.20

COLOR_MATCH_THRESHOLD = 0.23




# ---- Outfit concept embedding (ONE TIME) ----
OUTFIT_CONCEPT = "a clothing outfit"
outfit_concept_embedding = encode_text_concept(OUTFIT_CONCEPT)


# ---- STEP 1: Choose reasoning engine (PLUGGABLE) ----
reasoner = MockPaletteReasoner()

# Later, this becomes:
# reasoner = GeminiPaletteReasoner(gemini_client)

# ---- STEP 2: Call PaletteReasoner ----
user_input = {
    "user_image": "path/to/user.jpg",
    "gender": "female",
    "age_range": "25-35"
}

palette_reasoning = reasoner.analyze_user(user_input)

# ---- STEP 3: Build color embedding banks ----
accepted_color_embeddings = {
    color: encode_color(color)
    for color in palette_reasoning["accepted_colors"]
}

rejected_color_embeddings = {
    color: encode_color(color)
    for color in palette_reasoning["rejected_colors"]
}

# ---- STEP 4: Encode outfits ----
IMAGE_DIR = "images"
outfit_embeddings = {}

for img_name in os.listdir(IMAGE_DIR):
    img_path = os.path.join(IMAGE_DIR, img_name)
    outfit_embeddings[img_name] = encode_image(img_path)

# ---- STEP 5: Rank outfits ----
# ---- STEP 5: Filter outfits by Gemini accepted colors (CLIP-based) ----

acceptable_outfits = []

for image_name, embedding in outfit_embeddings.items():

    # Optional: keep outfit filter if you want
    is_outfit, outfit_score = is_clothing_outfit(
        embedding,
        outfit_concept_embedding,
        threshold=OUTFIT_THRESHOLD
    )
    if not is_outfit:
        continue

    # CLIP similarity with accepted colors
    per_color_scores = score_outfit_per_color(
        embedding,
        accepted_color_embeddings
    )

    matched_color = max(per_color_scores, key=per_color_scores.get)
    color_score = per_color_scores[matched_color]

    # HARD FILTER: must belong to Gemini palette
    if color_score < COLOR_MATCH_THRESHOLD:
        continue

    acceptable_outfits.append({
        "image": image_name,              # ✅ filename is final result
        "matched_color": matched_color,
        "similarity": round(color_score, 3)
    })


# ---- FINAL OUTPUT ----

print("\n✅ FINAL ACCEPTABLE OUTFIT IMAGES (MATCHED TO GEMINI PALETTE)\n")

if not acceptable_outfits:
    print("No outfits matched the accepted color palette.")
else:
    for o in acceptable_outfits:
        print(
            f"{o['image']}"
            f" | matched_color: {o['matched_color']}"
            f" | similarity: {o['similarity']}"
        )





# ranked_outfits = sorted(
#     results,
#     key=lambda x: x["final_score"],
#     reverse=True
# )

# # ---- DEBUG: per-color breakdown for top outfits ----
# TOP_K = 5

# print("\n===== PER-COLOR DEBUG (TOP OUTFITS) =====")

# for r in ranked_outfits[:TOP_K]:
#     print(f"\n--- {r['outfit_id']} ---")

#     per_color_scores = score_outfit_per_color(
#         outfit_embeddings[r["outfit_id"]],
#         accepted_color_embeddings
#     )

#     for color, score in per_color_scores.items():
#         print(f"{color:15s}: {round(score, 3)}")


# # ---- STEP 6: Output ----
# for r in ranked_outfits:
#     print(
#         f"{r['outfit_id']}"
#         f" | best_color: {r['best_color']} ({r['best_color_score']})"
#         f" | final: {round(r['final_score'], 3)}"
#         f" | accepted: {round(r['accepted_score'], 3)}"
#         f" | rejected: {round(r['rejected_score'], 3)}"
#     )


