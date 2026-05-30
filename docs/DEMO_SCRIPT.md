# 🎬 Ratefluencer AI — 6-Minute Demo Script

Use this as the voiceover/run-of-show for the required 5–7 minute demo video.

---

### [0:00–0:30] Hook & problem
> "Brands spend billions on influencers — and pick them based on follower
> counts. But follower count doesn't predict whether a campaign works.
> Ratefluencer AI fixes both sides of influencer marketing: finding the
> right creators, and creating viral content automatically."

Open `app/index.html` on the **Overview** tab.

### [0:30–1:30] Proof the thesis (Overview tab)
- Point at the KPI strip: **Campaign AUC 0.835**, **Virality R² 0.873**.
- Scroll to *"The thesis, proven"* — show the feature-importance bars.
> "Our model says engagement quality and audience authenticity drive success.
> Follower count? Near the bottom. The data proves the vanity metric is a lie."

### [1:30–2:45] Influencer Intelligence (Leaderboard + Analyzer)
- **Leaderboard tab:** "24 creators ranked by predicted *business impact*. Notice
  authentic nano/micro creators outrank some mega accounts." Click a metric header
  to re-sort live.
- **Score an Influencer tab:** keep defaults → "Strong, 71." Then drop *audience
  quality* to 0.2 and raise *spike risk* to 0.8 → score collapses, red flags fire.
> "Live inference. Lower the authenticity and the engine instantly demotes the
> creator and flags bot behaviour."

### [2:45–4:30] Viral Content Agent (Content tab)
- Show **ML-ranked trends** with Trend Scores.
- Click **Generate** on the top trend.
> "The agent discovers and ranks trends, then in one click produces a full reel
> script — hook, story, insights, CTA — plus a LinkedIn post and Instagram caption
> with hashtags. And before anything is published it predicts the virality score
> and expected views, likes, and shares."
- Highlight the **Virality 86 / 480K expected views** cards and the self-optimise note.

### [4:30–5:15] Models tab (credibility)
> "Everything is backed by real, cross-validated models — not hard-coded numbers.
> Here's the confusion matrix and the honest metrics. Reproduce it all with one
> command: `bash run.sh`."

### [5:15–6:00] Architecture + API + close
- Flash `docs/ARCHITECTURE.md` diagram.
- Show terminal: `uvicorn app.api:app` → open `/docs` → run `/score` once.
> "Web dashboard, REST API, autonomous agent, and a reproducible ML pipeline.
> Ratefluencer AI: predict influence before it happens, and generate virality on
> demand. Thank you."

---

**Pro tips**
- Pre-run `bash run.sh` before recording so artifacts exist.
- The dashboard works fully offline — no network needed during the demo.
- If you have an `OPENAI_API_KEY`, export it before generating to show LLM-quality
  copy; otherwise the built-in templates look great too.
