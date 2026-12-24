"""Checks that the skills and guides fit the library and that their commands run as written.

Run from the repository root: python3 -m unittest discover -s pencil_m3_flutter/tests -q
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Iterator
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILLS = PLUGIN_ROOT / "skills"
LIBRARY = json.loads(
    (PLUGIN_ROOT / "pencil" / "material-design-guide.lib.pen").read_text(encoding="utf-8")
)


def skill(name: str) -> str:
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


def nodes(node: object) -> Iterator[dict[str, object]]:
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from nodes(value)
    elif isinstance(node, list):
        for value in node:
            yield from nodes(value)


def inline_python(text: str, marker: str) -> str:
    """The code of the `python3 -c "..."` command that holds the marker."""
    commands: list[str] = [c for c in re.findall(r'python3 -c "([^"]+)"', text) if marker in c]
    if len(commands) != 1:
        raise AssertionError(f"{len(commands)} commands hold {marker}")
    return commands[0]


class SkillTest(unittest.TestCase):
    def test_inline_python_does_not_import_from_the_current_folder(self) -> None:
        texts = [path.read_text(encoding="utf-8") for path in sorted(SKILLS.glob("*/SKILL.md"))]
        texts.append((PLUGIN_ROOT / "README.md").read_text(encoding="utf-8"))
        commands = [c for text in texts for c in re.findall(r'python3 -c "([^"]+)"', text)]
        self.assertTrue(commands)
        for command in commands:
            with self.subTest(command=command):
                self.assertTrue(command.startswith("import sys; sys.path.pop(0); "))

    def test_seed_color_tables_match_the_library(self) -> None:
        text = skill("pmf-change-seed-color")
        light, dark = text.split("**Light theme:**")[1].split("**Dark theme:**")
        for scheme, table in (("light", light), ("dark", dark)):
            library = {
                name: entry["value"].lstrip("$")
                for name, variable in LIBRARY["variables"].items()
                for entry in (variable["value"] if isinstance(variable["value"], list) else [])
                if (entry.get("theme") or {}).get("Material Color Scheme") == scheme
            }
            with self.subTest(scheme=scheme):
                self.assertEqual(dict(re.findall(r"\| `(\w+)` \| ([^|]+?) \|", table)), library)

    def test_seed_color_step_3_lists_the_tones_the_library_keeps_elsewhere(self) -> None:
        theme = {"Material Color Palette": "Default"}
        library = {
            name
            for name, variable in LIBRARY["variables"].items()
            if name.startswith("neutral/")
            and [entry.get("theme") for entry in variable["value"]] == [theme]
        }
        self.assertEqual(len(library), 11)
        rows = re.findall(
            r"\| (.+?) \| `Material Color Palette/Default` \|", skill("pmf-change-seed-color")
        )
        self.assertEqual(set(re.findall(r"neutral/\d+", "".join(rows))), library)

    def test_plugin_file_check_takes_any_path(self) -> None:
        code = inline_python(skill("pmf-init"), "hct_palette.py")
        with tempfile.TemporaryDirectory() as tmp:
            # Inside a Python string, a backslash and U or an apostrophe is a syntax error.
            root = Path(tmp, "o'brien", "a\\Users" if sys.platform != "win32" else "Users")
            scripts = root / "pencil" / "md3calc"
            scripts.mkdir(parents=True)
            command = [sys.executable, "-c", code, str(root)]
            (scripts / "hct_palette.py").touch()
            self.assertEqual(subprocess.run(command, check=False).returncode, 1)
            (scripts / "gen_dart.py").touch()
            self.assertEqual(subprocess.run(command, check=False).returncode, 0)

    def test_workspace_check_ignores_comments(self) -> None:
        code = inline_python(skill("pmf-init"), "workspace")
        for pubspec, expected in (
            ("name: a\nworkspace:\n  - app\n", "workspace project"),
            ("name: a\n# see workspace: docs\n", "standalone"),
        ):
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as tmp:
                Path(tmp, "pubspec.yaml").write_text(pubspec, encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, "-c", code],
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    check=True,
                )
                self.assertEqual(result.stdout.strip(), expected)

    def test_commands_quote_the_plugin_root_and_do_not_enter_it(self) -> None:
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            text = path.read_text(encoding="utf-8")
            for block in re.findall(r"```(?:bash)?\n(.*?)```", text, re.DOTALL):
                with self.subTest(skill=path.parent.name, block=block):
                    self.assertNotRegex(block, r"(?<![\"])<plugin-root>")
                    self.assertNotRegex(block, r"(?m)^cd ")

    def test_init_copies_every_picture_the_library_names(self) -> None:
        pictures = {
            str(fill["url"])
            for node in nodes(LIBRARY)
            if isinstance(fill := node.get("fill"), dict) and fill.get("type") == "image"
        }
        self.assertTrue(pictures)
        for picture in pictures:
            self.assertIn(f'cp "<plugin-root>/pencil/{picture}" ', skill("pmf-init"))

    def test_logo_skill_names_the_nodes_of_the_library(self) -> None:
        text = skill("pmf-change-logo")
        names = {str(node.get("id")): node.get("name") for node in nodes(LIBRARY)}
        self.assertEqual((names["tF7NK"], names["yQbUR"]), ("logo", "logoImage"))
        for node_id in ("tF7NK", "yQbUR", "NwfKo"):
            self.assertIn(node_id, text)
        self.assertNotIn("192", text)
        self.assertIn("label=I(bg, ", text)


class GuideNameTest(unittest.TestCase):
    def test_component_names_exist_in_the_library(self) -> None:
        library = {node.get("name") for node in nodes(LIBRARY) if node.get("reusable")}
        for name in ("segmented-buttons.md", "switch.md", "text-fields.md"):
            text = (PLUGIN_ROOT / "pencil" / "guide" / name).read_text(encoding="utf-8")
            named = set(re.findall(r'Component name: "([^"]+)"', text))
            with self.subTest(guide=name):
                self.assertTrue(named)
                self.assertLessEqual(named, library)

    def test_color_and_elevation_variables_exist_in_the_library(self) -> None:
        for name in ("_colors.md", "_elevation.md"):
            text = (PLUGIN_ROOT / "pencil" / "guide" / name).read_text(encoding="utf-8")
            used = {v for v in re.findall(r"\$([a-zA-Z]+(?:/\w+)?)", text) if v != "grey"}
            with self.subTest(guide=name):
                self.assertTrue(used)
                self.assertLessEqual(used, set(LIBRARY["variables"]))


if __name__ == "__main__":
    unittest.main()
