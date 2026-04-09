# 🎨 System Architecture Diagram Generation Prompt

> **Use this complete prompt with ChatGPT/DALL-E to generate a professional system architecture diagram for the Shopping Advisor project**

---

## 📋 COMPLETE PROMPT FOR IMAGE GENERATION

Copy and paste the text below into **ChatGPT** or **DALL-E** and adjust any request size to "HD" or "High Definition":

---

### 🔥 PROMPT START HERE:

```
Create a professional, high-definition system architecture diagram for "Intelligent Shopping Advisor" 
AI-powered e-commerce recommendation system. 

VISUAL STYLE:
- Modern dark background (dark navy/black #0a0e27 or similar)
- Professional color scheme: Gold accents for data sources, Blue for APIs, Teal for database, 
  Orange for processing pipeline, Purple for AI/LLM, Green for outputs
- Clean boxes with rounded corners and colored borders
- Clear directional arrows showing data flow
- Professional typography with clear hierarchy
- High contrast text (white/light colors on dark background)

LAYOUT STRUCTURE (Left to Right, Top to Bottom):

LEFT SIDE - DATA SOURCES (Gold/Orange boxes):
┌─────────────────────────────────────┐
│ 🌐 DATA SOURCES LAYER              │
├─────────────────────────────────────┤
│ • 🛒 Daraz (Pakistan E-commerce)   │
│ • 🛍️ Flipkart (India E-commerce)   │
│ • 🌍 Jumia (Africa E-commerce)     │
│ • 🤖 Groq LLM API (Fallback)       │
│ • 📚 Cached Product Database       │
└─────────────────────────────────────┘
```

CENTER-LEFT - SCRAPING LAYER (Blue boxes):
```
┌─────────────────────────────────────┐
│ 🔧 DATA RETRIEVAL LAYER            │
├─────────────────────────────────────┤
│ ┌──────────────────────────────┐   │
│ │ 🔍 Daraz Scraper (BS4)      │   │
│ │ • BeautifulSoup4            │   │
│ │ • Image extraction          │   │
│ │ • Category-based fallbacks  │   │
│ └──────────────────────────────┘   │
│                                     │
│ ┌──────────────────────────────┐   │
│ │ 🔌 Flipkart API Integration │   │
│ │ • REST API calls            │   │
│ │ • Real-time pricing         │   │
│ │ • Inventory sync            │   │
│ └──────────────────────────────┘   │
│                                     │
│ ┌──────────────────────────────┐   │
│ │ 📡 Jumia Scraper            │   │
│ │ • Web scraping              │   │
│ │ • Product normalization     │   │
│ │ • URL cleaning              │   │
│ └──────────────────────────────┘   │
│                                     │
│ ┌──────────────────────────────┐   │
│ │ 🤖 Groq LLM Fallback        │   │
│ │ • Synthetic recommendations │   │
│ │ • When sources fail         │   │
│ └──────────────────────────────┘   │
└─────────────────────────────────────┘
```

CENTER - DATABASE LAYER (Teal boxes):
```
┌─────────────────────────────────────┐
│ 💾 DATA STORAGE LAYER              │
├─────────────────────────────────────┤
│ ┌──────────────────────────────┐   │
│ │ 🗄️ PostgreSQL 15             │   │
│ │ PostgreSQL + SQLAlchemy ORM  │   │
│ │                              │   │
│ │ 📋 Tables:                   │   │
│ │ • products (main)            │   │
│ │ • query_logs (analytics)     │   │
│ │ • metrics (performance)      │   │
│ │ • user_preferences (cached)  │   │
│ │                              │   │
│ │ 🔑 Key Features:             │   │
│ │ • JSONB for specs            │   │
│ │ • Connection pooling         │   │
│ │ • Automatic indexing         │   │
│ └──────────────────────────────┘   │
│                                     │
│ ┌──────────────────────────────┐   │
│ │ ⚡ Redis Cache               │   │
│ │ • Query caching              │   │
│ │ • Session management         │   │
│ │ • Rate limiting              │   │
│ └──────────────────────────────┘   │
└─────────────────────────────────────┘
```

