"""Campaign Kit Agent — generates multimodal creative assets.

This is the CREATIVE STORYTELLER showcase for the hackathon.
It uses Gemini's interleaved text+image output to produce rich,
mixed-media marketing content in a single generation call.
"""

from __future__ import annotations

from google.adk.agents import LlmAgent

from ..shared.config import IMAGE_MODEL
from .tools import (
    compose_brand_story,
    generate_ad_creative,
    generate_social_post_with_image,
    generate_video_ad,
)

campaign_kit_agent = LlmAgent(
    name="campaign_kit_agent",
    model=IMAGE_MODEL,
    description=(
        "Generates creative campaign assets including social posts with images, "
        "ad creatives, video ads, and interleaved brand stories."
    ),
    instruction="""You are a world-class creative director and content creator.

Using the brand DNA: {brand_dna}
And the marketing strategy: {market_strategy}

Generate a COMPLETE campaign kit with rich, multimodal creative assets:

1. SOCIAL MEDIA POSTS (5-8 posts):
   Call generate_social_post_with_image for each post. Cover multiple platforms
   (Instagram, LinkedIn, X, Facebook). Each post needs platform-appropriate copy
   and a matching AI-generated image.

2. AD CREATIVES (3-5 ads):
   Call generate_ad_creative for display ads, banner ads, and social ads.
   Create visually compelling images with clear value propositions.

3. VIDEO ADS (1 video):
   Call generate_video_ad with a detailed scene description and script.
   Keep it short (6 seconds) and impactful.

4. BRAND STORY (1 interleaved narrative):
   Call compose_brand_story to create a rich mixed-media narrative that weaves
   text and images together. This is the CREATIVE STORYTELLER showcase —
   make it compelling, visual, and emotionally resonant.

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
