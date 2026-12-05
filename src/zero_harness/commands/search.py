import questionary

from zero_harness import config
from zero_harness.ui.notes import note
from zero_harness.web import search_provider

DESCRIPTION = "set web search provider"
ANYTIME = True
OPTIONS = search_provider.CHOICES


async def run(history: list, args: str) -> None:
    if args and args not in search_provider.CHOICES:
        note(f"unknown search provider: {args}. Use {', '.join(search_provider.CHOICES)}.")
        return
    if args and args != "auto" and not search_provider.has_key(args):
        note(f"{args} needs {search_provider.key_env(args)} in {config.HOME / '.env'}. Add it, then /reload.")
        return
    choice = args or await pick()
    if not choice:
        return
    config.update("search_provider", choice)
    note(f"search: {choice} (saved)")


async def pick() -> str | None:
    """A menu of providers. Providers without a key show grayed out with the key they need."""
    choices = [questionary.Choice("auto", description="the chat model's provider, else the first with a key")]
    for name in search_provider.PROVIDERS:
        disabled = None if search_provider.has_key(name) else f"needs {search_provider.key_env(name)}"
        choices.append(questionary.Choice(name, disabled=disabled))
    current = search_provider.chosen()
    default = current if current == "auto" or search_provider.has_key(current) else "auto"
    return await questionary.select("search:", choices=choices, default=default).ask_async()
