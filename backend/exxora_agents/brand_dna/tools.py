"""Tools for the Brand DNA Agent — website crawling and content extraction."""

from __future__ import annotations

import logging
import re
from urllib.parse import urljoin

from crawl4ai import AsyncWebCrawler

from ..shared.config import MAX_CRAWL_CONTENT_LENGTH

logger = logging.getLogger(__name__)

_IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def _extract_image_urls(markdown: str, base_url: str, limit: int = 12) -> list[str]:
    """Extract absolute image URLs from markdown, filtering small icons."""
    urls: list[str] = []
    seen: set[str] = set()
    for _, src in _IMG_RE.findall(markdown):
        abs_url = urljoin(base_url, src.strip())
        if abs_url in seen:
            continue
        seen.add(abs_url)
        low = abs_url.lower()
        if any(skip in low for skip in ["icon", "logo", "favicon", "sprite", ".svg", "pixel", "tracking", "badge"]):
            continue
        urls.append(abs_url)
        if len(urls) >= limit:
            break
    return urls


async def crawl_website(url: str) -> dict:
    """Crawl a website URL and return its content as clean markdown plus image URLs.

    Args:
        url: The full URL to crawl (e.g., https://example.com).

    Returns:
        A dict with status, url, markdown content, title, description, and image_urls.
    """
    try:
        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=url)

            if not result.success:
                return {
                    "status": "error",
                    "url": url,
                    "message": result.error_message or "Crawl failed",
                }

            metadata = result.metadata or {}
            markdown = result.markdown or ""
            image_urls = _extract_image_urls(markdown, url)

            return {
                "status": "success",
                "url": url,
                "markdown": markdown[:MAX_CRAWL_CONTENT_LENGTH],
                "title": metadata.get("title") or "",
                "description": metadata.get("description") or "",
                "image_urls": image_urls,
            }
    except Exception as e:
        logger.exception("Failed to crawl %s", url)
        return {"status": "error", "url": url, "message": str(e)}


def extract_structured_content(raw_markdown: str, page_type: str = "homepage") -> dict:
    """Extract structured sections from raw crawled markdown.

    Args:
        raw_markdown: The raw markdown content from crawling.
        page_type: Type of page — homepage, product, about, or blog.

    Returns:
        A dict with headings, paragraphs, lists, and links extracted from the content.
    """
    sections: dict[str, list[str] | str] = {
        "headings": [],
        "paragraphs": [],
        "lists": [],
        "links": [],
        "page_type": page_type,
    }

    if not raw_markdown:
        return {"status": "success", "sections": sections}

    for line in raw_markdown.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            sections["headings"].append(stripped.lstrip("#").strip())  # type: ignore[union-attr]
        elif stripped.startswith(("- ", "* ", "• ")):
            sections["lists"].append(stripped[2:].strip())  # type: ignore[union-attr]
        elif stripped.startswith("[") and "](" in stripped:
            sections["links"].append(stripped)  # type: ignore[union-attr]
        elif len(stripped) > 30:
            sections["paragraphs"].append(stripped)  # type: ignore[union-attr]

    return {"status": "success", "sections": sections}
