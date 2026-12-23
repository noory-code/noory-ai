"""Tests for the evonest_improve MCP tool."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from evonest.core.lock import EvonestLock
from evonest.core.state import ProjectState
from evonest.tools import improve as improve_tool
from evonest.tools.improve import evonest_improve


def _proposal(state: ProjectState, name: str, priority: str) -> None:
    (state.proposals_dir / name).write_text(
        f"# Proposal: {name}\n\n**Priority**: {priority}\n", encoding="utf-8"
    )


@pytest.mark.asyncio
async def test_batch_tries_each_proposal_once(tmp_project: Path) -> None:
    """A proposal that fails verification stays pending; it used to be picked forever."""
    state = ProjectState(tmp_project)
    _proposal(state, "a-low.md", "low")
    _proposal(state, "b-high.md", "high")
    _proposal(state, "c-high.md", "high")
    tried: list[str | None] = []

    async def run_one(project: str, proposal_id: str | None) -> tuple[bool, str]:
        assert proposal_id is not None and len(tried) < 10
        tried.append(proposal_id)
        if proposal_id == "b-high.md":
            return True, "Improve failed: tests: FAILED. Changes reverted."
        state.mark_proposal_done(proposal_id)
        return True, "Improve complete"

    with patch.object(improve_tool, "_run_one", run_one):
        result = await evonest_improve(str(tmp_project), all=True)

    assert tried == ["b-high.md", "c-high.md", "a-low.md"]
    assert "2 of 3" in result
    assert "Still pending: b-high.md" in result


@pytest.mark.asyncio
async def test_crashed_improve_is_an_error_not_the_result_of_the_run_before(
    tmp_project: Path,
) -> None:
    state = ProjectState(tmp_project)
    log = state.root / "logs" / "current.log"
    log.write_text("INFO evonest improve completed:\nImprove complete: old\n", encoding="utf-8")
    crash = [sys.executable, "-c", "import sys; sys.exit('evonest improve failed: boom')"]
    with patch.object(improve_tool, "runner_command", return_value=crash):
        result = await evonest_improve(str(tmp_project))
    assert result.startswith("Error:")
    assert "boom" in result
    assert "Improve complete: old" not in result


@pytest.mark.asyncio
async def test_improve_is_refused_while_a_run_is_active(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    with EvonestLock(state.lock_path):
        with pytest.raises(RuntimeError, match="active on this project"):
            await evonest_improve(str(tmp_project))


@pytest.mark.asyncio
async def test_improve_returns_the_runner_result(git_project: Path) -> None:
    result = await evonest_improve(str(git_project))
    assert result == "No pending proposals. Run `evonest analyze` first."
