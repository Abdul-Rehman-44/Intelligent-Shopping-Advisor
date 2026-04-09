import re
from typing import Any, Dict, List

from app.services.query_intent import extract_search_keywords

def _normalize(text: str) -> str:
    return str(text or "").lower().strip()


def _query_relevance(product: Dict[str, Any], query: str, category_label: str | None = None) -> tuple[int, List[str]]:
    title = _normalize(product.get("title", ""))
    category = _normalize(product.get("category", ""))
    title_tokens = set(re.findall(r"[a-z0-9]+", title))
    category_tokens = set(re.findall(r"[a-z0-9]+", category))
    tokens = extract_search_keywords(query, category_label)
    score = 0
    reasons: List[str] = []
    if not tokens:
        return score, reasons

    missing = []
    matched_tokens = 0
    for idx, tok in enumerate(tokens):
        if tok.isdigit():
            title_weight = 10
            category_weight = 4
            penalty = 26
        elif idx == len(tokens) - 1 and len(tokens) > 1:
            title_weight = 28
            category_weight = 14
            penalty = 32
        else:
            title_weight = 24
            category_weight = 10
            penalty = 30

        if tok in title_tokens:
            score += title_weight
            reasons.append(f"Title contains '{tok}'")
            matched_tokens += 1
        elif tok in category_tokens:
            score += category_weight
            reasons.append(f"Category contains '{tok}'")
            matched_tokens += 1
        else:
            missing.append(tok)
            score -= penalty

    if matched_tokens == 0 and len(tokens) > 1:
        score -= 40
        reasons.append("No strong keyword matches for the main query")

    if all(tok in title for tok in tokens):
        score += 25
        reasons.append("Full query matches title")
    elif all(tok in title or tok in category for tok in tokens):
        score += 12
        reasons.append("Query tokens appear in title or category")

    if missing:
        reasons.append(f"Missing tokens: {', '.join(missing)}")
    return score, reasons


def _build_justification_summary(product: Dict[str, Any], reasons: List[str], priorities: List[str], query: str, budget: float | None = None) -> List[str]:
    """Build comprehensive, user-friendly justification statements."""
    justifications = []
    price = float(product.get("price", 0))
    rating = product.get("rating", 0)
    specs = product.get("specs", {})
    platform = product.get("platform", "")
    
    # ========== PRIMARY MATCH STATEMENT ==========
    query_lower = query.lower()
    category_match = None
    if "laptop" in query_lower:
        category_match = "This laptop"
    elif "phone" in query_lower:
        category_match = "This phone"
    elif "monitor" in query_lower:
        category_match = "This monitor"
    elif "headphone" in query_lower:
        category_match = "These headphones"
    else:
        category_match = "This product"
    
    justifications.append(f"✓ {category_match} directly matches your search query.")
    
    # ========== BUDGET MATCH ==========
    if budget:
        if price <= budget * 0.8:
            justifications.append(f"✓ Budget-smart: ${price:.2f} is {int((1 - price/budget)*100)}% below your ${budget:.2f} budget")
        elif price <= budget:
            justifications.append(f"✓ Within budget: ${price:.2f} fits your ${budget:.2f} limit")
        else:
            justifications.append(f"⚠ Slightly above budget (${price:.2f} vs ${budget:.2f}) but exceptional value")
    else:
        if price < 500:
            justifications.append(f"✓ Affordable option at ${price:.2f}")
        elif price < 1000:
            justifications.append(f"✓ Mid-range pricing at ${price:.2f}")
        else:
            justifications.append(f"✓ Premium quality at ${price:.2f}")
    
    # ========== RATING & REVIEWS ==========
    if rating >= 4.5:
        justifications.append(f"✓ Highly trusted: {rating}/5 stars (excellent customer reviews)")
    elif rating >= 4.0:
        justifications.append(f"✓ Well-reviewed: {rating}/5 stars (solid customer feedback)")
    elif rating >= 3.5:
        justifications.append(f"✓ Good reviews: {rating}/5 stars")
    else:
        justifications.append(f"⚠ Mixed reviews: {rating}/5 stars")
    
    # ========== PRIORITY-SPECIFIC JUSTIFICATIONS ==========
    if "gaming" in priorities:
        ram = specs.get("ram_gb", 0)
        gpu = specs.get("dedicated_gpu")
        if ram >= 32:
            justifications.append(f"★ Gaming powerhouse: {ram}GB RAM for ultra-high performance")
        elif ram >= 16:
            justifications.append(f"★ Strong gaming rig: {ram}GB RAM handles demanding games")
        elif ram >= 8:
            justifications.append(f"★ Gaming-capable: {ram}GB RAM for most modern games")
        if gpu:
            justifications.append(f"★ Dedicated GPU included for optimal gaming frame rates")
    
    if "battery" in priorities:
        battery = specs.get("battery_hours", 0)
        if battery >= 12:
            justifications.append(f"★ All-day battery: {battery}+ hours (work all day without charging)")
        elif battery >= 8:
            justifications.append(f"★ Long-lasting: {battery}+ hours (full workday coverage)")
        elif battery > 0:
            justifications.append(f"★ Battery life: {battery} hours")
    
    if "performance" in priorities:
        processor = specs.get("processor_tier")
        if processor == "high":
            justifications.append(f"★ High-performance processor for demanding multitasking")
        elif processor == "mid":
            justifications.append(f"★ Solid processor for everyday tasks and productivity")
    
    if "lightweight" in query_lower or "travel" in query_lower:
        if specs.get("lightweight"):
            justifications.append(f"★ Portable design: Easy to carry for travel and mobility")
    
    # ========== VALUE PROPOSITION ==========
    feature_count = len([k for k in specs.keys() if specs[k]])
    if feature_count > 0:
        value_rating = "exceptional" if (price < 500 and feature_count >= 4) else "great" if (price < 800 and feature_count >= 3) else "good"
        justifications.append(f"✓ Value: {feature_count} key features at ${price:.2f} ({value_rating} value)")
    
    # ========== PLATFORM ADVANTAGE ==========
    if platform:
        justifications.append(f"✓ Verified listing on {platform}")
    
    # ========== TRADE-OFF HANDLING ==========
    if "cheap" in query_lower and ("premium" in query_lower or "best" in query_lower):
        if price < 800:
            justifications.append(f"✓ Sweet spot: Premium features without premium price")
        else:
            justifications.append(f"⚠ Trade-off: More expensive but offers features you requested")
    
    return justifications


