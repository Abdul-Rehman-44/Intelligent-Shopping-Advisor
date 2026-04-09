import json
import time
from pathlib import Path

import requests


API_URL = "http://localhost:8000/recommend"
QUERIES_FILE = Path(__file__).resolve().parent.parent / "tests" / "queries.json"


def main():
    queries = json.loads(QUERIES_FILE.read_text(encoding="utf-8"))
    results = []
    for q in queries:
        start = time.perf_counter()
        response = requests.post(API_URL, json={"query": q, "max_results": 5}, timeout=20)
        elapsed_ms = (time.perf_counter() - start) * 1000
        payload = response.json() if response.ok else {}
        results.append(
            {
                "query": q,
                "status": response.status_code,
                "latency_ms": round(elapsed_ms, 2),
                "returned_count": payload.get("diagnostics", {}).get("returned_count", 0),
            }
        )

    avg_latency = sum(x["latency_ms"] for x in results) / len(results)
    success_rate = sum(1 for x in results if x["status"] == 200) / len(results)

    print(f"Total queries: {len(results)}")
    print(f"Success rate: {success_rate:.2%}")
    print(f"Average latency: {avg_latency:.2f} ms")
    print("Sample rows:")
    for row in results[:5]:
        print(row)


if __name__ == "__main__":
    main()
