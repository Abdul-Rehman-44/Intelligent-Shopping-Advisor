from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ShoppingRequest(BaseModel):
    query: str = Field(..., min_length=3)
    max_results: int = Field(default=5, ge=1, le=500)
    filters: Dict[str, Any] = Field(default_factory=dict)


class Product(BaseModel):
    id: str
    title: str
    category: str
    platform: str
    price: float
    rating: float
    specs: Dict[str, Any] = Field(default_factory=dict)
    review_excerpt: Optional[str] = None
    url: Optional[str] = None
    image_url: Optional[str] = None
    brand: Optional[str] = None
    discount_percentage: Optional[float] = None
    shipping_days: Optional[int] = None
    seller_rating: Optional[float] = None


class RecommendationItem(BaseModel):
    product: Product
    score: float
    reasons: List[str] = Field(default_factory=list)
    justifications: List[str] = Field(default_factory=list)
    badges: List[str] = Field(default_factory=list)
    comparison_insights: List[str] = Field(default_factory=list)
    sentiment: Optional[str] = None


class ShoppingResponse(BaseModel):
    parsed_preferences: Dict[str, Any]
    recommendations: List[RecommendationItem]
    diagnostics: Dict[str, Any]
    warnings: List[str] = Field(default_factory=list)
