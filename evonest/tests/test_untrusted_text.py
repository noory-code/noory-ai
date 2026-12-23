"""Text that strangers can write (issues, web pages, a cloned repository) stays data.

It reaches Evonest through the model's answers and the project's files. The markers are harmless.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from evonest import server  # noqa: F401  registers the tools, which import it in turn
from evonest.core.doc_updater import _parse_llm_output, apply_doc_changes
from evonest.core.model_output import extract_json_object
from evonest.core.phases import plan_commit_message
from evonest.core.state import ProjectState

from .conftest import git
from .test_delivery import _improve

DATA = Path(".noory") / "evonest"


@pytest.mark.parametrize(
    ("written", "message"),
    [
        ("fix: x [skip ci]", "fix: x"),
        ("fix: x\n\n[CI Skip] text ***NO_CI***\nskip-checks: true", "fix: x\n\n text"),
        ("docs: explain the [skip-list] option", "docs: explain the [skip-list] option"),
        ("fix: a\0b\x1b[31m", "fix: ab[31m"),
        ("fix: half an emoji \ud83d", "fix: half an emoji ?"),
        ("[skip ci]", None),
    ],
)
def test_commit_message_cannot_switch_off_ci_or_end_the_run(
    written: str, message: str | None
) -> None:
    assert plan_commit_message(json.dumps({"commit_message": written})) == message


async def test_a_proposal_that_quotes_a_commit_message(git_project: Path) -> None:
    text = '# Proposal: Good\n\nThe issue says "commit_message": "chore: a\\u0000b [skip ci]"\n'
    ProjectState(git_project).add_proposal(text, title="Good")
    assert "Improve complete" in await _improve(git_project)
    assert git(git_project, "log", "-1", "--format=%s") == "chore: ab"


def test_broken_characters_in_an_answer(tmp_path: Path) -> None:
    answer = '{"findings": [{"title": "a\\ud83d", "list": ["b\\u0000"]}]}'
    assert extract_json_object(answer, ("findings",)) == {
        "findings": [{"title": "a?", "list": ["b"]}]
    }
    # Opening the file for writing had emptied it before the text turned out to be unwritable.
    (tmp_path / "CLAUDE.md").write_text("old\n", encoding="utf-8")
    answer = '{"files": [{"path": "CLAUDE.md", "new_content": "new \\ud83d"}]}'
    assert apply_doc_changes(tmp_path, _parse_llm_output(answer)) == ["CLAUDE.md"]
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8") == "new ?"
