"""The `ran` floor of a review at close (DE-00000111; `operations/review.md`, "The `ran` floor")."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from python_shell_command import python_command

import test_audit_close_evidence as audit_test
import test_close_work_record as record

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ran_floor  # noqa: E402

AUDIT = "python3 stage/scripts/audit_stage.py --project-root ."
SUITE = "python3 -m unittest discover -s stage/scripts/tests -q"


def verdict(*criteria: tuple[str, str, str]) -> dict[str, object]:
    return {
        "criteria": [
            {"criterion": f"criterion {n}", "verdict": v, "method": m, "reason": r}
            for n, (v, m, r) in enumerate(criteria, 1)
        ],
        "approved": all(v == "PASS" for v, _m, _r in criteria),
    }


class FloorRuleTest(unittest.TestCase):
    exempt = frozenset({AUDIT})

    def test_approved_without_ran_fails_when_the_card_stores_a_check(self):
        error = ran_floor.floor_error(
            verdict(("PASS", "read", "the document says so")), [SUITE], self.exempt
        )
        self.assertIn("no criterion with method `ran`", error)
        self.assertIn(SUITE, error)

    def test_one_ran_criterion_meets_the_floor(self):
        self.assertEqual(
            "",
            ran_floor.floor_error(
                verdict(("PASS", "read", "doc"), ("PASS", "ran", "ran a probe")),
                [SUITE],
                self.exempt,
            ),
        )

    def test_no_stored_check_puts_no_floor(self):
        self.assertEqual(
            "", ran_floor.floor_error(verdict(("PASS", "read", "doc")), [], self.exempt)
        )

    def test_exempt_checks_put_no_floor_after_whitespace_is_collapsed(self):
        spaced = "  python3  stage/scripts/audit_stage.py\t--project-root . "
        self.assertEqual(
            "", ran_floor.floor_error(verdict(("PASS", "read", "doc")), [spaced], self.exempt)
        )

    def test_an_exempt_check_beside_another_check_still_puts_the_floor(self):
        self.assertTrue(
            ran_floor.floor_error(verdict(("PASS", "read", "doc")), [AUDIT, SUITE], self.exempt)
        )

    def test_every_criterion_resting_on_a_recorded_check_meets_the_floor(self):
        for kind in ran_floor.RECORDED_LINE_KINDS:
            with self.subTest(kind=kind):
                self.assertEqual(
                    "",
                    ran_floor.floor_error(
                        verdict(
                            ("PASS", "read", f"read the {kind} 2026-12-01 line; did not run it"),
                            ("PASS", "read", "read the - Checked line on macOS"),
                        ),
                        [SUITE],
                        self.exempt,
                    ),
                )

    def test_a_record_fact_beside_recorded_checks_does_not_meet_the_floor(self):
        self.assertTrue(
            ran_floor.floor_error(
                verdict(
                    ("PASS", "read", "read the - Checked line on Windows"),
                    ("PASS", "read", "the document says so"),
                ),
                [SUITE],
                self.exempt,
            )
        )

    def test_a_rejecting_verdict_is_left_to_the_existing_rules(self):
        self.assertEqual(
            "", ran_floor.floor_error(verdict(("FAIL", "read", "doc")), [SUITE], self.exempt)
        )

    def test_exempt_checks_config(self):
        self.assertEqual((frozenset(), ""), ran_floor.exempt_checks({}))
        self.assertEqual(
            (frozenset({AUDIT}), ""),
            ran_floor.exempt_checks({"ran_floor_exempt_checks": [f" {AUDIT}  "]}),
        )
        for bad in ("audit", [""], [3], None):
            with self.subTest(value=bad):
                exempt, error = ran_floor.exempt_checks({"ran_floor_exempt_checks": bad})
                self.assertIsNone(exempt)
                self.assertIn("ran_floor_exempt_checks", error)


def reviewer(criteria: list[tuple[str, str, str]]) -> str:
    payload = json.dumps(verdict(*criteria))
    return python_command(
        "import os\n"
        "from pathlib import Path\n"
        f"Path(os.environ['STAGE_REVIEW_VERDICT_FILE']).write_text({payload!r}, encoding='utf-8')\n"
    )


class FloorAtCloseTest(unittest.TestCase):
    """`close_work.py` applies the floor to a review that otherwise passes."""

    def close(
        self,
        criteria: list[tuple[str, str, str]],
        acceptance: list[str],
        exempt: object = None,
    ) -> tuple[int, str, str]:
        case = record.CloseRecordTest()
        tmp, root = case.make(review="pending", review_command=reviewer(criteria))
        with tmp:
            card_path = root / ".stage/work/current/W-00000001/_story.md"
            stored = "".join(f"  - {json.dumps(command)}\n" for command in acceptance)
            card_path.write_text(
                card_path.read_text(encoding="utf-8").replace(
                    "acceptance: []\n", "acceptance:\n" + stored
                ),
                encoding="utf-8",
            )
            if exempt is not None:
                settings = root / ".stage/settings.json"
                config = json.loads(settings.read_text(encoding="utf-8"))
                config["review"]["ran_floor_exempt_checks"] = exempt
                settings.write_text(json.dumps(config), encoding="utf-8")
            proc = record.run(root, "W-00000001")
            return proc.returncode, proc.stdout + proc.stderr, case.card(root)

    def test_an_approval_with_no_ran_is_recorded_as_rejected_and_the_card_stays_open(self):
        check = python_command("print('suite')")
        code, output, card = self.close([("PASS", "read", "the document says so")], [check])

        self.assertEqual(1, code, output)
        self.assertIn("no criterion with method `ran`", output)
        self.assertIn(": rejected (1 PASS read)", card)
        self.assertIn("status: active", card)
        self.assertIn("review: pending", card)

    def test_a_ran_criterion_closes_the_card(self):
        check = python_command("print('suite')")
        code, output, card = self.close([("PASS", "ran", "ran a probe")], [check])

        self.assertEqual(0, code, output)
        self.assertIn(": approved (1 PASS ran)", card)

    def test_only_exempt_checks_close_the_card_as_before(self):
        check = python_command("print('audit')")
        code, output, card = self.close(
            [("PASS", "read", "the document says so")], [check], exempt=[check]
        )

        self.assertEqual(0, code, output)
        self.assertIn(": approved (1 PASS read)", card)

    def test_recorded_checks_close_the_card_as_before(self):
        check = python_command("print('suite')")
        code, output, card = self.close(
            [("PASS", "read", "read the - User verdict 2026-12-01 line; did not run it")], [check]
        )

        self.assertEqual(0, code, output)
        self.assertIn(": approved (1 PASS read)", card)

    def test_a_malformed_exempt_list_fails_before_the_checks_run(self):
        check = python_command("print('CHECK RAN')")
        code, output, card = self.close([("PASS", "ran", "probe")], [check], exempt="audit")

        self.assertEqual(1, code, output)
        self.assertIn("ran_floor_exempt_checks must be an array", output)
        self.assertNotIn("- Checks at close", card)
        self.assertNotIn("- Review at close", card)


class ExemptListAuditTest(unittest.TestCase):
    """The audit reports a malformed `review.ran_floor_exempt_checks` before a close trips on it."""

    def findings(self, exempt: object) -> list[tuple[str, str]]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage = root / ".stage"
            shutil.copytree(audit_test.TEMPLATE_ROOT, stage)
            (stage / "settings.jsonc").unlink()
            (stage / "settings.json").write_text(
                json.dumps(
                    {
                        "schema_version": 5,
                        "review": {
                            "strengths": {"standard": audit_test.METHOD_PROMPT},
                            "stages": {"implementation": "standard"},
                            "ran_floor_exempt_checks": exempt,
                        },
                    }
                ),
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(audit_test.AUDIT), "--project-root", str(root)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        return re.findall(r"^(ERROR|WARNING) (REVIEW\d+) \[[^\]]*\]: (.*)$", proc.stdout, re.M)

    def test_a_malformed_list_is_an_error(self):
        found = self.findings("python3 stage/scripts/audit_stage.py")

        self.assertEqual([("ERROR", "REVIEW004")], [(level, code) for level, code, _m in found])
        self.assertIn("ran_floor_exempt_checks must be an array", found[0][2])

    def test_a_list_of_commands_reports_nothing(self):
        self.assertEqual([], self.findings([AUDIT]))


if __name__ == "__main__":
    unittest.main()
