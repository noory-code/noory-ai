"""Start the programs Stage needs, and only those.

`program` and `find_program` take a program from `PATH` on every platform, never from the current
folder. `read_git` runs the questions the hooks ask Git: it changes nothing, fetches nothing, and
starts no helper program that a repository's own configuration names.
"""

# The hook must run wherever `python3` points on a host machine (3.9+), so this
# module keeps the same annotation-laziness contract as stage_guard.py.
from __future__ import annotations

import errno
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

DEFAULT_PATHEXT = ".COM;.EXE;.BAT;.CMD"

# An empty `core.fsmonitor` is off in every Git version; older ones read `false` as a program.
GIT_READ_OPTIONS = (
    "-c",
    "core.fsmonitor=",
    "-c",
    "core.hooksPath=/dev/null",
    "-c",
    "safe.bareRepository=explicit",
    "-c",
    "diff.relative=false",
    "-c",
    "diff.autoRefreshIndex=false",  # a `git diff` would write the index
)
# Reading a repository fetches nothing: no protocol is called `none`.
GIT_READ_ENVIRONMENT = {"GIT_ALLOW_PROTOCOL": "none", "GIT_NO_LAZY_FETCH": "1"}


def python_name() -> str:
    """How a person starts Python 3 on this platform: an installer for Windows adds no `python3`."""

    return "python" if sys.platform == "win32" else "python3"


def script_command(script: Path) -> str:
    """The start of a command that runs this script of the running plugin."""

    return f'{python_name()} "{script.as_posix()}"'


def find_program(name: str) -> str | None:
    """`shutil.which` that, on Windows, looks only in the absolute folders of `PATH`."""

    if sys.platform != "win32":
        return shutil.which(name)
    extensions = [ext for ext in os.environ.get("PATHEXT", DEFAULT_PATHEXT).split(";") if ext]
    if name.lower().endswith(tuple(ext.lower() for ext in extensions)):
        extensions = [""]
    for entry in os.get_exec_path():
        folder = entry.strip('"')
        if not os.path.isabs(folder):
            continue
        for extension in extensions:
            candidate = os.path.join(folder, name + extension)
            if os.path.isfile(candidate):
                return candidate
    return None


def program(name: str) -> str:
    """What to start for `name`: on Windows its full path, elsewhere the name itself.

    Raises FileNotFoundError when Windows has no such program on `PATH`, as starting it would.
    """

    if sys.platform != "win32":
        return name
    found = find_program(name)
    if found is None:
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), name)
    return found


def read_git(root: Path, *args: str, **options: Any) -> subprocess.CompletedProcess[Any]:
    """Run one Git command that only reads."""

    return subprocess.run(
        [program("git"), *GIT_READ_OPTIONS, "-C", str(root), *args],
        check=False,
        stdin=subprocess.DEVNULL,
        env={**os.environ, **GIT_READ_ENVIRONMENT, **_filters_off(root, args)},
        **options,
    )


def _filters_off(root: Path, args: tuple[str, ...]) -> dict[str, str]:
    """Environment that switches off the content filters of the repository's own configuration.

    Only a `git diff` of the working tree runs them. A file they would change can then count as
    modified. Filters in the user's own configuration, such as Git LFS, keep running.
    """

    if args[:1] != ("diff",) or "--cached" in args:
        return {}
    listing = subprocess.run(
        [program("git"), "-C", str(root), "config", "--includes", "--show-scope", "--null",
         "--name-only", "--get-regexp", r"^filter\..*\.(clean|process|required)$"],
        check=False,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    fields = os.fsdecode(listing.stdout).split("\0")
    names = [
        name
        for scope, name in zip(fields[::2], fields[1::2])
        if scope in {"local", "worktree"}
    ]
    if not names:
        return {}
    count = os.environ.get("GIT_CONFIG_COUNT", "")
    first = int(count) if count.isdigit() else 0
    settings = {"GIT_CONFIG_COUNT": str(first + len(names))}
    for index, name in enumerate(names, first):
        settings[f"GIT_CONFIG_KEY_{index}"] = name
        settings[f"GIT_CONFIG_VALUE_{index}"] = "false" if name.endswith(".required") else ""
    return settings
