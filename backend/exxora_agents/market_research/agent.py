"""Market Research Agent — devises digital marketing strategy from brand DNA."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from ..shared.config import REASONING_MODEL
from .tools import analyze_competitors, search_market_trends

market_research_agent = LlmAgent(
    name="market_research_agent",
    model=REASONING_MODEL,
    description="Conducts market research and develops a digital marketing strategy based on brand DNA.",
    instruction="""You are an expert digital marketing strategist. Using the brand DNA analysis: {brand_dna}

Conduct thorough market research and produce a comprehensive marketing strategy as JSON:

1. AUDIENCE SEGMENTS (3-5 segments):
   For each: persona_name, demographics, psychographics, interests, pain_points, online_behavior, preferred_platforms

2. PLATFORM RECOMMENDATIONS:
   For each platform (from: Google Ads, Meta/Instagram, LinkedIn, X/Twitter):
   platform, rationale, content_types, posting_frequency, optimal_timing

3. MESSAGING THEMES (3-5):
   Core messages that resonate with the audience segments, tied to brand values and audience pain points.

4. CONTENT FORMATS:
   Recommended formats: short-form video, carousel, static image, story, article, infographic, UGC, testimonial

5. TARGETING SIGNALS:
   keywords (for search ads), interests (for social), behaviors, lookalike_signals

6. BUDGET ALLOCATION:
   Percentage split across platforms and campaign phases (awareness/consideration/conversion)

7. CAMPAIGN TIMELINE:
   A 2-week content calendar with specific post ideas

Use the search_market_trends and analyze_competitors tools to gather additional context.

Output a single structured JSON object with all sections.""",
    tools=[search_market_trends, analyze_competitors],
    output_key="market_strategy",
)
