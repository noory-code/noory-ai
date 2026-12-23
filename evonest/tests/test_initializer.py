"""Tests for core/initializer.py — init_project."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from evonest.core.initializer import (
    _clean_identity_draft,
    _draft_identity_via_claude,
    init_project,
)


@pytest.fixture(autouse=True)
def _mock_claude_draft(monkeypatch: pytest.MonkeyPatch) -> None:
    """Skip actual claude -p call during init tests."""
    monkeypatch.setattr(
        "evonest.core.initializer._draft_identity_via_claude",
        lambda project: None,
    )


def test_init_creates_structure(tmp_path: Path) -> None:
    result = init_project(tmp_path)
    assert "Initialized" in result

    evonest_dir = tmp_path / ".noory" / "evonest"
    assert evonest_dir.is_dir()
    assert (evonest_dir / "history").is_dir()
    assert (evonest_dir / "logs").is_dir()
    assert (evonest_dir / "stimuli").is_dir()
    assert (evonest_dir / "stimuli" / ".processed").is_dir()
    assert (evonest_dir / "decisions").is_dir()


def test_init_creates_templates(tmp_path: Path) -> None:
    init_project(tmp_path)
    evonest_dir = tmp_path / ".noory" / "evonest"

    assert (evonest_dir / "config.json").exists()
    assert (evonest_dir / "identity.md").exists()
    assert (evonest_dir / "progress.json").exists()
    assert (evonest_dir / "backlog.json").exists()

    # Verify JSON is valid and has expected structure
    config = json.loads((evonest_dir / "config.json").read_text(encoding="utf-8"))
    assert config["active_level"] == "standard"
    assert "levels" in config
    assert config["levels"]["standard"]["model"] == "sonnet"

    progress = json.loads((evonest_dir / "progress.json").read_text(encoding="utf-8"))
    assert progress["total_cycles"] == 0


def test_init_creates_dynamic_mutations(tmp_path: Path) -> None:
    init_project(tmp_path)
    evonest_dir = tmp_path / ".noory" / "evonest"

    personas = json.loads((evonest_dir / "dynamic-personas.json").read_text(encoding="utf-8"))
    assert personas == []

    adversarials_path = evonest_dir / "dynamic-adversarials.json"
    adversarials = json.loads(adversarials_path.read_text(encoding="utf-8"))
    assert adversarials == []


def test_init_creates_advice_and_environment(tmp_path: Path) -> None:
    init_project(tmp_path)
    evonest_dir = tmp_path / ".noory" / "evonest"

    advice = json.loads((evonest_dir / "advice.json").read_text(encoding="utf-8"))
    assert advice == {}

    environment = json.loads((evonest_dir / "environment.json").read_text(encoding="utf-8"))
    assert environment == {}


def test_init_creates_gitignore(tmp_path: Path) -> None:
    init_project(tmp_path)
    gitignore = tmp_path / ".gitignore"
    assert gitignore.exists()
    assert ".noory/evonest/" in gitignore.read_text(encoding="utf-8")


def test_init_appends_to_existing_gitignore(tmp_path: Path) -> None:
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text("node_modules/\n", encoding="utf-8")

    init_project(tmp_path)
    content = gitignore.read_text(encoding="utf-8")
    assert "node_modules/" in content
    assert ".noory/evonest/" in content


def test_init_skips_gitignore_if_already_present(tmp_path: Path) -> None:
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text("# Evonest\n.evonest/\n", encoding="utf-8")

    init_project(tmp_path)
    content = gitignore.read_text(encoding="utf-8")
    assert content.count(".evonest") == 1


def test_init_idempotent(tmp_path: Path) -> None:
    init_project(tmp_path)
    # Modify identity
    (tmp_path / ".noory" / "evonest" / "identity.md").write_text("# My Project", encoding="utf-8")

    # Re-init should not overwrite existing files
    init_project(tmp_path)
    identity_path = tmp_path / ".noory" / "evonest" / "identity.md"
    assert identity_path.read_text(encoding="utf-8") == "# My Project"


def test_init_missing_directory() -> None:
    with pytest.raises(FileNotFoundError, match="not found"):
        init_project("/nonexistent/path/12345")


def test_init_returns_next_steps(tmp_path: Path) -> None:
    result = init_project(tmp_path)
    assert "Next steps" in result
    assert "identity.md" in result
    assert "config.json" in result


def test_init_uses_claude_draft_when_available(tmp_path: Path) -> None:
    """init_project uses Claude-generated draft for identity.md when claude succeeds."""
    draft_content = "# My Project\n\n## Mission\nDo great things.\n"
    mock_result = MagicMock()
    mock_result.success = True
    mock_result.output = draft_content

    with patch("evonest.core.initializer._draft_identity_via_claude", return_value=draft_content):
        init_project(tmp_path)

    identity = (tmp_path / ".noory" / "evonest" / "identity.md").read_text(encoding="utf-8")
    assert identity == draft_content


def test_init_falls_back_to_template_when_claude_fails(tmp_path: Path) -> None:
    """init_project falls back to blank template when Claude draft returns None."""
    with patch("evonest.core.initializer._draft_identity_via_claude", return_value=None):
        result = init_project(tmp_path)

    identity = (tmp_path / ".noory" / "evonest" / "identity.md").read_text(encoding="utf-8")
    # Blank template has the placeholder sections
    assert "## Mission" in identity
    assert "## Boundaries" in identity
    assert "identity.md is the blank template" in result
    assert "blank template" not in init_project(tmp_path)  # the file is the user's now


def test_draft_identity_returns_none_on_failure(tmp_path: Path) -> None:
    """_draft_identity_via_claude returns None when claude_runner fails."""
    mock_result = MagicMock()
    mock_result.success = False
    mock_result.output = ""

    with patch("evonest.core.claude_runner.run", return_value=mock_result):
        result = _draft_identity_via_claude(tmp_path)

    assert result is None


# ── _clean_identity_draft tests ──────────────────────────


def test_clean_strips_preamble_and_code_fence() -> None:
    raw = (
        "Perfect. I have all the information needed. "
        "Here's the identity.md draft:\n"
        "```markdown\n"
        "# Project Identity\n\n## Mission\nDo stuff.\n"
        "```"
    )
    result = _clean_identity_draft(raw)
    assert result.startswith("# Project Identity")
    assert "Perfect" not in result
    assert "```" not in result


def test_clean_strips_preamble_without_fence() -> None:
    raw = "Sure! Here is the identity:\n\n# Project Identity\n\n## Mission\nBuild things."
    result = _clean_identity_draft(raw)
    assert result.startswith("# Project Identity")
    assert "Sure" not in result


def test_clean_preserves_clean_output() -> None:
    raw = "# Project Identity\n\n## Mission\nAlready clean."
    result = _clean_identity_draft(raw)
    assert result == raw


def test_clean_handles_plain_code_fence() -> None:
    raw = "```\n# Project Identity\n\n## Mission\nPlain fence.\n```"
    result = _clean_identity_draft(raw)
    assert result.startswith("# Project Identity")
    assert "```" not in result


def test_clean_handles_md_fence_tag() -> None:
    raw = "```md\n# Project Identity\n\n## Mission\nMd fence.\n```"
    result = _clean_identity_draft(raw)
    assert result.startswith("# Project Identity")
    assert "```" not in result


def test_clean_keeps_code_blocks_of_the_document() -> None:
    """A draft with command examples used to shrink to the text between two of them."""
    draft = (
        "# Project Identity\n\n## Mission\nDo stuff.\n\n```bash\nmake\n```\n\n"
        "## Core Values\n- Simple\n\n```bash\nmake test\n```\n\n## Boundaries\n- .git/"
    )
    assert _clean_identity_draft(draft) == draft
    assert _clean_identity_draft(f"Here it is:\n```markdown\n{draft}\n```\nAnything else?") == draft


@pytest.mark.parametrize("fence", ["```", "````", "~~~"])
def test_clean_draft_without_a_title(fence: str) -> None:
    """A comment in a shell example was taken for the first heading: the mission was cut."""
    draft = "## Mission\nX\n\n```bash\n# install\nmake\n```\n\n## Core Values\n- V"
    assert _clean_identity_draft(draft) == draft
    assert _clean_identity_draft(f"Sure!\n{fence}markdown\n{draft}\n{fence}\nDone.") == draft


# ── existing files and bad input ──────────────────────────


def test_init_rejects_an_unknown_level(tmp_path: Path) -> None:
    """An unknown level went into config.json, and every later command failed on it."""
    with pytest.raises(ValueError, match="level must be one of"):
        init_project(tmp_path, level="fast")
    assert not (tmp_path / ".noory").exists()


def test_init_says_when_it_does_not_apply_the_level(tmp_path: Path) -> None:
    assert "not applied" not in init_project(tmp_path, level="quick")
    assert "not applied" in init_project(tmp_path, level="deep")
    config = json.loads((tmp_path / ".noory" / "evonest" / "config.json").read_text("utf-8"))
    assert config["active_level"] == "quick"


def test_init_with_a_gitignore_that_is_not_utf8(tmp_path: Path) -> None:
    gitignore = tmp_path / ".gitignore"
    original = "# 데이터\ndist/\n".encode("cp949")
    gitignore.write_bytes(original)

    init_project(tmp_path)

    content = gitignore.read_bytes()
    assert content.startswith(original)
    assert b".noory/evonest/" in content
