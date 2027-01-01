"""The one way to reach a folder or file under `.stage/.runtime/`.

`.stage/.runtime/` is machine state, but a repository can carry entries at that path, and
hooks read, write, and delete there without the user asking. Every hook therefore takes
its runtime paths from here:

- `runtime_dir` returns a runtime folder only when `.runtime` and each folder below it is
  a real directory, never a link.
- `is_plain_file` and `is_writable_slot` say the same of one file inside that folder.

`.stage` itself may be a link, because a project may keep its Stage tree elsewhere. A link
that stays inside the project is followed. A link that leaves the project is followed only
when git does not track it, so a tree arriving with a repository never points a hook
outside it.

A refused path returns None and the caller carries on without that feature;
`runtime_refusal` holds the sentence to show the user.
"""

# The hook must run wherever `python3` points on a host machine (3.9+).
from __future__ import annotations

import functools
import os
import stat
import subprocess
from pathlib import Path

from stage_programs import read_git

RUNTIME_DIR_NAME = ".runtime"
GIT_TIMEOUT_SECONDS = 5
# Windows: a symlink and a junction are reparse points whose tag has the "name surrogate"
# bit set. Other reparse points (a cloud-storage placeholder) hold their own content.
REPARSE_NAME_SURROGATE_BIT = 0x20000000


def is_link_stat(info: os.stat_result) -> bool:
    """True when an `lstat` result describes a symlink or a Windows junction."""

    if stat.S_ISLNK(info.st_mode):
        return True
    return bool(getattr(info, "st_reparse_tag", 0) & REPARSE_NAME_SURROGATE_BIT)


def real_path(path: str | Path) -> Path:
    """The absolute path behind every link, for any text a command can hold.

    Use this for a path from a command or a setting: `Path.resolve` raises on a link loop, and
    Python 3.9 on Windows raises for a name such as `*` that no file there can have. A hook that
    raises refuses nothing.
    """

    path = Path(path)
    try:
        return Path(os.path.realpath(path))
    except OSError:
        if path.parent == path:
            return path
        # The links before the name that cannot be looked up still count.
        parent = real_path(path.parent)
        joined = parent.parent if path.name == ".." else parent / path.name
        return joined if joined == path else real_path(joined)


def is_link(path: Path) -> bool:
    """True when the entry `path` names is a link, whether or not its target exists."""

    try:
        return is_link_stat(path.lstat())
    except OSError:
        return False


def is_plain_file(path: Path) -> bool:
    """True when the entry `path` names is a regular file and not a link to one."""

    try:
        info = path.lstat()
    except OSError:
        return False
    return stat.S_ISREG(info.st_mode) and not is_link_stat(info)


def is_writable_slot(path: Path) -> bool:
    """True when writing `path` creates or replaces that entry and nothing behind a link."""

    try:
        info = path.lstat()
    except FileNotFoundError:
        return True
    except OSError:
        return False
    return stat.S_ISREG(info.st_mode) and not is_link_stat(info)


def _inside(path: Path, folder: Path) -> bool:
    try:
        path.relative_to(folder)
    except ValueError:
        return False
    return True


@functools.lru_cache(maxsize=None)
def _git_may_track_stage_link(project_root: Path, link_target: str) -> bool:
    """Whether git tracks the `.stage` link, answering True when git cannot say.

    `link_target` only keys the cache: a link that changed is asked about again. The name
    is matched without case, as macOS and Windows filesystems find it.
    """

    del link_target
    if not any((folder / ".git").exists() for folder in (project_root, *project_root.parents)):
        return False
    try:
        result = read_git(
            project_root, "ls-files", "-z", "--", ":(icase).stage",
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=GIT_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.TimeoutExpired):
        return True
    return result.returncode != 0 or bool(result.stdout)


def _stage_root_refusal(stage_root: Path) -> str:
    if not is_link(stage_root):
        return ""
    try:
        project_root = stage_root.parent.resolve()
        target = stage_root.resolve()
        link_target = str(stage_root.readlink())
    except (OSError, RuntimeError):  # RuntimeError = symlink loop on Python 3.9
        return "`.stage` is a link that cannot be followed"
    if _inside(target, project_root):
        return ""
    if _git_may_track_stage_link(project_root, link_target):
        return (
            "`.stage` is a link out of the project that git tracks or cannot rule out; "
            "Stage follows such a link only when git does not track it"
        )
    return ""


def _walk(stage_root: Path, parts: tuple[str, ...], create: bool) -> tuple[Path | None, str]:
    """(folder, refusal). A folder that does not exist gives (None, "")."""

    refusal = _stage_root_refusal(stage_root)
    if refusal:
        return None, refusal
    folder = stage_root
    shown = ".stage"
    for part in (RUNTIME_DIR_NAME, *parts):
        folder = folder / part
        shown = f"{shown}/{part}"
        try:
            info = folder.lstat()
        except FileNotFoundError:
            if not create:
                return None, ""
            folder.mkdir(exist_ok=True)
            info = folder.lstat()
        except OSError:
            return None, f"`{shown}` cannot be read"
        if is_link_stat(info) or not stat.S_ISDIR(info.st_mode):
            return None, f"`{shown}` is not a real folder; remove it and Stage makes its own"
    return folder, ""


def runtime_dir(stage_root: Path, *parts: str, create: bool = False) -> Path | None:
    """The runtime folder named by `parts`, or None when it is missing or refused.

    With `create`, missing folders are made one level at a time; a failed mkdir raises
    OSError as `Path.mkdir` does.
    """

    return _walk(stage_root, parts, create)[0]


def runtime_refusal(stage_root: Path, *parts: str) -> str:
    """Why `runtime_dir` refuses this folder, or "" when it is usable or just missing."""

    return _walk(stage_root, parts, False)[1]


def runtime_files(stage_root: Path, name: str, pattern: str) -> list[Path]:
    """The regular files of one runtime folder that match `pattern`, sorted by name."""

    folder = runtime_dir(stage_root, name)
    if folder is None:
        return []
    try:
        return sorted(path for path in folder.glob(pattern) if is_plain_file(path))
    except OSError:
        return []
