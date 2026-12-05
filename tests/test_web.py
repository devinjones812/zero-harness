import pytest

from zero_harness import config
from zero_harness.web import anthropic, openai, parallel, perplexity, search_provider


def test_auto_follows_the_model(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    config.saved["model"] = "openai/gpt-6.2-sol"
    assert search_provider.choose() is openai
    config.saved["model"] = "anthropic/claude-opus-5-5"
    assert search_provider.choose() is anthropic


def test_auto_falls_back_to_the_first_search_provider_with_a_key(monkeypatch):
    config.saved |= {"model": "venice/deepseek", "providers": {"venice": {"key_env": "V"}}}
    with pytest.raises(RuntimeError, match="Parallel"):
        search_provider.choose()
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    assert search_provider.choose() is openai
    monkeypatch.setenv("PARALLEL_API_KEY", "x")
    assert search_provider.choose() is openai  # anthropic, openai, parallel, perplexity order


def test_chosen_search_provider_needs_its_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    config.saved |= {"model": "openai/gpt-6.2-sol", "search_provider": "parallel"}
    assert search_provider.choose() is openai  # no key yet
    monkeypatch.setenv("PARALLEL_API_KEY", "x")
    assert search_provider.choose() is parallel


def test_perplexity_searches_but_does_not_fetch(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    monkeypatch.setenv("PERPLEXITY_API_KEY", "x")
    config.saved |= {"model": "openai/gpt-6.2-sol", "search_provider": "perplexity"}
    assert search_provider.choose("search") is perplexity
    assert search_provider.choose("fetch") is openai
