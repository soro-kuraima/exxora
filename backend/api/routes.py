"""Custom API routes for the Exxora frontend."""

from __future__ import annotations

import asyncio
import io
import json
import logging
import uuid
import zipfile

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import Response, StreamingResponse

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
            # Send per-stage events so the frontend can reconstruct state.
            # Find the first stage without output — that's the actual failure point.
            first_missing: str | None = None
            if doc["status"] == "error":
                for sname in stage_names:
                    if doc.get(stage_output_keys[sname]) is None:
                        first_missing = sname
                        break

            for sname in stage_names:
                output_key = stage_output_keys[sname]
                if doc.get(output_key) is not None:
                    yield f"data: {json.dumps({'agent': sname, 'status': 'complete', 'progress': 0})}\n\n"
                elif sname == first_missing or sname in error_stage:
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
    doc = await firestore.get_project(project_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Project not found")

    raw_ck = doc.get("campaign_kit")
    if raw_ck is None:
        raise HTTPException(
            status_code=404,
            detail="campaign_kit not yet available for project " + project_id,
        )
    if isinstance(raw_ck, str):
        raw_ck = _extract_json(raw_ck)

    kit = _normalize_campaign_kit(raw_ck)

    # Extract story_parts from the brand_story artifact references
    story_parts: list[dict] = []
    bs = kit.get("brand_story")
    if isinstance(bs, dict):
        # Extract story image refs from the raw data (before normalization collapsed them)
        if isinstance(raw_ck, dict):
            raw_items = raw_ck
            for k in ("campaign_kit_summary", "campaign_kit", "assets"):
                if k in raw_ck:
                    raw_items = raw_ck[k]
                    break
            if isinstance(raw_items, list):
                for item in raw_items:
                    if isinstance(item, dict) and "story" in (item.get("asset_type") or "").lower():
                        raw_refs = item.get("artifact_reference") or item.get("artifact_key")
                        if isinstance(raw_refs, list):
                            for ref in raw_refs:
                                story_parts.append({"type": "image", "artifact": ref})
                        elif isinstance(raw_refs, str):
                            story_parts.append({"type": "image", "artifact": raw_refs})
                        # Add description as text part before images
                        desc = item.get("description") or item.get("copy")
                        if desc and story_parts:
                            story_parts.insert(0, {"type": "text", "content": desc})
                        break

    # Extract brand_name from brand_dna
    brand_name = ""
    raw_bd = doc.get("brand_dna")
    if raw_bd is not None:
        if isinstance(raw_bd, str):
            raw_bd = _extract_json(raw_bd)
        if isinstance(raw_bd, dict):
            brand_name = raw_bd.get("brand_name", "")

    return {
        "project_id": project_id,
        "campaign_kit": kit,
        "story_parts": story_parts,
        "brand_name": brand_name,
    }


@router.get("/projects/{project_id}/campaigns")
async def get_campaigns(project_id: str) -> dict:
    """Get the Campaign Launch results for a project."""
    result = await _get_stage_output(project_id, "launch_results")
    raw = result.get("launch_results", {})
    result["launch_results"] = _normalize_launch_results(raw)
    return result


@router.get("/projects/{project_id}/performance")
async def get_performance(project_id: str) -> dict:
    """Get the Performance Report for a project."""
    result = await _get_stage_output(project_id, "performance_report")
    raw = result.get("performance_report", {})
    result["performance_report"] = _normalize_performance_report(raw)
    return result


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

    # Unwrap nested campaign_kit / campaign_kit_summary key
    items = raw
    if isinstance(raw, dict):
        for candidate_key in ("campaign_kit", "campaign_kit_summary", "assets"):
            if candidate_key in raw:
                items = raw[candidate_key]
                break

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
            or item.get("artifact_reference")
            or item.get("image_artifact")
            or item.get("video_artifact"),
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

def _normalize_launch_results(raw: Any) -> dict:
    """Normalize LLM launch_results into the frontend LaunchResults shape."""
    if isinstance(raw, str):
        return {"campaigns": [], "errors": [raw]}

    if not isinstance(raw, dict):
        return {"campaigns": [], "errors": []}

    # Unwrap nested key
    if "launch_results" in raw and isinstance(raw["launch_results"], dict):
        raw = raw["launch_results"]

    raw_campaigns = raw.get("campaigns", [])
    if not isinstance(raw_campaigns, list):
        raw_campaigns = []

    campaigns = []
    for c in raw_campaigns:
        if not isinstance(c, dict):
            continue
        # Normalize budget: LLM may use daily_budget_usd, budget, daily_budget
        budget = (
            c.get("budget")
            or c.get("daily_budget_usd")
            or c.get("daily_budget")
        )
        campaigns.append({
            "platform": c.get("platform", "unknown"),
            "campaign_id": c.get("campaign_id", ""),
            "campaign_name": c.get("campaign_name"),
            "status": c.get("status", "unknown"),
            "budget": budget,
            "targeting": c.get("targeting") or c.get("settings", {}).get("targeting", {}),
            "is_mock": c.get("is_mock", True),
            "api_version": c.get("api_version"),
            "resources_created": c.get("resources_created", {}),
            "settings": c.get("settings", {}),
        })

    # Normalize errors: may be strings or {platform, message} dicts
    raw_errors = raw.get("errors", [])
    if not isinstance(raw_errors, list):
        raw_errors = []
    errors = []
    for e in raw_errors:
        if isinstance(e, str):
            errors.append(e)
        elif isinstance(e, dict):
            platform = e.get("platform", "")
            message = e.get("message", str(e))
            errors.append(f"{platform}: {message}" if platform else message)

    return {"campaigns": campaigns, "errors": errors}


def _normalize_performance_report(raw: Any) -> dict:
    """Normalize LLM performance_report into the frontend PerformanceReport shape."""
    empty = {
        "campaign_metrics": {},
        "aggregated_totals": None,
        "daily_breakdown": [],
        "insights": [],
        "recommendations": [],
        "executive_summary": None,
    }

    if isinstance(raw, str):
        # LLM returned a plain text string instead of structured data
        empty["executive_summary"] = raw
        return empty

    if not isinstance(raw, dict):
        return empty

    # Unwrap nested key
    if "performance_report" in raw and isinstance(raw["performance_report"], dict):
        raw = raw["performance_report"]

    return {
        "campaign_metrics": raw.get("campaign_metrics", {}),
        "aggregated_totals": raw.get("aggregated_totals"),
        "daily_breakdown": raw.get("daily_breakdown", []),
        "insights": raw.get("insights", []),
        "recommendations": raw.get("recommendations", []),
        "executive_summary": raw.get("executive_summary"),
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
# 5.2.2  GET /projects/{id}/download-kit — ZIP of campaign kit assets
# ---------------------------------------------------------------------------

@router.get("/projects/{project_id}/download-kit")
async def download_campaign_kit(project_id: str) -> Response:
    """Download the full campaign kit as a ZIP file.

    Includes images, video (if available), post copy as text files, and a
    campaign-guide.md with platform-specific launch instructions.
    """
    from google.cloud import storage as gcs_storage

    doc = await firestore.get_project(project_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Project not found")

    raw_kit = doc.get("campaign_kit")
    if raw_kit is None:
        raise HTTPException(status_code=404, detail="Campaign kit not available yet")

    if isinstance(raw_kit, str):
        raw_kit = _extract_json(raw_kit)
    kit = _normalize_campaign_kit(raw_kit)

    brand_dna = doc.get("brand_dna", {})
    if isinstance(brand_dna, str):
        brand_dna = _extract_json(brand_dna)
    brand_name = brand_dna.get("brand_name", "Campaign") if isinstance(brand_dna, dict) else "Campaign"

    buf = io.BytesIO()
    client = gcs_storage.Client()
    bucket = client.bucket(GCS_BUCKET)

    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        idx = 1

        # Social Posts
        for post in kit.get("posts", []):
            platform = post.get("platform", "social")
            title = post.get("title", f"post-{idx}")
            copy_text = post.get("copy") or ""

            txt = f"# {title}\n\nPlatform: {platform}\n\n{copy_text}"
            hashtags = post.get("hashtags", [])
            if hashtags:
                txt += "\n\nHashtags: " + " ".join(
                    t if t.startswith("#") else f"#{t}" for t in hashtags
                )
            cta = post.get("cta")
            if cta:
                txt += f"\n\nCTA: {cta}"
            zf.writestr(f"posts/{idx:02d}-{_safe_name(platform)}-post.txt", txt)

            artifact_key = post.get("artifact_key")
            if artifact_key:
                _add_asset_to_zip(zf, bucket, project_id, artifact_key, f"posts/{idx:02d}-{_safe_name(platform)}-image.png")
            idx += 1

        # Ad Creatives
        idx = 1
        for ad in kit.get("ad_creatives", []):
            platform = ad.get("platform", "display")
            txt = f"# {ad.get('title', f'Ad Creative {idx}')}\n\nPlatform: {platform}\n\n{ad.get('copy', '')}"
            zf.writestr(f"ad-creatives/{idx:02d}-{_safe_name(platform)}-ad.txt", txt)

            artifact_key = ad.get("artifact_key")
            if artifact_key:
                _add_asset_to_zip(zf, bucket, project_id, artifact_key, f"ad-creatives/{idx:02d}-{_safe_name(platform)}-image.png")
            idx += 1

        # Video Ads
        for i, video in enumerate(kit.get("video_ads", []), 1):
            script = video.get("copy", "")
            if script:
                zf.writestr(f"video/{i:02d}-script.txt", script)
            artifact_key = video.get("artifact_key")
            if artifact_key:
                _add_asset_to_zip(zf, bucket, project_id, artifact_key, f"video/{i:02d}-video.mp4")

        # Campaign Guide
        guide = _build_campaign_guide(brand_name, kit)
        zf.writestr("campaign-guide.md", guide)

    buf.seek(0)
    filename = f"{_safe_name(brand_name)}-campaign-kit.zip"

    return Response(
        content=buf.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _add_asset_to_zip(
    zf: zipfile.ZipFile,
    bucket: "gcs_storage.Bucket",  # type: ignore[name-defined]
    project_id: str,
    artifact_key: str,
    archive_path: str,
) -> None:
    """Download a GCS blob and add it to the ZIP. Silently skips missing assets."""
    blob_name = f"projects/{project_id}/{artifact_key}"
    try:
        blob = bucket.blob(blob_name)
        data = blob.download_as_bytes()
        zf.writestr(archive_path, data)
    except Exception as exc:
        logger.debug("Skipping asset %s: %s", blob_name, exc)


def _safe_name(name: str) -> str:
    """Convert a string to a safe filename fragment."""
    return "".join(c if c.isalnum() or c in "-_" else "-" for c in name.lower()).strip("-")[:40]


def _build_campaign_guide(brand_name: str, kit: dict) -> str:
    """Generate a markdown campaign guide for the ZIP."""
    lines = [
        f"# {brand_name} — Campaign Kit Guide\n",
        "This ZIP contains all generated campaign assets.\n",
        "## Contents\n",
    ]

    posts = kit.get("posts", [])
    ads = kit.get("ad_creatives", [])
    videos = kit.get("video_ads", [])

    if posts:
        lines.append(f"- **{len(posts)} Social Posts** — Ready-to-publish content with images\n")
    if ads:
        lines.append(f"- **{len(ads)} Ad Creatives** — Display/banner ads\n")
    if videos:
        lines.append(f"- **{len(videos)} Video Ad(s)** — Video content with scripts\n")

    lines.append("\n## Platform Launch Instructions\n")

    lines.append("### Meta (Facebook / Instagram)\n")
    lines.append("1. Go to [Meta Ads Manager](https://www.facebook.com/adsmanager)\n")
    lines.append("2. Create a new campaign with your objective (Awareness, Traffic, Conversions)\n")
    lines.append("3. Upload the images from the `posts/` folder\n")
    lines.append("4. Copy the post text from the corresponding `.txt` file\n")
    lines.append("5. Set your targeting, budget, and schedule\n\n")

    lines.append("### Google Ads\n")
    lines.append("1. Go to [Google Ads](https://ads.google.com)\n")
    lines.append("2. Create a Display or Performance Max campaign\n")
    lines.append("3. Upload ad creatives from the `ad-creatives/` folder\n")
    lines.append("4. Use the headlines and descriptions from the `.txt` files\n")
    lines.append("5. Configure targeting and bidding strategy\n\n")

    lines.append("### LinkedIn\n")
    lines.append("1. Go to [LinkedIn Campaign Manager](https://www.linkedin.com/campaignmanager)\n")
    lines.append("2. Create a Sponsored Content campaign\n")
    lines.append("3. Use the professional-focused posts from the `posts/` folder\n")
    lines.append("4. Set company page as the identity and configure targeting\n\n")

    lines.append("### X (Twitter)\n")
    lines.append("1. Go to [X Ads](https://ads.twitter.com)\n")
    lines.append("2. Create a new campaign\n")
    lines.append("3. Upload images and use the concise post copy\n")
    lines.append("4. Add relevant hashtags from the `.txt` files\n\n")

    lines.append("---\n")
    lines.append(f"*Generated by Exxora AI Performance Marketing for {brand_name}*\n")

    return "".join(lines)


# ---------------------------------------------------------------------------
# 4.1.4  GET /assets/{artifact_key}/download — signed GCS URL
# ---------------------------------------------------------------------------

@router.get("/assets/{project_id}/{filename:path}")
async def serve_asset(project_id: str, filename: str):
    """Serve an asset directly from GCS."""
    from google.cloud import storage as gcs_storage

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
