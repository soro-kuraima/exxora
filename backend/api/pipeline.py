"""Background pipeline runner with per-agent model fallback and retry.

Instead of running the whole pipeline through a single SequentialAgent,
we run each agent individually with its own InMemoryRunner.  This gives us:

  - Per-agent retry with model fallback on 429 / RESOURCE_EXHAUSTED
  - No wasted work: completed stages are never re-run
  - Inter-stage delays to spread rate-limit pressure across models
  - Full progress tracking per sub-agent (including market_research stages)
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from google.adk.runners import InMemoryRunner
from google.genai import types

from exxora_agents.brand_dna.agent import brand_dna_agent
from exxora_agents.market_research.agent import (
    data_collector_agent,
    research_analyst_agent,
    source_gatherer_agent,
    strategy_reporter_agent,
)
from exxora_agents.campaign_kit.agent import campaign_kit_agent
from exxora_agents.campaign_launch.agent import campaign_launch_agent
from exxora_agents.campaign_monitor.agent import campaign_monitor_agent
from exxora_agents.shared.config import (
    FALLBACK_DELAY_SECONDS,
    INTER_STAGE_DELAY_SECONDS,
    MAX_RETRIES_PER_MODEL,
    MODEL_CHAINS,
)
from exxora_agents.shared.model_fallback import is_rate_limit_error

from . import firestore

logger = logging.getLogger(__name__)

# ── Pipeline definition ──────────────────────────────────────────────────
# Flat list of every agent in execution order.
# ``stage_idx`` groups sub-agents into the 5 top-level stages the frontend
# knows about (0-4).  ``output_key`` is the session-state key the agent
# writes its result to.

PIPELINE_STAGES: list[dict[str, Any]] = [
    {"agent": brand_dna_agent, "output_key": "brand_dna",
     "stage_name": "brand_dna", "stage_idx": 0},
    {"agent": source_gatherer_agent, "output_key": "research_sources",
     "stage_name": "market_research", "stage_idx": 1},
    {"agent": data_collector_agent, "output_key": "research_data",
     "stage_name": "market_research", "stage_idx": 1},
    {"agent": research_analyst_agent, "output_key": "research_insights",
     "stage_name": "market_research", "stage_idx": 1},
    {"agent": strategy_reporter_agent, "output_key": "market_strategy",
     "stage_name": "market_research", "stage_idx": 1},
    {"agent": campaign_kit_agent, "output_key": "campaign_kit",
     "stage_name": "campaign_kit", "stage_idx": 2},
    {"agent": campaign_launch_agent, "output_key": "launch_results",
     "stage_name": "campaign_launch", "stage_idx": 3},
    {"agent": campaign_monitor_agent, "output_key": "performance_report",
     "stage_name": "campaign_monitor", "stage_idx": 4},
]

STAGE_NAMES = [
    "brand_dna",
    "market_research",
    "campaign_kit",
    "campaign_launch",
    "campaign_monitor",
]

# Output keys that each *top-level* stage produces (for Firestore)
STAGE_OUTPUT_KEYS: dict[int, str] = {
    0: "brand_dna",
    1: "market_strategy",
    2: "campaign_kit",
    3: "launch_results",
    4: "performance_report",
}

# ── SSE progress broadcasting ────────────────────────────────────────────

_progress_queues: dict[str, list[asyncio.Queue[dict[str, Any] | None]]] = {}


def subscribe(project_id: str) -> asyncio.Queue[dict[str, Any] | None]:
    q: asyncio.Queue[dict[str, Any] | None] = asyncio.Queue()
    _progress_queues.setdefault(project_id, []).append(q)
    return q


def unsubscribe(project_id: str, q: asyncio.Queue[dict[str, Any] | None]) -> None:
    queues = _progress_queues.get(project_id, [])
    if q in queues:
        queues.remove(q)
    if not queues:
        _progress_queues.pop(project_id, None)


def _broadcast(project_id: str, event: dict[str, Any] | None) -> None:
    for q in _progress_queues.get(project_id, []):
        q.put_nowait(event)


def _make_progress_event(
    agent: str,
    status: str,
    progress: int,
    step: str | None = None,
) -> dict[str, Any]:
    return {"agent": agent, "status": status, "progress": progress, "step": step}


# ── Pipeline runner ──────────────────────────────────────────────────────

async def run_pipeline(
    project_id: str,
    website_url: str,
    product_urls: list[str],
) -> None:
    """Run the full 5-agent pipeline in the background.

    Each agent is executed in its own ``InMemoryRunner``.  On a 429 error
    the agent's model is swapped to the next in its fallback chain and the
    agent is retried — without losing progress from earlier stages.
    """
    user_id = f"user_{project_id}"

    # Prepare initial state
    input_urls = website_url
    if product_urls:
        input_urls += "\n" + "\n".join(product_urls)

    await firestore.update_project(project_id, {"status": "running"})

    # Broadcast all stages as pending
    for name in STAGE_NAMES:
        _broadcast(project_id, _make_progress_event(name, "pending", 0))

    accumulated_state: dict[str, Any] = {"input_urls": input_urls, "project_id": project_id}
    completed_stage_indices: set[int] = set()
    last_stage_idx: int | None = None

    try:
        for pos, stage_def in enumerate(PIPELINE_STAGES):
            agent = stage_def["agent"]
            output_key = stage_def["output_key"]
            stage_name = stage_def["stage_name"]
            stage_idx = stage_def["stage_idx"]

            models = MODEL_CHAINS.get(agent.name, [agent.model])
            original_model = agent.model

            # ── Broadcast stage transition ────────────────────────────
            if stage_idx != last_stage_idx:
                # Mark the *previous* top-level stage as complete
                if last_stage_idx is not None and last_stage_idx not in completed_stage_indices:
                    completed_stage_indices.add(last_stage_idx)
                    prev_name = STAGE_NAMES[last_stage_idx]
                    pct = ((last_stage_idx + 1) * 100) // 5
                    _broadcast(project_id, _make_progress_event(prev_name, "complete", pct))

                    top_key = STAGE_OUTPUT_KEYS.get(last_stage_idx)
                    if top_key and top_key in accumulated_state:
                        await firestore.update_project(project_id, {
                            top_key: accumulated_state[top_key],
                            "progress": pct,
                        })

                # Start new top-level stage
                _broadcast(
                    project_id,
                    _make_progress_event(stage_name, "running", (stage_idx * 100) // 5),
                )
                await firestore.update_project(project_id, {"current_agent": stage_name})
                last_stage_idx = stage_idx

            # ── Run agent with model fallback ─────────────────────────
            success = False

            for model_idx, model in enumerate(models):
                if success:
                    break

                for attempt in range(MAX_RETRIES_PER_MODEL):
                    agent.model = model
                    session_id = (
                        f"s_{project_id}_{agent.name}_{model_idx}_{attempt}"
                    )

                    runner = InMemoryRunner(agent=agent, app_name="exxora")
                    await runner.session_service.create_session(
                        app_name="exxora",
                        user_id=user_id,
                        session_id=session_id,
                        state=dict(accumulated_state),
                    )

                    message = types.Content(
                        role="user",
                        parts=[types.Part(
                            text=f"Create a complete marketing campaign for: {website_url}",
                        )],
                    )

                    try:
                        logger.info(
                            "Running %s with model %s (model %d/%d, attempt %d/%d)",
                            agent.name, model,
                            model_idx + 1, len(models),
                            attempt + 1, MAX_RETRIES_PER_MODEL,
                        )

                        state_delta: dict[str, Any] = {}

                        async for event in runner.run_async(
                            user_id=user_id,
                            session_id=session_id,
                            new_message=message,
                        ):
                            # Track tool calls as step updates
                            fn_calls = event.get_function_calls()
                            if fn_calls:
                                for fc in fn_calls:
                                    _broadcast(
                                        project_id,
                                        _make_progress_event(
                                            stage_name, "running",
                                            (stage_idx * 100) // 5,
                                            step=fc.name,
                                        ),
                                    )

                            # Capture state deltas
                            if hasattr(event, "actions") and event.actions:
                                sd = getattr(event.actions, "state_delta", None)
                                if sd:
                                    state_delta.update(sd)

                        # Merge deltas into accumulated state
                        accumulated_state.update(state_delta)

                        # Double-check: also pull output_key from session state
                        session = await runner.session_service.get_session(
                            app_name="exxora",
                            user_id=user_id,
                            session_id=session_id,
                        )
                        if session and output_key in (session.state or {}):
                            accumulated_state[output_key] = session.state[output_key]

                        success = True
                        logger.info(
                            "Agent %s completed with model %s",
                            agent.name, model,
                        )
                        break  # break out of attempt loop

                    except Exception as exc:
                        if is_rate_limit_error(exc):
                            exc_str = str(exc)
                            if "404" in exc_str or "NOT_FOUND" in exc_str:
                                logger.warning(
                                    "Model %s not available for %s, skipping",
                                    model, agent.name,
                                )
                                break  # skip to next model
                            delay = FALLBACK_DELAY_SECONDS * (attempt + 1)
                            logger.warning(
                                "Rate-limited on %s/%s (attempt %d/%d), "
                                "waiting %ds",
                                agent.name, model,
                                attempt + 1, MAX_RETRIES_PER_MODEL,
                                delay,
                            )
                            await asyncio.sleep(delay)
                            continue  # retry same model
                        raise

            # Restore original model so the module-level object isn't mutated
            agent.model = original_model

            if not success:
                raise RuntimeError(
                    f"All models exhausted for agent {agent.name}"
                )

            # Persist output to Firestore immediately so it's not lost
            # if a later stage fails.
            top_key = STAGE_OUTPUT_KEYS.get(stage_idx)
            if top_key and top_key in accumulated_state:
                await firestore.update_project(project_id, {
                    top_key: accumulated_state[top_key],
                })

            # Inter-stage delay
            await asyncio.sleep(INTER_STAGE_DELAY_SECONDS)

        # ── Mark final stage complete ─────────────────────────────────
        if last_stage_idx is not None and last_stage_idx not in completed_stage_indices:
            completed_stage_indices.add(last_stage_idx)
            final_name = STAGE_NAMES[last_stage_idx]
            _broadcast(project_id, _make_progress_event(final_name, "complete", 100))

            top_key = STAGE_OUTPUT_KEYS.get(last_stage_idx)
            if top_key and top_key in accumulated_state:
                await firestore.update_project(project_id, {
                    top_key: accumulated_state[top_key],
                })

        await firestore.update_project(project_id, {
            "status": "completed",
            "progress": 100,
            "current_agent": None,
        })
        _broadcast(project_id, _make_progress_event("pipeline", "complete", 100))

    except Exception:
        logger.exception("Pipeline failed for project %s", project_id)
        error_stage = "unknown"
        for sd in PIPELINE_STAGES:
            if sd["stage_idx"] not in completed_stage_indices:
                error_stage = sd["stage_name"]
                break
        await firestore.update_project(project_id, {
            "status": "error",
            "error": f"Pipeline failed at stage: {error_stage}",
        })
        _broadcast(project_id, _make_progress_event(error_stage, "error", 0))

    finally:
        _broadcast(project_id, None)


# ── Stage-level retry ────────────────────────────────────────────────────

# Maps top-level stage names to the keys needed as input state.
# Everything produced by *earlier* stages must be present.
_STAGE_PREREQ_KEYS: dict[str, list[str]] = {
    "brand_dna": ["input_urls"],
    "market_research": ["input_urls", "brand_dna"],
    "campaign_kit": ["input_urls", "brand_dna", "market_strategy"],
    "campaign_launch": ["input_urls", "brand_dna", "market_strategy", "campaign_kit"],
    "campaign_monitor": [
        "input_urls", "brand_dna", "market_strategy",
        "campaign_kit", "launch_results",
    ],
}


async def run_pipeline_from_stage(
    project_id: str,
    from_stage: str,
    website_url: str,
) -> None:
    """Re-run the pipeline starting at *from_stage*, reusing earlier outputs.

    Loads prerequisite stage outputs from Firestore so only the requested
    stage (and everything after it) is re-executed.
    """
    if from_stage not in STAGE_NAMES:
        raise ValueError(
            f"Unknown stage '{from_stage}'. "
            f"Valid stages: {', '.join(STAGE_NAMES)}"
        )

    from_idx = STAGE_NAMES.index(from_stage)

    # Load the project doc and build accumulated_state from prior outputs
    doc = await firestore.get_project(project_id)
    if doc is None:
        raise ValueError(f"Project {project_id} not found")

    accumulated_state: dict[str, Any] = {}

    # Always need input_urls
    accumulated_state["input_urls"] = website_url
    if doc.get("product_urls"):
        accumulated_state["input_urls"] += "\n" + "\n".join(doc["product_urls"])

    # Load outputs from all stages *before* from_stage
    for prereq_key in _STAGE_PREREQ_KEYS.get(from_stage, []):
        if prereq_key == "input_urls":
            continue
        val = doc.get(prereq_key)
        if val is None:
            raise ValueError(
                f"Cannot retry from '{from_stage}': prerequisite "
                f"'{prereq_key}' is missing. Run earlier stages first."
            )
        if isinstance(val, str):
            try:
                val = json.loads(val)
            except json.JSONDecodeError:
                pass
        accumulated_state[prereq_key] = val

    user_id = f"user_{project_id}"

    await firestore.update_project(project_id, {
        "status": "running",
        "error": None,
    })

    # Broadcast stages: prior ones as complete, from_stage onward as pending
    for idx, name in enumerate(STAGE_NAMES):
        if idx < from_idx:
            pct = ((idx + 1) * 100) // 5
            _broadcast(project_id, _make_progress_event(name, "complete", pct))
        else:
            _broadcast(project_id, _make_progress_event(name, "pending", 0))

    # Filter pipeline to only stages >= from_idx
    stages_to_run = [s for s in PIPELINE_STAGES if s["stage_idx"] >= from_idx]

    completed_stage_indices: set[int] = set(range(from_idx))
    last_stage_idx: int | None = from_idx - 1 if from_idx > 0 else None

    try:
        for pos, stage_def in enumerate(stages_to_run):
            agent = stage_def["agent"]
            output_key = stage_def["output_key"]
            stage_name = stage_def["stage_name"]
            stage_idx = stage_def["stage_idx"]

            models = MODEL_CHAINS.get(agent.name, [agent.model])
            original_model = agent.model

            if stage_idx != last_stage_idx:
                if last_stage_idx is not None and last_stage_idx not in completed_stage_indices:
                    completed_stage_indices.add(last_stage_idx)
                    prev_name = STAGE_NAMES[last_stage_idx]
                    pct = ((last_stage_idx + 1) * 100) // 5
                    _broadcast(project_id, _make_progress_event(prev_name, "complete", pct))
                    top_key = STAGE_OUTPUT_KEYS.get(last_stage_idx)
                    if top_key and top_key in accumulated_state:
                        await firestore.update_project(project_id, {
                            top_key: accumulated_state[top_key],
                            "progress": pct,
                        })

                _broadcast(
                    project_id,
                    _make_progress_event(stage_name, "running", (stage_idx * 100) // 5),
                )
                await firestore.update_project(project_id, {"current_agent": stage_name})
                last_stage_idx = stage_idx

            # Same retry logic as run_pipeline
            success = False
            for model_idx, model in enumerate(models):
                if success:
                    break
                for attempt in range(MAX_RETRIES_PER_MODEL):
                    agent.model = model
                    session_id = f"r_{project_id}_{agent.name}_{model_idx}_{attempt}"
                    runner = InMemoryRunner(agent=agent, app_name="exxora")
                    await runner.session_service.create_session(
                        app_name="exxora",
                        user_id=user_id,
                        session_id=session_id,
                        state=dict(accumulated_state),
                    )
                    message = types.Content(
                        role="user",
                        parts=[types.Part(
                            text=f"Create a complete marketing campaign for: {website_url}",
                        )],
                    )
                    try:
                        logger.info(
                            "[retry] Running %s with %s (model %d/%d, attempt %d/%d)",
                            agent.name, model,
                            model_idx + 1, len(models),
                            attempt + 1, MAX_RETRIES_PER_MODEL,
                        )
                        state_delta: dict[str, Any] = {}
                        async for event in runner.run_async(
                            user_id=user_id,
                            session_id=session_id,
                            new_message=message,
                        ):
                            fn_calls = event.get_function_calls()
                            if fn_calls:
                                for fc in fn_calls:
                                    _broadcast(project_id, _make_progress_event(
                                        stage_name, "running",
                                        (stage_idx * 100) // 5, step=fc.name,
                                    ))
                            if hasattr(event, "actions") and event.actions:
                                sd = getattr(event.actions, "state_delta", None)
                                if sd:
                                    state_delta.update(sd)

                        accumulated_state.update(state_delta)
                        session = await runner.session_service.get_session(
                            app_name="exxora", user_id=user_id, session_id=session_id,
                        )
                        if session and output_key in (session.state or {}):
                            accumulated_state[output_key] = session.state[output_key]
                        success = True
                        break
                    except Exception as exc:
                        if is_rate_limit_error(exc):
                            exc_str = str(exc)
                            if "404" in exc_str or "NOT_FOUND" in exc_str:
                                break
                            delay = FALLBACK_DELAY_SECONDS * (attempt + 1)
                            logger.warning(
                                "[retry] Rate-limited %s/%s, waiting %ds",
                                agent.name, model, delay,
                            )
                            await asyncio.sleep(delay)
                            continue
                        raise

            agent.model = original_model
            if not success:
                raise RuntimeError(f"All models exhausted for agent {agent.name}")

            # Persist output to Firestore immediately
            top_key = STAGE_OUTPUT_KEYS.get(stage_idx)
            if top_key and top_key in accumulated_state:
                await firestore.update_project(project_id, {
                    top_key: accumulated_state[top_key],
                })

            await asyncio.sleep(INTER_STAGE_DELAY_SECONDS)

        # Final stage complete
        if last_stage_idx is not None and last_stage_idx not in completed_stage_indices:
            completed_stage_indices.add(last_stage_idx)
            _broadcast(project_id, _make_progress_event(
                STAGE_NAMES[last_stage_idx], "complete", 100,
            ))
            top_key = STAGE_OUTPUT_KEYS.get(last_stage_idx)
            if top_key and top_key in accumulated_state:
                await firestore.update_project(project_id, {
                    top_key: accumulated_state[top_key],
                })

        await firestore.update_project(project_id, {
            "status": "completed",
            "progress": 100,
            "current_agent": None,
        })
        _broadcast(project_id, _make_progress_event("pipeline", "complete", 100))

    except Exception:
        logger.exception("[retry] Pipeline failed for project %s from stage %s", project_id, from_stage)
        error_stage = from_stage
        for sd in stages_to_run:
            if sd["stage_idx"] not in completed_stage_indices:
                error_stage = sd["stage_name"]
                break
        await firestore.update_project(project_id, {
            "status": "error",
            "error": f"Pipeline failed at stage: {error_stage}",
        })
        _broadcast(project_id, _make_progress_event(error_stage, "error", 0))

    finally:
        _broadcast(project_id, None)
