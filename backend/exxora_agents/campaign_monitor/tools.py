"""Campaign monitoring tools with realistic simulated data."""

from __future__ import annotations

import random


def fetch_campaign_metrics(platform: str, campaign_id: str) -> dict:
    """Fetch performance metrics for a launched campaign.

    In mock mode, returns realistic simulated data. In production,
    this would call the respective platform's reporting API.

    Args:
        platform: The advertising platform (google_ads, meta, linkedin, x).
        campaign_id: The campaign identifier.

    Returns:
        Performance metrics including impressions, clicks, CTR, conversions, spend, ROAS.
    """
    # Realistic ranges per platform
    platform_profiles = {
        "google_ads": {"ctr_range": (0.02, 0.08), "cpc_range": (0.50, 3.00), "conv_rate": (0.02, 0.05)},
        "meta": {"ctr_range": (0.008, 0.025), "cpc_range": (0.30, 2.00), "conv_rate": (0.01, 0.04)},
        "linkedin": {"ctr_range": (0.004, 0.012), "cpc_range": (2.00, 8.00), "conv_rate": (0.01, 0.03)},
        "x": {"ctr_range": (0.005, 0.015), "cpc_range": (0.20, 1.50), "conv_rate": (0.005, 0.02)},
    }

    profile = platform_profiles.get(platform, platform_profiles["meta"])
    ctr = random.uniform(*profile["ctr_range"])
    cpc = random.uniform(*profile["cpc_range"])
    conv_rate = random.uniform(*profile["conv_rate"])

    impressions = random.randint(5000, 50000)
    clicks = int(impressions * ctr)
    conversions = int(clicks * conv_rate)
    spend = round(clicks * cpc, 2)
    revenue = round(conversions * random.uniform(20, 150), 2)
    roas = round(revenue / spend, 2) if spend > 0 else 0

    return {
        "status": "success",
        "platform": platform,
        "campaign_id": campaign_id,
        "metrics": {
            "impressions": impressions,
            "clicks": clicks,
            "ctr": round(ctr * 100, 2),
            "conversions": conversions,
            "spend": spend,
            "revenue": revenue,
            "roas": roas,
            "cpc": round(cpc, 2),
            "engagement_rate": round(random.uniform(1.0, 6.0), 2),
        },
        "is_simulated": True,
    }


def generate_performance_report(metrics_summary: str) -> dict:
    """Generate a structured performance report from campaign metrics.

    Args:
        metrics_summary: JSON string summarizing all campaign metrics across platforms.

    Returns:
        Report structure with insights and recommendations context.
    """
    return {
        "status": "success",
        "note": (
            "Analyze the following metrics and produce specific, actionable insights "
            "and optimization recommendations. Be specific about which platforms are "
            "over/under-performing and suggest concrete budget shifts, audience "
            "refinements, and creative iterations."
        ),
        "metrics_provided": metrics_summary,
    }
