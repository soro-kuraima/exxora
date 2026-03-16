"""Retry and model-fallback utilities for Gemini / Imagen / Veo API calls.

Every creative tool should use the helpers here instead of calling the
genai client directly.  The helpers cycle through the model chain defined
in ``config.MODEL_CHAINS``, retrying on 429 / RESOURCE_EXHAUSTED errors
with exponential back-off before moving to the next model.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from google import genai
from google.genai import types

from .config import (
    IMAGEN_MODELS,
    MODEL_CHAINS,
    FALLBACK_DELAY_SECONDS,
    MAX_RETRIES_PER_MODEL,
)

logger = logging.getLogger(__name__)

_client: genai.Client | None = None


def _get_client() -> genai.Client:
    """Return a lazily-initialised Gemini client."""
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def is_retriable_model_error(exc: Exception) -> bool:
    """Return True if *exc* should trigger a model fallback.

    Covers:
      - 429 RESOURCE_EXHAUSTED (rate limit)
      - 404 NOT_FOUND (model not available in project/region)
      - 503 UNAVAILABLE (transient service errors)
    """
    msg = str(exc)
    return any(code in msg for code in (
        "429", "RESOURCE_EXHAUSTED",
        "404", "NOT_FOUND",
        "503", "UNAVAILABLE",
    ))


# Keep backwards-compatible alias used by pipeline.py
is_rate_limit_error = is_retriable_model_error


# ── Image generation (Gemini interleaved + Imagen fallback) ───────────────

async def generate_image_content(
    prompt: str,
) -> tuple[list[str], list[tuple[bytes, str]], str]:
    """Generate text + image content, falling back through the ``image`` chain.

    Gemini image models return interleaved text + images.
    Imagen models return image-only (text list will be empty).

    Returns:
        ``(text_parts, [(image_bytes, mime_type), ...], model_used)``
    """
    models = MODEL_CHAINS.get("image", [])
    if not models:
        raise ValueError("No image model chain configured")

    last_err: Exception | None = None

    for model_idx, model in enumerate(models):
        for attempt in range(MAX_RETRIES_PER_MODEL):
            try:
                logger.info(
                    "Image gen with %s (model %d/%d, attempt %d/%d)",
                    model, model_idx + 1, len(models),
                    attempt + 1, MAX_RETRIES_PER_MODEL,
                )

                if model in IMAGEN_MODELS:
                    return await _imagen_generate(model, prompt)

                return await _gemini_image_generate(model, prompt)

            except Exception as exc:
                last_err = exc
                if is_retriable_model_error(exc):
                    if "404" in str(exc) or "NOT_FOUND" in str(exc):
                        logger.warning(
                            "Model %s not available (404), skipping to next",
                            model,
                        )
                        break  # no point retrying a 404
                    delay = min(
                        FALLBACK_DELAY_SECONDS * (2 ** attempt),
                        120,
                    )
                    logger.warning(
                        "Rate-limited on %s (attempt %d), waiting %ds",
                        model, attempt + 1, delay,
                    )
                    await asyncio.sleep(delay)
                else:
                    logger.warning(
                        "Unrecoverable error on %s: %s — skipping to next model",
                        model, str(exc)[:200],
                    )
                    break  # skip remaining retries for this model

    raise RuntimeError(
        f"All image models exhausted. Last error: {last_err}"
    )


async def _gemini_image_generate(
    model: str,
    prompt: str,
) -> tuple[list[str], list[tuple[bytes, str]], str]:
    """Call a Gemini model with ``response_modalities=["TEXT", "IMAGE"]``."""
    response = await _get_client().aio.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["TEXT", "IMAGE"],
        ),
    )

    texts: list[str] = []
    images: list[tuple[bytes, str]] = []

    for part in response.candidates[0].content.parts:
        if part.text:
            texts.append(part.text)
        elif part.inline_data:
            images.append((part.inline_data.data, part.inline_data.mime_type))

    if not images:
        raise RuntimeError(f"Model {model} returned no images")

    return texts, images, model


async def _imagen_generate(
    model: str,
    prompt: str,
) -> tuple[list[str], list[tuple[bytes, str]], str]:
    """Call an Imagen model via ``generate_images``."""
    response = await _get_client().aio.models.generate_images(
        model=model,
        prompt=prompt,
        config=types.GenerateImagesConfig(number_of_images=1),
    )

    images: list[tuple[bytes, str]] = []
    for img in response.generated_images:
        images.append((img.image.image_bytes, "image/png"))

    if not images:
        raise RuntimeError(f"Imagen model {model} returned no images")

    return [], images, model


# ── Video generation (Veo chain) ─────────────────────────────────────────

async def generate_video_with_fallback(
    prompt: str,
    aspect_ratio: str = "16:9",
    number_of_videos: int = 1,
    max_wait: int = 300,
) -> tuple[bytes, str]:
    """Generate a video, falling back through the ``video`` chain.

    Returns:
        ``(video_bytes, model_used)``
    """
    models = MODEL_CHAINS.get("video", [])
    if not models:
        raise ValueError("No video model chain configured")

    client = _get_client()
    last_err: Exception | None = None

    for model in models:
        try:
            logger.info("Video gen with %s", model)
            operation = client.models.generate_videos(
                model=model,
                prompt=prompt,
                config=types.GenerateVideosConfig(
                    aspect_ratio=aspect_ratio,
                    number_of_videos=number_of_videos,
                ),
            )

            elapsed = 0
            while not operation.done and elapsed < max_wait:
                await asyncio.sleep(10)
                elapsed += 10
                operation = client.operations.get(operation=operation)

            if (
                operation.done
                and operation.result
                and operation.result.generated_videos
            ):
                video = operation.result.generated_videos[0]
                return video.video.video_bytes, model

            logger.warning("Video model %s produced no output, trying next", model)

        except Exception as exc:
            last_err = exc
            if is_retriable_model_error(exc):
                logger.warning("Retriable error on video model %s: %s", model, str(exc)[:100])
                if "404" not in str(exc):
                    await asyncio.sleep(FALLBACK_DELAY_SECONDS)
            else:
                logger.warning("Error on video model %s: %s", model, str(exc)[:200])

    raise RuntimeError(
        f"All video models exhausted. Last error: {last_err}"
    )
