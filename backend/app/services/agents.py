import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Extra, Field

from app.services.live_sources import ingest_live_products
from app.services.query_intent import parse_query_intent
from app.services.ranking import rank_products
from app.services.reviews import enrich_with_sentiment

logger = logging.getLogger(__name__)
LIVE_ONLY_PRODUCTS = True


class AdvisorState(BaseModel):
    query: str = ""
    max_results: int = 5
    filters: Dict[str, Any] = Field(default_factory=dict)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    products: List[Dict[str, Any]] = Field(default_factory=list)
    ranked: List[Dict[str, Any]] = Field(default_factory=list)
    recommendations: List[Dict[str, Any]] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)

    model_config = {
        "extra": Extra.allow,
    }


def _load_sample_products(query: str, max_results: int) -> List[Dict[str, Any]]:
    sample_path = Path(__file__).resolve().parents[1] / "data" / "sample_products.json"
    if not sample_path.exists():
        return []

    try:
        with sample_path.open("r", encoding="utf-8") as fh:
            candidates = json.load(fh)
    except Exception:
        return []

    query_lower = query.lower()
    matched = []
    for product in candidates:
        title = str(product.get("title", "")).lower()
        category = str(product.get("category", "")).lower()
        if category and category in query_lower:
            matched.append(product)
            continue
        if any(token in title for token in query_lower.split() if len(token) > 2):
            matched.append(product)
            continue
        if any(token in category for token in query_lower.split() if len(token) > 2):
            matched.append(product)
            continue

    if not matched:
        matched = candidates

    return matched[:max_results]


def preference_agent(state: AdvisorState) -> AdvisorState:
    raw_query = state.query or ""
    query_lower = raw_query.lower()
    
    logger.info(f"[PREFERENCE] Processing query: '{raw_query}'")
    
    budget_match = re.search(r"\$?(\d{2,5})", query_lower)
    budget = float(budget_match.group(1)) if budget_match else None

    search_term, category_label, _ = parse_query_intent(raw_query)
    logger.info(f"[PREFERENCE] Parsed intent: search_term='{search_term}', category='{category_label}', budget={budget}")

    priorities = []
    for key in ["gaming", "battery", "budget", "performance"]:
        if key in query_lower:
            priorities.append(key)
    if not priorities:
        priorities = ["budget"]

    warnings: List[str] = []
    if budget is None:
        warnings.append("No budget detected; ranking defaults to balanced recommendations.")
    if "cheap" in query_lower and ("premium" in query_lower or "best" in query_lower):
        warnings.append("Conflicting intent detected (cheap vs premium/best); applying trade-off scoring.")

    preferences = {
        "budget": budget,
        "category": category_label,
        "search_term": search_term,
        "priorities": priorities,
    }
    return {"preferences": preferences, "warnings": warnings}


def retrieval_agent(state: AdvisorState) -> AdvisorState:
    prefs = state.preferences
    term = prefs.get("search_term") or prefs.get("category") or "products"
    max_results = min(int(state.max_results or 5), 5)
    
    logger.info(f"[RETRIEVAL] Fetching live products: search_term='{term}', budget={prefs.get('budget')}, max_results={max_results}")

    payload = ingest_live_products(category=term, budget=prefs.get("budget"), per_source_limit=max_results, fast=False)
    products = payload.get("products", []) or []
    
    logger.info(f"[RETRIEVAL] Live ingest returned {len(products)} products. Counts: {payload.get('counts', {})}")
    
    warnings: List[str] = list(state.warnings)
    if not products:
        if LIVE_ONLY_PRODUCTS:
            logger.warning(f"[RETRIEVAL] No live products found for '{term}'. Sample fallback disabled.")
            warnings.append(
                "Live scraping returned no results. Sample fallback is disabled in live-only mode."
            )
        else:
            logger.warning(f"[RETRIEVAL] No live products found for '{term}'. Falling back to sample products.")
            warnings.append("Live scraping returned no results. Falling back to local sample products.")
            products = _load_sample_products(term, max_results)
            logger.info(f"[RETRIEVAL] Loaded {len(products)} sample products as fallback")
    else:
        logger.info(f"[RETRIEVAL] Using {len(products)} live products")

    return {"products": products, "warnings": warnings}


