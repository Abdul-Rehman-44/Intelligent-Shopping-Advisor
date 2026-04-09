from app.services.agents import run_advisor


def test_laptop_query_returns_results():
    result = run_advisor("best laptop under 800 for gaming", max_results=3)
    assert "preferences" in result
    assert result["preferences"]["category"] == "laptop"
    assert len(result.get("ranked", [])) >= 1


def test_missing_budget_still_works():
    result = run_advisor("recommend a good laptop for battery")
    assert result["preferences"]["budget"] is None
    assert len(result.get("products", [])) >= 1
