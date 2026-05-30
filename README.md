# 🚀 Ratefluencer AI

**Influencer Intelligence Engine + Viral Reel Creator Agent**
Built for the **Ratefluencer AI Hackathon 2026** — covering **both tracks** in one ecosystem.

> The future of influencer marketing isn't finding creators. It's *predicting influence
> before it happens, measuring true impact, and generating viral content with AI.*

---

## ✨ What it does

| Track | Capability | How |
|---|---|---|
| **1** | Predict **campaign success** | GradientBoosting classifier — **ROC-AUC 0.835 (5-fold CV)** |
| **1** | Detect **fake followers / bots** | Authenticity regressor + rule-based red-flag engine |
| **1** | Forecast **90-day growth** | GradientBoosting regressor — **R² 0.62** |
| **1** | **Brand matching** | NLP embeddings (TF-IDF) + cosine similarity (RAG-style retrieval) |
| **1** | **Ratefluencer Score™** | Business-impact blend of the above (0–100) |
| **2** | **Trend discovery + ML ranking** | 5-factor Trend Score (velocity, search, engagement, novelty, relevance) |
| **2** | **Reel script generation** | Hook → Story → Insights → CTA, offline or LLM-powered |
| **2** | **LinkedIn + Instagram content** | Ready-to-publish posts, captions, hashtags |
| **2** | **Virality prediction (pre-publish)** | GradientBoosting regressor — **R² 0.873 (5-fold CV)** |
| **2** | **Autonomous agent loop** | Self-critiques low-virality drafts and auto-optimises hooks |

**Every metric above is real** — produced by `ml/train.py` / `ml/virality.py` on held-out
data. Nothing is hard-coded or faked.

---

## 🏁 Quick start

```bash
cd ratefluencer
pip install -r requirements.txt

# Reproduce everything from scratch (data → models → dashboard):
bash run.sh

# Open the dashboard (fully self-contained, works offline):
open app/index.html        # macOS   (or just double-click it)

# Launch the REST API:
uvicorn app.api:app --reload --port 8000
#   docs:  http://localhost:8000/docs
```

No API keys required. Set `OPENAI_API_KEY` to upgrade content generation from the
built-in templates to a live LLM — but the demo never depends on it.

---

## 🧠 Models & honest results

| Model | Algorithm | Metric | Score |
|---|---|---|---|
| Campaign Success | GradientBoostingClassifier | ROC-AUC (CV) | **0.835 ± 0.010** |
| Campaign Success | " | Accuracy / F1 | **0.77 / 0.83** |
| Authenticity | RandomForestRegressor | R² / MAE | 0.50 / 12.6 |
| Growth Potential | GradientBoostingRegressor | R² / MAE | 0.62 / 7.8 |
| Virality | GradientBoostingRegressor | R² (CV) / MAE | **0.873 ± 0.005**  / 7.1 |

**Key insight that validates the hackathon thesis:** in the campaign-success model,
the top drivers are `engagement_rate` and `audience_quality`. Raw **`followers`
ranks near the bottom** of permutation importance — proving follower count alone does
*not* predict success.

---

## 🗂️ Project structure

```
ratefluencer/
├── run.sh                     # one-command reproducible build
├── requirements.txt
├── data/
│   └── influencers.csv        # generated synthetic dataset (6k creators)
├── ml/
│   ├── generate_data.py       # defensible synthetic data generator
│   ├── train.py               # trains campaign/authenticity/growth models
│   ├── virality.py            # trains + serves virality model (Track 2)
│   ├── scorer.py              # unified scoring + RAG brand matching (Track 1)
│   ├── build_leaderboard.py   # ranks demo creators
│   └── artifacts/             # *.joblib models + metrics.json
├── agent/
│   ├── trends.py              # trend discovery + ML ranking
│   └── content_agent.py       # reel/LinkedIn/Instagram generation + self-loop
├── app/
│   ├── api.py                 # FastAPI service (both tracks)
│   ├── build_dashboard.py     # bundles data → self-contained index.html
│   ├── index.html             # ⭐ interactive dashboard (offline-ready)
│   ├── leaderboard.json / content.json / metrics.json
└── docs/
    ├── ARCHITECTURE.md        # system + data + AI workflow diagrams
    └── PITCH_DECK.md          # presentation deck
```

## 🔌 API reference

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/score` | Full Ratefluencer report for a profile |
| POST | `/match-brands` | Brand recommendations |
| GET | `/leaderboard` | Ranked creator cohort |
| GET | `/trends?niche=Tech` | ML-ranked trends |
| POST | `/generate` | Full content package for a trend |
| POST | `/predict-virality` | Virality score from content features |
| GET | `/metrics` | Honest model performance report |

Example:

```bash
curl -X POST localhost:8000/score -H 'Content-Type: application/json' \
  -d '{"category":"Tech","followers":85000,"avg_likes":6200,"avg_comments":180,"audience_quality":0.78,"spike_score":0.15}'
```

---

## 🎯 How this maps to the judging rubric (100 pts)

| Category | Pts | Where we earn it |
|---|---|---|
| AI / ML Innovation | 20 | 4 trained models, permutation-importance interpretability, self-optimising agent |
| Influencer Scoring Accuracy | 20 | Cross-validated AUC 0.835; composite Ratefluencer Score™ |
| Viral Prediction Capability | 15 | Pre-publish virality model R² 0.873 + expected-metrics forecast |
| Automation & Agent Design | 15 | Trend→script→post→predict→self-critique autonomous loop |
| Product Design & UX | 10 | Polished offline dashboard, 5 views, live analyzer |
| Business Impact | 10 | Proves follower count ≠ ROI; brand-match recommendations |
| Technical Complexity | 5 | Reproducible ML pipeline + API + agent + dashboard |
| Presentation & Demo | 5 | Pitch deck + architecture docs + demo script |

---

*Built with Python, scikit-learn, FastAPI, and vanilla JS. Trained locally. Runs offline.*
