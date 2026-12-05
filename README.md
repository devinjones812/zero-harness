# zero-harness

A lightweight terminal agent harness designed for efficiency and reliability. Under 4,000 lines of Python, 9 tools, and a ~700-word system prompt. Unnecessary features? `ZERO`. **It can also fix itself.** 

![zero adds a missing /clear command to itself with /self-improve](assets/demo.gif)

## Why zero?

Claude Code and Codex are each built around one vendor's models. Hermes and other leading open agent harnesses are large. zero is for people who want an agent they can read and change.

- **Small enough to read.** You can read all of it in an afternoon. Each tool is one short file.
- **It fixes itself.** When zero gets something wrong, `/self-improve` gives your session to a new zero in its own source. You approve the fix, `/reload`, and keep working.
- **No lock-in.** Use OpenAI, Anthropic, or any compatible provider. Switch models mid-session and keep the context.

## Setup

Needs macOS or Linux, [uv](https://docs.astral.sh/uv/getting-started/installation/), and an [OpenAI](https://platform.openai.com/api-keys) or [Anthropic](https://platform.claude.com/settings/keys) API key.

```bash
uv tool install https://github.com/devinjones812/zero-harness/archive/main.zip
```

Run `zero`, pick a provider and model, and paste your key. It's stored locally in `~/.zero/.env`.

---

*No uv? Install it with `curl -LsSf https://astral.sh/uv/install.sh | sh`, then open a new terminal.

---

## Features

- **Self-repair.** `/self-improve` opens a new zero in its own source with your transcript. It finds the cause, fixes it, and reloads your session.
- **Any model.** `/model` lists each provider's newest models. Switch mid-session without losing context. Ask zero to add any OpenAI- or Anthropic-compatible provider, such as [Venice](https://venice.ai).
- **Light approvals.** `auto-review` lets a cheap reviewer approve routine commands (needs an OpenAI or `TYPESAFE_API_KEY` key). To deny, type a reason and the agent changes course.
- **Live steering.** Type while it works. It reads your message before its next step.
- **Long sessions.** Context is summarized before the window fills. Every session is saved and resumable.
- **Web search.** By default, uses the chat model's provider's search (OpenAI or Anthropic), else the first of [Parallel](https://parallel.ai) or [Perplexity](https://docs.perplexity.ai) with a key. `/search` picks one.
- **Your rules.** Reads `~/.zero/AGENTS.md`, which starts as zero's default rules: concise, direct, no flattery. Edit or replace it, or symlink your own to share with other agents. Also reads the project's `AGENTS.md` or `CLAUDE.md`.
- **Skills.** Put a skill in `~/.zero/skills/<name>/SKILL.md`, or symlink one or a whole skills folder. To skip some, list their folder names in `disabled_skills` in `~/.zero/config.json`. For browser use, install [browser-harness](https://github.com/browser-use/browser-harness) and link its skill; zero then drives your real Chrome, so `auto-review` asks first.
- **Live prices.** Models, prices, and context sizes come from [models.dev](https://models.dev), refreshed daily.

**Tools:** `bash` | `job` | `read_file` | `edit_file` | `grep` | `web_search` | `web_fetch` | `todo` | `subagent`

## Subagents

A subagent is a separate model run that gets a brief and returns only its answer, so zero's context stays small and work runs in parallel. zero uses them to search and research, or when you ask.

- **In the background.** Keep talking while they work. `/watch N` follows one live, and its report arrives like a message. Up to 4 run at once; Ctrl+C with no turn running stops them.
- **Models.** Read-only subagents run on your `fast` model. `smart` is for a hard, narrow problem zero is stuck on, and asks you first each time. Name any model ("use Opus 5.5") and zero opens the picker on it. zero confirms `fast` and `smart` on first use; change them with `/model fast` or `/model smart`.
- **Editing, when you ask.** The subagent works in its own git worktree, with your uncommitted changes and `.venv` or `node_modules` linked in, on your current model. zero merges its changes with one approval, and `/undo` reverts them. Edits that overlap yours come back to zero. Needs a git repo.
- **Costs** count toward the session total.

## Commands

| Command | What it does |
| --- | --- |
| `/model [provider] [model]` | Pick a provider, model, and reasoning level. Tab completes; arrow keys pick. |
| `/reasoning [level]` | Set reasoning. Levels depend on the model. |
| `/summarize` | Replace the conversation with a summary to free up context. |
| `/mode [mode]` | Set approvals: `ask`, `auto-review`, `auto-max`. |
| `/resume` | Continue a saved session. |
| `/self-improve <note>` | Have a new zero find and fix what went wrong here. |
| `/reload` | Restart zero to apply code changes, keeping the conversation. |
| `/watch [n]` | Follow a subagent live in a new terminal window. |
| `/new` | Start a new session. |
| `/undo` | Undo the last turn's file edits. Repeat to go further back. |
| `/title <title>` | Rename the session. |
| `/history` | Show everything printed this session in a pager. `q` returns. |

Ctrl+E opens the input in `$EDITOR`. End a line with `\` for a newline.

## Hacking on zero

Clone the repo and run `uv tool install --editable .`. Code edits apply after `/reload`. Run tests with `uv run pytest`. `/self-improve` needs this install.

- Add a tool: create `src/zero_harness/tools/<name>.py` with a `SCHEMA` and a `run()`, then add it to `TOOLS` in `tools/registry.py`.
- Add a provider: see the format at the top of `src/zero_harness/models/registry.py`.
- Add an API format (beyond OpenAI Responses and Anthropic Messages): add a module to `src/zero_harness/models/`.

## License

MIT
