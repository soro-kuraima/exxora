"""Creative generation tools using Gemini's interleaved multimodal output.

These tools are the core of the Creative Storyteller hackathon submission.
They use response_modalities=["TEXT", "IMAGE"] to generate text and images
in a single call, producing rich mixed-media content.
"""

from __future__ import annotations

import asyncio
import logging

from google import genai
from google.adk.tools import ToolContext
from google.genai import types

from ..shared.config import IMAGE_MODEL, VIDEO_MODEL

logger = logging.getLogger(__name__)

_client: genai.Client | None = None

MAX_RETRIES = 4
BASE_DELAY = 15  # seconds — image model has strict rate limits


def _get_client() -> genai.Client:
    """Return a lazily-initialized Gemini client."""
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


async def _generate_with_retry(
    prompt: str,
    model: str = IMAGE_MODEL,
    modalities: list[str] | None = None,
) -> types.GenerateContentResponse:
    """Call Gemini with exponential backoff on rate-limit errors."""
    if modalities is None:
        modalities = ["TEXT", "IMAGE"]

    for attempt in range(MAX_RETRIES):
        try:
            response = await _get_client().aio.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_modalities=modalities,
                ),
            )
            return response
        except Exception as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                delay = BASE_DELAY * (2 ** attempt)
                logger.warning(
                    "Rate limited (attempt %d/%d), retrying in %ds",
                    attempt + 1, MAX_RETRIES, delay,
                )
                await asyncio.sleep(delay)
            else:
                raise
    raise RuntimeError(f"Failed after {MAX_RETRIES} retries due to rate limiting")


async def generate_social_post_with_image(
    tool_context: ToolContext,
    platform: str,
    post_theme: str,
    brand_name: str,
    brand_colors: str,
    tone: str,
) -> dict:
    """Generate a social media post with an AI-generated image using Gemini interleaved output.

    Args:
        tool_context: ADK tool context for saving artifacts.
        platform: Target platform (instagram, linkedin, x, facebook).
        post_theme: The theme/topic for the post.
        brand_name: The brand name.
        brand_colors: Brand color palette description.
        tone: Brand tone of voice.

    Returns:
        Generated post copy, hashtags, and artifact reference for the image.
    """
    prompt = (
        f"Create a {platform} post for {brand_name}.\n"
        f"Theme: {post_theme}\n"
        f"Tone: {tone}\n"
        f"Brand colors: {brand_colors}\n\n"
        f"Generate BOTH:\n"
        f"1. The post caption with relevant hashtags and a clear call-to-action\n"
        f"2. A visually striking image that matches this post and the brand identity\n\n"
        f"The image should be suitable for {platform} and reflect the brand's visual style."
    )

    try:
        response = await _generate_with_retry(prompt)
    except Exception as e:
        logger.exception("Social post generation failed for %s/%s", platform, post_theme)
        return {
            "status": "error",
            "platform": platform,
            "message": str(e),
            "theme": post_theme,
        }

    text_parts = []
    artifact_key = f"post_{platform}_{post_theme[:20].replace(' ', '_').lower()}.png"
    image_saved = False

    for part in response.candidates[0].content.parts:
        if part.text:
            text_parts.append(part.text)
        elif part.inline_data:
            await tool_context.save_artifact(
                filename=artifact_key,
                artifact=types.Part(
                    inline_data=types.Blob(
                        mime_type=part.inline_data.mime_type,
                        data=part.inline_data.data,
                    )
                ),
            )
            image_saved = True

    return {
        "status": "success",
        "platform": platform,
        "copy": "\n".join(text_parts),
        "image_artifact": artifact_key if image_saved else None,
        "theme": post_theme,
    }


async def generate_ad_creative(
    tool_context: ToolContext,
    ad_format: str,
    headline: str,
    body_text: str,
    brand_name: str,
    visual_description: str,
) -> dict:
    """Generate an ad creative with image using Gemini's native image generation.

    Args:
        tool_context: ADK tool context for saving artifacts.
        ad_format: Ad format (display_banner, social_ad, story_ad).
        headline: The ad headline.
        body_text: The ad body copy.
        brand_name: The brand name.
        visual_description: Description of desired visual style.

    Returns:
        Generated ad metadata with artifact reference.
    """
    prompt = (
        f"Create a {ad_format} advertisement image for {brand_name}.\n"
        f"Headline: {headline}\n"
        f"Body: {body_text}\n"
        f"Visual style: {visual_description}\n\n"
        f"Generate a professional, eye-catching ad creative image."
    )

    try:
        response = await _generate_with_retry(prompt)
    except Exception as e:
        logger.exception("Ad creative generation failed for %s/%s", ad_format, brand_name)
        return {
            "status": "error",
            "format": ad_format,
            "headline": headline,
            "body": body_text,
            "message": str(e),
        }

    artifact_key = f"ad_{ad_format}_{brand_name[:15].replace(' ', '_').lower()}.png"

    for part in response.candidates[0].content.parts:
        if part.inline_data:
            await tool_context.save_artifact(
                filename=artifact_key,
                artifact=types.Part(
                    inline_data=types.Blob(
                        mime_type=part.inline_data.mime_type,
                        data=part.inline_data.data,
                    )
                ),
            )

    return {
        "status": "success",
        "format": ad_format,
        "headline": headline,
        "body": body_text,
        "image_artifact": artifact_key,
    }


