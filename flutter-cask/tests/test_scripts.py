"""Tests for the flutter-cask maintenance scripts.

Run from the repository root: python3 -m unittest discover -s flutter-cask/tests -q
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]


class NewSkillTest(unittest.TestCase):
    def test_creates_skill_from_the_scaffold_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            plugin = Path(tmp) / "flutter-cask"
            plugin.mkdir()
            shutil.copy(PLUGIN_ROOT / "new-skill.py", plugin)
            shutil.copytree(PLUGIN_ROOT / "scaffold", plugin / "scaffold")
            (plugin / "skills").mkdir()

            result = subprocess.run(
                [sys.executable, str(plugin / "new-skill.py"), "flutter-dio", "dio"],
                cwd=tmp,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            skill = (plugin / "skills" / "flutter-dio" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: flutter-dio", skill)
            self.assertIn("flutter pub add dio", skill)
            self.assertNotIn("{{", skill)


if __name__ == "__main__":
    unittest.main()
