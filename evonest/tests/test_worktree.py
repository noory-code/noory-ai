"""Tests for core/worktree.py on real Git repositories."""

from __future__ import annotations

import sys
import threading
from pathlib import Path
from typing import Any

import pytest

from evonest.core import worktree

from .conftest import git, init_repository

MINE = "ONE\ntwo\nthree\n"  # app.py with the user's own uncommitted change


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_repository_problem(git_project: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    assert worktree.repository_problem(git_project) is None

    plain = tmp_path_factory.mktemp("plain")
    assert "Git repository" in str(worktree.repository_problem(plain))
    init_repository(plain)  # a repository without a commit has nothing to revert to
    assert "one commit" in str(worktree.repository_problem(plain))


def test_changed_files_include_new_files_and_leave_the_users_out(git_project: Path) -> None:
    _write(git_project / "notes.txt", "mine")
    checkpoint = worktree.create_checkpoint(git_project)
    _write(git_project / "app.py", "changed\n")
    _write(git_project / "새 폴더" / "시험 파일.py", "x\n")
    (git_project / "other.py").unlink()

    files = worktree.changed_files(git_project, checkpoint.known)
    assert files == ["app.py", "other.py", "새 폴더/시험 파일.py"]


def test_evonest_data_is_never_stashed_or_counted(git_project: Path) -> None:
    (git_project / ".gitignore").unlink()
    git(git_project, "add", "-A")
    git(git_project, "commit", "-q", "-m", "track the data")
    plan = git_project / ".noory" / "evonest" / "plan.md"
    progress = git_project / ".noory" / "evonest" / "progress.json"
    _write(plan, "the plan")
    _write(progress, '{"total_cycles": 9}')

    checkpoint = worktree.create_checkpoint(git_project)
    assert checkpoint.stash is None
    assert _read(plan) == "the plan"
    assert worktree.changed_files(git_project, checkpoint.known) == []

    # A project that keeps the data in Git still gets it committed with the improvement.
    _write(git_project / "app.py", "changed\n")
    worktree.commit(git_project, "fix: it", ["app.py"])
    assert git(git_project, "status", "--porcelain") == ""


def test_only_its_own_stash_entry_is_taken(git_project: Path) -> None:
    _write(git_project / "other.py", "older work\n")
    git(git_project, "stash", "push", "-q", "-m", "older")
    older = git(git_project, "rev-parse", "refs/stash")

    clean = worktree.create_checkpoint(git_project)
    assert clean.stash is None
    assert worktree.restore_checkpoint(git_project, clean) is None
    assert git(git_project, "stash", "list", "--format=%H") == older

    _write(git_project / "app.py", MINE)
    checkpoint = worktree.create_checkpoint(git_project)
    git(git_project, "stash", "store", "-m", "newer", older)  # someone stashed during the run
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    assert _read(git_project / "app.py") == MINE
    assert checkpoint.stash not in git(git_project, "stash", "list", "--format=%H").split()


def test_staged_and_unstaged_work_comes_back_as_it_was(git_project: Path) -> None:
    _write(git_project / "app.py", MINE)
    _write(git_project / "mine.py", "staged\n")
    git(git_project, "add", "app.py", "mine.py")
    _write(git_project / "other.py", "a\nb\nC\n")
    before = git(git_project, "status", "--porcelain")

    checkpoint = worktree.create_checkpoint(git_project)
    assert git(git_project, "status", "--porcelain") == ""
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    assert git(git_project, "status", "--porcelain") == before


def test_overlap_keeps_the_entry_and_a_clean_tree(git_project: Path) -> None:
    _write(git_project / "app.py", MINE)
    _write(git_project / "mine.py", "staged\n")
    git(git_project, "add", "mine.py")
    checkpoint = worktree.create_checkpoint(git_project)
    _write(git_project / "app.py", "uno\ntwo\nthree\n")
    worktree.commit(git_project, "fix: same line", ["app.py"])

    warning = worktree.restore_checkpoint(git_project, checkpoint)
    assert warning is not None and str(checkpoint.stash)[:12] in warning
    assert git(git_project, "status", "--porcelain") == ""
    assert _read(git_project / "app.py") == "uno\ntwo\nthree\n"
    assert git(git_project, "show", f"{checkpoint.stash}:app.py") == MINE.strip()
    assert git(git_project, "show", f"{checkpoint.stash}:mine.py") == "staged"


def test_revert_removes_new_files_but_they_can_be_fetched(git_project: Path) -> None:
    _write(git_project / "notes.txt", "mine")
    checkpoint = worktree.create_checkpoint(git_project)
    _write(git_project / "app.py", "changed\n")
    _write(git_project / "새 파일.py", "new\n")
    _write(git_project / "staged.py", "staged by the agent\n")
    git(git_project, "add", "staged.py")
    (git_project / "other.py").unlink()

    reverted = worktree.revert(git_project, checkpoint)
    assert git(git_project, "status", "--porcelain") == "?? notes.txt"
    assert _read(git_project / "app.py") == "one\ntwo\nthree\n"
    assert git(git_project, "stash", "list") == ""
    assert reverted is not None
    git(git_project, "stash", "apply", "-q", reverted)
    assert _read(git_project / "새 파일.py") == "new\n"

    assert worktree.revert(git_project, worktree.create_checkpoint(git_project)) is None


def test_commit_takes_only_the_given_files(git_project: Path) -> None:
    _write(git_project / "secret.env", "KEY=1")
    _write(git_project / "app.py", "changed\n")
    _write(git_project / "한글.py", "new\n")
    git(git_project, "rm", "-q", "other.py")
    changed = ["app.py", "other.py", "한글.py"]
    worktree.commit(git_project, 'fix: "quotes" and 한글', changed)
    shown = git(git_project, "-c", "core.quotepath=false", "show", "--name-only", "--format=%B")
    assert shown.startswith('fix: "quotes" and 한글\n\nCo-Authored-By: Evonest')
    assert shown.splitlines()[-3:] == changed
    assert git(git_project, "status", "--porcelain") == "?? secret.env"


def test_project_in_a_subdirectory_leaves_the_rest_of_the_repository_alone(
    tmp_path: Path,
) -> None:
    init_repository(tmp_path)
    package = tmp_path / "packages" / "one"
    _write(package / "app.py", "one\n")
    _write(tmp_path / "root.py", "root\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "start")
    _write(tmp_path / "root.py", "mine, staged\n")
    git(tmp_path, "add", "root.py")
    _write(package / "app.py", "mine\n")

    checkpoint = worktree.create_checkpoint(package)
    assert _read(tmp_path / "root.py") == "mine, staged\n"
    _write(package / "new.py", "x\n")
    assert worktree.changed_files(package, checkpoint.known) == ["new.py"]
    worktree.revert(package, checkpoint)
    assert not (package / "new.py").exists()
    _write(package / "new.py", "x\n")
    worktree.commit(package, "feat: new", ["new.py"])
    assert worktree.restore_checkpoint(package, checkpoint) is None

    assert git(tmp_path, "show", "--name-only", "--format=") == "packages/one/new.py"
    assert git(tmp_path, "diff", "--cached", "--name-only") == "root.py"
    assert _read(package / "app.py") == "mine\n"


def test_ignored_files_are_never_taken_for_new_ones(git_project: Path) -> None:
    """The user's own .gitignore change is set aside too, and Execute may edit that file."""
    ignore = git_project / ".gitignore"
    _write(git_project / "old.key", "KEY\n")
    _write(ignore, _read(ignore) + "*.key\n")
    git(git_project, "commit", "-q", "-a", "-m", "ignore keys")
    _write(git_project / "secret.env", "KEY\n")
    _write(ignore, _read(ignore) + "secret.env\n")

    checkpoint = worktree.create_checkpoint(git_project)
    _write(ignore, ".noory/evonest/\n")
    assert worktree.changed_files(git_project, checkpoint.known) == [".gitignore"]
    worktree.revert(git_project, checkpoint)
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    assert _read(git_project / "secret.env") == _read(git_project / "old.key") == "KEY\n"
    assert git(git_project, "status", "--porcelain") == "M .gitignore"


def test_an_untracked_file_the_agent_staged_is_not_a_change(git_project: Path) -> None:
    _write(git_project / "secret.env", "KEY\n")
    checkpoint = worktree.create_checkpoint(git_project)
    _write(git_project / "app.py", "changed\n")
    git(git_project, "add", "-A", "-f")
    files = worktree.changed_files(git_project, checkpoint.known)
    assert files == ["app.py"]
    worktree.commit(git_project, "fix: it", files)
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    assert git(git_project, "show", "--name-only", "--format=") == "app.py"
    assert git(git_project, "status", "--porcelain") == "?? secret.env"


def test_untracked_files_the_agent_deleted_or_edited(git_project: Path) -> None:
    _write(git_project / "notes" / "gone.txt", "mine")
    _write(git_project / "edited.txt", "mine")
    checkpoint = worktree.create_checkpoint(git_project)
    git(git_project, "clean", "-fdq", "notes")
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    assert _read(git_project / "notes" / "gone.txt") == "mine"
    assert worktree.leftovers(git_project) is None

    checkpoint = worktree.create_checkpoint(git_project)
    _write(git_project / "edited.txt", "agent")
    warning = worktree.restore_checkpoint(git_project, checkpoint)
    assert checkpoint.copies is not None and str(checkpoint.copies) in str(warning)
    assert _read(checkpoint.copies / "edited.txt") == "mine"
    assert str(checkpoint.copies.parent) in str(worktree.leftovers(git_project))


def test_staged_content_that_the_file_no_longer_has(git_project: Path) -> None:
    _write(git_project / "app.py", "staged\n")
    _write(git_project / "new.py", "staged\n")
    git(git_project, "add", "app.py", "new.py")
    _write(git_project / "app.py", "one\ntwo\nthree\n")
    (git_project / "new.py").unlink()
    before = git(git_project, "diff", "--cached")

    checkpoint = worktree.create_checkpoint(git_project)
    _write(git_project / "other.py", "changed\n")
    worktree.commit(git_project, "fix: it", ["other.py"])
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    assert git(git_project, "diff", "--cached") == before


def test_a_file_the_user_took_out_of_the_index(git_project: Path) -> None:
    git(git_project, "rm", "-q", "--cached", "app.py")
    _write(git_project / "app.py", "mine\n")
    before = git(git_project, "status", "--porcelain")
    checkpoint = worktree.create_checkpoint(git_project)
    _write(git_project / "app.py", "agent\n")
    assert worktree.changed_files(git_project, checkpoint.known) == ["app.py"]
    worktree.revert(git_project, checkpoint)
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    assert _read(git_project / "app.py") == "mine\n"
    assert git(git_project, "status", "--porcelain") == before


def test_a_lock_that_is_held_for_a_moment(git_project: Path) -> None:
    """As by an editor that refreshes its Git status."""
    _write(git_project / "app.py", MINE)
    checkpoint = worktree.create_checkpoint(git_project)
    lock = git_project / ".git" / "index.lock"
    lock.touch()
    timer = threading.Timer(0.5, lock.unlink)
    timer.start()
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    timer.join()
    assert _read(git_project / "app.py") == MINE


def test_a_filter_that_drops_content_does_not_drop_the_users(git_project: Path) -> None:
    """As a notebook filter does with outputs: the stash holds only what the filter lets through."""
    code = "import sys; [sys.stdout.write(x) for x in sys.stdin if x[:3] != 'OUT']"
    git(
        git_project,
        "config",
        "filter.strip.clean",
        f'"{Path(sys.executable).as_posix()}" -c "{code}"',
    )
    _write(git_project / ".gitattributes", "*.nb filter=strip\n")
    _write(git_project / "a.nb", "code\n")
    git(git_project, "add", ".")
    git(git_project, "commit", "-q", "-m", "notebook")
    _write(git_project / "a.nb", "new code\nOUT precious\n")

    checkpoint = worktree.create_checkpoint(git_project)
    assert _read(git_project / "a.nb") == "code\n"
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    assert _read(git_project / "a.nb") == "new code\nOUT precious\n"


def test_a_failed_restore_leaves_other_edits_alone(git_project: Path) -> None:
    """An edit from while the tests ran is in neither the commit nor the stash."""
    _write(git_project / "app.py", MINE)
    _write(git_project / "mine.py", "staged\n")
    git(git_project, "add", "mine.py")
    git(git_project, "update-index", "--assume-unchanged", ".gitignore")
    _write(git_project / ".gitignore", ".noory/evonest/\n# local\n")
    checkpoint = worktree.create_checkpoint(git_project)
    _write(git_project / "app.py", "uno\ntwo\nthree\n")
    worktree.commit(git_project, "fix: same line", ["app.py"])
    _write(git_project / "other.py", "late edit\n")
    _write(git_project / "mine.py", "late file\n")

    assert "git stash apply" in str(worktree.restore_checkpoint(git_project, checkpoint))
    assert _read(git_project / "other.py") == "late edit\n"
    assert _read(git_project / "mine.py") == "late file\n"
    assert _read(git_project / ".gitignore") == ".noory/evonest/\n# local\n"


def test_files_and_directories_that_swap(git_project: Path) -> None:
    _write(git_project / "pkg" / "a.py", "a\n")
    git(git_project, "add", ".")
    git(git_project, "commit", "-q", "-m", "package")

    def swap() -> None:
        (git_project / "app.py").unlink()
        _write(git_project / "app.py" / "x.py", "x\n")
        (git_project / "pkg" / "a.py").unlink()
        (git_project / "pkg").rmdir()
        _write(git_project / "pkg", "file\n")

    checkpoint = worktree.create_checkpoint(git_project)
    swap()
    files = worktree.changed_files(git_project, checkpoint.known)
    assert files == ["app.py", "app.py/x.py", "pkg", "pkg/a.py"]
    worktree.revert(git_project, checkpoint)
    assert git(git_project, "status", "--porcelain") == ""

    # The user's own: nothing is touched, because the directory holds files Git does not have.
    swap()
    before = git(git_project, "status", "--porcelain")
    with pytest.raises(worktree.GitError, match="app.py is a directory now"):
        worktree.create_checkpoint(git_project)
    assert git(git_project, "status", "--porcelain") == before

    worktree.commit(git_project, "refactor: swap", files)
    assert git(git_project, "status", "--porcelain") == ""


def test_repositories_inside_the_project(git_project: Path) -> None:
    def nested(name: str) -> Path:
        (git_project / name).mkdir()
        init_repository(git_project / name)
        _write(git_project / name / "file", "1\n")
        git(git_project / name, "add", ".")
        git(git_project / name, "commit", "-q", "-m", "one")
        return git_project / name

    module = nested("module")
    git(git_project, "-c", "advice.addEmbeddedRepo=false", "add", "module")
    git(git_project, "commit", "-q", "-m", "module")
    _write(module / "file", "2\n")
    git(module, "commit", "-q", "-a", "-m", "the user's")  # `git stash` cannot set this aside

    checkpoint = worktree.create_checkpoint(git_project)
    nested("clone")
    (git_project / "empty").mkdir()
    init_repository(git_project / "empty")
    _write(git_project / "app.py", "changed\n")
    assert worktree.changed_files(git_project, checkpoint.known) == ["app.py"]
    assert worktree.restore_checkpoint(git_project, checkpoint) is None
    assert _read(module / "file") == "2\n"


def test_an_unfinished_merge_is_refused(git_project: Path) -> None:
    git(git_project, "checkout", "-q", "-b", "side")
    _write(git_project / "other.py", "side\n")
    git(git_project, "commit", "-q", "-a", "-m", "side")
    git(git_project, "checkout", "-q", "main")
    git(git_project, "merge", "-q", "--no-ff", "--no-commit", "side")
    assert "a merge is in progress" in str(worktree.repository_problem(git_project))


# ── Pull requests ────────────────────────────────────────


@pytest.fixture
def stub_gh(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Replace `gh` by a stub that writes its arguments to the returned file."""
    record = tmp_path_factory.mktemp("gh") / "args.txt"
    real = worktree._run

    def run(project: Path, *cmd: str, **kwargs: Any) -> str:
        if cmd[0] != "gh":
            return real(project, *cmd, **kwargs)
        if "FAIL" in cmd[cmd.index("--title") + 1]:
            raise worktree.GitError("gh pr failed: not logged in")
        record.write_text("\n".join(cmd), encoding="utf-8")
        return "https://example.com/pull/1\n"

    monkeypatch.setattr(worktree, "_run", run)
    return record


@pytest.fixture
def origin(git_project: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    bare = tmp_path_factory.mktemp("origin.git")
    git(bare, "init", "-q", "--bare")
    git(git_project, "remote", "add", "origin", str(bare))
    git(git_project, "push", "-q", "-u", "origin", "main")
    return bare


def test_pull_request_leaves_the_user_on_their_branch(
    git_project: Path, origin: Path, stub_gh: Path
) -> None:
    head = git(git_project, "rev-parse", "HEAD")
    _write(git_project / "new.py", "x\n")
    said = worktree.open_pull_request(
        git_project, "feat: new\n\nbody", ["new.py"], "evonest/cycle-1-a b", "text"
    )
    assert said == "https://example.com/pull/1"
    assert git(git_project, "branch", "--show-current") == "main"
    assert git(git_project, "rev-parse", "HEAD") == head
    assert not (git_project / "new.py").exists()

    branch = git(origin, "for-each-ref", "--format=%(refname:short)", "refs/heads/evonest")
    assert branch.startswith("evonest/cycle-1-a-b-")
    assert git(origin, "show", f"{branch}:new.py") == "x"
    args = stub_gh.read_text(encoding="utf-8").splitlines()
    assert args[args.index("--title") + 1] == "feat: new"
    assert args[args.index("--base") + 1] == "main"
    assert args[args.index("--head") + 1] == branch


@pytest.mark.parametrize("remote", [False, True])
def test_failed_pull_request_never_lands_on_the_users_branch(
    git_project: Path, stub_gh: Path, remote: bool, request: pytest.FixtureRequest
) -> None:
    if remote:
        request.getfixturevalue("origin")
    head = git(git_project, "rev-parse", "HEAD")
    _write(git_project / "new.py", "x\n")
    said = worktree.open_pull_request(git_project, "feat: FAIL", ["new.py"], "evonest/x", "text")
    assert "No pull request was opened" in said
    assert git(git_project, "branch", "--show-current") == "main"
    assert git(git_project, "rev-parse", "HEAD") == head
    branch = git(git_project, "for-each-ref", "--format=%(refname:short)", "refs/heads/evonest")
    assert branch in said
    assert git(git_project, "show", f"{branch}:new.py") == "x"


def test_pull_request_whose_commit_fails_keeps_the_changes(
    git_project: Path, origin: Path, stub_gh: Path
) -> None:
    refuse_commits(git_project)
    _write(git_project / "new.py", "x\n")
    with pytest.raises(worktree.GitError, match="hook says no"):
        worktree.open_pull_request(git_project, "feat: new", ["new.py"], "evonest/x", "text")
    assert git(git_project, "branch", "--format=%(refname:short)") == "main"
    assert _read(git_project / "new.py") == "x\n"


def refuse_commits(project: Path) -> None:
    hook = project / ".git" / "hooks" / "pre-commit"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\necho 'hook says no' >&2\nexit 1\n", encoding="utf-8", newline="\n")
    hook.chmod(0o755)
