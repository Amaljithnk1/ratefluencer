"""
Ratefluencer AI — Synthetic Data Generator
-------------------------------------------
Creates a realistic influencer dataset with a *defensible* ground-truth
generative process so that downstream ML models learn genuine signal
(neither random noise nor a trivially separable target).

Why synthetic? A 48h hackathon can't scrape millions of real profiles
without rate limits / ToS issues. We instead simulate the underlying
behavioural physics of social platforms and let the models recover it.

Outputs:
    data/influencers.csv   — raw profile + engagement features + hidden labels
"""
import numpy as np
import pandas as pd
import os

RNG = np.random.default_rng(42)
N = 6000

CATEGORIES = ["Tech", "Finance", "Fitness", "Beauty", "Gaming",
              "Food", "Travel", "Business", "Education", "Fashion"]
TIERS = ["nano", "micro", "mid", "macro", "mega"]
TIER_RANGES = {  # follower ranges per tier
    "nano":  (1_000,    10_000),
    "micro": (10_000,   100_000),
    "mid":   (100_000,  500_000),
    "macro": (500_000,  1_000_000),
    "mega":  (1_000_000, 8_000_000),
}


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def make_row():
    tier = RNG.choice(TIERS, p=[0.32, 0.34, 0.18, 0.10, 0.06])
    lo, hi = TIER_RANGES[tier]
    followers = int(RNG.uniform(lo, hi))
    category = RNG.choice(CATEGORIES)

    # --- Hidden "true authenticity" of the account (0..1) ---
    # Some accounts buy followers/engagement. Lower tiers have more bots
    # proportionally because growth-hacking is common.
    bot_propensity = RNG.beta(2, 6)               # most accounts mostly real
    is_fake_heavy = RNG.random() < 0.18           # ~18% are inauthentic
    if is_fake_heavy:
        bot_propensity = RNG.beta(5, 3)           # heavy bot share
    true_authenticity = float(np.clip(1 - bot_propensity, 0.02, 0.99))

    following = int(followers * RNG.uniform(0.002, 0.05) +
                   RNG.uniform(200, 3000) * (1.6 if is_fake_heavy else 1.0))

    # Real engagement rate decays with size (typical platform behaviour).
    base_er = {"nano": 0.08, "micro": 0.045, "mid": 0.028,
               "macro": 0.018, "mega": 0.011}[tier]
    real_er = base_er * RNG.uniform(0.6, 1.5) * (0.6 + 0.8 * true_authenticity)

    # Inauthentic accounts inflate likes but NOT saves/shares/comment quality.
    inflate = (1.0 + (1 - true_authenticity) * RNG.uniform(0.5, 2.5))

    avg_likes = followers * real_er * inflate
    # comments scale with genuine community, suppressed by bots
    comment_ratio = RNG.uniform(0.008, 0.03) * (0.4 + 1.2 * true_authenticity)
    avg_comments = avg_likes * comment_ratio
    # saves & shares are hard to fake -> strong authenticity signal
    save_ratio = RNG.uniform(0.01, 0.06) * (0.3 + 1.4 * true_authenticity)
    avg_saves = avg_likes * save_ratio
    share_ratio = RNG.uniform(0.005, 0.04) * (0.3 + 1.4 * true_authenticity)
    avg_shares = avg_likes * share_ratio
    avg_views = avg_likes * RNG.uniform(6, 22)

    posting_freq = float(np.clip(RNG.normal(4.5, 2.2), 0.3, 21))  # posts/week
    consistency = float(np.clip(RNG.beta(4, 2), 0.05, 0.99))      # 0..1
    account_age_months = float(np.clip(RNG.normal(34, 20), 2, 160))

    # Audience demographics quality (target-market fit proxy)
    audience_quality = float(np.clip(
        RNG.normal(0.6, 0.18) + 0.25 * true_authenticity, 0.05, 0.99))

    # Sudden artificial spikes (bursts of bought engagement)
    spike_score = float(np.clip(
        RNG.normal(0.2, 0.15) + (1 - true_authenticity) * RNG.uniform(0, 0.6),
        0, 1))

    # follower/following imbalance (mass-follow bots)
    ff_ratio = followers / max(following, 1)

    # --- Derived engagement metrics ---
    engagement_rate = (avg_likes + avg_comments) / max(followers, 1)
    save_rate = avg_saves / max(avg_views, 1)
    share_rate = avg_shares / max(avg_views, 1)
    comment_rate = avg_comments / max(avg_likes, 1)

    # ============ GROUND-TRUTH LABELS ============
    # 1) Authenticity score (0..100): function of true_authenticity + noise,
    #    but models only see observable proxies (saves, shares, comments...).
    authenticity_score = np.clip(
        true_authenticity * 100 + RNG.normal(0, 5), 0, 100)

    # 2) Future 90-day growth rate (%). Driven by consistency, posting,
    #    authenticity, novelty(category heat) and being early-stage.
    cat_heat = {"Tech": 1.2, "Finance": 1.15, "Gaming": 1.1, "Business": 1.05,
                "Education": 1.0, "Beauty": 1.0, "Fitness": 0.95,
                "Food": 0.9, "Travel": 0.9, "Fashion": 0.95}[category]
    size_factor = {"nano": 1.4, "micro": 1.1, "mid": 0.8,
                   "macro": 0.55, "mega": 0.4}[tier]
    growth_rate = np.clip(
        (consistency * 18 + (posting_freq / 21) * 12 +
         true_authenticity * 15 + (audience_quality * 8)) *
        size_factor * cat_heat * RNG.uniform(0.6, 1.4) + RNG.normal(0, 3),
        -8, 95)
    growth_score = np.clip(growth_rate * 1.05, 0, 100)

    # 3) Campaign success (BINARY) — the headline Ratefluencer target.
    #    A campaign "succeeds" when genuine reach × audience quality × trust
    #    clears a bar. Vanity followers DON'T help; authentic engagement does.
    logit = (
        2.6 * (engagement_rate / 0.05 - 1) +
        1.8 * (audience_quality - 0.5) * 4 +
        1.6 * (true_authenticity - 0.5) * 4 +
        1.1 * (save_rate / 0.03 - 1) +
        0.9 * (share_rate / 0.02 - 1) +
        0.7 * (consistency - 0.5) * 4 +
        0.5 * (comment_rate / 0.02 - 1) -
        1.4 * spike_score * 2 +
        0.2 * np.log10(max(followers, 1) / 1e4)  # tiny size bonus only
    )
    p_success = sigmoid(logit * 0.6 - 0.75 + RNG.normal(0, 0.4))
    campaign_success = int(RNG.random() < p_success)

    return {
        "category": category, "tier": tier,
        "followers": followers, "following": following,
        "ff_ratio": ff_ratio,
        "avg_likes": avg_likes, "avg_comments": avg_comments,
        "avg_saves": avg_saves, "avg_shares": avg_shares,
        "avg_views": avg_views,
        "posting_freq_per_week": posting_freq,
        "consistency": consistency,
        "account_age_months": account_age_months,
        "audience_quality": audience_quality,
        "spike_score": spike_score,
        "engagement_rate": engagement_rate,
        "save_rate": save_rate, "share_rate": share_rate,
        "comment_rate": comment_rate,
        # labels
        "authenticity_score": authenticity_score,
        "growth_score": growth_score,
        "growth_rate_90d": growth_rate,
        "p_success_true": p_success,
        "campaign_success": campaign_success,
    }


def main():
    rows = [make_row() for _ in range(N)]
    df = pd.DataFrame(rows)
    here = os.path.dirname(__file__)
    out = os.path.join(here, "..", "data", "influencers.csv")
    df.to_csv(out, index=False)
    print(f"Wrote {len(df)} rows -> {os.path.abspath(out)}")
    print(df[["followers", "engagement_rate", "authenticity_score",
              "growth_score", "campaign_success"]].describe().round(3))
    print("Success base rate:", round(df.campaign_success.mean(), 3))


if __name__ == "__main__":
    main()
