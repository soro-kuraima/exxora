"""Custom API routes for the Exxora frontend."""

from __future__ import annotations

from fastapi import APIRouter

router = APIRouter()


@router.post("/projects")
async def create_project(website_url: str, product_urls: list[str] | None = None) -> dict:
    """Create a new marketing project and start the agent pipeline."""
    # TODO: Implement in Phase 4 (Task 4.1.1)
    return {"status": "not_implemented"}


@router.get("/projects/{project_id}")
async def get_project(project_id: str) -> dict:
    """Get full project data including all agent outputs."""
    # TODO: Implement in Phase 4 (Task 4.1.3)
    return {"status": "not_implemented"}
