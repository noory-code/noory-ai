"""Pin `close_pm_card.py`: the two calls that close a PM session's card (DE-00000113).

The Stage steps it calls (`close_work.py`, `import_executor_report.py`, `audit_stage.py`) own
their own tests; here they are replaced, and the git steps run against a real repository with
a bare `origin`.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from git_test_config import isolate_git_config  # noqa: E402

isolate_git_config()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import close_pm_card  # noqa: E402

ITEM = "W-00000001"
CARD = Path(".stage") / "work" / "current" / ITEM / "_story.md"
CARD_TEXT = (
    "---\nid: W-00000001\n---\n\n# card\n\n## Sessions\n\n"
    "- session_pm — pm — 2026-12-15 — opened from the index: none — cost 1.00 USD at close "
    "2026-12-15\n\n## Progress\n\n- Follow-up candidates: registered 0, discarded 0\n\n"
    "## Verification\n"
)
REPORT_BODY = "### Executor report\nWhat changed: x\nChanged paths (JSON):\n[\"code.txt\"]\n"
CODEX_COMMAND = "python3 run_review.py -- python3 stage/scripts/codex_companion.py task"


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    ).stdout.strip()


class ReviewerChoiceTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)

    def choose(self, command: str | None, environment: str, environ: dict | None = None) -> str:
        return close_pm_card.reviewer_choice(command, environ or {}, self.home, environment)

    def test_a_command_without_the_codex_companion_runs_as_configured(self) -> None:
        self.assertEqual(self.choose("python3 other_reviewer.py", "cloud"), "as_configured")
        self.assertEqual(self.choose(None, "device"), "as_configured")

    def test_an_explicit_override_runs_as_configured(self) -> None:
        environ = {"STAGE_CODEX_COMPANION": "stage/scripts/claude_review_companion.py"}
        self.assertEqual(self.choose(CODEX_COMMAND, "device", environ), "as_configured")

    def test_an_installed_companion_runs_as_configured(self) -> None:
        script = self.home / ".claude" / "plugins" / "cache" / "openai-codex" / "codex" / "1.0.0"
        (script / "scripts").mkdir(parents=True)
        (script / "scripts" / "codex-companion.mjs").write_text("", encoding="utf-8")
        self.assertEqual(self.choose(CODEX_COMMAND, "device"), "as_configured")

    def test_a_missing_companion_on_a_cloud_card_takes_the_same_model_stand_in(self) -> None:
        self.assertEqual(self.choose(CODEX_COMMAND, "cloud"), "claude")

    def test_a_missing_companion_elsewhere_stops(self) -> None:
        for environment in ("device", "local", ""):
            with self.subTest(environment=environment):
                self.assertEqual(self.choose(CODEX_COMMAND, environment), "stop")


class RecordsBeforeCloseTest(unittest.TestCase):
    """DE-00000116 D1: finish refuses a card that lacks the lines the PO session writes."""

    def errors(self, sessions: str, progress: str, verification: str = "") -> list[str]:
        text = (f"# card\n\n## Sessions\n\n{sessions}\n\n## Progress\n\n{progress}\n\n"
                f"## Verification\n\n{verification}\n")
        return close_pm_card.records_before_close_errors(text)

    def test_a_complete_card_passes(self) -> None:
        self.assertEqual(self.errors(
            "- s_po — po — 2026-12-15 — opened from the index: none\n"
            "- s_v — verify — 2026-12-15 — opened from the index: none — cost not available: x",
            "- Follow-up candidates: registered 1, discarded 0",
            "- Observed 2026-12-15 by verify session s_v at abc: 1 — held; ran it",
        ), [])

    def test_each_missing_line_is_named_with_its_decision(self) -> None:
        errors = self.errors(
            "- s_pm — pm — 2026-12-15 — opened from the index: none\n"
            "- s_v — verify — 2026-12-15 — opened from the index: none — cost 0.50 USD at close x",
            "- Follow-up candidates discarded: 2",
        )
        self.assertEqual(len(errors), 3, errors)
        self.assertIn("s_pm (pm) has no cost tail", errors[0])
        self.assertIn("DE-00000112", errors[0])
        self.assertIn("by verify session s_v", errors[1])
        self.assertIn("DE-00000101", errors[1])
        self.assertIn("DE-00000102", errors[2])


class RepositoryTest(unittest.TestCase):
    """A PO checkout on `po`, an `origin` holding `main` and the PM session's branch `pm`."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = Path(folder.name)
        self.origin = base / "origin.git"
        git(base, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.root = base / "po"
        git(base, "clone", "-q", str(self.origin), str(self.root))
        git(self.root, "config", "core.autocrlf", "false")
        (self.root / CARD).parent.mkdir(parents=True)
        (self.root / CARD).write_text(CARD_TEXT, encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "start")
        git(self.root, "push", "-q", "origin", "HEAD:main")
        git(self.root, "switch", "-q", "-c", "po")
        git(self.root, "switch", "-q", "-c", "pm")
        (self.root / "code.txt").write_text("one\n", encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "feat: first step")
        (self.root / "code.txt").write_text("two\n", encoding="utf-8")
        git(self.root, "commit", "-q", "-am", f"feat: last step\n\n{REPORT_BODY}")
        self.pm_head = git(self.root, "rev-parse", "HEAD")
        git(self.root, "push", "-q", "origin", "pm")
        git(self.root, "switch", "-q", "po")
        git(self.root, "branch", "-q", "-D", "pm")
        self.fields = {
            "environment": "cloud", "review": "pending", "retrospective_ref": "R-00000001"
        }
        self.work_item = SimpleNamespace(
            status="active", acceptance=("check",), autonomous=False, venue="claude"
        )
        card = (self.root / CARD, self.fields, self.work_item)
        self.patch("read_card", return_value=card)
        self.checks = self.patch("run_checks")
        self.scripts = self.patch("run_stage_script", return_value=0)

    def patch(self, name: str, **kwargs):  # noqa: ANN201
        patcher = mock.patch.object(close_pm_card, name, **kwargs)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def prepare(self, reported: str | None = None) -> int:
        return close_pm_card.prepare(
            self.root, ITEM, "pm", reported or self.pm_head, f"feat(stage): the change ({ITEM})"
        )

    def finish(self, environ: dict | None = None) -> int:
        return close_pm_card.finish(
            self.root, ITEM, "deferred", ["Co-Authored-By: Test <t@example.com>"], "main",
            environ or {}, self.root / "no-home",
        )


class PrepareTest(RepositoryTest):
    def test_squashes_the_reported_commit_with_its_report_and_imports_it(self) -> None:
        self.assertEqual(self.prepare(), 0)
        subject = git(self.root, "log", "-1", "--format=%s")
        body = git(self.root, "log", "-1", "--format=%b")
        self.assertEqual(subject, f"feat(stage): the change ({ITEM})")
        self.assertIn("### Executor report", body)
        self.assertEqual(git(self.root, "show", "HEAD:code.txt"), "two")
        self.assertEqual(git(self.root, "rev-list", "--count", "main..HEAD"), "1")
        self.checks.assert_called_once_with(self.root, ("check",))
        imported = [call.args for call in self.scripts.call_args_list]
        self.assertEqual(imported[0][1].name, "import_executor_report.py")
        self.assertIn(git(self.root, "rev-parse", "HEAD"), imported[0])
        self.assertEqual(imported[1][1].name, "audit_stage.py")

    def test_stops_when_the_pm_branch_moved_past_the_reported_commit(self) -> None:
        before = git(self.root, "rev-parse", "HEAD")
        with self.assertRaisesRegex(close_pm_card.Stop, "pushed after its report"):
            self.prepare(reported="HEAD")
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), before)

    def test_stops_when_the_card_is_already_squashed(self) -> None:
        self.assertEqual(self.prepare(), 0)
        with self.assertRaisesRegex(close_pm_card.Stop, "Import again after a rejected"):
            self.prepare()

    def test_refuses_a_subject_without_the_card_id(self) -> None:
        with self.assertRaisesRegex(close_pm_card.Stop, "must end with"):
            close_pm_card.prepare(self.root, ITEM, "pm", self.pm_head, "feat: the change")

    def test_an_audit_failure_returns_non_zero_after_the_squash(self) -> None:
        self.scripts.side_effect = [0, 2]
        self.assertEqual(self.prepare(), 1)
        self.assertIn("(W-00000001)", git(self.root, "log", "-1", "--format=%s"))


