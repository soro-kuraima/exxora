"""End-to-end test for the 3-agent pipeline: Brand DNA → Market Research → Campaign Kit.

Runs the first 3 agents of the Exxora pipeline using InMemoryRunner
and validates that all output keys are populated with expected content.
"""

from __future__ import annotations

import asyncio
import json
import logging
import sys

from google.adk.agents import SequentialAgent
from google.adk.runners import InMemoryRunner
from google.genai import types

from exxora_agents.brand_dna.agent import brand_dna_agent
from exxora_agents.campaign_kit.agent import campaign_kit_agent
from exxora_agents.market_research.agent import market_research_agent

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger("test_pipeline")

# 3-agent pipeline for testing (skip launch + monitor)
test_pipeline = SequentialAgent(
    name="test_pipeline",
    description="3-agent test pipeline: Brand DNA → Market Research → Campaign Kit",
    sub_agents=[brand_dna_agent, market_research_agent, campaign_kit_agent],
)

TEST_URL = "https://stripe.com"


async def run_test() -> bool:
    """Run the 3-agent pipeline and validate outputs."""
    runner = InMemoryRunner(agent=test_pipeline, app_name="exxora_test")

    user_id = "test_user"
    session_id = "test_session"

    # Create session with initial state before running
    session = await runner.session_service.create_session(
        app_name="exxora_test",
        user_id=user_id,
        session_id=session_id,
        state={"input_urls": TEST_URL},
    )

    message = types.Content(
        role="user",
        parts=[types.Part(text=f"Create a complete marketing campaign for this website: {TEST_URL}")],
    )

    logger.info("Starting 3-agent pipeline test with URL: %s", TEST_URL)

    final_state: dict = {}
    event_count = 0

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=message,
    ):
        event_count += 1
        author = getattr(event, "author", "unknown")
        is_final = event.is_final_response()

        # Log tool calls
        fn_calls = event.get_function_calls()
        if fn_calls:
            for fc in fn_calls:
                logger.info("  [%s] tool call: %s", author, fc.name)

        # Log text responses (truncated)
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    preview = part.text[:150].replace("\n", " ")
                    logger.info("  [%s] text: %s...", author, preview)

        if is_final:
            logger.info("  [%s] FINAL response", author)

        # Capture state updates
        if hasattr(event, "actions") and event.actions:
            if hasattr(event.actions, "state_delta") and event.actions.state_delta:
                final_state.update(event.actions.state_delta)

    logger.info("Pipeline completed. Total events: %d", event_count)
    logger.info("State keys: %s", list(final_state.keys()))

    # Validation
    passed = True

    # Check brand_dna
    if "brand_dna" in final_state:
        logger.info("✓ brand_dna output present")
        bd = final_state["brand_dna"]
        logger.info("  brand_dna preview: %s", str(bd)[:200])
    else:
        logger.error("✗ brand_dna output MISSING")
        passed = False

    # Check market_strategy
    if "market_strategy" in final_state:
        logger.info("✓ market_strategy output present")
        ms = final_state["market_strategy"]
        logger.info("  market_strategy preview: %s", str(ms)[:200])
    else:
        logger.error("✗ market_strategy output MISSING")
        passed = False

    # Check campaign_kit
    if "campaign_kit" in final_state:
        logger.info("✓ campaign_kit output present")
        ck = final_state["campaign_kit"]
        logger.info("  campaign_kit preview: %s", str(ck)[:300])
    else:
        logger.error("✗ campaign_kit output MISSING")
        passed = False

    if passed:
        logger.info("ALL CHECKS PASSED — 3-agent pipeline working end-to-end")
    else:
        logger.error("SOME CHECKS FAILED")

    return passed


if __name__ == "__main__":
    success = asyncio.run(run_test())
    sys.exit(0 if success else 1)
