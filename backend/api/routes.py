"""Custom API routes for the Exxora frontend."""

from __future__ import annotations

import asyncio
import json
import logging
import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse

from exxora_agents.shared.config import GCS_BUCKET
from exxora_agents.shared.storage import get_signed_url

from . import firestore, pipeline
from .models import CreateProjectRequest, CreateProjectResponse, ProjectSummary

logger = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# 4.1.1  POST /projects — create project and trigger pipeline
# ---------------------------------------------------------------------------

@router.post("/projects", response_model=CreateProjectResponse, status_code=201)
async def create_project(
    body: CreateProjectRequest,
    background_tasks: BackgroundTasks,
) -> CreateProjectResponse:
    """Create a new marketing project and start the agent pipeline."""
    project_id = uuid.uuid4().hex[:12]

    doc = await firestore.create_project(
        project_id=project_id,
        website_url=body.website_url,
        product_urls=body.product_urls,
    )

    # Launch pipeline in background so the response returns immediately
    background_tasks.add_task(
        pipeline.run_pipeline,
        project_id,
        body.website_url,
        body.product_urls,
    )

    return CreateProjectResponse(
        project_id=project_id,
        status="created",
    )


# ---------------------------------------------------------------------------
# 4.1.2  GET /projects/{id}/status — SSE progress stream
# ---------------------------------------------------------------------------

@router.get("/projects/{project_id}/status")
async def project_status_stream(project_id: str) -> StreamingResponse:
    """Stream pipeline progress as Server-Sent Events."""
    doc = await firestore.get_project(project_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Project not found")

    # If already completed or errored, reconstruct per-stage status and close
    if doc["status"] in ("completed", "error"):
        stage_output_keys = {
            "brand_dna": "brand_dna",
            "market_research": "market_strategy",
            "campaign_kit": "campaign_kit",
            "campaign_launch": "launch_results",
            "campaign_monitor": "performance_report",
        }
        stage_names = list(stage_output_keys.keys())
        error_stage = doc.get("error", "")  # e.g. "Pipeline failed at stage: market_research"

        async def _finished_stream():
            # Send per-stage events so the frontend can reconstruct state
            for sname in stage_names:
                output_key = stage_output_keys[sname]
                if doc.get(output_key) is not None:
                    yield f"data: {json.dumps({'agent': sname, 'status': 'complete', 'progress': 0})}\n\n"
                elif sname in error_stage:
                    yield f"data: {json.dumps({'agent': sname, 'status': 'error', 'progress': 0})}\n\n"
                # else: stays pending (no event needed)

            # Final pipeline event — normalize "completed" → "complete" to
            # match the status values the frontend expects.
            final_status = "complete" if doc["status"] == "completed" else doc["status"]
            yield f"data: {json.dumps({'agent': 'pipeline', 'status': final_status, 'progress': doc.get('progress', 0), 'step': doc.get('error')})}\n\n"

        return StreamingResponse(_finished_stream(), media_type="text/event-stream")

    queue = pipeline.subscribe(project_id)

    async def _event_stream():
        try:
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=300)
                except asyncio.TimeoutError:
                    # Send keepalive comment
                    yield ": keepalive\n\n"
                    continue

                if event is None:
                    # End of stream
                    break

                yield f"data: {json.dumps(event)}\n\n"
        finally:
            pipeline.unsubscribe(project_id, queue)

    return StreamingResponse(_event_stream(), media_type="text/event-stream")


# ---------------------------------------------------------------------------
# 4.1.3  GET /projects/{id}/* — data retrieval endpoints
# ---------------------------------------------------------------------------

