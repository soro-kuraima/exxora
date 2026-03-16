"""Custom API routes for the Exxora frontend."""

from __future__ import annotations

import asyncio
import json
import logging
import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse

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

    # If already completed, send final state and close
    if doc["status"] in ("completed", "error"):

        async def _finished_stream():
            event = {
                "agent": "pipeline",
                "status": doc["status"],
                "progress": doc.get("progress", 0),
                "step": doc.get("error"),
            }
            yield f"data: {json.dumps(event)}\n\n"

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
    return await _get_stage_output(project_id, "campaign_kit")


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
        try:
            data = json.loads(data)
        except json.JSONDecodeError:
            pass
    return {"project_id": project_id, key: data}


# ---------------------------------------------------------------------------
# 4.1.4  GET /assets/{artifact_key}/download — signed GCS URL
# ---------------------------------------------------------------------------

@router.get("/assets/{artifact_key:path}/download")
async def download_asset(artifact_key: str) -> dict:
    """Generate a temporary signed URL for downloading an asset from GCS."""
    try:
        url = get_signed_url(artifact_key, expiration_hours=1)
    except Exception as exc:
        logger.warning("Failed to generate signed URL for %s: %s", artifact_key, exc)
        raise HTTPException(status_code=404, detail="Asset not found") from exc
    return {"artifact_key": artifact_key, "download_url": url, "expires_in_seconds": 3600}
