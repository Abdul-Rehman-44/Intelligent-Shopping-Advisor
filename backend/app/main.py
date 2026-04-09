
from __future__ import annotations

import difflib
import json
import re
import time
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent / ".env")
load_dotenv(Path(__file__).parent.parent.parent / ".env.example")

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.db import init_db
from app.schemas import ShoppingRequest, ShoppingResponse
from app.services.agents import run_advisor
from app.services.live_sources import ingest_live_products
from app.services.store import get_metrics, insert_query_log, upsert_products

# Cache suggestion candidates to avoid repeated disk reads on every keystroke
SUGGESTION_CANDIDATES: list[str] = []
_suggestions_path = Path(__file__).resolve().parents[2] / "tests" / "queries.json"
if _suggestions_path.exists():
    try:
        SUGGESTION_CANDIDATES = json.loads(_suggestions_path.read_text(encoding="utf-8"))
    except Exception:
        SUGGESTION_CANDIDATES = []

# Load environment variables from .env file
load_dotenv(Path(__file__).parent.parent.parent / ".env")
load_dotenv(Path(__file__).parent.parent.parent / ".env.example")

app = FastAPI(title="Intelligent Shopping Advisor")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup() -> None:
    # Ensure environment vars are loaded
    load_dotenv(Path(__file__).parent.parent.parent / ".env")
    load_dotenv(Path(__file__).parent.parent.parent / ".env.example")
    
    # Debug: Check if GROQ_API_KEY is available
    if os.getenv("GROQ_API_KEY"):
        print("[STARTUP] GROQ_API_KEY found ✓")
    else:
        print("[STARTUP] WARNING: GROQ_API_KEY not set. Add it to .env file.")
    
    init_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/recommend", response_model=ShoppingResponse)
def recommend(request: ShoppingRequest) -> ShoppingResponse:
    start = time.perf_counter()
    try:
        output = run_advisor(request.query, request.max_results, request.filters)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    preferences = output.get("preferences", {}) or {}
    products = output.get("products", []) or []
    ranked = output.get("ranked", []) or []
    warnings = output.get("warnings", []) or []

    if not products and ranked:
        products = [item.get("product", {}) for item in ranked if isinstance(item, dict)]

    candidate_count = len(products)
    returned_count = len(ranked)
    category = preferences.get("category") if isinstance(preferences, dict) else None
    budget = preferences.get("budget") if isinstance(preferences, dict) else None

    try:
        insert_query_log(request.query, category, budget, candidate_count, returned_count, latency_ms)
    except Exception:
        pass

    try:
        if products:
            upsert_products(products)
    except Exception:
        pass

    recommendations = []
    for item in ranked:
        product = item.get("product", {})
        if not isinstance(product, dict):
            continue
        recommendations.append(
            {
                "product": product,
                "score": item.get("score", 0.0),
                "reasons": item.get("reasons", []),
                "justifications": item.get("justifications", []),
                "badges": item.get("badges", []),
                "comparison_insights": item.get("comparison_insights", []),
                "sentiment": product.get("review_sentiment", "neutral"),
            }
        )

    return {
        "parsed_preferences": preferences,
        "recommendations": recommendations,
        "diagnostics": {"candidate_count": candidate_count, "returned_count": returned_count},
        "warnings": warnings,
    }


@app.get("/metrics")
def metrics() -> dict[str, Any]:
    try:
        return get_metrics()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/suggestions")
def suggestions(q: str = Query(..., min_length=1)) -> dict[str, list[str]]:
    candidates = SUGGESTION_CANDIDATES
    term = q.lower().strip()
    tokens = [t for t in re.findall(r"[a-z0-9]+", term) if len(t) > 0]

    scored: list[tuple[int, float, float, str]] = []
    for s in candidates:
        lowered = s.lower()
        score = 0

        if term and term == lowered:
            score += 200
        if term and term in lowered:
            score += 100
        if any(word.startswith(term) for word in lowered.split() if len(term) > 2):
            score += 80
        if any(tok in lowered for tok in tokens):
            score += 40
        if any(word.startswith(tok) for word in lowered.split() for tok in tokens if len(tok) > 2):
            score += 30
        if any(tok == word for word in lowered.split() for tok in tokens):
            score += 20

        ratio = difflib.SequenceMatcher(None, term, lowered).ratio() if term else 0.0
        score += int(ratio * 50)

        best_token_ratio = 0.0
        for tok in tokens:
            best_token_ratio = max(
                best_token_ratio,
                max((difflib.SequenceMatcher(None, tok, word).ratio() for word in lowered.split()), default=0.0),
            )
        score += int(best_token_ratio * 40)

        if score > 0:
            scored.append((score, ratio, best_token_ratio, s))

    if scored:
        scored.sort(key=lambda item: (-item[0], -item[1], -item[2], item[3]))
        suggestions = [item[3] for item in scored][:10]
    else:
        close_matches = difflib.get_close_matches(term, candidates, n=10, cutoff=0.15)
        if close_matches:
            suggestions = close_matches
        else:
            suggestions = candidates[:5] if candidates else [term]

    return {"suggestions": suggestions}


@app.post("/ingest/live")
def ingest_live(
    category: str = Query(..., min_length=1),
    budget: float | None = Query(None),
    per_source_limit: int = Query(8, ge=1, le=500),
) -> dict[str, Any]:
    payload = ingest_live_products(category=category, budget=budget, per_source_limit=per_source_limit, fast=False)
    imported = len(payload.get("products", []) or [])
    try:
        upsert_products(payload.get("products", []) or [])
    except Exception:
        pass
    return {"imported": imported, "per_source_counts": payload.get("counts", {})}
