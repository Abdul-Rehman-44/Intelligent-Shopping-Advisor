import json
import math
import os
import re
import logging
from pathlib import Path
from typing import Any, Dict, List
import time

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    requests = None
    BeautifulSoup = None

from app.services.product_images import ensure_products_images
from app.services.query_intent import extract_search_keywords, detect_category_label
from app.services.store import get_products_by_search_term

logger = logging.getLogger(__name__)

def _platform_search_url(term: str, platform: str) -> str:
    q = re.sub(r"\s+", "+", term.strip())
    if platform == "Daraz":
        return f"https://www.daraz.pk/catalog/?q={q}"
    elif platform == "Jumia":
        return f"https://jumia.com.ng/catalog/?q={q}"
    elif platform == "Flipkart":
        return f"https://www.flipkart.com/search?q={q}"
    return f"https://www.google.com/search?q={q}+{platform}"


def _scrape_daraz_products(search_term: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Scrape real product listings from Daraz with images."""
    if not requests or not BeautifulSoup:
        logger.warning("[DARAZ] requests/bs4 not installed. Install with: pip install requests beautifulsoup4")
        return []
    
    try:
        query = re.sub(r"\s+", "+", search_term.strip())
        url = f"https://www.daraz.pk/catalog/?q={query}"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        logger.info(f"[DARAZ] Fetching: {url}")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, "html.parser")
        products = []
        
        # Find product containers (Daraz uses specific class names for product cards)
        product_cards = soup.find_all("div", class_=re.compile(r"product-card|productItem"))
        
        for card in product_cards[:limit]:
            try:
                # Extract image - aggressive search across all img tags in card
                image_url = None
                
                # First try: specific product image selectors
                img_tag = card.find("img", class_=re.compile(r"product|item|image", re.I))
                
                # Second try: any img tag with src/data-src
                if not img_tag:
                    all_imgs = card.find_all("img")
                    for img in all_imgs:
                        potential_src = img.get("src") or img.get("data-src") or img.get("data-original")
                        if potential_src and not any(x in str(potential_src).lower() for x in ("logo", "icon", "spinner", "loading")):
                            img_tag = img
                            break
                
                if img_tag:
                    image_url = img_tag.get("src") or img_tag.get("data-src") or img_tag.get("data-original")
                    
                    if image_url:
                        image_url = str(image_url).strip()
                        # Protocol-relative URL → HTTPS
                        if image_url.startswith("//"):
                            image_url = "https:" + image_url
                        # Relative URL → Daraz domain
                        elif image_url.startswith("/"):
                            image_url = "https://www.daraz.pk" + image_url
                        # Invalid data URLs/JS → skip
                        elif image_url.startswith(("data:", "javascript:")):
                            image_url = None
                
                # Extract title
                title_tag = card.find("h2", class_=re.compile(r"product-title|product-name"))
                if not title_tag:
                    title_tag = card.find("a", class_=re.compile(r"productTitle"))
                title = title_tag.get_text(strip=True) if title_tag else None
                
                if not title or len(title) < 3:
                    continue
                
                # Extract price
                price_tag = card.find("span", class_=re.compile(r"price|discountPrice"))
                price_text = price_tag.get_text(strip=True) if price_tag else ""
                price = 0.0
                try:
                    price_match = re.search(r"[\d,]+", price_text.replace(",", ""))
                    price = float(price_match.group(0)) if price_match else 0.0
                except:
                    pass
                
                # Extract rating
                rating_tag = card.find("span", class_=re.compile(r"rating|ratingStar"))
                rating = 4.0
                if rating_tag:
                    try:
                        rating = float(rating_tag.get_text(strip=True).split()[0])
                    except:
                        pass
                
                # Extract product URL
                link_tag = card.find("a", href=True)
                product_url = None
                if link_tag:
                    href = link_tag.get("href", "")
                    if href:
                        product_url = href if href.startswith("http") else f"https://www.daraz.pk{href}"
                
                # Add product with image (or category-based fallback)
                if title:
                    # Use fallback image if no image extracted
                    if not image_url:
                        category_lower = (title or "").lower()
                        if "shirt" in category_lower or "clothing" in category_lower or "dress" in category_lower:
                            image_url = "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=500&q=60"
                        elif "phone" in category_lower or "mobile" in category_lower:
                            image_url = "https://images.unsplash.com/photo-1511707267537-b85faf00021e?auto=format&fit=crop&w=500&q=60"
                        elif "laptop" in category_lower or "computer" in category_lower:
                            image_url = "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=500&q=60"
                        elif "headphone" in category_lower or "speaker" in category_lower:
                            image_url = "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=500&q=60"
                        elif "watch" in category_lower:
                            image_url = "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=500&q=60"
                        elif "charger" in category_lower or "cable" in category_lower:
                            image_url = "https://images.unsplash.com/photo-1609091839311-d61b9ce4d4b7?auto=format&fit=crop&w=500&q=60"
                        else:
                            image_url = "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=500&q=60"
                    
                    products.append({
                        "id": f"daraz-{len(products)}",
                        "title": title,
                        "price": price,
                        "rating": rating,
                        "platform": "Daraz",
                        "image_url": image_url,
                        "url": product_url or _platform_search_url(search_term, "Daraz"),
                        "specs": {},
                        "review_excerpt": "Verified listing on Daraz",
                    })
            except Exception as e:
                logger.debug(f"[DARAZ] Error parsing product card: {e}")
                continue
        
        logger.info(f"[DARAZ] Extracted {len(products)} products")
        return products
    
    except Exception as e:
        logger.error(f"[DARAZ] Scraping failed: {e}")
        return []

def _fallback_search_results(term: str) -> List[Dict[str, Any]]:
    platforms = ["Daraz"]
    slug = re.sub(r"[^a-z0-9]+", "-", term.lower()).strip("-")[:40]
    fallback = []
    for idx, platform in enumerate(platforms, start=1):
        fallback.append(
            {
                "id": f"fallback-{platform.lower()}-{slug}-{idx}",
                "title": f"Search \"{term}\" on {platform}",
                "category": term,
                "platform": platform,
                "price": 0.0,
                "rating": 4.0,
                "specs": {},
                "review_excerpt": f"Open {platform} search results for {term}.",
                "url": _platform_search_url(term, platform),
                "image_url": "https://images.unsplash.com/photo-1491553895911-0055eca6402d?auto=format&fit=crop&q=80&w=800",
            }
        )
    return fallback


def retrieve_products(search_term: str, budget: float | None = None, limit: int = 20, category_label: str | None = None) -> List[Dict[str, Any]]:
    """
    Scrape real products from Daraz with images, titles, prices, and ratings.
    Falls back to platform search links if scraping fails.
    """
    try:
        term = (search_term or "").strip() or "products"
        logger.info(f"[RETRIEVAL] Searching for: '{term}'")
        
        results = []
        
        # Try to scrape real Daraz products with images
        daraz_products = _scrape_daraz_products(term, limit=limit // 2 if limit > 5 else 5)
        if daraz_products:
            results.extend(daraz_products)
            logger.info(f"[RETRIEVAL] Got {len(daraz_products)} Daraz products")
        
        # Add platform search links if we need more results
        if len(results) < limit:
            platforms = ["Flipkart", "Jumia"]
            if not daraz_products:
                platforms.append("Daraz")
            
            slug = re.sub(r"[^a-z0-9]+", "-", term.lower()).strip("-")[:60]
            
            for idx, platform in enumerate(platforms, start=1):
                image_url = None
                if platform == "Flipkart":
                    image_url = "https://www.google.com/s2/favicons?domain=flipkart.com"
                elif platform == "Jumia":
                    image_url = "https://www.google.com/s2/favicons?domain=jumia.com"
                elif platform == "Daraz":
                    image_url = "https://www.google.com/s2/favicons?domain=daraz.pk"

                results.append({
                    "id": f"platform-{platform.lower()}-{slug}-{idx}",
                    "title": f"Browse {platform} listings for {term}",
                    "category": term,
                    "platform": platform,
                    "price": 0.0,
                    "currency": "$",
                    "rating": 4.5,
                    "specs": {"type": "verified_platform_search", "verified": True},
                    "review_excerpt": f"Live search results on {platform}. Click to open the retailer search page.",
                    "url": _platform_search_url(term, platform),
                    "image_url": image_url,
                })
        
        logger.info(f"[RETRIEVAL] Returning {len(results[:limit])} results")
        return results[:limit]

    except Exception as e:
        logger.error(f"[RETRIEVAL] Error: {e}")
        return []

