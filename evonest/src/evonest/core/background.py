"""Start `evonest._runner` processes for the MCP tools.

A background run reports only to its log file, so what can be known to fail is checked first and
raised to the caller.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path
from typing import IO

from evonest.core.config import EvonestConfig
from evonest.core.lock import running_pid
from evonest.core.state import ProjectState

# How the engine words a run that ended without an exception and without success.
FAILURE_PREFIXES = ("Error:", "Improve failed", "Cautious evolve FAILED")

# What a run that was stopped leaves behind, see `delivery.apply_plan`.
STOPPED = (
    "Stopped. If a plan was being executed, its unfinished edits were taken out of the working "
    "tree and changes you had before the run were put back. Anything that could not be is named "
    "in .noory/evonest/logs/orchestrator.log."
)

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


def spawn(cmd: list[str], stderr: int | IO[bytes] = subprocess.DEVNULL) -> subprocess.Popen[bytes]:
    """Start a runner that goes on when this process ends."""
    if sys.platform == "win32":
        flags, new_session = subprocess.CREATE_NEW_PROCESS_GROUP, False
    else:
        flags, new_session = 0, True
    return subprocess.Popen(
        cmd,
        # The stdin of an MCP server is its request stream: a verify command that reads stdin
        # would take requests out of it.
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=stderr,
        creationflags=flags,
        start_new_session=new_session,
    )


def start(cmd: list[str], state: ProjectState) -> int:
    """Start the runner detached from this process and return its PID.

    Returns once the runner holds the lock, so that `check_startable` refuses the next run.
    """
    # Whoever waits for "completed" in the log must not find the one of the run before.
    runner_log(state).unlink(missing_ok=True)
    process = spawn(cmd)
    deadline = time.monotonic() + 10
    while running_pid(state.lock_path) is None and time.monotonic() < deadline:
        if process.poll() is not None:
            if process.returncode != 0 and not runner_log(state).exists():
                raise RuntimeError(
                    f"The run ended before it began (exit code {process.returncode}). "
                    "Another evonest run may have started on this project at the same moment."
                )
            break
        time.sleep(0.02)
    return process.pid
