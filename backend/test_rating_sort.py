#!/usr/bin/env python3
"""Test that products are now ranked by highest rating first."""

from app.services.agents import run_advisor

print("Requesting recommendations for 'tshirts'...\n")
output = run_advisor('tshirts', 8, {})
recs = output.get('recommendations', [])

print(f"Found {len(recs)} recommendations\n")
print("Product Rankings (sorted by rating, highest first):")
print("=" * 100)

for idx, item in enumerate(recs, 1):
    product = item['product']
    title = product['title'][:60]
    platform = product['platform']
    rating = product['rating']
    price = product['price']
    reasons = ' | '.join(item['reasons'][:2]) if item['reasons'] else 'No reasons'
    
    print(f"\n{idx}. {title}")
    print(f"   Platform: {platform} | Rating: {rating}/5 ⭐ | Price: ${price:.2f}")
    print(f"   Why: {reasons}")

print("\n" + "=" * 100)
print("\nRatings in order (should be descending):")
ratings = [item['product']['rating'] for item in recs]
print(ratings)
is_sorted = all(ratings[i] >= ratings[i+1] for i in range(len(ratings)-1))
print(f"\nSorted by rating (descending): {'YES' if is_sorted else 'NO'}")

# Check platform sequence
platforms = [item['product']['platform'] for item in recs]
print(f"\nPlatform sequence: {' -> '.join(platforms)}")
