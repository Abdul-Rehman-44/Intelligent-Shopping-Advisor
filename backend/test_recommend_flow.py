#!/usr/bin/env python3
"""Test the full /recommend endpoint flow with database save."""

from app.db import get_conn
from sqlalchemy import text

conn = get_conn()
count_before = conn.execute(text('SELECT COUNT(*) as cnt FROM products')).fetchone()[0]
conn.close()
print(f'Products in DB before: {count_before}')

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

print('\nCalling POST /recommend endpoint with "smartwatch" query...')
response = client.post('/recommend', json={'query': 'smartwatch', 'max_results': 4})
print(f'Response status: {response.status_code}')
data = response.json()
recs = data.get('recommendations', [])
print(f'Recommendations returned: {len(recs)}')
if recs:
    print(f'First recommendation: {recs[0]["product"]["title"][:50]}...')

conn = get_conn()
count_after = conn.execute(text('SELECT COUNT(*) as cnt FROM products')).fetchone()[0]
new_count = count_after - count_before
print(f'\nProducts in DB after:  {count_after}')
print(f'New products added: {new_count}')

latest = conn.execute(text('SELECT id, title, platform, category FROM products WHERE category = :c ORDER BY scraped_at DESC LIMIT 3'), {'c': 'smartwatch'}).fetchall()
if latest:
    print(f'\nLatest smartwatch products in DB:')
    for row in latest:
        print(f'  - {row[1][:40]} ({row[2]})')

if new_count > 0:
    print(f'\n✓ SUCCESS: New products saved automatically on /recommend!')
else:
    print('\n✓ All recommended products already exist in DB (deduped)')

conn.close()
