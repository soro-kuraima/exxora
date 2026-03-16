"""Pydantic models for structured data passed between agents."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class Product(BaseModel):
    name: str
    description: str
    price: str | None = None
    features: list[str] = Field(default_factory=list)
    image_url: str | None = None


class BrandDNA(BaseModel):
    brand_name: str
    tagline: str | None = None
    mission: str | None = None
    values: list[str] = Field(default_factory=list)
    tone_of_voice: str = "professional"
    color_palette: list[str] = Field(default_factory=list)
    typography: dict[str, str] = Field(default_factory=dict)
    products: list[Product] = Field(default_factory=list)
    industry: str | None = None
    competitors: list[str] = Field(default_factory=list)
    unique_selling_propositions: list[str] = Field(default_factory=list)
    target_audience_signals: list[str] = Field(default_factory=list)
    image_urls: list[str] = Field(default_factory=list)


class AudienceSegment(BaseModel):
    persona_name: str
    demographics: str
    psychographics: str | None = None
    interests: list[str] = Field(default_factory=list)
    pain_points: list[str] = Field(default_factory=list)
    online_behavior: str | None = None
    preferred_platforms: list[str] = Field(default_factory=list)


class PlatformRecommendation(BaseModel):
    platform: str
    rationale: str
    content_types: list[str] = Field(default_factory=list)
    posting_frequency: str | None = None
    optimal_timing: str | None = None


class MarketStrategy(BaseModel):
    audience_segments: list[AudienceSegment] = Field(default_factory=list)
    platform_recommendations: list[PlatformRecommendation] = Field(default_factory=list)
    messaging_themes: list[str] = Field(default_factory=list)
    content_formats: list[str] = Field(default_factory=list)
    targeting_signals: dict[str, list[str]] = Field(default_factory=dict)
    budget_allocation: dict[str, float] = Field(default_factory=dict)
    campaign_timeline: list[dict[str, str]] = Field(default_factory=list)


class CampaignAsset(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    asset_type: str  # "post", "ad_creative", "video", "brand_story"
    platform: str | None = None
    title: str | None = None
    ad_copy: str | None = Field(default=None, alias="copy", serialization_alias="copy")
    hashtags: list[str] = Field(default_factory=list)
    cta: str | None = None
    artifact_key: str | None = None
    metadata: dict = Field(default_factory=dict)


class CampaignKit(BaseModel):
    posts: list[CampaignAsset] = Field(default_factory=list)
    ad_creatives: list[CampaignAsset] = Field(default_factory=list)
    video_ads: list[CampaignAsset] = Field(default_factory=list)
    brand_story: CampaignAsset | None = None


class LaunchedCampaign(BaseModel):
    platform: str
    campaign_id: str
    campaign_name: str | None = None
    status: str = "simulated"
    budget: float | None = None
    targeting: dict = Field(default_factory=dict)
    is_mock: bool = True


class LaunchResults(BaseModel):
    campaigns: list[LaunchedCampaign] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class CampaignMetrics(BaseModel):
    impressions: int = 0
    clicks: int = 0
    ctr: float = 0.0
    conversions: int = 0
    spend: float = 0.0
    roas: float = 0.0
    engagement_rate: float = 0.0


class PerformanceReport(BaseModel):
    campaign_metrics: dict[str, CampaignMetrics] = Field(default_factory=dict)
    insights: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class ProjectInput(BaseModel):
    website_url: str
    product_urls: list[str] = Field(default_factory=list, max_length=5)