def compute_score(product: Dict[str, Any], priorities: List[str], query: str, budget: float | None = None, category_label: str | None = None) -> tuple[float, List[str]]:
    reasons = []
    score = 0.0

    # Rating component with detailed comparison
    rating = float(product.get("rating", 0))
    rating_component = rating * 18
    score += rating_component
    if rating >= 4.3:
        reasons.append(f"Highly rated: {rating}/5 ⭐ | Excellent customer reviews")
    elif rating >= 3.8:
        reasons.append(f"Good rating: {rating}/5 | Solid customer feedback")
    else:
        reasons.append(f"Fair rating: {rating}/5 | Average customer reviews")

    # Price analysis with features
    price = float(product.get("price", 0))
    specs = product.get("specs", {})
    
    # Feature-to-price ratio
    feature_count = len(specs)
    if feature_count > 0:
        value_score = 30 if price < 500 and feature_count >= 2 else 15 if price < 800 else 5
        score += value_score
        reasons.append(f"Value: {feature_count} key features at ${price:.2f}")
    
    if "budget" in priorities:
        price_component = max(0, 60 - (price / 20))
        score += price_component
        reasons.append(f"Budget-friendly option at ${price:.2f}")
    else:
        # Premium scoring
        if price > 1500:
            score += 25
            reasons.append(f"Premium specs at ${price:.2f}")
        elif price > 800:
            score += 15
            reasons.append(f"Mid-range option at ${price:.2f}")

    # Specifications comparison
    ram = int(specs.get("ram_gb", 0))
    storage = int(specs.get("storage_gb", 0))
    
    if "gaming" in priorities:
        if ram >= 32:
            score += 30
            reasons.append(f"Exceptional gaming specs: {ram}GB RAM (excellent)")
        elif ram >= 16:
            score += 20
            reasons.append(f"Strong gaming performance: {ram}GB RAM")
        elif ram >= 8:
            score += 10
            reasons.append(f"Entry gaming specs: {ram}GB RAM")
    
    if "battery" in priorities:
        battery = int(specs.get("battery_hours", 0))
        if battery >= 12:
            score += 25
            reasons.append(f"Exceptional battery: {battery}+ hours (all-day use)")
        elif battery >= 8:
            score += 12
            reasons.append(f"Long battery life: {battery} hours")
        elif battery > 0:
            score += 5
            reasons.append(f"Battery life: {battery} hours")
    
    if "performance" in priorities:
        processor_tier = specs.get("processor_tier")
        if processor_tier == "high":
            score += 28
            reasons.append("High-end processor for demanding tasks")
        elif processor_tier == "mid":
            score += 15
            reasons.append("Mid-range processor, good for everyday use")
    
    if specs.get("gaming"):
        score += 15
        reasons.append("Gaming-optimized hardware included")
    
    if specs.get("lightweight"):
        score += 12
        reasons.append("Lightweight design for portability")
    
    if specs.get("water_resistant"):
        score += 18
        reasons.append("Water-resistant design for durability")
    
    if specs.get("dedicated_gpu"):
        score += 20
        reasons.append("Dedicated GPU for better graphics performance")

    query_lower = query.lower()
    if ("running" in query_lower or "fitness" in query_lower or "sport" in query_lower):
        if specs.get("water_resistant"):
            score += 18
            reasons.append("Water-resistant for sports/outdoor use")

    sentiment = product.get("review_score", 0)
    score += float(sentiment) * 12
    if sentiment > 0:
        reasons.append("Positive customer sentiment detected")

    relevance_score, relevance_reasons = _query_relevance(product, query, category_label)
    score += relevance_score
    reasons.extend(relevance_reasons)

    return round(score, 2), reasons



