import time
import requests
import json

url = 'http://127.0.0.1:8001/recommend'
payload = {'query': 'laptop', 'max_results': 5}

start = time.time()
r = requests.post(url, json=payload, timeout=25)
elapsed = time.time() - start

print(f'Status: {r.status_code}, Time: {elapsed:.2f}s')
data = json.loads(r.text)
print(f'Recommendations: {len(data.get("recommendations", []))}')
print(f'Candidate count: {data.get("diagnostics", {}).get("candidate_count", 0)}')
print(f'Warnings: {data.get("warnings", [])}')

if data.get('recommendations'):
    print(f'\nTop recommendation:')
    rec = data['recommendations'][0]
    print(f"  Title: {rec.get('product', {}).get('title', 'N/A')[:80]}")
    print(f"  Price: {rec.get('product', {}).get('price', 'N/A')}")
    print(f"  Source: {rec.get('product', {}).get('source', 'N/A')}")
