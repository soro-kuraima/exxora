/**
 * Shared TypeScript types matching the backend Pydantic models.
 */

export interface Product {
  name: string;
  description: string;
  price: string | null;
  features: string[];
  image_url: string | null;
}

export interface BrandDNA {
  brand_name: string;
  tagline: string | null;
  mission: string | null;
  values: string[];
  tone_of_voice: string;
  color_palette: string[];
  products: Product[];
  industry: string | null;
  competitors: string[];
  unique_selling_propositions: string[];
  target_audience_signals: string[];
  image_urls: string[];
}

export interface AudienceSegment {
  persona_name: string;
  demographics: string;
  psychographics: string | null;
  interests: string[];
  pain_points: string[];
  online_behavior: string | null;
  preferred_platforms: string[];
}

export interface PlatformRecommendation {
  platform: string;
  rationale: string;
  content_types: string[];
  posting_frequency: string | null;
  optimal_timing: string | null;
}

export interface MarketStrategy {
  audience_segments: AudienceSegment[];
  platform_recommendations: PlatformRecommendation[];
  messaging_themes: string[];
  content_formats: string[];
  targeting_signals: Record<string, string[]>;
  budget_allocation: Record<string, number>;
  campaign_timeline: Record<string, string>[];
}

export interface CampaignAsset {
  asset_type: string;
  platform: string | null;
  title: string | null;
  copy: string | null;
  hashtags: string[];
  cta: string | null;
  artifact_key: string | null;
  metadata: Record<string, unknown>;
}

export interface CampaignKit {
  posts: CampaignAsset[];
  ad_creatives: CampaignAsset[];
  video_ads: CampaignAsset[];
  brand_story: CampaignAsset | null;
}

export interface LaunchedCampaign {
  platform: string;
  campaign_id: string;
  campaign_name: string | null;
  status: string;
  budget: number | null;
  targeting: Record<string, unknown>;
  is_mock: boolean;
  api_version: string | null;
  resources_created: Record<string, unknown>;
  settings: Record<string, unknown>;
}

export interface LaunchResults {
  campaigns: LaunchedCampaign[];
  errors: string[];
}

export interface CampaignMetrics {
  impressions: number;
  clicks: number;
  ctr: number;
  conversions: number;
  spend: number;
  revenue: number;
  roas: number;
  cpc: number;
  engagement_rate: number;
}

export interface DailyBreakdown {
  date: string;
  impressions: number;
  clicks: number;
  conversions: number;
  spend: number;
  revenue: number;
}

export interface AggregatedTotals {
  total_impressions: number;
  total_clicks: number;
  total_conversions: number;
  total_spend: number;
  total_revenue: number;
  overall_ctr: number;
  overall_roas: number;
}

export interface PerformanceReport {
  campaign_metrics: Record<string, CampaignMetrics>;
  aggregated_totals: AggregatedTotals | null;
  daily_breakdown: DailyBreakdown[];
  insights: string[];
  recommendations: string[];
  executive_summary: string | null;
}

export interface StoryPart {
  type: "text" | "image";
  content?: string;
  artifact?: string;
}