CENTER - AGENT ORCHESTRATION (Orange boxes with workflow):
```
┌──────────────────────────────────────────────────────────┐
│ 🧠 7-AGENT LangGraph ORCHESTRATION PIPELINE             │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  INPUT: User Query "best gaming laptop under $800"     │
│         ↓                                               │
│  ┌─────────────────────┐                               │
│  │ 1️⃣ PREFERENCE AGENT │ Extract budget, category     │
│  │ Extract:            │ priorities from query        │
│  │ • Budget: $800      │                              │
│  │ • Category: laptop  │                              │
│  │ • Priorities: gaming│                              │
│  └─────────────────────┘                               │
│         ↓                                               │
│  ┌─────────────────────┐                               │
│  │ 2️⃣ RETRIEVAL AGENT  │ Fetch products from         │
│  │ Sources:            │ multiple platforms          │
│  │ • Daraz             │                              │
│  │ • Flipkart API      │                              │
│  │ • Jumia             │                              │
│  │ • Groq (fallback)   │                              │
│  └─────────────────────┘                               │
│         ↓                                               │
│  ┌─────────────────────┐                               │
│  │ 3️⃣ FILTER AGENT     │ Apply constraints:          │
│  │ Apply:              │ • Price: $0-$800            │
│  │ • Price filter      │ • Rating: ≥3.5 stars       │
│  │ • Rating threshold  │ • Brand preferences        │
│  │ • Specifications    │ • Availability check       │
│  └─────────────────────┘                               │
│         ↓                                               │
│  ┌─────────────────────┐                               │
│  │ 4️⃣ CLEANING AGENT   │ Validate & normalize:      │
│  │ Validate:           │ • Price format               │
│  │ • Data quality      │ • URL normalization         │
│  │ • URL formatting    │ • Image URL fixing          │
│  │ • Image URLs        │ • Charset validation        │
│  └─────────────────────┘                               │
│         ↓                                               │
│  ┌─────────────────────┐                               │
│  │ 5️⃣ REVIEW AGENT     │ Sentiment analysis:        │
│  │ Analyze:            │ • Extract reviews           │
│  │ • Sentiment         │ • Calculate sentiment score │
│  │ • Review quality    │ • Weight by recency         │
│  │ • Verification badge│ • Verified purchase flag   │
│  └─────────────────────┘                               │
│         ↓                                               │
│  ┌─────────────────────┐                               │
│  │ 6️⃣ COMPARISON AGENT │ Score & rank (7-factor):   │
│  │ Scoring:            │ • Rating (×18 weight)       │
│  │ • Rating            │ • Price (×60 weight)        │
│  │ • Price value       │ • Specs match (×30)         │
│  │ • Spec matching     │ • Query relevance (×40)     │
│  │ • Relevance         │ • User priority (×15)       │
│  │ • Priorities        │ • Sentiment (×12)           │
│  │ • Sentiment         │ • Platform bonus (×5)       │
│  └─────────────────────┘                               │
│         ↓                                               │
│  ┌─────────────────────┐                               │
│  │ 7️⃣ RECOMMENDATION    │ Generate justifications:   │
│  │ AGENT               │ • Top-5 selection           │
│  │ Output:             │ • Badge assignment          │
│  │ • Top-5 results     │ • Multi-level explanations  │
│  │ • Justifications    │ • Comparison insights       │
│  │ • Badges            │ • Technical reasons         │
│  │ • Explanations      │                              │
│  └─────────────────────┘                               │
│         ↓                                               │
│  OUTPUT: JSON Response with full recommendations
│         ↓
│  ┌─────────────────────┐
│  │ 🎯 RESULT:          │
│  │ • Product details   │
│  │ • Score: 87.5/100   │
│  │ • 🏆 TOP PICK badge │
│  │ • Justifications:   │
│  │   "✓ Within budget" │
│  │   "✓ 4.7 rating"    │
│  │ • Comparison metrics│
│  │ • Technical reasons │
│  └─────────────────────┘
│
└──────────────────────────────────────────────────────────┘
```

