"""Tests for the flutter-cask maintenance scripts.

Run from the repository root: python3 -m unittest discover -s flutter-cask/tests -q
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from types import ModuleType
from unittest import mock

PLUGIN_ROOT = Path(__file__).resolve().parents[1]


def load_checker() -> ModuleType:
    path = PLUGIN_ROOT / "scripts" / "check-skill-versions.py"
    spec = importlib.util.spec_from_file_location("check_skill_versions", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class NewSkillTest(unittest.TestCase):
    def new_skill(self, tmp: str, *arguments: str) -> tuple[Path, subprocess.CompletedProcess[str]]:
        plugin = Path(tmp) / "repository" / "flutter-cask"
        if not plugin.exists():
            (plugin / "skills").mkdir(parents=True)
            shutil.copy(PLUGIN_ROOT / "new-skill.py", plugin)
            shutil.copytree(PLUGIN_ROOT / "scaffold", plugin / "scaffold")
        result = subprocess.run(
            [sys.executable, str(plugin / "new-skill.py"), *arguments],
            cwd=tmp,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        return plugin, result

    def test_creates_skill_from_the_scaffold_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            first_day = date.today()
            plugin, result = self.new_skill(tmp, "flutter-dio", "dio")

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            skill = (plugin / "skills" / "flutter-dio" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: flutter-dio", skill)
            self.assertIn("flutter pub add dio", skill)
            self.assertNotIn("{{", skill)
            written = re.findall(r"\[1\.1\.0\] - (\S+)", skill)
            self.assertIn(written, [[first_day.isoformat()], [date.today().isoformat()]])

    def test_unusable_names_write_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for arguments in (
                ("../../evil", "dio"),
                (str(Path(tmp, "evil")), "dio"),
                ("--help", "dio"),
                ("My Skill", "dio"),
                ("", "dio"),
                ("flutter-dio", "My Pkg"),
                ("flutter-dio", ""),
                ("flutter-dio", "dio", "extra"),
            ):
                with self.subTest(arguments=arguments):
                    plugin, result = self.new_skill(tmp, *arguments)
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertEqual(list(plugin.joinpath("skills").iterdir()), [])
                    self.assertEqual([p.name for p in Path(tmp).iterdir()], ["repository"])
                    self.assertEqual([p.name for p in plugin.parent.iterdir()], ["flutter-cask"])


class CheckSkillVersionsTest(unittest.TestCase):
    def run_checker(self, latest: str | None) -> tuple[int, str]:
        checker = load_checker()
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                with (
                    mock.patch.object(checker, "get_latest_version", return_value=latest),
                    mock.patch.object(checker.time, "sleep"),
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    code = checker.main()
                return code, Path("version-report.md").read_text(encoding="utf-8")
            finally:
                os.chdir(previous)

    def test_unreachable_pub_dev_is_not_reported_as_up_to_date(self) -> None:
        code, report = self.run_checker(None)
        self.assertEqual(code, 1)
        self.assertNotIn("All skills are up to date", report)
        self.assertIn("could not be checked", report)

    def test_checks_every_mapped_skill_from_any_directory(self) -> None:
        _, report = self.run_checker("9.9.9")
        for skill in load_checker().PACKAGE_MAP:
            self.assertIn(f"| {skill} |", report)


if __name__ == "__main__":
    unittest.main()