async def generate_video_ad(
    tool_context: ToolContext,
    brand_name: str,
    script: str,
    scene_description: str,
    duration: int = 6,
    aspect_ratio: str = "16:9",
) -> dict:
    """Generate a short video ad using Veo.

    Args:
        tool_context: ADK tool context for saving artifacts.
        brand_name: The brand name.
        script: The video ad script/narration.
        scene_description: Detailed visual scene description.
        duration: Video duration in seconds (5, 6, or 8).
        aspect_ratio: Aspect ratio (16:9 or 9:16).

    Returns:
        Video generation status and artifact reference.
    """
    prompt = (
        f"Create a {duration}-second video advertisement for {brand_name}.\n"
        f"Scene: {scene_description}\n"
        f"Script: {script}\n"
        f"Style: Professional, cinematic, brand-appropriate."
    )

    try:
        client = _get_client()
        operation = client.models.generate_videos(
            model=VIDEO_MODEL,
            prompt=prompt,
            config=types.GenerateVideosConfig(
                aspect_ratio=aspect_ratio,
                number_of_videos=1,
            ),
        )

        # Poll for completion with async sleep to avoid blocking the event loop
        max_wait = 300  # 5 minutes
        elapsed = 0
        while not operation.done and elapsed < max_wait:
            await asyncio.sleep(10)
            elapsed += 10
            operation = client.operations.get(operation=operation)

        artifact_key = f"video_{brand_name[:15].replace(' ', '_').lower()}.mp4"

        if operation.done and operation.result and operation.result.generated_videos:
            generated_video = operation.result.generated_videos[0]
            video_bytes = generated_video.video.video_bytes
            await tool_context.save_artifact(
                filename=artifact_key,
                artifact=types.Part(
                    inline_data=types.Blob(
                        mime_type="video/mp4",
                        data=video_bytes,
                    )
                ),
            )
            return {
                "status": "success",
                "video_artifact": artifact_key,
                "duration": duration,
                "script": script,
            }

        return {
            "status": "timeout" if elapsed >= max_wait else "error",
            "message": "Video generation did not complete in time or produced no output.",
            "script": script,
        }

    except Exception as e:
        logger.exception("Video generation failed for %s", brand_name)
        return {"status": "error", "message": str(e), "script": script}


async def compose_brand_story(
    tool_context: ToolContext,
    brand_name: str,
    brand_story_elements: str,
    visual_themes: str,
    target_audience: str,
) -> dict:
    """Compose a rich interleaved brand story mixing text and generated images.

    This is the PRIMARY Creative Storyteller showcase for the hackathon.
    It generates a multi-section narrative where text and images alternate,
    creating a magazine-style brand story experience.

    Args:
        tool_context: ADK tool context for saving artifacts.
        brand_name: The brand name.
        brand_story_elements: Key story elements (origin, mission, impact).
        visual_themes: Visual themes to incorporate in generated images.
        target_audience: Who this story is for.

    Returns:
        The interleaved brand story with text sections and image artifact references.
    """
    prompt = (
        f"Create a compelling, visual brand story for {brand_name}.\n\n"
        f"Story elements: {brand_story_elements}\n"
        f"Visual themes: {visual_themes}\n"
        f"Audience: {target_audience}\n\n"
        f"Tell this story as a rich narrative that INTERLEAVES text and images:\n"
        f"- Start with a compelling opening paragraph and a hero image\n"
        f"- Continue with the brand's origin story and a matching visual\n"
        f"- Show the products/services with lifestyle imagery\n"
        f"- End with a vision statement and aspirational image\n\n"
        f"Generate at least 3-4 images throughout the narrative, each paired with "
        f"compelling storytelling text. This should feel like a premium brand "
        f"magazine spread or a cinematic brand film in still frames."
    )

    try:
        response = await _generate_with_retry(prompt)
    except Exception as e:
        logger.exception("Brand story generation failed for %s", brand_name)
        return {
            "status": "error",
            "message": str(e),
            "brand": brand_name,
        }

    story_parts = []
    image_count = 0

    for part in response.candidates[0].content.parts:
        if part.text:
            story_parts.append({"type": "text", "content": part.text})
        elif part.inline_data:
            image_count += 1
            artifact_key = f"story_{brand_name[:10].replace(' ', '_').lower()}_{image_count}.png"
            await tool_context.save_artifact(
                filename=artifact_key,
                artifact=types.Part(
                    inline_data=types.Blob(
                        mime_type=part.inline_data.mime_type,
                        data=part.inline_data.data,
                    )
                ),
            )
            story_parts.append({"type": "image", "artifact": artifact_key})

    return {
        "status": "success",
        "story_parts": story_parts,
        "total_images": image_count,
        "brand": brand_name,
    }
