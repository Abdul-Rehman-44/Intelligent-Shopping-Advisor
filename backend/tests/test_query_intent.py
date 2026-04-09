from app.services.query_intent import detect_category_label, extract_search_keywords, extract_search_term, parse_query_intent


def test_tshirt_query_not_laptop():
    term, label, _ = parse_query_intent("best tshirts")
    assert label == "shirt"
    assert "tshirt" in term.replace(" ", "") or "shirt" in term


def test_laptop_query_still_laptop():
    term, label, _ = parse_query_intent("best laptop under $800 for gaming")
    assert label == "laptop"
    assert "laptop" in term


def test_extract_search_term_strips_filler():
    assert "tshirts" in extract_search_term("best tshirts").lower() or "tshirt" in extract_search_term("best tshirts").lower()


def test_detect_shirt_from_tshirt():
    assert detect_category_label("looking for a nice tshirt") == "shirt"


def test_extract_search_keywords_strips_generic_terms():
    assert extract_search_keywords("nike air max shoes", "shoes") == ["nike", "air", "max"]
    assert extract_search_keywords("iphone 17 charger", "phone") == ["iphone", "17", "charger"]
