"""
Ratefluencer AI — Unified Scoring + Brand Matching Engine
---------------------------------------------------------
Loads trained artifacts and exposes a clean API used by the dashboard,
the API service and the agent.

Public functions:
    score_influencer(profile: dict) -> dict     # full Ratefluencer report
    rank_influencers(df) -> DataFrame           # batch ranking
    match_brands(profile, top_k) -> list        # NLP/RAG brand matching
"""
import os, json, joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

HERE = os.path.dirname(__file__)
ART = os.path.join(HERE, "artifacts")

_clf = joblib.load(os.path.join(ART, "campaign_clf.joblib"))
_auth = joblib.load(os.path.join(ART, "authenticity_reg.joblib"))
_growth = joblib.load(os.path.join(ART, "growth_reg.joblib"))

NUM_FEATS = [
    "followers", "following", "ff_ratio",
    "avg_likes", "avg_comments", "avg_saves", "avg_shares", "avg_views",
    "posting_freq_per_week", "consistency", "account_age_months",
    "audience_quality", "spike_score",
    "engagement_rate", "save_rate", "share_rate", "comment_rate",
]
CAT_FEATS = ["category", "tier"]

# ---------------- Brand knowledge base (for RAG-style matching) ----------------
BRANDS = [
    {"name": "NovaTech Devices", "category": "Tech",
     "desc": "consumer electronics smartphones gadgets AI hardware reviews unboxing developer tools",
     "budget": "macro", "audience": "tech enthusiasts gen-z millennials"},
    {"name": "QuantLedger Finance", "category": "Finance",
     "desc": "personal finance investing stocks crypto trading wealth fintech app budgeting",
     "budget": "mid", "audience": "young professionals investors"},
    {"name": "PulseFit Nutrition", "category": "Fitness",
     "desc": "supplements protein workout gym health wellness fitness coaching nutrition",
     "budget": "micro", "audience": "fitness gym goers athletes"},
    {"name": "GlowLab Beauty", "category": "Beauty",
     "desc": "skincare cosmetics makeup serum routine self care clean beauty",
     "budget": "macro", "audience": "beauty lovers women gen-z"},
    {"name": "RaidByte Gaming", "category": "Gaming",
     "desc": "gaming gear esports streaming pc peripherals headsets keyboards rgb",
     "budget": "mid", "audience": "gamers streamers esports fans"},
    {"name": "Forkful Foods", "category": "Food",
     "desc": "recipes cooking meal kits restaurants snacks food delivery culinary",
     "budget": "micro", "audience": "foodies home cooks families"},
    {"name": "Wander Co", "category": "Travel",
     "desc": "travel booking flights hotels backpacking luggage adventure tourism",
     "budget": "mid", "audience": "travelers digital nomads adventure seekers"},
    {"name": "Scaleworks SaaS", "category": "Business",
     "desc": "b2b saas productivity startup tools entrepreneurship marketing crm automation",
     "budget": "mid", "audience": "founders professionals marketers"},
    {"name": "MindSpark EdTech", "category": "Education",
     "desc": "online courses learning coding bootcamp study skills career upskilling",
     "budget": "micro", "audience": "students learners career switchers"},
    {"name": "Threadline Apparel", "category": "Fashion",
     "desc": "clothing streetwear sustainable fashion accessories style outfits ootd",
     "budget": "macro", "audience": "fashion lovers gen-z trendsetters"},
    {"name": "Helix AI Cloud", "category": "Tech",
     "desc": "developer cloud ai api machine learning llm infrastructure devtools data",
     "budget": "mid", "audience": "developers data scientists engineers"},
    {"name": "Vitalis Wellness", "category": "Fitness",
     "desc": "wellness mindfulness yoga mental health sleep recovery wearables",
     "budget": "micro", "audience": "wellness health conscious"},
]

_brand_corpus = [f"{b['category']} {b['desc']} {b['audience']}" for b in BRANDS]
_vec = TfidfVectorizer(stop_words="english")
_brand_vecs = _vec.fit_transform(_brand_corpus)


def _tier_from_followers(f):
    if f < 10_000: return "nano"
    if f < 100_000: return "micro"
    if f < 500_000: return "mid"
    if f < 1_000_000: return "macro"
    return "mega"


def _derive(profile: dict) -> dict:
    """Fill derived/optional fields so the API is forgiving to partial input."""
    p = dict(profile)
    f = max(int(p.get("followers", 1000)), 1)
    fol = max(int(p.get("following", max(int(f * 0.01), 100))), 1)
    p.setdefault("following", fol)
    p["ff_ratio"] = f / fol
    likes = p.get("avg_likes", f * 0.04)
    comments = p.get("avg_comments", likes * 0.02)
    saves = p.get("avg_saves", likes * 0.03)
    shares = p.get("avg_shares", likes * 0.02)
    views = p.get("avg_views", likes * 12)
    p.update(avg_likes=likes, avg_comments=comments, avg_saves=saves,
             avg_shares=shares, avg_views=views)
    p.setdefault("posting_freq_per_week", 4.0)
    p.setdefault("consistency", 0.7)
    p.setdefault("account_age_months", 24.0)
    p.setdefault("audience_quality", 0.6)
    p.setdefault("spike_score", 0.2)
    p["engagement_rate"] = (likes + comments) / f
    p["save_rate"] = saves / max(views, 1)
    p["share_rate"] = shares / max(views, 1)
    p["comment_rate"] = comments / max(likes, 1)
    p.setdefault("category", "Tech")
    p["tier"] = p.get("tier") or _tier_from_followers(f)
    return p