def cleaning_agent(state: AdvisorState) -> AdvisorState:
    cleaned = []
    for p in state.products:
        if p.get("price") is None or p.get("rating") is None:
            continue
        cleaned.append(p)
    return {"products": cleaned}


def review_agent(state: AdvisorState) -> AdvisorState:
    return {"products": enrich_with_sentiment(state.products)}


def filter_agent(state: AdvisorState) -> AdvisorState:
    filters = state.filters or {}
    filtered = []
    for p in state.products:
        price = p.get("price")
        if price is None:
            continue
        if "min_price" in filters and filters["min_price"] is not None:
            if price < filters["min_price"]:
                continue
        if "max_price" in filters and filters["max_price"] is not None:
            if price > filters["max_price"]:
                continue

        if "brands" in filters and filters["brands"]:
            if p.get("brand") not in filters["brands"]:
                continue

        rating = p.get("rating")
        if "min_rating" in filters and filters["min_rating"] is not None:
            if rating is None or rating < filters["min_rating"]:
                continue

        if "categories" in filters and filters["categories"]:
            if p.get("category") not in filters["categories"]:
                continue

        if "has_discount" in filters and filters["has_discount"]:
            if not p.get("discount_percentage"):
                continue

        shipping_days = p.get("shipping_days")
        if "shipping_speed" in filters and filters["shipping_speed"] is not None:
            if shipping_days is None or shipping_days > filters["shipping_speed"]:
                continue

        seller_rating = p.get("seller_rating")
        if "seller_reliability" in filters and filters["seller_reliability"] is not None:
            if seller_rating is None or seller_rating < filters["seller_reliability"]:
                continue

        filtered.append(p)
    return {"products": filtered}


def comparison_agent(state: AdvisorState) -> AdvisorState:
    ranked = rank_products(
        state.products,
        state.preferences.get("priorities", []),
        len(state.products),
        state.query,
        state.preferences.get("budget"),
        state.preferences.get("category"),
    )
    return {"ranked": ranked}


def recommendation_agent(state: AdvisorState) -> AdvisorState:
    top_n = min(int(state.max_results or 5), len(state.ranked))
    recommendations = state.ranked[:top_n]
    if not recommendations:
        warnings = list(state.warnings)
        warnings.append("No recommendations available after comparison.")
        return {"recommendations": [], "warnings": warnings}
    return {"recommendations": recommendations}


def should_fail(state: AdvisorState) -> str:
    if not state.products:
        return "no_products"
    return "continue"


def build_graph():
    graph = StateGraph(AdvisorState)
    graph.add_node("preference", preference_agent)
    graph.add_node("retrieval", retrieval_agent)
    graph.add_node("filter", filter_agent)
    graph.add_node("cleaning", cleaning_agent)
    graph.add_node("review", review_agent)
    graph.add_node("comparison", comparison_agent)
    graph.add_node("recommendation", recommendation_agent)

    graph.add_edge(START, "preference")
    graph.add_edge("preference", "retrieval")
    graph.add_edge("retrieval", "filter")
    graph.add_edge("filter", "cleaning")
    graph.add_conditional_edges("cleaning", should_fail, {"continue": "review", "no_products": END})
    graph.add_edge("review", "comparison")
    graph.add_edge("comparison", "recommendation")
    graph.add_edge("recommendation", END)
    return graph.compile()


advisor_graph = build_graph()


def run_advisor(query: str, max_results: int = 5, filters: Dict[str, Any] = None) -> Dict[str, Any]:
    state = {
        "query": query,
        "max_results": max_results,
        "filters": filters or {},
        "warnings": [],
        "errors": [],
    }
    output = advisor_graph.invoke(state)
    if isinstance(output, dict):
        return output
    return {"recommendations": [], "warnings": ["Advisor pipeline failed."]}
