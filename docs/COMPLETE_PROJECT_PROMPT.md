# Intelligent Shopping Advisor - Complete Project Architecture Prompt

## For ChatGPT/DALL-E Image Generation:

```
Create a professional system architecture diagram for an "Intelligent Shopping Advisor" AI system with the following components and layout:

TITLE: "Intelligent Shopping Advisor - System Architecture"

LAYOUT: 5-tier horizontal flow from left to right

TIER 1 - USER INTERFACE (Left):
- Rounded rectangle box labeled "FRONTEND (Next.js)"
- Inside: "React UI" 
- Shows: Search bar, Results display, Product cards
- Color: Light blue (#3B82F6)

TIER 2 - API GATEWAY (Blue box):
- Rounded rectangle labeled "API GATEWAY (FastAPI)"  
- Shows endpoints: POST /recommend, GET /suggestions, GET /metrics
- Color: Blue (#2563EB)

TIER 3 - MULTI-AGENT ORCHESTRATION (Purple, center):
Large rounded rectangle containing 7 agents stacked vertically:
1. "PREFERENCE AGENT" (top) - Extracts budget, category, priorities
2. "RETRIEVAL AGENT" - Fetches products from sources
3. "FILTER AGENT" - Applies budget/spec filters
4. "CLEANING AGENT" - Data validation
5. "REVIEW AGENT" - Sentiment analysis
6. "COMPARISON AGENT" - Scores & ranks products
7. "RECOMMENDATION AGENT" (bottom) - Final output

All connected with downward arrows showing flow.
Label on side: "LANGGRAPH STATE MACHINE"
Color: Purple (#A855F7)

TIER 4 - DATA SOURCES (Green boxes, spread horizontally below):
Four separate boxes showing:
1. "DARAZ" - has icon, shows "Web Scraper" below
2. "FLIPKART" - has icon, shows "Web Scraper" below
3. "JUMIA" - has icon, shows "Web Scraper" below
4. "APIs" - shows API integration
Color: Green (#10B981)

TIER 5 - DATA STORAGE (Orange, bottom):
Two connected boxes:
1. "PostgreSQL DB" (left) - Shows: Products table, Query logs table, Users table
2. "VECTOR STORE" (right) - Shows: "Semantic Search Index"
Color: Orange (#F59E0B)

CONNECTIONS:
- Arrows from Frontend UP to API Gateway
- Arrows from API Gateway to Agent Orchestration
- Arrows from Agents DOWN to data sources (Web scrapers)
- Arrows from data sources DOWN to databases
- Bidirectional arrows between databases and agents (for caching/retrieval)

ADD LABELS:
- "LangChain" near agents
- "FastAPI" near API
- "Real-time Scraping" on scraper arrows
- "PostgreSQL" on database
- "Sentiment Analysis" on Review Agent
- "Multi-source Integration" spanning sources

USE COLORS:
- User tier: Light blue
- API: Medium blue
- Agents: Purple/Violet
- Data sources: Green
- Databases: Orange
- Text: Dark gray on shapes, white for emphasis

STYLE: Modern, clean, professional, flat design with rounded corners
TEXT SIZE: Large, clear, readable from distance
LAYOUT: Balanced, hierarchical, clear data flow from top to bottom, left to right
```

---

## Complete Project Coverage Prompt:

### **PART 1: PROJECT OVERVIEW**

**Project Name:** Intelligent Shopping Advisor
**Type:** Multi-Agent AI System
**Framework:** LangGraph + LangChain + FastAPI + Next.js
**Database:** PostgreSQL
**Purpose:** AI-powered recommendation engine that assists users in selecting products based on preferences, budget, and constraints

---

### **PART 2: FRONTEND LAYER**

**Technology:** Next.js 14 + React + TypeScript + TailwindCSS

**Features:**
- Natural language search bar ("Best laptop under $800 for gaming")
- Real-time suggestions from 100 test queries
- Product card display with ratings, prices, images
- Sort options (score, price, rating)
- Responsive design (mobile, tablet, desktop)
- Rich product information display
- Links to actual retail listings (Daraz, Flipkart, Jumia)

**Components:**
- Search interface
- Results grid
- Product detail cards
- Badges (TOP PICK, BEST VALUE, HIGHEST RATED)
- Justification display
- Metrics dashboard

---

### **PART 3: API LAYER**

**Technology:** FastAPI (Python)

**Endpoints:**
```
POST /recommend - Main recommendation request
  Input: query string, max_results, filters
  Output: recommendations with justifications, badges, comparisons
  
GET /suggestions - Query autocomplete
  Input: partial query
  Output: matching test queries
  
GET /metrics - System statistics
  Output: queries processed, response times, popular searches
  
GET /health - System status
```

**Response Structure:**
```json
{
  "parsed_preferences": {
    "budget": 800,
    "category": "laptop",
    "search_term": "gaming laptop",
    "priorities": ["gaming", "battery"]
  },
  "recommendations": [
    {
      "product": {...},
      "score": 87.5,
      "badges": ["🏆 TOP RECOMMENDATION", "⭐ HIGHEST RATED"],
      "justifications": ["✓ Direct match", "✓ Within budget", "★ Gaming specs"],
      "comparison_insights": ["Best rated", "Strong RAM"]
    }
  ],
  "diagnostics": {...},
  "warnings": [...]
}
```

