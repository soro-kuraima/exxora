"""Campaign Monitor Agent — tracks performance and generates insights."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from ..shared.config import REASONING_MODEL
from .tools import fetch_campaign_metrics, generate_performance_report

campaign_monitor_agent = LlmAgent(
    name="campaign_monitor_agent",
    model=REASONING_MODEL,
    description="Monitors campaign performance, tracks KPIs, and generates optimization insights.",
    instruction="""You are a performance marketing analyst.

Using the launch results: {launch_results}
And the original strategy: {market_strategy}

For each launched campaign:
1. Use fetch_campaign_metrics to get performance data for each platform
2. Analyze the metrics for patterns, anomalies, and opportunities
3. Use generate_performance_report to create the final report

Your analysis should include:
- Key KPIs: impressions, clicks, CTR, conversions, spend, ROAS, engagement rate
- Performance comparison across platforms
- What's working well and what needs improvement
- Specific optimization recommendations (budget shifts, audience refinement, creative changes)
- A/B testing suggestions for the next campaign iteration

Output a structured JSON with:
- campaign_metrics: dict mapping platform to their KPI values
- insights: list of specific, actionable insights
- recommendations: list of optimization recommendations""",
    tools=[fetch_campaign_metrics, generate_performance_report],
    output_key="performance_report",
)
