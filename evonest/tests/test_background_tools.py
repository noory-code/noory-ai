"""The MCP tools that start `evonest._runner`, with a stand-in for the agent CLI."""

from __future__ import annotations

import asyncio
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import patch

import pytest

from evonest.core.background import check_startable, runner_command, start
from evonest.core.lock import EvonestLock, running_pid
from evonest.core.state import ProjectState
from evonest.tools.analyze import evonest_analyze
from evonest.tools.evolve import evonest_evolve


@pytest.mark.asyncio
@pytest.mark.parametrize("tool", ["analyze", "evolve"])
@pytest.mark.parametrize("option", ["group", "persona_id", "adversarial_id"])
async def test_an_unknown_name_starts_nothing(git_project: Path, tool: str, option: str) -> None:
    call = {"analyze": evonest_analyze, "evolve": evonest_evolve}[tool]
    with patch(f"evonest.tools.{tool}.start") as start:
        with pytest.raises(ValueError, match="unknown .* 'nope'. Valid: "):
            await call(str(git_project), **{option: "nope"})
    start.assert_not_called()


# --- evonest_evolve resume ---


@pytest.mark.asyncio
async def test_resume_false_cancels_and_starts_nothing(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    state.write_pending({"status": "waiting_for_confirmation"})
    with patch("evonest.tools.evolve.start") as start:
        result = await evonest_evolve(str(tmp_project), resume=False)
    start.assert_not_called()
    assert "cancelled" in result
    assert not state.pending_path.exists()


@pytest.mark.asyncio
async def test_resume_true_runs_the_paused_plan(tmp_project: Path) -> None:
    ProjectState(tmp_project).write_pending({"status": "waiting_for_confirmation"})
    with patch("evonest.tools.evolve.start", return_value=1) as start:
        await evonest_evolve(str(tmp_project), resume=True)
    cmd = start.call_args[0][0]
    assert cmd[-4:] == ["evonest._runner", "evolve", str(tmp_project), "--resume"]


def test_runner_resume_reaches_the_engine(tmp_project: Path) -> None:
    from evonest import _runner

    args = _runner._build_parser().parse_args(["evolve", str(tmp_project), "--resume"])
    with patch("evonest.core.orchestrator.run_cycles") as run_cycles:
        run_cycles.return_value = "done"
        asyncio.run(_runner._run(args))
    assert run_cycles.call_args[1]["resume"] is True


@pytest.mark.asyncio
@pytest.mark.parametrize("resume", [True, False])
async def test_resume_without_a_paused_session_starts_nothing(
    tmp_project: Path, resume: bool
) -> None:
    with patch("evonest.tools.evolve.start") as start:
        result = await evonest_evolve(str(tmp_project), resume=resume)
    start.assert_not_called()
    assert "No paused" in result


# --- What is known to fail is reported, not started ---


@pytest.mark.asyncio
async def test_uninitialized_project_is_reported_and_left_untouched(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="evonest init"):
        await evonest_analyze(str(tmp_path))
    assert list(tmp_path.iterdir()) == []


def test_runner_does_not_create_a_data_root(tmp_path: Path) -> None:
    project = tmp_path / "typo"
    result = subprocess.run(
        [sys.executable, "-m", "evonest._runner", "analyze", str(project)],
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 1
    assert not project.exists()


@pytest.mark.asyncio
async def test_second_run_is_refused_and_keeps_the_log_of_the_first(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    log = state.root / "logs" / "current.log"
    log.write_text("progress of the first run", encoding="utf-8")
    with EvonestLock(state.lock_path):
        with pytest.raises(RuntimeError, match="active on this project"):
            await evonest_analyze(str(tmp_project))
    assert log.read_text(encoding="utf-8") == "progress of the first run"


def test_start_drops_the_log_of_the_run_before(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    log = state.root / "logs" / "current.log"
    log.write_text("evonest analyze completed:", encoding="utf-8")
    with patch("evonest.core.background.subprocess.Popen") as popen:
        popen.return_value.returncode = 0
        start(["runner"], state)
    assert not log.exists()
    assert popen.call_args[1]["stdin"] == subprocess.DEVNULL


def test_bad_config_and_options_are_reported(tmp_project: Path) -> None:
    with pytest.raises(ValueError, match="level must be one of"):
        check_startable(str(tmp_project), level="fast")
    with pytest.raises(ValueError, match="observe_mode must be one of"):
        check_startable(str(tmp_project), observe_mode="slow")
    ProjectState(tmp_project).config_path.write_text('{"active_level": "nope"}', encoding="utf-8")
    with pytest.raises(ValueError, match="active_level"):
        check_startable(str(tmp_project))


# --- Stopping a run ---


def test_stopping_a_background_run_stops_its_agent(tmp_project: Path, tmp_path: Path) -> None:
    if sys.platform == "win32":
        pytest.skip("the stand-in agent is a POSIX script")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    pid_file = tmp_path / "agent.pid"
    agent = bin_dir / "claude"
    agent.write_text(
        f"#!{sys.executable}\nimport os, time\n"
        f"open({str(pid_file)!r}, 'w').write(str(os.getpid())); time.sleep(60)\n",
        encoding="utf-8",
    )
    agent.chmod(0o755)
    runner = subprocess.Popen(
        [sys.executable, "-m", "evonest._runner", "analyze", str(tmp_project)],
        env={**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"},
        stderr=subprocess.DEVNULL,
    )
    state = ProjectState(tmp_project)
    deadline = time.time() + 20
    while not (pid_file.exists() and pid_file.read_text(encoding="utf-8")):
        assert time.time() < deadline
        time.sleep(0.1)
    assert running_pid(state.lock_path) == runner.pid

    runner.send_signal(signal.SIGTERM)

    assert runner.wait(timeout=20) == 128 + signal.SIGTERM
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid_file.read_text(encoding="utf-8")), 0)
    assert running_pid(state.lock_path) is None
    log = (state.root / "logs" / "current.log").read_text(encoding="utf-8")
    assert "evonest analyze failed: Stopped." in log


def test_runner_does_not_import_the_modules_of_the_project(
    tmp_project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The MCP server runs in the user's project, whose file names can equal standard modules."""
    (tmp_project / "signal.py").write_text("raise SystemExit('project code ran')\n", "utf-8")
    monkeypatch.chdir(tmp_project)
    done = subprocess.run(
        [*runner_command("analyze", str(tmp_project)), "--help"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )
    assert "project code ran" not in done.stderr
    assert done.returncode == 0