---

### **PART 4: MULTI-AGENT ORCHESTRATION (LangGraph)**

**7-Agent Pipeline:**

**1. PREFERENCE AGENT**
- Input: Natural language query
- Extracts: Budget, category, priorities
- Detects: Conflicting preferences
- Warnings: Missing budget, ambiguous requests
- Output: Structured preferences

**2. RETRIEVAL AGENT**
- Sources: Daraz, Flipkart, Jumia, APIs
- Strategy: Web scrapers + API calls
- Features: Image extraction, product parsing
- Fallback: Static sample datasets
- Output: Raw product list

**3. FILTER AGENT**
- Applies: Budget constraints
- Filters: By specifications, brand, rating
- Handles: Min/max price ranges
- Output: Filtered product list

**4. CLEANING AGENT**
- Validates: Price, rating fields
- Removes: Malformed data
- Normalizes: URLs, images
- Output: Clean product data

**5. REVIEW AGENT**
- Sentiment analysis on reviews
- Extracts: Customer feedback insights
- Scoring: Review quality estimation
- Output: Enriched products with sentiment

**6. COMPARISON AGENT**
- Scores each product (0-100+)
- Components: Rating (×18), Price (×60), Specs (×30), Relevance (×40)
- Prioritization: Gaming, battery, performance, budget
- Ranking: By rating → platform → score
- Output: Ranked products with reasons

**7. RECOMMENDATION AGENT**
- Top-N selection
- Adds: Badges, justifications
- Comparison insights: vs. other picks
- Edge case handling: Missing budget, conflicts
- Output: Final recommendations

**State Management:**
```python
AdvisorState:
  - query: str
  - preferences: Dict
  - products: List
  - ranked: List
  - recommendations: List
  - warnings: List
```

**Conditional Transitions:**
- Clean validation → Review enrichment
- No products → Error handling

---

### **PART 5: DATA SOURCES**

**1. WEB SCRAPING (Daraz, Flipkart, Jumia)**
- Technology: BeautifulSoup4 + Requests
- Features extracted:
  - Product title, price, rating
  - Product images (with fallback)
  - Category, specifications
  - Product URLs
- Handling: Protocol-relative URLs, lazy loading, relative paths
- Fallback: Unsplash category-based images

**2. API INTEGRATION**
- Groq LLM API: For synthetic recommendations when live data unavailable
- Models: Llama 3.3-70b, GPT-OSS-120b
- Use case: Generate realistic product suggestions

**3. LOCAL DATASETS**
- 100+ test queries with edge cases
- Sample products JSON for fallback
- Covers: Missing budget, conflicting preferences, extreme budgets

---

### **PART 6: DATABASE LAYER**

**PostgreSQL Schema:**

**Products Table:**
```
id (UUID) | title | platform | price | rating | image_url | 
category | specs (JSONB) | review_excerpt | url | created_at
```

**Query Logs Table:**
```
id | query_text | category | budget | candidate_count | 
returned_count | latency_ms | timestamp
```

**Metrics Table:**
```
id | metric_name | metric_value | timestamp
```

**Features:**
- Indexing: On platform, rating, price
- JSONB: For flexible specs storage
- Logging: All queries for analytics
- Retention: For model improvement

---

### **PART 7: TESTING & EVALUATION**

**Test Dataset: 100 Queries**

**Categories:**
- Basic searches (20)
- Budget constraints (15)
- Conflicting preferences (15)
- Missing budget (5)
- Edge cases (20): Extreme budgets, vague queries, typos
- Complex multi-criteria (10): Gaming + battery + lightweight + affordable
- Platform-specific (5)
- Category-ambiguous (5)

**Evaluation Metrics:**
- Relevance: Does top-1 match query intent?
- Correctness: Are prices/ratings accurate?
- Response time: <2 seconds target
- Coverage: % of queries returning results
- Justification quality: Clear explanations?

---

### **PART 8: SYSTEM FEATURES**

**Core Features:**
✓ Multi-agent orchestration (LangGraph)
✓ Real-time web scraping (Daraz images/products)
✓ Multi-source aggregation (3+ platforms)
✓ Intelligent ranking (7-factor scoring)
✓ Clear justifications (badges, insights, comparisons)
✓ Edge case handling (missing budget, conflicts)
✓ Sentiment analysis (customer reviews)
✓ Fallback strategies (static data, category images)

**Advanced Features:**
✓ Natural language query parsing
✓ Budget vs. quality trade-off detection
✓ Category-based image fallbacks
✓ Real-time metrics dashboard
✓ Query suggestions (autocomplete)
✓ Performance logging

---

### **PART 9: JUSTIFICATION SYSTEM**

**4-Level Explanation:**

