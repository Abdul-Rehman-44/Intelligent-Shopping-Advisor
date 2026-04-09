# Recommendation Justifications Framework

## Overview

The recommendation system now provides **clear, multi-level justifications** explaining why each product is recommended. This helps users understand the reasoning and make informed purchasing decisions.

---

## Justification Levels

### Level 1: Badges 🏆
Quick visual indicators for each recommendation:

- **🏆 TOP RECOMMENDATION** - Best overall match for your query
- **💰 BEST VALUE** - Most affordable with good quality
- **⭐ HIGHEST RATED** - Best customer reviews (4.5+ stars)
- **💚 BARGAIN** - Under 80% of your budget limit
- **✨ PREMIUM** - High-end product with excellent rating

### Level 2: Justifications ✓
User-friendly explanations addressing your specific needs:

**Budget Match:**
- `✓ Budget-smart: $349 is 45% below your $600 budget`
- `✓ Within budget: $499 fits your $600 limit`
- `⚠ Slightly above budget ($749 vs $600) but exceptional value`

**Quality (Ratings):**
- `✓ Highly trusted: 4.8/5 stars (excellent customer reviews)`
- `✓ Well-reviewed: 4.2/5 stars (solid customer feedback)`
- `⚠ Mixed reviews: 3.5/5 stars`

**Priority Alignment:**
- For **Gaming**: `★ Gaming powerhouse: 32GB RAM for ultra-high performance`
- For **Battery**: `★ All-day battery: 15+ hours (work all day without charging)`
- For **Performance**: `★ High-performance processor for demanding multitasking`
- For **Portability**: `★ Portable design: Easy to carry for travel and mobility`

**Value Proposition:**
- `✓ Value: 8 key features at $699 (great value)`

**Edge Cases Handled:**
- Missing Budget: `Affordable option at $399` / `Premium quality at $1,299`
- Conflicting Preferences: `✓ Sweet spot: Premium features without premium price`
- Platform Info: `✓ Verified listing on Daraz`

### Level 3: Reasons 💡
Technical scoring details (internal):
- Keyword matching details
- Specification scoring
- Rating components
- Feature highlights

### Level 4: Comparison Insights 🔍
How this product compares to other recommendations:

- `$200 cheaper than top pick`
- `Better rated than top pick`
- `Powerhouse specs: 32GB RAM`
- `Extended battery: 15+ hours`
- `Dedicated GPU for graphics`
- `Lightweight and portable`

---

## Example Response

```json
{
  "product": {
    "id": "daraz-laptop-001",
    "title": "Dell XPS 13 - Intel Core i7, 16GB RAM",
    "price": 899.99,
    "rating": 4.7,
    "platform": "Daraz"
  },
  "score": 87.5,
  "badges": [
    "🏆 TOP RECOMMENDATION",
    "⭐ HIGHEST RATED"
  ],
  "justifications": [
    "✓ This laptop directly matches your search query.",
    "✓ Within budget: $899.99 fits your $1000 limit",
    "✓ Highly trusted: 4.7/5 stars (excellent customer reviews)",
    "★ Strong gaming rig: 16GB RAM handles demanding games",
    "✓ Value: 8 key features at $899.99 (great value)",
    "✓ Verified listing on Daraz"
  ],
  "comparison_insights": [
    "Best rated among top picks",
    "Strong specs: 16GB RAM",
    "Extended battery: 12+ hours"
  ],
  "reasons": [
    "Highly rated: 4.7/5 ⭐ | Excellent customer reviews",
    "Title contains 'laptop'",
    "Full query matches title",
    "Exceptional gaming specs: 16GB RAM"
  ]
}
```

---

## Handling Edge Cases

### Missing Budget
When no budget is specified:
- Shows best overall recommendations
- Emphasizes quality and value
- Suggests affordable vs premium options

**Example Justifications:**
- `Affordable option at $399`
- `Premium quality at $1,299`

### Conflicting Preferences
When query contains conflicting terms (e.g., "cheap premium laptop"):
- Ranks products finding the best trade-off
- Explains the compromise
- Suggests alternatives

**Example Justifications:**
- `✓ Sweet spot: Premium features without premium price`
- `✓ Best match for conflicting preferences`

### Missing Category
When product category is ambiguous:
- Shows top-rated products across categories
- Emphasizes value and customer reviews
- Provides generic well-rounded options

---

## Field Definitions

| Field | Type | Purpose |
|-------|------|---------|
| `badges` | List[str] | Visual quick-glance indicators |
| `justifications` | List[str] | User-friendly explanations |
| `reasons` | List[str] | Technical scoring components |
| `comparison_insights` | List[str] | How this compares to others |
| `score` | float | Internal ranking score (0-100+) |

---

## Frontend Display Pattern

### Recommended Layout:

```
┌─ Product Title ────────────────────────────────────────┐
│  🏆 TOP RECOMMENDATION  ⭐ HIGHEST RATED               │
├────────────────────────────────────────────────────────┤
│  Why We Recommend This:                                │
│  • ✓ This laptop directly matches your search query   │
│  • ✓ Within budget: $899.99 fits your $1000 limit    │
│  • ✓ Highly trusted: 4.7/5 stars                     │
│  • ★ Strong gaming rig: 16GB RAM                     │
│                                                        │
│  Additional Strengths:                                 │
│  • Strong specs: 16GB RAM                             │
│  • Extended battery: 12+ hours                        │
└────────────────────────────────────────────────────────┘
```

---

## Implementation Details

### Scoring Components:
1. **Rating** (×18): Higher rated products score more
2. **Price** (×20-60): Budget alignment scoring
3. **Specifications** (×5-30): Feature matching
4. **Relevance** (×10-40): Query keyword matching
5. **Sentiment** (×12): Customer review analysis

### Ranking Order:
1. By rating (highest first)
2. By platform name (alphabetical)
3. By computed score (highest first)

---

## Configuration

### Priority Weight Factors:

```python
Priorities can include:
- "budget"       → Prioritize affordability
- "gaming"       → Look for gaming specs (RAM, GPU)
- "battery"      → Maximize battery life
- "performance"  → Optimize processing power
```

All priorities are extracted from user query automatically.

---

## Testing

Test files with edge cases are available:
- [tests/queries.json](../tests/queries.json) - 100+ test queries
- Includes: Missing budget, conflicting prefs, extreme budgets, etc.

Run tests:
```bash
python -m pytest backend/tests/test_query_intent.py
```

---

## Future Enhancements

- [ ] Multi-language justifications
- [ ] Personalized recommendation explanations
- [ ] A/B testing framework for justification effectiveness
- [ ] User feedback on justification clarity
- [ ] Historical comparison ("You liked X, this is similar because...")
- [ ] Price trend analysis ("Price dropping, good time to buy")
