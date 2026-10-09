# MINDTRACE AI — Full Project Documentation

**For team members: everything you need to understand, run, and contribute to the project.**

---

## Table of Contents

1. [What Is MINDTRACE AI](#1-what-is-mindtrace-ai)
2. [The Core Idea](#2-the-core-idea)
3. [Architecture Overview](#3-architecture-overview)
4. [NLP Pipeline — How It Works](#4-nlp-pipeline--how-it-works)
5. [The Hybrid AI Strategy](#5-the-hybrid-ai-strategy)
6. [Dataset — What We Used](#6-dataset--what-we-used)
7. [Model Training](#7-model-training)
8. [Evaluation Results](#8-evaluation-results)
9. [Backend — FastAPI](#9-backend--fastapi)
10. [Frontend — React](#10-frontend--react)
11. [Risk Engine](#11-risk-engine)
12. [Manipulation Techniques (15)](#12-manipulation-techniques-15)
13. [Recommendation Engine](#13-recommendation-engine)
14. [Human-in-the-Loop Feedback System](#14-human-in-the-loop-feedback-system)
15. [How to Run the Project](#15-how-to-run-the-project)
16. [How to Run Tests](#16-how-to-run-tests)
17. [Folder Structure Explained](#17-folder-structure-explained)
18. [Demo Mode & Competition Presentation](#18-demo-mode--competition-presentation)
19. [What MINDTRACE Is NOT](#19-what-mindtrace-is-not)
20. [Future Scope](#20-future-scope)

---

## 1. What Is MINDTRACE AI

MINDTRACE AI is an **explainable communication intelligence platform**. You paste any text — a message, email, advertisement, social-media post, scam SMS — and MINDTRACE produces an intelligence report that includes:

- **Manipulation risk score** (0–100, transparent breakdown)
- **Detected techniques** (FOMO, urgency, scarcity, fear, guilt, etc. — 15 total)
- **Emotion analysis** (fear, excitement, anger, sadness, guilt, trust, joy, surprise) — expanded with 60+ phrase patterns for idioms, longing, loneliness, and conversational expressions
- **Intent classification** (what the sender is trying to achieve)
- **Target action** (what they want YOU to do — buy, click, share, disclose, invest, etc.)
- **Named entities** (people, money, organizations, URLs, dates)
- **Linguistic signals** (capitalization, exclamation marks, commands, repetition)
- **URL risk analysis** (static — never opens suspicious links)
- **Highlighted text** with exact phrases tagged to specific techniques
- **Communication profile** (influence style, emotional intensity, action pressure)
- **Actionable recommendations** — context-aware advice on how to respond (what to do, what to avoid, safety score)
- **Human-in-the-loop feedback** — thumbs up/down with optional comments to continuously evaluate accuracy

---

## 2. The Core Idea

Traditional NLP sentiment analysis asks: *"Is this text positive or negative?"*

MINDTRACE asks a fundamentally different question:

> **"What is this communication trying to make the audience BELIEVE, FEEL, or DO?"**

This shifts the focus from surface sentiment to **influence mechanics** — the hidden strategies used to shape behavior.

---

## 3. Architecture Overview

```
                         MINDTRACE AI
                              │
                    ┌─────────┴─────────┐
                    │                   │
              React Frontend      FastAPI Backend
              (Vite + TS)         (Python 3.10+)
                    │                   │
                    │            ┌──────┴──────┐
                    │            │             │
                    │       NLP Engine    URL Analyzer
                    │            │             │
                    │     ┌──────┼──────┐      │
                    │     ↓      ↓      ↓      │
                    │  Manip.  Intent  Emotion  │
                    │     │      │      │       │
                    │     └──────┼──────┘───────┘
                    │            ↓
                    │     Entity + Signal Layer
                    │            ↓
                    │       Risk Engine
                    │            ↓
                    │     Explainability Layer
                    │            ↓
                    └──── Final Intelligence Report
                                 ↓
                           SQLite History
```

**Frontend** sends text to **Backend** via REST API. Backend runs the full NLP pipeline and returns a structured JSON report. Frontend renders the report with charts, highlighted text, and interactive cards.

---

## 4. NLP Pipeline — How It Works

When a user submits text, the backend processes it through these stages in order:

### Stage 1: Text Preprocessing (`services/preprocess.py`)
- Cleans the text while preserving character offsets (so we can highlight exact phrases later)
- Tokenizes into words and sentences
- Extracts URLs for separate analysis

### Stage 2: Linguistic Signal Detection (`services/signals.py`)
- Rule-based analysis (regex patterns) that detects:
  - Capitalization ratio (e.g., "URGENT", "ACT NOW")
  - Exclamation mark density
  - Command verbs ("Buy", "Click", "Act", "Send")
  - Calls to action ("Limited time", "Sign up now")
  - Urgency vocabulary ("immediately", "today only", "hurry")
  - Threat vocabulary ("blocked", "suspended", "terminated")
  - Certainty vocabulary ("guaranteed", "proven", "100%")
  - Direct address ("you", "your")
  - Word/phrase repetition

### Stage 3: Manipulation Detection (`services/manipulation.py`)
- **15 manipulation techniques** detected simultaneously (multi-label)
- Each technique has 5–12 regex patterns with weights (see `data/techniques.py`)
- Rule scores are combined with noisy-OR (so multiple weak signals add up)
- Optionally combined with the TF-IDF ML model score
- Evidence spans are extracted (exact character positions in the original text)
- Duplicates are removed, highlights are built

### Stage 4: Emotion Analysis (`services/emotion.py`)
- **4-layer detection**: word-level lexicon → phrase-level patterns → emoji signals → optional transformer
- 8 emotions: fear, excitement, anger, sadness, guilt, trust, joy, surprise
- **Expanded lexicon**: 200+ keywords per emotion, including conversational idioms ("don't you miss me", "do you even care"), longing/nostalgia phrases, and broader pattern matching (e.g., `miss\s+\w+` catches "miss me/him/her/them")
- **60+ phrase patterns**: multi-word contextual patterns with per-emotion confidence scores (e.g., "nobody remembers me" → sadness 0.8)
- **20+ emoji patterns**: maps emoji clusters to emotions (e.g., crying emojis → sadness, fire/rocket → excitement)
- Distinguishes between **expressed** emotion (what the text shows) and **targeted** emotion (what the text tries to make the reader feel)
- Optional: Hugging Face transformer model (`j-hartmann/emotion-english-distilroberta-base`)

### Stage 5: Intent Detection (`services/intent.py`)
- 14 intent classes: request_info, request_money, request_credentials, request_personal_info, purchase, click_link, share, change_behavior, persuade, inform, entertain, threaten, recruit, promote
- Domain detection: banking, financial, commerce, workplace, social, health, personal, scheduling
- Rule-based + optional TF-IDF classifier

### Stage 6: Named Entity Recognition (`services/entities.py`)
- Regex patterns for: EMAIL, MONEY, PERCENT, PHONE, TIME, DATE, DURATION, ORG, ID_DOCUMENT, FINANCIAL_ASSET
- Optional: spaCy NER (`en_core_web_sm`) for PERSON, ORG, GPE, etc.

### Stage 7: Target Action Detection (`services/target_action.py`)
- What the message wants the reader to DO
- Classes: BUY, CLICK, SHARE, DISCLOSE, RESPOND, INVEST, DOWNLOAD, CONTACT, PAY, COMPLY, BELIEVE, NONE

### Stage 8: URL Analysis (`services/url_analyzer.py`)
- **Static only — never visits/opens URLs**
- Checks: URL shorteners, suspicious TLDs, brand impersonation, look-alike domains, bait keywords, IP-based hosts
- Produces a separate risk score per URL

### Stage 9: Risk Engine (`services/risk_engine.py`)
- Combines all signals into a single 0–100 score (see Section 11 below)

### Stage 10: Explainability (`services/explainer.py`)
- Generates a natural-language explanation grounded in detected signals
- Builds a communication profile (influence style, tone, strategy, target behavior)

### Stage 11: Recommendation Engine (`services/recommendations.py`)
- Generates **context-aware, actionable advice** based on the full analysis
- Components: urgency level, primary action, technique-specific tips (do/don't), emotional well-being guidance, action warnings, quick actions, safety score
- Technique responses cover all 15 manipulation techniques with specific countermeasures
- Emotion responses provide well-being guidance for each of the 8 detected emotions
- Action responses warn about risky target actions (DISCLOSE, PAY, INVEST, etc.)
- Safety score (0–100) inversely derived from risk + technique severity

### Language Detection (`services/preprocess.py`)
- Automatic Devanagari-script detection using character ratio (≥30% Devanagari → Marathi)
- Language code propagated through entire pipeline via `Document.lang` field
- All NLP modules (emotion, manipulation, intent, signals, target action) apply language-specific patterns when Marathi is detected
- Mixed-language text handled gracefully — falls back to English when Devanagari ratio is low

### Marathi NLP Module (`services/marathi.py`)
- **Emotion lexicon**: 100+ Marathi words mapped to 8 emotions (anger, fear, sadness, joy, surprise, trust, excitement, guilt)
- **25+ phrase patterns**: multi-word Marathi expressions for sadness/longing, anger/threats, fear, guilt, joy
- **Manipulation technique patterns**: Marathi patterns for urgency, threat, fear appeal, guilt, FOMO, social proof, reward appeal, authority, scarcity, personalization — with Marathi-language explanations
- **Intent patterns**: Marathi patterns for credential requests, personal info requests, money requests, click-link, threats, inform
- **Signal words**: Marathi urgency, threat, and certainty vocabulary
- **Target action patterns**: Marathi patterns for DISCLOSE, PAY, CLICK, BUY, SHARE, RESPOND

### Orchestrator (`services/analyzer.py`)
- Coordinates all stages including recommendations and language detection, measures processing time, assembles the final report
- Returns detected language in the response (`language.code`, `language.name`)

---

## 5. The Hybrid AI Strategy

The blueprint calls for a **4-level hybrid** approach. Here's what we implemented:

| Level | What | Status | Details |
|-------|------|--------|---------|
| **Level 1 — Rules** | Regex patterns + keyword lists | **Implemented** | 130+ patterns across 15 techniques in `data/techniques.py`, plus linguistic signal patterns in `services/signals.py`. Fast, transparent, no model needed. |
| **Level 2 — TF-IDF + ML** | Classical ML baseline | **Implemented & trained** | TF-IDF (word 1-2 grams + char 3-5 grams) → Logistic Regression. Trained on 4,000 synthetic examples. Models saved in `models/baseline/`. |
| **Level 3 — Transformers** | Pretrained models | **Optional** | Hugging Face emotion model supported. Set `MINDTRACE_ENABLE_TRANSFORMERS=1` in `.env`. Downloads ~330MB on first run. |
| **Level 4 — LLM** | Natural-language explanation | **Not implemented** | Marked as optional in the blueprint. The explainability layer generates explanations without an LLM. |

**Why hybrid?** Rules are fast and transparent (you can show judges exactly why a detection was made). ML catches patterns rules miss. The system falls back gracefully — if models aren't loaded, rules still work.

---

## 6. Dataset — What We Used

### Synthetic Training Data (`data/processed/mindtrace_synthetic.csv`)
- **4,000 rows** generated by `data/scripts/generate_dataset.py`
- Each row: text, technique_labels (multi-label), intent, target_action, risk_level
- 12 manipulative scenarios + 6 benign scenarios
- Phrase banks for all 15 techniques ensure variety
- **Important**: This is synthetic (template-generated), NOT real-world data. We are transparent about this.

### Curated Evaluation Set (`data/sample/curated_eval.csv`)
- **40 hand-labeled messages** written by the project team
- Used to evaluate the system on more realistic messages
- NOT a blind test — rule patterns were tuned against this set
- Includes Indian-context scams (KYC, Aadhaar, KBC, etc.)

### Demo Examples (`data/sample/demo_examples.json`)
- **10 curated examples** for the competition demo
- Bank phishing, investment scam, marketing pressure, workplace guilt, social media, prize scam, delivery scam, charity pressure, 2 normal messages
- Each has expected signals for verification

### GoEmotions Dataset (External — `data/scripts/download_goemotions.py`)
- **58,000 Reddit comments** labeled with 27 fine-grained emotions (Google Research)
- Script maps all 27 emotions onto our 8-emotion taxonomy via a curated EMOTION_MAP
- Output: `data/external/goemotions_mapped.csv` — ready for training or evaluation
- License: Apache 2.0 (research-friendly)
- Use: Provides real-world emotion-labeled text to evaluate and improve our emotion detection beyond synthetic data

---

## 7. Model Training

### What Gets Trained
- **Technique classifier**: Multi-label (one-vs-rest Logistic Regression on TF-IDF features)
- **Intent classifier**: Multi-class Logistic Regression on TF-IDF features

### How to Train
```bash
# 1. Generate the synthetic dataset (if not already present)
python data/scripts/generate_dataset.py

# 2. Train the models
cd backend
python -m app.ml.train
```

This produces:
- `models/baseline/technique_clf.joblib` — technique classifier
- `models/baseline/intent_clf.joblib` — intent classifier
- `models/baseline/metrics.json` — evaluation metrics

### Training Details (from `app/ml/train.py`)
- TF-IDF vectorizer: word 1-2 grams + character 3-5 grams
- 80/20 train/test split on synthetic data
- Also evaluates on the curated 40-message eval set
- Thread-safe model loading via `app/ml/model_registry.py`

---

## 8. Evaluation Results

From `models/baseline/metrics.json` (trained 2026-10-07):

### On Synthetic Test Set (800 messages)
- Technique micro-F1: **0.999** (expected — same distribution as training data)
- Intent accuracy: **1.0**
- *This only measures fit to the phrase banks, NOT real-world accuracy*

### On Curated Eval Set (40 hand-written messages)
| Metric | Rules Only | ML Only | Hybrid (Rules + ML) |
|--------|-----------|---------|---------------------|
| Technique micro-F1 | 0.924 | 0.641 | **0.923** |
| Technique macro-F1 | 0.896 | 0.637 | **0.909** |
| Intent accuracy | — | 0.525 | **0.675** |

- **All 13 benign messages correctly classified as LOW risk** (no false positives on normal messages)
- Risk level within-one-band accuracy: **100%**
- Risk level exact accuracy: **65%** (some off-by-one bands, e.g., HIGH predicted as ELEVATED)

### Key Takeaway
Rules dominate the hybrid — they're more reliable on diverse text than the TF-IDF model trained on synthetic data. The ML model adds value by catching some patterns rules miss, but rules are the backbone.

---

## 9. Backend — FastAPI

### Entry point: `backend/app/main.py`
- FastAPI app with CORS middleware
- Lifespan handler initializes DB, loads ML models, loads spaCy
- Global exception handler

### API Endpoints: `backend/app/api/routes.py`

| Method | Endpoint | What It Does |
|--------|----------|-------------|
| `GET /api/health` | System status, model info, risk weights |
| `POST /api/analyze` | Main analysis — accepts `{text, store}`, returns full report |
| `POST /api/analyze-url` | Static URL analysis |
| `GET /api/examples` | Returns 10 demo examples |
| `GET /api/techniques` | Returns catalog of 15 techniques |
| `GET /api/history` | Paginated history with search/filter by risk level |
| `GET /api/history/{id}` | Full analysis result by ID |
| `DELETE /api/history/{id}` | Delete one analysis |
| `DELETE /api/history` | Clear all history |
| `POST /api/feedback` | Submit thumbs up/down feedback on an analysis |
| `GET /api/feedback/{id}` | Get feedback for an analysis |
| `GET /api/stats` | Aggregate statistics (includes feedback counts) |

### Schemas: `backend/app/schemas/analysis.py`
- 20+ Pydantic models defining the exact shape of every API response
- `AnalysisResult` is the main response type — contains risk, techniques, highlights, emotion, intent, target_action, entities, signals, URLs, profile, explanation, **recommendations**
- `Recommendations` model: urgency, summary, primary_action, technique_tips, emotion_guidance, action_warning, quick_actions, safety_score
- `FeedbackRequest` model for the feedback endpoint

### Database: `backend/app/database/db.py`
- SQLite — stores full analysis results as JSON + summary columns for fast listing
- PII redaction in previews (emails, phone numbers)
- Feedback table with foreign key to analyses (up/down + optional comments)
- Old analyses without recommendations are backfilled on load
- `mindtrace.db` is created automatically in `backend/`

---

## 10. Frontend — React

### Tech: React 18 + Vite + TypeScript + Tailwind CSS + Framer Motion + Recharts + Lucide React

### Pages (7 total):

| Page | Route | What It Shows |
|------|-------|--------------|
| Dashboard | `/` | Welcome, stats, quick link to Analyze |
| **Analyze** | `/analyze` | **Main page** — text input, full intelligence report |
| History | `/history` | Past analyses, search/filter, **full detail view** with profile, techniques, emotions, recommendations, feedback |
| Techniques | `/techniques` | Library of all 15 techniques with examples |
| How It Works | `/how-it-works` | Pipeline explanation, hybrid strategy levels |
| Demo Mode | `/demo` | Curated examples with one-click analysis |
| Settings | `/settings` | System status, clear history |

### Components (7):
- **Layout** — responsive sidebar navigation with mobile menu
- **RiskGauge** — animated SVG semicircle showing 0–100 score
- **TechniqueCard** — expandable card showing technique name, confidence, evidence
- **EmotionChart** — Recharts radar chart of emotion scores
- **HighlightedText** — original text with color-coded spans and hover tooltips
- **RecommendationPanel** — safety score ring, urgency badge, technique tips, emotion guidance, quick actions
- **FeedbackWidget** — thumbs up/down with optional comment for negative feedback

### Design:
- **CSS variable-based theming** with full light/dark mode support
- Brand color: indigo-violet gradient (`#6366f1` → `#8b5cf6`)
- Mint accent for secondary highlights
- Surface color system (`surface-50` through `surface-900`) adapts to theme
- Clean card-based layout with subtle shadows
- Risk state colors: green (#10b981) → yellow (#f59e0b) → orange (#f97316) → red (#ef4444) → deep red (#dc2626)
- Framer Motion transitions throughout
- Responsive design with mobile-first sidebar navigation

---

## 11. Risk Engine

Transparent 0–100 score from 7 weighted components:

| Component | Weight | What It Measures |
|-----------|--------|-----------------|
| Manipulation | 35 | Average confidence of detected techniques |
| Emotional Pressure | 15 | Emotion intensity aimed at the reader |
| Sensitive Action | 15 | If the requested action is risky (disclose, pay, invest) |
| Urgency | 10 | Urgency linguistic signals |
| Threat | 10 | Threat linguistic signals |
| URL | 10 | URL risk indicators |
| Linguistic | 5 | Other linguistic pressure signals |

### Risk Levels:

| Score | Level | Meaning |
|-------|-------|---------|
| 0–20 | LOW | Few or no influence signals |
| 21–40 | MODERATE | Some persuasion signals |
| 41–60 | ELEVATED | Meaningful influence pressure |
| 61–80 | HIGH | Multiple strong influence signals |
| 81–100 | CRITICAL | Strong combination of high-risk signals |

The score is **deterministic and reproducible** — same input always produces the same score.

---

## 12. Manipulation Techniques (15)

| # | Technique | Category | What It Does |
|---|-----------|----------|-------------|
| 1 | FOMO | Emotional | Frames inaction as a loss |
| 2 | Urgency | Pressure | Creates artificial time pressure |
| 3 | Scarcity | Pressure | Claims limited availability |
| 4 | Fear Appeal | Emotional | Uses fear to push action |
| 5 | Guilt | Emotional | Makes the reader feel guilty for not acting |
| 6 | Flattery | Social | Uses compliments to lower guard |
| 7 | Social Proof | Social | "Everyone is doing it" |
| 8 | Appeal to Authority | Social | Claims expert/official backing |
| 9 | Appeal to Status | Social | Links action to social standing |
| 10 | Threat | Pressure | Direct or implied consequences |
| 11 | Emotional Pressure | Emotional | General emotional manipulation |
| 12 | Repetition | Linguistic | Repeated phrases for emphasis |
| 13 | Excessive Certainty | Linguistic | "Guaranteed", "100%", "proven" |
| 14 | Reward Appeal | Incentive | Promises prizes, money, benefits |
| 15 | Personalization Pressure | Social | "Specially selected for YOU" |

Each technique has 5–12 regex patterns defined in `backend/app/data/techniques.py` (336 lines total).

---

## 13. Recommendation Engine

After analysis, MINDTRACE generates **actionable recommendations** — context-aware advice on how the user should respond to the analyzed message.

### How It Works (`backend/app/services/recommendations.py`)

The engine combines signals from the full analysis to produce:

| Component | What It Provides |
|-----------|-----------------|
| **Urgency Level** | info / caution / warning / critical — based on risk score |
| **Summary** | One-line description of the situation |
| **Primary Action** | The single most important thing to do |
| **Technique Tips** | For each detected technique: what to DO, what NOT to do |
| **Emotion Guidance** | Well-being advice based on detected emotions |
| **Action Warning** | If the message wants you to DISCLOSE, PAY, INVEST, etc. — specific warnings |
| **Quick Actions** | 3–5 one-click action suggestions |
| **Safety Score** | 0–100 inverse of risk — how safe this message is |

### Coverage
- **15 manipulation techniques** with specific do/don't countermeasures
- **8 emotions** with tailored well-being guidance
- **9 target actions** with risk-specific warnings

### Frontend (`frontend/src/components/RecommendationPanel.tsx`)
- Safety score ring (animated SVG), urgency badge, quick action cards
- Expandable technique tips with do/don't lists
- Emotional well-being guidance section

---

## 14. Human-in-the-Loop Feedback System

Users can rate each analysis with **thumbs up/down** and optionally leave comments for continuous accuracy evaluation.

### Backend
- `POST /api/feedback` — stores rating + comment linked to an analysis ID
- `GET /api/feedback/{id}` — retrieves feedback for a specific analysis
- Feedback counts included in `GET /api/stats` response

### Frontend (`frontend/src/components/FeedbackWidget.tsx`)
- Thumbs up/down buttons after every analysis
- Thumbs down expands a comment textarea for specific feedback
- Widget appears in both Analyze page and History detail view

---

## 15. How to Run the Project

### Prerequisites
- **Python 3.10+** (we used 3.12)
- **Node.js 18+** (we used 22)
- **Git**

### Step-by-Step

```bash
# 1. Clone the repo
git clone <repo-url>
cd mindtrace-ai

# 2. Set up environment variables
cp .env.example backend/.env

# 3. Backend setup
cd backend
python -m venv .venv

# Windows:
.venv\Scripts\activate
# Mac/Linux:
# source .venv/bin/activate

pip install -r requirements.txt

# 4. Train models (first time only)
cd ..
python data/scripts/generate_dataset.py
cd backend
python -m app.ml.train

# 5. Start backend
uvicorn app.main:app --reload --port 8000
# Verify: http://localhost:8000/api/health should return {"status": "ok", ...}

# 6. Frontend setup (new terminal)
cd frontend
npm install

# 7. Start frontend
npm run dev
# Open: http://localhost:5173
```

### Optional Enhancements

```bash
# Install spaCy for better NER
pip install spacy
python -m spacy download en_core_web_sm

# Enable transformer emotion model (downloads ~330MB)
# Set MINDTRACE_ENABLE_TRANSFORMERS=1 in backend/.env
pip install -r requirements-ml.txt
```

---

## 16. How to Run Tests

```bash
cd backend
pip install pytest httpx
python -m pytest tests/ -v
```

The test suite has **16 tests** covering:
- Health endpoint
- Normal message → LOW risk
- Manipulative message → multiple techniques
- Phishing detection
- Emotion analysis
- Entity extraction
- Highlight span correctness
- Deterministic output (same input → same result)
- URL analysis (verifies no network connections)
- History CRUD operations
- Empty/long input handling
- Fallback without ML models

---

## 17. Folder Structure Explained

```
mindtrace-ai/
├── frontend/                          # React app (Vite + TypeScript)
│   ├── src/
│   │   ├── components/
│   │   │   ├── Layout.tsx             # Sidebar + responsive navigation
│   │   │   ├── RiskGauge.tsx          # Animated SVG risk score display
│   │   │   ├── TechniqueCard.tsx      # Expandable technique detection card
│   │   │   ├── EmotionChart.tsx       # Recharts radar chart for emotions
│   │   │   ├── HighlightedText.tsx    # Color-coded text with tooltips
│   │   │   ├── RecommendationPanel.tsx # Actionable advice display
│   │   │   └── FeedbackWidget.tsx     # Thumbs up/down feedback
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx          # Landing page with stats
│   │   │   ├── Analyze.tsx            # Main analysis page (most important)
│   │   │   ├── History.tsx            # Past analyses with search/filter
│   │   │   ├── Techniques.tsx         # All 15 techniques catalog
│   │   │   ├── HowItWorks.tsx         # Pipeline explanation
│   │   │   ├── DemoMode.tsx           # One-click demo examples
│   │   │   └── Settings.tsx           # System status, clear history
│   │   ├── services/
│   │   │   └── api.ts                 # Typed API client (all backend calls)
│   │   ├── types/
│   │   │   └── analysis.ts            # TypeScript interfaces for all data
│   │   └── utils/
│   │       └── risk.ts                # Risk level color/style helpers
│   ├── package.json                   # Dependencies
│   ├── vite.config.ts                 # Dev server config
│   ├── tailwind.config.js             # Custom theme (dark palette)
│   └── index.html                     # Entry HTML
│
├── backend/                           # FastAPI app
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py              # All REST endpoints (108 lines)
│   │   ├── services/                  # NLP pipeline — 11 modules, ~1200 lines
│   │   │   ├── analyzer.py            # Pipeline orchestrator
│   │   │   ├── preprocess.py          # Text cleaning + tokenization
│   │   │   ├── signals.py             # Linguistic signal detection
│   │   │   ├── manipulation.py        # Multi-label technique detection
│   │   │   ├── emotion.py             # 8-emotion analysis
│   │   │   ├── intent.py              # 14-class intent detection
│   │   │   ├── target_action.py       # Target action classification
│   │   │   ├── entities.py            # Named entity recognition
│   │   │   ├── url_analyzer.py        # Static URL risk analysis
│   │   │   ├── risk_engine.py         # 7-component risk scoring
│   │   │   ├── explainer.py           # Natural-language explanations
│   │   │   ├── recommendations.py     # Context-aware recommendation engine
│   │   │   └── marathi.py            # Marathi-language NLP patterns
│   │   ├── ml/
│   │   │   ├── model_registry.py      # Thread-safe model loading
│   │   │   └── train.py               # Training script
│   │   ├── data/
│   │   │   ├── techniques.py          # 15 techniques with 130+ regex patterns
│   │   │   └── examples.py            # Demo examples loader
│   │   ├── database/
│   │   │   └── db.py                  # SQLite history store
│   │   ├── schemas/
│   │   │   └── analysis.py            # Pydantic response models
│   │   └── utils/
│   │       └── config.py              # Environment config
│   ├── tests/
│   │   └── test_api.py                # 16 comprehensive tests
│   ├── requirements.txt               # Core dependencies
│   └── requirements-ml.txt            # Optional: PyTorch + Transformers + spaCy
│
├── data/
│   ├── raw/                           # (placeholder for external datasets)
│   ├── processed/
│   │   └── mindtrace_synthetic.csv    # 4,000-row synthetic training data
│   ├── sample/
│   │   ├── demo_examples.json         # 10 demo examples
│   │   └── curated_eval.csv           # 40 hand-labeled evaluation messages
│   └── scripts/
│       ├── generate_dataset.py        # Synthetic data generator
│       └── download_goemotions.py     # GoEmotions dataset downloader + mapper
│
├── models/
│   └── baseline/
│       ├── technique_clf.joblib       # Trained technique classifier
│       ├── intent_clf.joblib          # Trained intent classifier
│       └── metrics.json               # Evaluation results
│
├── docs/
│   └── PROJECT_DOCUMENTATION.md       # This file
├── .env.example                       # Environment variable template
├── .gitignore                         # Git ignore rules
└── README.md                          # Quick-start guide
```

---

## 18. Demo Mode & Competition Presentation

### 3-Minute Pitch Script

**Opening**: "Most NLP systems tell us what a message says. MINDTRACE asks a different question: what is this message trying to make us believe, feel, or do?"

**Demo sequence**:
1. Open the MINDTRACE dashboard
2. Go to Demo Mode → click "Bank phishing"
3. Show the risk score (CRITICAL, ~100/100)
4. Show highlighted phrases — each tagged to a specific technique
5. Show emotion signals, intent ("Request credentials"), target action ("DISCLOSE")
6. Click "Investment persuasion" — show FOMO + urgency + status detection
7. Click "Normal message" — show LOW risk, no techniques (system doesn't flag everything)
8. Show the communication profile summary

**Closing**: "MINDTRACE turns unstructured communication into an explainable influence profile."

### Tips for the Demo
- Use Demo Mode — examples are curated for reliable, impressive results
- The Analyze page also works with any custom text
- Processing takes ~30-50ms per message (show the processing time)
- Expand technique cards to show evidence spans
- Hover over highlighted text to see tooltips

---

## 19. What MINDTRACE Is NOT

- **Not a mind-reading system** — it analyzes linguistic patterns, not a sender's actual thoughts
- **Not a malice detector** — persuasion is not automatically malicious (marketing, teaching, and normal requests can be persuasive)
- **Not infallible** — predictions may have false positives and false negatives
- **Not a replacement for human judgment** — it supports decision-making, not replaces it
- Model scores are **estimates**, not guaranteed facts

---

## 20. Future Scope

- ~~Multilingual support~~ **Marathi implemented** (Hindi support can reuse the same Devanagari detection + add Hindi-specific patterns)
- Browser extension for real-time message analysis
- Conversation-level analysis (multiple messages)
- Multimodal analysis (text + images)
- Domain-specific models (scams, ads, workplace)
- ~~Human-in-the-loop feedback~~ **Implemented** (Section 14)
- Knowledge graphs linking techniques → intents → evidence
- Fine-tune emotion model on GoEmotions dataset for transformer-level accuracy
- Feedback-driven model retraining pipeline

---

*Last updated: October 2026*
*Built for the Cognitive Clash AI/ML/NLP Competition*
