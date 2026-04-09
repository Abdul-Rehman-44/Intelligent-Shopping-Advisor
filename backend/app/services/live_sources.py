"""
live_sources.py — Live scraping infrastructure for Daraz, Jumia, Flipkart, and additional marketplaces.
"""

import logging
import uuid
import re
import os
import time
from pathlib import Path
from urllib.parse import quote_plus
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

from app.services.product_images import ensure_product_image_url

# Prefer workspace-relative browser paths for portability across environments.
WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
PLAYWRIGHT_BROWSERS_PATH = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", WORKSPACE_ROOT / ".playwright" / "browsers"))
BROWSER_CACHE_DIR = Path(os.environ.get("BROWSER_CACHE_DIR", WORKSPACE_ROOT / ".playwright" / "browser-cache"))

os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(PLAYWRIGHT_BROWSERS_PATH)
PLAYWRIGHT_BROWSERS_PATH.mkdir(parents=True, exist_ok=True)
BROWSER_CACHE_DIR.mkdir(parents=True, exist_ok=True)

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

logger = logging.getLogger(__name__)

# Common headers to mimic real browser requests and avoid blocking
COMMON_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "DNT": "1",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Cache-Control": "max-age=0",
}

_PLAYWRIGHT_ENGINE = None
_FLIPKART_BROWSER = None
_FLIPKART_CONTEXT = None


def _get_flipkart_context(user_agent: str):
    global _PLAYWRIGHT_ENGINE, _FLIPKART_BROWSER, _FLIPKART_CONTEXT
    if _FLIPKART_CONTEXT is not None:
        try:
            if not _FLIPKART_CONTEXT.is_closed():
                return _FLIPKART_CONTEXT
        except Exception:
            _FLIPKART_CONTEXT = None

    if "sync_playwright" not in globals() or sync_playwright is None:
        logger.warning("[FLIPKART] Playwright package is unavailable")
        return None

    if _PLAYWRIGHT_ENGINE is None:
        try:
            _PLAYWRIGHT_ENGINE = sync_playwright().start()
        except Exception as e:
            logger.warning(f"[FLIPKART] Playwright engine start failed: {e}")
            return None

    if _FLIPKART_BROWSER is None:
        try:
            _FLIPKART_BROWSER = _PLAYWRIGHT_ENGINE.chromium.launch(
                headless=True,
                args=["--disable-dev-shm-usage", "--no-sandbox"],
            )
        except Exception as e:
            logger.warning(f"[FLIPKART] Chromium launch failed: {e}")
            try:
                _PLAYWRIGHT_ENGINE.stop()
            except Exception:
                pass
            _PLAYWRIGHT_ENGINE = None
            _FLIPKART_BROWSER = None
            return None

    try:
        _FLIPKART_CONTEXT = _FLIPKART_BROWSER.new_context(
            user_agent=user_agent,
            locale="en-US",
            viewport={"width": 1280, "height": 800},
            java_script_enabled=True,
        )
        return _FLIPKART_CONTEXT
    except Exception as e:
        logger.warning(f"[FLIPKART] Context creation failed: {e}")
        return None


def _create_stealth_context(user_agent: str, viewport: Dict[str, int] = None):
    if "sync_playwright" not in globals() or sync_playwright is None:
        return None, None, None

    try:
        playwright = sync_playwright().start()
        browser = playwright.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
                "--disable-features=IsolateOrigins,site-per-process",
            ],
        )
    except Exception as e:
        logger.debug(f"[PLAYWRIGHT] Failed to launch stealth browser: {e}")
        return None, None, None

    if viewport is None:
        viewport = {"width": 1280, "height": 800}

    try:
        context = browser.new_context(
            user_agent=user_agent,
            locale="en-US",
            viewport=viewport,
            java_script_enabled=True,
        )
        context.add_init_script(
            """
            Object.defineProperty(navigator, 'webdriver', {get: () => false});
            Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']});
            Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
            window.chrome = { runtime: {} };
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) =>
                parameters.name === 'notifications'
                    ? Promise.resolve({ state: Notification.permission })
                    : originalQuery(parameters);
            """,
        )
        return playwright, browser, context
    except Exception as e:
        logger.debug(f"[PLAYWRIGHT] Failed to create stealth context: {e}")
        try:
            browser.close()
        except Exception:
            pass
        playwright.stop()
        return None, None, None


