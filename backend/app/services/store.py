import json
import re
from datetime import datetime
from typing import Any, Dict, List

from sqlalchemy import text

from app.db import get_conn


def upsert_products(products: List[Dict[str, Any]]) -> int:
    count = 0
    with get_conn() as conn:
        for p in products:
            conn.execute(
                text(
                    """
                    INSERT INTO products (
                        id, title, category, platform, price, rating, specs_json,
                        review_excerpt, url, image_url, raw_json, scraped_at
                    ) VALUES (
                        :id, :title, :category, :platform, :price, :rating, :specs_json,
                        :review_excerpt, :url, :image_url, :raw_json, :scraped_at
                    )
                    ON CONFLICT(id) DO UPDATE SET
                        title = EXCLUDED.title,
                        category = EXCLUDED.category,
                        platform = EXCLUDED.platform,
                        price = EXCLUDED.price,
                        rating = EXCLUDED.rating,
                        specs_json = EXCLUDED.specs_json,
                        review_excerpt = EXCLUDED.review_excerpt,
                        url = EXCLUDED.url,
                        image_url = EXCLUDED.image_url,
                        raw_json = EXCLUDED.raw_json,
                        scraped_at = EXCLUDED.scraped_at
                    """
                ),
                {
                    "id": p["id"],
                    "title": p["title"],
                    "category": p["category"],
                    "platform": p["platform"],
                    "price": float(p.get("price", 0.0)),
                    "rating": float(p.get("rating", 0.0)),
                    "specs_json": json.dumps(p.get("specs", {})),
                    "review_excerpt": p.get("review_excerpt"),
                    "url": p.get("url"),
                    "image_url": p.get("image_url"),
                    "raw_json": json.dumps(p),
                    "scraped_at": datetime.utcnow(),
                },
            )
            count += 1
        conn.commit()
    return count


def get_products(category: str, budget: float | None = None) -> List[Dict[str, Any]]:
    """Legacy: match category column only. Prefer get_products_by_search_term."""
    return get_products_by_search_term(category, budget)


def get_products_by_search_term(search_term: str, budget: float | None = None) -> List[Dict[str, Any]]:
    """
    Match products whose title, category, or stored specs mention the search terms.
    Each significant word must match somewhere (so 'laptop gaming' matches 'Gaming Laptop').
    """
    term = (search_term or "").strip()
    if not term:
        return []

    words = [w for w in re.split(r"\s+", term) if len(w) > 1]
    if not words:
        return []

    fragments: List[str] = []
    params: Dict[str, Any] = {}
    for idx, w in enumerate(words):
        like = f"%{w}%"
        fragments.append(
            f"(lower(title) LIKE lower(:title_{idx}) OR lower(category) LIKE lower(:category_{idx}) OR lower(specs_json) LIKE lower(:specs_{idx}))"
        )
        params[f"title_{idx}"] = like
        params[f"category_{idx}"] = like
        params[f"specs_{idx}"] = like

    sql = "SELECT * FROM products WHERE (" + " OR ".join(fragments) + ")"
    if budget is not None:
        sql += " AND price <= :budget"
        params["budget"] = float(budget)

    with get_conn() as conn:
        rows = conn.execute(text(sql), params).fetchall()

    output: List[Dict[str, Any]] = []
    for row in rows:
        item = dict(row._mapping)
        specs_json = item.get("specs_json", "{}")
        try:
            item["specs"] = json.loads(specs_json)
        except Exception:
            item["specs"] = {}
        text_blob = " ".join(
            [str(item.get("title", "")), str(item.get("category", "")), specs_json]
        ).lower()
        item["match_count"] = sum(1 for w in words if w.lower() in text_blob)
        output.append(item)

    output.sort(key=lambda item: (item["match_count"], float(item.get("rating", 0.0))), reverse=True)
    return output


def insert_query_log(
    query_text: str,
    category: str | None,
    budget: float | None,
    candidate_count: int,
    returned_count: int,
    latency_ms: float,
) -> None:
    with get_conn() as conn:
        conn.execute(
            text(
                """
                INSERT INTO query_logs(
                    query_text, category, budget, candidate_count, returned_count, latency_ms
                ) VALUES (
                    :query_text, :category, :budget, :candidate_count, :returned_count, :latency_ms
                )
                """
            ),
            {
                "query_text": query_text,
                "category": category,
                "budget": budget,
                "candidate_count": candidate_count,
                "returned_count": returned_count,
                "latency_ms": latency_ms,
            },
        )
        conn.commit()


def get_metrics() -> Dict[str, Any]:
    with get_conn() as conn:
        summary = conn.execute(
            text(
                """
                SELECT
                    COUNT(*) AS total_queries,
                    AVG(latency_ms) AS avg_latency_ms,
                    AVG(returned_count) AS avg_returned_count
                FROM query_logs
                """
            )
        ).fetchone()
        top_categories = conn.execute(
            text(
                """
                SELECT category, COUNT(*) AS cnt
                FROM query_logs
                WHERE category IS NOT NULL
                GROUP BY category
                ORDER BY cnt DESC
                LIMIT 5
                """
            )
        ).fetchall()

    return {
        "total_queries": int(summary["total_queries"] or 0),
        "avg_latency_ms": round(float(summary["avg_latency_ms"] or 0), 2),
        "avg_returned_count": round(float(summary["avg_returned_count"] or 0), 2),
        "top_categories": [{"category": r["category"], "count": int(r["cnt"])} for r in top_categories],
    }
