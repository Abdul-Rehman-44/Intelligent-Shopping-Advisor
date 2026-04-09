"""Extract product search intent from free-form user queries (any category, not only electronics)."""

from __future__ import annotations

import re
from typing import Tuple

# Longer phrases first — first match wins for canonical category label (display + logs).
_CATEGORY_PHRASES: list[tuple[str, str]] = [
    ("t-shirt", "shirt"),
    ("tshirt", "shirt"),
    ("tshirts", "shirt"),
    ("mens shirt", "shirt"),
    ("women shirt", "shirt"),
    ("tee shirt", "shirt"),
    ("dress shirt", "shirt"),
    ("polo shirt", "shirt"),
    ("hoodie", "hoodie"),
    ("sweatshirt", "shirt"),
    ("jacket", "jacket"),
    ("coat", "coat"),
    ("sneakers", "shoes"),
    ("sneaker", "shoes"),
    ("running shoes", "shoes"),
    ("shoes", "shoes"),
    ("boots", "shoes"),
    ("sandals", "shoes"),
    ("pants", "pants"),
    ("trousers", "pants"),
    ("jeans", "pants"),
    ("joggers", "pants"),
    ("sweatpants", "pants"),
    ("cargo pants", "pants"),
    ("baggy pants", "pants"),
    ("dress pants", "pants"),
    ("shorts", "shorts"),
    ("watch", "watch"),
    ("smartwatch", "watch"),
    ("tablet", "tablet"),
    ("ipad", "tablet"),
    ("headphones", "headphone"),
    ("headphone", "headphone"),
    ("earbuds", "headphone"),
    ("earphone", "headphone"),
    ("monitor", "monitor"),
    ("display", "monitor"),
    ("keyboard", "keyboard"),
    ("mouse", "mouse"),
    ("webcam", "webcam"),
    ("camera", "camera"),
    ("printer", "printer"),
    ("router", "router"),
    ("tv", "tv"),
    ("television", "tv"),
    ("refrigerator", "appliance"),
    ("microwave", "appliance"),
    ("coffee maker", "appliance"),
    ("coffee machine", "appliance"),
    ("blender", "appliance"),
    ("mixer", "appliance"),
    ("vacuum", "appliance"),
    ("furniture", "furniture"),
    ("desk", "furniture"),
    ("chair", "furniture"),
    ("book", "book"),
    ("camera", "camera"),
    ("dslr", "camera"),
    ("mirrorless", "camera"),
    ("shoes", "shoes"),
    ("sneakers", "shoes"),
    ("running shoes", "shoes"),
    ("laptop", "laptop"),
    ("notebook", "laptop"),
    ("chromebook", "laptop"),
    ("macbook", "laptop"),
    ("phone", "phone"),
    ("iphone", "phone"),
    ("android", "phone"),
    ("smartphone", "phone"),
]

_STOP_WORDS = frozenset(
    """
    best good cheap buy under over above below for with a an the show find get recommend recommending
    looking need want me my near top rated new used deal deals sale sales free
    and or in on at to of is are was were be been being have has had do does did
    will would could should may might must shall can i you we they it this that
    what which who how when where why please help suggest give me some any all
    """.split()
)


def _normalize_for_match(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[\s\-_/]+", " ", s)
    return s


def detect_category_label(query: str) -> str:
    """Best-effort category label for analytics; never defaults to laptop."""
    q = _normalize_for_match(query)
    # Try multi-word and long single tokens first
    for phrase, label in sorted(_CATEGORY_PHRASES, key=lambda x: -len(x[0])):
        if phrase in q.replace("-", " "):
            return label
    return "general"


def extract_search_term(query: str) -> str:
    """
    Phrase used for DB + live search URLs. Strips filler words; keeps product words.
    Examples: 'best tshirts' -> 'tshirts', 'gaming laptop under 800' -> 'gaming laptop'
    """
    raw = query.strip()
    if not raw:
        return "products"

    # Remove price patterns so they do not dominate the search string
    raw = re.sub(r"\$?\d{2,5}(?:\.\d{2})?", " ", raw, flags=re.IGNORECASE)

    words = re.findall(r"[a-zA-Z0-9]+", raw.lower())
    kept: list[str] = []
    for w in words:
        if w in _STOP_WORDS or len(w) < 2:
            continue
        kept.append(w)

    if not kept:
        # Fallback: use any non-trivial token from original query
        fallback = re.findall(r"[a-zA-Z0-9]{3,}", raw.lower())
        kept = fallback[:5] if fallback else ["products"]

    return " ".join(kept[:8]).strip() or "products"


def _normalize_query_tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-zA-Z0-9]+", text.lower()) if len(t) > 1]


_GENERIC_PRODUCT_TOKENS = {
    *{label for _, label in _CATEGORY_PHRASES},
}


def extract_search_keywords(query: str, category_label: str | None = None) -> list[str]:
    tokens = [t for t in _normalize_query_tokens(query) if t not in _STOP_WORDS]
    generic = set(_GENERIC_PRODUCT_TOKENS)
    if category_label:
        generic.add(category_label.lower())

    keywords = [t for t in tokens if t not in generic]
    return keywords or tokens


def parse_query_intent(query: str) -> Tuple[str, str, str]:
    """
    Returns (search_term, category_label, normalized_query_snippet).
    search_term drives retrieval + live scraping; category_label is for display/metrics.
    """
    term = extract_search_term(query)
    label = detect_category_label(query)
    return term, label, _normalize_for_match(query)