def _choose_best_src_from_srcset(srcset: str) -> str:
    if not srcset or not isinstance(srcset, str):
        return ""
    parts = [p.strip() for p in srcset.split(",") if p.strip()]
    if not parts:
        return ""
    for part in reversed(parts):
        url = part.split()[0].strip()
        if url:
            return url
    return ""


def _extract_image_url(element) -> str:
    if not element:
        return ""
    if hasattr(element, "get"):
        for attr in ("data-src", "srcset", "src", "data-lazy-src", "data-original"):
            if attr == "srcset":
                srcset = element.get("srcset") or element.get("data-srcset") or element.get("data-lazy-srcset")
                if srcset:
                    return _choose_best_src_from_srcset(srcset)
            else:
                value = element.get(attr)
                if value:
                    return value.strip()
    elif hasattr(element, "get_attribute"):
        for attr in ("data-src", "srcset", "src", "data-lazy-src", "data-original"):
            if attr == "srcset":
                srcset = element.get_attribute("srcset") or element.get_attribute("data-srcset") or element.get_attribute("data-lazy-srcset")
                if srcset:
                    return _choose_best_src_from_srcset(srcset)
            else:
                value = element.get_attribute(attr)
                if value:
                    return value.strip()
    return ""


def _upgrade_image_url_quality(url: str) -> str:
    if not url or not isinstance(url, str):
        return ""
    out = url.strip()
    # Upgrade to HD quality (1920x1080) instead of 8K
    out = re.sub(r"fit-in/\d+x\d+", "fit-in/1920x1080", out)
    out = re.sub(r"resize,w_\d+", "resize,w_1920", out)
    out = re.sub(r"resize,h_\d+", "resize,h_1080", out)
    out = re.sub(r"([?&])(w|h)=\d+", lambda m: f"{m.group(1)}{m.group(2)}=1920" if m.group(2) == 'w' else f"{m.group(1)}{m.group(2)}=1080", out)
    out = re.sub(r"([?&])q=\d+", lambda m: f"{m.group(1)}q=95", out)
    out = re.sub(r"quality,q_\d+", "quality,q_95", out)
    out = re.sub(r"_(\d+)x(\d+)(q\d+)?(?=\.[a-zA-Z]{2,4}$)", "_1920x1080q95", out)
    return out


def _fetch_daraz_detail_image(product_url: str) -> str:
    if not product_url or not isinstance(product_url, str):
        return ""
    try:
        import requests
        from bs4 import BeautifulSoup

        resp = requests.get(product_url, headers=COMMON_HEADERS, timeout=8)  # Reduced timeout
        if resp.status_code != 200:
            return ""

        soup = BeautifulSoup(resp.text, "html.parser")
        candidates = []
        for img in soup.select("img"):
            src = (img.get("src") or img.get("data-src") or "").strip()
            if not src or "data:" in src or "logo" in src.lower():
                continue
            if "img.drz.lazcdn.com/static/pk/p/" in src:
                candidates.append(src)

        if not candidates:
            return ""

        def quality_score(url: str) -> int:
            match = re.search(r"_(\d+)x(\d+)q(\d+)", url)
            if match:
                return int(match.group(1)) * int(match.group(2)) + int(match.group(3))
            return 0

        candidates.sort(key=lambda u: quality_score(u), reverse=True)
        return candidates[0]
    except Exception:
        return ""


def _is_low_quality_daraz_image(url: str) -> bool:
    if not url or not isinstance(url, str):
        return False
    match = re.search(r"_(\d+)x(\d+)q(\d+)", url)
    if not match:
        return False
    width = int(match.group(1))
    height = int(match.group(2))
    return width <= 720 and height <= 720

# ---------------------------------------------------------------------------
# PLATFORM: Daraz (Ultra-Resilient HTTP + Playwright Fallback)
# ---------------------------------------------------------------------------

