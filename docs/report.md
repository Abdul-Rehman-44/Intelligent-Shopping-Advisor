# Intelligent Shopping Advisor Report

## Objectives

Build an industry-style AI shopping assistant that accepts natural language queries, retrieves products, reasons over constraints, and returns explainable recommendations.

## Implementation Summary

- Multi-agent workflow orchestrated with LangGraph state graph.
- Backend API implemented in FastAPI.
- Product dataset and retrieval layer built for multi-platform records.
- Review sentiment analysis integrated into final ranking.
- Frontend built in Next.js with responsive recommendation cards.
- Evaluation harness created with 50 diverse queries, including edge cases.

## Evaluation Method

- Accuracy proxy: whether returned results match requested category and constraints.
- Relevance proxy: rank quality based on reasons and sentiment awareness.
- Response time: measured per query in milliseconds.
- Robustness: evaluated with missing budget and conflicting preference queries.

## Ethical Considerations

- Data privacy: no personal user profiling persisted by default.
- Bias risk: rating/review data can contain source and demographic biases.
- Data freshness: scraped or cached product information may become outdated.
- LLM limits: preference extraction can misinterpret ambiguous queries.

## Limitations and Future Improvements

- Replace mock/local dataset with production-grade scraping connectors.
- Add per-platform reliability score and source confidence weighting.
- Store historical evaluations and visualize metrics dashboard over time.
- Add guardrails for malicious prompt-like inputs and anti-scraping failures.
