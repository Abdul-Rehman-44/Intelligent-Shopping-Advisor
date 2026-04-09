from typing import Dict, List


POSITIVE_WORDS = {"great", "excellent", "fast", "amazing", "value", "smooth", "good"}
NEGATIVE_WORDS = {"bad", "slow", "poor", "overheat", "lag", "noisy", "expensive"}


def analyze_review(review: str | None) -> Dict[str, str | float]:
    if not review:
        return {"sentiment": "neutral", "score": 0.0}

    tokens = {t.strip(".,!?").lower() for t in review.split()}
    pos = len(tokens.intersection(POSITIVE_WORDS))
    neg = len(tokens.intersection(NEGATIVE_WORDS))
    score = (pos - neg) / max(1, (pos + neg))
    if score > 0.2:
        label = "positive"
    elif score < -0.2:
        label = "negative"
    else:
        label = "neutral"
    return {"sentiment": label, "score": score}


def enrich_with_sentiment(products: List[dict]) -> List[dict]:
    output = []
    for p in products:
        sentiment = analyze_review(p.get("review_excerpt"))
        merged = {**p, "review_sentiment": sentiment["sentiment"], "review_score": sentiment["score"]}
        output.append(merged)
    return output
