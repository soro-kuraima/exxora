"""Real advertising platform API clients using httpx.

These functions make actual HTTP calls to platform APIs. Configure
credentials via environment variables (see shared/config.py). Each
function is called from tools.py when EXXORA_MOCK_ADS=false.

API versions:
  - Google Ads REST API v18
  - Meta Marketing API v21.0
  - LinkedIn Marketing API v202401
  - X (Twitter) Ads API v12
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
    META_AD_ACCOUNT_ID,
    META_PAGE_ID,
    X_ADS_ACCOUNT_ID,
    X_BEARER_TOKEN,
    X_FUNDING_INSTRUMENT_ID,
)

logger = logging.getLogger(__name__)

_TIMEOUT = httpx.Timeout(30.0, connect=10.0)

# ---------------------------------------------------------------------------
# Google Ads API v18
# ---------------------------------------------------------------------------
GOOGLE_ADS_BASE = "https://googleads.googleapis.com/v18"


async def google_ads_mutate(
    operations: list[dict[str, Any]],
    campaign_name: str,
) -> dict[str, Any]:
    """Execute Google Ads mutate operations to create a full campaign."""
    customer_id = GOOGLE_ADS_CUSTOMER_ID.replace("-", "")
    if not customer_id or not GOOGLE_ADS_DEVELOPER_TOKEN:
        return {
            "status": "error",
            "platform": "google_ads",
            "message": "Missing GOOGLE_ADS_CUSTOMER_ID or GOOGLE_ADS_DEVELOPER_TOKEN.",
        }

    # Replace {customer_id} placeholders in resource names
    payload_str = str(operations).replace("{customer_id}", customer_id)
    import ast
    resolved_operations = ast.literal_eval(payload_str)

    url = f"{GOOGLE_ADS_BASE}/customers/{customer_id}/googleAds:mutate"
    headers = {
        "Authorization": f"Bearer {GOOGLE_ADS_ACCESS_TOKEN}",
        "developer-token": GOOGLE_ADS_DEVELOPER_TOKEN,
    }
    if GOOGLE_ADS_LOGIN_CUSTOMER_ID:
        headers["login-customer-id"] = GOOGLE_ADS_LOGIN_CUSTOMER_ID.replace("-", "")

    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        try:
            resp = await client.post(
                url,
                json={"mutateOperations": resolved_operations},
                headers=headers,
            )
            resp.raise_for_status()
            data = resp.json()
        except httpx.HTTPStatusError as exc:
            logger.error("Google Ads API error: %s %s", exc.response.status_code,
                         exc.response.text)
            return {
                "status": "error",
                "platform": "google_ads",
                "http_status": exc.response.status_code,
                "message": exc.response.text,
            }

    results = data.get("mutateOperationResponses", [])
    campaign_result = next(
        (r["campaignResult"]["resourceName"] for r in results
         if "campaignResult" in r), None,
    )
    return {
        "status": "success",
        "platform": "google_ads",
        "is_mock": False,
        "campaign_id": campaign_result.split("/")[-1] if campaign_result else None,
        "campaign_name": campaign_name,
        "api_version": "v18",
        "resources_created": {
            r_key: r_val.get("resourceName")
            for resp in results
            for r_key, r_val in resp.items()
        },
        "message": "Google Ads campaign launched via API.",
    }


# ---------------------------------------------------------------------------
# Meta Marketing API v21.0
# ---------------------------------------------------------------------------
META_GRAPH_BASE = "https://graph.facebook.com/v21.0"


async def meta_create_campaign(
    campaign_params: dict[str, Any],
    adset_params: dict[str, Any],
    creative_params: dict[str, Any],
    campaign_name: str,
) -> dict[str, Any]:
    """Create a full Meta campaign (Campaign -> AdSet -> Creative -> Ad)."""
    if not META_ACCESS_TOKEN or not META_AD_ACCOUNT_ID:
        return {
            "status": "error",
            "platform": "meta",
            "message": "Missing META_ACCESS_TOKEN or META_AD_ACCOUNT_ID.",
        }

    act_id = META_AD_ACCOUNT_ID if META_AD_ACCOUNT_ID.startswith("act_") \
        else f"act_{META_AD_ACCOUNT_ID}"

    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        try:
            # Step 1: Create Campaign
            resp = await client.post(
                f"{META_GRAPH_BASE}/{act_id}/campaigns",
                data={**campaign_params, "access_token": META_ACCESS_TOKEN},
            )
            resp.raise_for_status()
            campaign_id = resp.json()["id"]

            # Step 2: Create Ad Set
            adset_params["campaign_id"] = campaign_id
            import json
            adset_data = {
                k: json.dumps(v) if isinstance(v, (dict, list)) else v
                for k, v in adset_params.items()
            }
            adset_data["access_token"] = META_ACCESS_TOKEN
            resp = await client.post(
                f"{META_GRAPH_BASE}/{act_id}/adsets",
                data=adset_data,
            )
            resp.raise_for_status()
            adset_id = resp.json()["id"]

            # Step 3: Create Ad Creative
            creative_params["object_story_spec"]["page_id"] = META_PAGE_ID
            creative_data = {
                k: json.dumps(v) if isinstance(v, (dict, list)) else v
                for k, v in creative_params.items()
            }
            creative_data["access_token"] = META_ACCESS_TOKEN
            resp = await client.post(
                f"{META_GRAPH_BASE}/{act_id}/adcreatives",
                data=creative_data,
            )
            resp.raise_for_status()
            creative_id = resp.json()["id"]

            # Step 4: Create Ad
            resp = await client.post(
                f"{META_GRAPH_BASE}/{act_id}/ads",
                data={
                    "name": f"Ad - {campaign_name}",
                    "adset_id": adset_id,
                    "creative": json.dumps({"creative_id": creative_id}),
                    "status": "PAUSED",
                    "access_token": META_ACCESS_TOKEN,
                },
            )
            resp.raise_for_status()
            ad_id = resp.json()["id"]

        except httpx.HTTPStatusError as exc:
            logger.error("Meta API error: %s %s", exc.response.status_code,
                         exc.response.text)
            return {
                "status": "error",
                "platform": "meta",
                "http_status": exc.response.status_code,
                "message": exc.response.text,
            }

    return {
        "status": "success",
        "platform": "meta",
        "is_mock": False,
        "campaign_id": campaign_id,
        "campaign_name": campaign_name,
        "api_version": "v21.0",
        "resources_created": {
            "campaign_id": campaign_id,
            "adset_id": adset_id,
            "creative_id": creative_id,
            "ad_id": ad_id,
        },
        "message": "Meta campaign launched via Marketing API.",
    }


# ---------------------------------------------------------------------------
# LinkedIn Marketing API v202401
# ---------------------------------------------------------------------------
LINKEDIN_API_BASE = "https://api.linkedin.com/rest"


async def linkedin_create_campaign(
    campaign_payload: dict[str, Any],
    creative_payload: dict[str, Any],
    campaign_name: str,
) -> dict[str, Any]:
    """Create a LinkedIn campaign and creative."""
    if not LINKEDIN_ACCESS_TOKEN or not LINKEDIN_AD_ACCOUNT_ID:
        return {
            "status": "error",
            "platform": "linkedin",
            "message": "Missing LINKEDIN_ACCESS_TOKEN or LINKEDIN_AD_ACCOUNT_ID.",
        }

    campaign_payload["account"] = (
        f"urn:li:sponsoredAccount:{LINKEDIN_AD_ACCOUNT_ID}"
    )
    headers = {
        "Authorization": f"Bearer {LINKEDIN_ACCESS_TOKEN}",
        "LinkedIn-Version": "202401",
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        try:
            # Step 1: Create Campaign
            resp = await client.post(
                f"{LINKEDIN_API_BASE}/adCampaigns",
                json=campaign_payload,
                headers=headers,
            )
            resp.raise_for_status()
            # LinkedIn returns campaign URN in x-restli-id or Location header
            campaign_id = resp.headers.get(
                "x-restli-id",
                resp.headers.get("x-linkedin-id", ""),
            )

            # Step 2: Create Creative
            creative_payload["campaign"] = (
                f"urn:li:sponsoredCampaign:{campaign_id}"
            )
            resp = await client.post(
                f"{LINKEDIN_API_BASE}/adCreatives",
                json=creative_payload,
                headers=headers,
            )
            resp.raise_for_status()
            creative_id = resp.headers.get(
                "x-restli-id",
                resp.headers.get("x-linkedin-id", ""),
            )

        except httpx.HTTPStatusError as exc:
            logger.error("LinkedIn API error: %s %s", exc.response.status_code,
                         exc.response.text)
            return {
                "status": "error",
                "platform": "linkedin",
                "http_status": exc.response.status_code,
                "message": exc.response.text,
            }

    return {
        "status": "success",
        "platform": "linkedin",
        "is_mock": False,
        "campaign_id": campaign_id,
        "campaign_name": campaign_name,
        "api_version": "v202401",
        "resources_created": {
            "campaign_urn": f"urn:li:sponsoredCampaign:{campaign_id}",
            "creative_urn": f"urn:li:sponsoredCreative:{creative_id}",
        },
        "message": "LinkedIn campaign launched via Marketing API.",
    }


# ---------------------------------------------------------------------------
# X (Twitter) Ads API v12
# ---------------------------------------------------------------------------
X_ADS_BASE = "https://ads-api.x.com/12"


async def x_create_campaign(
    campaign_params: dict[str, Any],
    line_item_params: dict[str, Any],
    card_params: dict[str, Any],
    tweet_text: str,
    campaign_name: str,
) -> dict[str, Any]:
    """Create an X ads campaign with line item and promoted tweet."""
    if not X_BEARER_TOKEN or not X_ADS_ACCOUNT_ID:
        return {
            "status": "error",
            "platform": "x",
            "message": "Missing X_BEARER_TOKEN or X_ADS_ACCOUNT_ID.",
        }

    campaign_params["funding_instrument_id"] = X_FUNDING_INSTRUMENT_ID
    headers = {
        "Authorization": f"Bearer {X_BEARER_TOKEN}",
        "Content-Type": "application/json",
    }
    base = f"{X_ADS_BASE}/accounts/{X_ADS_ACCOUNT_ID}"

    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        try:
            # Step 1: Create Campaign
            resp = await client.post(
                f"{base}/campaigns",
                json=campaign_params,
                headers=headers,
            )
            resp.raise_for_status()
            campaign_data = resp.json()["data"]
            campaign_id = campaign_data["id"]

            # Step 2: Create Line Item
            line_item_params["campaign_id"] = campaign_id
            # Targeting criteria go as separate API calls in v12
            targeting = line_item_params.pop("targeting_criteria", [])
            resp = await client.post(
                f"{base}/line_items",
                json=line_item_params,
                headers=headers,
            )
            resp.raise_for_status()
            line_item_id = resp.json()["data"]["id"]

            # Step 3: Set targeting criteria
            for criterion in targeting:
                await client.post(
                    f"{base}/targeting_criteria",
                    json={**criterion, "line_item_id": line_item_id},
                    headers=headers,
                )

            # Step 4: Create tweet and promote it
            tweet_resp = await client.post(
                "https://api.x.com/2/tweets",
                json={"text": tweet_text},
                headers=headers,
            )
            tweet_resp.raise_for_status()
            tweet_id = tweet_resp.json()["data"]["id"]

            resp = await client.post(
                f"{base}/promoted_tweets",
                json={
                    "line_item_id": line_item_id,
                    "tweet_ids": [tweet_id],
                },
                headers=headers,
            )
            resp.raise_for_status()

        except httpx.HTTPStatusError as exc:
            logger.error("X Ads API error: %s %s", exc.response.status_code,
                         exc.response.text)
            return {
                "status": "error",
                "platform": "x",
                "http_status": exc.response.status_code,
                "message": exc.response.text,
            }

    return {
        "status": "success",
        "platform": "x",
        "is_mock": False,
        "campaign_id": campaign_id,
        "campaign_name": campaign_name,
        "api_version": "v12",
        "resources_created": {
            "campaign_id": campaign_id,
            "line_item_id": line_item_id,
            "tweet_id": tweet_id,
        },
        "message": "X campaign launched via Ads API.",
    }
