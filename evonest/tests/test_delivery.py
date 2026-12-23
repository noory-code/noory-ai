"""Execute → Verify → deliver on real Git repositories, with a stubbed agent."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

from evonest import server  # noqa: F401  registers the tools, which import it in turn
from evonest.core import process_manager, worktree
from evonest.core.claude_runner import EXECUTE_TOOLS, ClaudeResult
from evonest.core.improve import run_improve, select_proposal, sort_by_priority
from evonest.core.lock import EvonestLock
from evonest.core.orchestrator import run_analyze, run_cycles
from evonest.core.state import ProjectState

from .conftest import git
from .test_worktree import refuse_commits

START = "one\ntwo\nthree\n"
MINE = "one\ntwo\nTHREE\n"  # the user's own uncommitted change to app.py
AGENT = "ONE\ntwo\nthree\n"  # what Execute writes to app.py
BOTH = "ONE\ntwo\nTHREE\n"

OBSERVED = json.dumps({"improvements": [{"title": "Fix it", "category": "bug"}]})
PLANNED = json.dumps(
    {"selected_improvement": {"title": "Fix it"}, "plan": {"commit_message": 'fix: say "one"'}}
)
Edit = Callable[[Path], object]


def _edit_app(project: Path) -> None:
    (project / "app.py").write_text(AGENT, encoding="utf-8", newline="\n")


def _add_file(project: Path) -> None:
    (project / "test_new.py").write_text("x = 1\n", encoding="utf-8")


def _agent(
    project: Path, edit: Edit, *, execute: ClaudeResult | None = None, observe_ok: bool = True
) -> object:
    """A stand-in for the agent: answers Observe and Plan, and edits the project on Execute."""

    def run(prompt: str, **kwargs: object) -> ClaudeResult:
        if kwargs["allowed_tools"] == EXECUTE_TOOLS:
            edit(project)
            return execute or ClaudeResult(output="done", exit_code=0, success=True)
        if "Plan Phase" in prompt[:40]:
            return ClaudeResult(output=PLANNED, exit_code=0, success=True)
        if not observe_ok:
            return ClaudeResult(output="", exit_code=1, success=False, stderr="no login")
        return ClaudeResult(output=f"```json\n{OBSERVED}\n```", exit_code=0, success=True)

    return patch("evonest.core.phases.claude_runner.run", side_effect=run)


def _verify_with(project: Path, code: str) -> None:
    config = {"verify": {"test": f'"{Path(sys.executable).as_posix()}" -c "{code}"'}}
    path = project / ".noory" / "evonest" / "config.json"
    path.write_text(json.dumps(config), encoding="utf-8")


def _set(project: Path, key: str, value: object) -> None:
    path = project / ".noory" / "evonest" / "config.json"
    path.write_text(json.dumps({key: value}), encoding="utf-8")


def _propose(project: Path, title: str = "Handle Empty Input") -> str:
    body = f"# Proposal: {title}\n\n**Priority**: high  \n\n## Description\n\nText.\n"
    return Path(ProjectState(project).add_proposal(body, title=title)).name


def _subject(project: Path) -> str:
    return git(project, "log", "-1", "--format=%s")


async def _evolve(project: Path, edit: Edit = _edit_app, **kwargs: object) -> str:
    with _agent(project, edit):  # type: ignore[attr-defined]
        return await run_cycles(str(project), cycles=1, no_meta=True, no_scout=True, **kwargs)  # type: ignore[arg-type]


async def _improve(project: Path, edit: Edit = _edit_app, **kwargs: object) -> str:
    with _agent(project, edit, **kwargs):  # type: ignore[attr-defined, arg-type]
        return await run_improve(str(project))


@pytest.mark.asyncio
async def test_evolve_says_why_its_changes_were_reverted(git_project: Path) -> None:
    _verify_with(git_project, "raise SystemExit(1)")
    assert (await _evolve(git_project)).startswith("Error: tests: FAILED\n")

    # The first cycle passes, the second does not.
    _verify_with(git_project, "import sys; sys.exit(len(open('app.py').read()) > 50)")

    def edit(project: Path) -> None:
        with (project / "app.py").open("a", encoding="utf-8") as file:
            file.write("# a line of 25 characters\n")

    with _agent(git_project, edit):  # type: ignore[attr-defined]
        result = await run_cycles(str(git_project), cycles=2, no_meta=True, no_scout=True)
    assert result.startswith("Evonest complete: 1/2 cycles succeeded\n1 cycle(s) failed.")
    assert "The last one: tests: FAILED" in result


# ── The user's own work ──────────────────────────────────


@pytest.mark.asyncio
async def test_success_gives_uncommitted_work_back(git_project: Path) -> None:
    (git_project / "app.py").write_text(MINE, encoding="utf-8", newline="\n")
    (git_project / "secret.env").write_text("KEY=1", encoding="utf-8")

    assert "1/1 cycles succeeded" in await _evolve(git_project)
    assert _subject(git_project) == 'fix: say "one"'
    assert git(git_project, "show", "HEAD:app.py") == AGENT.strip()
    assert (git_project / "app.py").read_text(encoding="utf-8") == BOTH
    assert git(git_project, "status", "--porcelain") == "M app.py\n?? secret.env"
    assert git(git_project, "stash", "list") == ""


@pytest.mark.asyncio
@pytest.mark.parametrize("edit", [_edit_app, lambda project: None])
async def test_an_older_stash_entry_survives(git_project: Path, edit: Edit) -> None:
    (git_project / "other.py").write_text("older work\n", encoding="utf-8")
    git(git_project, "stash", "push", "-q", "-m", "older")

    await _evolve(git_project, edit)
    assert "older" in git(git_project, "stash", "list")


@pytest.mark.asyncio
async def test_failure_gives_work_back_and_removes_new_files(git_project: Path) -> None:
    (git_project / "app.py").write_text(MINE, encoding="utf-8", newline="\n")
    (git_project / "notes.txt").write_text("mine", encoding="utf-8")
    _verify_with(git_project, "raise SystemExit(1)")

    def edit(project: Path) -> None:
        _edit_app(project)
        _add_file(project)

    assert "0/1 cycles succeeded" in await _evolve(git_project, edit)
    assert _subject(git_project) == "start"
    assert (git_project / "app.py").read_text(encoding="utf-8") == MINE
    assert git(git_project, "status", "--porcelain") == "M app.py\n?? notes.txt"
    assert ProjectState(git_project).read_progress()["total_failures"] == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("error", [SystemExit(143), KeyboardInterrupt(), ValueError("boom")])
async def test_a_stopped_run_gives_work_back(git_project: Path, error: BaseException) -> None:
    (git_project / "app.py").write_text(MINE, encoding="utf-8", newline="\n")

    def edit(project: Path) -> None:
        _edit_app(project)
        _add_file(project)
        raise error

    _propose(git_project)
    # Not through the event loop: it treats SystemExit and KeyboardInterrupt in a task differently.
    with _agent(git_project, edit), pytest.raises(type(error)):  # type: ignore[attr-defined]
        run_improve(str(git_project)).send(None)
    assert (git_project / "app.py").read_text(encoding="utf-8") == MINE
    assert git(git_project, "status", "--porcelain") == "M app.py"
    with EvonestLock(ProjectState(git_project).lock_path):
        pass  # released


@pytest.mark.asyncio
async def test_overlapping_work_stays_in_the_stash_and_the_user_is_told(git_project: Path) -> None:
    (git_project / "app.py").write_text("uno\ntwo\nthree\n", encoding="utf-8")
    result = await _evolve(git_project)
    assert "1/1 cycles succeeded" in result
    assert "git stash apply" in result
    assert git(git_project, "status", "--porcelain") == ""
    assert "evonest-checkpoint" in git(git_project, "stash", "list")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "command",
    [
        "stash pop",
        "stash clear",
        "commit -q -a -m agent",
        "checkout -q -b other",
        "checkout -q --detach",
    ],
)
async def test_an_agent_that_runs_git_delivers_nothing(git_project: Path, command: str) -> None:
    (git_project / "other.py").write_text("a\nb\nC\n", encoding="utf-8", newline="\n")

    def edit(project: Path) -> None:
        _edit_app(project)
        git(project, *command.split())

    result = await _evolve(git_project, edit)
    assert "0/1 cycles succeeded" in result and "Note: " in result
    assert (git_project / "other.py").read_text(encoding="utf-8") == "a\nb\nC\n"
    assert git(git_project, "status", "--porcelain") == "M other.py"
    assert git(git_project, "branch", "--show-current") == "main"
    assert _subject(git_project) == ("agent" if "commit" in command else "start")


@pytest.mark.asyncio
async def test_changes_that_cannot_be_listed_fail_the_cycle(git_project: Path) -> None:
    (git_project / "app.py").write_text(MINE, encoding="utf-8", newline="\n")

    def edit(project: Path) -> None:
        _edit_app(project)
        (project / ".git" / "index").write_bytes(b"broken")

    result = await _evolve(git_project, edit)
    assert "0/1 cycles succeeded" in result
    assert "could not be put back" in result and "git stash apply" in result
    (git_project / ".git" / "index").unlink()
    git(git_project, "reset", "-q")
    assert git(git_project, "show", "stash@{0}:app.py") == MINE.strip()


@pytest.mark.asyncio
async def test_two_failures_and_a_success_after_an_overlap(git_project: Path) -> None:
    """The first cycle's restore overlaps, and the next cycles leave its entry alone."""
    (git_project / "app.py").write_text("uno\ntwo\nthree\n", encoding="utf-8")
    numbers = iter(range(9))

    def edit(project: Path) -> None:
        _edit_app(project)
        (project / f"new{next(numbers)}.py").write_text("x = 1\n", encoding="utf-8")

    with _agent(git_project, edit):  # type: ignore[attr-defined]
        await run_cycles(str(git_project), cycles=2, no_meta=True, no_scout=True)
        _verify_with(git_project, "raise SystemExit(1)")
        await run_cycles(str(git_project), cycles=2, no_meta=True, no_scout=True)
    assert git(git_project, "status", "--porcelain") == ""
    assert git(git_project, "ls-files", "new*") == "new0.py\nnew1.py"
    assert git(git_project, "show", "stash@{0}:app.py") == "uno\ntwo\nthree"
    assert len(git(git_project, "stash", "list").splitlines()) == 1


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no signal to stop a process with")
@pytest.mark.parametrize("step", ["read-tree", "update-index", "store", "reset", "checkout"])
def test_a_stop_while_git_works_gives_work_back(git_project: Path, step: str) -> None:
    """The stop request arrives during one git command of the checkpoint."""
    (git_project / "app.py").write_text(MINE, encoding="utf-8", newline="\n")
    _propose(git_project)
    real, sent = worktree._run, []

    def run(project: Path, *cmd: str, **kwargs: Any) -> str:
        if step in cmd and not sent:
            sent.append(cmd)
            os.kill(os.getpid(), signal.SIGTERM)
        return real(project, *cmd, **kwargs)

    before = signal.signal(signal.SIGTERM, process_manager._raise_exit)
    try:
        with (
            _agent(git_project, _edit_app),  # type: ignore[attr-defined]
            patch.object(worktree, "_run", run),
            pytest.raises(SystemExit),
        ):
            run_improve(str(git_project)).send(None)
    finally:
        signal.signal(signal.SIGTERM, before)
    assert sent
    assert (git_project / "app.py").read_text(encoding="utf-8") == MINE
    assert git(git_project, "stash", "list") == ""
    assert worktree.leftovers(git_project) is None


