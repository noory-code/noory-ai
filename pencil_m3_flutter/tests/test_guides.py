"""Checks that the guides and the package entry point agree with lib/src/.

Run from the repository root: python3 -m unittest discover -s pencil_m3_flutter/tests -q
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
GUIDES = sorted((PLUGIN_ROOT / "pencil" / "guide").glob("*.md"))
SOURCES = sorted((PLUGIN_ROOT / "lib" / "src").glob("*.dart"))


def token_values() -> dict[str, float]:
    source = (PLUGIN_ROOT / "lib" / "src" / "tokens.dart").read_text(encoding="utf-8")
    values = {}
    for name, body in re.findall(r"class (\w+) \{(.*?)\n\}", source, re.DOTALL):
        for member, value in re.findall(r"double (\w+) = ([\d.]+)", body):
            values[f"{name}.{member}"] = float(value)
    return values


class GuideTest(unittest.TestCase):
    def test_token_comments_and_tables_state_the_real_value(self) -> None:
        tokens = token_values()
        self.assertIn("AppSpacing.base", tokens)
        wrong = []
        for guide in GUIDES:
            for number, line in enumerate(guide.read_text(encoding="utf-8").splitlines(), 1):
                used = [t for t in re.findall(r"App\w+\.\w+", line) if t in tokens]
                if len(used) != 1:
                    continue
                stated = re.search(re.escape(used[0]) + r".*?//\s*([\d.]+)", line)
                stated = stated or re.search(r"([\d.]+)\s*dp", line)
                if stated and float(stated[1]) != tokens[used[0]]:
                    wrong.append(f"{guide.name}:{number}: {line.strip()}")
        self.assertEqual(wrong, [])

    def test_guides_name_only_classes_that_exist(self) -> None:
        source = "\n".join(p.read_text(encoding="utf-8") for p in SOURCES)
        declared = {"AppBar", *re.findall(r"class (\w+)", source)}  # AppBar is Flutter's own
        for guide in GUIDES:
            text = guide.read_text(encoding="utf-8")
            used = set(re.findall(r"\b(App[A-Z]\w+|SemanticColorPalette|ThemeColors)\.\w+", text))
            self.assertLessEqual(used, declared, guide.name)

    def test_package_entry_point_exports_every_source(self) -> None:
        entry = (PLUGIN_ROOT / "lib" / "flutter_design.dart").read_text(encoding="utf-8")
        self.assertEqual(
            set(re.findall(r"export 'src/(\w+\.dart)';", entry)), {p.name for p in SOURCES}
        )


if __name__ == "__main__":
    unittest.main()
