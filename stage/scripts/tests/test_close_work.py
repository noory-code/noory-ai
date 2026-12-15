from __future__ import annotations

import os
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

import process_tree_timing
from python_shell_command import python_command

# A check every platform shell runs. `true` is not a cmd.exe command, so a Windows host
# without Git's POSIX tools on PATH failed every close that used it (W-00000394).
PASSING_CHECK = python_command("pass")
CLI = Path(__file__).resolve().parents[2] / "skills" / "stage-retrospective" / "close_work.py"

ITEM = """---
id: W-00000001
kind: chore
venue: {venue}
scope: src/
autonomous: {autonomous}
acceptance: {acceptance}
status: active
verification: pending
retrospective: {retro}
retrospective_ref: {ref}
promotion: {promotion}
review: {review}
---

# W-00000001 Sample

## Verification


## Retrospective

See R.

## Promotion decision
"""


def run(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), "--project-root", str(root), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def approving_reviewer_command(command: str) -> str:
    return python_command(
        "import json, os, subprocess, sys\n"
        "from pathlib import Path\n"
        f"proc = subprocess.run({command!r}, shell=True, capture_output=True, text=True)\n"
        "sys.stdout.write(proc.stdout)\n"
        "sys.stderr.write(proc.stderr)\n"
        "if proc.returncode:\n"
        "    raise SystemExit(proc.returncode)\n"
        "verdict = ('CRITERIA VERDICT:\\n"
        "- criterion: PASS - test reviewer inspected the inputs\\n"
        "APPROVED\\n"
        "OUT-OF-CRITERIA OBSERVATIONS:\\n- None')\n"
        "report = proc.stdout + proc.stderr + verdict + '\\n'\n"
        "log = Path(os.environ['STAGE_WORK_LOG_PATH'])\n"
        "with log.open('a', encoding='utf-8') as handle:\n"
        "    handle.write('\\n### Reviewer report\\n' + report)\n"
        "Path(os.environ['STAGE_REVIEW_VERDICT_FILE']).write_text(\n"
        "    json.dumps({'criteria': [{'criterion': 'criterion', "
        "'verdict': 'PASS', 'method': 'ran', 'reason': 'test reviewer inspected the inputs'}], "
        "'approved': True}), encoding='utf-8')\n"
        "print(verdict)"
    )


def rejecting_reviewer_command(command: str) -> str:
    return python_command(
        "import json, os, subprocess, sys\n"
        "from pathlib import Path\n"
        f"proc = subprocess.run({command!r}, shell=True, capture_output=True, text=True)\n"
        "sys.stdout.write(proc.stdout)\n"
        "sys.stderr.write(proc.stderr)\n"
        "if proc.returncode:\n"
        "    raise SystemExit(proc.returncode)\n"
        "log = Path(os.environ['STAGE_WORK_LOG_PATH'])\n"
        "with log.open('a', encoding='utf-8') as handle:\n"
        "    handle.write('\\n### Reviewer report\\n' + proc.stdout + proc.stderr)\n"
        "Path(os.environ['STAGE_REVIEW_VERDICT_FILE']).write_text(\n"
        "    json.dumps({'criteria': [{'criterion': 'criterion', "
        "'verdict': 'FAIL', 'method': 'ran', 'reason': 'test reviewer rejected the work'}], "
        "'approved': False}), encoding='utf-8')\n"
    )


