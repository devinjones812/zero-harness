"""Open a command in a new terminal window on Linux, for /self-improve and /watch. macOS has its own code in each."""

import os
import shutil
import subprocess

# Linux terminals, in order of preference, and the flag before the command each one runs.
TERMINALS = [("x-terminal-emulator", "-e"), ("gnome-terminal", "--"), ("konsole", "-e"), ("xterm", "-e")]


def open_window(command: str) -> bool:
    """Run `command` in a new tmux window inside tmux, else in a desktop terminal. Return False if there is neither."""
    if os.environ.get("TMUX"):
        argv = ["tmux", "new-window", command]
    elif os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
        found = next(((name, flag) for name, flag in TERMINALS if shutil.which(name)), None)
        if found is None:
            return False
        argv = [*found, "sh", "-c", command]
    else:
        return False
    subprocess.Popen(
        argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True
    )
    return True
