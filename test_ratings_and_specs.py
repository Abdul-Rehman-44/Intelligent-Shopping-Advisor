#!/usr/bin/env python3

import sys
sys.path.append('.')

from app.services.live_sources import (
    _scrape_daraz_live,
    _scrape_jumia_live,
    _scrape_flipkart_live,
)

SEARCH_QUERY = "laptop"
PER_SOURCE_LIMIT = 2

print("=" * 100)
print("PRODUCT RATINGS & SPECIFICATIONS TEST")
print("=" * 100)

scrapers = [
    ("Daraz", _scrape_daraz_live),
    ("Jumia", _scrape_jumia_live),
    ("Flipkart", _scrape_flipkart_live),
]

for platform, scraper_fn in scrapers:
    print(f"\n{platform.upper()}")
    print("-" * 100)
    try:
        products = scraper_fn(SEARCH_QUERY, PER_SOURCE_LIMIT) or []
        for idx, product in enumerate(products, 1):
            print(f"\n  Product {idx}:")
            print(f"    Title:    {product['title'][:80]}")
            print(f"    Rating:   ⭐ {product['rating']}/5")
            print(f"    Price:    ${product['price']:.2f}")
            print(f"    Specs:    {product.get('specs', {})}")
            print(f"    Platform: {product['platform']}")
    except Exception as e:
        print(f"  Error: {e}")

print("\n" + "=" * 100)
print("TEST COMPLETE")
print("=" * 100)
