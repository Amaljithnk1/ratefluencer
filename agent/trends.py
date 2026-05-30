"""
Ratefluencer AI — Trend Discovery + ML Trend Ranking (Track 2)
--------------------------------------------------------------
Discovers candidate trends and ranks them with a transparent ML scoring
function over: growth velocity, search interest, engagement potential,
novelty, audience relevance -> Trend Score (0-100).

Offline mode ships a curated, realistic trend pool (no API keys needed).
If RATEFLUENCER_LIVE=1 and network is available, `fetch_live_trends()`
can pull from public sources (kept optional so demos never break).
"""
import os
import numpy as np

RNG = np.random.default_rng(2026)

# Curated realistic trend pool across the brief's domains.
TREND_POOL = [
    {"topic": "AI agents replacing SaaS dashboards", "domain": "AI",
     "growth_velocity": 0.92, "search_interest": 0.88, "novelty": 0.85},
    {"topic": "Small language models on-device", "domain": "AI",
     "growth_velocity": 0.81, "search_interest": 0.7, "novelty": 0.8},
    {"topic": "Vibe coding with AI", "domain": "Technology",
     "growth_velocity": 0.95, "search_interest": 0.9, "novelty": 0.78},
    {"topic": "Solopreneurs hitting $1M with AI", "domain": "Business",
     "growth_velocity": 0.87, "search_interest": 0.82, "novelty": 0.7},
    {"topic": "The creator economy's shift to micro-paid communities",
     "domain": "Creator Economy",
     "growth_velocity": 0.74, "search_interest": 0.66, "novelty": 0.72},
    {"topic": "AI-native startups raising mega seed rounds", "domain": "Startups",
     "growth_velocity": 0.83, "search_interest": 0.76, "novelty": 0.68},
    {"topic": "Passive income myths debunked", "domain": "Finance",
     "growth_velocity": 0.6, "search_interest": 0.85, "novelty": 0.45},
    {"topic": "Prompt engineering is dead, context engineering is in",
     "domain": "AI",
     "growth_velocity": 0.88, "search_interest": 0.64, "novelty": 0.9},
    {"topic": "Why your portfolio needs AI infrastructure stocks",
     "domain": "Finance",
     "growth_velocity": 0.7, "search_interest": 0.72, "novelty": 0.55},
    {"topic": "Building in public: the 2026 playbook", "domain": "Creator Economy",
     "growth_velocity": 0.66, "search_interest": 0.6, "novelty": 0.6},
    {"topic": "Agentic workflows with n8n + LLMs", "domain": "Technology",
     "growth_velocity": 0.79, "search_interest": 0.58, "novelty": 0.82},
    {"topic": "The 4-hour AI content factory", "domain": "Creator Economy",
     "growth_velocity": 0.9, "search_interest": 0.74, "novelty": 0.75},
]

# How relevant each domain is to a target audience/niche (RAG-lite table)
DOMAIN_AUDIENCE_FIT = {
    "Tech": {"AI": 1.0, "Technology": 1.0, "Startups": 0.8, "Business": 0.7,
             "Finance": 0.5, "Creator Economy": 0.6},
    "Finance": {"Finance": 1.0, "Business": 0.85, "Startups": 0.7, "AI": 0.6,
                "Technology": 0.5, "Creator Economy": 0.5},
    "Business": {"Business": 1.0, "Startups": 0.9, "Finance": 0.8, "AI": 0.7,
                 "Creator Economy": 0.7, "Technology": 0.6},
    "Creator": {"Creator Economy": 1.0, "AI": 0.8, "Business": 0.7,
                "Technology": 0.6, "Startups": 0.6, "Finance": 0.4},
}


def _audience_fit(domain, niche):
    table = DOMAIN_AUDIENCE_FIT.get(niche, DOMAIN_AUDIENCE_FIT["Tech"])
    return table.get(domain, 0.5)


def rank_trends(niche: str = "Tech", top_k: int = 6):
    """ML-style transparent ranking -> Trend Score (0-100)."""
    out = []
    for t in TREND_POOL:
        gv, si, nv = t["growth_velocity"], t["search_interest"], t["novelty"]
        # engagement potential = interaction of velocity & novelty
        engagement_potential = 0.6 * gv + 0.4 * nv
        audience_rel = _audience_fit(t["domain"], niche)
        # Weighted scoring (the brief's exact factors)
        score = (
            0.28 * gv +
            0.22 * si +
            0.22 * engagement_potential +
            0.13 * nv +
            0.15 * audience_rel
        ) * 100
        out.append({
            **t,
            "engagement_potential": round(engagement_potential, 2),
            "audience_relevance": round(audience_rel, 2),
            "trend_score": round(float(score), 1),
        })
    out.sort(key=lambda x: -x["trend_score"])
    return out[:top_k]


def fetch_live_trends(niche="Tech", top_k=6):
    """Optional live mode. Falls back to curated pool on any failure."""
    if os.getenv("RATEFLUENCER_LIVE") != "1":
        return rank_trends(niche, top_k)
    try:
        import urllib.request, json
        # Public Reddit JSON endpoints (no auth). Best-effort only.
        subs = {"Tech": "technology", "Finance": "finance",
                "Business": "business", "Creator": "Entrepreneur"}
        sub = subs.get(niche, "technology")
        url = f"https://www.reddit.com/r/{sub}/hot.json?limit=15"
        req = urllib.request.Request(url, headers={"User-Agent": "ratefluencer/1.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=8).read())
        posts = data["data"]["children"]
        live = []
        for p in posts:
            d = p["data"]
            ups = d.get("ups", 0)
            live.append({
                "topic": d.get("title", "")[:120],
                "domain": niche,
                "growth_velocity": min(ups / 5000, 1.0),
                "search_interest": min(d.get("num_comments", 0) / 1000, 1.0),
                "novelty": RNG.uniform(0.4, 0.9),
            })
        # rank live items with same function
        global TREND_POOL
        backup = TREND_POOL
        TREND_POOL = live or backup
        ranked = rank_trends(niche, top_k)
        TREND_POOL = backup
        return ranked
    except Exception as e:
        print("Live fetch failed, using curated pool:", e)
        return rank_trends(niche, top_k)


if __name__ == "__main__":
    import json
    print(json.dumps(rank_trends("Tech"), indent=2))
