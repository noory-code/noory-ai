"""Start `evonest._runner` processes for the MCP tools.

A background run reports only to its log file, so what can be known to fail is checked first and
raised to the caller.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from evonest.core.config import EvonestConfig
from evonest.core.lock import running_pid
from evonest.core.state import ProjectState

_OBSERVE_MODES = ("auto", "quick", "deep")


def runner_command(command: str, project: str) -> list[str]:
    """Return the command line of a runner, ready for its options."""
    # -P: with -m, Python puts the current directory first on the import path. That is the user's
    # project, where a file such as platform.py would run in place of the standard module.
    return [sys.executable, "-P", "-m", "evonest._runner", command, project]


def runner_log(state: ProjectState) -> Path:
    """The log file of the latest runner."""
    return state.root / "logs" / "current.log"


def check_startable(
    project: str, *, level: str | None = None, observe_mode: str | None = None
) -> ProjectState:
    """Raise when a run on the project cannot work: no project, bad config, or already running."""
    state = ProjectState(project)
    config = EvonestConfig.load(project)
    if level is not None and level not in config.levels:
        raise ValueError(f"level must be one of {sorted(config.levels)}, got {level!r}")
    if observe_mode is not None and observe_mode not in _OBSERVE_MODES:
        raise ValueError(f"observe_mode must be one of {_OBSERVE_MODES}, got {observe_mode!r}")
    pid = running_pid(state.lock_path)
    if pid is not None:
        # A second runner would first empty the log of the one that is running, then fail.
        raise RuntimeError(f"Another evonest run is active on this project (PID {pid}).")
    return state


def start(cmd: list[str], state: ProjectState) -> int:
    """Start the runner detached from this process and return its PID."""
    # Whoever waits for "completed" in the log must not find the one of the run before.
    runner_log(state).unlink(missing_ok=True)
    if sys.platform == "win32":
        flags, new_session = subprocess.CREATE_NEW_PROCESS_GROUP, False
    else:
        flags, new_session = 0, True
    process = subprocess.Popen(
        cmd,
        # The stdin of an MCP server is its request stream: a verify command that reads stdin
        # would take requests out of it.
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=flags,
        start_new_session=new_session,
    )
    return process.pid