def _frame(p):
    return pd.DataFrame([{k: p[k] for k in NUM_FEATS + CAT_FEATS}])


def match_brands(profile: dict, top_k: int = 4):
    p = _derive(profile)
    query = (f"{p['category']} engagement audience quality "
             f"{'authentic' if p['spike_score'] < 0.4 else ''} "
             f"{p['tier']} creator content")
    qv = _vec.transform([query])
    sims = cosine_similarity(qv, _brand_vecs)[0]
    # boost exact category & budget-tier fit
    out = []
    for i, b in enumerate(BRANDS):
        score = sims[i]
        if b["category"] == p["category"]:
            score += 0.35
        if b["budget"] == p["tier"]:
            score += 0.1
        out.append((score, b))
    out.sort(key=lambda t: -t[0])
    mx = max(s for s, _ in out) or 1.0
    return [{
        "brand": b["name"], "category": b["category"],
        "match_score": round(float(min(s / mx, 1.0) * 100), 1),
        "why": f"{b['category']} fit · target: {b['audience']}",
    } for s, b in out[:top_k]]


def score_influencer(profile: dict) -> dict:
    p = _derive(profile)
    X = _frame(p)
    success_p = float(_clf.predict_proba(X)[0, 1])
    authenticity = float(np.clip(_auth.predict(X)[0], 0, 100))
    growth = float(np.clip(_growth.predict(X)[0], 0, 100))

    # Composite Ratefluencer Score (0..100): business-impact weighted blend.
    # Campaign-success probability is the primary driver (it's what brands pay
    # for); authenticity gates it (fake accounts get penalised); growth adds
    # upside (catch creators before they blow up).
    success_score = success_p * 100
    rate_score = (0.55 * success_score +
                  0.25 * authenticity +
                  0.20 * growth)
    # hard authenticity penalty for bot-heavy accounts
    if authenticity < 40:
        rate_score *= 0.75
    rate_score = float(np.clip(rate_score, 0, 100))

    brands = match_brands(p)
    return {
        "ratefluencer_score": round(rate_score, 1),
        "campaign_success_prob": round(success_p * 100, 1),
        "authenticity_score": round(authenticity, 1),
        "growth_score": round(growth, 1),
        "brand_match_score": round(brands[0]["match_score"], 1) if brands else 0,
        "tier": p["tier"],
        "engagement_rate_pct": round(p["engagement_rate"] * 100, 2),
        "top_brands": brands,
        "verdict": _verdict(rate_score, authenticity),
        "flags": _flags(p, authenticity),
    }


def _verdict(score, auth):
    if auth < 40:
        return "⚠️ High fake-engagement risk — verify before partnering"
    if score >= 80: return "🟢 Elite — prioritise for premium campaigns"
    if score >= 65: return "🟢 Strong — great ROI potential"
    if score >= 50: return "🟡 Moderate — fit-dependent"
    return "🔴 Weak — likely low campaign ROI"


def _flags(p, auth):
    flags = []
    if p["spike_score"] > 0.5:
        flags.append("Suspicious engagement spikes detected")
    if p["ff_ratio"] < 2 and p["followers"] > 50_000:
        flags.append("Low follower/following ratio (mass-follow pattern)")
    if p["comment_rate"] < 0.01:
        flags.append("Unusually low comment-to-like ratio")
    if auth < 50:
        flags.append("Authenticity below safe threshold")
    if not flags:
        flags.append("No major red flags")
    return flags


def rank_influencers(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, r in df.iterrows():
        rep = score_influencer(r.to_dict())
        rows.append({
            "handle": r.get("handle", ""),
            "category": r.get("category", ""),
            "followers": int(r.get("followers", 0)),
            "ratefluencer_score": rep["ratefluencer_score"],
            "campaign_success_prob": rep["campaign_success_prob"],
            "authenticity_score": rep["authenticity_score"],
            "growth_score": rep["growth_score"],
            "best_brand": rep["top_brands"][0]["brand"] if rep["top_brands"] else "",
        })
    out = pd.DataFrame(rows).sort_values("ratefluencer_score", ascending=False)
    out.insert(0, "rank", range(1, len(out) + 1))
    return out.reset_index(drop=True)


if __name__ == "__main__":
    demo = {"category": "Tech", "followers": 85000, "following": 800,
            "avg_likes": 6200, "avg_comments": 180, "avg_saves": 240,
            "avg_shares": 150, "avg_views": 90000, "posting_freq_per_week": 5,
            "consistency": 0.82, "account_age_months": 28,
            "audience_quality": 0.78, "spike_score": 0.15}
    print(json.dumps(score_influencer(demo), indent=2))
