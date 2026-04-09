"""Normalize scraped image URLs. No random stock photos — only real listing images or None."""

from __future__ import annotations

from typing import Any, Dict, Optional

# Retailer origins used to resolve relative image paths from HTML.
_PLATFORM_ORIGINS: dict[str, str] = {
    "Amazon": "https://www.amazon.com",
    "Walmart": "https://www.walmart.com",
    "AliExpress": "https://www.aliexpress.com",
    "eBay": "https://www.ebay.com",
    "Etsy": "https://www.etsy.com",
    "Daraz": "https://www.daraz.pk",
    "Jumia": "https://www.jumia.com.ng",
    "Flipkart": "https://www.flipkart.com",
}


def _choose_best_src_from_srcset(srcset: str) -> Optional[str]:
    if not srcset or not isinstance(srcset, str):
        return None
    candidates = [part.strip().split()[0] for part in srcset.split(",") if part.strip()]
    return candidates[-1] if candidates else None


def normalize_image_url(src: Optional[str], platform: str) -> Optional[str]:
    if not src or not isinstance(src, str):
        return None
    s = src.strip()
    if not s or s.startswith("data:") or s.lower().startswith("javascript:"):
        return None
    lowered = s.lower()
    if any(x in lowered for x in ("icon", "logo", "sprite", "pixel", "1x1", "spacer")):
        return None

    if " srcset=" in s or "," in s and "http" in s:
        best = _choose_best_src_from_srcset(s)
        if best:
            s = best.strip()

    if s.startswith("//"):
        return f"https:{s}"
    if s.startswith("http://") or s.startswith("https://"):
        return s

    origin = _PLATFORM_ORIGINS.get(platform)
    if not origin:
        return None
    if s.startswith("/"):
        return f"{origin.rstrip('/')}{s}"
    return f"{origin.rstrip('/')}/{s.lstrip('/')}"


def ensure_product_image_url(product: Dict[str, Any]) -> Dict[str, Any]:
    """Keep real listing image URLs; normalize relative URLs."""
    out = dict(product)
    platform = str(out.get("platform", ""))

    raw = out.get("image_url")
    normalized: Optional[str] = None
    if raw:
        s = str(raw).strip()
        # Accept all HTTP(S) URLs as-is
        if s.startswith("http://") or s.startswith("https://"):
            normalized = s
        # Handle protocol-relative URLs
        elif s.startswith("//"):
            normalized = f"https:{s}"
        # Handle relative URLs
        else:
            normalized = normalize_image_url(s, platform)

    if normalized and (normalized.startswith("http://") or normalized.startswith("https://")):
        out["image_url"] = normalized
    else:
        # Only clear if we can't normalize - don't default to None for valid URLs
        if not out.get("image_url"):
            out["image_url"] = None
    return out


def ensure_products_images(products: list[Dict[str, Any]]) -> list[Dict[str, Any]]:
    return [ensure_product_image_url(p) for p in products]