def load_close_module():
    if str(CLI.parent) not in sys.path:
        sys.path.insert(0, str(CLI.parent))
    spec = importlib.util.spec_from_file_location("stage_close_work", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class CloseWorkTest(unittest.TestCase):
    def make(
        self,
        retro="completed",
        ref="R-00000001",
        promotion="not_applicable",
        with_ref_file=True,
        review="not_required",
        acceptance="[]",
        autonomous="false",
        venue="codex",
    ):
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name)
        (root / ".stage/work/current").mkdir(parents=True)
        (root / ".stage/work/retrospectives").mkdir(parents=True)
        item = root / ".stage/work/current/W-00000001/_story.md"
        item.parent.mkdir(parents=True)
        item.write_text(
            ITEM.format(
                retro=retro,
                ref=ref,
                promotion=promotion,
                review=review,
                acceptance=acceptance,
                autonomous=autonomous,
                venue=venue,
            ),
            encoding="utf-8",
        )
        if with_ref_file and ref:
            (root / ".stage/work/retrospectives" / f"{ref}.md").write_text("---\nid: R\n---\n", encoding="utf-8")
        (root / ".stage/settings.json").write_text('{"schema_version": 5}\n', encoding="utf-8")
        return tmp, root

    def init_git(self, root: Path) -> None:
        subprocess.run(["git", "init", "-q", str(root)], check=True)

    def write_child(self, root: Path, item_id: str, status: str, zone: str) -> None:
        parent_story = root / ".stage/work/current/W-00000001/_story.md"
        parent_epic = parent_story.with_name("_epic.md")
        if parent_story.exists():
            parent_story.replace(parent_epic)
        path = (
            root
            / ".stage"
            / zone
            / "W-00000001"
            / item_id
            / "_story.md"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"---\nid: {item_id}\nstatus: {status}\n---\n",
            encoding="utf-8",
        )

    def test_refuses_parent_with_active_child(self):
        tmp, root = self.make()
        with tmp:
            self.write_child(root, "W-00000002", "active", "work/current")

            proc = run(
                root,
                "W-00000001",
                "--check",
                python_command("print('check should not run')"),
            )
            item = (root / ".stage/work/current/W-00000001/_epic.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(1, proc.returncode)
        self.assertIn("W-00000002", proc.stderr)
        self.assertIn("active", proc.stderr)
        self.assertIn("status: active", item)

    def test_refuses_parent_with_planned_child(self):
        tmp, root = self.make()
        with tmp:
            self.write_child(root, "W-00000002", "captured", "work/planned")

            proc = run(
                root,
                "W-00000001",
                "--check",
                python_command("print('check should not run')"),
            )
            item = (root / ".stage/work/current/W-00000001/_epic.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(1, proc.returncode)
        self.assertIn("W-00000002", proc.stderr)
        self.assertIn("captured", proc.stderr)
        self.assertIn("status: active", item)

    def test_parent_closes_with_archived_and_rejected_children(self):
        tmp, root = self.make()
        with tmp:
            self.write_child(
                root,
                "W-00000002",
                "archived",
                "official/work/archive/items",
            )
            self.write_child(root, "W-00000003", "rejected", "work/current")

            proc = run(
                root,
                "W-00000001",
                "--check",
                python_command("print('children terminal')"),
            )
            item = (root / ".stage/work/current/W-00000001/_epic.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("status: completed", item)

    def test_refuses_staged_dirty_path_inside_scope(self):
        tmp, root = self.make()
        with tmp:
            self.init_git(root)
            source = root / "src/app.py"
            source.parent.mkdir(parents=True)
            source.write_text("print('dirty')\n", encoding="utf-8")
            subprocess.run(["git", "add", "src/app.py"], cwd=root, check=True)
            marker = root / "check-ran"

            proc = run(
                root,
                "W-00000001",
                "--check",
                f"{sys.executable} -c \"from pathlib import Path; Path(r'{marker}').touch()\"",
            )

            self.assertEqual(proc.returncode, 1)
            self.assertIn("src/app.py", proc.stderr)
            self.assertIn("commit source changes first, then close, then archive", proc.stderr)
            self.assertFalse(marker.exists())

    def test_allows_dirty_path_outside_scope(self):
        tmp, root = self.make()
        with tmp:
            self.init_git(root)
            outside = root / "docs/note.md"
            outside.parent.mkdir(parents=True)
            outside.write_text("dirty\n", encoding="utf-8")

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)

            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_allows_stage_only_changes(self):
        tmp, root = self.make()
        with tmp:
            self.init_git(root)

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)

            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_allows_non_git_tree(self):
        tmp, root = self.make()
        with tmp:
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)

            self.assertEqual(proc.returncode, 0, proc.stderr)

    def write_decision(
        self, root: Path, *, status: str, authorizes: str = ""
    ) -> None:
        decisions = root / ".stage/decisions/pending"
        decisions.mkdir(parents=True, exist_ok=True)
        authorization = f"authorizes: {authorizes}\n" if authorizes else ""
        (decisions / "DE-00000001.md").write_text(
            f"---\nid: DE-00000001\nwork_item: W-00000001\nstatus: {status}\n"
            f"{authorization}---\n# DE-00000001\n",
            encoding="utf-8",
        )

    def link_decision(self, root: Path) -> None:
        item = root / ".stage/work/current/W-00000001/_story.md"
        text = item.read_text(encoding="utf-8").replace(
            "kind: chore\n", "kind: chore\ndecision_refs: DE-00000001\n", 1
        )
        item.write_text(text, encoding="utf-8")

    def write_decision_index(self, root: Path) -> Path:
        index = root / ".stage/decisions/index.md"
        index.parent.mkdir(parents=True, exist_ok=True)
        index.write_text(
            (
                "# Pending decisions\n\n"
                "| Decision | Title | Decision status | Owner record | Owner status | Link |\n"
                "|---|---|---|---|---|---|\n"
            ),
            encoding="utf-8",
        )
        return index

    def test_refuses_while_linked_decision_is_open(self):
        tmp, root = self.make()
        with tmp:
            self.write_decision(root, status="open")
            self.link_decision(root)
            proc = run(root, "W-00000001", "--check", f"{sys.executable} -c 'print(1)'")
            body = (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8")

        self.assertEqual(1, proc.returncode)
        self.assertIn("DE-00000001", proc.stderr)
        self.assertIn("status: active", body)

    def test_refuses_not_applicable_for_linked_governing_decision(self):
        tmp, root = self.make()
        with tmp:
            self.write_decision(root, status="decided")
            self.link_decision(root)
            marker = root / "check-ran"
            proc = run(
                root,
                "W-00000001",
                "--check",
                python_command(f"from pathlib import Path; Path({str(marker)!r}).touch()"),
            )
            body = (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8")

        self.assertEqual(1, proc.returncode)
        self.assertIn("DE-00000001", proc.stderr)
        self.assertIn("not_applicable", proc.stderr)
        self.assertFalse(marker.exists())
        self.assertIn("status: active", body)

    def test_closes_with_a_final_promotion_for_linked_governing_decision(self):
        tmp, root = self.make()
        with tmp:
            self.write_decision(root, status="decided")
            self.link_decision(root)
            proc = run(
                root,
                "W-00000001",
                "--promotion",
                "deferred",
                "--check",
                f"{sys.executable} -c 'print(1)'",
            )
            body = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("status: completed", body)
        self.assertIn("promotion: deferred", body)

    def test_refuses_promotion_records_the_audit_rejects(self):
        cases = {
            "approved without paths": ("approved", "", "has not recorded it as promoted"),
            "approved with an existing path": (
                "approved",
                "docs/canon.md",
                "has not recorded it as promoted",
            ),
            "promoted without paths": ("promoted", "", "without any promotion paths"),
            "promoted before the path exists": (
                "promoted",
                "docs/missing.md",
                "before this path existed: docs/missing.md",
            ),
        }
        for label, (promotion, promotes, expected) in cases.items():
            with self.subTest(case=label):
                tmp, root = self.make()
                with tmp:
                    (root / "docs").mkdir()
                    (root / "docs/canon.md").write_text("canon\n", encoding="utf-8")
                    item = root / ".stage/work/current/W-00000001/_story.md"
                    item.write_text(
                        item.read_text(encoding="utf-8").replace(
                            "review: not_required\n", f"review: not_required\npromotes: {promotes}\n"
                        ),
                        encoding="utf-8",
                    )
                    before = item.read_text(encoding="utf-8")

                    proc = run(root, "W-00000001", "--promotion", promotion, "--check", PASSING_CHECK)
                    after = item.read_text(encoding="utf-8")

                self.assertEqual(1, proc.returncode, proc.stdout)
                self.assertIn("would fail the audit (WORK027)", proc.stderr)
                self.assertIn(expected, proc.stderr)
                self.assertIn("work item unchanged", proc.stderr)
                # The promotion gate admits an intent only while the card says `approved` or
                # `promoted`, so "close with deferred" alone left the writer refused at the gate.
                self.assertIn("Close with `deferred`", proc.stderr)
                self.assertIn("set `promotion: approved`", proc.stderr)
                self.assertIn("promote_intent.py", proc.stderr)
                self.assertEqual(before, after)

    def test_closes_as_promoted_once_every_promotion_path_exists(self):
        tmp, root = self.make()
        with tmp:
            (root / "docs").mkdir()
            (root / "docs/canon.md").write_text("canon\n", encoding="utf-8")
            item = root / ".stage/work/current/W-00000001/_story.md"
            item.write_text(
                item.read_text(encoding="utf-8").replace(
                    "review: not_required\n", "review: not_required\npromotes: docs/canon.md\n"
                ),
                encoding="utf-8",
            )

            proc = run(root, "W-00000001", "--promotion", "promoted", "--check", PASSING_CHECK)
            body = item.read_text(encoding="utf-8")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("promotion: promoted", body)
        self.assertIn("status: completed", body)

    def test_allows_not_applicable_for_linked_venue_exception(self):
        tmp, root = self.make()
        with tmp:
            self.write_decision(
                root,
                status="decided",
                authorizes="venue_exception",
            )
            self.link_decision(root)
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            body = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("status: completed", body)

    def test_close_refreshes_and_audits_pending_decision_index(self):
        tmp, root = self.make()
        with tmp:
            self.write_decision(
                root,
                status="decided",
                authorizes="venue_exception",
            )
            self.link_decision(root)
            index = self.write_decision_index(root)
            check = python_command(
                "from pathlib import Path\n"
                f"text = Path({str(index)!r}).read_text(encoding='utf-8')\n"
                "assert '| active | [pending/' in text"
            )

            proc = run(root, "W-00000001", "--check", check)
            rendered = index.read_text(encoding="utf-8")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("| completed | [pending/", rendered)
        self.assertNotIn("Effect", rendered)

    def test_close_refuses_unrecognized_pending_decision_index_before_mutation(self):
        tmp, root = self.make()
        with tmp:
            index = root / ".stage/decisions/index.md"
            index.parent.mkdir(parents=True, exist_ok=True)
            index.write_text(
                "# Custom\n\n| Name | Note |\n|---|---|\n| Keep | Me |\n",
                encoding="utf-8",
            )
            item_path = root / ".stage/work/current/W-00000001/_story.md"
            before = item_path.read_text(encoding="utf-8")

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            after = item_path.read_text(encoding="utf-8")

        self.assertEqual(1, proc.returncode)
        self.assertIn("pending-decision index", proc.stderr)
        self.assertEqual(before, after)

    def test_post_close_refresh_runs_the_owned_audit_check(self):
        tmp, root = self.make()
        with tmp:
            self.write_decision_index(root)
            close_work = load_close_module()
            with mock.patch.object(
                close_work.audit_stage.Audit,
                "audit_pending_decision_index",
                autospec=True,
            ) as audit:
                error = close_work.refresh_and_audit_decision_index(root)

        self.assertIsNone(error)
        audit.assert_called_once()

    def test_passing_check_closes_and_moves(self):
        tmp, root = self.make()
        with tmp:
            proc = run(root, "W-00000001", "--check", "python3 -c \"print('ok')\"")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8")
            self.assertIn("status: completed", item)
            self.assertIn("verification: passed", item)
            self.assertIn("print('ok')", item)  # evidence embedded
            # The review view is derived from the card's status (DE-00000091).
            self.assertFalse((root / ".stage/work/active.md").exists())
            self.assertFalse((root / ".stage/work/review.md").exists())

    def test_missing_lifecycle_field_fails_without_closing(self):
        tmp, root = self.make()
        with tmp:
            item_path = root / ".stage/work/current/W-00000001/_story.md"
            original = item_path.read_text(encoding="utf-8").replace(
                "verification: pending\n",
                "",
                1,
            )
            item_path.write_text(original, encoding="utf-8")

            proc = run(root, "W-00000001", "--check", "python3 -c \"print('ok')\"")
            item = item_path.read_text(encoding="utf-8")

        self.assertEqual(1, proc.returncode)
        self.assertIn("missing lifecycle field `verification`", proc.stderr)
        self.assertEqual(original, item)

    def test_passing_check_preserves_existing_verification_and_appends_evidence(self):
        tmp, root = self.make()
        with tmp:
            item_path = root / ".stage/work/current/W-00000001/_story.md"
            item_path.write_text(
                item_path.read_text(encoding="utf-8").replace(
                    "## Verification\n\n",
                    "## Verification\n\nBrowser verification: checkout completed successfully.\n\n",
                    1,
                ),
                encoding="utf-8",
            )

            proc = run(root, "W-00000001", "--check", "python3 -c \"print('check ok')\"")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            item = item_path.read_text(encoding="utf-8")

        self.assertIn("Browser verification: checkout completed successfully.", item)
        self.assertIn(f"- Checks at close {date.today().isoformat()}: 1 passed", item)
        self.assertIn("print('check ok')", item)
        self.assertLess(item.index("Browser verification"), item.index("- Checks at close"))

    def test_failing_check_changes_nothing(self):
        tmp, root = self.make()
        with tmp:
            proc = run(root, "W-00000001", "--check", "python3 -c \"import sys; sys.exit(1)\"")
            self.assertEqual(proc.returncode, 1)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8")
            self.assertIn("status: active", item)
            self.assertIn("verification: pending", item)

    def test_refuses_without_completed_retrospective(self):
        tmp, root = self.make(retro="pending")
        with tmp:
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("retrospective", proc.stderr)

    def test_refuses_while_a_check_file_is_not_copied_onto_the_card(self):
        """W-00000458: the reviewer reads the card, so a check left in its file is not seen."""
        tmp, root = self.make()
        with tmp:
            check = root / ".stage/state/checks/W-00000001/2-windows-20261212T031500Z.md"
            check.parent.mkdir(parents=True)
            check.write_text("- Checked 2026-12-12 on Windows 11 at abc1234: 2 — held; x — y\n", encoding="utf-8")
            other = root / ".stage/state/checks/W-00000002/1-macos-20261212T031500Z.md"
            other.parent.mkdir(parents=True)
            other.write_text("- Checked 2026-12-12 on macOS at abc1234: 1 — held; x — y\n", encoding="utf-8")

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)

            self.assertEqual(proc.returncode, 1)
            self.assertIn(
                "W-00000001: check file(s) not copied onto the card: "
                ".stage/state/checks/W-00000001/2-windows-20261212T031500Z.md",
                proc.stderr,
            )
            self.assertNotIn("W-00000002", proc.stderr)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8")
            self.assertIn("status: active", item)

            # Another card's check file does not hold this card back.
            check.unlink()
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_refuses_missing_retro_file(self):
        tmp, root = self.make(with_ref_file=False)
        with tmp:
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 1)

    def test_refuses_retrospective_id_archived_for_different_work_item(self):
        tmp, root = self.make()
        with tmp:
            archive_retro = (
                root / ".stage/official/work/archive/retrospectives/R-00000001.md"
            )
            archive_retro.parent.mkdir(parents=True)
            archive_retro.write_text(
                "---\nid: R-00000001\nwork_item: W-00000099\n---\n",
                encoding="utf-8",
            )
            marker = root / "check-ran"

            proc = run(
                root,
                "W-00000001",
                "--check",
                f"{sys.executable} -c \"from pathlib import Path; Path(r'{marker}').touch()\"",
            )
            body = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(proc.returncode, 1)
        self.assertIn("R-00000001", proc.stderr)
        self.assertIn("W-00000001", proc.stderr)
        self.assertIn("W-00000099", proc.stderr)
        self.assertFalse(marker.exists())
        self.assertIn("status: active", body)

    def make_for_allocation(self) -> tuple[tempfile.TemporaryDirectory, Path]:
        tmp, root = self.make(retro="pending", ref="", with_ref_file=False)
        (root / ".stage/work/retrospectives/_template.md").write_text(
            "---\nid: R-00000000\nwork_item: W-00000000\n---\n\n"
            "# R-00000000 Title\n\n## Work\n\n",
            encoding="utf-8",
        )
        return tmp, root

    def write_retrospective(self, root: Path, place: str, retro_id: str, owner: str) -> Path:
        directory = {
            "current": root / ".stage/work/retrospectives",
            "archived": root / ".stage/official/work/archive/retrospectives",
        }[place]
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"{retro_id}.md"
        owner_line = f"work_item: {owner}\n" if owner else ""
        path.write_text(f"---\nid: {retro_id}\n{owner_line}---\n", encoding="utf-8")
        return path

    def test_allocate_retrospective_follows_owner_when_own_number_is_taken(self):
        # An older project numbered retrospectives one after another, so
        # R-00000001 belongs to W-00000099. W-00000099 already has its
        # retrospective and never needs R-00000099, which is free.
        tmp, root = self.make_for_allocation()
        with tmp:
            self.write_retrospective(root, "archived", "R-00000001", "W-00000099")
            card_before = (
                root / ".stage/work/current/W-00000001/_story.md"
            ).read_text(encoding="utf-8")

            proc = run(root, "W-00000001", "--allocate-retrospective")
            card_after = (
                root / ".stage/work/current/W-00000001/_story.md"
            ).read_text(encoding="utf-8")
            allocated = (root / ".stage/work/retrospectives/R-00000099.md").read_text(
                encoding="utf-8"
            )
            rerun = run(root, "W-00000001", "--allocate-retrospective")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertEqual("R-00000099", proc.stdout.strip())
        self.assertIn("id: R-00000099\nwork_item: W-00000001\n", allocated)
        self.assertEqual(card_before, card_after)
        self.assertEqual(0, rerun.returncode, rerun.stderr)
        self.assertEqual("R-00000099", rerun.stdout.strip())

    def test_allocate_retrospective_follows_a_chain_of_owners(self):
        tmp, root = self.make_for_allocation()
        with tmp:
            self.write_retrospective(root, "archived", "R-00000001", "W-00000099")
            self.write_retrospective(root, "current", "R-00000099", "W-00000007")

            proc = run(root, "W-00000001", "--allocate-retrospective")
            allocated = root / ".stage/work/retrospectives/R-00000007.md"
            owner_line = allocated.read_text(encoding="utf-8").splitlines()[2]

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertEqual("R-00000007", proc.stdout.strip())
        self.assertEqual("work_item: W-00000001", owner_line)

    def test_allocate_retrospective_does_not_count_records(self):
        # Two copies split from the same state each allocate for a different
        # card whose own number is taken. Taking "the last number plus one"
        # would give both R-00000061.
        tmp, root = self.make_for_allocation()
        with tmp:
            self.write_retrospective(root, "archived", "R-00000001", "W-00000050")
            self.write_retrospective(root, "archived", "R-00000002", "W-00000060")
            card = root / ".stage/work/current/W-00000001/_story.md"
            second = root / ".stage/work/current/W-00000002/_story.md"
            second.parent.mkdir(parents=True)
            second.write_text(
                card.read_text(encoding="utf-8").replace("W-00000001", "W-00000002"),
                encoding="utf-8",
            )
            copy = Path(tmp.name + "-copy")
            shutil.copytree(root, copy)
            self.addCleanup(shutil.rmtree, copy, True)

            first = run(root, "W-00000001", "--allocate-retrospective")
            other = run(copy, "W-00000002", "--allocate-retrospective")

        self.assertEqual(0, first.returncode, first.stderr)
        self.assertEqual(0, other.returncode, other.stderr)
        self.assertEqual("R-00000050", first.stdout.strip())
        self.assertEqual("R-00000060", other.stdout.strip())

    def test_allocate_retrospective_reuses_bound_retrospective_off_the_chain(self):
        # A retrospective someone numbered by hand stays the item's one
        # retrospective when the card already points to it.
        tmp, root = self.make(retro="pending", ref="R-00000168", with_ref_file=False)
        with tmp:
            (root / ".stage/work/retrospectives/_template.md").write_text(
                "---\nid: R-00000000\nwork_item: W-00000000\n---\n", encoding="utf-8"
            )
            self.write_retrospective(root, "current", "R-00000168", "W-00000001")
            self.write_retrospective(root, "archived", "R-00000001", "W-00000099")

            proc = run(root, "W-00000001", "--allocate-retrospective")
            fallback_exists = (root / ".stage/work/retrospectives/R-00000099.md").exists()

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertEqual("R-00000168", proc.stdout.strip())
        self.assertFalse(fallback_exists)

    def test_allocate_retrospective_stops_when_owner_is_not_a_work_item(self):
        tmp, root = self.make_for_allocation()
        with tmp:
            self.write_retrospective(root, "archived", "R-00000001", "")

            proc = run(root, "W-00000001", "--allocate-retrospective")
            leftovers = sorted(
                path.name for path in (root / ".stage/work/retrospectives").glob("R-*.md")
            )

        self.assertEqual(1, proc.returncode)
        self.assertIn("R-00000001 is already archived for an unknown work item", proc.stderr)
        self.assertIn("not W-00000001", proc.stderr)
        self.assertEqual([], leftovers)

    def test_allocate_retrospective_stops_when_owners_loop(self):
        # W-00000002 owning two retrospectives is inconsistent; the walk
        # R-1 -> R-2 -> R-3 -> R-2 must stop instead of spinning.
        tmp, root = self.make_for_allocation()
        with tmp:
            self.write_retrospective(root, "archived", "R-00000001", "W-00000002")
            self.write_retrospective(root, "archived", "R-00000002", "W-00000003")
            self.write_retrospective(root, "archived", "R-00000003", "W-00000002")

            proc = run(root, "W-00000001", "--allocate-retrospective")
            leftovers = sorted(
                path.name for path in (root / ".stage/work/retrospectives").glob("R-*.md")
            )

        self.assertEqual(1, proc.returncode)
        self.assertIn("returns to R-00000002", proc.stderr)
        self.assertEqual([], leftovers)

    def test_allocate_retrospective_reuses_preferred_id_owned_by_item(self):
        tmp, root = self.make(retro="pending")
        with tmp:
            retrospective_root = root / ".stage/work/retrospectives"
            template = retrospective_root / "_template.md"
            template.write_text(
                "---\nid: R-00000000\nwork_item: W-00000000\n---\n",
                encoding="utf-8",
            )
            preferred = retrospective_root / "R-00000001.md"
            preferred.write_text(
                "---\nid: R-00000001\nwork_item: W-00000001\n---\n\nexisting\n",
                encoding="utf-8",
            )
            before = preferred.read_text(encoding="utf-8")

            proc = run(root, "W-00000001", "--allocate-retrospective")
            after = preferred.read_text(encoding="utf-8")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertEqual("R-00000001", proc.stdout.strip())
        self.assertEqual(before, after)

    def test_allocate_retrospective_reuses_current_id_when_same_id_is_archived(self):
        tmp, root = self.make(retro="pending")
        with tmp:
            retrospective_root = root / ".stage/work/retrospectives"
            template = retrospective_root / "_template.md"
            template.write_text(
                "---\nid: R-00000000\nwork_item: W-00000000\n---\n",
                encoding="utf-8",
            )
            current = retrospective_root / "R-00000001.md"
            current.write_text(
                "---\nid: R-00000001\nwork_item: W-00000001\n---\n\ncurrent\n",
                encoding="utf-8",
            )
            archived = (
                root / ".stage/official/work/archive/retrospectives/R-00000001.md"
            )
            archived.parent.mkdir(parents=True)
            archived.write_text(
                "---\nid: R-00000001\nwork_item: W-00000001\n---\n\narchived\n",
                encoding="utf-8",
            )
            before = current.read_text(encoding="utf-8")

            proc = run(root, "W-00000001", "--allocate-retrospective")
            after = current.read_text(encoding="utf-8")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertEqual("R-00000001", proc.stdout.strip())
        self.assertEqual(before, after)

    def test_allocate_retrospective_reports_same_item_archived_id_as_blocking(self):
        tmp, root = self.make(retro="pending", with_ref_file=False)
        with tmp:
            retrospective_root = root / ".stage/work/retrospectives"
            template = retrospective_root / "_template.md"
            template.write_text(
                "---\nid: R-00000000\nwork_item: W-00000000\n---\n",
                encoding="utf-8",
            )
            archived = (
                root / ".stage/official/work/archive/retrospectives/R-00000001.md"
            )
            archived.parent.mkdir(parents=True)
            archived.write_text(
                "---\nid: R-00000001\nwork_item: W-00000001\n---\n",
                encoding="utf-8",
            )

            proc = run(root, "W-00000001", "--allocate-retrospective")

        self.assertEqual(1, proc.returncode)
        self.assertIn("R-00000001", proc.stderr)
        self.assertIn("already archived for W-00000001", proc.stderr)
        self.assertIn("cannot reserve it as current", proc.stderr)
        self.assertNotIn("not W-00000001", proc.stderr)
        self.assertFalse((retrospective_root / "R-00000001.md").exists())

    def test_refuses_non_final_promotion(self):
        tmp, root = self.make(promotion="pending")
        with tmp:
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("promotion", proc.stderr)

    def test_refuses_no_check(self):
        tmp, root = self.make()
        with tmp:
            proc = run(root, "W-00000001")
            self.assertEqual(proc.returncode, 1)
            self.assertIn("no --check", proc.stderr)

    def test_item_acceptance_closes_without_check_argument(self):
        tmp, root = self.make(acceptance='\n  - "python3 -c \\"print(123)\\""')
        with tmp:
            proc = run(root, "W-00000001")
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("status: completed", item)
        self.assertIn("print(123)", item)
        self.assertIn("verification passed on 1 check(s)", proc.stdout)

    def test_item_acceptance_and_cli_checks_are_merged(self):
        tmp, root = self.make(acceptance='\n  - "python3 -c \\"print(123)\\""')
        with tmp:
            proc = run(
                root,
                "W-00000001",
                "--check",
                'python3 -c "print(456)"',
            )
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("print(123)", item)
        self.assertIn("print(456)", item)

    def test_a_check_argument_repeating_a_stored_check_runs_and_is_recorded_once(self):
        tmp, root = self.make(acceptance='\n  - "python3 -c \\"print(123)\\""')
        with tmp:
            proc = run(
                root,
                "W-00000001",
                "--check",
                'python3 -c "print(123)"',
                "--check",
                'python3 -c "print(456)"',
            )
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("verification passed on 2 check(s)", proc.stdout)
        record = next(line for line in item.splitlines() if line.startswith("- Checks at close"))
        self.assertIn("2 passed", record)
        self.assertEqual(1, record.count("print(123)"))
        self.assertEqual(1, record.count("print(456)"))

    def test_failing_item_acceptance_changes_nothing(self):
        tmp, root = self.make(
            acceptance='\n  - "python3 -c \\"import sys; sys.exit(1)\\""'
        )
        with tmp:
            proc = run(root, "W-00000001")
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(1, proc.returncode)
        self.assertIn("status: active", item)
        self.assertIn("verification: pending", item)

    def test_check_output_with_backslashes_does_not_crash(self):
        # Regression: check output is spliced into the Verification section; it must
        # not be read as regex-replacement escapes (\1, \U...) — that once crashed
        # set_section and left the item permanently un-closable.
        tmp, root = self.make()
        with tmp:
            proc = run(root, "W-00000001", "--check", r"""python3 -c "print(r'C:\Users\x back \1 \d+')" """)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8")
            self.assertIn("status: completed", item)
            self.assertIn(r"C:\Users\x", item)

    def test_refuses_item_without_verification_section(self):
        tmp, root = self.make()
        with tmp:
            p = root / ".stage/work/current/W-00000001/_story.md"
            p.write_text(p.read_text(encoding="utf-8").replace("## Verification\n", "## Notes\n"), encoding="utf-8")
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("Verification", proc.stderr)

    def _write_review(self, root, review, *, add_verdict=True):
        import json

        self.init_git(root)
        source = root / "src/app.py"
        source.parent.mkdir(parents=True)
        source.write_text("print('committed review material')\n", encoding="utf-8")
        subprocess.run(["git", "add", "src/app.py"], cwd=root, check=True)
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Stage Test",
                "-c",
                "user.email=stage-test@example.com",
                "commit",
                "-q",
                "-m",
                "test: add review material",
            ],
            cwd=root,
            check=True,
        )
        rendered_review = review
        if add_verdict:
            rendered_review = {
                key: (
                    {
                        name: (
                            approving_reviewer_command(command)
                            if command
                            else command
                        )
                        for name, command in value.items()
                    }
                    if key in {"reviewers", "strengths"}
                    else value
                )
                for key, value in review.items()
            }
        (root / ".stage/settings.json").write_text(
            json.dumps({"schema_version": 5, "review": rendered_review}),
            encoding="utf-8",
        )

    def test_configured_review_runs_and_records(self):
        tmp, root = self.make(review="pending")
        with tmp:
            self._write_review(
                root,
                {
                    "strengths": {
                        "standard": python_command(
                            "print(''.join(['configured ', 'verdict retained']))"
                        )
                    },
                    "stages": {"implementation": "standard"},
                },
            )
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )
            self.assertIn(
                f"- Review at close {date.today().isoformat()} by reviewer: approved (1 PASS ran)",
                item,
            )
            self.assertIn(
                "configured verdict retained",
                (
                    root / ".stage/.runtime/driver/logs/W-00000001.md"
                ).read_text(encoding="utf-8"),
            )

    def test_passing_review_records_each_criterion_verdict_without_reasons_on_card(self):
        tmp, root = self.make(review="pending")
        with tmp:
            reviewer = python_command(
                "import json, os\n"
                "from pathlib import Path\n"
                "Path(os.environ['STAGE_REVIEW_VERDICT_FILE']).write_text(json.dumps({"
                "'criteria': ["
                "{'criterion': 'Archive keeps evidence files', 'verdict': 'PASS', 'method': 'ran', "
                "'reason': 'test_archive_work covers each file kind'}, "
                "{'criterion': 'Docs match the code', 'verdict': 'PASS', 'method': 'ran', "
                "'reason': 'review.md names the ``` fenced block'}"
                "], 'approved': True}), encoding='utf-8')"
            )
            self._write_review(
                root,
                {"strengths": {"standard": reviewer}, "stages": {"implementation": "standard"}},
                add_verdict=False,
            )

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn(
            f"- Review at close {date.today().isoformat()} by reviewer: "
            "approved (1 PASS ran, 2 PASS ran)",
            item,
        )
        self.assertNotIn("test_archive_work covers each file kind", item)
        self.assertNotIn("```", item)

    def review_path_cases(self, command: str) -> tuple[tuple[str, dict, dict], ...]:
        return (
            (
                "review pending",
                {"review": "pending"},
                {"strengths": {"standard": command}, "stages": {"implementation": "standard"}},
            ),
            ("autonomous independent review", {"autonomous": "true"}, {"reviewers": {"claude": command}}),
        )

    def test_review_gets_its_own_timeout_longer_than_the_check_timeout(self):
        command = python_command("import time; time.sleep(2); print('slow review done')")
        for label, item_fields, review in self.review_path_cases(command):
            with self.subTest(path=label):
                tmp, root = self.make(**item_fields)
                with tmp:
                    self._write_review(root, review)

                    proc = run(root, "W-00000001", "--check", PASSING_CHECK, "--timeout", "1")
                    item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                        encoding="utf-8"
                    )

                self.assertEqual(0, proc.returncode, proc.stderr)
                self.assertIn("review: passed", item)
                self.assertIn("status: completed", item)

    def test_review_timeout_argument_bounds_the_review_command(self):
        command = python_command("import time; time.sleep(5)")
        for label, item_fields, review in self.review_path_cases(command):
            with self.subTest(path=label):
                tmp, root = self.make(**item_fields)
                with tmp:
                    self._write_review(root, review, add_verdict=False)

                    proc = run(
                        root, "W-00000001", "--check", PASSING_CHECK, "--review-timeout", "1"
                    )
                    item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                        encoding="utf-8"
                    )

                self.assertEqual(1, proc.returncode, proc.stderr)
                self.assertIn("review did not pass", proc.stderr)
                self.assertIn("[TIMED OUT after 1s] (--review-timeout)", proc.stderr)
                self.assertIn("status: active", item)

    def test_check_timeout_argument_bounds_checks_not_reviews(self):
        tmp, root = self.make(review="pending")
        with tmp:
            self._write_review(
                root,
                {
                    "strengths": {"standard": python_command("print('review not reached')")},
                    "stages": {"implementation": "standard"},
                },
            )

            proc = run(
                root,
                "W-00000001",
                "--check",
                python_command("import time; time.sleep(5)"),
                "--timeout",
                "1",
                "--review-timeout",
                "3600",
            )
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(1, proc.returncode, proc.stderr)
        self.assertIn("check failed", proc.stderr)
        self.assertIn("[TIMED OUT after 1s] (--timeout)", proc.stderr)
        self.assertIn("status: active", item)

    def test_run_check_timeout_ends_the_whole_process_tree_in_time(self):
        # A shell (cmd.exe on Windows) or a script that starts its own child leaves a
        # descendant holding the output pipes. On Windows the call then waited for that
        # descendant; on POSIX it returned and left the descendant running. The time limit
        # must end the descendant on both (W-00000381). The bound and the marker delay come
        # from run_bounded's own drain limit, and a failure says where the time went
        # (W-00000468, DE-00000119).
        close_work = load_close_module()
        limit = 1
        bound = process_tree_timing.elapsed_bound(close_work.run_bounded, limit)
        delay = process_tree_timing.marker_delay(close_work.run_bounded, limit)
        check_at = process_tree_timing.marker_check_time(close_work.run_bounded, limit)
        for label in ("direct", "grandchild"):
            with self.subTest(command=label):
                with tempfile.TemporaryDirectory() as tmp:
                    marker = Path(tmp) / "survived.txt"
                    sleeper = (
                        f"import time; from pathlib import Path; time.sleep({delay}); "
                        f"Path({str(marker)!r}).write_text('x', encoding='utf-8')"
                    )
                    command = python_command(
                        sleeper
                        if label == "direct"
                        else "import subprocess, sys\n"
                        f"subprocess.run([sys.executable, '-c', {sleeper!r}])"
                    )
                    with process_tree_timing.timed_tree_kill(close_work.run_bounded) as timings:
                        started = time.monotonic()
                        ok, evidence, _ = close_work.run_check(
                            command, limit, Path(tmp), timeout_source="--timeout"
                        )
                        elapsed = time.monotonic() - started
                    time.sleep(max(0.0, check_at - elapsed))
                    survived = marker.exists()

                breakdown = process_tree_timing.describe(
                    close_work.run_bounded, limit, elapsed, timings
                )
                self.assertFalse(ok)
                self.assertIn("[TIMED OUT after 1s] (--timeout)", evidence)
                self.assertLess(elapsed, bound, breakdown)
                self.assertFalse(
                    survived, f"a descendant outlived the time limit; {breakdown}"
                )

    def test_timeouts_default_to_900_for_checks_and_3600_for_reviews(self):
        for label, item_fields, review in self.review_path_cases(python_command("print(1)")):
            with self.subTest(path=label):
                tmp, root = self.make(**item_fields)
                with tmp:
                    self._write_review(root, review)
                    close_work = load_close_module()
                    real_run_check = close_work.run_check
                    calls: list[tuple[str, int]] = []

                    def recording_run_check(command, timeout, cwd, env=None, timeout_source=""):
                        calls.append(("review" if env is not None else "check", timeout))
                        return real_run_check(
                            command, timeout, cwd, env=env, timeout_source=timeout_source
                        )

                    argv = ["close_work.py", "--project-root", str(root), "W-00000001"]
                    with mock.patch.object(
                        close_work, "run_check", recording_run_check
                    ), mock.patch.object(
                        sys, "argv", [*argv, "--check", PASSING_CHECK]
                    ), mock.patch("sys.stdout"), mock.patch("sys.stderr"):
                        exit_code = close_work.main()

                self.assertEqual(0, exit_code)
                self.assertEqual([("check", 900), ("review", 3600)], calls)

    def test_review_commands_receive_absolute_work_item_path(self):
        cases = (
            (
                "staged review",
                {"review": "pending"},
                {
                    "strengths": {
                        "standard": python_command(
                            "import os; print(os.environ['STAGE_WORK_ITEM_PATH'])"
                        )
                    },
                    "stages": {"implementation": "standard"},
                },
            ),
            (
                "independent review",
                {"autonomous": "true"},
                {
                    "reviewers": {
                        "claude": python_command(
                            "import os; print(os.environ['STAGE_WORK_ITEM_PATH'])"
                        )
                    }
                },
            ),
        )
        for label, item_fields, review_config in cases:
            with self.subTest(label=label):
                tmp, root = self.make(**item_fields)
                with tmp:
                    self._write_review(root, review_config)
                    proc = run(
                        root,
                        "W-00000001",
                        "--check",
                        python_command("print(1)"),
                    )
                    item_path = (
                        root / ".stage/work/current/W-00000001/_story.md"
                    ).resolve()
                    log = (
                        root / ".stage/.runtime/driver/logs/W-00000001.md"
                    ).read_text(encoding="utf-8")

                self.assertEqual(0, proc.returncode, proc.stderr)
                self.assertIn(str(item_path), log)

    def test_review_receives_log_path_and_appends_criterion_verdict(self):
        tmp, root = self.make(review="pending")
        with tmp:
            command = python_command(
                "import os; from pathlib import Path; "
                "log = Path(os.environ['STAGE_WORK_LOG_PATH']); "
                "assert '## 책임 경계' in log.read_text(encoding='utf-8'); "
                "print('CRITERIA VERDICT:\\n"
                "- criterion: PASS - direct inspection\\n"
                "APPROVED\\n"
                "OUT-OF-CRITERIA OBSERVATIONS:\\n- None')"
            )
            self._write_review(
                root,
                {
                    "strengths": {"standard": command},
                    "stages": {"implementation": "standard"},
                },
            )

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )
            log = (
                root / ".stage/.runtime/driver/logs/W-00000001.md"
            ).read_text(encoding="utf-8")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("### Reviewer report", log)
        self.assertIn("CRITERIA VERDICT:", log)
        self.assertIn("APPROVED", log)
        self.assertNotIn("CRITERIA VERDICT:", item)
        self.assertIn(": approved (1 PASS ran)", item)

    def test_review_without_verdict_file_blocks_even_on_zero_exit(self):
        tmp, root = self.make(review="pending")
        with tmp:
            self._write_review(
                root,
                {
                    "strengths": {
                        "standard": python_command(
                            "import os\n"
                            "from pathlib import Path\n"
                            "log = Path(os.environ['STAGE_WORK_LOG_PATH'])\n"
                            "with log.open('a', encoding='utf-8') as handle:\n"
                            "    handle.write('\\n### Reviewer report\\nlooks fine\\n')"
                        )
                    },
                    "stages": {"implementation": "standard"},
                },
                add_verdict=False,
            )

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )
            log = (
                root / ".stage/.runtime/driver/logs/W-00000001.md"
            ).read_text(encoding="utf-8")

        self.assertEqual(1, proc.returncode)
        self.assertIn("review verdict file is missing", proc.stderr)
        self.assertIn("status: active", item)
        self.assertIn("looks fine", log)

    def test_review_with_invalid_verdict_json_blocks_with_specific_reason(self):
        tmp, root = self.make(review="pending")
        with tmp:
            self._write_review(
                root,
                {
                    "strengths": {
                        "standard": python_command(
                            "import os\n"
                            "from pathlib import Path\n"
                            "Path(os.environ['STAGE_REVIEW_VERDICT_FILE']).write_text("
                            "'{broken', encoding='utf-8')\n"
                            "log = Path(os.environ['STAGE_WORK_LOG_PATH'])\n"
                            "with log.open('a', encoding='utf-8') as handle:\n"
                            "    handle.write('\\n### Reviewer report\\nlooks fine\\n')"
                        )
                    },
                    "stages": {"implementation": "standard"},
                },
                add_verdict=False,
            )

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(1, proc.returncode)
        self.assertIn("review verdict file is invalid JSON", proc.stderr)
        self.assertIn("status: active", item)

    def test_out_of_criteria_fail_text_does_not_block_logged_approval(self):
        tmp, root = self.make(review="pending")
        with tmp:
            reviewer = python_command(
                "import json, os; from pathlib import Path; "
                "log = Path(os.environ['STAGE_WORK_LOG_PATH']); "
                "report = ('\\n### Reviewer report\\n"
                "CRITERIA VERDICT:\\n"
                "- criterion: PASS - success criterion is satisfied\\n"
                "APPROVED\\n"
                "OUT-OF-CRITERIA OBSERVATIONS:\\n"
                "- FAIL text here is non-blocking\\n'); "
                "log.write_text(log.read_text(encoding='utf-8') + report, "
                "encoding='utf-8'); "
                "Path(os.environ['STAGE_REVIEW_VERDICT_FILE']).write_text("
                "json.dumps({'criteria': [{'criterion': 'success criterion', "
                "'verdict': 'PASS', 'method': 'ran', 'reason': 'satisfied'}], "
                "'approved': True}), encoding='utf-8'); "
                "print('APPROVED')"
            )
            self._write_review(
                root,
                {
                    "strengths": {"standard": reviewer},
                    "stages": {"implementation": "standard"},
                },
                add_verdict=False,
            )

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)

        self.assertEqual(0, proc.returncode, proc.stderr)

    def test_review_verdict_reads_failures_from_json_without_inspecting_prose(self):
        close_work = load_close_module()
        with tempfile.TemporaryDirectory() as tmp:
            verdict_path = Path(tmp) / "review-verdict.json"
            verdict_path.write_text(
                json.dumps(
                    {
                        "criteria": [
                            {
                                "criterion": "criterion one",
                                "verdict": "PASS",
                                "method": "ran",
                                "reason": "complete",
                            },
                            {
                                "criterion": "criterion two",
                                "verdict": "FAIL",
                                "method": "read",
                                "reason": "missing regression",
                            },
                        ],
                        "approved": False,
                    }
                ),
                encoding="utf-8",
            )
            prose = (
                "CRITERIA VERDICT: PASS APPROVED\n"
                "The prior ### Reviewer report contained misleading FAIL labels."
            )

            self.assertEqual(
                ["criterion two"],
                close_work.review_verdict_failures(verdict_path),
            )
            self.assertEqual(
                "review verdict did not approve the work item",
                close_work.review_verdict_error(verdict_path),
            )
            self.assertNotIn("criterion two", prose)

    def test_missing_review_verdict_file_has_specific_error(self):
        close_work = load_close_module()
        with tempfile.TemporaryDirectory() as tmp:
            verdict_path = Path(tmp) / "review-verdict.json"

            self.assertEqual(
                "review verdict file is missing",
                close_work.review_verdict_error(verdict_path),
            )

    def test_invalid_review_verdict_json_has_specific_error(self):
        close_work = load_close_module()
        with tempfile.TemporaryDirectory() as tmp:
            verdict_path = Path(tmp) / "review-verdict.json"
            verdict_path.write_text("{broken", encoding="utf-8")

            self.assertEqual(
                "review verdict file is invalid JSON",
                close_work.review_verdict_error(verdict_path),
            )

    def test_executor_report_marker_mentioned_in_body_is_not_a_second_report(self):
        close_work = load_close_module()
        previous = "work log preamble\n"
        current = (
            previous
            + "\n### Executor report\n"
            "What changed: kept exactly one `### Executor report` section\n"
            "Why: the marker mention is ordinary report prose\n"
            "Decisions made: None\n"
            "Work not done: None\n"
            "Changed paths (JSON):\n"
            "[]\n"
            "Review request: verify the report shape\n"
        )

        self.assertEqual(
            "",
            close_work.executor_report_error(previous, current, []),
        )

    def test_executor_report_ignores_driver_owned_work_log_path(self):
        close_work = load_close_module()
        work_log_path = ".stage/.runtime/driver/logs/W-00000001.md"
        previous = "work log preamble\n"
        current = (
            previous
            + "\n### Executor report\n"
            "What changed: changed the implementation and reported the shared log\n"
            "Why: the driver owns and already knows the shared log path\n"
            "Decisions made: None\n"
            "Work not done: None\n"
            "Changed paths (JSON):\n"
            + json.dumps([work_log_path, "stage/scripts/drive.py"])
            + "\n"
            "Review request: verify the repository change\n"
        )

        self.assertEqual(
            "",
            close_work.executor_report_error(
                previous,
                current,
                ["stage/scripts/drive.py"],
                ignored_paths=[work_log_path],
            ),
        )

    def test_executor_report_rejects_reasonless_review_disposition(self):
        close_work = load_close_module()
        finding = "- criterion two: FAIL [P1] - missing regression"
        previous = (
            "### Reviewer report\n"
            "CRITERIA VERDICT:\n"
            f"{finding}\n"
            "OUT-OF-CRITERIA OBSERVATIONS:\n- None\n"
        )
        current = (
            previous
            + "\n### Executor report\n"
            "What changed: declined the finding\n"
            "Why: the reported situation does not occur\n"
            "Decisions made: None\n"
            "Work not done: None\n"
            "Changed paths (JSON):\n[]\n"
            "Review dispositions (JSON):\n"
            + json.dumps(
                [
                    {
                        "finding": finding,
                        "disposition": "decline",
                        "reason": "",
                    }
                ]
            )
            + "\n"
            "Review request: verify the disposition\n"
        )

        _dispositions, error = close_work.executor_review_dispositions(
            previous,
            current,
            [finding],
        )

        self.assertIn("requires a non-empty one-line reason", error)

    def test_executor_report_requires_decisions_and_work_not_done(self):
        close_work = load_close_module()
        previous = "work log preamble\n"
        complete = (
            "\n### Executor report\n"
            "What changed: changed one file\n"
            "Why: satisfy the card\n"
            "Decisions made: None\n"
            "Work not done: None\n"
            "Changed paths (JSON):\n[]\n"
            "Review request: verify the report shape\n"
        )
        for label in ("Decisions made", "Work not done"):
            for broken in (
                complete.replace(f"{label}: None\n", ""),
                complete.replace(f"{label}: None\n", f"{label}:\n"),
            ):
                with self.subTest(label=label, report=broken):
                    self.assertEqual(
                        f"executor work log report is missing non-empty `{label}:`",
                        close_work.executor_report_error(previous, previous + broken, []),
                    )

    def write_progress_card_and_log(self, root: Path, log: str | None) -> Path:
        item = root / ".stage/work/current/W-00000001/_story.md"
        item.write_text(
            item.read_text(encoding="utf-8").replace(
                "## Verification\n", "## Progress\n\nOperator note.\n\n## Verification\n"
            ),
            encoding="utf-8",
        )
        if log is not None:
            log_path = root / ".stage/.runtime/driver/logs/W-00000001.md"
            log_path.parent.mkdir(parents=True)
            log_path.write_text(log, encoding="utf-8")
        return item

    def test_close_copies_the_last_executor_report_onto_the_card_progress(self):
        tmp, root = self.make()
        with tmp:
            item = self.write_progress_card_and_log(
                root,
                "# Stage work log\n"
                "\n### Executor report\n"
                "What changed: first round output\n"
                "Why: first round reason\n"
                "Decisions made: chose a list over a table\n"
                "Work not done: None\n"
                "Changed paths (JSON):\n[\"a.txt\"]\n"
                "Review request: review round one\n"
                "\n### Reviewer report\n"
                "Decisions made: reviewer prose must not be copied\n"
                "\n### Executor report\n"
                "What changed: second round fixed the failed criterion\n"
                "Why: the reviewer found a missing ``` fence escape\n"
                "Decisions made: kept the list format from round one; escaped fences\n"
                "Work not done: None\n"
                "Changed paths (JSON):\n[\"a.txt\"]\n"
                "Review dispositions (JSON):\n[]\n"
                "Review request: review round two\n"
                "\n### Reviewer report\n"
                "APPROVED\n",
            )

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            text = item.read_text(encoding="utf-8")

        self.assertEqual(0, proc.returncode, proc.stderr)
        progress = text.split("## Progress\n", 1)[1].split("\n## Verification\n", 1)[0]
        self.assertIn(
            "Operator note.\n\n"
            f"### Executor report at close — {date.today().isoformat()}\n\n"
            "```\n"
            "What changed: second round fixed the failed criterion\n"
            "Why: the reviewer found a missing ``\u200b` fence escape\n"
            "Decisions made: kept the list format from round one; escaped fences\n"
            "Work not done: None\n"
            "```\n",
            progress,
        )
        for absent in ("first round", "reviewer prose", "Changed paths", "Review request"):
            self.assertNotIn(absent, progress)
        self.assertNotIn("Executor report at close", text.split("## Verification\n", 1)[1])

    def test_close_without_an_executor_report_leaves_progress_alone(self):
        for log in (None, "# Stage work log\n\nNo report yet.\n"):
            with self.subTest(log=log):
                tmp, root = self.make()
                with tmp:
                    item = self.write_progress_card_and_log(root, log)

                    proc = run(root, "W-00000001", "--check", PASSING_CHECK)
                    text = item.read_text(encoding="utf-8")

                self.assertEqual(0, proc.returncode, proc.stderr)
                self.assertIn("## Progress\n\nOperator note.\n\n## Verification\n", text)
                self.assertNotIn("Executor report at close", text)

    def test_close_refuses_a_report_without_a_progress_section(self):
        tmp, root = self.make()
        with tmp:
            log_path = root / ".stage/.runtime/driver/logs/W-00000001.md"
            log_path.parent.mkdir(parents=True)
            log_path.write_text(
                "\n### Executor report\nWhat changed: x\nWhy: y\n"
                "Decisions made: None\nWork not done: None\n",
                encoding="utf-8",
            )
            item = root / ".stage/work/current/W-00000001/_story.md"
            before = item.read_text(encoding="utf-8")

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            after = item.read_text(encoding="utf-8")

        self.assertEqual(1, proc.returncode, proc.stderr)
        self.assertIn("no '## Progress' section", proc.stderr)
        self.assertEqual(before, after)

    def test_close_owned_field_changes_are_named_and_restored(self):
        close_work = load_close_module()
        original = (
            "---\nid: W-00000001\nstatus: active\nverification: pending\n"
            "retrospective: pending\npromotion: pending\n---\n\n# Body\nverification: prose\n"
        )
        cases = {
            "changed": (
                original.replace("verification: pending", "verification: passed"),
                "verification: `pending` -> `passed`",
            ),
            "added": (
                original.replace("promotion: pending\n", "promotion: pending\nreview: passed\n"),
                "review: `` -> `passed`",
            ),
            "removed": (
                original.replace("retrospective: pending\n", ""),
                "retrospective: `pending` -> ``",
            ),
        }
        for label, (edited, expected) in cases.items():
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                card = Path(tmp) / "_story.md"
                card.write_text(original, encoding="utf-8")
                before = close_work.close_owned_fields(card)
                card.write_text(edited, encoding="utf-8")

                error = close_work.close_owned_fields_error(card, before)

                self.assertIn(expected, error)
                self.assertIn("restored them", error)
                self.assertEqual(before, close_work.close_owned_fields(card))
                self.assertIn("# Body\nverification: prose\n", card.read_text(encoding="utf-8"))

    def test_every_named_close_owned_field_is_named_and_restored(self):
        close_work = load_close_module()
        # A literal list, not CLOSE_OWNED_FIELDS: dropping a field from the code must fail here.
        fields = {
            "status": ("active", "completed"),
            "verification": ("pending", "passed"),
            "review": ("pending", "passed"),
            "retrospective": ("pending", "completed"),
            "retrospective_ref": ("", "R-00000001"),
        }
        original = "---\nid: W-00000001\n" + "".join(
            f"{name}: {before}\n".replace(": \n", ":\n") for name, (before, _after) in fields.items()
        ) + "promotion: pending\n---\n\n# Body\n"
        for name, (before, after) in fields.items():
            with self.subTest(field=name), tempfile.TemporaryDirectory() as tmp:
                card = Path(tmp) / "_story.md"
                card.write_text(original, encoding="utf-8")
                snapshot = close_work.close_owned_fields(card)
                old_line = f"{name}: {before}".rstrip()
                card.write_text(original.replace(f"{old_line}\n", f"{name}: {after}\n", 1), encoding="utf-8")

                error = close_work.close_owned_fields_error(card, snapshot)

                self.assertIn(f"{name}: `{before}` -> `{after}`", error)
                self.assertEqual(original, card.read_text(encoding="utf-8"))

    def test_promotion_and_body_edits_are_not_close_owned_changes(self):
        close_work = load_close_module()
        with tempfile.TemporaryDirectory() as tmp:
            card = Path(tmp) / "_story.md"
            card.write_text(
                "---\nid: W-1\nstatus: active\npromotion: pending\n---\n\nBody\n",
                encoding="utf-8",
            )
            before = close_work.close_owned_fields(card)
            card.write_text(
                "---\nid: W-1\nstatus: active\npromotion: not_applicable\n---\n\n"
                "Body\nstatus: completed\n",
                encoding="utf-8",
            )

            self.assertEqual("", close_work.close_owned_fields_error(card, before))

    def test_a_narrow_re_review_keeps_the_method_of_each_round(self):
        load_close_module()
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import driver_review

        def entry(criterion, verdict, method):
            return {"criterion": criterion, "verdict": verdict, "method": method, "reason": "r"}

        previous = {
            "criteria": [entry("kept", "PASS", "read"), entry("fixed", "FAIL", "unable")],
            "approved": False,
        }
        current = {"criteria": [entry("fixed", "PASS", "ran")], "approved": True}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "verdict.json"

            self.assertEqual("", driver_review.merge_narrow_review_verdict(previous, current, path))
            merged, error = driver_review.load_driver_review_verdict(path)

            self.assertEqual("", error)
            self.assertEqual(
                [("kept", "read", 1), ("fixed", "ran", 2)],
                [
                    (item["criterion"], item["method"], item["reviewed_in_round"])
                    for item in merged["criteria"]
                ],
            )
            self.assertEqual("", driver_review.review_verdict_error(path))

            # A verdict carried from before the method key cannot be merged.
            del previous["criteria"][0]["method"]
            error = driver_review.merge_narrow_review_verdict(previous, current, path)
            self.assertIn("the previous verdict has no `method`", error)
            self.assertIn("kept", error)

    def test_a_rejection_names_the_criteria_the_reviewer_could_not_judge(self):
        close_work = load_close_module()
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import driver_review

        raw = {
            "criteria": [
                {"criterion": "a", "verdict": "PASS", "method": "ran", "reason": "r"},
                {"criterion": "b", "verdict": "FAIL", "method": "unable", "reason": "r"},
                {"criterion": "c", "verdict": "FAIL", "method": "ran", "reason": "r"},
            ],
            "approved": False,
        }
        expected = (
            "review verdict did not approve the work item: the reviewer could not gather "
            "evidence for criterion 2 (method `unable`)"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "verdict.json"
            path.write_text(json.dumps(raw), encoding="utf-8")

            self.assertEqual(expected, close_work.review_verdict_error(path))
            self.assertEqual(expected, driver_review.review_verdict_error(path))

    def test_close_and_driver_share_one_verdict_validation(self):
        close_work = load_close_module()
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import driver_review

        def entry(criterion="c", verdict="PASS", reason="r", method="ran", **extra):
            entry = {"criterion": criterion, "verdict": verdict, "method": method}
            return {**entry, "reason": reason, **extra}

        def without_method():
            entry_without = entry()
            del entry_without["method"]
            return entry_without

        first_round = {
            "valid": ({"criteria": [entry()], "approved": True}, ""),
            "extra key": (
                {"criteria": [entry(note="x")], "approved": True},
                "each review criterion must contain exactly `criterion`, `verdict`, "
                "`method`, and `reason`",
            ),
            "no method": (
                {"criteria": [without_method()], "approved": True},
                "each review criterion must contain exactly `criterion`, `verdict`, "
                "`method`, and `reason`",
            ),
            "unknown method": (
                {"criteria": [entry(method="guessed")], "approved": True},
                "review criterion method must be `ran`, `read`, or `unable`",
            ),
            "read is a method": ({"criteria": [entry(method="read")], "approved": True}, ""),
            "unable and failed": (
                {"criteria": [entry(verdict="FAIL", method="unable")], "approved": False},
                "",
            ),
            "unable and passed": (
                {"criteria": [entry(method="unable")], "approved": True},
                "a review criterion whose method is `unable` must be `FAIL`: "
                "evidence the reviewer did not gather is not a pass",
            ),
            "duplicate": (
                {"criteria": [entry(), entry()], "approved": True},
                "review verdict criteria must be unique",
            ),
            "approved mismatch": (
                {"criteria": [entry(verdict="FAIL")], "approved": True},
                "review verdict approved must be true exactly when every criterion passes",
            ),
        }
        for label, (raw, expected) in first_round.items():
            with self.subTest(round="first", case=label):
                verdict, error = close_work.normalize_review_verdict(raw)
                self.assertEqual(expected, error)
                self.assertEqual(expected == "", verdict is not None)

        merged = {
            "valid": ({"criteria": [entry(reviewed_in_round=2)], "approved": True}, ""),
            "round zero": (
                {"criteria": [entry(reviewed_in_round=0)], "approved": True},
                "reviewed_in_round must be a positive integer",
            ),
            "one-line reason": (
                {"criteria": [entry(reason="a\nb", reviewed_in_round=1)], "approved": True},
                "review criterion and reason must be non-empty one-line strings",
            ),
        }
        for label, (raw, expected) in merged.items():
            with self.subTest(round="merged", case=label), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "verdict.json"
                path.write_text(json.dumps(raw), encoding="utf-8")
                verdict, error = driver_review.load_driver_review_verdict(path)
                self.assertEqual(expected, error)
                if not expected:
                    self.assertEqual(2, verdict["criteria"][0]["reviewed_in_round"])

        shared = driver_review.normalize_review_verdict.__code__
        own = close_work.normalize_review_verdict.__code__
        self.assertEqual(
            (Path(own.co_filename).resolve(), own.co_firstlineno),
            (Path(shared.co_filename).resolve(), shared.co_firstlineno),
        )

    def review_committed_paths_command(self) -> str:
        return python_command(
            "import json, os; from pathlib import Path; "
            "paths = json.loads(Path(os.environ['STAGE_CHANGED_PATHS_FILE'])"
            ".read_text(encoding='utf-8')); "
            "assert paths == ['src/app.py'], paths; "
            "print(Path(paths[0]).read_text(encoding='utf-8'), end='')"
        )

    def test_staged_review_receives_close_owned_committed_path_list(self):
        tmp, root = self.make(review="pending")
        with tmp:
            self._write_review(
                root,
                {
                    "strengths": {"standard": self.review_committed_paths_command()},
                    "stages": {"implementation": "standard"},
                },
            )

            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )
            log = (
                root / ".stage/.runtime/driver/logs/W-00000001.md"
            ).read_text(encoding="utf-8")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn(": approved (1 PASS ran)", item)
        self.assertIn("committed review material", log)

    def test_autonomous_review_receives_close_owned_committed_path_list(self):
        tmp, root = self.make(autonomous="true")
        with tmp:
            self._write_review(
                root,
                {"reviewers": {"claude": self.review_committed_paths_command()}},
            )

            proc = run(
                root,
                "W-00000001",
                "--check",
                python_command("print(1)"),
            )
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )
            log = (
                root / ".stage/.runtime/driver/logs/W-00000001.md"
            ).read_text(encoding="utf-8")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn(": approved (1 PASS ran)", item)
        self.assertIn("committed review material", log)

    def test_failed_json_verdict_refuses(self):
        tmp, root = self.make(review="pending")
        with tmp:
            command = rejecting_reviewer_command(
                "python3 -c \"print('BLOCK: found a bug')\""
            )
            self._write_review(
                root,
                {
                    "strengths": {"red-team": command},
                    "stages": {"implementation": "red-team"},
                },
                add_verdict=False,
            )
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("review verdict did not approve", proc.stderr)
            self.assertIn("status: active", (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8"))

    def test_not_required_bypasses_review_even_if_configured(self):
        # Field-driven: an item that does not declare review: pending completes
        # without running the configured review command.
        tmp, root = self.make(review="not_required")
        with tmp:
            self._write_review(root, {"strengths": {"standard": "python3 -c \"print('BLOCK: should not run')\""}, "stages": {"implementation": "standard"}})
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8")
            self.assertIn("status: completed", item)
            self.assertNotIn("should not run", item)

    def test_pending_review_becomes_passed(self):
        tmp, root = self.make(review="pending")
        with tmp:
            self._write_review(root, {"strengths": {"standard": "python3 -c \"print('review ok')\""}, "stages": {"implementation": "standard"}})
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("review: passed", (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8"))

    def test_pending_review_without_command_fails_closed(self):
        # review: pending but the stage has no configured command -> cannot honestly pass.
        tmp, root = self.make(review="pending")
        with tmp:
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("review is pending", proc.stderr)

    def test_failed_json_verdict_survives_long_prose_output(self):
        tmp, root = self.make(review="pending")
        with tmp:
            command = rejecting_reviewer_command(
                "python3 -c \"print('BLOCK: nope'); [print(i) for i in range(60)]\""
            )
            self._write_review(
                root,
                {
                    "strengths": {"red-team": command},
                    "stages": {"implementation": "red-team"},
                },
                add_verdict=False,
            )
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("status: active", (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8"))

    def test_review_strength_typo_fails_closed(self):
        tmp, root = self.make(review="pending")
        with tmp:
            self._write_review(root, {"stages": {"implementation": "redteam"}})  # not a valid strength
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("review config", proc.stderr)

    def test_review_strength_without_command_fails_closed(self):
        tmp, root = self.make(review="pending")
        with tmp:
            self._write_review(root, {"stages": {"implementation": "standard"}})  # no strengths.standard command
            proc = run(root, "W-00000001", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 1)

    def test_autonomous_item_runs_opposite_venue_reviewer_and_blocks_on_verdict(self):
        tmp, root = self.make(autonomous="true")
        with tmp:
            self._write_review(
                root,
                {
                    "reviewers": {
                        "codex": python_command("print('same venue should not run')"),
                        "claude": rejecting_reviewer_command(
                            python_command("print('BLOCK: independent rejection')")
                        ),
                    }
                },
                add_verdict=False,
            )

            proc = run(root, "W-00000001", "--check", python_command("print(1)"))
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )
            log = (
                root / ".stage/.runtime/driver/logs/W-00000001.md"
            ).read_text(encoding="utf-8")

        self.assertEqual(1, proc.returncode)
        self.assertIn("independent review did not pass", proc.stderr)
        self.assertIn("status: active", item)

    def test_autonomous_item_without_opposite_venue_reviewer_fails_closed(self):
        tmp, root = self.make(autonomous="true")
        with tmp:
            self._write_review(
                root,
                {"reviewers": {"codex": python_command("print(1)")}},
            )

            proc = run(root, "W-00000001", "--check", python_command("print(1)"))
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(1, proc.returncode)
        self.assertIn("independent review config unusable", proc.stderr)
        self.assertIn("different from item venue `codex`", proc.stderr)
        self.assertIn("status: active", item)

    def test_autonomous_item_closes_when_opposite_venue_reviewer_approves(self):
        tmp, root = self.make(autonomous="true")
        with tmp:
            self._write_review(
                root,
                {
                    "reviewers": {
                        "codex": python_command("print('same venue should not run')"),
                        "claude": python_command(
                            "print(''.join(['independent ', 'verdict retained']))"
                        ),
                    }
                },
            )

            proc = run(root, "W-00000001", "--check", python_command("print(1)"))
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )
            log = (
                root / ".stage/.runtime/driver/logs/W-00000001.md"
            ).read_text(encoding="utf-8")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("status: completed", item)
        self.assertIn("review: passed", item)
        self.assertIn(
            f"- Review at close {date.today().isoformat()} by claude: approved (1 PASS ran)",
            item,
        )
        self.assertNotIn("test reviewer inspected the inputs", item)
        self.assertIn("independent verdict retained", log)
        self.assertNotIn("same venue should not run", item)

    def test_autonomous_item_blocks_on_nonzero_reviewer_exit(self):
        tmp, root = self.make(autonomous="true")
        with tmp:
            self._write_review(
                root,
                {
                    "reviewers": {
                        "claude": python_command(
                            "import sys; print('review failed'); sys.exit(7)"
                        )
                    }
                },
            )

            proc = run(root, "W-00000001", "--check", python_command("print(1)"))
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(1, proc.returncode)
        self.assertIn("independent review did not pass", proc.stderr)
        self.assertIn("[exit 7]", proc.stderr)
        self.assertIn("status: active", item)

    def test_non_autonomous_item_ignores_independent_reviewers(self):
        tmp, root = self.make()
        with tmp:
            self._write_review(
                root,
                {
                    "reviewers": {
                        "claude": python_command("print('BLOCK: should not run')")
                    }
                },
            )

            proc = run(root, "W-00000001", "--check", python_command("print(1)"))
            item = (root / ".stage/work/current/W-00000001/_story.md").read_text(
                encoding="utf-8"
            )

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("status: completed", item)
        self.assertNotIn("should not run", item)

    def test_promotion_arg_sets_final(self):
        tmp, root = self.make(promotion="pending")
        with tmp:
            proc = run(root, "W-00000001", "--promotion", "not_applicable", "--check", PASSING_CHECK)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("promotion: not_applicable", (root / ".stage/work/current/W-00000001/_story.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
