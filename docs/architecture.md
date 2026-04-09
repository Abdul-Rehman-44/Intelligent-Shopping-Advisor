# Intelligent Shopping Advisor Architecture

```mermaid
flowchart TD
    A[Next.js Frontend] --> B[FastAPI /recommend]
    B --> C[LangGraph Orchestrator]
    C --> D[Preference Agent]
    D --> E[Product Retrieval Agent]
    E --> F[Data Cleaning Agent]
    F --> G[Review Analysis Agent]
    G --> H[Comparison + Ranking Agent]
    H --> I[Recommendation Agent]
    I --> B
    E --> J[(Product Store: PostgreSQL/MongoDB)]
    E --> K[(Optional Vector DB: FAISS/Pinecone)]
```

## Agent Responsibilities

- Preference Agent: extracts category, budget, priorities from natural language.
- Retrieval Agent: fetches candidate products from integrated platforms.
- Cleaning Agent: removes incomplete/outlier records and normalizes schema.
- Review Analysis Agent: computes sentiment and reliability indicators from reviews.
- Comparison/Ranking Agent: scores products by price, specs, ratings, and sentiment.
- Recommendation Agent: returns top 3-5 recommendations with clear reasons.

## Error Handling

- Missing budget: fallback to category-only retrieval and budget-oriented ranking defaults.
- Conflicting preferences: preserve all preferences and weight trade-offs in scoring.
- Empty result set: return actionable message and diagnostics for broadening filters.
