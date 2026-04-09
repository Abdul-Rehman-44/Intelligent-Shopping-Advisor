import unittest

from app.services.agents import AdvisorState, filter_agent


class TestFilterAgent(unittest.TestCase):
    def test_filter_agent_handles_none_values_safely(self):
        state = AdvisorState(
            query="test",
            max_results=5,
            filters={"min_price": 10, "max_price": 100},
            products=[
                {
                    "id": "p1",
                    "title": "Product 1",
                    "category": "phone",
                    "platform": "Jumia",
                    "price": None,
                    "rating": 4.5,
                    "discount_percentage": 10,
                    "shipping_days": 2,
                    "seller_rating": 4.0,
                },
                {
                    "id": "p2",
                    "title": "Product 2",
                    "category": "phone",
                    "platform": "Flipkart",
                    "price": 50,
                    "rating": None,
                    "discount_percentage": 5,
                    "shipping_days": 2,
                    "seller_rating": 4.0,
                },
            ],
        )

        output = filter_agent(state)
        self.assertEqual(output["products"][0]["id"], "p2")

    def test_filter_agent_applies_filters_correctly(self):
        state = AdvisorState(
            query="test",
            max_results=5,
            filters={
                "min_price": 20,
                "max_price": 200,
                "min_rating": 4.0,
                "brands": ["Acme"],
                "categories": ["phone"],
                "has_discount": True,
                "shipping_speed": 3,
                "seller_reliability": 4.0,
            },
            products=[
                {
                    "id": "pass",
                    "title": "Phone with discount",
                    "category": "phone",
                    "platform": "Flipkart",
                    "brand": "Acme",
                    "price": 150,
                    "rating": 4.5,
                    "discount_percentage": 10,
                    "shipping_days": 2,
                    "seller_rating": 4.5,
                },
                {
                    "id": "low_price",
                    "title": "Too cheap phone",
                    "category": "phone",
                    "platform": "Flipkart",
                    "brand": "Acme",
                    "price": 10,
                    "rating": 4.5,
                    "discount_percentage": 10,
                    "shipping_days": 2,
                    "seller_rating": 4.5,
                },
                {
                    "id": "high_price",
                    "title": "Too expensive phone",
                    "category": "phone",
                    "platform": "Flipkart",
                    "brand": "Acme",
                    "price": 250,
                    "rating": 4.5,
                    "discount_percentage": 10,
                    "shipping_days": 2,
                    "seller_rating": 4.5,
                },
                {
                    "id": "bad_rating",
                    "title": "Low rated phone",
                    "category": "phone",
                    "platform": "Flipkart",
                    "brand": "Acme",
                    "price": 150,
                    "rating": 3.5,
                    "discount_percentage": 10,
                    "shipping_days": 2,
                    "seller_rating": 4.5,
                },
                {
                    "id": "wrong_brand",
                    "title": "Wrong brand phone",
                    "category": "phone",
                    "platform": "Flipkart",
                    "brand": "OtherCo",
                    "price": 150,
                    "rating": 4.5,
                    "discount_percentage": 10,
                    "shipping_days": 2,
                    "seller_rating": 4.5,
                },
                {
                    "id": "wrong_category",
                    "title": "Tablet",
                    "category": "tablet",
                    "platform": "Flipkart",
                    "brand": "Acme",
                    "price": 150,
                    "rating": 4.5,
                    "discount_percentage": 10,
                    "shipping_days": 2,
                    "seller_rating": 4.5,
                },
                {
                    "id": "no_discount",
                    "title": "No discount phone",
                    "category": "phone",
                    "platform": "Flipkart",
                    "brand": "Acme",
                    "price": 150,
                    "rating": 4.5,
                    "discount_percentage": None,
                    "shipping_days": 2,
                    "seller_rating": 4.5,
                },
                {
                    "id": "slow_shipping",
                    "title": "Slow phone",
                    "category": "phone",
                    "platform": "Flipkart",
                    "brand": "Acme",
                    "price": 150,
                    "rating": 4.5,
                    "discount_percentage": 10,
                    "shipping_days": 5,
                    "seller_rating": 4.5,
                },
                {
                    "id": "low_seller",
                    "title": "Low reliability seller",
                    "category": "phone",
                    "platform": "Flipkart",
                    "brand": "Acme",
                    "price": 150,
                    "rating": 4.5,
                    "discount_percentage": 10,
                    "shipping_days": 2,
                    "seller_rating": 3.5,
                },
            ],
        )

        output = filter_agent(state)
        self.assertEqual(len(output["products"]), 1)
        self.assertEqual(output["products"][0]["id"], "pass")
