from app.services.live_sources import ingest_live_products
result = ingest_live_products('iphone case', per_source_limit=2, fast=True)
print('products', len(result.get('products', [])))
print('counts', result.get('counts'))
for i, p in enumerate(result.get('products', [])[:5], 1):
    print(i, p.get('platform'), p.get('title'), p.get('price'), p.get('url'))