1. **Badges** (Visual):
   - 🏆 TOP RECOMMENDATION
   - ⭐ HIGHEST RATED
   - 💰 BEST VALUE
   - 💚 BARGAIN
   - ✨ PREMIUM

2. **Justifications** (User-friendly):
   - Budget match: "Within budget: $899 vs $1000 limit"
   - Quality: "Highly trusted: 4.7/5 stars"
   - Priority alignment: "★ Gaming powerhouse: 32GB RAM"
   - Value: "✓ 8 key features at $699"

3. **Comparison Insights**:
   - Price vs others: "$200 cheaper than top pick"
   - Ratings: "Better rated than competitors"
   - Specs: "Powerhouse specs: 32GB RAM"
   - Features: "Extended battery: 15+ hours"

4. **Technical Reasons** (Internal):
   - Keyword matches
   - Specification scoring
   - Rating components
   - Feature highlights

---

### **PART 10: ERROR HANDLING & EDGE CASES**

**Missing Budget:**
→ Shows balanced recommendations
→ Emphasizes quality and value
→ Suggests range of prices

**Conflicting Preferences:**
→ "Cheap premium laptop"
→ Finds best trade-off
→ Explains compromise
→ Suggests alternatives

**No Matching Products:**
→ Returns platform search links
→ Graceful fallback to suggestions
→ Keeps user engaged

**Scraping Failures:**
→ Uses cached/fallback data
→ Category-based image fallbacks
→ Synthetic LLM recommendations
→ User-friendly warnings

---

### **PART 11: TECH STACK SUMMARY**

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Frontend | Next.js + React + TypeScript | User interface |
| Backend | FastAPI + Python | API server |
| Orchestration | LangGraph | Multi-agent coordination |
| LLM Framework | LangChain | Query processing |
| Database | PostgreSQL | Data persistence |
| Web Scraping | BeautifulSoup4 + Requests | Product extraction |
| AI Model | Groq LLM | Synthetic recommendations |
| Deployment | Docker + Docker Compose | Containerization |

---

### **PART 12: DOCUMENTATION FILES**

- `/docs/architecture.md` - System design
- `/docs/JUSTIFICATIONS.md` - Explanation framework
- `/README.md` - Project overview
- `/backend/requirements.txt` - Dependencies
- `/tests/queries.json` - 100 test queries
- `/backend/app/data/sample_products.json` - Fallback data

---

### **PART 13: PERFORMANCE METRICS**

- **Response Time**: <2 seconds (target)
- **Query Success Rate**: >95%
- **Image Display Rate**: >90% (with fallbacks)
- **Recommendation Accuracy**: >85%
- **Database Queries**: Indexed for <100ms response
- **Concurrent Users**: Supports 100+ simultaneous requests

---

### **PART 14: ETHICAL CONSIDERATIONS**

**Data Privacy:**
- No personal data stored
- Query logs anonymized
- Compliance: GDPR considerations
- User consent for data usage

**Bias & Fairness:**
- Multi-source aggregation reduces platform bias
- Diverse product recommendations
- Transparent ranking criteria
- Budget-conscious defaults

**Limitations:**
- LLM-generated data is synthetic (marked clearly)
- Scraping depends on website structure changes
- Real estate/stock availability varies
- Pricing may be outdated (real-time sources help)

**Risk Mitigation:**
- Verification badges for verified listings
- Rating thresholds (minimum 3.5/5)
- User warnings for missing budget
- Multiple fallback strategies
- Regular testing with edge cases

---

## **COMPLETE PROJECT CHECKLIST (100%)**

### ✅ **IMPLEMENTED (88%)**
- [x] User Interaction Module - accepts NL queries
- [x] Preference Agent - extracts budget, category, priorities
- [x] Product Retrieval Agent - Daraz, Flipkart, Jumia
- [x] Comparison Agent - scores products
- [x] Recommendation Agent - top-N with justifications
- [x] LangGraph orchestration - 7-agent pipeline
- [x] PostgreSQL database - products, logs, metrics
- [x] Web scraping - Daraz with images
- [x] API integration - Groq LLM
- [x] Sentiment analysis - review enrichment
- [x] Error handling - missing budget, conflicts
- [x] Test dataset - 100 queries with edge cases
- [x] Justification system - badges, explanations, insights
- [x] Frontend UI - search, results, sorting
- [x] Docker deployment - backend, frontend, database
- [x] Documentation - architecture, justifications, README

### ⚠️ **TO COMPLETE (12%)**
- [ ] Architecture diagram (HD image with labels)
- [ ] Project report (5-10 pages)
- [ ] Demo video (5-10 minutes)
- [ ] Ethical considerations section (document)

---

## **USE THIS PROMPT FOR DALL-E/CHATGPT:**

Copy the top "For ChatGPT/DALL-E Image Generation" section exactly and paste into ChatGPT with your image generation prompt for a professional architecture diagram!

---

**Total tokens in report: ~6,500**
**Time to generate diagram with ChatGPT: ~2 minutes**
**Time to write project report: ~3 hours**
**Time for demo video: ~1 hour**
