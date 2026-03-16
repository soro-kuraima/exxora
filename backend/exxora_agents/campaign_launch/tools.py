"""Campaign launch tools for advertising platforms.

Each tool builds request payloads matching real platform API schemas.
In mock mode (EXXORA_MOCK_ADS=true), returns simulated responses shaped
like real API responses. Set EXXORA_MOCK_ADS=false with valid credentials
to make actual API calls — only a credential swap is needed.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from ..shared.config import MOCK_ADS

logger = logging.getLogger(__name__)


def _now() -> datetime:
    return datetime.now(tz=timezone.utc)


def _mock_id() -> str:
    """Generate a realistic numeric ID like real ad platforms use."""
    return str(uuid.uuid4().int >> 96)


async def launch_google_ads(
    campaign_name: str,
    channel_type: str,
    headlines: str,
    descriptions: str,
    landing_url: str,
    keywords: str,
    daily_budget_usd: float,
    target_locations: str,
) -> dict[str, Any]:
    """Launch a Google Ads campaign via Google Ads API v18.

    Creates the full resource hierarchy: CampaignBudget -> Campaign ->
    AdGroup -> AdGroupCriteria (keywords) -> ResponsiveSearchAd.

    Args:
        campaign_name: Campaign name.
        channel_type: SEARCH, DISPLAY, or VIDEO.
        headlines: Pipe-separated ad headlines (max 15, each max 30 chars).
            Example: "Best Deals Today|Free Shipping|Shop Now"
        descriptions: Pipe-separated ad descriptions (max 4, each max 90 chars).
            Example: "Shop our collection today|Free returns on all orders"
        landing_url: Landing page URL for the ad.
        keywords: Comma-separated target keywords. Prefix with + for broad
            match modifier, [brackets] for exact match, "quotes" for phrase match.
        daily_budget_usd: Daily budget in USD.
        target_locations: Comma-separated location names or geo target
            constant IDs (e.g. "2840" for US, "2826" for UK).

    Returns:
        Campaign creation result with resource names, settings, and campaign ID.
    """
    hl = [h.strip() for h in headlines.split("|") if h.strip()]
    dl = [d.strip() for d in descriptions.split("|") if d.strip()]
    kw = [k.strip() for k in keywords.split(",") if k.strip()]
    locs = [loc.strip() for loc in target_locations.split(",") if loc.strip()]
    channel = channel_type.upper()
    budget_micros = int(daily_budget_usd * 1_000_000)

    if not hl:
        return {"status": "error", "platform": "google_ads",
                "message": "At least one headline is required."}
    if not dl:
        return {"status": "error", "platform": "google_ads",
                "message": "At least one description is required."}
    if daily_budget_usd <= 0:
        return {"status": "error", "platform": "google_ads",
                "message": "daily_budget_usd must be positive."}

    # Google Ads API v18 mutate operations — exact schema the REST API expects.
    # Resource temp IDs (-1, -2, -3) link resources created in a single request.
    operations = [
        {"campaignBudgetOperation": {"create": {
            "name": f"Budget - {campaign_name}",
            "amountMicros": str(budget_micros),
            "deliveryMethod": "STANDARD",
        }}},
        {"campaignOperation": {"create": {
            "name": campaign_name,
            "advertisingChannelType": channel,
            "status": "PAUSED",
            "campaignBudget": "customers/{customer_id}/campaignBudgets/-1",
            "startDate": _now().strftime("%Y%m%d"),
            "endDate": (_now() + timedelta(days=90)).strftime("%Y%m%d"),
            "networkSettings": {
                "targetGoogleSearch": channel == "SEARCH",
                "targetSearchNetwork": channel == "SEARCH",
                "targetContentNetwork": channel == "DISPLAY",
            },
        }}},
        {"adGroupOperation": {"create": {
            "name": f"Ad Group - {campaign_name}",
            "campaign": "customers/{customer_id}/campaigns/-2",
            "type": f"{channel}_STANDARD",
            "cpcBidMicros": str(min(budget_micros // 10, 2_000_000)),
        }}},
        *[{"adGroupCriterionOperation": {"create": {
            "adGroup": "customers/{customer_id}/adGroups/-3",
            "keyword": {
                "text": k.strip("[]\"+ "),
                "matchType": (
                    "EXACT" if k.startswith("[") else
                    "PHRASE" if k.startswith('"') else
                    "BROAD"
                ),
            },
        }}} for k in kw],
        {"adGroupAdOperation": {"create": {
            "adGroup": "customers/{customer_id}/adGroups/-3",
            "ad": {
                "responsiveSearchAd": {
                    "headlines": [{"text": h} for h in hl[:15]],
                    "descriptions": [{"text": d} for d in dl[:4]],
                },
                "finalUrls": [landing_url],
            },
            "status": "ENABLED",
        }}},
    ]

    if MOCK_ADS:
        cid = _mock_id()
        return {
            "status": "success",
            "platform": "google_ads",
            "is_mock": True,
            "campaign_id": cid,
            "campaign_name": campaign_name,
            "api_version": "v18",
            "resources_created": {
                "campaign_budget": f"customers/0000000000/campaignBudgets/{_mock_id()}",
                "campaign": f"customers/0000000000/campaigns/{cid}",
                "ad_group": f"customers/0000000000/adGroups/{_mock_id()}",
                "ad_group_ad": f"customers/0000000000/adGroupAds/{_mock_id()}~{_mock_id()}",
                "keywords_count": len(kw),
            },
            "settings": {
                "channel_type": channel,
                "status": "PAUSED",
                "daily_budget_usd": daily_budget_usd,
                "daily_budget_micros": budget_micros,
                "start_date": _now().strftime("%Y-%m-%d"),
                "end_date": (_now() + timedelta(days=90)).strftime("%Y-%m-%d"),
                "headlines": hl,
                "descriptions": dl,
                "landing_url": landing_url,
                "keywords": kw,
                "target_locations": locs,
            },
            "message": "Google Ads campaign created in simulation mode.",
        }

    from ._api import google_ads_mutate
    return await google_ads_mutate(operations, campaign_name)


async def launch_meta_ads(
    campaign_name: str,
    objective: str,
    primary_text: str,
    headline: str,
    description: str,
    link_url: str,
    call_to_action: str,
    daily_budget_usd: float,
    target_interests: str,
    target_age_min: int = 18,
    target_age_max: int = 65,
    placements: str = "feed,stories,reels",
) -> dict[str, Any]:
    """Launch a Meta (Facebook/Instagram) ad campaign via Marketing API v21.0.

    Creates the full hierarchy: Campaign -> AdSet (targeting + budget) ->
    AdCreative -> Ad.

    Args:
        campaign_name: Campaign name.
        objective: Campaign objective — OUTCOME_AWARENESS, OUTCOME_TRAFFIC,
            OUTCOME_ENGAGEMENT, OUTCOME_LEADS, or OUTCOME_SALES.
        primary_text: Primary ad copy text shown above the media.
        headline: Short headline shown below the media.
        description: Link description shown below the headline.
        link_url: Destination URL when user clicks the ad.
        call_to_action: CTA button — LEARN_MORE, SHOP_NOW, SIGN_UP,
            DOWNLOAD, BOOK_TRAVEL, CONTACT_US, GET_OFFER.
        daily_budget_usd: Daily budget in USD.
        target_interests: Comma-separated interest targeting keywords.
            Meta resolves these to interest IDs internally.
        target_age_min: Minimum target age (default 18).
        target_age_max: Maximum target age (default 65).
        placements: Comma-separated placement positions — feed, stories,
            reels, right_column, marketplace (default: "feed,stories,reels").

    Returns:
        Campaign creation result with IDs for campaign, ad set, and ad.
    """
    interests = [i.strip() for i in target_interests.split(",") if i.strip()]
    placement_list = [p.strip() for p in placements.split(",") if p.strip()]
    budget_cents = int(daily_budget_usd * 100)
    objective_upper = objective.upper()

    if daily_budget_usd <= 0:
        return {"status": "error", "platform": "meta",
                "message": "daily_budget_usd must be positive."}

    # Meta Marketing API v21.0 payloads — matches Graph API field names.
    campaign_params = {
        "name": campaign_name,
        "objective": objective_upper,
        "status": "PAUSED",
        "special_ad_categories": "[]",
    }

    adset_params = {
        "name": f"AdSet - {campaign_name}",
        "campaign_id": "{campaign_id}",
        "daily_budget": str(budget_cents),
        "billing_event": "IMPRESSIONS",
        "optimization_goal": _meta_optimization_goal(objective_upper),
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
        "start_time": _now().isoformat(),
        "targeting": {
            "age_min": target_age_min,
            "age_max": target_age_max,
            "flexible_spec": [{"interests": [
                {"name": interest} for interest in interests
            ]}],
            "publisher_platforms": _meta_publisher_platforms(placement_list),
            "facebook_positions": [p for p in placement_list if p in
                                   ("feed", "right_column", "marketplace")],
            "instagram_positions": [p for p in placement_list if p in
                                    ("feed", "stories", "reels")],
        },
    }

    creative_params = {
        "name": f"Creative - {campaign_name}",
        "object_story_spec": {
            "page_id": "{page_id}",
            "link_data": {
                "message": primary_text,
                "name": headline,
                "description": description,
                "link": link_url,
                "call_to_action": {"type": call_to_action.upper()},
            },
        },
    }

    if MOCK_ADS:
        campaign_id = _mock_id()
        adset_id = _mock_id()
        creative_id = _mock_id()
        ad_id = _mock_id()
        return {
            "status": "success",
            "platform": "meta",
            "is_mock": True,
            "campaign_id": campaign_id,
            "campaign_name": campaign_name,
            "api_version": "v21.0",
            "resources_created": {
                "campaign_id": campaign_id,
                "adset_id": adset_id,
                "creative_id": creative_id,
                "ad_id": ad_id,
            },
            "settings": {
                "objective": objective_upper,
                "status": "PAUSED",
                "daily_budget_usd": daily_budget_usd,
                "daily_budget_cents": budget_cents,
                "targeting": {
                    "age_min": target_age_min,
                    "age_max": target_age_max,
                    "interests": interests,
                    "placements": placement_list,
                },
                "creative": {
                    "primary_text": primary_text,
                    "headline": headline,
                    "description": description,
                    "link_url": link_url,
                    "call_to_action": call_to_action.upper(),
                },
            },
            "message": "Meta campaign created in simulation mode.",
        }

    from ._api import meta_create_campaign
    return await meta_create_campaign(
        campaign_params, adset_params, creative_params, campaign_name,
    )


async def launch_linkedin_ads(
    campaign_name: str,
    objective_type: str,
    headline: str,
    body_text: str,
    destination_url: str,
    daily_budget_usd: float,
    target_job_titles: str,
    target_industries: str,
    target_seniorities: str = "SENIOR,MANAGER,DIRECTOR,VP,CXO",
    target_company_sizes: str = "MYSELF_ONLY,SIZE_2_TO_10,SIZE_11_TO_50,"
                                "SIZE_51_TO_200,SIZE_201_TO_500,"
                                "SIZE_501_TO_1000,SIZE_1001_TO_5000,"
                                "SIZE_5001_TO_10000,SIZE_10001_OR_MORE",
    ad_format: str = "SINGLE_IMAGE",
) -> dict[str, Any]:
    """Launch a LinkedIn ad campaign via Marketing API v202401.

    Creates: CampaignGroup -> Campaign (targeting + budget) -> Creative.

    Args:
        campaign_name: Campaign name.
        objective_type: BRAND_AWARENESS, WEBSITE_VISITS, ENGAGEMENT,
            LEAD_GENERATION, or WEBSITE_CONVERSIONS.
        headline: Introductory headline text.
        body_text: Ad body / commentary text.
        destination_url: Click-through URL.
        daily_budget_usd: Daily budget in USD.
        target_job_titles: Comma-separated job titles to target.
        target_industries: Comma-separated industry names to target.
        target_seniorities: Comma-separated seniority levels. Default covers
            SENIOR through CXO.
        target_company_sizes: Comma-separated company size ranges.
        ad_format: SINGLE_IMAGE, CAROUSEL_IMAGE, VIDEO, or TEXT_AD.

    Returns:
        Campaign creation result with campaign URN and creative URN.
    """
    job_titles = [j.strip() for j in target_job_titles.split(",") if j.strip()]
    industries = [i.strip() for i in target_industries.split(",") if i.strip()]
    seniorities = [s.strip() for s in target_seniorities.split(",") if s.strip()]
    company_sizes = [c.strip() for c in target_company_sizes.split(",") if c.strip()]
    budget_str = f"{daily_budget_usd:.2f}"

    if daily_budget_usd <= 0:
        return {"status": "error", "platform": "linkedin",
                "message": "daily_budget_usd must be positive."}

    # LinkedIn Marketing API v202401 payload — matches REST API schema.
    campaign_payload = {
        "account": "urn:li:sponsoredAccount:{ad_account_id}",
        "name": campaign_name,
        "type": "SPONSORED_UPDATES" if ad_format != "TEXT_AD" else "TEXT_AD",
        "status": "PAUSED",
        "costType": "CPM",
        "dailyBudget": {"amount": budget_str, "currencyCode": "USD"},
        "objectiveType": objective_type.upper(),
        "targetingCriteria": {
            "include": {
                "and": [
                    {"or": {"urn:li:adTargetingFacet:titles": [
                        f"urn:li:title:{t}" for t in job_titles
                    ]}},
                    {"or": {"urn:li:adTargetingFacet:industries": [
                        f"urn:li:industry:{i}" for i in industries
                    ]}},
                    {"or": {"urn:li:adTargetingFacet:seniorities": [
                        f"urn:li:seniority:{s}" for s in seniorities
                    ]}},
                    {"or": {"urn:li:adTargetingFacet:staffCountRanges": [
                        f"urn:li:staffCountRange:{c}" for c in company_sizes
                    ]}},
                ],
            },
        },
        "creativeSelection": "OPTIMIZED",
    }

    creative_payload = {
        "campaign": "urn:li:sponsoredCampaign:{campaign_id}",
        "status": "ACTIVE",
        "type": "SPONSORED_STATUS_UPDATE",
        "reference": "urn:li:share:{share_id}",
        "variables": {
            "data": {
                "com.linkedin.ads.SponsoredUpdateCreativeVariables": {
                    "activity": "urn:li:activity:{activity_id}",
                    "directSponsoredContent": True,
                    "share": {
                        "commentary": body_text,
                        "shareContent": {
                            "shareMediaCategory": "ARTICLE",
                            "media": [{
                                "title": headline,
                                "landingPage": {"landingPageUrl": destination_url},
                            }],
                        },
                    },
                },
            },
        },
    }

    if MOCK_ADS:
        campaign_id = _mock_id()
        creative_id = _mock_id()
        return {
            "status": "success",
            "platform": "linkedin",
            "is_mock": True,
            "campaign_id": campaign_id,
            "campaign_name": campaign_name,
            "api_version": "v202401",
            "resources_created": {
                "campaign_urn": f"urn:li:sponsoredCampaign:{campaign_id}",
                "creative_urn": f"urn:li:sponsoredCreative:{creative_id}",
            },
            "settings": {
                "objective_type": objective_type.upper(),
                "ad_format": ad_format,
                "status": "PAUSED",
                "daily_budget_usd": daily_budget_usd,
                "targeting": {
                    "job_titles": job_titles,
                    "industries": industries,
                    "seniorities": seniorities,
                    "company_sizes": company_sizes,
                },
                "creative": {
                    "headline": headline,
                    "body_text": body_text,
                    "destination_url": destination_url,
                },
            },
            "message": "LinkedIn campaign created in simulation mode.",
        }

    from ._api import linkedin_create_campaign
    return await linkedin_create_campaign(
        campaign_payload, creative_payload, campaign_name,
    )


async def launch_x_ads(
    campaign_name: str,
    objective: str,
    tweet_text: str,
    card_url: str,
    daily_budget_usd: float,
    target_keywords: str,
    target_interests: str,
    target_locations: str = "United States",
) -> dict[str, Any]:
    """Launch an X (Twitter) ad campaign via Ads API v12.

    Creates: Campaign -> Line Item (targeting + bid) -> Promoted Tweet.
    Optionally creates a Website Card for link previews.

    Args:
        campaign_name: Campaign name.
        objective: AWARENESS, REACH, ENGAGEMENTS, VIDEO_VIEWS,
            WEBSITE_TRAFFIC, or APP_INSTALLS.
        tweet_text: The promoted tweet text (max 280 chars).
        card_url: Website URL for the tweet card / click destination.
        daily_budget_usd: Daily budget in USD.
        target_keywords: Comma-separated keyword targeting.
        target_interests: Comma-separated interest categories for targeting.
        target_locations: Comma-separated target locations (default: "United States").

    Returns:
        Campaign creation result with campaign ID, line item ID, and tweet ID.
    """
    kw = [k.strip() for k in target_keywords.split(",") if k.strip()]
    interests = [i.strip() for i in target_interests.split(",") if i.strip()]
    locs = [loc.strip() for loc in target_locations.split(",") if loc.strip()]
    budget_micros = int(daily_budget_usd * 1_000_000)
    objective_upper = objective.upper()

    if daily_budget_usd <= 0:
        return {"status": "error", "platform": "x",
                "message": "daily_budget_usd must be positive."}
    if len(tweet_text) > 280:
        return {"status": "error", "platform": "x",
                "message": "tweet_text exceeds 280 character limit."}

    # X Ads API v12 payloads — matches REST API field names.
    campaign_params = {
        "name": campaign_name,
        "funding_instrument_id": "{funding_instrument_id}",
        "daily_budget_amount_local_micro": budget_micros,
        "entity_status": "PAUSED",
        "start_time": _now().strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    line_item_params = {
        "campaign_id": "{campaign_id}",
        "name": f"Line Item - {campaign_name}",
        "objective": objective_upper,
        "placements": ["ALL_ON_TWITTER"],
        "product_type": "PROMOTED_TWEETS",
        "bid_amount_local_micro": min(budget_micros // 10, 3_500_000),
        "entity_status": "PAUSED",
        "targeting_criteria": [
            *[{"targeting_type": "KEYWORD", "targeting_value": k} for k in kw],
            *[{"targeting_type": "INTEREST", "targeting_value": i}
              for i in interests],
            *[{"targeting_type": "LOCATION", "targeting_value": loc}
              for loc in locs],
        ],
    }

    card_params = {
        "name": f"Card - {campaign_name}",
        "website_title": campaign_name,
        "website_url": card_url,
    }

    if MOCK_ADS:
        campaign_id = _mock_id()
        line_item_id = _mock_id()
        tweet_id = _mock_id()
        card_id = _mock_id()
        return {
            "status": "success",
            "platform": "x",
            "is_mock": True,
            "campaign_id": campaign_id,
            "campaign_name": campaign_name,
            "api_version": "v12",
            "resources_created": {
                "campaign_id": campaign_id,
                "line_item_id": line_item_id,
                "promoted_tweet_id": tweet_id,
                "card_id": card_id,
            },
            "settings": {
                "objective": objective_upper,
                "status": "PAUSED",
                "daily_budget_usd": daily_budget_usd,
                "daily_budget_local_micro": budget_micros,
                "targeting": {
                    "keywords": kw,
                    "interests": interests,
                    "locations": locs,
                },
                "tweet_text": tweet_text,
                "card_url": card_url,
            },
            "message": "X campaign created in simulation mode.",
        }

    from ._api import x_create_campaign
    return await x_create_campaign(
        campaign_params, line_item_params, card_params, tweet_text, campaign_name,
    )


def _meta_optimization_goal(objective: str) -> str:
    """Map Meta campaign objective to ad set optimization goal."""
    return {
        "OUTCOME_AWARENESS": "REACH",
        "OUTCOME_TRAFFIC": "LINK_CLICKS",
        "OUTCOME_ENGAGEMENT": "POST_ENGAGEMENT",
        "OUTCOME_LEADS": "LEAD_GENERATION",
        "OUTCOME_SALES": "OFFSITE_CONVERSIONS",
    }.get(objective, "LINK_CLICKS")


def _meta_publisher_platforms(placements: list[str]) -> list[str]:
    """Derive publisher platforms from placement names."""
    platforms = set()
    for p in placements:
        if p in ("feed", "right_column", "marketplace"):
            platforms.add("facebook")
        if p in ("feed", "stories", "reels"):
            platforms.add("instagram")
    return list(platforms) or ["facebook", "instagram"]
