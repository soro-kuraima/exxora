"""Tools for the Market Research Agent — web search query planning and URL crawling."""

from __future__ import annotations

import asyncio
import json
import logging

from crawl4ai import AsyncWebCrawler

from ..shared.config import MAX_CONCURRENT_CRAWLS, MAX_CRAWL_CONTENT_PER_SOURCE

logger = logging.getLogger(__name__)


def plan_research_queries(
    industry: str,
    competitors: str,
    products: str,
    audience_signals: str,
) -> dict:
    """Generate a structured list of search queries to research the market.

    Args:
        industry: The industry vertical extracted from brand DNA.
        competitors: Comma-separated competitor names.
        products: Comma-separated product/service names.
        audience_signals: Comma-separated audience descriptors.

    Returns:
        A dict with categorized search queries the agent should execute.
    """
    industry = industry.strip()
    competitor_list = [c.strip() for c in competitors.split(",") if c.strip()]
    product_list = [p.strip() for p in products.split(",") if p.strip()]
    audience_list = [a.strip() for a in audience_signals.split(",") if a.strip()]

    queries: dict[str, list[str]] = {
        "industry_trends": [
            f"{industry} market trends 2025 2026",
            f"{industry} digital marketing benchmarks",
            f"{industry} consumer behavior trends",
        ],
        "competitor_analysis": [
            f"{name} marketing strategy" for name in competitor_list[:5]
        ],
        "audience_research": [
            f"{industry} target audience demographics",
            f"{industry} customer pain points and needs",
        ],
        "platform_benchmarks": [
            f"{industry} social media advertising benchmarks",
            f"{industry} Google Ads performance benchmarks",
            f"best marketing channels for {industry}",
        ],
        "content_strategy": [
            f"{industry} content marketing examples",
            f"successful {industry} ad campaigns",
        ],
    }

    for product in product_list[:3]:
        queries["industry_trends"].append(f"{product} market demand trends")

    for signal in audience_list[:3]:
        queries["audience_research"].append(
            f"{signal} online behavior social media preferences"
        )

    return {
        "status": "success",
        "queries": queries,
        "total_queries": sum(len(v) for v in queries.values()),
    }


async def crawl_url(url: str) -> dict:
    """Crawl a single URL and return its content as summarized markdown.

    Args:
        url: The full URL to crawl.

    Returns:
        A dict with status, url, content, title, and content length.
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
            markdown = (result.markdown or "")[:MAX_CRAWL_CONTENT_PER_SOURCE]

            return {
                "status": "success",
                "url": url,
                "title": metadata.get("title") or "",
                "content": markdown,
                "content_length": len(markdown),
            }
    except Exception as e:
        logger.exception("Failed to crawl %s", url)
        return {"status": "error", "url": url, "message": str(e)}


async def batch_crawl_urls(urls_json: str) -> dict:
    """Crawl multiple URLs concurrently and return all results.

    Args:
        urls_json: A JSON array of URL strings to crawl, e.g. '["https://a.com", "https://b.com"]'.

    Returns:
        A dict with results list and summary counts of successes/failures.
    """
    try:
        urls = json.loads(urls_json)
    except (json.JSONDecodeError, TypeError):
        return {"status": "error", "message": "Invalid JSON — expected a list of URL strings."}

    if not isinstance(urls, list) or not urls:
        return {"status": "error", "message": "Expected a non-empty list of URL strings."}

    semaphore = asyncio.Semaphore(MAX_CONCURRENT_CRAWLS)

    async def _crawl_one(url: str) -> dict:
        async with semaphore:
            return await crawl_url(url)

    results = await asyncio.gather(*[_crawl_one(u) for u in urls])

    successes = [r for r in results if r.get("status") == "success"]
    failures = [r for r in results if r.get("status") != "success"]

    return {
        "status": "success",
        "results": list(results),
        "total": len(results),
        "succeeded": len(successes),
        "failed": len(failures),
    }