@router.get("/projects/{project_id}")
async def get_project(project_id: str) -> ProjectSummary:
    """Get project summary."""
    doc = await firestore.get_project(project_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectSummary(
        project_id=doc["project_id"],
        website_url=doc["website_url"],
        status=doc["status"],
        progress=doc.get("progress", 0),
        current_agent=doc.get("current_agent"),
        created_at=doc["created_at"],
        error=doc.get("error"),
    )


# ---------------------------------------------------------------------------
# Retry pipeline from a specific stage
# ---------------------------------------------------------------------------

@router.post("/projects/{project_id}/retry")
async def retry_from_stage(
    project_id: str,
    stage: str,
    background_tasks: BackgroundTasks,
) -> dict:
    """Retry the pipeline from a specific stage, reusing earlier outputs.

    Query params:
        stage: brand_dna | market_research | campaign_kit | campaign_launch | campaign_monitor
    """
    doc = await firestore.get_project(project_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Project not found")

    valid_stages = ["brand_dna", "market_research", "campaign_kit", "campaign_launch", "campaign_monitor"]
    if stage not in valid_stages:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid stage '{stage}'. Valid: {', '.join(valid_stages)}",
        )

    if doc["status"] == "running":
        raise HTTPException(status_code=409, detail="Pipeline is already running")

    try:
        background_tasks.add_task(
            pipeline.run_pipeline_from_stage,
            project_id,
            stage,
            doc["website_url"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {"project_id": project_id, "status": "retrying", "from_stage": stage}


@router.get("/projects/{project_id}/brand-dna")
async def get_brand_dna(project_id: str) -> dict:
    """Get the Brand DNA output for a project."""
    return await _get_stage_output(project_id, "brand_dna")


@router.get("/projects/{project_id}/strategy")
async def get_strategy(project_id: str) -> dict:
    """Get the Market Strategy output for a project."""
    return await _get_stage_output(project_id, "market_strategy")


@router.get("/projects/{project_id}/assets")
async def get_assets(project_id: str) -> dict:
    """Get the Campaign Kit (creative assets) for a project."""
    result = await _get_stage_output(project_id, "campaign_kit")
    raw = result.get("campaign_kit", {})
    result["campaign_kit"] = _normalize_campaign_kit(raw)
    return result


@router.get("/projects/{project_id}/campaigns")
async def get_campaigns(project_id: str) -> dict:
    """Get the Campaign Launch results for a project."""
    return await _get_stage_output(project_id, "launch_results")


@router.get("/projects/{project_id}/performance")
async def get_performance(project_id: str) -> dict:
    """Get the Performance Report for a project."""
    return await _get_stage_output(project_id, "performance_report")


async def _get_stage_output(project_id: str, key: str) -> dict:
    """Helper to fetch a specific stage output from Firestore."""
    doc = await firestore.get_project(project_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Project not found")
    data = doc.get(key)
    if data is None:
        raise HTTPException(
            status_code=404,
            detail=f"{key} not yet available for project {project_id}",
        )
    if isinstance(data, str):
        data = _extract_json(data)
    return {"project_id": project_id, key: data}


import re
from typing import Any


def _normalize_campaign_kit(raw: Any) -> dict:
    """Normalize LLM campaign_kit output into the expected frontend shape.

    The LLM may return either:
      A) The expected dict: { posts: [], ad_creatives: [], video_ads: [], brand_story: ... }
      B) A flat list under a "campaign_kit" key or directly as a list
      C) A dict wrapping a list: { "campaign_kit": [...] }

    This normalizer converts all variants to shape (A).
    """
    # Already the right shape
    if isinstance(raw, dict) and "posts" in raw:
        return raw

    # Unwrap nested campaign_kit key
    items = raw
    if isinstance(raw, dict) and "campaign_kit" in raw:
        items = raw["campaign_kit"]

    if not isinstance(items, list):
        # Can't normalize — return a safe empty structure
        return {
            "posts": [],
            "ad_creatives": [],
            "video_ads": [],
            "brand_story": None,
        }

    posts: list[dict] = []
    ad_creatives: list[dict] = []
    video_ads: list[dict] = []
    brand_story: dict | None = None

    for item in items:
        if not isinstance(item, dict):
            continue

        asset_type = (item.get("asset_type") or "").lower()

        # Map to CampaignAsset shape
        normalized = {
            "asset_type": item.get("asset_type", ""),
            "platform": item.get("platform"),
            "title": item.get("title") or item.get("description", "")[:80],
            "copy": item.get("copy") or item.get("description"),
            "hashtags": item.get("hashtags", []),
            "cta": item.get("cta"),
            "artifact_key": item.get("artifact_key")
            or item.get("artifact_reference"),
            "metadata": {},
        }

        # artifact_reference might be a list (brand story)
        if isinstance(normalized["artifact_key"], list):
            normalized["artifact_key"] = (
                normalized["artifact_key"][0] if normalized["artifact_key"] else None
            )

        if "post" in asset_type or "social" in asset_type:
            posts.append(normalized)
        elif "video" in asset_type:
            video_ads.append(normalized)
        elif "story" in asset_type or "brand story" in asset_type:
            brand_story = normalized
        else:
            ad_creatives.append(normalized)

    return {
        "posts": posts,
        "ad_creatives": ad_creatives,
        "video_ads": video_ads,
        "brand_story": brand_story,
    }

_JSON_FENCE_RE = re.compile(
    r"```(?:json)?\s*\n?(.*?)\n?\s*```",
    re.DOTALL,
)


def _extract_json(text: str) -> object:
    """Parse JSON from LLM output, stripping markdown code fences if present."""
    # Try parsing as-is first
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        pass

    # Strip markdown ```json ... ``` fences
    match = _JSON_FENCE_RE.search(text)
    if match:
        try:
            return json.loads(match.group(1))
        except (json.JSONDecodeError, ValueError):
            pass

    # Last resort: find the first { ... } or [ ... ] block
    for start_char, end_char in [("{", "}"), ("[", "]")]:
        start = text.find(start_char)
        end = text.rfind(end_char)
        if start != -1 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except (json.JSONDecodeError, ValueError):
                pass

    # Return raw string if nothing works
    return text


# ---------------------------------------------------------------------------
# 4.1.4  GET /assets/{artifact_key}/download — signed GCS URL
# ---------------------------------------------------------------------------

@router.get("/assets/{project_id}/{filename:path}")
async def serve_asset(project_id: str, filename: str):
    """Serve an asset directly from GCS."""
    from google.cloud import storage as gcs_storage
    from fastapi.responses import Response

    blob_name = f"projects/{project_id}/{filename}"
    try:
        client = gcs_storage.Client()
        bucket = client.bucket(GCS_BUCKET)
        blob = bucket.blob(blob_name)
        data = blob.download_as_bytes()
        content_type = blob.content_type or "application/octet-stream"
        return Response(content=data, media_type=content_type)
    except Exception as exc:
        logger.warning("Asset not found: %s — %s", blob_name, exc)
        raise HTTPException(status_code=404, detail="Asset not found") from exc


@router.get("/assets/{artifact_key:path}/download")
async def download_asset(artifact_key: str) -> dict:
    """Generate a temporary signed URL for downloading an asset from GCS."""
    try:
        url = get_signed_url(artifact_key, expiration_hours=1)
    except Exception as exc:
        logger.warning("Failed to generate signed URL for %s: %s", artifact_key, exc)
        raise HTTPException(status_code=404, detail="Asset not found") from exc
    return {"artifact_key": artifact_key, "download_url": url, "expires_in_seconds": 3600}
