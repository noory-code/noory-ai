"""Git operations around an Execute phase.

Execute edits the user's working tree. This module keeps the user's own uncommitted work apart from
those edits: it sets that work aside before Execute, commits only what Execute changed, and puts the
work back afterwards, whatever happened in between.

The entries it makes are ordinary stash entries, but not made by `git stash push`: that also stores
what is staged outside the project, and stops halfway when a file became a directory. Here nothing
is taken out of the working tree before all of it is stored.

All paths are relative to the project directory, which can be a subdirectory of the repository.
"""

from __future__ import annotations

import contextlib
import filecmp
import logging
import os
import re
import shutil
import subprocess
import tempfile
import time
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from evonest.core.process_manager import hold_signals
from evonest.core.programs import program

logger = logging.getLogger("evonest")

_DATA_DIR = ".noory/evonest"
# Evonest's own files change during every run. Stashing them would take the plan away from Execute.
_PROJECT = ("--", ".", f":(exclude){_DATA_DIR}", ":(exclude).evonest")
# Not committed with the data: logs hold the output of commands, which can print a password.
_LOCAL_DATA = ("logs", "lock", ".update-lock")
_DIFF = ("diff", "--relative", "--no-renames", "--ignore-submodules=dirty")
_PATHS_FROM_STDIN = ("--pathspec-from-file=-", "--pathspec-file-nul")
# A commit runs the project's hooks, and a stash of a large tree is slow on a network disk.
_TIMEOUT = 600.0
# A larger file is not copied before Execute: every cycle would copy a user's data set again.
_COPY_LIMIT = 10_000_000
# Another operation owns the next commit while one of these is in the Git directory.
_IN_PROGRESS = {
    "MERGE_HEAD": "merge",
    "CHERRY_PICK_HEAD": "cherry-pick",
    "REVERT_HEAD": "revert",
    "rebase-merge": "rebase",
    "rebase-apply": "rebase",
    "BISECT_LOG": "bisect",
}


class GitError(RuntimeError):
    """A git or gh command failed. The message holds what it printed."""


@dataclass(frozen=True)
class Checkpoint:
    """What the repository held before Execute."""

    known: frozenset[str]  # untracked, ignored, and other files that are not Execute's changes
    stash: str | None  # commit id of the stash entry with the user's changes, if there were any
    head: str
    branch: str | None  # None on a detached HEAD
    copies: Path | None  # copies of the user's changed and untracked files, in the Git directory
    copied: tuple[str, ...]


def _run(project: Path, *cmd: str, input_text: str | None = None, index: Path | None = None) -> str:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}  # nobody is there to answer
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    # These run hooks or use the network, can take minutes, and leave nothing behind when killed.
    # Any other command is finished first: killed, it leaves a lock file that blocks the rest.
    slow = cmd[0] != "git" or "commit" in cmd or "push" in cmd
    for wait in (0.2, 0.5, 1.0, 2.0, None):
        try:
            with contextlib.nullcontext() if slow else hold_signals():
                result = subprocess.run(
                    [program(cmd[0]), *cmd[1:]],
                    input=input_text if input_text is not None else "",
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="surrogateescape",
                    cwd=str(project),
                    env=env,
                    timeout=_TIMEOUT,
                    start_new_session=not slow,  # out of reach of a Ctrl+C in the terminal
                )
        except (OSError, subprocess.SubprocessError) as exc:
            raise GitError(f"{' '.join(cmd[:2])}: {exc}") from exc
        # An editor that shows the Git status takes this lock for a moment, again and again.
        if result.returncode == 0 or wait is None or "index.lock" not in result.stderr:
            break
        time.sleep(wait)
    if result.returncode != 0:
        detail = (result.stderr.strip() or result.stdout.strip())[-500:]
        detail = detail.encode("utf-8", "replace").decode("utf-8")
        raise GitError(f"{' '.join(cmd[:2])} failed: {detail or f'exit code {result.returncode}'}")
    return result.stdout


def _git(
    project: Path, *args: str, input_text: str | None = None, index: Path | None = None
) -> str:
    return _run(project, "git", *args, input_text=input_text, index=index)


