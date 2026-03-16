"""Brand DNA Agent — analyzes website content to extract brand identity."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from ..shared.config import MODEL_CHAINS
from .tools import crawl_website, extract_structured_content

brand_dna_agent = LlmAgent(
    name="brand_dna_agent",
    model=MODEL_CHAINS["brand_dna_agent"][0],
    description="Analyzes website content to extract brand identity, values, products, and tone of voice.",
    instruction="""You are an expert brand strategist AI. Your job is to deeply understand a brand from its website content.

You will receive website URLs in the session state. Use the crawl_website tool to fetch content from each URL provided in {input_urls}.

After crawling, use extract_structured_content to organize the raw content.

Then analyze everything and produce a comprehensive Brand DNA profile as a JSON object with these fields:
- brand_name: The brand/company name
- tagline: Their tagline or slogan (if found)
- mission: Their mission statement or purpose
- values: List of core brand values
- tone_of_voice: How they communicate (e.g., "professional and authoritative", "friendly and casual", "bold and disruptive")
- color_palette: Any color references or visual identity signals found
- typography: Font or style references found
- products: List of products/services, each with name, description, price (if found), features, and image_url (pick the best product image URL from crawl results)
- industry: The industry they operate in
- competitors: Any competitors mentioned or inferred
- unique_selling_propositions: What makes them different
- target_audience_signals: Who their content seems to target
- image_urls: The best product/hero images found on the site (from the image_urls returned by crawl_website). Pick up to 8 high-quality product or lifestyle images.

Be thorough — this Brand DNA drives all downstream marketing decisions. Crawl ALL provided URLs before forming your analysis.

Output your final analysis as a well-structured JSON object.""",
    tools=[crawl_website, extract_structured_content],
    output_key="brand_dna",
)
