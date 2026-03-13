"""API request and response schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CreateProjectRequest(BaseModel):
    website_url: str
    product_urls: list[str] = Field(default_factory=list, max_length=5)


class CreateProjectResponse(BaseModel):
    project_id: str
    status: str
    adk_session_id: str | None = None


class ProjectStatusEvent(BaseModel):
    agent: str
    status: str  # pending, running, complete, error
    progress: int  # 0-100
    step: str | None = None
