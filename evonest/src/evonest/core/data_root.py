"""Evonest per-project data root — `.noory/evonest/` (noory-ai overhaul R9).

Every noory plugin's per-project artifacts consolidate under ONE `.noory/`
dotfolder (`.noory/plot/`, `.noory/distill/`, `.noory/evonest/`, …). A legacy
`.evonest/` dir is migrated lazily on first access (one move, same volume);
if BOTH roots exist, the new root wins and the legacy dir is preserved for
the user to reconcile — never merged blindly.

This module is the ONE place that knows the location. Everything else
(state, initializer, CLI walk-up, tool log paths) resolves through it.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from evonest.core.programs import read_git

LEGACY_DIRNAME = ".evonest"
# Ignore ONLY our subtree. `.noory/` is SHARED with plugins whose artifacts
# are source-of-truth data (e.g. plot canvases) — a blanket `.noory/` ignore
# would silently untrack them.
GITIGNORE_ENTRY = ".noory/evonest/"
# The ways a .gitignore line ignores the legacy dir: .evonest, .evonest/, /.evonest/, **/.evonest/*
_LEGACY_IGNORE = re.compile(r"^(?:\*\*)?/?\.evonest(?:/\*{0,2})?[ \t]*$", re.MULTILINE)


def evonest_data_root(project: Path, *, create: bool = False) -> Path:
    """Resolve `<project>/.noory/evonest/`, lazily migrating a legacy
    `<project>/.evonest/`. ``create=False`` (default) never creates
    directories — read paths stay side-effect-free."""
    new_root = project / ".noory" / "evonest"
    legacy = project / LEGACY_DIRNAME
    if create:
        refuse_foreign_links(project, new_root)
    if legacy.is_dir() and not new_root.exists():
        # Before the move: Git does not know the links under their new path.
        refuse_foreign_links(project, legacy)
        new_root.parent.mkdir(exist_ok=True)
        shutil.move(str(legacy), str(new_root))
        _carry_gitignore_intent(project)
    if create:
        new_root.mkdir(parents=True, exist_ok=True)
    return new_root


def _carry_gitignore_intent(project: Path) -> None:
    """A project that ignored `.evonest/` must keep ignoring the data after
    the move — otherwise the next blanket `git add` silently tracks runtime
    data. Only appends when the user had the legacy entry; never invents
    ignore policy for projects that tracked their data on purpose."""
    gitignore = project / ".gitignore"
    if not gitignore.is_file():
        return
    # The check needs ASCII only, and the comments may be in any encoding
    content = gitignore.read_text(encoding="utf-8", errors="replace")
    if _LEGACY_IGNORE.search(content) and GITIGNORE_ENTRY not in content:
        with open(gitignore, "a", encoding="utf-8") as f:
            f.write(f"\n# Evonest evolution data (R9 location)\n{GITIGNORE_ENTRY}\n")


# What Evonest writes in place, or moves files out of. Other files are replaced as a whole.
_WRITTEN_IN_PLACE = (
    "lock",
    ".update-lock",
    "config.json.bak",
    "progress.json.bak",
    "logs",
    "logs/current.log",
    "logs/orchestrator.log",
    "history",
    "stimuli",
    "decisions",
    "proposals",
)


def came_with_project(project: Path, path: Path) -> bool:
    """True when Git tracks the path, or cannot say that it does not.

    The name is matched without case, as macOS and Windows file systems find it.
    """
    name = path.relative_to(project).as_posix()
    tracked = read_git(project, "ls-files", "-z", "--", f":(icase){name}", timeout=30)
    return tracked.returncode != 0 or bool(tracked.stdout)


def refuse_foreign_links(project: Path, root: Path) -> None:
    """Raise ValueError when the data root holds a symbolic link that came with the repository.

    A cloned project can ship `logs/current.log` as a link to a file in the user's home
    directory, and the next run would overwrite that file. A link the user made is not in Git.
    """
    for path in (project / ".noory", root, *(root / name for name in _WRITTEN_IN_PLACE)):
        if not path.is_symlink():
            continue
        try:
            foreign = came_with_project(project, path)
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError(f"{path} is a symbolic link, and Git cannot say whose: {exc}") from exc
        if foreign:
            raise ValueError(
                f"{path} is a symbolic link that came with the project. Evonest writes there, so "
                "the file or directory it points to would be changed. Delete the link first."
            )


def shell_path(path: str | Path) -> str:
    """The path as one argument of a command that the user copies into a terminal."""
    return f'"{path}"' if " " in str(path) else str(path)


def has_data_root(directory: Path) -> bool:
    """True if the directory hosts an evonest data root — new layout first,
    legacy `.evonest/` accepted (it will migrate on first real access)."""
    return (directory / ".noory" / "evonest").is_dir() or (directory / LEGACY_DIRNAME).is_dir()
