"""A `decision_refs` value that is not a Stage id is a finding, never a crash (W-00000479).

The id parser raises on such a value. The audit let that exception end the whole run, so one card
hid every other finding of the project; start, close, and a `--decision` argument ended the same
way.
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
AUDIT = STAGE / "scripts" / "audit_stage.py"
START = STAGE / "scripts" / "start_work.py"
REGISTER = STAGE / "skills" / "stage-work" / "register_work.py"
CLOSE = STAGE / "skills" / "stage-retrospective" / "close_work.py"
TEMPLATE_ROOT = STAGE / "templates" / "v4" / "project-stage"
MALFORMED = "D-2026-01-02-A"
# One value per way of not being an id: a date, a word, a short number, an unknown prefix,
# a lower-case prefix.
MALFORMED_KINDS = (MALFORMED, "none", "DE-1", "ADR-00000001", "de-00000001")


def run(script: Path, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), "--project-root", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


class MalformedDecisionRefsTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.stage = self.root / ".stage"
        shutil.copytree(TEMPLATE_ROOT, self.stage)
        (self.stage / "settings.jsonc").unlink()
        self.write_routing("claude")

    def write_routing(self, venue: str) -> None:
        routing = {"fix": venue, "design": "claude", "qa": "codex"}
        settings = {"schema_version": 5, "venue_routing": routing}
        (self.stage / "settings.json").write_text(json.dumps(settings), encoding="utf-8")

    def register(self, *args: str) -> subprocess.CompletedProcess[str]:
        return run(
            REGISTER,
            self.root,
            *("--title", "Fix the thing", "--kind", "fix", "--scale", "story", "--scope", "src/"),
            *("--purpose", "Deliver the requested outcome."),
            *("--success-criterion", "The user can observe the requested outcome"),
            *args,
        )

    def write_card(self, item_id: str, decision_refs: str, *args: str) -> Path:
        registered = self.register("--id", item_id, *args)
        self.assertEqual(0, registered.returncode, registered.stderr)
        zone = "planned" if "--backlog" in args else "current"
        card = self.stage / "work" / zone / item_id / "_story.md"
        lines = [
            line
            for line in card.read_text(encoding="utf-8").splitlines()
            if not line.startswith("decision_refs:")
        ]
        lines.insert(lines.index("---", 1), f"decision_refs: {decision_refs}")
        card.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return card

    def write_decision(self, decision_id: str, work_item: str, authorizes: str = "") -> None:
        (self.stage / "decisions" / "pending" / f"{decision_id}.md").write_text(
            f"---\nid: {decision_id}\nwork_item: {work_item}\nstatus: decided\n"
            f"authorizes: {authorizes}\n---\n\n"
            f"# {decision_id} A decision\n\n## Principles applied\n\n- SSOT — one owner.\n",
            encoding="utf-8",
        )

    def findings(self) -> list[dict[str, str]]:
        proc = run(AUDIT, self.root, "--format", "json")
        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(1, proc.returncode, proc.stderr)
        return json.loads(proc.stdout)["findings"]

    def test_audit_names_each_bad_value_and_goes_on_to_the_next_card(self) -> None:
        self.write_card("W-00000001", ", ".join(MALFORMED_KINDS))
        self.write_card("W-00000002", "DE-00000099")

        findings = self.findings()

        malformed = [entry for entry in findings if entry["code"] == "WORK031"]
        self.assertEqual(len(MALFORMED_KINDS), len(malformed), findings)
        for value, entry in zip(MALFORMED_KINDS, malformed):
            with self.subTest(value=value):
                self.assertEqual("error", entry["severity"])
                self.assertIn("W-00000001", entry["path"])
                self.assertIn(f"`{value}`", entry["message"])
                self.assertIn("DE-NNNNNNNN", entry["message"])
                self.assertIn("## Related truth", entry["message"])
        missing = [entry for entry in findings if entry["code"] == "WORK014"]
        self.assertEqual(1, len(missing), findings)
        self.assertIn("W-00000002", missing[0]["path"])

    def test_audit_still_checks_the_valid_refs_beside_a_bad_one(self) -> None:
        self.write_card("W-00000001", f"{MALFORMED}, DE-00000001")
        self.write_decision("DE-00000001", "W-00000001")
        self.write_decision("DE-00000002", "W-00000001")

        findings = self.findings()

        self.assertEqual(1, sum(entry["code"] == "WORK031" for entry in findings), findings)
        unlisted = [entry["path"] for entry in findings if entry["code"] == "DECISION002"]
        self.assertEqual(1, len(unlisted), findings)
        self.assertIn("DE-00000002", unlisted[0])

    def test_audit_takes_no_venue_exception_from_a_bad_value(self) -> None:
        self.write_card("W-00000001", MALFORMED, "--venue", "claude")
        self.write_routing("codex")
        self.write_decision(MALFORMED, "W-00000001", authorizes="venue_exception")

        codes = [entry["code"] for entry in self.findings()]

        self.assertIn("WORK031", codes)
        self.assertIn("VENUE003", codes)

    def test_start_leaves_a_bad_value_to_the_audit(self) -> None:
        self.write_card("W-00000001", MALFORMED, "--backlog")

        proc = run(START, self.root, "W-00000001", "--scope", "src/")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertTrue((self.stage / "work" / "current" / "W-00000001" / "_story.md").is_file())

    def test_close_reads_a_bad_value_as_a_decision_it_cannot_find(self) -> None:
        card = self.write_card("W-00000001", MALFORMED)
        card.write_text(
            card.read_text(encoding="utf-8")
            .replace("retrospective: pending", "retrospective: completed")
            .replace("retrospective_ref:", "retrospective_ref: R-00000001"),
            encoding="utf-8",
        )
        (self.stage / "work" / "retrospectives" / "R-00000001.md").write_text(
            "---\nid: R-00000001\nwork_item: W-00000001\n---\n# R-00000001\n", encoding="utf-8"
        )

        proc = run(
            CLOSE, self.root, "W-00000001", "--check", "echo ok", "--promotion", "not_applicable"
        )

        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(1, proc.returncode, proc.stderr)
        self.assertIn(MALFORMED, proc.stderr)
        self.assertIn("not_applicable", proc.stderr)

    def test_a_bad_decision_argument_is_refused_by_name(self) -> None:
        self.write_routing("codex")

        proc = self.register("--venue", "claude", "--decision", MALFORMED)

        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(1, proc.returncode, proc.stderr)
        self.assertIn(f"refusing: decision {MALFORMED} not found", proc.stderr)


if __name__ == "__main__":
    unittest.main()