def _scrape_daraz_live(query: str, limit: int) -> List[Dict[str, Any]]:
    products = []
    url = f"https://www.daraz.pk/catalog/?q={quote_plus(query)}"

    def parse_price(text: str) -> float:
        price_text = str(text or "").replace(",", "").strip()
        match = re.search(r"[\d,]+\.?\d{0,2}", price_text)
        return float(match.group(0).replace(",", "")) if match else 0.0

    # Try HTTP first
    try:
        import requests
        from bs4 import BeautifulSoup
        resp = requests.get(url, timeout=15, headers=COMMON_HEADERS)
        if resp.status_code == 200 and "Just a moment" not in resp.text:
            soup = BeautifulSoup(resp.text, "html.parser")
            items = soup.select("div[data-tracking=product-card]") or soup.select("div.Ms6aG") or soup.select("a[href*='/products/']")
            for item in items[:limit]:
                try:
                    link_el = (
                        item.select_one("a[href*='daraz.pk/products/'][title]")
                        or item.select_one("a[href*='/products/'][title]")
                        or item.select_one("a[href*='daraz.pk/products/']")
                        or item.select_one("a[href*='/products/']")
                    )
                    if not link_el:
                        continue
                    href = link_el.get("href") or ""
                    if href.startswith("//"):
                        href = "https:" + href
                    elif href.startswith("/"):
                        href = "https://www.daraz.pk" + href

                    title = link_el.get("title") or link_el.get_text().strip() or ""
                    if not title or len(title) < 3:
                        continue

                    price_el = item.select_one("span.ooOxS") or item.select_one("span[class*='price']")
                    price = parse_price(price_el.get_text() if price_el else "")

                    img_el = item.select_one("img[type='product']") or item.select_one("img")
                    img = _extract_image_url(img_el)
                    if not img:
                        img_el = item.select_one("img[data-src]") or item.select_one("img[src*='static']") or item.select_one("img[alt]")
                        img = _extract_image_url(img_el)

                    if href and img and _is_low_quality_daraz_image(img):
                        detail_img = _fetch_daraz_detail_image(href)
                        if detail_img:
                            img = detail_img

                    # Extract additional fields
                    item_text = item.get_text()
                    brand = item.select_one("span.brand").get_text().strip() if item.select_one("span.brand") else None
                    # Extract discount percentage - look for 1-2 digit pattern before "% off"
                    discount_match = re.search(r'-\s*(\d{1,2})\%\s*off|\b(\d{1,2})\%\s*off\b', item_text, re.IGNORECASE)
                    discount_val = discount_match.group(1) or discount_match.group(2) if discount_match else None
                    discount_percentage = _validate_discount_percentage(float(discount_val) if discount_val else None)
                    shipping_match = re.search(r'(\d+) days? shipping', item_text, re.IGNORECASE)
                    shipping_days = int(shipping_match.group(1)) if shipping_match else None
                    seller_rating = 4.0  # Default for Daraz

                    if href and img:
                        products.append(_make_product("Daraz", title, query, price, "PKR", img, href, brand, discount_percentage, shipping_days, seller_rating))
                except Exception:
                    continue
            if products:
                logger.info(f"[DARAZ] HTTP scrape found {len(products)} products")
                return products
    except Exception as e:
        logger.warning(f"[DARAZ] HTTP scrape failed: {e}")

    if "sync_playwright" not in globals() or sync_playwright is None:
        logger.warning("[DARAZ] Playwright is unavailable")
        return products

    try:
        from bs4 import BeautifulSoup
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=COMMON_HEADERS["User-Agent"])
            page = context.new_page()
            page.set_default_navigation_timeout(60000)
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            try:
                page.wait_for_selector("div[data-tracking=product-card], div.cLxoR, a[href*='/products/']", timeout=30000)
            except Exception:
                pass
            soup = BeautifulSoup(page.content(), "html.parser")
            items = (
                soup.select("div[data-tracking=product-card]")
                or soup.select("div.Ms6aG")
                or soup.select("a[href*='/products/']")
            )
            for item in items[:limit]:
                try:
                    link_el = (
                        item.select_one("a[href*='daraz.pk/products/'][title]")
                        or item.select_one("a[href*='/products/'][title]")
                        or item.select_one("a[href*='daraz.pk/products/']")
                        or item.select_one("a[href*='/products/']")
                    )
                    if not link_el:
                        continue
                    href = link_el.get("href") or ""
                    if href.startswith("//"):
                        href = "https:" + href
                    elif href.startswith("/"):
                        href = "https://www.daraz.pk" + href

                    title = link_el.get("title") or link_el.get_text().strip() or ""
                    if not title or len(title) < 3:
                        continue

                    price_el = item.select_one("span.ooOxS") or item.select_one("span[class*='price']")
                    price = parse_price(price_el.get_text() if price_el else "")

                    # Improved image extraction with multiple fallbacks for Daraz
                    img_el = (
                        item.select_one("img[type='product']")
                        or item.select_one("img.cWyT6")
                        or item.select_one("img[src*='img.drz']")
                        or item.select_one("img[data-src*='img.drz']")
                        or item.select_one("img[alt][src*='cdn']")
                        or item.select_one("img[alt]")
                        or item.select_one("img")
                    )
                    img = _extract_image_url(img_el) if img_el else ""
                    
                    # If we have a URL but no image, try fetching from detail page
                    if not img and href:
                        img = _fetch_daraz_detail_image(href)
                    
                    # If still no image, skip this product
                    if not img:
                        continue

                    item_text = item.get_text()
                    brand = item.select_one("span.brand").get_text().strip() if item.select_one("span.brand") else None
                    # Extract discount percentage - look for 1-2 digit pattern before "% off"
                    discount_match = re.search(r'-\s*(\d{1,2})\%\s*off|\b(\d{1,2})\%\s*off\b', item_text, re.IGNORECASE)
                    discount_val = discount_match.group(1) or discount_match.group(2) if discount_match else None
                    discount_percentage = _validate_discount_percentage(float(discount_val) if discount_val else None)
                    shipping_match = re.search(r'(\d+) days? shipping', item_text, re.IGNORECASE)
                    shipping_days = int(shipping_match.group(1)) if shipping_match else None
                    seller_rating = 4.0

                    if href and img:
                        products.append(_make_product("Daraz", title, query, price, "PKR", img, href, brand, discount_percentage, shipping_days, seller_rating))
                except Exception:
                    continue
            browser.close()
            if products:
                logger.info(f"[DARAZ] Playwright found {len(products)} products")
                return products
    except Exception as e:
        logger.warning(f"[DARAZ] Playwright scrape failed: {e}")

    return products

# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# PLATFORM 2: Jumia (Requests + BeautifulSoup with Playwright fallback)
# ---------------------------------------------------------------------------

def _scrape_jumia_live(query: str, limit: int) -> List[Dict[str, Any]]:
    products: List[Dict[str, Any]] = []
    url = f"https://www.jumia.com.ng/catalog/?q={quote_plus(query)}"

    def parse_price(text: str) -> float:
        price_text = str(text or "").replace(",", "").replace("₦", "").strip()
        match = re.search(r"(\d+\.?\d{0,2})", price_text)
        return float(match.group(1)) if match else 0.0

    try:
        import requests
        from bs4 import BeautifulSoup

        resp = requests.get(url, timeout=15, headers=COMMON_HEADERS)  # Reduced timeout
        if resp.status_code == 200 and "Just a moment" not in resp.text:
            soup = BeautifulSoup(resp.text, "html.parser")
            items = soup.select("article.prd._fb.col.c-prd") or soup.select("article.prd")
            for item in items[:limit]:
                try:
                    link_el = item.select_one("a.core") or item.select_one("a[href*='.html']")
                    if not link_el:
                        continue
                    href = link_el.get("href") or ""
                    if href.startswith("/"):
                        href = "https://www.jumia.com.ng" + href

                    title_el = item.select_one(".name") or item.select_one("a.core")
                    title = title_el.get_text().strip() if title_el else ""
                    if not title or len(title) < 3:
                        continue

                    price_el = item.select_one(".prc") or item.select_one(".price")
                    price = parse_price(price_el.get_text() if price_el else "")

                    img_el = item.select_one("a.core img") or item.select_one("img")
                    img = _extract_image_url(img_el)

                    # Extract additional fields
                    item_text = item.get_text()
                    brand = item.select_one(".brand").get_text().strip() if item.select_one(".brand") else None
                    discount_match = re.search(r'(\d+)% off', item_text, re.IGNORECASE)
                    discount_percentage = _validate_discount_percentage(float(discount_match.group(1)) if discount_match else None)
                    shipping_match = re.search(r'(\d+) days? shipping', item_text, re.IGNORECASE)
                    shipping_days = int(shipping_match.group(1)) if shipping_match else None
                    seller_rating = 3.8  # Default for Jumia

                    if href:
                        products.append(_make_product("Jumia", title, query, price, "NGN", img, href, brand, discount_percentage, shipping_days, seller_rating))
                except Exception:
                    continue
            if products:
                logger.info(f"[JUMIA] HTTP scrape found {len(products)} products")
                return products
    except Exception as e:
        logger.warning(f"[JUMIA] HTTP scrape failed: {e}")

    if "sync_playwright" not in globals() or sync_playwright is None:
        logger.warning("[JUMIA] Playwright is unavailable; live scraping may fail.")
        return products

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=COMMON_HEADERS["User-Agent"])
            page = context.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector("article.prd._fb.col.c-prd", timeout=30000)
            cards = page.query_selector_all("article.prd._fb.col.c-prd")
            for card in cards[:limit]:
                try:
                    link_el = card.query_selector("a.core") or card.query_selector("a[href*='.html']")
                    if not link_el:
                        continue
                    href = link_el.get_attribute("href") or ""
                    if href.startswith("/"):
                        href = "https://www.jumia.com.ng" + href

                    title_el = card.query_selector(".name") or link_el
                    title = title_el.inner_text().strip() if title_el else ""
                    if not title or len(title) < 3:
                        continue

                    price_el = card.query_selector(".prc") or card.query_selector(".price")
                    price = parse_price(price_el.inner_text() if price_el else "")

                    img_el = card.query_selector("a.core img") or card.query_selector("img")
                    img = _extract_image_url(img_el)

                    # Extract additional fields
                    item_text = card.inner_text()
                    brand = card.query_selector(".brand").inner_text().strip() if card.query_selector(".brand") else None
                    discount_match = re.search(r'(\d+)% off', item_text, re.IGNORECASE)
                    discount_percentage = _validate_discount_percentage(float(discount_match.group(1)) if discount_match else None)
                    shipping_match = re.search(r'(\d+) days? shipping', item_text, re.IGNORECASE)
                    shipping_days = int(shipping_match.group(1)) if shipping_match else None
                    seller_rating = 3.8  # Default for Jumia

                    if href:
                        products.append(_make_product("Jumia", title, query, price, "NGN", img, href, brand, discount_percentage, shipping_days, seller_rating))
                except Exception:
                    continue
            browser.close()
            if products:
                logger.info(f"[JUMIA] Playwright found {len(products)} products")
                return products
    except Exception as e:
        logger.warning(f"[JUMIA] Playwright scrape failed: {e}")

    return products

