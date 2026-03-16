"""Campaign monitoring tools for advertising platforms.

Each tool builds requests matching real platform reporting API schemas.
In mock mode (EXXORA_MOCK_ADS=true), returns realistic simulated data
shaped like real API responses. Set EXXORA_MOCK_ADS=false with valid
credentials to make actual reporting API calls — only a credential
swap is needed.
"""

from __future__ import annotations

import logging
import random
from datetime import datetime, timedelta, timezone
from typing import Any

from ..shared.config import MOCK_ADS

logger = logging.getLogger(__name__)


def _now() -> datetime:
    return datetime.now(tz=timezone.utc)


async def fetch_campaign_metrics(
    platform: str,
    campaign_id: str,
    date_range: str = "last_7_days",
) -> dict[str, Any]:
    """Fetch performance metrics for a launched campaign.

    In mock mode, returns realistic simulated data matching actual platform
    reporting API response shapes. In production, calls the respective
    platform's reporting API (Google Ads GAQL, Meta Insights, LinkedIn
    Analytics, X Stats).

    Args:
        platform: The advertising platform — google_ads, meta, linkedin, or x.
        campaign_id: The campaign identifier returned by the launch tool.
        date_range: Reporting period. Mock mode ignores this. Real mode passes
            it to the platform API (e.g., LAST_7_DAYS for Google, last_7d for
            Meta).

    Returns:
        Performance metrics dict with: impressions, clicks, ctr, conversions,
        spend, revenue, roas, cpc, engagement_rate. Also includes platform,
        campaign_id, status, and is_simulated flag.
    """
    if not platform:
        return {"status": "error", "message": "platform is required."}
    if not campaign_id:
        return {"status": "error", "message": "campaign_id is required."}

    platform_lower = platform.lower().replace(" ", "_")

    if MOCK_ADS:
        return _mock_metrics(platform_lower, campaign_id, date_range)

    # Real API calls — import per-platform client
    from . import _api

    api_fn = {
        "google_ads": _api.google_ads_fetch_metrics,
        "meta": _api.meta_fetch_metrics,
        "linkedin": _api.linkedin_fetch_metrics,
        "x": _api.x_fetch_metrics,
    }.get(platform_lower)

    if not api_fn:
        return {
            "status": "error",
            "platform": platform_lower,
            "message": (
                f"Unsupported platform '{platform}'. "
                "Supported: google_ads, meta, linkedin, x."
            ),
        }

    return await api_fn(campaign_id)


def _mock_metrics(
    platform: str,
    campaign_id: str,
    date_range: str,
) -> dict[str, Any]:
    """Generate realistic mock metrics matching platform reporting patterns.

    Platform-specific profiles ensure metrics reflect real-world advertising
    performance ranges:
      - Google Ads: Higher CTR (search intent), moderate CPC
      - Meta: Lower CTR (social feed), lower CPC, strong engagement
      - LinkedIn: Lowest CTR (B2B), highest CPC, highest conversion value
      - X: Mid-range CTR, lowest CPC, engagement-heavy
    """
    profiles = {
        "google_ads": {
            "ctr_range": (0.02, 0.08),
            "cpc_range": (0.50, 3.00),
            "conv_rate": (0.02, 0.05),
            "impression_range": (8000, 60000),
            "avg_order_value": (30, 120),
            "engagement_range": (2.0, 5.0),
        },
        "meta": {
            "ctr_range": (0.008, 0.025),
            "cpc_range": (0.30, 2.00),
            "conv_rate": (0.01, 0.04),
            "impression_range": (10000, 80000),
            "avg_order_value": (25, 100),
            "engagement_range": (1.5, 6.0),
        },
        "linkedin": {
            "ctr_range": (0.004, 0.012),
            "cpc_range": (2.00, 8.00),
            "conv_rate": (0.01, 0.03),
            "impression_range": (3000, 25000),
            "avg_order_value": (50, 200),
            "engagement_range": (0.5, 3.0),
        },
        "x": {
            "ctr_range": (0.005, 0.015),
            "cpc_range": (0.20, 1.50),
            "conv_rate": (0.005, 0.02),
            "impression_range": (6000, 45000),
            "avg_order_value": (20, 90),
            "engagement_range": (1.0, 5.5),
        },
    }

    profile = profiles.get(platform, profiles["meta"])
    ctr = random.uniform(*profile["ctr_range"])
    cpc = random.uniform(*profile["cpc_range"])
    conv_rate = random.uniform(*profile["conv_rate"])
    aov = random.uniform(*profile["avg_order_value"])

    impressions = random.randint(*profile["impression_range"])
    clicks = int(impressions * ctr)
    conversions = max(1, int(clicks * conv_rate))
    spend = round(clicks * cpc, 2)
    revenue = round(conversions * aov, 2)
    roas = round(revenue / spend, 2) if spend > 0 else 0

    # Time-series daily breakdown for charting (last 7 days)
    daily_data = []
    base_date = _now() - timedelta(days=7)
    total_imp = 0
    for day_offset in range(7):
        day = base_date + timedelta(days=day_offset)
        # Weekday variation: weekdays get more traffic
        day_factor = 1.2 if day.weekday() < 5 else 0.7
        day_impressions = int(
            (impressions / 7) * day_factor * random.uniform(0.8, 1.2)
        )
        day_clicks = int(day_impressions * ctr * random.uniform(0.85, 1.15))
        day_conversions = max(0, int(day_clicks * conv_rate * random.uniform(0.7, 1.3)))
        day_spend = round(day_clicks * cpc * random.uniform(0.9, 1.1), 2)
        day_revenue = round(day_conversions * aov * random.uniform(0.8, 1.2), 2)
        total_imp += day_impressions

        daily_data.append({
            "date": day.strftime("%Y-%m-%d"),
            "impressions": day_impressions,
            "clicks": day_clicks,
            "conversions": day_conversions,
            "spend": day_spend,
            "revenue": day_revenue,
        })

    return {
        "status": "success",
        "platform": platform,
        "campaign_id": campaign_id,
        "is_simulated": True,
        "date_range": date_range,
        "metrics": {
            "impressions": impressions,
            "clicks": clicks,
            "ctr": round(ctr * 100, 2),
            "conversions": conversions,
            "spend": spend,
            "revenue": revenue,
            "roas": roas,
            "cpc": round(cpc, 2),
            "engagement_rate": round(
                random.uniform(*profile["engagement_range"]), 2
            ),
        },
        "daily_breakdown": daily_data,
    }


