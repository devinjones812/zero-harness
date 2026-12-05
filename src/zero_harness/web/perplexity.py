"""Perplexity's Search API: ranked results with excerpts. It has no page fetch, so web_fetch uses another search
provider."""

import os

import httpx


def search(query: str) -> str:
    """Return Perplexity search results with excerpts."""
    response = httpx.post(
        "https://api.perplexity.ai/search",
        headers={"Authorization": f"Bearer {os.environ['PERPLEXITY_API_KEY']}"},
        json={"query": query, "max_results": 10, "max_tokens": 10000},
        timeout=60,
    )
    response.raise_for_status()
    return response.text
