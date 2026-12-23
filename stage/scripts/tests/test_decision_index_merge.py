"""Pin how two branches that each add a decision merge in the pending-decision index.

`.stage/decisions/index.md` is one table that `refresh_decision_index.py` writes from the
pending records. Two branches that each added a record both changed the table's last rows, so
git stopped on the file (the merge `b144f5f3` did, W-00000474). The repository root's
`.gitattributes` now gives the file `merge=union`, and the command is run after the merge
(DE-00000122): git keeps both sides' rows without stopping, and the command writes the table
again, so a row kept twice or in the wrong order does not stay.

A checkout without the attribute still stops on the file. The command then rewrites the
conflict markers inside the table together with its rows.
"""

from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from git_test_config import isolate_git_config  # noqa: E402

isolate_git_config()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import refresh_decision_index  # noqa: E402

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
# The rule the repository root's `.gitattributes` carries for the pending-decision index.
UNION_RULE = ".stage/decisions/index.md merge=union"
# What a checkout without the rule, or GitHub's merge button, does: a three-way text merge.
TEXT_RULE = ".stage/decisions/index.md merge=text"
INDEX = Path(".stage") / "decisions" / "index.md"
PENDING = Path(".stage") / "decisions" / "pending"
HEADER = (
    "# Pending decisions\n\nThe table is generated.\n\n"
    "| Decision | Title | Decision status | Owner record | Owner status | Link |\n"
    "|---|---|---|---|---|---|\n"
)


