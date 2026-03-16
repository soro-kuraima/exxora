"""Firestore service for project persistence."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from google.cloud import firestore

logger = logging.getLogger(__name__)

COLLECTION = "projects"

_client: firestore.AsyncClient | None = None


def _get_client() -> firestore.AsyncClient:
    """Return a singleton async Firestore client."""
    global _client
    if _client is None:
        import os
        database = os.getenv("FIRESTORE_DATABASE", "exxora")
        _client = firestore.AsyncClient(database=database)
    return _client


async def create_project(
    project_id: str,
    website_url: str,
    product_urls: list[str],
) -> dict[str, Any]:
    """Create a new project document in Firestore."""
    doc = {
        "project_id": project_id,
        "website_url": website_url,
        "product_urls": product_urls,
        "status": "created",
        "current_agent": None,
        "progress": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "adk_session_id": None,
        "brand_dna": None,
        "market_strategy": None,
        "campaign_kit": None,
        "launch_results": None,
        "performance_report": None,
        "error": None,
    }
    client = _get_client()
    await client.collection(COLLECTION).document(project_id).set(doc)
    logger.info("Created project %s", project_id)
    return doc


async def get_project(project_id: str) -> dict[str, Any] | None:
    """Fetch a project document by ID. Returns None if not found."""
    client = _get_client()
    doc = await client.collection(COLLECTION).document(project_id).get()
    if doc.exists:
        return doc.to_dict()
    return None


async def update_project(project_id: str, updates: dict[str, Any]) -> None:
    """Partial update on a project document."""
    updates["updated_at"] = datetime.now(timezone.utc).isoformat()
    client = _get_client()
    await client.collection(COLLECTION).document(project_id).update(updates)
