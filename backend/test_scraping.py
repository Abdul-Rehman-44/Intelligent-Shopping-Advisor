#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.services.live_sources import _scrape_daraz_live, _scrape_jumia_live, _scrape_flipkart_live

def test_platform(platform_name, scrape_func, query="laptop", limit=3):
    print(f"\n=== Testing {platform_name} ===")
    try:
        products = scrape_func(query, limit)
        print(f"Found {len(products)} products")
        for i, p in enumerate(products[:3], 1):
            title = p['title'][:60].encode('ascii', 'replace').decode('ascii')
            image_url = (p.get('image_url') or '')[:50].encode('ascii', 'replace').decode('ascii')
            url = (p.get('url') or '')[:50].encode('ascii', 'replace').decode('ascii')
            print(f"  {i}. {title}... ${p['price']}")
            print(f"     Image: {image_url}...")
            print(f"     URL: {url}...")
        return len(products) > 0
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("Testing Daraz scraping...")

    daraz_works = test_platform("Daraz", _scrape_daraz_live)
    jumia_works = test_platform("Jumia", _scrape_jumia_live, query="headphones")
    flipkart_works = test_platform("Flipkart", _scrape_flipkart_live, query="headphones")

    print("\n=== Results ===")
    print(f"Daraz: {'WORKING' if daraz_works else 'FAILED'}")
    print(f"Jumia: {'WORKING' if jumia_works else 'FAILED'}")
    print(f"Flipkart: {'WORKING' if flipkart_works else 'FAILED'}")