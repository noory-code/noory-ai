"""Start the programs Evonest needs, and only those.

A program comes from `PATH` on every platform, never from the current folder. `read_git` runs the
questions that a phase asks Git before Execute: it changes nothing, fetches nothing, and starts no
helper program that a repository's own configuration names.
"""

from __future__ import annotations

import errno
import os
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULT_PATHEXT = ".COM;.EXE;.BAT;.CMD"

_READ_OPTIONS = (
    # An empty value is off in every Git version; older ones read `false` as a program.
    "-c",
    "core.fsmonitor=",
    "-c",
    "log.showSignature=false",
    "-c",
    "safe.bareRepository=explicit",
)
# Reading a repository fetches nothing: no protocol is called `none`.
_READ_ENVIRONMENT = {"GIT_ALLOW_PROTOCOL": "none", "GIT_NO_LAZY_FETCH": "1"}


def find_program(name: str) -> str | None:
    """`shutil.which` that, on Windows, looks only in the absolute folders of `PATH`."""
    if sys.platform != "win32":
        return shutil.which(name)
    extensions = [ext for ext in os.environ.get("PATHEXT", DEFAULT_PATHEXT).split(";") if ext]
    if name.lower().endswith(tuple(ext.lower() for ext in extensions)):
        extensions = [""]
    for entry in os.get_exec_path():
        folder = Path(entry.strip('"'))
        if not folder.is_absolute():
            continue
        for extension in extensions:
            candidate = folder / f"{name}{extension}"
            if candidate.is_file():
                return str(candidate)
    return None


def program(name: str) -> str:
    """What to start for `name`: on Windows its full path, elsewhere the name itself.

    npm installs `claude` and `codex` as .cmd files, which Windows starts only by their full path.
    Raises FileNotFoundError when Windows has no such program on `PATH`, as starting it would.
    """
    if sys.platform != "win32":
        return name
    found = find_program(name)
    if found is None:
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), name)
    return found


def read_git(project: str | Path, *args: str, timeout: float) -> subprocess.CompletedProcess[str]:
    """Run one Git command that only reads."""
    return subprocess.run(
        [program("git"), *_READ_OPTIONS, *args],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=project,
        env={**os.environ, **_READ_ENVIRONMENT},
        timeout=timeout,
    )
