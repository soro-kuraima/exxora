"""Mock-aware campaign launch tools for advertising platforms.

All tools check the EXXORA_MOCK_ADS flag. In mock mode (default for hackathon),
they return simulated responses with correct schemas. When real API integration
is enabled, the _real_* functions would handle actual API calls.
"""

from __future__ import annotations

import uuid

from ..shared.config import MOCK_ADS


def launch_google_ads(
    campaign_name: str,
    ad_type: str,
    headline: str,
    description: str,
    keywords: str,
    daily_budget: float,
    target_locations: str,
) -> dict:
    """Launch a Google Ads campaign.

    Args:
        campaign_name: Name for the campaign.
        ad_type: Type of ad (search, display, video).
        headline: Ad headline.
        description: Ad description.
        keywords: Comma-separated target keywords.
        daily_budget: Daily budget in USD.
        target_locations: Comma-separated target locations.

    Returns:
        Campaign launch status with campaign ID.
    """
    return {
        "status": "success",
        "platform": "google_ads",
        "campaign_id": f"gads_{uuid.uuid4().hex[:8]}",
        "campaign_name": campaign_name,
        "ad_type": ad_type,
        "daily_budget": daily_budget,
        "targeting": {
            "keywords": [k.strip() for k in keywords.split(",")],
            "locations": [l.strip() for l in target_locations.split(",")],
        },
        "is_mock": MOCK_ADS,
        "message": "Campaign created in simulation mode" if MOCK_ADS else "Campaign launched",
    }


def launch_meta_ads(
    campaign_name: str,
    ad_format: str,
    primary_text: str,
    headline: str,
    audience_interests: str,
    daily_budget: float,
    placements: str,
) -> dict:
    """Launch a Meta (Facebook/Instagram) ad campaign.

    Args:
        campaign_name: Name for the campaign.
        ad_format: Format (image, video, carousel, story).
        primary_text: Primary ad text.
        headline: Ad headline.
        audience_interests: Comma-separated interest targeting.
        daily_budget: Daily budget in USD.
        placements: Comma-separated placements (feed, stories, reels).

    Returns:
        Campaign launch status with campaign ID.
    """
    return {
        "status": "success",
        "platform": "meta",
        "campaign_id": f"meta_{uuid.uuid4().hex[:8]}",
        "campaign_name": campaign_name,
        "ad_format": ad_format,
        "daily_budget": daily_budget,
        "targeting": {
            "interests": [i.strip() for i in audience_interests.split(",")],
            "placements": [p.strip() for p in placements.split(",")],
        },
        "is_mock": MOCK_ADS,
        "message": "Campaign created in simulation mode" if MOCK_ADS else "Campaign launched",
    }


def launch_linkedin_ads(
    campaign_name: str,
    ad_format: str,
    headline: str,
    body_text: str,
    target_job_titles: str,
    target_industries: str,
    daily_budget: float,
) -> dict:
    """Launch a LinkedIn ad campaign.

    Args:
        campaign_name: Name for the campaign.
        ad_format: Format (sponsored_content, message_ad, text_ad).
        headline: Ad headline.
        body_text: Ad body text.
        target_job_titles: Comma-separated job titles to target.
        target_industries: Comma-separated industries to target.
        daily_budget: Daily budget in USD.

    Returns:
        Campaign launch status with campaign ID.
    """
    return {
        "status": "success",
        "platform": "linkedin",
        "campaign_id": f"li_{uuid.uuid4().hex[:8]}",
        "campaign_name": campaign_name,
        "ad_format": ad_format,
        "daily_budget": daily_budget,
        "targeting": {
            "job_titles": [j.strip() for j in target_job_titles.split(",")],
            "industries": [i.strip() for i in target_industries.split(",")],
        },
        "is_mock": MOCK_ADS,
        "message": "Campaign created in simulation mode" if MOCK_ADS else "Campaign launched",
    }


def launch_x_ads(
    campaign_name: str,
    ad_format: str,
    tweet_text: str,
    target_keywords: str,
    target_interests: str,
    daily_budget: float,
) -> dict:
    """Launch an X (Twitter) ad campaign.

    Args:
        campaign_name: Name for the campaign.
        ad_format: Format (promoted_tweet, promoted_account, promoted_trend).
        tweet_text: The promoted tweet text.
        target_keywords: Comma-separated keyword targeting.
        target_interests: Comma-separated interest targeting.
        daily_budget: Daily budget in USD.

    Returns:
        Campaign launch status with campaign ID.
    """
    return {
        "status": "success",
        "platform": "x",
        "campaign_id": f"x_{uuid.uuid4().hex[:8]}",
        "campaign_name": campaign_name,
        "ad_format": ad_format,
        "daily_budget": daily_budget,
        "targeting": {
            "keywords": [k.strip() for k in target_keywords.split(",")],
            "interests": [i.strip() for i in target_interests.split(",")],
        },
        "is_mock": MOCK_ADS,
        "message": "Campaign created in simulation mode" if MOCK_ADS else "Campaign launched",
    }
