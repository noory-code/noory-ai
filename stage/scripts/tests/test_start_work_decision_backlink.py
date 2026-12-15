"""start_work.py refuses a decision record another card owns (DE-00000118, WORK015).

On 2026-12-15 a planned card linked a decision record whose `work_item` named a
different card; start_work moved it to work/current and only the audit caught the
broken back-link afterwards.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

STAGE = Path(__file__).resolve().parents[2]
REGISTER = STAGE / "skills" / "stage-work" / "register_work.py"
START = STAGE / "scripts" / "start_work.py"
TEMPLATE_ROOT = STAGE / "templates" / "v4" / "project-stage"
SETTINGS = {"schema_version": 5, "venue_routing": {"fix": "claude"}}
ITEM = "W-00000001"
OTHER_ITEM = "W-00000999"
DECISION = "DE-00000001"


def run(script: Path, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), "--project-root", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


class StartWorkDecisionBacklinkTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.stage = self.root / ".stage"
        shutil.copytree(TEMPLATE_ROOT, self.stage)
        (self.stage / "settings.jsonc").unlink()
        (self.stage / "settings.json").write_text(json.dumps(SETTINGS), encoding="utf-8")
        registered = run(
            REGISTER,
            self.root,
            "--backlog",
            "--title",
            "Fix the thing",
            "--kind",
            "fix",
            "--scale",
            "story",
            "--scope",
            "src/",
            "--purpose",
            "Deliver the requested outcome.",
            "--success-criterion",
            "The user can observe the requested outcome",
        )
        self.assertEqual(0, registered.returncode, registered.stderr)
        self.planned = self.stage / "work" / "planned" / ITEM / "_story.md"
        text = self.planned.read_text(encoding="utf-8")
        head, separator, rest = text.partition("\n---\n")
        self.planned.write_text(
            f"{head}\ndecision_refs: {DECISION}{separator}{rest}", encoding="utf-8"
        )

    def write_decision(self, work_item: str) -> None:
        path = self.stage / "decisions" / "pending" / f"{DECISION}.md"
        path.write_text(
            f"---\nid: {DECISION}\nwork_item: {work_item}\nstatus: decided\n---\n\n"
            f"# {DECISION} A decision\n",
            encoding="utf-8",
        )

    def start(self) -> subprocess.CompletedProcess[str]:
        return run(START, self.root, ITEM, "--scope", "src/")

    def test_refuses_a_decision_bound_to_another_card(self) -> None:
        self.write_decision(OTHER_ITEM)

        proc = self.start()

        self.assertEqual(1, proc.returncode, proc.stdout)
        self.assertIn("refusing:", proc.stderr)
        self.assertIn(DECISION, proc.stderr)
        self.assertIn(OTHER_ITEM, proc.stderr)
        self.assertIn("WORK015", proc.stderr)
        self.assertTrue(self.planned.is_file())
        self.assertFalse((self.stage / "work" / "current" / ITEM).exists())

    def test_starts_with_a_reminder_when_work_item_is_empty(self) -> None:
        self.write_decision("")

        proc = self.start()

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn(f"set its work_item to {ITEM}", proc.stdout)
        self.assertTrue((self.stage / "work" / "current" / ITEM / "_story.md").is_file())

    def test_starts_without_a_reminder_when_work_item_matches(self) -> None:
        self.write_decision(ITEM)

        proc = self.start()

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertNotIn("work_item", proc.stdout)
        self.assertTrue((self.stage / "work" / "current" / ITEM / "_story.md").is_file())


if __name__ == "__main__":
    unittest.main()
