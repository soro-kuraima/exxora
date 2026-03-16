"""Market Research Agent — deep research pipeline that gathers, collects, analyzes, and reports.

Replaces a single LlmAgent with a SequentialAgent containing four stages:
  1. Source Gatherer  — searches the web for relevant sources
  2. Data Collector   — crawls discovered URLs to extract content
  3. Research Analyst  — synthesizes collected data into insights
  4. Strategy Reporter — formats insights into the MarketStrategy JSON
"""

from __future__ import annotations

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.tools.google_search_tool import GoogleSearchTool

from ..shared.config import MODEL_CHAINS
from .tools import batch_crawl_urls, crawl_url, plan_research_queries

# ---------------------------------------------------------------------------
# Stage 1: Source Gatherer
# ---------------------------------------------------------------------------
source_gatherer_agent = LlmAgent(
    name="source_gatherer",
    model=MODEL_CHAINS["source_gatherer"][0],
    description="Searches the web for market research sources relevant to the brand.",
    instruction="""\
You are an expert marketing researcher. Your job is to find high-quality sources
for a deep market analysis.

Read the brand DNA from the previous agent: {brand_dna}

**Step 1** — Call plan_research_queries with:
- industry: the brand's industry
- competitors: comma-separated competitor names
- products: comma-separated product/service names
- audience_signals: comma-separated target audience descriptors

**Step 2** — Use Google Search to execute each query from the plan. For each
category (industry_trends, competitor_analysis, audience_research,
platform_benchmarks, content_strategy), run the search queries and collect the
results.

**Step 3** — Output a JSON object with this structure:
{{
  "sources": [
    {{"url": "...", "title": "...", "snippet": "...", "category": "industry_trends|competitor_analysis|audience_research|platform_benchmarks|content_strategy"}}
  ]
}}

Rules:
- Aim for 8-12 unique sources across all categories (quality over quantity).
- Deduplicate URLs — each URL appears only once.
- Prefer authoritative sources: industry reports, marketing blogs (HubSpot,
  Search Engine Journal, Statista, eMarketer, etc.), competitor official sites.
- Skip paywalled, PDF-only, or low-quality sources.
- Include the snippet/description so the next stage can prioritize which to crawl.
- Keep search queries minimal — 1-2 per category max to avoid rate limits.\
""",
    tools=[
        GoogleSearchTool(bypass_multi_tools_limit=True),
        plan_research_queries,
    ],
    output_key="research_sources",
)

# ---------------------------------------------------------------------------
# Stage 2: Data Collector
# ---------------------------------------------------------------------------
data_collector_agent = LlmAgent(
    name="data_collector",
    model=MODEL_CHAINS["data_collector"][0],
    description="Crawls discovered source URLs and extracts relevant content.",
    instruction="""\
You are a research data collector. Your job is to crawl the sources found by the
previous stage and extract the relevant marketing data from each.

Read the discovered sources: {research_sources}

**Step 1** — From the sources list, select the top 5-8 most promising URLs.
Prioritize sources that are likely to contain:
- Concrete statistics and benchmarks
- Competitor marketing strategies
- Audience demographics and behavior data
- Platform-specific performance data

**Step 2** — Call batch_crawl_urls with a JSON array of the selected URLs.
If some URLs fail, that's expected — proceed with what you have.
You may also call crawl_url individually for high-priority sources that failed
in the batch.

**Step 3** — For each successfully crawled source, extract and summarize ONLY
the marketing-relevant information. Discard navigation, ads, footers, and
irrelevant content.

**Step 4** — Output a JSON object with this structure:
{{
  "collected_data": [
    {{
      "url": "...",
      "title": "...",
      "category": "...",
      "key_findings": ["finding 1", "finding 2", ...],
      "statistics": ["stat 1", "stat 2", ...],
      "quotes": ["notable quote or claim with context"]
    }}
  ],
  "crawl_summary": {{
    "attempted": N,
    "succeeded": N,
    "failed": N
  }}
}}

Rules:
- Be thorough — extract ALL relevant data points, stats, and insights.
- Keep key_findings concise but specific (include numbers when available).
- If a source has no useful marketing data, omit it from the output.
- Do NOT include raw markdown — only extracted, structured findings.\
""",
    tools=[crawl_url, batch_crawl_urls],
    output_key="research_data",
)

