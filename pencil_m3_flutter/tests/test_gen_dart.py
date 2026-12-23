"""Tests for the Dart theme generator.

Run from the repository root: python3 -m unittest discover -s pencil_m3_flutter/tests -q
"""

from __future__ import annotations

import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from unittest import mock

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
PEN_FILE = PLUGIN_ROOT / "pencil" / "material-design-guide.lib.pen"

# The palette math needs the third-party materialyoucolor package; JSON mode does not use it.
_palette = ModuleType("hct_palette")
_palette.generate = None  # type: ignore[attr-defined]
with (
    mock.patch.dict(sys.modules, {"hct_palette": _palette}),
    mock.patch.object(sys, "path", [str(PLUGIN_ROOT / "pencil" / "md3calc"), *sys.path]),
):
    import gen_dart


def dart_constants(source: str) -> dict[str, str]:
    return dict(re.findall(r"static const Color (\w+) = Color\((0x\w+)\);", source))


class GenDartTest(unittest.TestCase):
    def generate(self, data: object, encoding: str = "utf-8") -> dict[str, str]:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp, "vars.json")
            source.write_text(json.dumps(data), encoding="utf-8")
            out = Path(tmp, "src", "design")
            argv = ["gen_dart.py", "--from-json", str(source), "--out", str(out)]
            argv += ["--barrel", "app_ui"]
            stdout = io.TextIOWrapper(io.BytesIO(), encoding=encoding)
            with mock.patch.object(sys, "argv", argv), mock.patch.object(sys, "stdout", stdout):
                gen_dart.main()
            written = {p.name for p in out.iterdir()}
            self.assertEqual(
                written,
                {
                    "semantic_color_palette.dart",
                    "theme_colors.dart",
                    "theme.dart",
                    "tokens.dart",
                    "app_ui.dart",
                },
            )
            palette = (out / "semantic_color_palette.dart").read_text(encoding="utf-8")
            return dart_constants(palette)

    def pen_variables(self) -> dict[str, dict[str, object]]:
        variables: dict[str, dict[str, object]] = json.loads(PEN_FILE.read_text(encoding="utf-8"))[
            "variables"
        ]
        return variables

    def test_pen_file_variables_match_the_reference_palette(self) -> None:
        reference = (PLUGIN_ROOT / "lib" / "src" / "semantic_color_palette.dart").read_text(
            encoding="utf-8"
        )
        self.assertEqual(
            self.generate({"variables": self.pen_variables()}), dart_constants(reference)
        )

    def test_theme_written_as_a_string_still_works(self) -> None:
        variables = {
            name: {
                "type": var["type"],
                "value": [
                    {"theme": "/".join(next(iter(v["theme"].items()))), "value": v["value"]}
                    for v in var["value"]  # type: ignore[attr-defined]
                    if v.get("theme")
                ],
            }
            for name, var in self.pen_variables().items()
        }
        self.assertEqual(self.generate(variables)["primary40"], "0xFFB3006A")

    def test_variable_without_themes_is_skipped(self) -> None:
        variables = {**self.pen_variables(), "gap": {"type": "number", "value": 8}}
        self.assertEqual(self.generate(variables)["primary40"], "0xFFB3006A")

    def test_console_without_the_check_mark_does_not_stop_the_run(self) -> None:
        self.assertEqual(len(self.generate(self.pen_variables(), encoding="cp949")), 79)

    def test_alpha_and_short_hex_colors(self) -> None:
        self.assertEqual(gen_dart.hex_to_dart_color("#6750a4"), "Color(0xFF6750A4)")
        self.assertEqual(gen_dart.hex_to_dart_color("#BB0066FF"), "Color(0xFFBB0066)")
        self.assertEqual(gen_dart.hex_to_dart_color("#BB006680"), "Color(0x80BB0066)")
        self.assertEqual(gen_dart.hex_to_dart_color("#F0A"), "Color(0xFFFF00AA)")
        with self.assertRaises(SystemExit):
            gen_dart.hex_to_dart_color("$primary/40")


if __name__ == "__main__":
    unittest.main()