def _git_on(project: Path, files: Iterable[str], *args: str) -> None:
    """Run a git command on exactly these files, however they are named and however many."""
    if names := "".join(f"{f}\0" for f in files):
        _git(project, "--literal-pathspecs", *args, *_PATHS_FROM_STDIN, "--", input_text=names)


def _split(output: str) -> list[str]:
    return [name for name in output.split("\0") if name]


def _exists(path: Path) -> bool:
    return os.path.lexists(path)  # also a symbolic link to nowhere


def _in_commit(project: Path, files: Iterable[str]) -> list[str]:
    """Those of the files that the last commit has."""
    names = set(_split(_git(project, "ls-tree", "-r", "--name-only", "-z", "HEAD")))
    return [f for f in files if f in names]


@contextlib.contextmanager
def _index_of_head(project: Path) -> Iterator[Path]:
    """An index of its own that holds the last commit. What the user staged is not touched."""
    real = project / _git(project, "rev-parse", "--git-path", "index").rstrip("\n")
    with tempfile.TemporaryDirectory(prefix="evonest-") as directory:
        index = Path(directory) / "index"
        if real.exists():  # it knows which files are unchanged, so Git need not read them all
            shutil.copy2(real, index)
        _git(project, "read-tree", "--reset", "HEAD", index=index)
        yield index


def _add_from_disk(project: Path, files: Iterable[str], index: Path) -> None:
    """Record these files as they are on disk, deleted ones and executable bits included."""
    names = "".join(f"{f}\0" for f in files)
    options = ("--add", "--remove", "--replace", "-z", "--stdin")
    # safecrlf refuses some line endings. Nothing is lost by them here: the bytes stay on disk.
    _git(
        project,
        "-c",
        "core.safecrlf=false",
        "update-index",
        *options,
        input_text=names,
        index=index,
    )


def _store(project: Path, files: list[str], label: str) -> str | None:
    """Make a stash commit with these files, staged content included. None when it holds nothing."""
    head = _git(project, "rev-parse", "HEAD").strip()
    prefix = _git(project, "rev-parse", "--show-prefix").rstrip("\n")
    wanted = {prefix + f for f in files}
    staged = [
        entry
        for entry in _split(_git(project, "ls-files", "--stage", "--full-name", "-z"))
        if entry.split("\t", 1)[1] in wanted
    ]
    # `git add --intent-to-add`: in the index, but without content.
    intended = _split(
        _git(project, "diff", "--no-relative", "--name-only", "-z", "--diff-filter=A", "--", ".")
    )
    lines = [f"0 {'0' * len(head)}\t{name}" for name in wanted]
    lines += [entry for entry in staged if entry.split("\t", 1)[1] not in intended]

    def make(tree: str, *parents: str) -> str:
        options = [arg for parent in parents for arg in ("-p", parent)]
        author = ("-c", "user.name=Evonest", "-c", "user.email=noreply@evonest.dev")
        return _git(project, *author, "commit-tree", tree, *options, "-m", label).strip()

    with _index_of_head(project) as index:
        before = _git(project, "write-tree", index=index).strip()
        entries = "".join(f"{line}\0" for line in lines)
        _git(project, "update-index", "-z", "--index-info", input_text=entries, index=index)
        staged_tree = _git(project, "write-tree", index=index).strip()
        _add_from_disk(project, files, index)
        tree = _git(project, "write-tree", index=index).strip()
    if tree == staged_tree == before:
        return None
    return make(tree, head, make(staged_tree, head))


def _reset_files(project: Path, files: Iterable[str]) -> None:
    """Give these files the content of the last commit. Those it does not have are deleted."""
    files = list(files)
    try:
        for name in files:
            path = project / name
            if path.is_symlink() or path.is_file():
                path.unlink()
                for parent in path.relative_to(project).parents[:-1]:
                    try:
                        (project / parent).rmdir()
                    except OSError:
                        break  # not empty
    except OSError as exc:
        raise GitError(f"cannot remove a file: {exc}") from exc
    _git_on(project, files, "reset", "--quiet", "HEAD")
    _git_on(project, _in_commit(project, files), "checkout", "--quiet", "HEAD")


def _operation(project: Path) -> str | None:
    """The merge, rebase, or the like that is in progress."""
    directory = Path(_git(project, "rev-parse", "--absolute-git-dir").rstrip("\n"))
    return next((name for file, name in _IN_PROGRESS.items() if (directory / file).exists()), None)