class FinishTest(RepositoryTest):
    def setUp(self) -> None:
        super().setUp()
        self.assertEqual(self.prepare(), 0)
        self.scripts.reset_mock()
        self.patch("review_command_for", return_value=CODEX_COMMAND)

    def test_a_non_cloud_card_without_codex_stops_before_the_close(self) -> None:
        self.fields["environment"] = "device"
        with self.assertRaisesRegex(close_pm_card.Stop, "not replaced by a same-model review"):
            self.finish()
        self.scripts.assert_not_called()

    def close_that(self, write_card: str, exit_code: int):  # noqa: ANN201
        def close(root: Path, script: Path, *args: str, env: dict | None = None) -> int:
            self.close_env = env
            self.close_args = args
            card = root / CARD
            card.write_text(card.read_text(encoding="utf-8") + write_card, encoding="utf-8")
            return exit_code

        return close

    def test_a_cloud_card_closes_through_the_stand_in_then_merges_and_pushes(self) -> None:
        (self.root / "main.txt").write_text("main\n", encoding="utf-8")
        git(self.root, "add", "main.txt")
        git(self.root, "commit", "-q", "-m", "main moves")
        git(self.root, "push", "-q", "origin", "HEAD:main")
        git(self.root, "reset", "-q", "--hard", "HEAD~1")
        squash = git(self.root, "rev-parse", "HEAD")
        self.scripts.side_effect = self.close_that("- closed\n", 0)
        self.assertEqual(self.finish(), 0)
        stand_in = self.close_env["STAGE_CODEX_COMPANION"]
        self.assertTrue(stand_in.endswith("claude_review_companion.py"))
        self.assertIn(squash, self.close_args)
        self.assertIn("--archive", self.close_args)
        card = git(self.root, "show", f"origin/po:{CARD.as_posix()}")
        self.assertIn("same-model review", card)
        self.assertIn("- closed", card)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        head = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(git(self.root, "rev-parse", "origin/po"), head)
        self.assertEqual(git(self.root, "show", "origin/po:main.txt"), "main")
        log = git(self.root, "log", "--format=%B", "-1", "HEAD^1")
        self.assertIn("docs(stage): close and archive W-00000001", log)
        self.assertIn("Co-Authored-By: Test", log)

    def decision(self, number: int, message: str) -> None:
        """Commit one pending decision record with the index written for it."""

        name = f"DE-{number:08d}"
        record = self.root / ".stage" / "decisions" / "pending" / f"{name}.md"
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            f"---\nid: {name}\nwork_item: {ITEM}\nstatus: decided\n---\n\n# {name} Topic\n",
            encoding="utf-8",
        )
        close_pm_card.refresh_decision_index.refresh_index(self.root)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", message)

    def test_a_merge_that_brings_a_decision_leaves_the_index_refreshed_and_pushed(self) -> None:
        index = self.root / ".stage" / "decisions" / "index.md"
        index.parent.mkdir(parents=True, exist_ok=True)
        index.write_text(
            "# Pending\n\n| Decision | Title | Decision status | Owner record | Owner status "
            "| Link |\n|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
        (self.root / ".gitattributes").write_text(
            ".stage/decisions/index.md merge=union\n", encoding="utf-8"
        )
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "an empty pending-decision index")
        git(self.root, "push", "-q", "origin", "HEAD:main")
        # Another session's decision reaches main; this branch then records a later one.
        self.decision(2, "main gains a decision")
        git(self.root, "push", "-q", "origin", "HEAD:main")
        git(self.root, "reset", "-q", "--hard", "HEAD~1")
        self.decision(3, "this card's decision")
        self.scripts.side_effect = self.close_that("- closed\n", 0)

        self.assertEqual(self.finish(), 0)

        pushed = git(self.root, "show", "origin/po:.stage/decisions/index.md")
        rows = [line.split(" | ")[0] for line in pushed.splitlines() if line.startswith("| DE-")]
        self.assertEqual(rows, ["| DE-00000002", "| DE-00000003"])
        last = git(self.root, "log", "-1", "--format=%B")
        self.assertIn("refresh the pending-decision index after merging main", last)
        self.assertIn("Co-Authored-By: Test", last)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        head = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(git(self.root, "rev-parse", "origin/po"), head)

    def test_a_rejected_review_is_committed_and_nothing_is_pushed(self) -> None:
        self.scripts.side_effect = self.close_that("- Review at close rejected\n", 1)
        self.assertEqual(self.finish(), 1)
        self.assertIn("rejected close review", git(self.root, "log", "-1", "--format=%s"))
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        self.assertEqual(git(self.root, "ls-remote", "origin", "po"), "")

    def test_a_close_that_stops_early_leaves_the_card_as_committed(self) -> None:
        self.scripts.side_effect = self.close_that("", 1)
        self.assertEqual(self.finish(), 1)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_a_card_without_the_follow_up_line_stops_before_the_close(self) -> None:
        card = self.root / CARD
        card.write_text(CARD_TEXT.replace("- Follow-up candidates: registered 0, discarded 0\n", ""),
                        encoding="utf-8")
        git(self.root, "commit", "-q", "-am", "drop the line")
        self.scripts.reset_mock()
        with self.assertRaises(close_pm_card.Stop) as stop:
            self.finish({"STAGE_CODEX_COMPANION": "x"})
        self.assertIn("DE-00000102", str(stop.exception))
        self.scripts.assert_not_called()

    def test_an_installed_codex_is_used_as_configured(self) -> None:
        self.scripts.side_effect = self.close_that("- closed\n", 0)
        self.assertEqual(self.finish({"STAGE_CODEX_COMPANION": "/opt/codex.mjs"}), 0)
        self.assertEqual(self.close_env["STAGE_CODEX_COMPANION"], "/opt/codex.mjs")
        self.assertNotIn("same-model review", (self.root / CARD).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
