"""Checks on the documents flutter-cask publishes.

Run from the repository root: python3 -m unittest discover -s flutter-cask/tests -q
"""

from __future__ import annotations

import re
import unittest
from collections.abc import Iterator
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
HANGUL = re.compile("[\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3]")
LINK = re.compile(r"\]\(([^)\s]+)\)")
REFERENCE = re.compile(r"references/[\w.-]+\.md")


def documents() -> Iterator[Path]:
    for pattern in ("*.md", "*.yml", "*.json", "*.py"):
        for path in sorted(PLUGIN_ROOT.rglob(pattern)):
            if "__pycache__" not in path.parts and ".evonest" not in path.parts:
                yield path


class DocumentTest(unittest.TestCase):
    def test_documents_are_in_english(self) -> None:
        """A skill's trigger phrases are the one place another language may appear."""
        for path in documents():
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if path.name == "SKILL.md" and line.strip().startswith("triggers:"):
                    continue
                with self.subTest(file=str(path.relative_to(PLUGIN_ROOT)), line=number):
                    self.assertIsNone(HANGUL.search(line))

    def test_links_to_local_files_resolve(self) -> None:
        for path in documents():
            if path.suffix != ".md" or "scaffold" in path.parts:
                continue
            for target in LINK.findall(path.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "#")):
                    continue
                with self.subTest(file=str(path.relative_to(PLUGIN_ROOT)), link=target):
                    self.assertTrue((path.parent / target.split("#")[0]).exists())

    def test_every_reference_document_is_linked_from_its_skill(self) -> None:
        for skill in sorted((PLUGIN_ROOT / "skills").glob("*/SKILL.md")):
            text = skill.read_text(encoding="utf-8")
            linked = {name for name in LINK.findall(text) if REFERENCE.fullmatch(name)}
            present = {f"references/{path.name}" for path in skill.parent.glob("references/*.md")}
            with self.subTest(skill=skill.parent.name):
                self.assertEqual(linked, present)

    def test_readme_and_help_list_every_skill(self) -> None:
        names = {path.parent.name for path in (PLUGIN_ROOT / "skills").glob("*/SKILL.md")}
        for document in ("README.md", "skills/help/SKILL.md"):
            text = (PLUGIN_ROOT / document).read_text(encoding="utf-8")
            table = [line for line in text.splitlines() if line.startswith("|")]
            listed = set(re.findall(r"`([a-z-]+)`", "\n".join(table)))
            with self.subTest(document=document):
                self.assertEqual(names - {"help"}, listed - {"help"})

    def test_guide_descriptions_fit_the_limit_contributors_are_given(self) -> None:
        contributing = (PLUGIN_ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
        limits = {int(n) for n in re.findall(r"`description`.*?(\d+) characters", contributing)}
        self.assertEqual(len(limits), 1)
        for skill in sorted((PLUGIN_ROOT / "skills").glob("flutter-*/SKILL.md")):
            found = re.search(r"^description: (.+)$", skill.read_text(encoding="utf-8"), re.M)
            with self.subTest(skill=skill.parent.name):
                assert found is not None
                self.assertLessEqual(len(found[1]), min(limits))

    def test_samples_use_no_api_that_the_packages_removed(self) -> None:
        removed = {
            r"\.valueOrNull": "riverpod 3: value",
            r"extends GoRouteData \{": "go_router 16: with $RouteName",
            r"extends ProviderObserver[^}]*ProviderContainer container": "riverpod 3: one context",
            r"uiLocalNotificationDateInterpretation": "flutter_local_notifications 19",
            r"\bShare\.share": "share_plus 11: SharePlus.instance.share",
            r"encryptedSharedPreferences:": "flutter_secure_storage 11",
            r"Quill\w+Configurations\b": "flutter_quill 11: Config",
            r"androidSmsAutofillMethod": "pinput 5: smsRetriever",
            r"required final ": "freezed 4",
            r"observers: \[CrashlyticsTalker": "talker 5: observer",
            r"context\.read<": "belongs to the provider package, which no guide installs",
        }
        for skill in sorted((PLUGIN_ROOT / "skills").rglob("*.md")):
            samples = "\n".join(
                re.findall(r"```dart\n(.*?)```", skill.read_text(encoding="utf-8"), re.DOTALL)
            )
            for pattern, since in removed.items():
                with self.subTest(file=str(skill.relative_to(PLUGIN_ROOT)), since=since):
                    self.assertNotRegex(samples, pattern)

    def test_commands_use_no_option_that_build_runner_removed(self) -> None:
        for page in sorted(PLUGIN_ROOT.rglob("*.md")):
            if page.name == "CHANGELOG.md":
                continue
            with self.subTest(file=str(page.relative_to(PLUGIN_ROOT))):
                self.assertNotRegex(
                    page.read_text(encoding="utf-8"), r"delete-conflicting-outputs|build_runner watch -d"
                )

    def test_yaml_samples_hold_no_bare_placeholder(self) -> None:
        """`- {name}_core` is not valid YAML: the brace starts a mapping."""
        for skill in sorted((PLUGIN_ROOT / "skills").rglob("*.md")):
            text = skill.read_text(encoding="utf-8")
            for block in re.findall(r"```yaml\n(.*?)```", text, re.DOTALL):
                with self.subTest(file=str(skill.relative_to(PLUGIN_ROOT))):
                    self.assertNotRegex(block, r"(?m)^\s*(?:- |\w+: )\{\w+\}\S")


if __name__ == "__main__":
    unittest.main()
