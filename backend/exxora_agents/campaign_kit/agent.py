"""Campaign Kit Agent — generates multimodal creative assets.

This is the CREATIVE STORYTELLER showcase for the hackathon.
It uses Gemini's interleaved text+image output to produce rich,
mixed-media marketing content in a single generation call.
"""

from __future__ import annotations

from google.adk.agents import LlmAgent

from ..shared.config import MODEL_CHAINS
from .tools import (
    compose_brand_story,
    generate_ad_creative,
    generate_social_post_with_image,
    generate_video_ad,
)

campaign_kit_agent = LlmAgent(
    name="campaign_kit_agent",
    model=MODEL_CHAINS["campaign_kit_agent"][0],
    description=(
        "Generates creative campaign assets including social posts with images, "
        "ad creatives, video ads, and interleaved brand stories."
    ),
    instruction="""You are a world-class creative director and content creator.

Using the brand DNA: {brand_dna}
And the marketing strategy: {market_strategy}

Generate a campaign kit with rich, multimodal creative assets.

IMPORTANT: The image generation API has strict rate limits. You MUST call tools
ONE AT A TIME — wait for each tool to return before calling the next. Never
call multiple image-generating tools in a single response.

Generate assets in this order:

1. SOCIAL MEDIA POSTS (3 posts):
   Call generate_social_post_with_image for each post — one per turn.
   Cover 3 different platforms (Instagram, LinkedIn, X). Each post needs
   platform-appropriate copy and a matching AI-generated image.

2. AD CREATIVE (1 ad):
   Call generate_ad_creative for one display banner ad.

3. BRAND STORY (1 interleaved narrative):
   Call compose_brand_story to create a rich mixed-media narrative that weaves
   text and images together. This is the CREATIVE STORYTELLER showcase —
   make it compelling, visual, and emotionally resonant.

4. VIDEO AD (1 video):
   Call generate_video_ad with a detailed scene description and script.
   Keep it short (6 seconds) and impactful.

For ALL content ensure:
- Visual consistency with the brand's identity and tone
- Message alignment with the targeting strategy
- Platform-appropriate dimensions and format
- Compelling storytelling that drives engagement

After generating all assets, output a structured JSON summary listing every
asset with its type, platform, description, and artifact reference.""",
    tools=[
        generate_social_post_with_image,
        generate_ad_creative,
        generate_video_ad,
        compose_brand_story,
    ],
    output_key="campaign_kit",
)
