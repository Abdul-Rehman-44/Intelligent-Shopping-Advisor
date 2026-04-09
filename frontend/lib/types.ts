export type Recommendation = {
  product: {
    id: string;
    title: string;
    category: string;
    platform: string;
    price: number;
    currency?: string;
    rating: number;
    specs?: Record<string, string | number | boolean>;
    review_excerpt?: string;
    url?: string;
    image_url?: string;
    brand?: string;
    discount_percentage?: number;
    shipping_days?: number;
    seller_rating?: number;
  };
  score: number;
  reasons: string[];
  sentiment: string;
};

export type ApiResponse = {
  parsed_preferences: Record<string, unknown>;
  recommendations: Recommendation[];
  diagnostics: {
    candidate_count: number;
    returned_count: number;
  };
  warnings: string[];
};

export type MetricsResponse = {
  total_queries: number;
  avg_latency_ms: number;
  avg_returned_count: number;
  top_categories: { category: string; count: number }[];
};