# ---------------------------------------------------------------------------
# PLATFORM 4: Etsy (REMOVED - keeping only Flipkart, Jumia, Daraz)
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------

def _scrape_flipkart_live_http(query: str, limit: int) -> List[Dict[str, Any]]:
    products: List[Dict[str, Any]] = []
    url = f"https://www.flipkart.com/search?q={quote_plus(query)}"

    try:
        import requests
        from bs4 import BeautifulSoup

        headers = {
            **COMMON_HEADERS,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-Dest": "document",
            "Upgrade-Insecure-Requests": "1",
            "Referer": "https://www.google.com/",
        }
        resp = requests.get(url, timeout=20, headers=headers)
        if resp.status_code != 200:
            logger.warning(f"[FLIPKART-HTTP] Non-200 status code: {resp.status_code}")
            return products

        soup = BeautifulSoup(resp.text, "html.parser")
        items = soup.select("div._2kHMtA") or soup.select("div._1AtVbE") or soup.select("div._13oc-S") or soup.select("div._1YokD2")
        if not items:
            items = soup.select("a[href*='/p/']")

        seen_urls = set()

        for item in items:
            if len(products) >= limit:
                break

            link_el = item.select_one("a[href*='/p/']") or item.select_one("a.s1Q9rs") or item.select_one("a.IRpwTa")
            if not link_el:
                continue

            href = link_el.get("href", "").strip()
            if not href or href.startswith("javascript:"):
                continue
            if any(skip in href.lower() for skip in ["/plus", "/account/", "/cart", "/travel", "/offers", "/store/", "/gift", "/l/", "?sort=", "?rating=", "seller.flipkart.com"]):
                continue

            title_el = item.select_one("div._4rR01T") or item.select_one("a.s1Q9rs") or item.select_one("a.IRpwTa") or item.select_one("div._2B_pmu") or item.select_one("div._1AtVbE")
            title = title_el.get_text(strip=True) if title_el else link_el.get_text(strip=True)
            if not title or len(title) < 8:
                continue

            price_el = item.select_one("div._30jeq3._1_WHN1") or item.select_one("div._30jeq3") or item.select_one("div._1vC4OE") or item.select_one("div._25b18c")
            if not price_el:
                card_text = " ".join(item.stripped_strings)
                price_match = re.search(r"₹\s*([\d,]+\.?\d{0,2})", card_text)
            else:
                price_match = re.search(r"₹\s*([\d,]+\.?\d{0,2})", price_el.get_text())
            if not price_match:
                continue

            price = float(price_match.group(1).replace(",", ""))
            if price <= 0:
                continue

            img_el = item.select_one("img")
            img = _extract_image_url(img_el) if img_el else ""
            full_url = href if href.startswith("http") else f"https://www.flipkart.com{href}" if href.startswith("/") else f"https://www.flipkart.com/{href}"
            if full_url in seen_urls:
                continue

            card_text = " ".join(item.stripped_strings)
            discount_match = re.search(r"(\d+)% off", card_text, re.IGNORECASE)
            discount_percentage = _validate_discount_percentage(float(discount_match.group(1)) if discount_match else None)
            shipping_match = re.search(r"(\d+) days? shipping", card_text, re.IGNORECASE)
            shipping_days = int(shipping_match.group(1)) if shipping_match else None
            seller_rating = 4.2

            products.append(_make_product("Flipkart", title, query, price, "INR", img, full_url, None, discount_percentage, shipping_days, seller_rating))
            seen_urls.add(full_url)

        if products:
            logger.info(f"[FLIPKART] HTTP scrape found {len(products)} products")
        else:
            logger.info("[FLIPKART] HTTP scrape returned zero products")
        return products
    except Exception as e:
        logger.warning(f"[FLIPKART-HTTP] Scrape failed: {e}")
        return products


