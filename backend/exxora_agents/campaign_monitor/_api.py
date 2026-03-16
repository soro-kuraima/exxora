"""Real advertising platform reporting API clients using httpx.

These functions make actual HTTP calls to platform reporting/analytics
APIs. Configure credentials via environment variables (see shared/config.py).
Each function is called from tools.py when EXXORA_MOCK_ADS=false.

API versions:
  - Google Ads Reporting API v18 (GAQL via searchStream)
  - Meta Marketing API v21.0 (Insights endpoint)
  - LinkedIn Marketing Analytics API v202401
  - X (Twitter) Ads API v12 (Stats endpoint)
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from ..shared.config import (
    GOOGLE_ADS_ACCESS_TOKEN,
    GOOGLE_ADS_CUSTOMER_ID,
    GOOGLE_ADS_DEVELOPER_TOKEN,
    GOOGLE_ADS_LOGIN_CUSTOMER_ID,
    LINKEDIN_ACCESS_TOKEN,
    LINKEDIN_AD_ACCOUNT_ID,
    META_ACCESS_TOKEN,
    X_ADS_ACCOUNT_ID,
    X_BEARER_TOKEN,
)

logger = logging.getLogger(__name__)

_TIMEOUT = httpx.Timeout(30.0, connect=10.0)

# ---------------------------------------------------------------------------
# Google Ads Reporting API v18
# ---------------------------------------------------------------------------
GOOGLE_ADS_BASE = "https://googleads.googleapis.com/v18"


async def google_ads_fetch_metrics(
    campaign_id: str,
    date_range: str = "LAST_7_DAYS",
) -> dict[str, Any]:
    """Fetch campaign metrics via Google Ads GAQL searchStream.

    Uses the Google Ads Query Language to pull performance data from the
    campaign_performance_report view.
    """
    customer_id = GOOGLE_ADS_CUSTOMER_ID.replace("-", "")
    if not customer_id or not GOOGLE_ADS_DEVELOPER_TOKEN:
        return {
            "status": "error",
            "platform": "google_ads",
            "message": "Missing GOOGLE_ADS_CUSTOMER_ID or GOOGLE_ADS_DEVELOPER_TOKEN.",
        }

    # GAQL query for campaign-level metrics
    query = f"""
        SELECT
            campaign.id,
            campaign.name,
            campaign.status,
            metrics.impressions,
            metrics.clicks,
            metrics.ctr,
            metrics.conversions,
            metrics.cost_micros,
            metrics.conversions_value,
            metrics.cost_per_conversion,
            metrics.average_cpc,
            metrics.interactions,
            metrics.interaction_rate
        FROM campaign
        WHERE campaign.id = {campaign_id}
            AND segments.date DURING {date_range}
    """

    url = f"{GOOGLE_ADS_BASE}/customers/{customer_id}/googleAds:searchStream"
    headers = {
        "Authorization": f"Bearer {GOOGLE_ADS_ACCESS_TOKEN}",
        "developer-token": GOOGLE_ADS_DEVELOPER_TOKEN,
    }
    if GOOGLE_ADS_LOGIN_CUSTOMER_ID:
        headers["login-customer-id"] = GOOGLE_ADS_LOGIN_CUSTOMER_ID.replace(
            "-", ""
        )

    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        try:
            resp = await client.post(
                url,
                json={"query": query.strip()},
                headers=headers,
            )
            resp.raise_for_status()
            data = resp.json()
        except httpx.HTTPStatusError as exc:
            logger.error(
                "Google Ads Reporting API error: %s %s",
                exc.response.status_code,
                exc.response.text,
            )
            return {
                "status": "error",
                "platform": "google_ads",
                "http_status": exc.response.status_code,
                "message": exc.response.text,
            }

    # searchStream returns a list of result batches
    metrics_row = {}
    for batch in data if isinstance(data, list) else [data]:
        for result in batch.get("results", []):
            metrics_row = result.get("metrics", {})
            break

    cost_micros = int(metrics_row.get("costMicros", 0))
    spend = cost_micros / 1_000_000
    impressions = int(metrics_row.get("impressions", 0))
    clicks = int(metrics_row.get("clicks", 0))
    conversions = float(metrics_row.get("conversions", 0))
    conversions_value = float(metrics_row.get("conversionsValue", 0))
    ctr = float(metrics_row.get("ctr", 0)) * 100  # API returns decimal
    avg_cpc_micros = int(metrics_row.get("averageCpc", 0))

    return {
        "status": "success",
        "platform": "google_ads",
        "campaign_id": campaign_id,
        "is_simulated": False,
        "metrics": {
            "impressions": impressions,
            "clicks": clicks,
            "ctr": round(ctr, 2),
            "conversions": int(conversions),
            "spend": round(spend, 2),
            "revenue": round(conversions_value, 2),
            "roas": round(conversions_value / spend, 2) if spend > 0 else 0,
            "cpc": round(avg_cpc_micros / 1_000_000, 2),
            "engagement_rate": round(
                float(metrics_row.get("interactionRate", 0)) * 100, 2
            ),
        },
        "date_range": date_range,
    }


# ---------------------------------------------------------------------------
# Meta Marketing API v21.0 — Insights
# ---------------------------------------------------------------------------
META_GRAPH_BASE = "https://graph.facebook.com/v21.0"


async def meta_fetch_metrics(
    campaign_id: str,
    date_preset: str = "last_7d",
) -> dict[str, Any]:
    """Fetch campaign insights from Meta Marketing API.

    Uses the /{campaign_id}/insights endpoint with key performance fields.
    """
    if not META_ACCESS_TOKEN:
        return {
            "status": "error",
            "platform": "meta",
            "message": "Missing META_ACCESS_TOKEN.",
        }

    fields = (
        "impressions,clicks,ctr,actions,spend,"
        "cost_per_action_type,cpc,cpp,reach,frequency,"
        "social_spend,website_ctr"
    )

    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        try:
            resp = await client.get(
                f"{META_GRAPH_BASE}/{campaign_id}/insights",
                params={
                    "fields": fields,
                    "date_preset": date_preset,
                    "access_token": META_ACCESS_TOKEN,
                },
            )
            resp.raise_for_status()
            data = resp.json()
        except httpx.HTTPStatusError as exc:
            logger.error(
                "Meta Insights API error: %s %s",
                exc.response.status_code,
                exc.response.text,
            )
            return {
                "status": "error",
                "platform": "meta",
                "http_status": exc.response.status_code,
                "message": exc.response.text,
            }

    # Insights returns {"data": [row, ...]}
    row = data.get("data", [{}])[0] if data.get("data") else {}
    impressions = int(row.get("impressions", 0))
    clicks = int(row.get("clicks", 0))
    spend = float(row.get("spend", 0))
    ctr = float(row.get("ctr", 0))

    # Extract conversions from actions array
    conversions = 0
    revenue = 0.0
    for action in row.get("actions", []):
        if action.get("action_type") in (
            "offsite_conversion",
            "purchase",
            "complete_registration",
            "lead",
        ):
            conversions += int(action.get("value", 0))
    for cost_action in row.get("cost_per_action_type", []):
        if cost_action.get("action_type") == "offsite_conversion.fb_pixel_purchase":
            revenue = float(cost_action.get("value", 0)) * conversions

    return {
        "status": "success",
        "platform": "meta",
        "campaign_id": campaign_id,
        "is_simulated": False,
        "metrics": {
            "impressions": impressions,
            "clicks": clicks,
            "ctr": round(ctr, 2),
            "conversions": conversions,
            "spend": round(spend, 2),
            "revenue": round(revenue, 2),
            "roas": round(revenue / spend, 2) if spend > 0 else 0,
            "cpc": round(spend / clicks, 2) if clicks > 0 else 0,
            "engagement_rate": round(
                (clicks / impressions) * 100, 2
            ) if impressions > 0 else 0,
        },
        "date_preset": date_preset,
    }


# ---------------------------------------------------------------------------
# LinkedIn Marketing Analytics API v202401
# ---------------------------------------------------------------------------
LINKEDIN_API_BASE = "https://api.linkedin.com/rest"


async def linkedin_fetch_metrics(
    campaign_id: str,
    date_range_start: str = "",
    date_range_end: str = "",
) -> dict[str, Any]:
    """Fetch campaign analytics from LinkedIn Marketing API.

    Uses the /adAnalytics endpoint with campaign URN pivot.
    """
    if not LINKEDIN_ACCESS_TOKEN or not LINKEDIN_AD_ACCOUNT_ID:
        return {
            "status": "error",
            "platform": "linkedin",
            "message": "Missing LINKEDIN_ACCESS_TOKEN or LINKEDIN_AD_ACCOUNT_ID.",
        }

    headers = {
        "Authorization": f"Bearer {LINKEDIN_ACCESS_TOKEN}",
        "LinkedIn-Version": "202401",
        "X-Restli-Protocol-Version": "2.0.0",
    }

    # Build date range params — default last 7 days
    from datetime import datetime, timedelta, timezone

    if not date_range_start or not date_range_end:
        end = datetime.now(tz=timezone.utc)
        start = end - timedelta(days=7)
        date_range_start = start.strftime("%Y-%m-%d")
        date_range_end = end.strftime("%Y-%m-%d")

    campaign_urn = f"urn:li:sponsoredCampaign:{campaign_id}"

    params = {
        "q": "analytics",
        "pivot": "CAMPAIGN",
        "dateRange.start.day": int(date_range_start.split("-")[2]),
        "dateRange.start.month": int(date_range_start.split("-")[1]),
        "dateRange.start.year": int(date_range_start.split("-")[0]),
        "dateRange.end.day": int(date_range_end.split("-")[2]),
        "dateRange.end.month": int(date_range_end.split("-")[1]),
        "dateRange.end.year": int(date_range_end.split("-")[0]),
        "timeGranularity": "ALL",
        "campaigns[0]": campaign_urn,
        "fields": (
            "impressions,clicks,costInLocalCurrency,"
            "externalWebsiteConversions,externalWebsitePostClickConversions,"
            "externalWebsitePostViewConversions,"
            "oneClickLeads,opens,sends,likes,comments,shares,follows,"
            "totalEngagements"
        ),
    }

    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        try:
            resp = await client.get(
                f"{LINKEDIN_API_BASE}/adAnalytics",
                params=params,
                headers=headers,
            )
            resp.raise_for_status()
            data = resp.json()
        except httpx.HTTPStatusError as exc:
            logger.error(
                "LinkedIn Analytics API error: %s %s",
                exc.response.status_code,
                exc.response.text,
            )
            return {
                "status": "error",
                "platform": "linkedin",
                "http_status": exc.response.status_code,
                "message": exc.response.text,
            }

    # LinkedIn returns {"elements": [row, ...]}
    row = data.get("elements", [{}])[0] if data.get("elements") else {}
    impressions = int(row.get("impressions", 0))
    clicks = int(row.get("clicks", 0))
    spend = float(row.get("costInLocalCurrency", 0))
    conversions = int(row.get("externalWebsiteConversions", 0))
    total_engagements = int(row.get("totalEngagements", 0))

    return {
        "status": "success",
        "platform": "linkedin",
        "campaign_id": campaign_id,
        "is_simulated": False,
        "metrics": {
            "impressions": impressions,
            "clicks": clicks,
            "ctr": round((clicks / impressions) * 100, 2) if impressions > 0 else 0,
            "conversions": conversions,
            "spend": round(spend, 2),
            "revenue": 0.0,  # LinkedIn doesn't track revenue directly
            "roas": 0.0,
            "cpc": round(spend / clicks, 2) if clicks > 0 else 0,
            "engagement_rate": round(
                (total_engagements / impressions) * 100, 2
            ) if impressions > 0 else 0,
        },
        "date_range": {
            "start": date_range_start,
            "end": date_range_end,
        },
    }


# ---------------------------------------------------------------------------
# X (Twitter) Ads API v12 — Stats
# ---------------------------------------------------------------------------
X_ADS_BASE = "https://ads-api.x.com/12"


async def x_fetch_metrics(
    campaign_id: str,
    granularity: str = "TOTAL",
) -> dict[str, Any]:
    """Fetch campaign stats from X Ads API.

    Uses the /stats/accounts/{account_id} endpoint with campaign entity.
    """
    if not X_BEARER_TOKEN or not X_ADS_ACCOUNT_ID:
        return {
            "status": "error",
            "platform": "x",
            "message": "Missing X_BEARER_TOKEN or X_ADS_ACCOUNT_ID.",
        }

    headers = {
        "Authorization": f"Bearer {X_BEARER_TOKEN}",
    }

    # X Stats API requires start_time and end_time in ISO format
    from datetime import datetime, timedelta, timezone

    end_time = datetime.now(tz=timezone.utc)
    start_time = end_time - timedelta(days=7)

    params = {
        "entity": "CAMPAIGN",
        "entity_ids": campaign_id,
        "granularity": granularity,
        "start_time": start_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "end_time": end_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "metric_groups": "ENGAGEMENT,BILLING,WEB_CONVERSION",
        "placement": "ALL_ON_TWITTER",
    }

    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        try:
            resp = await client.get(
                f"{X_ADS_BASE}/stats/accounts/{X_ADS_ACCOUNT_ID}",
                params=params,
                headers=headers,
            )
            resp.raise_for_status()
            data = resp.json()
        except httpx.HTTPStatusError as exc:
            logger.error(
                "X Stats API error: %s %s",
                exc.response.status_code,
                exc.response.text,
            )
            return {
                "status": "error",
                "platform": "x",
                "http_status": exc.response.status_code,
                "message": exc.response.text,
            }

    # X Stats returns {"data": [{"id_data": [...], ...}]}
    stats_data = data.get("data", [{}])
    metrics_row = {}
    if stats_data:
        id_data = stats_data[0].get("id_data", [{}])
        if id_data:
            metrics_row = id_data[0].get("metrics", {})

    impressions = int(
        sum(metrics_row.get("impressions", [0]))
        if isinstance(metrics_row.get("impressions"), list)
        else metrics_row.get("impressions", 0)
    )
    engagements = int(
        sum(metrics_row.get("engagements", [0]))
        if isinstance(metrics_row.get("engagements"), list)
        else metrics_row.get("engagements", 0)
    )
    clicks = int(
        sum(metrics_row.get("clicks", [0]))
        if isinstance(metrics_row.get("clicks"), list)
        else metrics_row.get("clicks", 0)
    )
    url_clicks = int(
        sum(metrics_row.get("url_clicks", [0]))
        if isinstance(metrics_row.get("url_clicks"), list)
        else metrics_row.get("url_clicks", 0)
    )
    billed_charge_micros = int(
        sum(metrics_row.get("billed_charge_local_micro", [0]))
        if isinstance(metrics_row.get("billed_charge_local_micro"), list)
        else metrics_row.get("billed_charge_local_micro", 0)
    )
    conversions = int(
        sum(metrics_row.get("conversion_purchases_web", [0]))
        if isinstance(metrics_row.get("conversion_purchases_web"), list)
        else metrics_row.get("conversion_purchases_web", 0)
    )

    spend = billed_charge_micros / 1_000_000
    effective_clicks = url_clicks or clicks

    return {
        "status": "success",
        "platform": "x",
        "campaign_id": campaign_id,
        "is_simulated": False,
        "metrics": {
            "impressions": impressions,
            "clicks": effective_clicks,
            "ctr": round(
                (effective_clicks / impressions) * 100, 2
            ) if impressions > 0 else 0,
            "conversions": conversions,
            "spend": round(spend, 2),
            "revenue": 0.0,  # X doesn't report revenue directly
            "roas": 0.0,
            "cpc": round(
                spend / effective_clicks, 2
            ) if effective_clicks > 0 else 0,
            "engagement_rate": round(
                (engagements / impressions) * 100, 2
            ) if impressions > 0 else 0,
        },
        "granularity": granularity,
    }
