"""Git operations around an Execute phase.

Execute edits the user's working tree. This module keeps the user's own uncommitted work apart from
those edits: it sets that work aside before Execute, commits only what Execute changed, and puts the
work back afterwards, whatever happened in between.

All paths are relative to the project directory, which can be a subdirectory of the repository.
"""

from __future__ import annotations

import logging
import os
import re
import subprocess
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

logger = logging.getLogger("evonest")

_DATA_DIR = ".noory/evonest"
# Evonest's own files change during every run. Stashing them would take the plan away from Execute.
_PROJECT = ("--", ".", f":(exclude){_DATA_DIR}", ":(exclude).evonest")
_DIFF = ("diff", "--relative", "--no-renames", "--ignore-submodules=dirty")
_PATHS_FROM_STDIN = ("--pathspec-from-file=-", "--pathspec-file-nul")
# A commit runs the project's hooks, and a stash of a large tree is slow on a network disk.
_TIMEOUT = 600.0


class GitError(RuntimeError):
    """A git or gh command failed. The message holds what it printed."""


@dataclass(frozen=True)
class Checkpoint:
    """What the working tree held before Execute."""

    untracked: frozenset[str]  # files the user had not added to Git
    stash: str | None  # commit id of the stash entry with the user's changes, if there were any


def _run(project: Path, *cmd: str, input_text: str | None = None) -> str:
    try:
        result = subprocess.run(
            cmd,
            input=input_text if input_text is not None else "",
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="surrogateescape",
            cwd=str(project),
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},  # nobody is there to answer
            timeout=_TIMEOUT,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise GitError(f"{' '.join(cmd[:2])}: {exc}") from exc
    if result.returncode != 0:
        detail = (result.stderr.strip() or result.stdout.strip())[-500:]
        detail = detail.encode("utf-8", "replace").decode("utf-8")
        raise GitError(f"{' '.join(cmd[:2])} failed: {detail or f'exit code {result.returncode}'}")
    return result.stdout


def _git(project: Path, *args: str, input_text: str | None = None) -> str:
    return _run(project, "git", *args, input_text=input_text)


def _git_on(project: Path, files: Iterable[str], *args: str) -> str:
    """Run a git command on exactly these files, however they are named and however many."""
    return _git(
        project,
        "--literal-pathspecs",
        *args,
        *_PATHS_FROM_STDIN,
        input_text="".join(f"{f}\0" for f in files),
    )


def _stage(project: Path, files: Iterable[str]) -> None:
    """Add these files to the index, whatever Execute staged itself.

    A deleted file stays in the index: `stash push` and `commit` find a path by its index entry, and
    take the deletion from the working tree.
    """
    _git(project, "reset", "--quiet", "HEAD", *_PROJECT)
    present = [f for f in files if (project / f).is_symlink() or (project / f).exists()]
    if present:
        _git_on(project, present, "add")


def _split(output: str) -> list[str]:
    return [name for name in output.split("\0") if name]


def _stash_top(project: Path) -> str | None:
    try:
        return _git(project, "rev-parse", "--verify", "--quiet", "refs/stash").strip()
    except GitError:
        return None


def repository_problem(project: Path) -> str | None:
    """Say why Execute cannot run here, or None when it can."""
    try:
        _git(project, "rev-parse", "--verify", "--quiet", "HEAD")
    except GitError:
        return (
            f"{project} is not in a Git repository with at least one commit. "
            "Evonest needs one to deliver its changes and to revert them."
        )
    return None


def untracked_files(project: Path) -> list[str]:
    """Files that are neither added to Git nor ignored."""
    return _split(_git(project, "ls-files", "--others", "--exclude-standard", "-z", *_PROJECT))


def changed_files(project: Path, known_untracked: Iterable[str] = ()) -> list[str]:
    """Files that differ from the last commit, new files included, except the known ones."""
    tracked = _split(_git(project, *_DIFF, "--name-only", "-z", "HEAD", *_PROJECT))
    known = set(known_untracked)
    return sorted({*tracked, *(f for f in untracked_files(project) if f not in known)})


def create_checkpoint(project: Path) -> Checkpoint:
    """Set the user's uncommitted changes aside in the stash and note their untracked files."""
    untracked = frozenset(untracked_files(project))
    if not _git(project, *_DIFF, "--name-only", "-z", "HEAD", *_PROJECT):
        return Checkpoint(untracked, None)
    before = _stash_top(project)
    ts = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    _git(project, "stash", "push", "--quiet", "-m", f"evonest-checkpoint-{ts}", *_PROJECT)
    after = _stash_top(project)
    return Checkpoint(untracked, after if after != before else None)


