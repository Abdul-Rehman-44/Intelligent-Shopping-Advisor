from fastapi.testclient import TestClient

import app.main as main_module
from app.main import app


client = TestClient(app)


def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_recommend_endpoint():
    res = client.post("/recommend", json={"query": "best laptop under 800 for gaming", "max_results": 3})
    assert res.status_code == 200
    payload = res.json()
    assert "recommendations" in payload
    assert len(payload["recommendations"]) >= 1
    assert "diagnostics" in payload


def test_live_ingest_endpoint():
    def fake_ingest_live_products(category: str, budget: float | None, per_source_limit: int):
        return {
            "products": [
                {
                    "id": "live-test-1",
                    "title": "Mock Live Laptop",
                    "category": category,
                    "platform": "Flipkart",
                    "price": 700.0,
                    "rating": 4.2,
                    "specs": {},
                    "review_excerpt": "mock",
                    "url": "https://example.com",
                }
            ],
            "counts": {"Flipkart": 1, "Jumia": 0, "Daraz": 0},
        }

    main_module.ingest_live_products = fake_ingest_live_products
    res = client.post("/ingest/live?category=laptop&per_source_limit=2")
    assert res.status_code == 200
    payload = res.json()
    assert payload["imported"] >= 1
    assert "per_source_counts" in payload


def test_suggestions_endpoint_returns_query_fallback():
    res = client.get("/suggestions?q=unknowntermxyz")
    assert res.status_code == 200
    payload = res.json()
    assert payload["suggestions"] == ["unknowntermxyz"]


def test_suggestions_endpoint_prioritizes_matches():
    res = client.get("/suggestions?q=wireless")
    assert res.status_code == 200
    payload = res.json()
    assert any("wireless" in suggestion.lower() for suggestion in payload["suggestions"])