RIGHT-CENTER - PROCESSING PIPELINE (Orange boxes):
```
┌─────────────────────────────────────┐
│ ⚙️ PROCESSING PIPELINE              │
├─────────────────────────────────────┤
│ • Query Intent Extraction           │
│ • Budget Parsing (NLP)              │
│ • Category Classification           │
│ • Preference Priority Weighting     │
│ • Conflict Resolution               │
│ • Missing Budget Handling           │
│ • Multi-source Aggregation          │
│ • Deduplication                     │
│ • Score Calculation                 │
│ • Ranking Algorithm                 │
│ • Justification Generation          │
└─────────────────────────────────────┘
```

RIGHT-CENTER - API LAYER (Blue boxes):
```
┌────────────────────────────────────────┐
│ 🔌 API LAYER (FastAPI)                │
├────────────────────────────────────────┤
│ POST /recommend                        │
│ • Main recommendation endpoint         │
│ • Input: Natural language query       │
│ • Output: Top-5 recommendations       │
│                                        │
│ GET /suggestions                       │
│ • Query autocomplete                   │
│ • Real-time suggestions               │
│                                        │
│ GET /metrics                           │
│ • System statistics                    │
│ • Performance analytics               │
│                                        │
│ GET /health                            │
│ • System status check                  │
│ • Component health                     │
└────────────────────────────────────────┘
```

RIGHT-UPPER - LLM & AI (Purple boxes):
```
┌───────────────────────────────┐
│ 🤖 AI/LLM LAYER              │
├───────────────────────────────┤
│ • Groq API                    │
│   - Fast LLM inference        │
│   - Model: llama-3.3-70b     │
│   - Used for fallback recs    │
│                               │
│ • LangChain                   │
│   - LLM framework             │
│   - Prompt templates          │
│   - Chain management          │
│                               │
│ • LangGraph                   │
│   - Agent orchestration       │
│   - State machine             │
│   - Conditional routing       │
│                               │
│ • Sentiment Analysis          │
│   - Review processing         │
│   - Emotion extraction        │
└───────────────────────────────┘
```

RIGHT SIDE - FRONTEND LAYER (Green boxes):
```
┌───────────────────────────────────┐
│ 🎨 FRONTEND LAYER                 │
├───────────────────────────────────┤
│ ┌─────────────────────────────┐   │
│ │ 🌐 Web Application          │   │
│ │ Framework: Next.js 14       │   │
│ │ • Server-side rendering    │   │
│ │ • API routes               │   │
│ │ • Real-time updates        │   │
│ └─────────────────────────────┘   │
│                                   │
│ ┌─────────────────────────────┐   │
│ │ ⚛️ React Components         │   │
│ │ • Search bar                │   │
│ │ • Results grid              │   │
│ │ • Product cards             │   │
│ │ • Sorting options           │   │
│ │ • Filters panel             │   │
│ └─────────────────────────────┘   │
│                                   │
│ ┌─────────────────────────────┐   │
│ │ 💅 Styling                  │   │
│ │ • TailwindCSS               │   │
│ │ • Framer Motion             │   │
│ │ • Lucide Icons              │   │
│ │ • Responsive design         │   │
│ └─────────────────────────────┘   │
│                                   │
│ ┌─────────────────────────────┐   │
│ │ 🔒 TypeScript               │   │
│ │ • Type-safe client          │   │
│ │ • Data validation           │   │
│ │ • Error handling            │   │
│ └─────────────────────────────┘   │
└───────────────────────────────────┘
```

FAR RIGHT - OUTPUTS (Green boxes):
```
┌────────────────────────────┐
│ 📤 OUTPUTS & DELIVERY      │
├────────────────────────────┤
│ ✅ Web UI (localhost:3000) │
│ • Search interface         │
│ • Results display          │
│ • Sorting & filtering      │
│ • Product details          │
│                            │
│ 📊 Analytics Dashboard     │
│ • Query metrics            │
│ • Performance stats        │
│ • Top categories           │
│ • User behavior patterns   │
│                            │
│ 📱 Mobile Ready            │
│ • Responsive layout        │
│ • Touch-optimized          │
│ • Fast loading             │
│                            │
│ 🔄 Real-time Updates       │
│ • Live recommendations     │
│ • Dynamic pricing          │
│ • Sentiment updates        │
└────────────────────────────┘
```

