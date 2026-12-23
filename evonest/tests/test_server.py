"""Tests for MCP server tool registrations and tool wrappers."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

# --- Server setup ---


def test_server_instance_exists() -> None:
    """FastMCP server should be importable."""
    from evonest.server import mcp

    assert mcp.name == "evonest"


def test_all_tools_registered() -> None:
    """All MCP tools should be registered."""
    from evonest.server import mcp

    tool_names = {t.name for t in mcp._tool_manager.list_tools()}
    expected = {
        "evonest_init",
        "evonest_run",  # deprecated but kept for backward compat
        "evonest_analyze",  # new
        "evonest_improve",  # new
        "evonest_evolve",  # new
        "evonest_status",
        "evonest_history",
        "evonest_config",
        "evonest_identity",
        "evonest_progress",
        "evonest_backlog",
        "evonest_stimuli",
        "evonest_decide",
    }
    assert expected.issubset(tool_names), f"Missing: {expected - tool_names}"


# --- Tool wrappers (call async functions directly) ---


@pytest.mark.asyncio
async def test_tool_init(tmp_path: Path) -> None:
    """evonest_init should create .noory/evonest/ directory."""
    from evonest.tools.init import evonest_init

    result = await evonest_init(str(tmp_path))
    assert "Initialized" in result
    assert (tmp_path / ".noory" / "evonest" / "config.json").exists()
    assert (tmp_path / ".noory" / "evonest" / "identity.md").exists()
    assert (tmp_path / ".noory" / "evonest" / "progress.json").exists()
    assert (tmp_path / ".noory" / "evonest" / "backlog.json").exists()


@pytest.mark.asyncio
async def test_tool_status(tmp_project: Path) -> None:
    """evonest_status should return status summary."""
    from evonest.tools.status import evonest_status

    result = await evonest_status(str(tmp_project))
    assert "Project:" in result
    assert "Cycles:" in result


@pytest.mark.asyncio
async def test_tool_history_empty(tmp_project: Path) -> None:
    """evonest_history should work with no history."""
    from evonest.tools.history import evonest_history

    result = await evonest_history(str(tmp_project))
    assert "No cycle history" in result


@pytest.mark.asyncio
async def test_tool_config_read(tmp_project: Path) -> None:
    """evonest_config should return config JSON."""
    from evonest.tools.config import evonest_config

    result = await evonest_config(str(tmp_project))
    data = json.loads(result)
    assert "model" in data
    assert "max_cycles_per_run" in data


@pytest.mark.asyncio
async def test_tool_config_update(tmp_project: Path) -> None:
    """evonest_config should update settings."""
    from evonest.tools.config import evonest_config

    result = await evonest_config(str(tmp_project), settings={"model": "opus"})
    assert "Updated" in result
    assert "model" in result

    # Verify persisted
    result2 = await evonest_config(str(tmp_project))
    data = json.loads(result2)
    assert data["model"] == "opus"


@pytest.mark.asyncio
async def test_tool_identity_read(tmp_project: Path) -> None:
    """evonest_identity should return identity content."""
    from evonest.tools.identity import evonest_identity

    result = await evonest_identity(str(tmp_project))
    assert isinstance(result, str)


@pytest.mark.asyncio
async def test_tool_identity_write(tmp_project: Path) -> None:
    """evonest_identity should update identity content."""
    from evonest.tools.identity import evonest_identity

    await evonest_identity(str(tmp_project), content="# Test Project\nA test.")
    result = await evonest_identity(str(tmp_project))
    assert "# Test Project" in result


@pytest.mark.asyncio
async def test_tool_progress(tmp_project: Path) -> None:
    """evonest_progress should return progress report."""
    from evonest.tools.progress import evonest_progress

    result = await evonest_progress(str(tmp_project))
    assert "Total cycles:" in result


@pytest.mark.asyncio
async def test_tool_backlog_list_empty(tmp_project: Path) -> None:
    """evonest_backlog list should work with empty backlog."""
    from evonest.tools.backlog import evonest_backlog

    result = await evonest_backlog(str(tmp_project), action="list")
    assert "empty" in result.lower()


@pytest.mark.asyncio
async def test_tool_backlog_add(tmp_project: Path) -> None:
    """evonest_backlog add should add items."""
    from evonest.tools.backlog import evonest_backlog

    result = await evonest_backlog(
        str(tmp_project), action="add", item={"title": "Test item", "priority": "high"}
    )
    assert "Added" in result

    result2 = await evonest_backlog(str(tmp_project), action="list")
    assert "Test item" in result2


@pytest.mark.asyncio
async def test_tool_backlog_prune(tmp_project: Path) -> None:
    """evonest_backlog prune should work."""
    from evonest.tools.backlog import evonest_backlog

    result = await evonest_backlog(str(tmp_project), action="prune")
    assert "Pruned" in result


@pytest.mark.asyncio
async def test_tool_stimuli(tmp_project: Path) -> None:
    """evonest_stimuli should save a stimulus file."""
    from evonest.tools.stimuli import evonest_stimuli

    result = await evonest_stimuli(str(tmp_project), content="Focus on security next cycle")
    assert "Stimulus saved" in result

    # Verify file exists
    stimuli_dir = tmp_project / ".noory" / "evonest" / "stimuli"
    files = list(stimuli_dir.glob("stimulus-*.md"))
    assert len(files) == 1
    assert "Focus on security" in files[0].read_text(encoding="utf-8")


@pytest.mark.asyncio
async def test_tool_decide(tmp_project: Path) -> None:
    """evonest_decide should save a decision file."""
    from evonest.tools.decide import evonest_decide

    result = await evonest_decide(str(tmp_project), content="Use PostgreSQL for the DB layer")
    assert "Decision saved" in result

    # Verify file exists
    decisions_dir = tmp_project / ".noory" / "evonest" / "decisions"
    files = list(decisions_dir.glob("decision-*.md"))
    assert len(files) == 1
    assert "PostgreSQL" in files[0].read_text(encoding="utf-8")


@pytest.mark.asyncio
async def test_tool_run_dry_run(tmp_project: Path) -> None:
    """evonest_run with dry_run should redirect to analyze (deprecated)."""
    import warnings
    from unittest.mock import patch

    from evonest.core.claude_runner import ClaudeResult
    from evonest.tools.run import evonest_run

    mock_observe = ClaudeResult(
        output='```json\n{"improvements": [{"title": "Test"}], "observations": ["x"]}\n```',
        exit_code=0,
        success=True,
    )

    with (
        patch("evonest.core.phases.claude_runner.run") as mock_run,
        warnings.catch_warnings(record=True),
    ):
        warnings.simplefilter("always")
        mock_run.return_value = mock_observe
        result = await evonest_run(
            str(tmp_project),
            cycles=1,
            dry_run=True,
            no_meta=True,
        )

    assert "Analyze complete" in result


# --- evonest_proposals ---


@pytest.mark.asyncio
async def test_proposals_empty(tmp_project: Path) -> None:
    """No proposals → clear message."""
    from evonest.tools.proposals import evonest_proposals

    result = await evonest_proposals(str(tmp_project))
    assert result == "No pending proposals."


@pytest.mark.asyncio
async def test_proposals_list_shows_title_and_priority(tmp_project: Path) -> None:
    """Proposals list shows title, priority, persona, and filename."""
    from evonest.core.state import ProjectState
    from evonest.tools.proposals import evonest_proposals

    state = ProjectState(str(tmp_project))
    state.proposals_dir.mkdir(parents=True, exist_ok=True)
    proposal_file = state.proposals_dir / "proposal-0001-20260101-000000-000001.md"
    proposal_file.write_text(
        "# Proposal: Test Improvement\n\n"
        "**Priority**: high\n**Author Persona**: architect\n\nContent",
        encoding="utf-8",
    )

    result = await evonest_proposals(str(tmp_project))

    assert "Test Improvement" in result
    assert "high" in result
    assert "architect" in result
    assert "proposal-0001-20260101-000000-000001.md" in result
    assert "evonest_improve" in result


@pytest.mark.asyncio
async def test_proposals_list_sorted_by_priority(tmp_project: Path) -> None:
    """Proposals are sorted high → medium → low."""
    from evonest.core.state import ProjectState
    from evonest.tools.proposals import evonest_proposals

    state = ProjectState(str(tmp_project))
    state.proposals_dir.mkdir(parents=True, exist_ok=True)
    for name, priority in [
        ("proposal-0001-20260101-000000-000001.md", "low"),
        ("proposal-0002-20260101-000000-000002.md", "high"),
        ("proposal-0003-20260101-000000-000003.md", "medium"),
    ]:
        (state.proposals_dir / name).write_text(
            f"# Proposal: {priority} item\n\n**Priority**: {priority}\n**Author Persona**: test\n",
            encoding="utf-8",
        )

    result = await evonest_proposals(str(tmp_project))

    idx_high = result.index("high item")
    idx_medium = result.index("medium item")
    idx_low = result.index("low item")
    assert idx_high < idx_medium < idx_low


# ── adversarial input tests ────────


@pytest.mark.asyncio
async def test_tool_identity_corrupted_file(tmp_project: Path) -> None:
    """Test the identity tool with a corrupted identity.md file."""
    from evonest.tools.identity import evonest_identity

    identity_path = tmp_project / ".noory" / "evonest" / "identity.md"
    identity_path.write_text(
        "\x00\xff\xfe" + "corrupted content", encoding="utf-8", errors="ignore"
    )

    result = await evonest_identity(str(tmp_project))
    assert isinstance(result, str)


@pytest.mark.asyncio
async def test_tool_identity_write_with_null_bytes(tmp_project: Path) -> None:
    """Attempt to update identity with content containing null bytes."""
    from evonest.tools.identity import evonest_identity

    content_with_null = "# Test\x00Project\nContent"
    await evonest_identity(str(tmp_project), content=content_with_null)
    result = await evonest_identity(str(tmp_project))
    assert isinstance(result, str)


# ── long tools leave the server responsive ────────


@pytest.mark.asyncio
@pytest.mark.parametrize("tool", ["scout", "identity_refresh", "update_docs", "init", "run"])
async def test_server_answers_while_an_agent_runs(
    tmp_project: Path, tmp_path_factory: pytest.TempPathFactory, tool: str
) -> None:
    import asyncio
    import threading
    from unittest.mock import patch

    from evonest.core.claude_runner import ClaudeResult
    from evonest.tools import identity, init, run, scout, status, update_docs

    (tmp_project / "CLAUDE.md").write_text("# Project", encoding="utf-8")
    project = str(tmp_project)
    calls = {
        "scout": lambda: scout.evonest_scout(project),
        "identity_refresh": lambda: identity.evonest_identity_refresh(project),
        "update_docs": lambda: update_docs.evonest_update_docs(project),
        "init": lambda: init.evonest_init(str(tmp_path_factory.mktemp("new"))),
        "run": lambda: run.evonest_run(project, cycles=1, dry_run=True),
    }
    started, answered = threading.Event(), threading.Event()
    in_time: list[bool] = []

    def agent(*args: object, **kwargs: object) -> ClaudeResult:
        started.set()
        in_time.append(answered.wait(timeout=5))
        return ClaudeResult(output='{"files": []}', exit_code=0, success=True)

    with patch("evonest.core.claude_runner.run", side_effect=agent):
        task = asyncio.ensure_future(calls[tool]())
        while not started.is_set() and not task.done():
            await asyncio.sleep(0.01)
        assert "Cycles:" in await status.evonest_status(project)
        answered.set()
        await task

    assert in_time and all(in_time)


@pytest.mark.asyncio
async def test_proposals_list_survives_a_file_that_is_not_utf8(tmp_project: Path) -> None:
    from evonest.tools.proposals import evonest_proposals

    proposals = tmp_project / ".noory" / "evonest" / "proposals"
    (proposals / "a.md").write_bytes("# Proposal: 한글\n**Priority**: high\n".encode("cp949"))
    (proposals / "b.md").write_text("# Proposal: Readable\n", encoding="utf-8")
    result = await evonest_proposals(str(tmp_project))
    assert "a.md" in result
    assert "Readable" in result


@pytest.mark.asyncio
async def test_proposals_rejects_an_unknown_action(tmp_project: Path) -> None:
    from evonest.tools.proposals import evonest_proposals

    result = await evonest_proposals(str(tmp_project), action="delete", filename="a.md")
    assert result.startswith("Error: unknown action 'delete'")


@pytest.mark.asyncio
async def test_scout_says_why_it_failed(tmp_project: Path) -> None:
    from evonest.tools.scout import evonest_scout

    result = await evonest_scout(str(tmp_project))  # conftest: no agent CLI is installed
    assert result == "Error: scout failed: command not found: claude"
