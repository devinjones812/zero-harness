import json

from zero_harness.models.reply import Usage
from zero_harness.web._cited import DATA_GUARD, cheap_model, format_result, provider_client_args, record_usage

SEARCH = {"type": "web_search_20250305", "name": "web_search", "max_uses": 5}
FETCH = {"type": "web_fetch_20250910", "name": "web_fetch", "max_uses": 3, "citations": {"enabled": True}}


def search(query: str) -> str:
    """Return findings with citations, from Claude's web search tool."""
    return _cited_answer(
        "Search the web for the query and report the relevant findings with citations.", {"query": query}, SEARCH
    )


def fetch(url: str, objective: str | None) -> str:
    """Return a cited summary of the requested page, from Claude's web fetch tool."""
    return _cited_answer(
        "Fetch the requested public URL and summarize its contents, focusing on the objective if given. "
        "If you cannot open it, say so. Do not substitute another page.",
        {"url": url, "objective": objective},
        FETCH,
        required_url=url,
    )


def _cited_answer(instructions: str, data: dict, tool: dict, *, required_url: str | None = None) -> str:
    from anthropic import Anthropic

    model = cheap_model("anthropic", "Anthropic")
    with Anthropic(timeout=90, max_retries=0, **provider_client_args("anthropic")) as client:
        message = client.messages.create(
            model=model,
            max_tokens=8000,
            system=instructions + DATA_GUARD,
            messages=[{"role": "user", "content": json.dumps(data)}],
            tools=[tool],
            output_config={"effort": "low"},
        )
    if message.usage:
        u = message.usage
        cached = u.cache_read_input_tokens or 0
        written = u.cache_creation_input_tokens or 0
        record_usage(
            "anthropic",
            model,
            Usage(
                input_tokens=u.input_tokens + cached + written,
                cached_tokens=cached,
                output_tokens=u.output_tokens,
                cache_write_tokens=written,
            ),
        )
    text = "".join(block.text for block in message.content if block.type == "text")
    if not text:
        raise RuntimeError("Anthropic web search did not return an answer.")
    sources = {}
    for block in message.content:
        for citation in getattr(block, "citations", None) or []:
            if url := getattr(citation, "url", None):
                sources[url] = {"url": url, "title": getattr(citation, "title", "")}
    return format_result("Anthropic", text, sources, required_url=required_url)
