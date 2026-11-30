import json

from zero_harness.models.reply import Usage
from zero_harness.web._cited import DATA_GUARD, cheap_model, format_result, provider_client_args, record_usage


def search(query: str) -> str:
    """Return findings with citations, not raw search results."""
    return _cited_answer(
        "Search the web for the query and report the relevant findings with citations.",
        {"query": query},
    )


def fetch(url: str, objective: str | None) -> str:
    """Return a cited summary of the requested page, not a direct extract."""
    return _cited_answer(
        "Open the requested public URL and summarize its contents, focusing on the objective if given. "
        "Cite the requested page. If you cannot open it, say so. Do not substitute another page.",
        {"url": url, "objective": objective},
        required_url=url,
    )


def _cited_answer(instructions: str, data: dict[str, str | None], *, required_url: str | None = None) -> str:
    from openai import OpenAI

    model = cheap_model("openai", "OpenAI")
    with OpenAI(timeout=45, max_retries=0, **provider_client_args("openai")) as client:
        response = client.responses.create(
            model=model,
            instructions=instructions + DATA_GUARD,
            input=json.dumps(data),
            tools=[{"type": "web_search"}],
            tool_choice="required",
            reasoning={"effort": "low"},
            store=False,
        )
    if response.usage:
        u = response.usage
        record_usage(
            "openai",
            model,
            Usage(
                input_tokens=u.input_tokens,
                cached_tokens=u.input_tokens_details.cached_tokens if u.input_tokens_details else 0,
                output_tokens=u.output_tokens,
            ),
        )
    if response.status != "completed" or not response.output_text:
        raise RuntimeError("OpenAI web search did not return a complete answer.")

    sources = {}
    for item in response.output:
        if item.type != "message":
            continue
        for part in item.content:
            if part.type != "output_text":
                continue
            for citation in part.annotations:
                if citation.type == "url_citation":
                    sources[citation.url] = {"url": citation.url, "title": citation.title}

    return format_result("OpenAI", response.output_text, sources, required_url=required_url)
