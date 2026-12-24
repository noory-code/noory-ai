"""Checks the text inside the Pencil library that every new app is started from.

Run from the repository root: python3 -m unittest discover -s pencil_m3_flutter/tests -q
"""

from __future__ import annotations

import json
import re
import sys
import unittest
from collections.abc import Iterator
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_guides import SOURCES, token_values

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
LIBRARY = PLUGIN_ROOT / "pencil" / "material-design-guide.lib.pen"
# Hangul jamo, compatibility jamo, extended jamo and syllables
KOREAN = re.compile("[\u1100-\u11ff\u3130-\u318f\ua960-\ua97f\uac00-\ud7ff]")


def strings(node: object, owner: str = "") -> Iterator[tuple[str, str]]:
    """Every key and string value, each with the id of the closest node."""
    if isinstance(node, dict):
        owner = str(node.get("id", owner))
        for key, value in node.items():
            yield owner, key
            yield from strings(value, owner)
    elif isinstance(node, list):
        for value in node:
            yield from strings(value, owner)
    elif isinstance(node, str):
        yield owner, node


class LibraryTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.strings = list(strings(json.loads(LIBRARY.read_text(encoding="utf-8"))))

    def test_library_holds_no_korean_text(self) -> None:
        self.assertGreater(len(self.strings), 1000)
        self.assertEqual([s for s in self.strings if KOREAN.search(s[1])], [])

    def test_code_samples_name_only_generated_classes(self) -> None:
        source = "\n".join(p.read_text(encoding="utf-8") for p in SOURCES)
        declared = set(re.findall(r"class (\w+)", source))
        for owner, text in self.strings:
            self.assertNotIn("flutter_design", text, owner)
            used = re.findall(
                r"\b(App[A-Z]\w+|SemanticColorPalette|ThemeColors)\.[a-z]\w*", text
            )
            # AppBar and the macOS AppIcon.appiconset folder are not ours
            self.assertLessEqual(set(used) - {"AppBar", "AppIcon"}, declared, owner)

    def test_every_palette_color_has_one_value(self) -> None:
        """Pencil shows the last value whose theme matches; the Dart code is made from the first."""
        variables = json.loads(LIBRARY.read_text(encoding="utf-8"))["variables"]
        palette = re.compile(r"(primary|secondary|tertiary|neutral|neutralVariant|error)/\d+|seed")
        names = [name for name in variables if palette.fullmatch(name)]
        self.assertEqual(len(names), 90)
        self.assertEqual([n for n in names if len(variables[n]["value"]) != 1], [])

    def test_token_comments_state_the_real_value(self) -> None:
        tokens = token_values()
        wrong = []
        for owner, text in self.strings:
            for token, value in re.findall(r"(App\w+\.\w+)[^\n]*?//\s*([\d.]+)", text):
                if token in tokens and float(value) != tokens[token]:
                    wrong.append((owner, token, value))
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()
