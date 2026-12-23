"""Tests for doc_updater — _collect_targets, _parse_llm_output, apply_doc_changes."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from evonest.core.claude_runner import OBSERVE_TOOLS, AgentResult
from evonest.core.doc_updater import (
    DocChange,
    DocSyncError,
    _collect_targets,
    _parse_llm_output,
    apply_doc_changes,
    format_changes_summary,
)

# ---------------------------------------------------------------------------
# _collect_targets
# ---------------------------------------------------------------------------


def test_collect_targets_empty(tmp_path: Path) -> None:
    result = _collect_targets(tmp_path, "all")
    assert result == {}


def test_collect_targets_skills(tmp_path: Path) -> None:
    skill_dir = tmp_path / "skills" / "mypkg"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("# skill content", encoding="utf-8")

    result = _collect_targets(tmp_path, "skills")
    assert "skills/mypkg/SKILL.md" in result
    assert result["skills/mypkg/SKILL.md"] == "# skill content"


def test_collect_targets_codex_skills(tmp_path: Path) -> None:
    skill_dir = tmp_path / ".agents" / "skills" / "mypkg"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("# codex skill", encoding="utf-8")

    result = _collect_targets(tmp_path, "skills")
    assert result[".agents/skills/mypkg/SKILL.md"] == "# codex skill"


def test_collect_targets_claude_commands(tmp_path: Path) -> None:
    cmd_dir = tmp_path / ".claude" / "commands"
    cmd_dir.mkdir(parents=True)
    (cmd_dir / "deploy.md").write_text("deploy command", encoding="utf-8")

    result = _collect_targets(tmp_path, "commands")
    assert ".claude/commands/deploy.md" in result


def test_collect_targets_all(tmp_path: Path) -> None:
    (tmp_path / "CLAUDE.md").write_text("# instructions", encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("# codex instructions", encoding="utf-8")
    rules_dir = tmp_path / ".claude" / "rules"
    rules_dir.mkdir(parents=True)
    (rules_dir / "style.md").write_text("style rules", encoding="utf-8")

    result = _collect_targets(tmp_path, "all")
    assert "CLAUDE.md" in result
    assert "AGENTS.md" in result
    assert ".claude/rules/style.md" in result


def test_collect_targets_invalid_target_returns_empty(tmp_path: Path) -> None:
    # Unknown target should not crash — it maps to empty glob list
    result = _collect_targets(tmp_path, "nonexistent_category")
    assert result == {}


# ---------------------------------------------------------------------------
# _parse_llm_output
# ---------------------------------------------------------------------------


def _make_json(files: list[dict]) -> str:  # type: ignore[type-arg]
    return json.dumps({"files": files})


def test_parse_llm_output_basic() -> None:
    raw = _make_json([
        {
            "path": "skills/foo/SKILL.md",
            "action": "update",
            "current_content": "old",
            "new_content": "new",
            "reason": "param renamed",
        }
    ])
    changes = _parse_llm_output(raw)
    assert len(changes) == 1
    assert changes[0].path == "skills/foo/SKILL.md"
    assert changes[0].new_content == "new"
    assert changes[0].reason == "param renamed"


def test_parse_llm_output_strips_code_fence() -> None:
    raw = '```json\n' + _make_json([
        {"path": "CLAUDE.md", "action": "update", "new_content": "x", "reason": "r"}
    ]) + "\n```"
    changes = _parse_llm_output(raw)
    assert len(changes) == 1
    assert changes[0].path == "CLAUDE.md"


def test_parse_llm_output_strips_preamble() -> None:
    raw = "Here are the proposed changes:\n\n" + _make_json([
        {"path": "CLAUDE.md", "action": "update", "new_content": "x", "reason": "r"}
    ])
    changes = _parse_llm_output(raw)
    assert len(changes) == 1


def test_parse_llm_output_empty_files() -> None:
    changes = _parse_llm_output(json.dumps({"files": []}))
    assert changes == []


def test_parse_llm_output_invalid_json() -> None:
    with pytest.raises(DocSyncError):
        _parse_llm_output("not json at all")


def test_parse_llm_output_keeps_code_fences_in_the_new_content() -> None:
    """Instruction files are full of code blocks, and the model wraps its answer in one too."""
    content = "# Skill\n\n```bash\nls\n```\n\n{braces}\n"
    answer = _make_json([{"path": "CLAUDE.md", "new_content": content}])
    for raw in (answer, f"Read {{x}} first.\n```json\n{answer}\n```\nDone."):
        assert [c.new_content for c in _parse_llm_output(raw)] == [content]


def test_parse_llm_output_skips_content_that_would_blank_a_file() -> None:
    raw = _make_json(
        [
            {"path": "CLAUDE.md", "new_content": ""},
            {"path": "AGENTS.md", "new_content": None},
            {"path": "ok.md", "new_content": "x"},
        ]
    )
    assert [change.path for change in _parse_llm_output(raw)] == ["ok.md"]


def test_parse_llm_output_skips_malformed_entry() -> None:
    raw = _make_json([
        {"path": "ok.md", "action": "update", "new_content": "x", "reason": "r"},
        {"broken": True},  # missing required keys
    ])
    changes = _parse_llm_output(raw)
    assert len(changes) == 1
    assert changes[0].path == "ok.md"


def test_parse_llm_output_create_action() -> None:
    raw = _make_json([
        {"path": ".claude/agents/new.md", "action": "create", "new_content": "y", "reason": "new"}
    ])
    changes = _parse_llm_output(raw)
    assert changes[0].action == "create"


# ---------------------------------------------------------------------------
# apply_doc_changes
# ---------------------------------------------------------------------------


def test_apply_doc_changes_update(tmp_path: Path) -> None:
    target = tmp_path / "skills" / "foo" / "SKILL.md"
    target.parent.mkdir(parents=True)
    target.write_text("old content", encoding="utf-8")

    changes = [DocChange(
        path="skills/foo/SKILL.md",
        action="update",
        current_content="old content",
        new_content="new content",
        reason="test",
    )]
    applied = apply_doc_changes(tmp_path, changes)

    assert applied == ["skills/foo/SKILL.md"]
    assert target.read_text(encoding="utf-8") == "new content"


def test_apply_doc_changes_create(tmp_path: Path) -> None:
    changes = [DocChange(
        path=".claude/agents/helper.md",
        action="create",
        current_content="",
        new_content="# Helper Agent",
        reason="new agent",
    )]
    applied = apply_doc_changes(tmp_path, changes)

    assert applied == [".claude/agents/helper.md"]
    helper_path = tmp_path / ".claude" / "agents" / "helper.md"
    assert helper_path.read_text(encoding="utf-8") == "# Helper Agent"


@pytest.mark.parametrize(
    "path",
    ["../outside.md", "skills/../../outside.md", "{tmp}/outside.md", "src/app.py", "README.md"],
)
def test_apply_doc_changes_writes_only_instruction_files(tmp_path: Path, path: str) -> None:
    project = tmp_path / "project"
    project.mkdir()
    path = path.replace("{tmp}", tmp_path.as_posix())
    assert apply_doc_changes(project, [DocChange(path, "create", "", "x", "r")]) == []
    assert list(project.iterdir()) == []
    assert list(tmp_path.iterdir()) == [project]


def test_apply_doc_changes_does_not_follow_a_link_out_of_the_project(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    outside = tmp_path / "outside.md"
    outside.write_text("mine", encoding="utf-8")
    try:
        (project / "CLAUDE.md").symlink_to(outside)
    except OSError:
        pytest.skip("symlinks are not available here")
    assert apply_doc_changes(project, [DocChange("CLAUDE.md", "update", "", "x", "r")]) == []
    assert outside.read_text(encoding="utf-8") == "mine"


# ---------------------------------------------------------------------------
# evonest_update_docs
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_tool_returns_the_proposed_changes(tmp_project: Path) -> None:
    from evonest.tools.update_docs import evonest_update_docs

    (tmp_project / "CLAUDE.md").write_text("old", encoding="utf-8")
    answer = _make_json([{"path": "CLAUDE.md", "new_content": "new", "reason": "stale"}])
    with patch("evonest.core.claude_runner.run", return_value=AgentResult(answer, 0, True)) as run:
        preview = await evonest_update_docs(str(tmp_project))
        assert (tmp_project / "CLAUDE.md").read_text(encoding="utf-8") == "old"
        applied = await evonest_update_docs(str(tmp_project), dry_run=False)
    assert run.call_args[1]["allowed_tools"] == OBSERVE_TOOLS  # the agent only proposes
    assert "1 file(s) need updating" in preview
    assert "Updated 1 file(s)" in applied
    assert (tmp_project / "CLAUDE.md").read_text(encoding="utf-8") == "new"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "answer", [AgentResult("", 1, False, stderr="not signed in"), AgentResult("Sorry.", 0, True)]
)
async def test_tool_does_not_call_a_failed_check_up_to_date(
    tmp_project: Path, answer: AgentResult
) -> None:
    from evonest.tools.update_docs import evonest_update_docs

    (tmp_project / "CLAUDE.md").write_text("old", encoding="utf-8")
    with patch("evonest.core.claude_runner.run", return_value=answer):
        result = await evonest_update_docs(str(tmp_project))
    assert result.startswith("Error:")
    assert "up to date" not in result


def test_apply_doc_changes_returns_empty_on_no_changes(tmp_path: Path) -> None:
    applied = apply_doc_changes(tmp_path, [])
    assert applied == []


# ---------------------------------------------------------------------------
# format_changes_summary
# ---------------------------------------------------------------------------


def test_format_changes_summary_no_changes() -> None:
    msg = format_changes_summary([])
    assert "up to date" in msg


def test_format_changes_summary_with_changes() -> None:
    changes = [
        DocChange("skills/foo/SKILL.md", "update", "", "x", "param renamed"),
        DocChange("CLAUDE.md", "update", "", "y", "test count updated"),
    ]
    msg = format_changes_summary(changes)
    assert "2 file(s)" in msg
    assert "skills/foo/SKILL.md" in msg
    assert "param renamed" in msg


def test_apply_writes_only_files_of_the_requested_target(tmp_path: Path) -> None:
    (tmp_path / "commands").mkdir()
    changes = [
        DocChange("CLAUDE.md", "update", "", "new", "asked for"),
        DocChange("commands/a.md", "create", "", "new", "not asked for"),
    ]
    assert apply_doc_changes(tmp_path, changes, "claude_md") == ["CLAUDE.md"]
    assert not (tmp_path / "commands" / "a.md").exists()


@pytest.mark.parametrize("path", ["commands/..\\src\\x.md", "commands/a\0.md"])
def test_apply_skips_a_path_with_a_backslash_or_nul(tmp_path: Path, path: str) -> None:
    """On Windows the first one is src/x.md, which is not an instruction file."""
    (tmp_path / "commands").mkdir()
    assert apply_doc_changes(tmp_path, [DocChange(path, "update", "", "new", "")]) == []
    assert list((tmp_path / "commands").iterdir()) == []


def test_parse_repairs_null_action_and_reason() -> None:
    raw = '{"files": [{"path": "CLAUDE.md", "action": null, "new_content": "x", "reason": null}]}'
    assert "[UPDATE] CLAUDE.md" in format_changes_summary(_parse_llm_output(raw))


def test_parse_does_not_call_unusable_changes_no_changes() -> None:
    raw = '{"files": [{"path": "CLAUDE.md", "action": "update", "reason": "tool renamed"}]}'
    with pytest.raises(DocSyncError):
        _parse_llm_output(raw)