# ── What counts as a change ──────────────────────────────


@pytest.mark.asyncio
async def test_a_plan_that_only_adds_a_file_is_a_success(git_project: Path) -> None:
    _propose(git_project)
    result = await _improve(git_project, _add_file)
    assert "Changed files: test_new.py" in result
    assert git(git_project, "show", "--name-only", "--format=") == "test_new.py"


@pytest.mark.asyncio
async def test_output_of_the_verify_command_is_not_committed(git_project: Path) -> None:
    _verify_with(git_project, "open('coverage.out', 'w').close()")
    assert "1/1" in await _evolve(git_project)
    assert git(git_project, "show", "--name-only", "--format=") == "app.py"
    assert git(git_project, "status", "--porcelain") == "?? coverage.out"


@pytest.mark.asyncio
async def test_verify_command_that_does_not_exist_fails_the_cycle(git_project: Path) -> None:
    _set(git_project, "verify", {"test": "no-such-command-here --all"})
    (git_project / "app.py").write_text(MINE, encoding="utf-8", newline="\n")
    assert "0/1 cycles succeeded" in await _evolve(git_project)
    assert (git_project / "app.py").read_text(encoding="utf-8") == MINE
    log = ProjectState(git_project).log_path.read_text(encoding="utf-8")
    assert "cannot start 'no-such-command-here --all'" in log