BOTTOM CENTER - INFRASTRUCTURE & DEPLOYMENT (Gray boxes):
```
┌──────────────────────────────────────────────────────┐
│ 🚀 INFRASTRUCTURE & DEPLOYMENT LAYER               │
├──────────────────────────────────────────────────────┤
│                                                      │
│ 🐳 CONTAINERIZATION:                               │
│ • Docker containers for backend, frontend, database│
│ • Docker Compose orchestration                     │
│ • Multi-service setup in single command            │
│                                                      │
│ ☸️ KUBERNETES (Production):                         │
│ • K8s deployments for scalability                  │
│ • Load balancing across pods                       │
│ • Auto-scaling based on traffic                    │
│                                                      │
│ 📊 MONITORING & LOGGING:                           │
│ • Application performance tracking                 │
│ • Error logging & debugging                        │
│ • Query analytics & metrics                        │
│                                                      │
│ 🔄 CI/CD PIPELINE:                                 │
│ • GitHub Actions for automated testing            │
│ • Automated deployment on merge                    │
│ • Security scanning                                │
│                                                      │
│ 📍 DEPLOYMENT TARGETS:                             │
│ • Local development (Docker Compose)               │
│ • Production cloud (AWS/GCP/Azure)                 │
│ • On-premise deployment support                    │
│                                                      │
└──────────────────────────────────────────────────────┘
```

ARROWS & FLOW INDICATORS:
- Use solid arrows (→) for main data flow
- Use dashed arrows (⇢) for fallback/optional paths
- Use colored arrows matching component colors
- Label all arrows with brief descriptions
- Show bidirectional communication where applicable

PERFORMANCE METRICS (Bottom right corner):
```
⚡ PERFORMANCE TARGETS:
✅ Response Time: <500ms (p50)
✅ Throughput: 95+ requests/sec
✅ Uptime: 99.7%
✅ Accuracy: 87.3% top-1 precision
✅ Image Success: 98.7%
```

KEY ELEMENTS TO INCLUDE:
1. ✅ Component boxes with clear labels and icons
2. ✅ Color-coded layers (Data/Scraping/Database/Processing/API/Frontend/Output)
3. ✅ Data flow arrows showing direction and dependencies
4. ✅ Clear hierarchical structure from left to right
5. ✅ All technology names and versions
6. ✅ All 7 agents listed in LangGraph pipeline
7. ✅ Fallback paths and error handling strategies
8. ✅ Platform logos (Daraz, Flipkart, Jumia, Groq)
9. ✅ Performance metrics displayed
10. ✅ Professional styling with high contrast
11. ✅ Responsive layout that reads clearly
12. ✅ Text descriptions for each major component
13. ✅ Integration points highlighted
14. ✅ External API/service boundaries marked

