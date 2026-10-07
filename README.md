# MINDTRACE AI

**Human Behavior & Manipulation Intelligence Platform**

> "Read between the lines. Understand the influence."

MINDTRACE AI is an explainable NLP-powered communication intelligence platform that analyzes messages, emails, ads, and social-media posts to identify persuasion and manipulation patterns, emotional signals, likely intent, target actions, and linguistic pressure.

Unlike standard sentiment analysis ("Is this positive or negative?"), MINDTRACE asks: **"What is this communication trying to make the audience BELIEVE, FEEL, or DO?"**

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+

### Backend
```bash
cd backend
python -m venv .venv
.venv/Scripts/activate   # Windows — use source .venv/bin/activate on Mac/Linux
pip install -r requirements.txt
```

Train the baseline models (one-time):
```bash
cd ..
python data/scripts/generate_dataset.py   # generates synthetic training data
python -m backend.app.ml.train            # trains TF-IDF classifiers → models/baseline/
```

Start the API:
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** in your browser.

---

## Features

- **Manipulation Detection** — 15 persuasion techniques (FOMO, urgency, scarcity, fear, guilt, flattery, social proof, authority, status, threat, emotional pressure, repetition, excessive certainty, reward appeal, personalization pressure)
- **Intent Detection** — 14 intent classes across 8 domains
- **Emotion Analysis** — 8 emotion dimensions with expressed vs. targeted distinction
- **Target Action** — what the message wants you to DO (buy, click, share, disclose, invest, etc.)
- **Named Entity Recognition** — people, organizations, money, dates, URLs, etc.
- **Linguistic Signals** — urgency markers, threats, commands, capitalization, repetition
- **URL Analysis** — static risk analysis (never opens suspicious links)
- **Risk Engine** — transparent 0–100 score from 7 weighted components
- **Explainable AI** — exact phrases highlighted with technique labels and confidence
- **Communication Profile** — influence style, emotional intensity, action pressure summary
- **History** — SQLite storage of past analyses
- **Demo Mode** — curated examples for live competition demonstration

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React + Vite + TypeScript |
| Styling | Tailwind CSS |
| UI/Icons | Lucide React |
| Animation | Framer Motion |
| Charts | Recharts |
| Backend | Python + FastAPI + Uvicorn |
| ML | scikit-learn (TF-IDF + Logistic Regression) |
| NLP | Rule-based patterns + optional Hugging Face Transformers |
| NER | Regex patterns + optional spaCy |
| Database | SQLite |

---

## Project Structure

```
mindtrace-ai/
├── frontend/                 # React app
│   └── src/
│       ├── components/       # RiskGauge, TechniqueCard, EmotionChart, HighlightedText, Layout
│       ├── pages/            # Dashboard, Analyze, History, Techniques, HowItWorks, DemoMode, Settings
│       ├── services/         # API client
│       ├── types/            # TypeScript interfaces
│       └── utils/            # Risk color helpers
├── backend/                  # FastAPI app
│   ├── app/
│   │   ├── api/              # REST endpoints
│   │   ├── services/         # NLP pipeline (11 modules)
│   │   ├── ml/               # Model registry + training
│   │   ├── data/             # Technique catalog + demo examples
│   │   ├── database/         # SQLite history
│   │   ├── schemas/          # Pydantic models
│   │   └── utils/            # Config
│   └── tests/                # 16 API tests
├── data/
│   ├── raw/                  # Original datasets
│   ├── processed/            # Cleaned/labeled data
│   ├── sample/               # Demo examples + curated eval set
│   └── scripts/              # Dataset generator
├── models/                   # Trained model artifacts
└── docs/                     # Project documentation
```

---

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/health` | System health + model status |
| POST | `/api/analyze` | Analyze a message |
| POST | `/api/analyze-url` | Static URL risk analysis |
| GET | `/api/examples` | Demo examples |
| GET | `/api/techniques` | Technique catalog |
| GET | `/api/history` | List stored analyses |
| GET | `/api/history/{id}` | View an analysis |
| DELETE | `/api/history/{id}` | Delete an analysis |
| GET | `/api/stats` | Aggregate statistics |

---

## License

This project was built for the Cognitive Clash AI/ML/NLP competition.