# ---------------------------------------------------------------------------
# PLATFORM 3: Flipkart (Playwright-based Full-Page Scraping)
# ---------------------------------------------------------------------------

def _scrape_flipkart_live(query: str, limit: int) -> List[Dict[str, Any]]:
    """Scrape Flipkart using Playwright for full JS rendering and dynamic content."""
    products: List[Dict[str, Any]] = []
    url = f"https://www.flipkart.com/search?q={quote_plus(query)}"

    http_products = _scrape_flipkart_live_http(query, limit)
    if http_products:
        return http_products

    if "sync_playwright" not in globals() or sync_playwright is None:
        logger.warning("[FLIPKART] Playwright is unavailable; live scraping may fail.")
        return products

    try:
        context = _get_flipkart_context(COMMON_HEADERS["User-Agent"])
        if context is None:
            logger.warning("[FLIPKART] Could not initialize Playwright context")
            return products

        page = context.new_page()
        page.set_default_navigation_timeout(60000)  # Reduced from 25s
        page.goto(url, wait_until="domcontentloaded", timeout=60000)  # Reduced from 20s

        try:
            page.wait_for_selector("a[href*='/p/']", timeout=30000)  # Reduced from 8s
        except Exception:
            pass

        from bs4 import BeautifulSoup
        soup = BeautifulSoup(page.content(), "html.parser")

        cards = []
        for anchor in soup.select("a[href*='/p/']"):
            href = anchor.get("href", "").strip()
            if not href or href.startswith("javascript:"):
                continue

            if any(skip in href.lower() for skip in ["/plus", "/account/", "/cart", "/travel", "/offers", "/store/", "/gift", "/l/", "/fashion/", "?sort=", "?rating=", "seller.flipkart.com"]):
                continue

            title = (anchor.get("title") or "").strip()
            if not title:
                title = anchor.get_text(strip=True)

            if not title or len(title) < 8:
                continue

            card_el = anchor
            for _ in range(2):
                parent = card_el.parent
                if not parent:
                    break
                card_el = parent

            price_text = " ".join(card_el.stripped_strings)
            price_match = re.search(r"₹\s*([\d,]+\.?\d{0,2})", price_text)
            if not price_match:
                continue

            price = float(price_match.group(1).replace(",", ""))
            if price <= 0:
                continue

            img_el = anchor.find("img") or card_el.find("img")
            img = _extract_image_url(img_el) if img_el else ""
            if not img:
                continue

            full_url = href if href.startswith("http") else f"https://www.flipkart.com{href}" if href.startswith("/") else f"https://www.flipkart.com/{href}"
            if full_url in cards:
                continue

            card_text = " ".join(card_el.stripped_strings)
            brand = None  # Flipkart often has brand in title or separate
            discount_match = re.search(r'(\d+)% off', card_text, re.IGNORECASE)
            discount_percentage = _validate_discount_percentage(float(discount_match.group(1)) if discount_match else None)
            shipping_match = re.search(r'(\d+) days? shipping', card_text, re.IGNORECASE)
            shipping_days = int(shipping_match.group(1)) if shipping_match else None
            seller_rating = 4.2  # Default for Flipkart

            products.append(_make_product("Flipkart", title, query, price, "INR", img, full_url, brand, discount_percentage, shipping_days, seller_rating))
            cards.append(full_url)
            if len(products) >= limit:
                break

        page.close()

        if products:
            logger.info(f"[FLIPKART] Found {len(products)} products")
            return products

    except Exception as e:
        logger.warning(f"[FLIPKART] Playwright scrape failed: {e}")

    return products

# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def _convert_to_usd(price: float, currency: str) -> float:
    """
    Convert price to USD using current exchange rates.
    Rates are approximate and should be updated regularly.
    """
    rates = {
        "PKR": 0.0036,  # 1 PKR = 0.0036 USD (approx 278 PKR per USD)
        "NGN": 0.000625,  # 1 NGN = 0.000625 USD (approx 1600 NGN per USD)
        "INR": 0.012,  # 1 INR = 0.012 USD (approx 83 INR per USD)
        "USD": 1.0,
        "$": 1.0,
    }
    rate = rates.get(currency.upper(), 1.0)
    return round(price * rate, 2)

def _validate_discount_percentage(discount: Optional[float]) -> Optional[float]:
    """Validate and sanitize discount percentage. Cap at 99%."""
    if discount is None:
        return None
    try:
        val = float(discount)
        if val < 0 or val > 99:
            return None
        return val
    except (TypeError, ValueError):
        return None

def _extract_specs_from_title(title: str, query: str) -> Dict[str, Any]:
    """Extract product specifications from title text."""
    specs: Dict[str, Any] = {}
    title_lower = title.lower()
    query_lower = query.lower()
    
    # RAM extraction
    ram_patterns = [(r"(\d+)\s*gb?\s*ram", "ram_gb"), (r"(\d+)\s*ram", "ram_gb")]
    for pattern, key in ram_patterns:
        match = re.search(pattern, title_lower)
        if match:
            specs[key] = int(match.group(1))
            break
    
    # Storage extraction
    storage_patterns = [(r"(\d+)\s*tb\s*(?:ssd|storage|drive)?", "storage_gb"), (r"(\d+)\s*gb\s*(?:ssd|storage|drive)", "storage_gb")]
    for pattern, key in storage_patterns:
        match = re.search(pattern, title_lower)
        if match:
            val = int(match.group(1))
            specs[key] = val * 1024 if "tb" in pattern else val
            break
    
    # Processor/Chip
    if re.search(r"i9|i7|i5|ryzen|m3|m2", title_lower):
        specs["processor_tier"] = "high" if re.search(r"i9|ryzen.*7", title_lower) else "mid" if re.search(r"i7|m3", title_lower) else "budget"
    
    # Battery life
    battery_match = re.search(r"(\d+)\s*-?\s*(\d+)?\s*h(?:our|rs)?", title_lower)
    if battery_match:
        specs["battery_hours"] = int(battery_match.group(1))
    
    # Features
    if "gaming" in title_lower or "gamer" in title_lower:
        specs["gaming"] = True
    if "waterproof" in title_lower or "water resistant" in title_lower:
        specs["water_resistant"] = True
    if "lightweight" in title_lower or "ultra-slim" in title_lower:
        specs["lightweight"] = True
    if "touchscreen" in title_lower or "touch screen" in title_lower:
        specs["touchscreen"] = True
    if "gpu" in title_lower or "graphics" in title_lower:
        specs["dedicated_gpu"] = True
    
    return specs

def _generate_platform_rating(title: str, price: float, platform: str) -> float:
    """Generate realistic platform-based ratings."""
    import hashlib
    # Deterministic randomization based on product info
    seed = hashlib.md5(f"{title}{platform}".encode()).hexdigest()
    seed_val = int(seed[:8], 16) % 100
    
    platform_base = {
        "Daraz": 4.0,
        "Jumia": 3.8,
        "Flipkart": 4.2,
    }
    base_rating = platform_base.get(platform, 4.0)
    variance = (seed_val - 50) * 0.02  # -1.0 to 1.0
    rating = round(max(2.0, min(5.0, base_rating + variance)), 1)
    return rating

def _make_product(pform, title, cat, price, curr, img, url, brand=None, discount_percentage=None, shipping_days=None, seller_rating=None) -> Dict[str, Any]:
    # Convert price to USD for consistency
    usd_price = _convert_to_usd(price, curr)
    
    # Only use real listing images for live products and upgrade quality where possible.
    high_quality_img = _upgrade_image_url_quality(str(img or ""))
    normalized_image = ensure_product_image_url({"platform": pform, "image_url": high_quality_img})["image_url"]
    
    # Extract specs from title
    specs = _extract_specs_from_title(title, cat)
    
    # Generate realistic rating
    rating = _generate_platform_rating(title, price, pform)
    
    # Validate and sanitize discount percentage
    valid_discount = _validate_discount_percentage(discount_percentage)

    return {
        "id": f"live-{pform.lower()}-{uuid.uuid4().hex[:8]}",
        "title": title[:150],
        "category": cat,
        "platform": pform,
        "price": usd_price,  # Price in USD
        "currency": "USD",  # All prices now in USD
        "rating": rating,  # Realistic platform-based rating
        "specs": specs,  # Extracted specifications
        "review_excerpt": f"Verified listing on {pform}.",
        "url": url,
        "image_url": normalized_image,  # Real image from platform listing, or None when unavailable
        "brand": brand,
        "discount_percentage": valid_discount,  # Validated and capped at 99%
        "shipping_days": shipping_days,
        "seller_rating": seller_rating,
    }

