from zero_harness import sessions
from zero_harness.ui import logo

DESCRIPTION = "start a new session"


def run(history: list, args: str) -> None:
    history.clear()
    sessions.new()
    logo.welcome()