# ── Improve ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_improve_names_the_commit_after_the_proposal(git_project: Path) -> None:
    _propose(git_project)
    assert "Improve complete" in await _improve(git_project)
    assert _subject(git_project) == "improve: handle empty input"


@pytest.mark.asyncio
async def test_a_failed_execute_leaves_the_proposal_pending(git_project: Path) -> None:
    name = _propose(git_project)
    failed = ClaudeResult(output="", exit_code=1, success=False, stderr="rate limit")
    result = await _improve(git_project, lambda project: None, execute=failed)
    assert result.startswith("Improve failed: execute: rate limit")
    assert [p.name for p in ProjectState(git_project).list_proposals()] == [name]


@pytest.mark.asyncio
async def test_a_refused_commit_is_a_failure_and_keeps_the_work(git_project: Path) -> None:
    name = _propose(git_project)
    refuse_commits(git_project)
    (git_project / "other.py").write_text("a\nb\nC\n", encoding="utf-8", newline="\n")
    result = await _improve(git_project)
    assert "hook says no" in result and "git stash apply" in result
    assert [p.name for p in ProjectState(git_project).list_proposals()] == [name]
    assert git(git_project, "status", "--porcelain") == "M other.py"
    git(git_project, "stash", "apply", "-q", "stash@{0}")
    assert (git_project / "app.py").read_text(encoding="utf-8") == AGENT


