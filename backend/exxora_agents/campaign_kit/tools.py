"""Creative generation tools using Gemini's interleaved multimodal output.

These tools are the core of the Creative Storyteller hackathon submission.
They use response_modalities=["TEXT", "IMAGE"] to generate text and images
in a single call, producing rich mixed-media content.

All image and video calls go through the model-fallback utility so that
429 / RESOURCE_EXHAUSTED errors are handled automatically by cycling
through the configured model chains.
"""

from __future__ import annotations

import logging

from google.adk.tools import ToolContext
from google.genai import types

from ..shared.model_fallback import (
    generate_image_content,
    generate_video_with_fallback,
)
from ..shared.storage import upload_bytes

logger = logging.getLogger(__name__)


def _get_project_id(tool_context: ToolContext) -> str:
    """Extract project_id from the session state or session_id."""
    state = getattr(tool_context, "state", {}) or {}
    if "project_id" in state:
        return state["project_id"]
    # Fallback: parse from session_id (format: s_{project_id}_{agent}_{n}_{m})
    sid = getattr(tool_context, "session_id", "") or ""
    parts = sid.split("_")
    if len(parts) >= 2:
        return parts[1]
    return "unknown"


async def _save_asset(
    tool_context: ToolContext,
    filename: str,
    data: bytes,
    mime_type: str,
) -> str:
    """Save an artifact to both ADK context and GCS.

    Returns the GCS blob name used for the frontend download endpoint.
    """
    # Save to ADK artifact service (in-memory, for pipeline state)
    await tool_context.save_artifact(
        filename=filename,
        artifact=types.Part(
            inline_data=types.Blob(mime_type=mime_type, data=data),
        ),
    )

    # Also persist to GCS for the frontend
    project_id = _get_project_id(tool_context)
    blob_name = f"projects/{project_id}/{filename}"
    try:
        upload_bytes(data, blob_name, content_type=mime_type)
        logger.info("Saved asset to GCS: %s", blob_name)
    except Exception:
        logger.exception("Failed to save asset to GCS: %s", blob_name)

    return blob_name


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
        text_parts, images, model_used = await generate_image_content(prompt)
    except Exception as e:
        logger.exception("Social post generation failed for %s/%s", platform, post_theme)
        return {
            "status": "error",
            "platform": platform,
            "message": str(e),
            "theme": post_theme,
        }

    artifact_key = f"post_{platform}_{post_theme[:20].replace(' ', '_').lower()}.png"
    image_saved = False

    if images:
        img_bytes, mime = images[0]
        blob_name = await _save_asset(tool_context, artifact_key, img_bytes, mime)
        image_saved = True

    return {
        "status": "success",
        "platform": platform,
        "copy": "\n".join(text_parts),
        "image_artifact": artifact_key if image_saved else None,
        "gcs_path": blob_name if image_saved else None,
        "theme": post_theme,
        "model_used": model_used,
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
        text_parts, images, model_used = await generate_image_content(prompt)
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
    blob_name = None

    if images:
        img_bytes, mime = images[0]
        blob_name = await _save_asset(tool_context, artifact_key, img_bytes, mime)

    return {
        "status": "success",
        "format": ad_format,
        "headline": headline,
        "body": body_text,
        "image_artifact": artifact_key,
        "gcs_path": blob_name,
        "model_used": model_used,
    }


async def generate_video_ad(
    tool_context: ToolContext,
    brand_name: str,
    script: str,
    scene_description: str,
    duration: int = 6,
    aspect_ratio: str = "16:9",
) -> dict:
    """Generate a short video ad using the Veo model chain.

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
        video_bytes, model_used = await generate_video_with_fallback(
            prompt=prompt,
            aspect_ratio=aspect_ratio,
        )

        artifact_key = f"video_{brand_name[:15].replace(' ', '_').lower()}.mp4"
        blob_name = await _save_asset(
            tool_context, artifact_key, video_bytes, "video/mp4",
        )
        return {
            "status": "success",
            "video_artifact": artifact_key,
            "gcs_path": blob_name,
            "duration": duration,
            "script": script,
            "model_used": model_used,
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
        text_parts, images, model_used = await generate_image_content(prompt)
    except Exception as e:
        logger.exception("Brand story generation failed for %s", brand_name)
        return {
            "status": "error",
            "message": str(e),
            "brand": brand_name,
        }

    story_parts: list[dict] = []

    # Helper to save a story image and append to story_parts
    async def _save_story_image(idx: int, img_bytes: bytes, mime: str) -> None:
        akey = f"story_{brand_name[:10].replace(' ', '_').lower()}_{idx + 1}.png"
        await _save_asset(tool_context, akey, img_bytes, mime)
        story_parts.append({"type": "image", "artifact": akey})

    # Gemini interleaved models return mixed text/image parts.
    # Imagen fallback returns images only — weave them with any text we got.
    if text_parts and images:
        for idx, txt in enumerate(text_parts):
            story_parts.append({"type": "text", "content": txt})
            if idx < len(images):
                await _save_story_image(idx, *images[idx])
        for idx in range(len(text_parts), len(images)):
            await _save_story_image(idx, *images[idx])
    else:
        for idx, (img_bytes, mime) in enumerate(images):
            await _save_story_image(idx, img_bytes, mime)

    return {
        "status": "success",
        "story_parts": story_parts,
        "total_images": len(images),
        "brand": brand_name,
        "model_used": model_used,
    }