def _branch(project: Path) -> str | None:
    try:
        return _git(project, "symbolic-ref", "--short", "--quiet", "HEAD").strip()
    except GitError:  # detached HEAD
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
    if operation := _operation(project):
        return f"a {operation} is in progress in {project}. Finish or abort it first."
    return None


def _untracked_files(project: Path, *options: str) -> list[str]:
    """Files that are not added to Git. A name that ends in a slash is a repository of its own."""
    return _split(_git(project, "ls-files", "--others", *options, "-z", *_PROJECT))


def changed_files(project: Path, known: Iterable[str] = ()) -> list[str]:
    """Files that differ from the last commit, new files included, except the known ones."""
    tracked = _split(_git(project, *_DIFF, "--name-only", "-z", "HEAD", *_PROJECT))
    new = [f for f in _untracked_files(project, "--exclude-standard") if not f.endswith("/")]
    return sorted({*tracked, *new}.difference(known))


def create_checkpoint(project: Path) -> Checkpoint:
    """Set the user's uncommitted changes aside in the stash and note what else is theirs."""
    head = _git(project, "rev-parse", "HEAD").strip()
    # Ignored files too: they show up as new when a .gitignore changes, the user's own included.
    others = _untracked_files(project)
    untracked = [f for f in _untracked_files(project, "--exclude-standard") if f[-1] != "/"]
    mine = _split(_git(project, *_DIFF, "--name-only", "-z", "HEAD", *_PROJECT))
    mine += _split(_git(project, *_DIFF, "--cached", "--name-only", "-z", "HEAD", *_PROJECT))
    mine = sorted(set(mine))
    for name in _in_commit(project, mine):
        path = project / name
        if path.is_dir() and not path.is_symlink() and not (path / ".git").exists():
            raise GitError(f"{name} is a directory now. Commit or stash that change first")
        if any(p.is_symlink() or p.is_file() for p in path.parents if p.is_relative_to(project)):
            raise GitError(f"the directory of {name} is a file now. Commit or stash that first")

    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S-%f")
    label = f"evonest-checkpoint-{stamp}"
    stash = _store(project, mine, label) if mine else None
    copies, copied = _copy_files(project, [*mine, *untracked], stamp)
    if stash:
        _git(project, "stash", "store", "--message", label, stash)
        try:
            _reset_files(project, mine)
        except GitError as exc:
            raise GitError(f"{exc}. All of it is in the stash: {stash[:12]}") from exc
    # Some changes cannot be set aside, such as another commit checked out in a submodule.
    known = frozenset({*others}.difference(mine).union(changed_files(project)))
    return Checkpoint(known, stash, head, _branch(project), copies, copied)


def _backups(project: Path) -> Path:
    directory = _git(project, "rev-parse", "--absolute-git-dir").rstrip("\n")
    return Path(directory) / "evonest" / project.resolve().name


def _copy_files(project: Path, files: list[str], stamp: str) -> tuple[Path | None, tuple[str, ...]]:
    """Copy files to the Git directory.

    The stash holds no untracked files, and a file only as the project's filters let it through.
    """
    target = _backups(project) / stamp
    copied = []
    for name in files:
        source = project / name
        try:
            if source.lstat().st_size > _COPY_LIMIT or source.is_dir() and not source.is_symlink():
                continue
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target / name, follow_symlinks=False)
        except FileNotFoundError:
            continue  # deleted by the user
        except OSError as exc:
            logger.warning("Not copied before Execute: %s", exc)
            continue
        copied.append(name)
    return (target if copied else None), tuple(copied)


def _same(one: Path, other: Path) -> bool:
    if one.is_symlink() or other.is_symlink():
        return one.is_symlink() and other.is_symlink() and one.readlink() == other.readlink()
    return one.is_file() and filecmp.cmp(one, other, shallow=False)


def leftovers(project: Path) -> str | None:
    """Say where the user's files are when an earlier run could not put them back."""
    directory = _backups(project)
    if not directory.is_dir() or not any(directory.iterdir()):
        return None
    return (
        "an earlier change did not put everything back. Your files from before it are in "
        f"{directory}, and `git stash list` may have an evonest-checkpoint entry. "
        "Delete that directory when you have what you need"
    )


