import torch

def cosine_similarity(a, b):
    return float(torch.dot(a, b))

def is_clothing_outfit(
    image_embedding,
    outfit_embedding,
    threshold=0.20
):
    """
    Returns True if image is likely a clothing outfit.
    """
    score = cosine_similarity(image_embedding, outfit_embedding)
    return score >= threshold, score



def score_outfit(
    outfit_embedding,
    accepted_color_embeddings,
    rejected_color_embeddings,
    reject_penalty=0.5
):
    accepted_scores = [
        cosine_similarity(outfit_embedding, emb)
        for emb in accepted_color_embeddings.values()
    ]

    rejected_scores = [
        cosine_similarity(outfit_embedding, emb)
        for emb in rejected_color_embeddings.values()
    ]

    max_accepted = max(accepted_scores)
    max_rejected = max(rejected_scores) if rejected_scores else 0.0

    final_score = max_accepted - reject_penalty * max_rejected

    return {
        "final_score": final_score,
        "accepted_score": max_accepted,
        "rejected_score": max_rejected
    }
    
def score_outfit_per_color(
    outfit_embedding,
    accepted_color_embeddings
):
    """
    Returns a dict: {color_name: similarity_score}
    """
    return {
        color: cosine_similarity(outfit_embedding, emb)
        for color, emb in accepted_color_embeddings.items()
    }

