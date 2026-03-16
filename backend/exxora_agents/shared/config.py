"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os

# Gemini model identifiers
REASONING_MODEL = os.getenv("EXXORA_REASONING_MODEL", "gemini-2.0-flash")
IMAGE_MODEL = os.getenv("EXXORA_IMAGE_MODEL", "gemini-2.0-flash-preview-image-generation")
VIDEO_MODEL = os.getenv("EXXORA_VIDEO_MODEL", "veo-2.0-generate-001")

# Feature flags
MOCK_ADS = os.getenv("EXXORA_MOCK_ADS", "true").lower() == "true"

# Storage
GCS_BUCKET = os.getenv("GCS_BUCKET", "exxora-assets")

# Crawl limits
MAX_CRAWL_CONTENT_LENGTH = int(os.getenv("MAX_CRAWL_CONTENT_LENGTH", "15000"))
MAX_PRODUCT_URLS = 5

# Market research limits
MAX_RESEARCH_URLS = int(os.getenv("MAX_RESEARCH_URLS", "20"))
MAX_CONCURRENT_CRAWLS = int(os.getenv("MAX_CONCURRENT_CRAWLS", "5"))
MAX_CRAWL_CONTENT_PER_SOURCE = int(os.getenv("MAX_CRAWL_CONTENT_PER_SOURCE", "8000"))