def outlasting(project: Path) -> dict[str, object]:
    """What can run commands later and is not part of a commit or a revert, by name."""
    found: dict[str, object] = {}
    hooks = project / _git(project, "rev-parse", "--git-path", "hooks").rstrip("\n")
    files = [project / _DATA_DIR / "config.json", *(hooks.iterdir() if hooks.is_dir() else ())]
    for path in files:
        with contextlib.suppress(OSError):
            found[str(path)] = path.read_bytes()
    settings = _split(_git(project, "config", "--local", "--list", "-z"))
    # Tracking a branch is part of ordinary work.
    found["the Git settings (git config --local --list)"] = sorted(
        entry for entry in settings if not entry.startswith("branch.")
    )
    return found


def outlasting_changes(project: Path, before: dict[str, object]) -> str | None:
    """Name what `outlasting` found changed since then."""
    after = outlasting(project)
    names = sorted(n for n in {*before, *after} if before.get(n) != after.get(n))
    if not names:
        return None
    return (
        f"changed while the agent worked: {', '.join(names)}. They can run commands later and stay "
        "as they are, also when the change was reverted. Look at them if it was not you"
    )


def disturbance(project: Path, checkpoint: Checkpoint) -> str | None:
    """Say what happened to the repository since the checkpoint that makes it unsafe to commit.

    The agent can run git itself, and the user can work in another terminal.
    """
    if operation := _operation(project):
        return f"a {operation} was started. `git status` says how to abort it"
    branch, head = _branch(project), _git(project, "rev-parse", "HEAD").strip()
    if branch != checkpoint.branch:
        return f"another branch was checked out ({branch or head[:12]})"
    if head != checkpoint.head:
        return (
            f"the last commit is {head[:12]} and was {checkpoint.head[:12]}. "
            f"To go back to it: git reset --keep {checkpoint.head[:12]}"
        )
    if checkpoint.stash and checkpoint.stash not in _stash_entries(project):
        # Popped: then the user's changes are mixed with Execute's.
        return "the stash entry with your uncommitted changes was taken out"
    return None


def _stash_entries(project: Path) -> list[str]:
    return _git(project, "stash", "list", "--format=%H").split()


def restore_checkpoint(project: Path, checkpoint: Checkpoint) -> str | None:
    """Put the user's changes back. Returns a warning when something had to stay elsewhere."""
    # What the agent staged is not the user's.
    _git(project, "reset", "--quiet", "HEAD", "--", ".")
    warnings = _return_to_branch(project, checkpoint)
    if not warnings:
        warnings = _restore_changes(project, checkpoint)
    elif checkpoint.stash:
        warnings.append(f"your uncommitted changes are in the stash: {checkpoint.stash[:12]}")
    warnings += _check_copies(project, checkpoint)
    if checkpoint.copies and not warnings:
        shutil.rmtree(checkpoint.copies, ignore_errors=True)
        with contextlib.suppress(OSError):
            checkpoint.copies.parent.rmdir()
    return "; ".join(warnings) or None


def _return_to_branch(project: Path, checkpoint: Checkpoint) -> list[str]:
    branch = _branch(project)
    if branch == checkpoint.branch:
        return []
    target = [checkpoint.branch] if checkpoint.branch else ["--detach", checkpoint.head]
    try:
        _git(project, "checkout", "--quiet", *target, "--")
    except GitError as exc:
        return [f"you are on {branch or 'a detached HEAD'} now, not on {target[-1]} ({exc})"]
    return []


