"""
Ratefluencer AI — Virality Prediction Engine (Track 2)
------------------------------------------------------
Trains a model that predicts a Virality Score (0-100) for a piece of
short-form content BEFORE publishing, from content + creator + trend features.

Generates its own synthetic-but-defensible dataset (content physics:
hook strength, trend heat, creator reach, posting time, length, CTA...).

Artifacts -> ml/artifacts/virality_reg.joblib , virality_metrics.json
"""
import os, json, joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import r2_score, mean_absolute_error

RNG = np.random.default_rng(11)
HERE = os.path.dirname(__file__)
ART = os.path.join(HERE, "artifacts")
os.makedirs(ART, exist_ok=True)

FEATS = ["hook_strength", "trend_score", "creator_reach_log", "novelty",
         "length_sec", "has_cta", "caption_sentiment", "hashtag_count",
         "posting_hour_quality", "category_heat", "thumbnail_quality"]


def _gen(n=8000):
    rows = []
    for _ in range(n):
        hook = RNG.uniform(0, 1)
        trend = RNG.uniform(0, 1)
        reach = RNG.uniform(3, 7)            # log10 followers
        novelty = RNG.uniform(0, 1)
        length = RNG.uniform(8, 90)
        cta = RNG.integers(0, 2)
        sent = RNG.uniform(-0.3, 1)
        tags = RNG.integers(0, 30)
        hour_q = RNG.uniform(0, 1)
        cat_heat = RNG.uniform(0.4, 1.2)
        thumb = RNG.uniform(0, 1)

        # length sweet-spot ~ 21-34s
        length_pen = -((length - 27) / 27) ** 2
        # hashtag sweet-spot ~ 5-12
        tag_pen = -((tags - 8) / 12) ** 2

        v = (2.4 * hook + 2.0 * trend + 1.2 * (reach - 3) / 4 +
             1.3 * novelty + 1.1 * length_pen + 0.5 * cta +
             0.6 * sent + 0.5 * tag_pen + 0.8 * hour_q +
             1.0 * (cat_heat - 0.4) + 0.7 * thumb)
        v = v + RNG.normal(0, 0.6)
        # Calibrated so elite content lands ~85-95 (not pinned at 100) and the
        # score distribution is realistically spread across the 0-100 range.
        score = 100 / (1 + np.exp(-(v - 4.6) * 0.78))
        rows.append([hook, trend, reach, novelty, length, cta, sent,
                     tags, hour_q, cat_heat, thumb, score])
    df = pd.DataFrame(rows, columns=FEATS + ["virality_score"])
    return df


def train():
    df = _gen()
    X, y = df[FEATS], df["virality_score"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=11)
    model = GradientBoostingRegressor(n_estimators=350, max_depth=3,
                                      learning_rate=0.05, subsample=0.9,
                                      random_state=11)
    model.fit(Xtr, ytr)
    p = model.predict(Xte)
    cv = cross_val_score(model, X, y, cv=5, scoring="r2")
    metrics = {
        "model": "GradientBoostingRegressor",
        "test_r2": round(float(r2_score(yte, p)), 4),
        "cv_r2_mean": round(float(cv.mean()), 4),
        "cv_r2_std": round(float(cv.std()), 4),
        "test_mae": round(float(mean_absolute_error(yte, p)), 4),
        "n": len(df),
    }
    joblib.dump(model, os.path.join(ART, "virality_reg.joblib"))
    with open(os.path.join(ART, "virality_metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    print(json.dumps(metrics, indent=2))


# ---------- inference helpers used by the agent ----------
_model = None


def _load():
    global _model
    if _model is None:
        _model = joblib.load(os.path.join(ART, "virality_reg.joblib"))
    return _model


def predict_virality(features: dict) -> dict:
    m = _load()
    row = pd.DataFrame([{k: features.get(k, 0) for k in FEATS}])
    score = float(np.clip(m.predict(row)[0], 0, 100))
    # translate score into expected reach metrics relative to creator size
    followers = 10 ** features.get("creator_reach_log", 4.5)
    mult = score / 50.0
    return {
        "virality_score": round(score, 1),
        "expected_views": int(followers * mult * RNG.uniform(2.5, 5.0)),
        "expected_likes": int(followers * mult * RNG.uniform(0.08, 0.18)),
        "expected_shares": int(followers * mult * RNG.uniform(0.01, 0.04)),
        "expected_saves": int(followers * mult * RNG.uniform(0.02, 0.06)),
        "confidence": "high" if score > 70 or score < 30 else "medium",
    }


if __name__ == "__main__":
    train()
