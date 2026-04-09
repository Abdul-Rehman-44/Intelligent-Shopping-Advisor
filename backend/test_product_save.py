#!/usr/bin/env python3
"""Test that products are auto-saved to database when recommendations are requested."""

from app.db import get_conn
from sqlalchemy import text
from app.services.agents import run_advisor

conn = get_conn()
count_before = conn.execute(text('SELECT COUNT(*) as cnt FROM products')).fetchone()[0]
print(f'Products before: {count_before}')
conn.close()

print('\nRequesting recommendations for "laptop"...')
output = run_advisor('laptop', 3, {})
recs = output.get('recommendations', [])
print(f'Recommendations returned: {len(recs)}')

conn = get_conn()
count_after = conn.execute(text('SELECT COUNT(*) as cnt FROM products')).fetchone()[0]
print(f'Products after: {count_after}')

if count_after > count_before:
    new_count = count_after - count_before
    print(f'\n✓ SUCCESS: {new_count} new products saved to database!')
    newest = conn.execute(text('SELECT id, title, platform, price FROM products ORDER BY scraped_at DESC LIMIT 3')).fetchall()
    print('\nLatest products:')
    for row in newest:
        print(f'  - {row[1][:40]} ({row[2]}) ${row[3]}')
else:
    print('\n✗ FAILED: No new products saved')

conn.close()
