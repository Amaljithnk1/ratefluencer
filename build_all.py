"""
Ratefluencer AI — cross-platform build (Windows/Mac/Linux).
Replaces run.sh. Trains all models from scratch (so they match YOUR
scikit-learn version), builds the leaderboard, content packages, metrics,
and the self-contained dashboard.

Usage:  python build_all.py
"""
import os, sys, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable  # use the same Python that launched this script


def run(label, *args):
    print(f"\n==> {label}")
    subprocess.run([PY, *args], cwd=HERE, check=True)


def main():
    run("[1/6] Generating synthetic influencer dataset",
        os.path.join("ml", "generate_data.py"))
    run("[2/6] Training influencer models (campaign/authenticity/growth)",
        os.path.join("ml", "train.py"))
    run("[3/6] Training virality model (Track 2)",
        os.path.join("ml", "virality.py"))
    run("[4/6] Building influencer leaderboard",
        os.path.join("ml", "build_leaderboard.py"))

    print("\n==> [5/6] Generating ranked trends + content packages")
    sys.path.insert(0, os.path.join(HERE, "agent"))
    sys.path.insert(0, os.path.join(HERE, "ml"))
    from trends import rank_trends
    from content_agent import run_full_workflow
    trends = rank_trends("Tech", 6)
    packages = [run_full_workflow(t, 85000) for t in trends[:4]]
    for p in packages:
        p["reel"].pop("_features", None)
    with open(os.path.join(HERE, "app", "content.json"), "w") as f:
        json.dump({"trends": trends, "packages": packages}, f, indent=2)
    m = json.load(open(os.path.join(HERE, "ml", "artifacts", "metrics.json")))
    v = json.load(open(os.path.join(HERE, "ml", "artifacts", "virality_metrics.json")))
    with open(os.path.join(HERE, "app", "metrics.json"), "w") as f:
        json.dump({"campaign": m["campaign_success"], "authenticity": m["authenticity"],
                   "growth": m["growth"], "virality": v}, f, indent=2)
    print("Content + metrics written.")

    run("[6/6] Building self-contained dashboard (app/index.html)",
        os.path.join("app", "build_dashboard.py"))

    print("\nBuild complete.")
    print("  - Open the dashboard:  app\\index.html  (double-click it)")
    print("  - Launch the API:      uvicorn app.api:app --port 8000")


if __name__ == "__main__":
    main()