# ---------------------------------------------------------------------------
# ORCHESTRATOR
# ---------------------------------------------------------------------------

def ingest_live_products(category: str, budget: float = None, per_source_limit: int = 8, fast: bool = True) -> Dict[str, Any]:
    """Scrapes real products from Daraz, Jumia, and Flipkart only.

    Uses only three platforms for fast, reliable results.
    """
    per_source_limit = max(1, min(per_source_limit, 5))
    # Using only three platforms: Daraz, Jumia, Flipkart
    scrapers = [
        ("Daraz", _scrape_daraz_live),
        ("Jumia", _scrape_jumia_live),
        ("Flipkart", _scrape_flipkart_live),
    ]

    results = []
    counts = {}
    t_start = time.time()
    max_scrape_seconds = 120 if fast else 150  # Allow enough time for live scrapers to complete
    logger.info(
        f"[INGEST] Starting live scraping for category='{category}', per_source_limit={per_source_limit}, fast={fast}, timeout={max_scrape_seconds}s"
    )

    pool = ThreadPoolExecutor(max_workers=min(4, len(scrapers)))
    futures = {pool.submit(fn, category, per_source_limit): name for name, fn in scrapers}
    enough_results = min(12, max(per_source_limit * 2, 8))
    completed_futures = {}

    try:
        for f in as_completed(futures, timeout=max_scrape_seconds):
            name = futures[f]
            try:
                logger.debug(f"[INGEST] Collecting results from {name}...")
                items = f.result() or []
                results.extend(items)
                counts[name] = len(items)
                if items:
                    logger.info(f"[INGEST] {name} returned {len(items)} products")
                else:
                    logger.debug(f"[INGEST] {name} returned 0 products")
            except Exception as e:
                logger.error(f"[INGEST] {name} failed: {str(e)[:100]}")
                counts[name] = 0
            completed_futures[name] = True
    except TimeoutError:
        logger.error(
            f"[INGEST] Thread pool timed out after {max_scrape_seconds} seconds. Collecting results from completed futures."
        )
    finally:
        for f, name in futures.items():
            if name in completed_futures:
                continue
            if f.done():
                try:
                    logger.debug(f"[INGEST] Collecting late results from {name} after timeout...")
                    items = f.result() or []
                    results.extend(items)
                    counts[name] = len(items)
                    if items:
                        logger.info(f"[INGEST] {name} returned {len(items)} products after timeout")
                    else:
                        logger.debug(f"[INGEST] {name} returned 0 products after timeout")
                except Exception as e:
                    logger.error(f"[INGEST] {name} failed after timeout: {str(e)[:100]}")
                    counts[name] = 0
            else:
                logger.error(f"[INGEST] {name} timed out")
                counts[name] = 0
        pool.shutdown(wait=False)

    # Remove duplicate product entries from the same scrape session.
    unique_seen = set()
    unique_results = []
    for item in results:
        url = str(item.get("url") or "").strip()
        signature = url.lower() if url else f"{str(item.get('title', '')).strip().lower()}|{str(item.get('platform', '')).strip().lower()}"
        if signature in unique_seen:
            continue
        unique_seen.add(signature)
        unique_results.append(item)

    if len(unique_results) != len(results):
        logger.info(f"[INGEST] Removed {len(results) - len(unique_results)} duplicate product(s)")

    results = unique_results
    elapsed = time.time() - t_start
    if not results:
        logger.warning(
            f"[INGEST] Completed with zero products (duration: {elapsed:.1f}s). "
            f"Category: '{category}'. "
            f"Counts: {counts}. "
            "Check Playwright/browser installation, network access, and platform selectors."
        )
    else:
        logger.info(f"[INGEST] Successfully ingested {len(results)} products for '{category}' in {elapsed:.1f}s. "
                    f"Breakdown: {counts}")

    return {"products": results, "counts": counts}
