from zero_harness.web import search_provider

SCHEMA = {
    "type": "function",
    "name": "web_search",
    "description": "Search the web. Returns findings and source URLs as JSON.",
    "parameters": {
        "type": "object",
        "properties": {"query": {"type": "string"}},
        "required": ["query"],
    },
}


def run(query: str) -> str:
    return search_provider.choose().search(query)
