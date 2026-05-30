"""Build a demo leaderboard JSON from sampled creators (used by dashboard)."""
import os, sys, json
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from scorer import score_influencer

HERE = os.path.dirname(__file__)
df = pd.read_csv(os.path.join(HERE, "..", "data", "influencers.csv"))

HANDLES = ["@aimaxwell", "@codecat", "@finbysara", "@growthgita", "@reelraj",
           "@techtanvi", "@hustleharsh", "@cryptokiran", "@beautybymaya",
           "@gamingguru", "@chefchaya", "@wanderwill", "@saassam", "@learnleo",
           "@stylestar", "@deepdivedev", "@moneymitra", "@buildwithben",
           "@viralvani", "@startupsoph", "@aiavni", "@quantqasim",
           "@fitfarah", "@pixelpriya"]

sample = df.sample(len(HANDLES), random_state=3).reset_index(drop=True)
sample["handle"] = HANDLES

rows = []
for _, r in sample.iterrows():
    rep = score_influencer(r.to_dict())
    rows.append({
        "handle": r["handle"],
        "category": r["category"],
        "tier": rep["tier"],
        "followers": int(r["followers"]),
        "engagement_rate_pct": rep["engagement_rate_pct"],
        "ratefluencer_score": rep["ratefluencer_score"],
        "campaign_success_prob": rep["campaign_success_prob"],
        "authenticity_score": rep["authenticity_score"],
        "growth_score": rep["growth_score"],
        "best_brand": rep["top_brands"][0]["brand"],
        "verdict": rep["verdict"],
        "flags": rep["flags"],
    })

rows.sort(key=lambda x: -x["ratefluencer_score"])
for i, r in enumerate(rows, 1):
    r["rank"] = i

out = os.path.join(HERE, "..", "app", "leaderboard.json")
with open(out, "w") as f:
    json.dump(rows, f, indent=2)
print(f"Wrote leaderboard with {len(rows)} creators -> {out}")
print("Top 3:", [(r["handle"], r["ratefluencer_score"]) for r in rows[:3]])