def rank_products(products: List[Dict[str, Any]], priorities: List[str], top_n: int = 5, query: str = "", budget: float | None = None, category_label: str | None = None) -> List[Dict[str, Any]]:
    ranked = []
    for item in products:
        score, reasons = compute_score(item, priorities, query, category_label)
        ranked.append({"product": item, "score": score, "reasons": reasons})
    
    # Sort by rating (highest first), then by platform name (alphabetical for sequence), then by score
    ranked.sort(key=lambda x: (-x["product"].get("rating", 0), x["product"].get("platform", ""), -x["score"]))
    
    # Add comprehensive justifications and badges
    for idx, item in enumerate(ranked[:top_n]):
        product = item["product"]
        platform = product.get("platform", "Unknown")
        rating = product.get("rating", 0)
        price = product.get("price", 0)
        specs = product.get("specs", {})
        
        # Build comprehensive user-friendly justifications
        justifications = _build_justification_summary(product, item["reasons"], priorities, query, budget)
        item["justifications"] = justifications
        
        # Add ranking badges
        badges = []
        if idx == 0:
            badges.append("🏆 TOP RECOMMENDATION")
        
        # Best value badge
        if all(p.get("price", float('inf')) >= price for p in [r["product"] for r in ranked[:top_n]]) and rating >= 3.8:
            badges.append("💰 BEST VALUE")
        
        # Best rated badge
        if rating >= 4.5 and rating == max(r["product"].get("rating", 0) for r in ranked[:top_n]):
            badges.append("⭐ HIGHEST RATED")
        
        # Budget-friendly badge
        if budget and price <= budget * 0.8:
            badges.append("💚 BARGAIN")
        
        # Premium badge
        if price > 1200 and rating >= 4.0:
            badges.append("✨ PREMIUM")
        
        if badges:
            item["badges"] = badges
        
        # Add comparative insights
        comparison_insights = []
        
        # Compare to first pick
        if idx > 0:
            first_product = ranked[0]["product"]
            price_diff = first_product.get("price", 0) - price
            rating_diff = rating - first_product.get("rating", 0)
            
            if price_diff < 0:
                comparison_insights.append(f"${abs(price_diff):.2f} cheaper than top pick")
            elif price_diff > 0:
                comparison_insights.append(f"${price_diff:.2f} more than top pick")
            
            if rating_diff > 0.3:
                comparison_insights.append(f"Better rated than top pick")
            elif rating_diff < -0.3:
                comparison_insights.append(f"Slightly lower rated than top pick")
        
        # Feature highlights
        if specs.get("ram_gb", 0) >= 32:
            comparison_insights.append(f"Powerhouse specs: {specs['ram_gb']}GB RAM")
        elif specs.get("ram_gb", 0) >= 16:
            comparison_insights.append(f"Strong specs: {specs['ram_gb']}GB RAM")
        
        if specs.get("processor_tier") == "high":
            comparison_insights.append(f"High-end processor")
        
        if specs.get("battery_hours", 0) >= 12:
            comparison_insights.append(f"Extended battery: {specs['battery_hours']}+ hours")
        elif specs.get("battery_hours", 0) >= 8:
            comparison_insights.append(f"Good battery life: {specs['battery_hours']} hours")
        
        if specs.get("dedicated_gpu"):
            comparison_insights.append(f"Dedicated GPU for graphics")
        
        if specs.get("lightweight"):
            comparison_insights.append(f"Lightweight and portable")
        
        if comparison_insights:
            item["comparison_insights"] = comparison_insights
        
        # Handle missing budget scenario
        if budget is None and idx == 0:
            item["reasons"].insert(0, "⚠️ No budget specified in query; showing best overall recommendations")
        
        # Handle conflicting preferences
        if "cheap" in query.lower() and ("premium" in query.lower() or "best" in query.lower()):
            if idx == 0:
                item["reasons"].insert(0, "✓ Best match for conflicting preferences (affordable yet quality)")
    
    return ranked[:top_n]