def restore_checkpoint(project: Path, checkpoint: Checkpoint) -> str | None:
    """Put the user's changes back. Returns a warning when they had to stay in the stash.

    Only the entry this checkpoint made is taken: other entries are the user's.
    """
    if checkpoint.stash is None:
        return None
    entries = _git(project, "stash", "list", "--format=%H").split()
    if checkpoint.stash not in entries:
        return f"your uncommitted changes are not in the stash any more ({checkpoint.stash})"
    entry = f"stash@{{{entries.index(checkpoint.stash)}}}"
    for options in (("--index",), ()):  # --index also restores what was staged
        try:
            _git(project, "stash", "pop", "--quiet", *options, entry)
            return None
        except GitError as exc:
            logger.warning("%s", exc)
            _undo_partial_pop(project, checkpoint.stash)
    return (
        "your uncommitted changes overlap the changes Evonest made, so they stay in the stash. "
        f"Restore them with: git stash apply {checkpoint.stash[:12]}"
    )


def _undo_partial_pop(project: Path, stash: str) -> None:
    """Remove conflict markers and files a failed pop left. The stash still holds all of it."""
    added = _split(
        _git(
            project,
            *_DIFF,
            "--name-only",
            "-z",
            "--diff-filter=A",
            f"{stash}^1",
            stash,
            *_PROJECT,
        )
    )
    in_commit = set(_split(_git(project, "ls-tree", "-r", "--name-only", "-z", "HEAD")))
    in_index = set(_split(_git(project, "ls-files", "-z", *_PROJECT)))
    _git(project, "reset", "--quiet", "HEAD", *_PROJECT)
    _git(project, "checkout", "--quiet", "HEAD", *_PROJECT)
    for name in added:
        if name in in_index and name not in in_commit:
            (project / name).unlink(missing_ok=True)


def revert(project: Path, checkpoint: Checkpoint, *, keep: bool = False) -> str | None:
    """Take Execute's changes, new files included, out of the working tree.

    Returns the id of the stash commit that holds them, or None when there were none. Without `keep`
    the stash entry is dropped, and Git deletes that commit some weeks later.
    """
    files = changed_files(project, checkpoint.untracked)
    if not files:
        return None
    _stage(project, files)
    before = _stash_top(project)
    ts = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    _git_on(project, files, "stash", "push", "--quiet", "-m", f"evonest-reverted-{ts}")
    after = _stash_top(project)
    if after is None or after == before:
        # Added and undone again: nothing to keep, only the index to clean.
        _git(project, "reset", "--quiet", "HEAD", *_PROJECT)
        return None
    if not keep:
        _git(project, "stash", "drop", "--quiet", "stash@{0}")
    return after


def commit(project: Path, message: str, files: list[str], *, with_data: bool = True) -> None:
    """Commit exactly these files.

    A project that keeps Evonest's data in Git gets the data committed too, unless with_data is off.
    """
    paths = list(files)
    if with_data and _git(project, "ls-files", "-z", "--", _DATA_DIR):
        _git(project, "add", "--all", "--", _DATA_DIR)
        paths += _split(
            _git(project, *_DIFF, "--cached", "--name-only", "-z", "HEAD", "--", _DATA_DIR)
        )
    _stage(project, files)
    full = f"{message}\n\nCo-Authored-By: Evonest <noreply@evonest.dev>"
    _git_on(project, paths, "commit", "--quiet", "-m", full)


def open_pull_request(project: Path, message: str, files: list[str], branch: str, body: str) -> str:
    """Commit the files on a new branch, push it, open a pull request, and go back.

    Returns what to tell the user. The commit never lands on the branch the user is on: when the
    push or the pull request fails, it stays on the new branch.

    Raises:
        GitError: when there is no commit. The changes are still in the working tree then.
    """
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    branch = re.sub(r"[^\w./-]+|\.{2,}|\.(?=/|$)", "-", f"{branch}-{stamp}")
    try:
        base: str | None = _git(project, "symbolic-ref", "--short", "--quiet", "HEAD").strip()
        back = base or ""
    except GitError:  # detached HEAD
        base = None
        back = _git(project, "rev-parse", "HEAD").strip()

    _git(project, "checkout", "--quiet", "-b", branch)
    try:
        # Evonest's data stays out: going back would take this run's progress away again.
        commit(project, message, files, with_data=False)
    except GitError:
        _git(project, "checkout", "--quiet", back)
        _git(project, "branch", "--quiet", "-D", branch)
        raise
    try:
        _git(project, "push", "--quiet", "-u", "origin", branch)
        title = message.splitlines()[0]
        create = ["gh", "pr", "create", "--title", title, "--body", body, "--head", branch]
        if base:
            create += ["--base", base]
        return _run(project, *create).strip()
    except GitError as exc:
        logger.warning("Pull request not opened: %s", exc)
        return f"No pull request was opened ({exc}). The commit is on the local branch {branch}."
    finally:
        try:
            _git(project, "checkout", "--quiet", back)
        except GitError as exc:
            logger.warning("Still on branch %s: %s", branch, exc)
