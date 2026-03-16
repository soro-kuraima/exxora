"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os

# ---------------------------------------------------------------------------
# Model fallback chains — ordered by preference (primary -> last resort).
# Load is distributed across different model families to avoid per-model
# rate limits.  When a 429/RESOURCE_EXHAUSTED error occurs, the next model
# in the chain is tried automatically.
# ---------------------------------------------------------------------------

MODEL_CHAINS: dict[str, list[str]] = {
    # --- Agent orchestration models (keyed by agent *name*) ----------------
    # Only models verified as accessible in the project are included.
    # Load is distributed: pro-heavy agents start with 2.5-pro,
    # lightweight agents start with 2.5-flash-lite, mid-tier with 2.5-flash.
    "brand_dna_agent": [
        "gemini-2.5-pro",
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
    ],
    "source_gatherer": [
        "gemini-2.5-flash-lite",
        "gemini-2.5-flash",
    ],
    "data_collector": [
        "gemini-2.5-flash-lite",
        "gemini-2.5-flash",
    ],
    "research_analyst": [
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.5-pro",
    ],
    "strategy_reporter": [
        "gemini-2.5-pro",
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
    ],
    "campaign_kit_agent": [
        "gemini-2.5-pro",
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
    ],
    "campaign_launch_agent": [
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.5-pro",
    ],
    "campaign_monitor_agent": [
        "gemini-2.5-flash-lite",
        "gemini-2.5-flash",
        "gemini-2.5-pro",
    ],
    # --- Creative tool models (keyed by media type) ------------------------
    "image": [
        "gemini-2.5-flash-image",
        "imagen-4.0-generate-001",
        "imagen-4.0-fast-generate-001",
    ],
    "video": [
        "veo-3.1-generate-001",
        "veo-3.0-generate-001",
        "veo-3.1-fast-generate-001",
        "veo-3.0-fast-generate-001",
    ],
}

# Imagen models use a separate API (generate_images vs generate_content)
IMAGEN_MODELS: set[str] = {
    "imagen-4.0-generate-001",
    "imagen-4.0-fast-generate-001",
    "imagen-4.0-ultra-generate-001",
}

# Legacy model identifiers (kept for default fallback)
REASONING_MODEL = os.getenv("EXXORA_REASONING_MODEL", "gemini-2.5-flash")
IMAGE_MODEL = os.getenv("EXXORA_IMAGE_MODEL", "gemini-2.5-flash-image")
VIDEO_MODEL = os.getenv("EXXORA_VIDEO_MODEL", "veo-3.0-generate-001")

# Feature flags
MOCK_ADS = os.getenv("EXXORA_MOCK_ADS", "true").lower() == "true"

# Storage
GCS_BUCKET = os.getenv("GCS_BUCKET", "exxora-assets")

# --- Ad Platform API Credentials ---
# Google Ads API v18
GOOGLE_ADS_DEVELOPER_TOKEN = os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN", "")
GOOGLE_ADS_CUSTOMER_ID = os.getenv("GOOGLE_ADS_CUSTOMER_ID", "")
GOOGLE_ADS_ACCESS_TOKEN = os.getenv("GOOGLE_ADS_ACCESS_TOKEN", "")
GOOGLE_ADS_LOGIN_CUSTOMER_ID = os.getenv("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "")

# Meta Marketing API v21.0
META_ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN", "")
META_AD_ACCOUNT_ID = os.getenv("META_AD_ACCOUNT_ID", "")
META_PAGE_ID = os.getenv("META_PAGE_ID", "")

# LinkedIn Marketing API v202401
LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
LINKEDIN_AD_ACCOUNT_ID = os.getenv("LINKEDIN_AD_ACCOUNT_ID", "")

# X (Twitter) Ads API v12
X_BEARER_TOKEN = os.getenv("X_BEARER_TOKEN", "")
X_ADS_ACCOUNT_ID = os.getenv("X_ADS_ACCOUNT_ID", "")
X_FUNDING_INSTRUMENT_ID = os.getenv("X_FUNDING_INSTRUMENT_ID", "")

# Crawl limits
MAX_CRAWL_CONTENT_LENGTH = int(os.getenv("MAX_CRAWL_CONTENT_LENGTH", "15000"))
MAX_PRODUCT_URLS = 5

# Market research limits
MAX_RESEARCH_URLS = int(os.getenv("MAX_RESEARCH_URLS", "20"))
MAX_CONCURRENT_CRAWLS = int(os.getenv("MAX_CONCURRENT_CRAWLS", "5"))
MAX_CRAWL_CONTENT_PER_SOURCE = int(os.getenv("MAX_CRAWL_CONTENT_PER_SOURCE", "8000"))

# Pipeline rate-limit tuning
INTER_STAGE_DELAY_SECONDS = int(os.getenv("EXXORA_INTER_STAGE_DELAY", "5"))
FALLBACK_DELAY_SECONDS = int(os.getenv("EXXORA_FALLBACK_DELAY", "30"))
MAX_RETRIES_PER_MODEL = int(os.getenv("EXXORA_MAX_RETRIES_PER_MODEL", "3"))