@pytest.mark.asyncio
async def test_pull_request_mode_never_commits_on_the_users_branch(git_project: Path) -> None:
    _set(git_project, "code_output", "pr")
    result = await _evolve(git_project)  # there is no remote to push to
    assert "No pull request was opened" in result
    assert git(git_project, "branch", "--show-current") == "main"
    assert _subject(git_project) == "start"


@pytest.mark.asyncio
async def test_a_project_without_git_is_refused_before_an_agent_runs(tmp_project: Path) -> None:
    _propose(tmp_project)
    with patch("evonest.core.phases.claude_runner.run") as run:
        assert (await run_cycles(str(tmp_project), cycles=1)).startswith("Error:")
        assert (await run_improve(str(tmp_project))).startswith("Error:")
    run.assert_not_called()


# ── Cautious sessions ────────────────────────────────────


@pytest.mark.asyncio
async def test_a_resumed_plan_is_recorded_and_keeps_its_decisions(git_project: Path) -> None:
    state = ProjectState(git_project)
    state.add_decision("Never touch other.py")
    assert "CAUTIOUS MODE" in await _evolve(git_project, cautious=True)

    with _agent(git_project, _edit_app) as run:  # type: ignore[attr-defined]
        result = await run_cycles(str(git_project), resume=True)
    assert "Cautious evolve complete" in result
    assert "Never touch other.py" in run.call_args.args[0]
    assert state.read_progress()["total_successes"] == 1
    assert len(state.list_history_files()) == 1
    assert not state.read_pending()


@pytest.mark.asyncio
async def test_resume_is_refused_while_another_run_is_active(git_project: Path) -> None:
    await _evolve(git_project, cautious=True)
    state = ProjectState(git_project)
    with EvonestLock(state.lock_path), pytest.raises(RuntimeError, match="Another evolution"):
        await run_cycles(str(git_project), resume=True)
    assert state.read_pending()


@pytest.mark.asyncio
async def test_cancel_without_a_paused_session_starts_nothing(git_project: Path) -> None:
    with patch("evonest.core.phases.claude_runner.run") as run:
        result = await run_cycles(str(git_project), resume=False)
    assert result == "No paused cautious session found."
    run.assert_not_called()


# ── An agent that does not answer ────────────────────────


@pytest.mark.asyncio
async def test_failed_observe_puts_stimuli_and_decisions_back(git_project: Path) -> None:
    state = ProjectState(git_project)
    state.add_stimulus("look at auth")
    state.add_decision("keep the API")
    with _agent(git_project, _edit_app, observe_ok=False):  # type: ignore[attr-defined]
        await run_cycles(str(git_project), cycles=1, no_meta=True, no_scout=True)
    assert len(list(state.stimuli_dir.glob("*.md"))) == 1
    assert len(list(state.decisions_dir.glob("*.md"))) == 1


@pytest.mark.asyncio
async def test_analyze_says_that_the_agent_failed(git_project: Path) -> None:
    with _agent(git_project, _edit_app, observe_ok=False):  # type: ignore[attr-defined]
        result = await run_analyze(str(git_project))
    assert result.startswith("Error: Observe failed: no login")


def test_status_after_a_crash_does_not_say_running(git_project: Path) -> None:
    state = ProjectState(git_project)
    ended = subprocess.Popen([sys.executable, "-c", ""])
    ended.wait()
    state.lock_path.write_text(str(ended.pid), encoding="utf-8")
    assert "Running: no" in state.summary()
    with EvonestLock(state.lock_path):
        assert "Running: yes" in state.summary()


def test_the_oldest_proposal_of_a_priority_goes_first(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    names = [_propose(tmp_project, title) for title in ("zebra", "apple", "mango")]
    for age, name in enumerate(names):
        os.utime(state.proposals_dir / name, (1000 + age, 1000 + age))
    selected = select_proposal(state)
    assert selected is not None and selected.name == names[0]
    assert [p.name for p in sort_by_priority(state.list_proposals())] == names


def test_listing_and_running_agree_on_the_order(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    heads = {
        "a.md": "# Proposal: Lower the priority of jobs\n\n**Priority**: low",
        "b.md": "# Proposal: No priority given",
        "c.md": "# By hand\n\nPriority: High",
        "d.md": "# Proposal: Unknown\n\n**Priority**: urgent",
    }
    for age, (name, text) in enumerate(heads.items()):
        path = state.proposals_dir / name
        path.write_text(text, encoding="utf-8")
        os.utime(path, (1000 + age, 1000 + age))
    ordered = [p.name for p in sort_by_priority(state.list_proposals())]
    assert ordered == ["c.md", "b.md", "d.md", "a.md"]
    selected = select_proposal(state)
    assert selected is not None and selected.name == "c.md"
