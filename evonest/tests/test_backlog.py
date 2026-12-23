"""Tests for core/backlog.py."""

from __future__ import annotations

from pathlib import Path

import pytest

from evonest.core.backlog import (
    build_context,
    manage_backlog,
    prune,
    save_observations,
    update_status,
)
from evonest.core.state import ProjectState


def test_save_observations(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    improvements = [
        {"title": "Add tests for parser", "category": "test-coverage", "priority": "high"},
        {"title": "Fix error handling", "category": "reliability"},
    ]
    added = save_observations(state, improvements, "security-auditor", 1)
    assert added == 2

    backlog = state.read_backlog()
    assert len(backlog["items"]) == 2
    assert backlog["items"][0]["title"] == "Add tests for parser"
    assert backlog["items"][0]["status"] == "pending"
    assert backlog["items"][0]["attempts"] == 0


def test_save_observations_dedup(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    improvements = [{"title": "Fix bug"}]
    save_observations(state, improvements, "test", 1)
    added = save_observations(state, improvements, "test", 2)
    assert added == 0

    backlog = state.read_backlog()
    assert len(backlog["items"]) == 1


def test_save_observations_files_as_string(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    improvements = [{"title": "Fix", "files": "src/a.py, src/b.py"}]
    save_observations(state, improvements, "test", 1)

    backlog = state.read_backlog()
    assert backlog["items"][0]["files"] == ["src/a.py", "src/b.py"]


def test_update_status_completed(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    save_observations(state, [{"title": "Task"}], "test", 1)
    item_id = state.read_backlog()["items"][0]["id"]

    update_status(state, item_id, "completed")
    assert state.read_backlog()["items"][0]["status"] == "completed"


def test_update_status_failed_increments_attempts(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    save_observations(state, [{"title": "Task"}], "test", 1)
    item_id = state.read_backlog()["items"][0]["id"]

    update_status(state, item_id, "pending")
    assert state.read_backlog()["items"][0]["attempts"] == 1

    update_status(state, item_id, "pending")
    assert state.read_backlog()["items"][0]["attempts"] == 2


def test_update_status_stale_after_max_attempts(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    save_observations(state, [{"title": "Task"}], "test", 1)
    item_id = state.read_backlog()["items"][0]["id"]

    for _ in range(3):
        update_status(state, item_id, "pending")

    assert state.read_backlog()["items"][0]["status"] == "stale"


def test_prune_removes_old_completed(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    save_observations(state, [{"title": "Old task"}], "test", 1)
    item_id = state.read_backlog()["items"][0]["id"]
    update_status(state, item_id, "completed")

    removed = prune(state, current_cycle=25)
    assert removed == 1
    assert len(state.read_backlog()["items"]) == 0


def test_prune_keeps_recent(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    save_observations(state, [{"title": "Recent task"}], "test", 10)
    item_id = state.read_backlog()["items"][0]["id"]
    update_status(state, item_id, "completed")

    removed = prune(state, current_cycle=25)
    assert removed == 0  # source_cycle=10 > cutoff=5


def test_prune_keeps_pending(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    save_observations(state, [{"title": "Pending task"}], "test", 1)

    removed = prune(state, current_cycle=100)
    assert removed == 0


def test_build_context_empty(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    assert build_context(state) == ""


def test_build_context_with_items(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    save_observations(
        state,
        [
            {"title": "High priority", "priority": "high", "category": "security"},
            {"title": "Low priority", "priority": "low", "category": "style"},
        ],
        "test",
        1,
    )

    context = build_context(state)
    assert "Accumulated Backlog" in context
    assert "High priority" in context
    # High priority should come first
    assert context.index("High priority") < context.index("Low priority")


def test_manage_backlog_list(tmp_project: Path) -> None:
    result = manage_backlog(tmp_project, "list")
    assert "empty" in result.lower()


def test_manage_backlog_add(tmp_project: Path) -> None:
    result = manage_backlog(tmp_project, "add", {"title": "New item", "priority": "high"})
    assert "Added 1" in result

    result = manage_backlog(tmp_project, "list")
    assert "New item" in result


def test_manage_backlog_remove(tmp_project: Path) -> None:
    manage_backlog(tmp_project, "add", {"title": "To remove"})
    state = ProjectState(tmp_project)
    item_id = state.read_backlog()["items"][0]["id"]

    result = manage_backlog(tmp_project, "remove", {"id": item_id})
    assert "Removed" in result
    assert len(state.read_backlog()["items"]) == 0


def test_manage_backlog_prune(tmp_project: Path) -> None:
    result = manage_backlog(tmp_project, "prune")
    assert "Pruned" in result


# ── adversarial input tests ────────


def test_save_observations_none_title(tmp_project: Path) -> None:
    """Saving observations with a None title — converted to 'untitled'."""
    state = ProjectState(tmp_project)
    improvements = [{"title": None, "category": "test"}]
    added = save_observations(state, improvements, "test", 1)
    assert added == 1

    backlog = state.read_backlog()
    assert backlog["items"][0]["title"] == "untitled"


def test_save_observations_very_long_title(tmp_project: Path) -> None:
    """Save observations with a very long title (10K characters)."""
    state = ProjectState(tmp_project)
    long_title = "x" * 10000
    improvements = [{"title": long_title, "category": "test"}]
    added = save_observations(state, improvements, "test", 1)
    assert added == 1

    backlog = state.read_backlog()
    assert backlog["items"][0]["title"] == long_title


@pytest.mark.parametrize(
    "files_input",
    [
        "../../sensitive",
        "../../../etc/passwd",
        "../../sensitive, normal.py",
        ["../../sensitive", "normal.py"],
    ],
)
def test_save_observations_path_traversal_files(
    tmp_project: Path, files_input: str | list[str]
) -> None:
    """Path traversal attempt in the files list."""
    state = ProjectState(tmp_project)
    improvements = [{"title": "Test", "files": files_input}]
    added = save_observations(state, improvements, "test", 1)
    assert added == 1

    backlog = state.read_backlog()
    files_list = backlog["items"][0]["files"]
    assert isinstance(files_list, list)
    if isinstance(files_input, str):
        assert "../../sensitive" in files_list or "../../../etc/passwd" in files_list
    else:
        assert "../../sensitive" in files_list


@pytest.mark.parametrize(
    "category,priority",
    [
        ("'; DROP TABLE items; --", "high"),
        ("test", "'; DROP TABLE items; --"),
        ("<script>alert('xss')</script>", "high"),
        ("test", "<script>alert('xss')</script>"),
    ],
)
def test_save_observations_injection_values(
    tmp_project: Path, category: str, priority: str
) -> None:
    """Test injected values in category/priority fields."""
    state = ProjectState(tmp_project)
    improvements = [{"title": "Test", "category": category, "priority": priority}]
    added = save_observations(state, improvements, "test", 1)
    assert added == 1

    backlog = state.read_backlog()
    item = backlog["items"][0]
    assert item["category"] == category
    assert item["priority"] == priority


@pytest.mark.parametrize(
    "improvement",
    [
        {"title": "T", "files": None},
        {"title": "T", "files": [{"path": "src/a.py"}, 3]},
        {"title": "T", "priority": ["high"], "category": None},
        {"title": ["T"]},
        "T",
    ],
)
def test_malformed_improvement_does_not_break_later_cycles(
    tmp_project: Path, improvement: object
) -> None:
    """What the model gets wrong is stored in the right type, so the plan phase can read it."""
    state = ProjectState(tmp_project)
    save_observations(state, [improvement, {"title": "Other", "category": "a"}], "test", 1)  # type: ignore[list-item]

    assert "] T (category:" in build_context(state)
    item = state.read_backlog()["items"][0]
    assert item["title"] == "T"
    assert isinstance(item["category"], str)
    assert all(isinstance(f, str) for f in item["files"])


def test_build_context_reads_items_saved_with_null_files(tmp_project: Path) -> None:
    """Items an earlier version stored with "files": null must not stop every cycle."""
    state = ProjectState(tmp_project)
    item = {"id": "x", "title": "Saved", "files": None, "priority": None, "status": "pending"}
    state.write_backlog({"items": [item]})
    assert "Saved" in build_context(state)


def test_prune_keeps_recent_item_of_the_first_cycle(tmp_project: Path) -> None:
    state = ProjectState(tmp_project)
    save_observations(state, [{"title": "First"}], "test", 0)
    update_status(state, state.read_backlog()["items"][0]["id"], "completed")

    assert prune(state, current_cycle=1) == 0
    assert prune(state, current_cycle=20) == 1


def test_manage_backlog_list_shows_the_id_remove_needs(tmp_project: Path) -> None:
    manage_backlog(tmp_project, "add", {"title": "To remove"})
    item_id = ProjectState(tmp_project).read_backlog()["items"][0]["id"]
    assert item_id in manage_backlog(tmp_project, "list")


def test_manage_backlog_reports_what_it_did_not_do(tmp_project: Path) -> None:
    manage_backlog(tmp_project, "add", {"title": "Stays"})
    assert manage_backlog(tmp_project, "remove", {"id": "no-such-id"}).startswith("Error")
    assert manage_backlog(tmp_project, "remove").startswith("Error")
    assert "needs an item" in manage_backlog(tmp_project, "add")
    assert len(ProjectState(tmp_project).read_backlog()["items"]) == 1
