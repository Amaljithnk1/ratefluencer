"""
Ratefluencer AI — REST API Service
----------------------------------
FastAPI service exposing both tracks.

Run:  uvicorn app.api:app --reload --port 8000   (from project root)
Docs: http://localhost:8000/docs

Endpoints:
  POST /score            -> full influencer Ratefluencer report (Track 1)
  POST /match-brands     -> brand recommendations (Track 1)
  GET  /leaderboard      -> ranked demo creators (Track 1)
  GET  /trends?niche=Tech-> ML-ranked trends (Track 2)
  POST /generate         -> full content package for a trend (Track 2)
  POST /predict-virality -> virality score from content features (Track 2)
  GET  /metrics          -> honest model performance report
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ml"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "agent"))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any

import scorer
import virality
from trends import rank_trends, fetch_live_trends
from content_agent import run_full_workflow

app = FastAPI(title="Ratefluencer AI", version="1.0",
              description="Influencer Intelligence + Viral Content Agent")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"],
                   allow_headers=["*"])

HERE = os.path.dirname(__file__)


class Profile(BaseModel):
    category: str = "Tech"
    followers: int = 50000
    following: Optional[int] = None
    avg_likes: Optional[float] = None
    avg_comments: Optional[float] = None
    avg_saves: Optional[float] = None
    avg_shares: Optional[float] = None
    avg_views: Optional[float] = None
    posting_freq_per_week: Optional[float] = None
    consistency: Optional[float] = None
    account_age_months: Optional[float] = None
    audience_quality: Optional[float] = None
    spike_score: Optional[float] = None


class ViralityFeatures(BaseModel):
    features: Dict[str, Any]


class GenReq(BaseModel):
    niche: str = "Tech"
    creator_followers: int = 50000
    trend_index: int = 0


@app.get("/")
def root():
    return {"service": "Ratefluencer AI", "status": "ok",
            "endpoints": ["/score", "/match-brands", "/leaderboard",
                          "/trends", "/generate", "/predict-virality",
                          "/metrics", "/docs"]}


@app.post("/score")
def score(p: Profile):
    return scorer.score_influencer({k: v for k, v in p.dict().items() if v is not None})


@app.post("/match-brands")
def match(p: Profile):
    return {"matches": scorer.match_brands(
        {k: v for k, v in p.dict().items() if v is not None})}


@app.get("/leaderboard")
def leaderboard():
    with open(os.path.join(HERE, "leaderboard.json")) as f:
        return json.load(f)


@app.get("/trends")
def trends(niche: str = "Tech", live: bool = False):
    return fetch_live_trends(niche) if live else rank_trends(niche)


@app.post("/generate")
def generate(req: GenReq):
    ts = rank_trends(req.niche)
    idx = max(0, min(req.trend_index, len(ts) - 1))
    pkg = run_full_workflow(ts[idx], req.creator_followers)
    pkg["reel"].pop("_features", None)
    return pkg


@app.post("/predict-virality")
def predict_virality(req: ViralityFeatures):
    return virality.predict_virality(req.features)


@app.get("/metrics")
def metrics():
    with open(os.path.join(HERE, "metrics.json")) as f:
        return json.load(f)
