"""/undo. Before a file's first edit in a turn, save its content; undo restores the latest turn that edited files."""

from pathlib import Path

MAX_TURNS = 20
turns: list[dict[Path, bytes | None]] = []


def clear() -> None:
    """Drop all recorded checkpoints (on /new or /resume)."""
    turns.clear()


def start() -> dict[Path, bytes | None]:
    """Begin a checkpoint for the next turn, capping stored history to MAX_TURNS."""
    bucket: dict[Path, bytes | None] = {}
    turns.append(bucket)
    if len(turns) > MAX_TURNS:
        del turns[: len(turns) - MAX_TURNS]
    return bucket


def record(path: str, bucket: dict[Path, bytes | None] | None = None) -> None:
    """Call before each edit. Saving None means the file did not exist."""
    target = bucket if bucket is not None else (turns[-1] if turns else None)
    if target is None:
        return
    file = Path(path).resolve()
    if file not in target:
        target[file] = file.read_bytes() if file.exists() else None


def commit(bucket: dict[Path, bytes | None]) -> None:
    """Push an already-recorded standalone checkpoint (e.g. a subagent merge)."""
    if not bucket:
        return
    turns.append(bucket)
    if len(turns) > MAX_TURNS:
        del turns[: len(turns) - MAX_TURNS]


def undo() -> list[Path]:
    """Restore the files from the most recent turn that edited any. Returns the restored files."""
    while turns:
        files = turns.pop()
        for file, content in files.items():
            if content is None:
                file.unlink(missing_ok=True)
            else:
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(content)
        if files:
            return list(files)
    return []