async def generate_performance_report(
    all_platform_metrics: str,
    total_budget_usd: float,
    campaign_objective: str = "brand_awareness",
) -> dict[str, Any]:
    """Generate a structured cross-platform performance report.

    Takes the aggregated metrics from all platforms and produces a
    structured report skeleton that the LLM agent will enrich with
    specific insights and actionable recommendations.

    Args:
        all_platform_metrics: JSON string containing metrics from all
            platforms (output of fetch_campaign_metrics calls).
        total_budget_usd: Total campaign budget across all platforms.
        campaign_objective: Primary campaign goal — brand_awareness,
            traffic, conversions, lead_generation, or engagement.

    Returns:
        Report structure with computed cross-platform aggregates,
        benchmark comparisons, and analysis framework for the LLM.
    """
    if not all_platform_metrics:
        return {
            "status": "error",
            "message": "all_platform_metrics is required.",
        }

    # Industry benchmarks for the LLM to reference in its analysis
    benchmarks = {
        "google_ads": {
            "avg_ctr": 3.17,
            "avg_cpc": 2.69,
            "avg_conv_rate": 3.75,
            "avg_roas": 2.0,
        },
        "meta": {
            "avg_ctr": 1.11,
            "avg_cpc": 1.72,
            "avg_conv_rate": 2.31,
            "avg_roas": 1.8,
        },
        "linkedin": {
            "avg_ctr": 0.65,
            "avg_cpc": 5.26,
            "avg_conv_rate": 2.35,
            "avg_roas": 1.5,
        },
        "x": {
            "avg_ctr": 0.86,
            "avg_cpc": 0.38,
            "avg_conv_rate": 0.90,
            "avg_roas": 1.2,
        },
    }

    # Objective-specific KPI weights for the LLM to prioritize
    objective_kpi_focus = {
        "brand_awareness": {
            "primary": ["impressions", "reach", "engagement_rate"],
            "secondary": ["ctr", "cpc"],
            "note": "Prioritize reach and engagement over conversions.",
        },
        "traffic": {
            "primary": ["clicks", "ctr", "cpc"],
            "secondary": ["engagement_rate", "impressions"],
            "note": "Optimize for click volume and cost efficiency.",
        },
        "conversions": {
            "primary": ["conversions", "roas", "cpa"],
            "secondary": ["ctr", "spend"],
            "note": "Focus on conversion volume and return on spend.",
        },
        "lead_generation": {
            "primary": ["conversions", "cpa", "ctr"],
            "secondary": ["impressions", "engagement_rate"],
            "note": "Optimize for lead volume and cost per lead.",
        },
        "engagement": {
            "primary": ["engagement_rate", "clicks", "ctr"],
            "secondary": ["impressions", "cpc"],
            "note": "Maximize interaction rate across platforms.",
        },
    }

    objective_lower = campaign_objective.lower().replace(" ", "_")
    kpi_focus = objective_kpi_focus.get(
        objective_lower, objective_kpi_focus["brand_awareness"]
    )

    return {
        "status": "success",
        "total_budget_usd": total_budget_usd,
        "campaign_objective": objective_lower,
        "kpi_focus": kpi_focus,
        "industry_benchmarks": benchmarks,
        "platform_metrics_provided": all_platform_metrics,
        "report_instructions": (
            "Using the platform metrics and industry benchmarks above, "
            "produce a comprehensive performance report with:\n"
            "1. EXECUTIVE SUMMARY: 2-3 sentence overview of campaign performance\n"
            "2. PLATFORM COMPARISON: rank platforms by primary KPIs for this "
            f"objective ({', '.join(kpi_focus['primary'])})\n"
            "3. INSIGHTS: 5-7 specific, data-backed insights comparing actual "
            "metrics to industry benchmarks. Call out over/under-performers.\n"
            "4. RECOMMENDATIONS: 5-7 actionable optimization recommendations "
            "including budget reallocation percentages, audience refinements, "
            "creative iteration suggestions, and A/B test proposals.\n"
            "5. NEXT STEPS: prioritized action items for the next campaign cycle."
        ),
    }
