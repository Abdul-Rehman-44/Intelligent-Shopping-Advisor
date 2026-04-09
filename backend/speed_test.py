import time
from app.services.live_sources import ingest_live_products

start = time.time()
result = ingest_live_products('headphones', per_source_limit=5)
elapsed = time.time() - start

print(f"Total time: {elapsed:.1f}s")
print(f"Products: {len(result['products'])}")
print(f"Counts: {result['counts']}")