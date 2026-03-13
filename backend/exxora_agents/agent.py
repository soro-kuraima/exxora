"""Root agent definition for the Exxora marketing pipeline.

The pipeline runs sequentially:
  Brand DNA → Market Research → Campaign Kit → Campaign Launch → Campaign Monitor

Each agent reads from previous agents' output_key via {placeholder} syntax
in their instructions and writes to their own output_key in session state.
"""

from __future__ import annotations

from google.adk.agents import SequentialAgent

from .brand_dna.agent import brand_dna_agent
from .market_research.agent import market_research_agent
from .campaign_kit.agent import campaign_kit_agent
from .campaign_launch.agent import campaign_launch_agent
from .campaign_monitor.agent import campaign_monitor_agent

root_agent = SequentialAgent(
    name="exxora_pipeline",
    description=(
        "End-to-end performance marketing pipeline that analyzes brands, "
        "researches markets, generates creative campaign kits, launches "
        "campaigns, and monitors performance."
    ),
    sub_agents=[
        brand_dna_agent,
        market_research_agent,
        campaign_kit_agent,
        campaign_launch_agent,
        campaign_monitor_agent,
    ],
)
