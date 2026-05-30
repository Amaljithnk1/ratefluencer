#!/usr/bin/env bash
# Ratefluencer AI — one-command reproducible build.
# Trains all models from scratch, builds the leaderboard, content packages,
# and the self-contained dashboard. Then prints how to launch the API.
set -e
cd "$(dirname "$0")"

echo "==> [1/6] Generating synthetic influencer dataset"
python3 ml/generate_data.py

echo "==> [2/6] Training influencer models (campaign / authenticity / growth)"
python3 ml/train.py

echo "==> [3/6] Training virality model (Track 2)"
python3 ml/virality.py

echo "==> [4/6] Building influencer leaderboard"
python3 ml/build_leaderboard.py

echo "==> [5/6] Generating ranked trends + content packages"
python3 - <<'PY'
import sys, json
sys.path.insert(0,'agent'); sys.path.insert(0,'ml')
from trends import rank_trends
from content_agent import run_full_workflow
trends = rank_trends('Tech', 6)
packages = [run_full_workflow(t, 85000) for t in trends[:4]]
for p in packages: p['reel'].pop('_features', None)
json.dump({'trends': trends, 'packages': packages}, open('app/content.json','w'), indent=2)
m=json.load(open('ml/artifacts/metrics.json'))
v=json.load(open('ml/artifacts/virality_metrics.json'))
json.dump({'campaign':m['campaign_success'],'authenticity':m['authenticity'],
           'growth':m['growth'],'virality':v}, open('app/metrics.json','w'), indent=2)
print('Content + metrics written.')
PY

echo "==> [6/6] Building self-contained dashboard (app/index.html)"
python3 app/build_dashboard.py

echo ""
echo "✅ Build complete."
echo "   • Open the dashboard:   app/index.html  (works offline)"
echo "   • Launch the API:       uvicorn app.api:app --reload --port 8000"
echo "   • API docs:             http://localhost:8000/docs"
