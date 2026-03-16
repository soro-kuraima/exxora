"""API request and response schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class CreateProjectRequest(BaseModel):
    website_url: str
    product_urls: list[str] = Field(default_factory=list)

    @field_validator("website_url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        v = v.strip()
        if not v.startswith(("http://", "https://")):
            raise ValueError("website_url must start with http:// or https://")
        return v

    @field_validator("product_urls")
    @classmethod
    def validate_product_urls(cls, v: list[str]) -> list[str]:
        if len(v) > 5:
            raise ValueError("Maximum 5 product URLs allowed")
        for url in v:
            if not url.strip().startswith(("http://", "https://")):
                raise ValueError(f"Invalid product URL: {url}")
        return [u.strip() for u in v]


class CreateProjectResponse(BaseModel):
    project_id: str
    status: str
    adk_session_id: str | None = None


class ProjectStatusEvent(BaseModel):
    agent: str
    status: str  # pending, running, complete, error
    progress: int  # 0-100
    step: str | None = None


class ProjectSummary(BaseModel):
    project_id: str
    website_url: str
    status: str
    progress: int
    current_agent: str | None = None
    created_at: str
    error: str | None = None
