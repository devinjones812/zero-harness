from zero_harness import config
from zero_harness.models import listing, registry, tiers
from zero_harness.ui import pickers
from zero_harness.ui.notes import note

DESCRIPTION = "switch model, or the smart or fast subagent model"


def complete(words: list[str]) -> list[str]:
    """Providers and subagent tiers, then the provider's newest model of each family."""
    if not words:
        return [*registry.providers(), *tiers.TIERS]
    if len(words) == 1 and words[0] in registry.providers():
        return listing.latest(words[0])
    return []


async def run(history: list, args: str) -> None:
    words = args.split()
    if words and words[0] in tiers.TIERS:
        await set_tier(words[0])
        return
    name = words[0] if words else await pickers.pick_provider()
    if not name:
        return
    if name not in registry.providers():
        note(f"unknown provider {name!r}. Use one of: {', '.join(registry.providers())}. Ask zero to add others.")
        return
    if not registry.has_key(name) and not await pickers.ask_key(name):
        note(f"no key entered for {name}.")
        return
    if not await pickers.load_models(name, retry_on_401=True):
        return
    if len(words) > 1 and words[1] not in registry.account[name]:
        note(f"{name} has no model {words[1]!r} for your key. Try /model {name} for a list.")
        return
    model_id = words[1] if len(words) > 1 else await pickers.pick_model(name)
    if not model_id:
        return
    model = f"{name}/{model_id}"
    level = await pickers.pick_level(model)
    config.update("model", model)
    if level:
        config.update("effort", level)
    note(f"model: {model}{f' {level}' if level else ''} (saved)")


async def set_tier(tier: str) -> None:
    """/model smart or /model fast: pick the tier's model and reasoning level, starting on the saved or suggested."""
    model, level = tiers.saved(tier)
    if not model:
        model, level = await tiers.suggest(tier)
    picked = await pickers.pick_subagent(model, level)
    if picked:
        tiers.save(tier, *picked)
        note(f"{tier} subagents: {' '.join(filter(None, picked))} (saved)")