def _restore_changes(project: Path, checkpoint: Checkpoint) -> list[str]:
    stash = checkpoint.stash
    if stash is None:
        return []
    names = (*_DIFF, "--name-only", "-z")
    files = _split(_git(project, *names, f"{stash}^1", stash))
    files += _split(_git(project, *names, f"{stash}^1", f"{stash}^2"))
    # A failed `stash apply` leaves conflict markers, but never touches a file that has changes.
    dirty = set(_split(_git(project, *names, "HEAD", "--")))
    committed = set(_in_commit(project, files))
    clean = {f for f in files if f not in dirty and (f in committed or not _exists(project / f))}
    for options in (("--index",), ()):  # --index also restores what was staged
        try:
            _git(project, "stash", "apply", "--quiet", *options, stash)
            break
        except GitError as exc:
            logger.warning("%s", exc)
            _reset_files(project, clean)
    else:
        return [
            "your uncommitted changes overlap other changes, so they stay in the stash. "
            f"Restore them with: git stash apply {stash[:12]}"
        ]
    entries = _stash_entries(project)
    if stash in entries:
        _git(project, "stash", "drop", "--quiet", f"stash@{{{entries.index(stash)}}}")
    # A filter or a line ending conversion may have changed the bytes on the way through Git.
    differ = set(_split(_git(project, *names, stash)))
    for name in set(files).intersection(checkpoint.copied) - differ:
        if checkpoint.copies and not _same(project / name, checkpoint.copies / name):
            shutil.copy2(checkpoint.copies / name, project / name, follow_symlinks=False)
    return []


def _check_copies(project: Path, checkpoint: Checkpoint) -> list[str]:
    """Bring back the user's untracked files that are gone, and name those that were edited."""
    edited = []
    for name in sorted(checkpoint.known.intersection(checkpoint.copied)):
        assert checkpoint.copies is not None
        copy, path = checkpoint.copies / name, project / name
        if _exists(path):
            if not _same(path, copy):
                edited.append(name)
            continue
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(copy, path, follow_symlinks=False)
        except OSError:  # a file is where its directory was
            edited.append(name)
    if not edited:
        return []
    names = ", ".join(edited[:5]) + (f" and {len(edited) - 5} more" if len(edited) > 5 else "")
    return [
        f"untracked files of yours changed during the run ({names}). "
        f"What they held before is in {checkpoint.copies}"
    ]


def revert(project: Path, checkpoint: Checkpoint, *, keep: bool = False) -> str | None:
    """Take Execute's changes, new files included, out of the working tree.

    Returns the id of a stash commit that holds them, or None when there were none. Without `keep`
    it is not in the stash list, and Git deletes it some weeks later.
    """
    files = changed_files(project, checkpoint.known)
    if not files:
        return None
    label = f"evonest-reverted-{datetime.now(UTC).strftime('%Y%m%d-%H%M%S')}"
    reverted = _store(project, files, label)
    if reverted and keep:
        _git(project, "stash", "store", "--message", label, reverted)
    _reset_files(project, files)
    return reverted


def commit(project: Path, message: str, files: list[str], *, with_data: bool = True) -> None:
    """Commit exactly these files.

    A project that keeps Evonest's data in Git gets the data committed too, unless with_data is off.
    """
    paths = list(files)
    if with_data and _git(project, "ls-tree", "HEAD", "--", f"{_DATA_DIR}/"):
        data = ("--", _DATA_DIR, *(f":(exclude){_DATA_DIR}/{name}" for name in _LOCAL_DATA))
        _git(project, "add", "--all", *data)
        paths += _split(_git(project, *_DIFF, "--cached", "--name-only", "-z", "HEAD", *data))
    full = f"{message}\n\nCo-Authored-By: Evonest <noreply@evonest.dev>"
    with _index_of_head(project) as index:
        _add_from_disk(project, paths, index)
        _git(project, "commit", "--quiet", "-m", full, index=index)
    try:
        _git(project, "reset", "--quiet", "HEAD", "--", ".")
    except GitError as exc:  # the commit is made, so this is not a failure to commit
        logger.warning("%s", exc)


def open_pull_request(project: Path, message: str, files: list[str], branch: str, body: str) -> str:
    """Commit the files on a new branch, push it, open a pull request, and go back.

    Returns what to tell the user. The commit never lands on the branch the user is on: when the
    push or the pull request fails, it stays on the new branch.

    Raises:
        GitError: when there is no commit. The changes are still in the working tree then.
    """
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    branch = re.sub(r"[^\w./-]+|\.{2,}|\.(?=/|$)", "-", f"{branch}-{stamp}")
    base = _branch(project)
    back = base or _git(project, "rev-parse", "HEAD").strip()

    _git(project, "checkout", "--quiet", "-b", branch)
    try:
        # Evonest's data stays out: going back would take this run's progress away again.
        commit(project, message, files, with_data=False)
    except BaseException:  # also when the run is stopped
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
