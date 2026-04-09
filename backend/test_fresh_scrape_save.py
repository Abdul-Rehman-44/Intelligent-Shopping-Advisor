#!/usr/bin/env python3
"""Test fresh product scraping and database insertion."""

from app.db import get_conn
from sqlalchemy import text
from app.services.live_sources import ingest_live_products
from app.services.store import upsert_products

conn = get_conn()
count_before = conn.execute(text('SELECT COUNT(*) as cnt FROM products')).fetchone()[0]
conn.close()
print(f'Products before: {count_before}\n')

print('Scraping fresh phone products...')
result = ingest_live_products('phone', per_source_limit=4, fast=False)
products = result.get('products', [])
print(f'Fresh scraped products: {len(products)}')

if products:
    print('\nFirst 3 product IDs:')
    for i, p in enumerate(products[:3]):
        print(f'  {i+1}. {p["id"]} - {p["title"][:50]}...')
    
    print('\nSaving to database...')
    saved = upsert_products(products)
    print(f'Saved: {saved} products')
    
    conn = get_conn()
    count_after = conn.execute(text('SELECT COUNT(*) as cnt FROM products')).fetchone()[0]
    new_count = count_after - count_before
    print(f'\nProducts after: {count_after}')
    print(f'New products added: {new_count}')
    
    if new_count > 0:
        print(f'\n✓ SUCCESS: {new_count} new products saved!')
    else:
        print('\n✗ Note: Products may have been updates of existing IDs')
    
    conn.close()
