"""Campaign Launch Agent — launches campaigns on advertising platforms."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from ..shared.config import REASONING_MODEL
from .tools import launch_google_ads, launch_linkedin_ads, launch_meta_ads, launch_x_ads

campaign_launch_agent = LlmAgent(
    name="campaign_launch_agent",
    model=REASONING_MODEL,
    description="Launches marketing campaigns on advertising platforms based on the campaign kit and strategy.",
    instruction="""You are a media buyer and campaign operations specialist.

Using the campaign kit: {campaign_kit}
And the marketing strategy: {market_strategy}

Launch campaigns on the appropriate platforms:
1. Select the right assets for each platform based on the strategy
2. Configure targeting based on the audience segments and signals
3. Set budgets according to the allocation plan
4. Launch campaigns using the available tools

For each platform recommended in the strategy, use the corresponding launch tool:
- launch_google_ads for Google search/display campaigns
- launch_meta_ads for Facebook/Instagram campaigns
- launch_linkedin_ads for LinkedIn campaigns
- launch_x_ads for X/Twitter campaigns

Report the status of each campaign launch.

Note: Campaigns run in simulation mode for demo purposes. Execute the full
workflow and report results as if launching live campaigns.

Output a structured JSON with campaigns array containing each platform's
launch status, campaign_id, targeting config, and budget.""",
    tools=[launch_google_ads, launch_meta_ads, launch_linkedin_ads, launch_x_ads],
    output_key="launch_results",
)
