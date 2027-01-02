"""What a session starts with has one fixed size, however many records there are."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


STAGE_ROOT = Path(__file__).resolve().parents[2]
HOOK_ROOT = STAGE_ROOT / "hooks"
if str(HOOK_ROOT) not in sys.path:
    sys.path.insert(0, str(HOOK_ROOT))

import stage_context  # noqa: E402
import stage_paths  # noqa: E402
import stage_programs  # noqa: E402


V4_TEMPLATE_ROOT = STAGE_ROOT / "templates" / "v4" / "project-stage"
LIMIT = stage_context.SESSION_START_CHAR_LIMIT


class SessionStartTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.stage_root = self.root / ".stage"
        shutil.copytree(V4_TEMPLATE_ROOT, self.stage_root)

    def write_card(self, number: int, title: str = "A card whose title has a usual length") -> Path:
        path = self.stage_root / "work" / "current" / f"W-{number:08d}" / "_story.md"
        path.parent.mkdir(parents=True)
        path.write_text(
            f"---\nid: W-{number:08d}\ntitle: {title}\nstatus: active\nscope: src\n---\n",
            encoding="utf-8",
        )
        return path

    def write_observation(self, number: int) -> None:
        folder = self.stage_root / "state" / "observations"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"O-{number:08d}.md").write_text(
            f"---\nid: O-{number:08d}\ntitle: Seen {number}\n---\n", encoding="utf-8"
        )

    def git(self, *args: str) -> None:
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
            cwd=self.root,
            check=True,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            timeout=60,
        )

    def test_the_text_does_not_grow_with_the_number_of_records(self):
        few = stage_context.session_context(self.root)
        for number in range(1, 301):
            self.write_card(number)
            self.write_observation(number)
        many = stage_context.session_context(self.root)

        self.assertLessEqual(len(many), LIMIT)
        self.assertLess(len(many) - len(few), 20)  # digits only
        self.assertIn("300 active cards", many)
        self.assertIn("300 observations", many)
        self.assertNotIn("W-00000001", many)
        self.assertNotIn("O-00000001", many)

    def test_the_limit_holds_with_long_settings_and_many_branch_cards(self):
        settings_path, settings, error = stage_paths.read_settings(self.stage_root)
        self.assertIsNone(error)
        settings["language"] = "ko"
        settings["venue_routing"] = {f"kind-number-{n}": "claude" for n in range(60)}
        settings_path.write_text(json.dumps(settings), encoding="utf-8")
        self.git("init", "-q", "-b", "main")
        for number in range(1, 31):
            self.write_card(number, "long title " * 30)

        context = stage_context.session_context(self.root)

        self.assertLessEqual(len(context), LIMIT)
        self.assertIn("needs an active work item in `.stage/work/current/`", context)
        self.assertIn("needs a promotion intent", context)
        self.assertIn("30 active cards", context)
        self.assertIn("### Cards of this branch", context)
        self.assertIn("W-00000030", context)
        self.assertIn("To see the list:", context)

    def test_the_rules_name_the_settings_file_that_exists(self):
        folder = self.stage_root
        for name in ("settings.jsonc", "settings.json"):
            (folder / "settings.jsonc").replace(folder / name)
            self.assertIn(f"see `.stage/{name}`", stage_context.session_context(self.root))

    def test_a_card_name_the_platform_cannot_resolve_does_not_stop_the_start(self):
        card = self.write_card(1, "Changed here")
        self.git("init", "-q", "-b", "topic")
        resolve = Path.resolve

        def refusing(path, *args, **kwargs):
            if "?" in str(path):
                raise OSError(22, "The filename is incorrect", str(path))
            return resolve(path, *args, **kwargs)

        names = f".stage/bad?.md\0{card.relative_to(self.root).as_posix()}\0"
        listed = lambda _root, *args: [names] if args[0] == "ls-files" else ["topic"]  # noqa: E731
        with patch.object(Path, "resolve", refusing), \
                patch.object(stage_context, "_git_lines", listed):
            self.assertIn("Changed here", stage_context.session_context(self.root))

    def test_a_card_named_in_the_branch_is_shown_alone(self):
        self.write_card(12, "The branch card")
        self.write_card(13, "Another card")
        self.git("init", "-q", "-b", "feat/w12-thing")

        context = stage_context.session_context(self.root)

        self.assertIn("### Cards of this branch\n- W-00000012 The branch card [active]", context)
        self.assertIn("`.stage/work/current/W-00000012/_story.md`", context)
        self.assertNotIn("Another card", context)

    def test_without_a_card_name_the_cards_changed_on_the_branch_are_shown(self):
        self.write_card(1, "Settled on main")
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.git("checkout", "-qb", "topic")
        self.write_card(2, "Committed on the branch")
        self.git("add", "-A")
        self.git("commit", "-qm", "card")
        self.write_card(3, "Not committed yet")

        context = stage_context.session_context(self.root)

        self.assertNotIn("Settled on main", context)
        self.assertIn("Committed on the branch", context)
        self.assertIn("Not committed yet", context)

    def test_outside_a_repository_no_card_is_named(self):
        self.write_card(1, "Some card")

        context = stage_context.session_context(self.root)

        self.assertNotIn("Cards of this branch", context)
        self.assertIn("1 active cards", context)

    def test_the_named_command_prints_the_list(self):
        self.write_card(1, "Some card")
        context = stage_context.session_context(self.root)
        script = HOOK_ROOT / "stage_context.py"
        for platform, name in (("darwin", "python3"), ("win32", "python")):
            with patch.object(stage_programs.sys, "platform", platform):
                self.assertEqual(name, stage_programs.python_name())
        name = stage_programs.python_name()
        self.assertIn(f'`{name} "{script.as_posix()}" --project-root .`', context)

        printed = subprocess.run(
            [sys.executable, str(script), "--project-root", str(self.root)],
            check=True,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            timeout=60,
        ).stdout.decode("utf-8")

        self.assertIn("| W-00000001 | Some card |", printed)
        self.assertIn("### Active milestones", printed)


if __name__ == "__main__":
    unittest.main()
