"""A Claude Code cloud session names its environment when a card enters current (DE-00000118).

On 2026-12-12 W-00000461 was registered from a Claude Code cloud session without
`--environment cloud` and without `--backlog`; venue_routing gave it venue `codex`, which
does not run there, and nothing refused it.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

STAGE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STAGE / "hooks"))
from stage_work import cloud_environment_error  # noqa: E402

REGISTER = STAGE / "skills" / "stage-work" / "register_work.py"
START = STAGE / "scripts" / "start_work.py"
TEMPLATE_ROOT = STAGE / "templates" / "v4" / "project-stage"
CLOUD = "CLAUDE_CODE_REMOTE"
CARD = "W-00000001"


def session_environment(cloud: bool) -> dict[str, str]:
    environment = {name: value for name, value in os.environ.items() if name != CLOUD}
    if cloud:
        environment[CLOUD] = "true"
    return environment


def card_args(kind: str = "development") -> tuple[str, ...]:
    return (
        "--title",
        "Card",
        "--kind",
        kind,
        "--scale",
        "story",
        "--scope",
        "src/",
        "--purpose",
        "Deliver the requested outcome.",
        "--success-criterion",
        "The user can observe the requested outcome",
    )


def frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    fields: dict[str, str] = {}
    for line in lines[1 : lines.index("---", 1)]:
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


class CloudFixture(unittest.TestCase):
    environment_venues: dict[str, str] = {"cloud": "claude"}

    def setUp(self) -> None:
        project = tempfile.TemporaryDirectory()
        self.addCleanup(project.cleanup)
        self.root = Path(project.name)
        self.stage = self.root / ".stage"
        shutil.copytree(TEMPLATE_ROOT, self.stage)
        (self.stage / "settings.jsonc").unlink()
        settings = {
            "schema_version": 5,
            "venue_routing": {"development": "codex"},
            "environment_venues": self.environment_venues,
        }
        (self.stage / "settings.json").write_text(json.dumps(settings), encoding="utf-8")

    def run_script(
        self, script: Path, *args: str, cloud: bool = True
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(script), "--project-root", str(self.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=session_environment(cloud),
        )

    def register(self, *args: str, cloud: bool = True) -> subprocess.CompletedProcess[str]:
        return self.run_script(REGISTER, *card_args(), *args, cloud=cloud)

    def current_cards(self) -> list[Path]:
        return sorted((self.stage / "work" / "current").rglob("W-*/_story.md"))

    def planned_card(self) -> Path:
        return self.stage / "work" / "planned" / CARD / "_story.md"

    def current_card(self) -> Path:
        return self.stage / "work" / "current" / CARD / "_story.md"


class RegisterInACloudSessionTest(CloudFixture):
    def test_the_2026_12_12_registration_is_refused_before_any_card(self):
        proc = self.register()

        self.assertEqual(1, proc.returncode, proc.stdout)
        self.assertIn("refusing: this is a Claude Code cloud session", proc.stderr)
        self.assertIn("--environment cloud", proc.stderr)
        self.assertIn("--backlog", proc.stderr)
        self.assertEqual([], self.current_cards())
        self.assertFalse((self.stage / "work" / "planned" / CARD).exists())

    def test_environment_cloud_registers_with_the_cloud_venue(self):
        proc = self.register("--environment", "cloud", "--review")

        self.assertEqual(0, proc.returncode, proc.stderr)
        fields = frontmatter(self.current_card())
        self.assertEqual("claude", fields["venue"])
        self.assertEqual("cloud", fields["environment"])

    def test_backlog_captures_a_planned_card(self):
        proc = self.register("--backlog")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertTrue(self.planned_card().is_file())

    def test_outside_a_cloud_session_registration_is_unchanged(self):
        proc = self.register(cloud=False)

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertEqual("codex", frontmatter(self.current_card())["venue"])

    def test_a_story_inheriting_the_epic_environment_is_not_refused(self):
        epic = self.run_script(
            REGISTER,
            "--title",
            "Epic",
            "--kind",
            "development",
            "--scale",
            "epic",
            "--scope",
            "src/",
            "--purpose",
            "Deliver the requested outcome.",
            "--success-criterion",
            "The user can observe the requested outcome",
            "--environment",
            "cloud",
            "--review",
        )
        self.assertEqual(0, epic.returncode, epic.stderr)

        proc = self.register("--parent", CARD)

        self.assertEqual(0, proc.returncode, proc.stderr)
        story = self.stage / "work" / "current" / CARD / "W-00000002" / "_story.md"
        self.assertEqual("cloud", frontmatter(story)["environment"])


class RegisterWithoutACloudDeclarationTest(CloudFixture):
    environment_venues = {"lab": "codex"}

    def test_a_project_that_declares_no_cloud_is_not_refused(self):
        proc = self.register()

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertEqual("codex", frontmatter(self.current_card())["venue"])


class StartInACloudSessionTest(CloudFixture):
    def setUp(self) -> None:
        super().setUp()
        planned = self.register("--backlog")
        self.assertEqual(0, planned.returncode, planned.stderr)

    def start(self, *args: str, cloud: bool = True) -> subprocess.CompletedProcess[str]:
        return self.run_script(START, CARD, "--scope", "src/", *args, cloud=cloud)

    def test_a_start_without_an_environment_is_refused_and_the_card_stays_planned(self):
        proc = self.start()

        self.assertEqual(1, proc.returncode, proc.stdout)
        self.assertIn("refusing: this is a Claude Code cloud session", proc.stderr)
        self.assertIn("--environment cloud", proc.stderr)
        self.assertTrue(self.planned_card().is_file())
        self.assertFalse(self.current_card().exists())

    def test_environment_cloud_starts_the_card(self):
        proc = self.start("--environment", "cloud", "--review")

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertFalse(self.planned_card().exists())
        fields = frontmatter(self.current_card())
        self.assertEqual("cloud", fields["environment"])
        self.assertEqual("claude", fields["venue"])

    def test_outside_a_cloud_session_the_start_is_unchanged(self):
        proc = self.start(cloud=False)

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertTrue(self.current_card().is_file())


class CloudEnvironmentErrorTest(CloudFixture):
    def test_only_the_value_true_marks_a_cloud_session(self):
        cases = {"absent": {}, "false": {CLOUD: "false"}, "empty": {CLOUD: ""}}
        for label, env in cases.items():
            with self.subTest(case=label):
                self.assertEqual("", cloud_environment_error(self.stage, "", env))
        self.assertNotEqual("", cloud_environment_error(self.stage, "", {CLOUD: "true"}))

    def test_a_named_environment_passes(self):
        self.assertEqual("", cloud_environment_error(self.stage, "cloud", {CLOUD: "true"}))


if __name__ == "__main__":
    unittest.main()
