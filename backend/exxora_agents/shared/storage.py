"""Google Cloud Storage helper utilities for asset management."""

from __future__ import annotations

import logging
from datetime import timedelta

from google.cloud import storage

from .config import GCS_BUCKET

logger = logging.getLogger(__name__)


def get_storage_client() -> storage.Client:
    """Return a GCS client instance."""
    return storage.Client()


def upload_bytes(data: bytes, blob_name: str, content_type: str = "application/octet-stream") -> str:
    """Upload bytes to GCS and return the public URL."""
    client = get_storage_client()
    bucket = client.bucket(GCS_BUCKET)
    blob = bucket.blob(blob_name)
    blob.upload_from_string(data, content_type=content_type)
    logger.info("Uploaded %s to gs://%s/%s", content_type, GCS_BUCKET, blob_name)
    return f"gs://{GCS_BUCKET}/{blob_name}"


def get_signed_url(blob_name: str, expiration_hours: int = 1) -> str:
    """Generate a signed URL for temporary access to a GCS object."""
    client = get_storage_client()
    bucket = client.bucket(GCS_BUCKET)
    blob = bucket.blob(blob_name)
    url = blob.generate_signed_url(
        expiration=timedelta(hours=expiration_hours),
        method="GET",
    )
    return url
