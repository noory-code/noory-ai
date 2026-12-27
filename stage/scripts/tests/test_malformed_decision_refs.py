"""A `decision_refs` value that is not a Stage id is a finding, never a crash (W-00000479).

The id parser raises on such a value. The audit let that exception end the whole run, so one card
hid every other finding of the project; start, close, and a `--decision` argument ended the same
way. Such a value names no record even when a file of that name exists, so it passes no gate. The
YAML list form ended the audit the same way and reads as the comma form.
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
# a lower-case prefix, another record family, a URL, a path to such a file, another suffix.
MALFORMED_KINDS = (
    *(MALFORMED, "none", "DE-1", "ADR-00000001", "de-00000001", "W-00000002", "O-00000001"),
    *("https://example.com/d/12", f"decisions/pending/{MALFORMED}.md", "DE-00000001.txt"),
)
# Longer than the 255 bytes a file name may have, without and with a slash.
PROSE = "agreed in the planning call to keep the old behaviour " * 6
PROSE_KINDS = (PROSE.strip(), f"see docs/{PROSE.strip()}")

# Values with a real id and something beside it.
ID_INSIDE_KINDS = (
    *("DE-00000001 # why", "[DE-00000001]", "[DE-00000009, DE-00000001]"),
    *("DE-00000001 (open)", "see DE-00000001", "DE-00000001.MD"),
)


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

    def write_decision(
        self, decision_id: str, work_item: str, authorizes: str = "", status: str = "decided"
    ) -> None:
        (self.stage / "decisions" / "pending" / f"{decision_id}.md").write_text(
            f"---\nid: {decision_id}\nwork_item: {work_item}\nstatus: {status}\n"
            f"authorizes: {authorizes}\n---\n\n"
            f"# {decision_id} A decision\n\n## Principles applied\n\n- SSOT — one owner.\n",
            encoding="utf-8",
        )

    def close(self, card: Path, promotion: str) -> subprocess.CompletedProcess[str]:
        item_id = card.parent.name
        retro_id = item_id.replace("W-", "R-")
        card.write_text(
            card.read_text(encoding="utf-8")
            .replace("retrospective: pending", "retrospective: completed")
            .replace("retrospective_ref:", f"retrospective_ref: {retro_id}"),
            encoding="utf-8",
        )
        (self.stage / "work" / "retrospectives" / f"{retro_id}.md").write_text(
            f"---\nid: {retro_id}\nwork_item: {item_id}\n---\n# {retro_id}\n", encoding="utf-8"
        )
        return run(CLOSE, self.root, item_id, "--check", "echo ok", "--promotion", promotion)

    def findings(self, allow_clean: bool = False) -> list[dict[str, str]]:
        proc = run(AUDIT, self.root, "--format", "json")
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn(proc.returncode, (0, 1) if allow_clean else (1,), proc.stderr)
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
                # split_scope collapses a repeated slash, so a URL shows one.
                shown = value.replace("//", "/")
                self.assertIn(f"`{shown}`", entry["message"])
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
        # A file of that name that authorizes a venue exception changes nothing.
        self.write_decision(MALFORMED, "W-00000001", authorizes="venue_exception")

        proc = self.close(card, "not_applicable")

        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(1, proc.returncode, proc.stderr)
        self.assertIn(MALFORMED, proc.stderr)
        self.assertIn("not_applicable", proc.stderr)

    def test_close_stops_at_an_open_file_named_by_a_bad_value(self) -> None:
        self.write_decision(MALFORMED, "W-00000001", status="open")
        for number, ref in enumerate((MALFORMED, f"decisions/pending/{MALFORMED}.md"), 1):
            with self.subTest(ref=ref):
                proc = self.close(self.write_card(f"W-0000000{number}", ref), "deferred")

                self.assertEqual(1, proc.returncode, proc.stderr)
                self.assertIn("is still open", proc.stderr)

    def test_close_stops_at_an_open_decision_whose_id_is_inside_the_value(self) -> None:
        self.write_decision("DE-00000001", "W-00000001", status="open")
        for number, ref in enumerate(ID_INSIDE_KINDS, 1):
            with self.subTest(ref=ref):
                proc = self.close(self.write_card(f"W-0000000{number}", ref), "deferred")

                self.assertEqual(1, proc.returncode, proc.stderr)
                self.assertIn("is still open", proc.stderr)

    def test_close_goes_on_when_the_decision_inside_the_value_is_settled(self) -> None:
        self.write_decision("DE-00000001", "W-00000001")

        proc = self.close(self.write_card("W-00000001", "DE-00000001 # why"), "deferred")

        self.assertEqual(0, proc.returncode, proc.stderr)

    def test_a_bad_decision_argument_is_refused_by_name(self) -> None:
        self.write_card("W-00000001", "", "--backlog", "--venue", "claude")
        self.write_routing("codex")
        refusal = f"refusing: decision {MALFORMED} not found"

        for with_file in (False, True):
            if with_file:
                self.write_decision(MALFORMED, "W-00000001", authorizes="venue_exception")
            for proc in (
                self.register("--venue", "claude", "--decision", MALFORMED),
                run(
                    START,
                    self.root,
                    *("W-00000001", "--scope", "src/", "--decision", MALFORMED),
                ),
            ):
                with self.subTest(with_file=with_file, command=Path(proc.args[1]).name):
                    self.assertNotIn("Traceback", proc.stderr)
                    self.assertEqual(1, proc.returncode, proc.stderr)
                    self.assertIn(refusal, proc.stderr)
        self.assertEqual([], list((self.stage / "work" / "current").glob("W-*")))

    def test_a_value_too_long_for_a_file_name_is_a_finding(self) -> None:
        for number, value in enumerate(PROSE_KINDS, 1):
            self.write_card(f"W-0000000{number}", value, "--backlog")
            proc = run(START, self.root, f"W-0000000{number}", "--scope", "src/")
            self.assertEqual(0, proc.returncode, proc.stderr)

        malformed = [entry for entry in self.findings() if entry["code"] == "WORK031"]

        self.assertEqual(len(PROSE_KINDS), len(malformed), malformed)

    def test_the_list_form_reads_as_the_comma_form(self) -> None:
        refs = "\n  - DE-00000001\n  - 'DE-00000002'"
        self.write_card("W-00000001", refs, "--backlog", "--venue", "claude")
        self.write_routing("codex")
        self.write_decision("DE-00000001", "W-00000001", authorizes="venue_exception")
        self.write_decision("DE-00000002", "W-00000001", status="open")

        started = run(
            START, self.root, "W-00000001", "--scope", "src/", "--decision", "DE-00000001"
        )

        self.assertEqual(0, started.returncode, started.stderr)
        card = self.stage / "work" / "current" / "W-00000001" / "_story.md"
        text = card.read_text(encoding="utf-8")
        self.assertIn("\ndecision_refs: DE-00000001, DE-00000002\n", text)
        card.write_text(
            text.replace("decision_refs: DE-00000001, DE-00000002", f"decision_refs:{refs}"),
            encoding="utf-8",
        )
        codes = {entry["code"] for entry in self.findings(allow_clean=True)}
        self.assertFalse(codes & {"WORK014", "WORK031", "DECISION002", "VENUE003"}, codes)
        closed = self.close(card, "deferred")
        self.assertEqual(1, closed.returncode, closed.stderr)
        self.assertIn("linked decision DE-00000002 is still open", closed.stderr)

    def test_an_empty_list_names_no_decision(self) -> None:
        self.write_card("W-00000001", "[]", "--backlog")

        started = run(START, self.root, "W-00000001", "--scope", "src/")
        self.assertEqual(0, started.returncode, started.stderr)
        card = self.write_card("W-00000002", "[]")
        codes = {entry["code"] for entry in self.findings(allow_clean=True)}
        self.assertFalse(codes & {"WORK014", "WORK031"}, codes)
        closed = self.close(card, "not_applicable")

        self.assertEqual(0, closed.returncode, closed.stderr)

    def test_a_milestone_takes_no_transition_from_a_bad_value(self) -> None:
        self.write_decision(MALFORMED, "")
        milestones = self.stage / "roadmap" / "milestones"
        for number, value in enumerate((MALFORMED, PROSE.strip()), 1):
            (milestones / f"M-0000000{number}.md").write_text(
                f"---\nid: M-0000000{number}\ntheme:\ndecision_refs: {value}\n---\n\n"
                f"# M-0000000{number} A milestone\n",
                encoding="utf-8",
            )

        missing = [
            entry
            for entry in self.findings()
            if entry["code"] == "CHAIN001" and "is missing" in entry["message"]
        ]

        self.assertEqual(2, len(missing), missing)


if __name__ == "__main__":
    unittest.main()
