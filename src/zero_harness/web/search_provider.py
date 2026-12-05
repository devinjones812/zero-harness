"""Which search provider serves web_search and web_fetch. The user picks one with /search, or "auto": the chat
model's provider's own search, else the first other search provider with a key. A search provider without the function
asked for (as Perplexity has no fetch) or without its key is skipped."""

import os

from zero_harness import config
from zero_harness.models import registry
from zero_harness.web import anthropic, openai, parallel, perplexity

PROVIDERS = {"anthropic": anthropic, "openai": openai, "parallel": parallel, "perplexity": perplexity}
CHOICES = ["auto", *PROVIDERS]
# Search providers that are not chat providers, and their keys. Chat providers use their /model key.
KEYS = {"parallel": "PARALLEL_API_KEY", "perplexity": "PERPLEXITY_API_KEY"}
NOT_CONFIGURED = (
    "No web {function} provider is configured. Tell the user: add a key for Anthropic, OpenAI, Parallel "
    "(recommended: https://parallel.ai, PARALLEL_API_KEY) or Perplexity (PERPLEXITY_API_KEY, search only) "
    "to ~/.zero/.env, then /reload."
)


def key_env(name: str) -> str:
    return KEYS.get(name) or registry.provider(name)["key_env"]


def has_key(name: str) -> bool:
    return bool(os.getenv(key_env(name)))


def chosen() -> str:
    """The user's /search choice, or "auto"."""
    choice = config.saved.get("search_provider")
    return choice if choice in PROVIDERS else "auto"


def choose(function: str = "search"):
    """The search provider module for `function` ("search" or "fetch").

    Raises with a message for the model when none fits.
    """
    order = [chosen(), registry.split(config.get("model"))[0], *PROVIDERS]
    for name in order:
        if name in PROVIDERS and hasattr(PROVIDERS[name], function) and has_key(name):
            return PROVIDERS[name]
    raise RuntimeError(NOT_CONFIGURED.format(function=function))
