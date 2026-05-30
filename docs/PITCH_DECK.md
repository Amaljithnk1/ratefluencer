# 🎤 Ratefluencer AI — Pitch Deck

> Presentation deck for the Ratefluencer AI Hackathon 2026.
> 12 slides · ~6 minute talk track.

---

## Slide 1 — Title
# Ratefluencer AI
### Predict influence before it happens. Generate virality on demand.
*An end-to-end ecosystem covering BOTH hackathon tracks.*

**Talk track:** "Brands spend billions on influencers, yet pick them on follower
counts — a metric that doesn't predict success. We built the AI that fixes both
sides of the problem."

---

## Slide 2 — Problem
- 💸 Billions spent on influencer marketing every year.
- 📉 Selection still driven by **vanity metrics** (followers).
- 🤖 Fake followers & engagement pods waste budgets.
- ⏱️ Creators burn hours hunting trends, scripting, editing, captioning.

**Two broken workflows: brand selection AND content creation.**

---

## Slide 3 — Solution
**One ecosystem, two engines:**
1. **Influencer Intelligence Engine** — scores creators by *predicted business impact*.
2. **Viral Reel Creator Agent** — autonomously turns trends into ready-to-post content.

---

## Slide 4 — Live Proof: follower count is a lie
Permutation importance from our campaign-success model:

```
engagement_rate   ████████████████  0.114   ← #1
audience_quality  ███████████       0.082
spike_score       ███               0.022
comment_rate      ███               0.019
...
following         ▌                 0.005
avg_likes         ▌                 0.005
followers         ▏                 ~bottom   ← vanity metric
```
**The data agrees with the thesis: reach ≠ ROI.**

---

## Slide 5 — Track 1: Ratefluencer Score™
For any creator we output:
- 🎯 **Campaign success probability**
- 🛡️ **Authenticity score** + red-flag detection (bots, spikes, mass-follow)
- 📈 **90-day growth potential**
- 🤝 **Best brand matches** (NLP/RAG)
- 🏆 **Ratefluencer Score™** — `0.55·success + 0.25·authenticity + 0.20·growth`

---

## Slide 6 — Track 2: Autonomous Content Agent
```
trend discovery → ML ranking → reel script → LinkedIn + Instagram
→ virality prediction → self-critique loop → ready-to-publish package
```
- Generates Hook / Story / Insights / CTA scripts.
- Predicts **views, likes, shares, saves before publishing**.
- **Self-optimises** weak drafts (auto-rewrites low-virality hooks).
- Offline templates by default; plug in any LLM (OpenAI/Claude/Gemini) for richer copy.

---

## Slide 7 — AI Architecture
*(show docs/ARCHITECTURE.md diagram)*
Presentation → Intelligence → Model → Data layers.
4 trained models · FastAPI service · self-contained dashboard.

---

## Slide 8 — Machine Learning Models (honest, cross-validated)
| Model | Algorithm | Metric | Score |
|---|---|---|---|
| Campaign Success | GradientBoosting | ROC-AUC (CV) | **0.835 ± 0.010** |
| | | Accuracy / F1 | 0.77 / 0.83 |
| Authenticity | RandomForest | R² / MAE | 0.50 / 12.6 |
| Growth | GradientBoosting | R² / MAE | 0.62 / 7.8 |
| Virality | GradientBoosting | R² (CV) / MAE | **0.873 ± 0.005**  / 7.1 |

*No hard-coded numbers — reproduce with `bash run.sh`.*

---

## Slide 9 — Results / Demo
- 24-creator leaderboard ranked by predicted impact, not followers.
- Live analyzer: drop authenticity → score collapses + flags fire.
- One click turns a trending topic into a full content package with a virality forecast.

---

## Slide 10 — Business Impact
- **For brands:** stop overpaying mega-influencers; find high-ROI micro-creators early.
- **For creators:** 10× content velocity + know what will go viral before posting.
- **Defensible moat:** proprietary scoring + a feedback loop that learns from real
  engagement (roadmap).

---

## Slide 11 — Future Enhancements
- Live data ingestion (Instagram Graph, YouTube, Reddit, LinkedIn APIs).
- XGBoost/LightGBM + temporal models for time-series growth.
- Real video generation (Runway/Veo) + voiceover (ElevenLabs) wired into the agent.
- Reinforcement loop: learn from published-post performance → improve recommendations.
- Vector DB (FAISS/pgvector) for production-scale brand & creator matching.

---

## Slide 12 — Close
# Ratefluencer AI
**Influencer intelligence + viral content + creator growth — one platform.**
*Predict influence before it happens.*

→ `bash run.sh` · open `app/index.html` · `uvicorn app.api:app`
