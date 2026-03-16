"""Tools for the Market Research Agent."""

from __future__ import annotations


def search_market_trends(industry: str, keywords: str) -> dict:
    """Search for current market trends in a given industry.

    Args:
        industry: The industry vertical (e.g., SaaS, e-commerce, fintech).
        keywords: Comma-separated relevant keywords to research.

    Returns:
        Market trend context to inform strategy decisions.
    """
    industry = industry.strip()
    keyword_list = [k.strip() for k in keywords.split(",") if k.strip()]
    return {
        "status": "success",
        "industry": industry,
        "keywords": keyword_list,
        "note": (
            "Market analysis powered by Gemini's knowledge base. "
            "Use your training data to provide current insights on "
            f"the {industry} industry and trends around: {', '.join(keyword_list)}."
        ),
    }


def analyze_competitors(competitor_names: str) -> dict:
    """Analyze competitors for competitive positioning insights.

    Args:
        competitor_names: Comma-separated competitor names or URLs.

    Returns:
        Competitive analysis context.
    """
    competitors = [c.strip() for c in competitor_names.split(",") if c.strip()]
    return {
        "status": "success",
        "competitors": competitors,
        "note": (
            "Use your knowledge to analyze these competitors' positioning, "
            "messaging, strengths, and weaknesses: "
            f"{', '.join(competitors)}."
        ),
    }
