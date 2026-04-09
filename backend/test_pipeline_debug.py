#!/usr/bin/env python3
"""Debug the recommendation pipeline to trace where live products are lost."""

import logging
import json
from app.services.agents import run_advisor
from app.services.query_intent import parse_query_intent
from app.services.live_sources import ingest_live_products

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Test queries
test_queries = [
    "iPhone 16 case",
    "laptop under 1000",
    "gaming headphones",
    "simple laptop",
    "wireless earbuds"
]

for query in test_queries:
    print(f"\n{'='*60}")
    print(f"TEST QUERY: {query}")
    print('='*60)
    
    # Step 1: Test intent parsing
    search_term, category_label, normalized = parse_query_intent(query)
    print(f"\n1. Intent Parsing:")
    print(f"   Search term: '{search_term}'")
    print(f"   Category: '{category_label}'")
    print(f"   Normalized: '{normalized}'")
    
    # Step 2: Test ingest_live_products directly
    print(f"\n2. Direct Live Ingest (search_term='{search_term}'):")
    payload = ingest_live_products(category=search_term, per_source_limit=3)
    counts = payload.get("counts", {})
    products = payload.get("products", [])
    print(f"   Total products: {len(products)}")
    print(f"   Counts: {counts}")
    if products:
        for p in products[:2]:
            print(f"     - {p['platform']}: {p['title'][:50]}")
    
    # Step 3: Test full pipeline
    print(f"\n3. Full Pipeline (query='{query}'):")
    result = run_advisor(query, max_results=5, filters={})
    recommendations = result.get("recommendations", [])
    warnings = result.get("warnings", [])
    print(f"   Warnings: {warnings}")
    print(f"   Recommendations: {len(recommendations)}")
    if recommendations:
        for i, rec in enumerate(recommendations[:2], 1):
            print(f"     {i}. {rec.get('platform', 'Unknown')}: {rec.get('title', 'N/A')[:50]}")
    else:
        print("   NO RECOMMENDATIONS!")

print(f"\n{'='*60}")
print("Debug session complete")
