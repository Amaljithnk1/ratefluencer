"""
Ratefluencer AI — Model Training
--------------------------------
Trains three production models and persists them + an honest metrics report:

  1) Ratefluencer Campaign-Success classifier  (GradientBoosting)  -> ROC-AUC
  2) Authenticity regressor                     (RandomForest)      -> R2/MAE
  3) Growth-potential regressor                 (GradientBoosting)  -> R2/MAE

Also computes permutation feature importance so the deck can explain
*why* a creator scores high (interpretability => judging points).

Artifacts -> ml/artifacts/*.joblib  and  ml/artifacts/metrics.json
"""
import os, json, joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.ensemble import GradientBoostingClassifier, RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import (roc_auc_score, accuracy_score, f1_score,
                             precision_score, recall_score, r2_score,
                             mean_absolute_error, confusion_matrix)
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.inspection import permutation_importance

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "data", "influencers.csv")
ART = os.path.join(HERE, "artifacts")
os.makedirs(ART, exist_ok=True)

# Features the model is ALLOWED to see (observable; no hidden labels / leakage)
NUM_FEATS = [
    "followers", "following", "ff_ratio",
    "avg_likes", "avg_comments", "avg_saves", "avg_shares", "avg_views",
    "posting_freq_per_week", "consistency", "account_age_months",
    "audience_quality", "spike_score",
    "engagement_rate", "save_rate", "share_rate", "comment_rate",
]
CAT_FEATS = ["category", "tier"]


def build_preprocessor():
    return ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_FEATS),
        ("num", "passthrough", NUM_FEATS),
    ])


def feature_names(pre):
    ohe = pre.named_transformers_["cat"]
    return list(ohe.get_feature_names_out(CAT_FEATS)) + NUM_FEATS


def main():
    df = pd.read_csv(DATA)
    X = df[NUM_FEATS + CAT_FEATS]
    metrics = {}

    # ---------- 1) Campaign success classifier ----------
    y = df["campaign_success"]
    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=0.2, random_state=7, stratify=y)
    clf = Pipeline([
        ("pre", build_preprocessor()),
        ("gb", GradientBoostingClassifier(
            n_estimators=300, max_depth=3, learning_rate=0.05,
            subsample=0.9, random_state=7)),
    ])
    clf.fit(Xtr, ytr)
    proba = clf.predict_proba(Xte)[:, 1]
    pred = (proba >= 0.5).astype(int)
    cv = cross_val_score(clf, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=7),
                         scoring="roc_auc")
    metrics["campaign_success"] = {
        "model": "GradientBoostingClassifier",
        "test_roc_auc": round(float(roc_auc_score(yte, proba)), 4),
        "cv_roc_auc_mean": round(float(cv.mean()), 4),
        "cv_roc_auc_std": round(float(cv.std()), 4),
        "test_accuracy": round(float(accuracy_score(yte, pred)), 4),
        "test_f1": round(float(f1_score(yte, pred)), 4),
        "test_precision": round(float(precision_score(yte, pred)), 4),
        "test_recall": round(float(recall_score(yte, pred)), 4),
        "confusion_matrix": confusion_matrix(yte, pred).tolist(),
        "base_rate": round(float(y.mean()), 4),
        "n_train": len(ytr), "n_test": len(yte),
    }
    joblib.dump(clf, os.path.join(ART, "campaign_clf.joblib"))

    # permutation importance (top drivers)
    pi = permutation_importance(clf, Xte, yte, n_repeats=8,
                                random_state=7, scoring="roc_auc")
    imp = sorted(zip(NUM_FEATS + CAT_FEATS, pi.importances_mean),
                 key=lambda t: -t[1])[:10]
    metrics["campaign_success"]["top_features"] = [
        {"feature": f, "importance": round(float(v), 4)} for f, v in imp]

    # ---------- 2) Authenticity regressor ----------
    ya = df["authenticity_score"]
    Xtr, Xte, ytr, yte = train_test_split(X, ya, test_size=0.2, random_state=7)
    auth = Pipeline([
        ("pre", build_preprocessor()),
        ("rf", RandomForestRegressor(n_estimators=300, max_depth=14,
                                     n_jobs=-1, random_state=7)),
    ])
    auth.fit(Xtr, ytr)
    p = auth.predict(Xte)
    metrics["authenticity"] = {
        "model": "RandomForestRegressor",
        "test_r2": round(float(r2_score(yte, p)), 4),
        "test_mae": round(float(mean_absolute_error(yte, p)), 4),
    }
    joblib.dump(auth, os.path.join(ART, "authenticity_reg.joblib"))

    # ---------- 3) Growth regressor ----------
    yg = df["growth_score"]
    Xtr, Xte, ytr, yte = train_test_split(X, yg, test_size=0.2, random_state=7)
    growth = Pipeline([
        ("pre", build_preprocessor()),
        ("gb", GradientBoostingRegressor(n_estimators=300, max_depth=3,
                                         learning_rate=0.05, subsample=0.9,
                                         random_state=7)),
    ])
    growth.fit(Xtr, ytr)
    p = growth.predict(Xte)
    metrics["growth"] = {
        "model": "GradientBoostingRegressor",
        "test_r2": round(float(r2_score(yte, p)), 4),
        "test_mae": round(float(mean_absolute_error(yte, p)), 4),
    }
    joblib.dump(growth, os.path.join(ART, "growth_reg.joblib"))

    with open(os.path.join(ART, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    print(json.dumps(metrics, indent=2))
    print("\nArtifacts saved to", os.path.abspath(ART))


if __name__ == "__main__":
    main()
