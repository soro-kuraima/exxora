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
