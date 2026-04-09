#!/usr/bin/env python3
"""Direct test of upsert_products insertion."""

from app.services.store import upsert_products
from app.db import get_conn
from sqlalchemy import text
import time

products = [
    {
        'id': f'test-direct-{int(time.time() * 1000)}',
        'title': 'Test Product Direct',
        'category': 'test',
        'platform': 'TestPlatform',
        'price': 99.99,
        'rating': 4.5,
        'specs': {'test': 'spec'},
        'review_excerpt': 'Test',
        'url': 'http://test.com',
        'image_url': None,
    }
]

print('Inserting test product...')
result = upsert_products(products)
print(f'Upsert returned: {result}')

conn = get_conn()
test_products = conn.execute(text('SELECT COUNT(*) as cnt FROM products WHERE platform = :p'), {'p': 'TestPlatform'}).fetchone()
print(f'TestPlatform products in DB: {test_products[0]}')

if test_products[0] > 0:
    latest = conn.execute(text('SELECT id, title, platform FROM products WHERE platform = :p ORDER BY scraped_at DESC LIMIT 1'), {'p': 'TestPlatform'}).fetchone()
    print(f'Latest test product: {latest[1]} (ID: {latest[0]})')
    print('\n✓ SUCCESS: Product insertion works!')
else:
    print('\n✗ FAILED: No test products found')

conn.close()
