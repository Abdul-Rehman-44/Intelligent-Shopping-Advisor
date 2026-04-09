"""
groq_service.py — Groq LLM Integration for Product Recommendations.
Uses Groq API to intelligently generate product suggestions based on user queries.
"""

import json
import logging
import os
import re
import uuid
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load .env from repo root when this module is imported.
load_dotenv(Path(__file__).resolve().parents[3] / ".env")
load_dotenv(Path(__file__).resolve().parents[3] / ".env.example")


def _extract_complete_json_objects(raw_text: str) -> List[Dict[str, Any]]:
    text = raw_text.strip()
    objects: List[Dict[str, Any]] = []
    start_index = text.find("[")
    if start_index == -1:
        return objects

    in_string = False
    escape = False
    brace_count = 0
    object_start = None

    for i, char in enumerate(text[start_index:], start=start_index):
        if char == "\\" and in_string:
            escape = not escape
            continue
        if char == '"' and not escape:
            in_string = not in_string
        if in_string:
            escape = False
            continue

        if char == "{":
            if brace_count == 0:
                object_start = i
            brace_count += 1
        elif char == "}" and brace_count > 0:
            brace_count -= 1
            if brace_count == 0 and object_start is not None:
                object_text = text[object_start : i + 1]
                try:
                    objects.append(json.loads(object_text))
                except json.JSONDecodeError:
                    logger.debug(f"[GROQ] Skipping malformed object during partial parse: {object_text[:120]}")
                object_start = None

    return objects


def _sanitize_response_text(response_text: str) -> str:
    result = response_text.strip()
    result = re.sub(r"```(?:json)?\s*", "", result, flags=re.IGNORECASE)
    result = re.sub(r"\s*```$", "", result, flags=re.IGNORECASE)
    return result.strip()


def get_groq_products(query: str, limit: int = 8) -> List[Dict[str, Any]]:
    """
    Generate product recommendations using Groq LLM.
    
    Args:
        query: User search query
        limit: Number of products to generate
        
    Returns:
        List of synthetic product dicts with LLM-generated suggestions
    """
    try:
        from groq import Groq
    except ImportError:
        logger.error("Groq not installed. Run: pip install groq")
        return []
    
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            logger.error("Groq API key not found in environment. Set GROQ_API_KEY.")
            return []

        client = Groq(api_key=api_key)

        prompt = f"""Generate {limit} realistic product recommendations for the search query: "{query}"

Return results as a JSON array with this structure (no markdown, just raw JSON):
[
  {{
    "title": "Product name",
    "price": price_in_dollars,
    "rating": rating_out_of_5,
    "review_excerpt": "Brief customer review"
  }}
]

Requirements:
- Prices should be realistic for the product category
- Ratings between 3.5-5.0
- Reviews should be authentic-sounding
- Return ONLY valid JSON, no other text"""

        candidate_models = [
            "llama-3.3-70b-versatile",
            "openai/gpt-oss-120b",
            "groq/compound",
            "llama-3.1-8b-instant",
        ]
        response_text = None
        last_error = None

        for model_name in candidate_models:
            try:
                message = client.chat.completions.create(
                    model=model_name,
                    max_tokens=2048,
                    temperature=0.2,
                    messages=[{"role": "user", "content": prompt}],
                )
                response_text = message.choices[0].message.content.strip()
                logger.info(f"[GROQ] Model {model_name} returned a response")
                break
            except Exception as exc:
                last_error = exc
                logger.warning(f"[GROQ] Model {model_name} failed: {exc}")
                continue

        if not response_text:
            logger.error(f"[GROQ] All models failed: {last_error}")
            return []

        try:
            products_data = json.loads(response_text)
        except json.JSONDecodeError:
            # Try to sanitize and extract JSON if Groq returned extra text or a truncated payload.
            sanitized = _sanitize_response_text(response_text)
            match = re.search(r"\[.*\]", sanitized, re.S)
            if match:
                try:
                    products_data = json.loads(match.group(0))
                except json.JSONDecodeError:
                    products_data = _extract_complete_json_objects(match.group(0))
                    if products_data:
                        logger.warning("[GROQ] Parsed partial JSON from truncated response.")
            else:
                products_data = _extract_complete_json_objects(sanitized)

            if not products_data:
                logger.error(f"[GROQ] Unable to parse JSON response. Raw: {response_text[:500]}")
                return []

        products = []
        for idx, item in enumerate(products_data[:limit]):
            product = {
                "id": f"groq-{uuid.uuid4().hex[:8]}",
                "title": str(item.get("title", "Product"))[:150],
                "category": query,
                "platform": "Groq AI",
                "price": float(item.get("price", 0)) or 99.99,
                "currency": "$",
                "rating": float(item.get("rating", 4.5)),
                "specs": {"ai_generated": True},
                "review_excerpt": str(item.get("review_excerpt", "AI-generated recommendation"))[:200],
                "url": f"https://shopping.groq.ai/recommendation/{uuid.uuid4().hex[:12]}",
                "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&q=80&w=800",
                "source": "groq_ai",
            }
            products.append(product)

        logger.info(f"[GROQ] Generated {len(products)} AI recommendations for '{query}'")
        return products

    except Exception as e:
        logger.error(f"[GROQ] Error calling API: {e}")
        return []
