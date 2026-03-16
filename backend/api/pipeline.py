"""Background pipeline runner that executes the ADK agent pipeline and tracks progress."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from google.adk.runners import InMemoryRunner
from google.genai import types

from exxora_agents.agent import root_agent

from . import firestore

logger = logging.getLogger(__name__)

# Agent ordering — maps agent names to pipeline stage index (0-based)
AGENT_STAGES: dict[str, int] = {
    "brand_dna_agent": 0,
    "source_gatherer": 1,
    "data_collector": 1,
    "research_analyst": 1,
    "strategy_reporter": 1,
    "campaign_kit_agent": 2,
    "campaign_launch_agent": 3,
    "campaign_monitor_agent": 4,
}

STAGE_NAMES = [
    "brand_dna",
    "market_research",
    "campaign_kit",
    "campaign_launch",
    "campaign_monitor",
]

# Output keys that each top-level stage produces
STAGE_OUTPUT_KEYS: dict[int, str] = {
    0: "brand_dna",
    1: "market_strategy",
    2: "campaign_kit",
    3: "launch_results",
    4: "performance_report",
}

# In-memory progress store keyed by project_id.
# Each entry is a list of SSE event dicts that subscribers can read.
_progress_queues: dict[str, list[asyncio.Queue[dict[str, Any] | None]]] = {}


def subscribe(project_id: str) -> asyncio.Queue[dict[str, Any] | None]:
    """Subscribe to progress events for a project. Returns a Queue."""
    q: asyncio.Queue[dict[str, Any] | None] = asyncio.Queue()
    _progress_queues.setdefault(project_id, []).append(q)
    return q


def unsubscribe(project_id: str, q: asyncio.Queue[dict[str, Any] | None]) -> None:
    """Remove a subscriber queue."""
    queues = _progress_queues.get(project_id, [])
    if q in queues:
        queues.remove(q)
    if not queues:
        _progress_queues.pop(project_id, None)


def _broadcast(project_id: str, event: dict[str, Any] | None) -> None:
    """Push an event to all subscribers of a project."""
    for q in _progress_queues.get(project_id, []):
        q.put_nowait(event)


def _make_progress_event(
    agent: str,
    status: str,
    progress: int,
    step: str | None = None,
) -> dict[str, Any]:
    return {
        "agent": agent,
        "status": status,
        "progress": progress,
        "step": step,
    }


async def run_pipeline(project_id: str, website_url: str, product_urls: list[str]) -> None:
    """Run the full 5-agent pipeline in the background.

    Updates Firestore and broadcasts SSE events as each agent progresses.
    """
    runner = InMemoryRunner(agent=root_agent, app_name="exxora")

    user_id = f"user_{project_id}"
    session_id = f"session_{project_id}"

    # Prepare initial state
    input_urls = website_url
    if product_urls:
        input_urls += "\n" + "\n".join(product_urls)

    await runner.session_service.create_session(
        app_name="exxora",
        user_id=user_id,
        session_id=session_id,
        state={"input_urls": input_urls},
    )

    await firestore.update_project(project_id, {
        "status": "running",
        "adk_session_id": session_id,
    })

    message = types.Content(
        role="user",
        parts=[types.Part(text=f"Create a complete marketing campaign for: {website_url}")],
    )

    # Broadcast initial state — all stages pending
    for stage_name in STAGE_NAMES:
        _broadcast(project_id, _make_progress_event(stage_name, "pending", 0))

    completed_stages: set[int] = set()
    current_stage: int | None = None
    accumulated_state: dict[str, Any] = {}

    try:
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=message,
        ):
            author = getattr(event, "author", "")
            stage_idx = AGENT_STAGES.get(author)

            if stage_idx is not None and stage_idx != current_stage:
                # Mark previous stage complete
                if current_stage is not None and current_stage not in completed_stages:
                    completed_stages.add(current_stage)
                    stage_name = STAGE_NAMES[current_stage]
                    pct = ((current_stage + 1) * 100) // 5
                    _broadcast(project_id, _make_progress_event(stage_name, "complete", pct))

                    # Persist stage output to Firestore
                    output_key = STAGE_OUTPUT_KEYS.get(current_stage)
                    if output_key and output_key in accumulated_state:
                        await firestore.update_project(project_id, {
                            output_key: accumulated_state[output_key],
                            "progress": pct,
                        })

                current_stage = stage_idx
                stage_name = STAGE_NAMES[stage_idx]
                _broadcast(project_id, _make_progress_event(stage_name, "running", (stage_idx * 100) // 5))
                await firestore.update_project(project_id, {
                    "current_agent": stage_name,
                })

            # Track tool calls as step updates
            fn_calls = event.get_function_calls()
            if fn_calls and current_stage is not None:
                for fc in fn_calls:
                    _broadcast(
                        project_id,
                        _make_progress_event(
                            STAGE_NAMES[current_stage],
                            "running",
                            (current_stage * 100) // 5,
                            step=fc.name,
                        ),
                    )

            # Capture state deltas
            if hasattr(event, "actions") and event.actions:
                if hasattr(event.actions, "state_delta") and event.actions.state_delta:
                    accumulated_state.update(event.actions.state_delta)

        # Mark final stage complete
        if current_stage is not None and current_stage not in completed_stages:
            completed_stages.add(current_stage)
            stage_name = STAGE_NAMES[current_stage]
            _broadcast(project_id, _make_progress_event(stage_name, "complete", 100))
            output_key = STAGE_OUTPUT_KEYS.get(current_stage)
            if output_key and output_key in accumulated_state:
                await firestore.update_project(project_id, {output_key: accumulated_state[output_key]})

        # Pipeline finished
        await firestore.update_project(project_id, {
            "status": "completed",
            "progress": 100,
            "current_agent": None,
        })
        _broadcast(project_id, _make_progress_event("pipeline", "complete", 100))

    except Exception:
        logger.exception("Pipeline failed for project %s", project_id)
        error_stage = STAGE_NAMES[current_stage] if current_stage is not None else "unknown"
        await firestore.update_project(project_id, {
            "status": "error",
            "error": f"Pipeline failed at stage: {error_stage}",
        })
        _broadcast(project_id, _make_progress_event(error_stage, "error", 0))

    finally:
        # Signal end-of-stream to all subscribers
        _broadcast(project_id, None)
