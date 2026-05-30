# 🏗️ Ratefluencer AI — Architecture

## 1. System Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                          PRESENTATION LAYER                            │
│  ┌────────────────────────┐        ┌──────────────────────────────┐  │
│  │  Dashboard (index.html)│        │  REST API (FastAPI)          │  │
│  │  • Overview / KPIs     │        │  /score /match-brands        │  │
│  │  • Leaderboard         │◄──────►│  /leaderboard /trends        │  │
│  │  • Live Analyzer       │ (json) │  /generate /predict-virality │  │
│  │  • Content Agent       │        │  /metrics  + Swagger /docs    │  │
│  │  • Model Performance   │        └──────────────────────────────┘  │
│  └────────────────────────┘                     │                     │
└──────────────────────────────────────────────────┼─────────────────── ┘
                                                     │
┌────────────────────────────────────────────────── ▼───────────────────┐
│                        INTELLIGENCE LAYER                               │
│                                                                        │
│  TRACK 1 — Influencer Intelligence       TRACK 2 — Content Agent       │
│  ┌──────────────────────────────┐        ┌──────────────────────────┐ │
│  │ scorer.py                     │        │ trends.py                │ │
│  │  ├─ campaign_clf  (success)   │        │  ├─ discover trends      │ │
│  │  ├─ authenticity_reg          │        │  └─ ML rank → score      │ │
│  │  ├─ growth_reg                │        │ content_agent.py         │ │
│  │  ├─ Ratefluencer Score™ blend │        │  ├─ reel script gen      │ │
│  │  └─ brand match (TF-IDF/RAG)  │        │  ├─ LinkedIn / IG gen    │ │
│  └──────────────────────────────┘        │  ├─ virality predict     │ │
│                                           │  └─ self-optimise loop   │ │
│                                           └──────────────────────────┘ │
└──────────────────────────────────────────┬─────────────────────────── ┘
                                            │
┌────────────────────────────────────────── ▼────────────────────────────┐
│                            MODEL LAYER (ml/artifacts/*.joblib)          │
│  campaign_clf  ·  authenticity_reg  ·  growth_reg  ·  virality_reg      │
│  trained by train.py & virality.py · metrics.json (honest CV scores)    │
└──────────────────────────────────────────┬────────────────────────────┘
                                            │
┌────────────────────────────────────────── ▼────────────────────────────┐
│                            DATA LAYER                                   │
│  generate_data.py → influencers.csv (6,000 creators, behavioural physics)│
│  curated trend pool (+ optional live Reddit JSON in LIVE mode)          │
└────────────────────────────────────────────────────────────────────────┘
```

## 2. AI / ML Workflow

### Track 1 — Scoring a creator
```
profile ──► feature derivation ──► ColumnTransformer(OneHot + numeric)
        ──► [campaign_clf]  → success probability
        ──► [authenticity_reg] → authenticity score (0-100)
        ──► [growth_reg]   → growth potential (0-100)
        ──► weighted blend  →  RATEFLUENCER SCORE™ (0-100)
        ──► TF-IDF embed + cosine  →  Top-K brand matches
        ──► rule engine     →  red-flag list + verdict
```
**Score blend:** `0.55·success + 0.25·authenticity + 0.20·growth`, with a 0.75×
penalty when authenticity < 40 (bot-heavy accounts are demoted).

### Track 2 — Autonomous content agent
```
niche ──► trend discovery ──► ML trend ranking (5 factors) ──► top trend
      ──► reel script (Hook/Story/Insights/CTA)
      ──► feature estimation (hook strength, novelty, length, timing…)
      ──► [virality_reg] → Virality Score + expected views/likes/shares/saves
      ──► IF score < 60 → punch up hook + thumbnail → re-predict (≤2 passes)
      ──► LinkedIn post + Instagram caption + hashtags
      ──► ready-to-publish package
```

## 3. Data Flow

```
generate_data.py ─► influencers.csv ─┬─► train.py        ─► campaign/auth/growth models + metrics.json
                                     ├─► build_leaderboard.py ─► leaderboard.json
virality.py (self-gen data) ─────────────────────────────► virality_reg.joblib + virality_metrics.json
trends.py + content_agent.py ────────────────────────────► content.json
build_dashboard.py (inlines all json) ───────────────────► index.html  (offline)
api.py loads models + json ──────────────────────────────► live HTTP endpoints
```

## 4. Why synthetic data is defensible

We can't scrape millions of profiles in 48h without ToS / rate-limit issues. Instead
`generate_data.py` simulates the **behavioural physics** of social platforms:

- Engagement rate **decays with account size** (real platform behaviour).
- Saves/shares/comment-quality are **hard to fake** → strong authenticity signals.
- Inauthentic accounts **inflate likes** but not saves/shares → models learn to spot it.
- Campaign success depends on **genuine reach × audience quality × trust**, *not* followers.

The models recover this signal from **observable features only** (no label leakage),
which is why follower count ends up near the bottom of feature importance — exactly the
real-world insight the hackathon asks teams to prove.

## 5. Tech stack

- **ML:** scikit-learn (GradientBoosting, RandomForest), pandas, numpy
- **NLP/RAG:** TF-IDF vectoriser + cosine similarity over a brand knowledge base
- **API:** FastAPI + Uvicorn + Pydantic
- **Agent:** modular Python; optional OpenAI hook (LangGraph/CrewAI-compatible design)
- **Frontend:** single self-contained HTML/CSS/JS file — zero external dependencies