def git(repository: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=repository,
        check=check,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def row(number: int, status: str = "decided") -> str:
    decision = f"DE-{number:08d}"
    return (
        f"| {decision} | Decision {number} | {status} | W-{number:08d} | missing | "
        f"[pending/{decision}.md](pending/{decision}.md) |\n"
    )


class DecisionIndexMergeTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.repository = Path(temporary_directory.name) / "repository"
        self.repository.mkdir()
        git(self.repository, "init", "-q", "-b", "main")
        # Merges in this test must not depend on the platform's line-ending conversion.
        git(self.repository, "config", "core.autocrlf", "false")
        (self.repository / ".gitattributes").write_bytes(f"{UNION_RULE}\n".encode())
        (self.repository / INDEX).parent.mkdir(parents=True)
        (self.repository / INDEX).write_bytes(HEADER.encode())
        self.record(1)
        self.refresh()
        git(self.repository, "add", "-A")
        git(self.repository, "commit", "-q", "-m", "base")

    def record(self, number: int, status: str = "decided") -> None:
        decision = f"DE-{number:08d}"
        path = self.repository / PENDING / f"{decision}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(
            f"---\nid: {decision}\nwork_item: W-{number:08d}\nstatus: {status}\n---\n\n"
            f"# {decision} Decision {number}\n".encode()
        )

    def refresh(self) -> bool:
        return refresh_decision_index.refresh_index(self.repository)

    def read(self) -> str:
        # Text mode: `refresh_index` writes the platform's line ending, CRLF on Windows.
        return (self.repository / INDEX).read_text(encoding="utf-8")

    def branch(self, name: str, number: int) -> None:
        """A session's branch: one new pending record and the index refreshed for it."""

        git(self.repository, "checkout", "-q", "-b", name, "main")
        self.record(number)
        self.assertTrue(self.refresh())
        git(self.repository, "add", "-A")
        git(self.repository, "commit", "-q", "-m", f"decision {number}")

    def two_sessions(self) -> None:
        """`late` adds decision 3 and `early` adds decision 2; `early` is merged to main first."""

        self.branch("late", 3)
        self.branch("early", 2)
        git(self.repository, "checkout", "-q", "main")
        git(self.repository, "merge", "-q", "--no-ff", "--no-edit", "early")
        git(self.repository, "checkout", "-q", "late")

    def without_the_rule(self) -> None:
        attributes = self.repository / ".git" / "info" / "attributes"
        attributes.parent.mkdir(parents=True, exist_ok=True)
        attributes.write_bytes(f"{TEXT_RULE}\n".encode())
        self.addCleanup(attributes.unlink)

    def test_the_repository_root_carries_the_rule(self) -> None:
        lines = (REPOSITORY_ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()

        self.assertIn(UNION_RULE, lines)

    def test_a_text_merge_stops_on_the_index(self) -> None:
        self.two_sessions()
        self.without_the_rule()

        merge = git(self.repository, "merge", "--no-edit", "main", check=False)

        self.assertNotEqual(0, merge.returncode)
        self.assertIn(f"Merge conflict in {INDEX.as_posix()}", merge.stdout)

    def test_the_union_merge_does_not_stop_and_the_refresh_orders_the_rows(self) -> None:
        self.two_sessions()

        merge = git(self.repository, "merge", "--no-edit", "main", check=False)

        self.assertEqual(0, merge.returncode, merge.stdout + merge.stderr)
        self.assertEqual("", git(self.repository, "status", "--porcelain").stdout)
        # Union kept both rows in the order of the sides, which is not the order of the records.
        self.assertEqual(HEADER + row(1) + row(3) + row(2), self.read())

        self.assertTrue(self.refresh())

        self.assertEqual(HEADER + row(1) + row(2) + row(3), self.read())
        self.assertFalse(self.refresh())

    def test_a_row_one_side_changed_is_not_kept_twice(self) -> None:
        git(self.repository, "checkout", "-q", "-b", "reopened", "main")
        self.record(1, status="open")
        self.assertTrue(self.refresh())
        git(self.repository, "commit", "-q", "-am", "reopen decision 1")
        self.branch("added", 2)

        merge = git(self.repository, "merge", "--no-edit", "reopened", check=False)

        self.assertEqual(0, merge.returncode, merge.stdout + merge.stderr)
        # Union kept the row of decision 1 as each side wrote it.
        self.assertEqual(2, self.read().count("| DE-00000001 |"))

        self.assertTrue(self.refresh())

        self.assertEqual(HEADER + row(1, status="open") + row(2), self.read())

    def test_the_refresh_rewrites_conflict_markers_inside_the_table(self) -> None:
        self.two_sessions()
        self.without_the_rule()
        merge = git(self.repository, "merge", "--no-edit", "main", check=False)
        self.assertNotEqual(0, merge.returncode)
        self.assertIn("<<<<<<< ", self.read())

        self.assertTrue(self.refresh())

        self.assertEqual(HEADER + row(1) + row(2) + row(3), self.read())
        git(self.repository, "add", INDEX.as_posix())
        commit = git(self.repository, "commit", "-q", "--no-edit", check=False)
        self.assertEqual(0, commit.returncode, commit.stdout + commit.stderr)

    def test_diff3_markers_inside_the_table_are_rewritten_too(self) -> None:
        self.two_sessions()
        self.without_the_rule()
        git(self.repository, "config", "merge.conflictStyle", "diff3")
        merge = git(self.repository, "merge", "--no-edit", "main", check=False)
        self.assertNotEqual(0, merge.returncode)
        self.assertIn("||||||| ", self.read())

        self.assertTrue(self.refresh())

        self.assertEqual(HEADER + row(1) + row(2) + row(3), self.read())

    def test_conflict_markers_outside_the_table_stop_the_refresh(self) -> None:
        stage_root = self.repository / ".stage"
        conflicted = (
            "# Pending decisions\n\n<<<<<<< HEAD\nThe table is generated.\n=======\n"
            "The table is written by a command.\n>>>>>>> other\n\n"
            + HEADER.split("\n\n", 2)[2]
            + row(1)
        )

        with self.assertRaisesRegex(
            refresh_decision_index.IndexFormatError, "conflict markers outside"
        ):
            refresh_decision_index.render_index(stage_root, conflicted)

        (self.repository / INDEX).write_text(conflicted, encoding="utf-8")
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            self.assertEqual(2, refresh_decision_index.main_for(self.repository))
        self.assertIn("conflict markers outside", stderr.getvalue())
        self.assertEqual(conflicted, self.read())


if __name__ == "__main__":
    unittest.main()