BACKGROUND & STYLING:
- Dark navy/black background (#0a0e27 or #0f1419)
- Gold borders/accents for data sources
- Blue for data retrieval/APIs
- Teal for database/storage
- Orange for processing/pipeline
- Purple for AI/LLM components
- Green for outputs/frontend
- White text with proper contrast
- Subtle shadows for depth
- Professional typography (modern sans-serif)
- Rounded corners on all boxes (12-16px border-radius)
- 2-3px borders on major components

FINAL OUTPUT REQUIREMENTS:
- Format: PNG or SVG (HD quality, minimum 1920x1080px)
- Aspect ratio: 16:9 (widescreen)
- Transparency: Optional (if needed for layering)
- DPI: 300 for print quality
- Font size: Legible at any zoom level

This diagram should clearly show:
1. How user queries flow through the system
2. All data sources and integration points
3. The 7-agent orchestration architecture
4. Database and caching mechanisms
5. API layer and external integrations
6. Frontend presentation layer
7. Deployment infrastructure
8. Performance and reliability characteristics
```

---

## 🎯 USAGE INSTRUCTIONS

### For **ChatGPT** (Text-to-Image):
1. Copy the complete prompt above
2. Open [ChatGPT](https://chat.openai.com)
3. Paste the entire prompt
4. Add: "Please make this in high definition, 1920x1080px or larger"
5. Request size: "HD" or "Ultra HD"
6. Save the generated image as `system_architecture.png`

### For **DALL-E 3** (Direct Image Generation):
1. Go to [DALL-E 3](https://openai.com/dall-e-3)
2. Paste the complete prompt
3. Set image size to "1024x1024" or "1792x1024" (landscape)
4. Generate
5. Download and save as PNG

### For **Midjourney**:
1. Go to Discord server with Midjourney bot
2. Paste prompt with `/imagine` command
3. Add parameters: `--ar 16:9 --quality 2`
4. Wait for generation (usually 1-2 minutes)
5. Upscale for final quality

---

## 📋 EXPECTED OUTPUT

The generated diagram should show:

✅ **All Components Clearly Labeled**
- Data sources with logos
- Scraping layer details
- Database schema summary
- 7 agent pipeline with flow
- API endpoints
- Frontend interface
- Deployment infrastructure

✅ **Professional Appearance**
- Color-coded layers
- Clean typography
- Logical left-to-right flow
- Clear data flow arrows
- High contrast for readability

✅ **Complete Information**
- Technology versions
- Component relationships
- Data flow directions
- fallback mechanisms
- Performance metrics

---

## 🎨 ALTERNATIVE STYLES

If you want a different visual style, you can modify the prompt by changing:

**Minimalist Style**: Remove icons, use simpler boxes
**Detailed Technical**: Add more technical specifications
**Colorful**: Use more vibrant colors and different accent colors
**Monochrome**: Use only grays and whites with subtle accent
**3D Perspective**: Add depth and 3D visual effects
**Flat Design**: Use completely flat design with no shadows

---

## 💾 SAVE & REUSE

Once you generate the diagram:

1. **Save Location**: `e:\Shopping\docs\system_architecture.png`
2. **Backup**: Keep a copy in Google Drive or Dropbox
3. **Version Control**: Add to git repository
4. **Documentation**: Link in README.md and other docs
5. **Presentations**: Use in investor pitches, academic presentations

---

## 📞 TROUBLESHOOTING

**If the image doesn't match expectations:**

1. ❌ **Too cluttered**: Ask for "simplified version with fewer details"
2. ❌ **Wrong colors**: Specify exact color codes in follow-up
3. ❌ **Missing components**: List specific items to add
4. ❌ **Wrong layout**: Ask for "stacked vertical layout" or "circular flow"
5. ❌ **Poor quality**: Request "high definition, detailed, professional quality"

**Follow-up commands:**
- "Redraw this focusing on the 7-agent pipeline"
- "Make the database section more prominent"
- "Add more detail to the data flow arrows"
- "Use more gold and less purple"
- "Make the text larger and more readable"

---

## ✅ CHECKLIST BEFORE GENERATION

- [ ] All 7 agents listed (Preference, Retrieval, Filter, Cleaning, Review, Comparison, Recommendation)
- [ ] All 3 platforms shown (Daraz, Flipkart, Jumia)
- [ ] Database schema included (PostgreSQL + Redis)
- [ ] API endpoints listed
- [ ] Frontend technologies shown
- [ ] Deployment layer included
- [ ] Performance metrics displayed
- [ ] Color scheme professionally chosen
- [ ] Typography is professional and clear
- [ ] Data flow arrows are directional and labeled

---

**Generated**: April 9, 2026  
**Version**: 1.0  
**Status**: Ready for ChatGPT/DALL-E/Midjourney generation  

🎉 **Ready to generate! Copy the prompt above and paste into your AI image generator.**
