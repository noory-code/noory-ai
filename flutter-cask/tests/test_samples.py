"""Checks that need no Flutter on the sample apps, which scripts/compile_samples.py compiles.

Run from the repository root: python3 -m unittest discover -s flutter-cask/tests -q
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

import compile_samples  # noqa: E402

ADD_COMMAND = re.compile(r"flutter pub add ([^\n`#]+)")
# 'dev:integration_test:{"sdk":"flutter"}' names integration_test
ADDED_PACKAGE = re.compile(r"(?:^|\s)'?(?:dev:)?([a-z]\w*)")
VERSION = re.compile(r"(?m)^  (\w+): (\S+)$")


class SamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.samples = compile_samples.read_samples()

    def test_reads_every_sample(self) -> None:
        for guide in sorted([*PLUGIN_ROOT.glob("skills/**/*.md"), *PLUGIN_ROOT.glob("scaffold/**/*.md")]):
            path = guide.relative_to(PLUGIN_ROOT).as_posix()
            written = guide.read_text(encoding="utf-8").count("```dart")
            with self.subTest(guide=path):
                self.assertEqual(written, sum(name.startswith(f"{path} > ") for name in self.samples))

    def test_every_sample_is_compiled_and_every_placeholder_finds_its_sample(self) -> None:
        filled = []
        for template in sorted(compile_samples.APPS.rglob("*.dart")):
            with self.subTest():
                try:
                    filled += compile_samples.fill(template, self.samples)
                except compile_samples.SampleError as error:
                    self.fail(str(error))
        problems = compile_samples.unused(self.samples, filled)
        self.assertEqual(problems, [], "\n" + "\n".join(problems))

    def test_an_app_has_the_packages_that_its_guides_install(self) -> None:
        for pubspec in sorted(compile_samples.APPS.glob("*/pubspec.yaml")):
            installed = set(re.findall(r"(?m)^  (\w+):", pubspec.read_text(encoding="utf-8")))
            templates = "".join(path.read_text(encoding="utf-8") for path in pubspec.parent.rglob("*.dart"))
            for skill in sorted(set(re.findall(r"<<(skills/[\w-]+)/", templates))):
                guide = (PLUGIN_ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                for command in ADD_COMMAND.findall(guide):
                    for package in ADDED_PACKAGE.findall(command):
                        with self.subTest(app=pubspec.parent.name, skill=skill, package=package):
                            self.assertIn(package, installed)

    def test_package_versions_are_exact(self) -> None:
        """Otherwise a new release of a package could fail a pull request that has nothing to do with it."""
        for pubspec in sorted(compile_samples.APPS.glob("*/pubspec.yaml")):
            for package, version in VERSION.findall(pubspec.read_text(encoding="utf-8")):
                if package not in ("sdk", "uses-material-design"):
                    with self.subTest(app=pubspec.parent.name, package=package):
                        self.assertRegex(version, r"^\d+\.\d+\.\d+$")


if __name__ == "__main__":
    unittest.main()