# ---------------------------------------------------------------------------
# Stage 3: Research Analyst
# ---------------------------------------------------------------------------
research_analyst_agent = LlmAgent(
    name="research_analyst",
    model=MODEL_CHAINS["research_analyst"][0],
    description="Synthesizes collected research data into actionable marketing insights.",
    instruction="""\
You are a senior marketing analyst. Your job is to synthesize all collected
research data into deep, actionable insights.

Read the brand DNA: {brand_dna}
Read the collected research data: {research_data}

Analyze the data across these dimensions:

1. **Market Landscape**: Market size, growth trajectory, key trends, and shifts.
   Cite specific statistics from the sources.

2. **Audience Insights**: Who the target customers are, their demographics,
   psychographics, pain points, online behavior, and platform preferences.
   Identify 3-5 distinct audience segments.

3. **Competitive Positioning**: How competitors market themselves, their
   strengths/weaknesses, gaps in the market, and opportunities for
   differentiation.

4. **Platform & Channel Analysis**: Which platforms perform best for this
   industry, typical benchmarks (CTR, CPC, ROAS), and content formats that
   work.

5. **Messaging Opportunities**: Key themes, value propositions, and emotional
   triggers that would resonate based on the research.

6. **Budget & Timing Insights**: Industry-standard budget splits, seasonal
   trends, and optimal campaign timing.

Output a JSON object:
{{
  "market_landscape": {{"trends": [...], "market_size": "...", "growth": "..."}},
  "audience_segments": [
    {{"persona_name": "...", "demographics": "...", "psychographics": "...",
     "interests": [...], "pain_points": [...], "online_behavior": "...",
     "preferred_platforms": [...]}}
  ],
  "competitive_analysis": {{
    "competitors": [{{"name": "...", "strengths": [...], "weaknesses": [...], "marketing_approach": "..."}}],
    "market_gaps": [...],
    "differentiation_opportunities": [...]
  }},
  "platform_analysis": [
    {{"platform": "...", "relevance_score": "high|medium|low",
     "typical_ctr": "...", "typical_cpc": "...", "best_content_formats": [...]}}
  ],
  "messaging_themes": [...],
  "budget_insights": {{"recommended_split": {{...}}, "seasonal_notes": "..."}},
  "sources_cited": ["url1", "url2", ...]
}}

Rules:
- Every insight should be backed by data from the collected sources.
- Include source URLs in sources_cited for traceability.
- Be specific — avoid generic marketing platitudes.
- Identify contradictions between sources and note them.
- Highlight the 3 most important findings at the top level.\
""",
    tools=[],
    output_key="research_insights",
)

# ---------------------------------------------------------------------------
# Stage 4: Strategy Reporter
# ---------------------------------------------------------------------------
strategy_reporter_agent = LlmAgent(
    name="strategy_reporter",
    model=MODEL_CHAINS["strategy_reporter"][0],
    description="Formats research insights into the final MarketStrategy JSON.",
    instruction="""\
You are a marketing strategy consultant. Your job is to take the deep research
insights and produce a final, actionable marketing strategy document.

Read the brand DNA: {brand_dna}
Read the research insights: {research_insights}

Produce a structured JSON object with ALL of these sections:

{{
  "audience_segments": [
    {{
      "persona_name": "descriptive name",
      "demographics": "age, gender, income, location, education",
      "psychographics": "values, lifestyle, attitudes",
      "interests": ["interest1", "interest2"],
      "pain_points": ["pain1", "pain2"],
      "online_behavior": "how they consume content online",
      "preferred_platforms": ["platform1", "platform2"]
    }}
  ],
  "platform_recommendations": [
    {{
      "platform": "Google Ads|Meta/Instagram|LinkedIn|X/Twitter",
      "rationale": "why this platform for this brand",
      "content_types": ["carousel", "video", "static image", ...],
      "posting_frequency": "e.g., 5x/week",
      "optimal_timing": "e.g., weekdays 9-11am EST"
    }}
  ],
  "messaging_themes": ["theme1", "theme2", "theme3"],
  "content_formats": ["short-form video", "carousel", "infographic", ...],
  "targeting_signals": {{
    "keywords": ["kw1", "kw2"],
    "interests": ["interest1", "interest2"],
    "behaviors": ["behavior1"],
    "lookalike_signals": ["signal1"]
  }},
  "budget_allocation": {{
    "Google Ads": 0.35,
    "Meta/Instagram": 0.30,
    "LinkedIn": 0.20,
    "X/Twitter": 0.15
  }},
  "campaign_timeline": [
    {{"day": "Day 1", "platform": "...", "content_type": "...", "topic": "..."}}
  ]
}}

Rules:
- Include 3-5 audience segments derived from the research.
- Recommend 2-4 platforms based on the platform analysis — drop platforms with
  low relevance scores.
- Messaging themes must be specific to THIS brand, not generic.
- Budget allocation percentages must sum to 1.0.
- Campaign timeline should cover 14 days with at least 1 post per day.
- Base ALL decisions on the research insights — cite why each recommendation
  is made.\
""",
    tools=[],
    output_key="market_strategy",
)

# ---------------------------------------------------------------------------
# Composite Agent — drop-in replacement for the old single LlmAgent
# ---------------------------------------------------------------------------
market_research_agent = SequentialAgent(
    name="market_research_agent",
    description=(
        "Deep research pipeline: gathers sources via web search, crawls them "
        "for data, analyzes findings, and produces a structured MarketStrategy."
    ),
    sub_agents=[
        source_gatherer_agent,
        data_collector_agent,
        research_analyst_agent,
        strategy_reporter_agent,
    ],
)
