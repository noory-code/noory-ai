"""Tests for the palette and Dart theme generators.

Run from the repository root: python3 -m unittest discover -s pencil_m3_flutter/tests -q
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest import mock

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
PEN_FILE = PLUGIN_ROOT / "pencil" / "material-design-guide.lib.pen"

# The palette math needs the third-party materialyoucolor package; these stand-ins give every tone t
# the gray #tttttt, so the tests can tell which tones were asked for.
_hct = ModuleType("materialyoucolor.hct")
_hct.Hct = SimpleNamespace(  # type: ignore[attr-defined]
    from_int=lambda argb: SimpleNamespace(hue=1.0, chroma=2.0, tone=3.0)
)
_tones = SimpleNamespace(tone=lambda t: 0xFF000000 | t * 0x010101)
_core_palette = ModuleType("materialyoucolor.palettes.core_palette")
_core_palette.CorePalette = SimpleNamespace(  # type: ignore[attr-defined]
    of=lambda argb: SimpleNamespace(
        **{name: _tones for name in ("a1", "a2", "a3", "n1", "n2", "error")}
    )
)
_stubs = {
    "materialyoucolor": ModuleType("materialyoucolor"),
    "materialyoucolor.hct": _hct,
    "materialyoucolor.palettes": ModuleType("materialyoucolor.palettes"),
    "materialyoucolor.palettes.core_palette": _core_palette,
}
with (
    mock.patch.dict(sys.modules, _stubs),
    mock.patch.object(sys, "path", [str(PLUGIN_ROOT / "pencil" / "md3calc"), *sys.path]),
):
    import gen_dart
    import hct_palette


def scheme_references(variables: dict[str, dict[str, object]]) -> dict[str, dict[str, str]]:
    """{scheme: {role: palette variable}} as the library defines it, such as light.surface."""
    schemes: dict[str, dict[str, str]] = {}
    for role, var in variables.items():
        for entry in var["value"] if isinstance(var["value"], list) else []:
            scheme = (entry.get("theme") or {}).get("Material Color Scheme")
            if scheme:
                schemes.setdefault(scheme, {})[role] = entry["value"].lstrip("$")
    return schemes


def dart_schemes(source: str) -> dict[str, dict[str, str]]:
    """The same as scheme_references, read from what toColorScheme() passes to ColorScheme."""
    call = source.split("=> ColorScheme(")[1].split(");")[0]
    arguments = dict(re.findall(r"(\w+): ([\w.]+),", call))
    schemes = {}
    for name, body in re.findall(
        r"static const (\w+) = _ThemeColorSet\(\n(.*?)\);", source, re.DOTALL
    ):
        fields = dict(re.findall(r"(\w+): *([\w.]+),", body))
        roles = {role: fields.get(value, value) for role, value in arguments.items()}
        roles["inverseOnSurface"] = roles.pop("onInverseSurface")
        del roles["brightness"]
        schemes[re.sub("[A-Z]", lambda m: f"-{m[0].lower()}", name)] = {
            role: re.sub(r"SemanticColorPalette\.([a-zA-Z]+)", r"\1/", value)
            for role, value in roles.items()
        }
    return schemes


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
        self.assertEqual(len(self.generate(self.pen_variables(), encoding="cp949")), 90)

    def test_alpha_and_short_hex_colors(self) -> None:
        self.assertEqual(gen_dart.hex_to_dart_color("#6750a4"), "Color(0xFF6750A4)")
        self.assertEqual(gen_dart.hex_to_dart_color("#BB0066FF"), "Color(0xFFBB0066)")
        self.assertEqual(gen_dart.hex_to_dart_color("#BB006680"), "Color(0x80BB0066)")
        self.assertEqual(gen_dart.hex_to_dart_color("#F0A"), "Color(0xFFFF00AA)")
        with self.assertRaises(SystemExit):
            gen_dart.hex_to_dart_color("$primary/40")

    def test_color_schemes_match_the_library(self) -> None:
        library = scheme_references(self.pen_variables())
        self.assertEqual((len(library), len(library["light"])), (6, 46))
        sample = (PLUGIN_ROOT / "lib" / "src" / "theme_colors.dart").read_text(encoding="utf-8")
        for name, source in (("gen_dart.py", gen_dart.THEME_COLORS_DART), ("lib/src", sample)):
            for scheme, roles in dart_schemes(source).items():
                with self.subTest(source=name, scheme=scheme):
                    self.assertEqual(roles, library[scheme])
            self.assertEqual(set(dart_schemes(source)), set(library))

    def test_first_variable_without_a_value_is_skipped(self) -> None:
        variables = {"note": {"type": "string"}, **self.pen_variables()}
        self.assertEqual(self.generate(variables)["primary40"], "0xFFB3006A")

    def run_main(self, *arguments: str) -> str:
        """Run gen_dart.main() and return the message it stops with."""
        stderr = io.StringIO()
        with (
            mock.patch.object(sys, "argv", ["gen_dart.py", *arguments]),
            contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")),
            contextlib.redirect_stderr(stderr),
            self.assertRaises(SystemExit) as stopped,
        ):
            gen_dart.main()
        self.assertNotIn(stopped.exception.code, (0, None))
        return f"{stderr.getvalue()}{stopped.exception.code}"

    def test_unusable_input_is_named_before_any_file_is_written(self) -> None:
        def without(name: str) -> str:
            return json.dumps({k: v for k, v in self.pen_variables().items() if k != name})

        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp, "vars.json"), Path(tmp, "design")
            arguments = ["--from-json", str(source), "--out", str(out)]
            self.assertIn("vars.json", self.run_main(*arguments))
            for text, expected in (
                ("", "vars.json"),
                (without("primary/40"), "primary/40"),
                (without("neutral/87"), "neutral/87"),
                (without("seed"), "seed"),
            ):
                with self.subTest(expected=expected):
                    source.write_text(text, encoding="utf-8")
                    self.assertIn(expected, self.run_main(*arguments))
            source.write_text(json.dumps(self.pen_variables()), encoding="utf-8")
            for barrel in ("Bob's App_ui", "my-app_ui", "tokens", "app_ui.dart", ""):
                with self.subTest(barrel=barrel):
                    self.assertIn("--barrel", self.run_main(*arguments, "--barrel", barrel))
            self.assertFalse(out.exists())

    def test_out_without_a_folder_name_keeps_the_barrel(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp, "vars.json")
            source.write_text(json.dumps(self.pen_variables()), encoding="utf-8")
            argv = ["gen_dart.py", "--from-json", str(source), "--out", ".", "--barrel", "app_ui"]
            previous = Path.cwd()
            os.chdir(tmp)
            try:
                with (
                    mock.patch.object(sys, "argv", argv),
                    contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")),
                ):
                    gen_dart.main()
                barrel = Path("app_ui.dart").read_text(encoding="utf-8")
            finally:
                os.chdir(previous)
            self.assertIn("export 'tokens.dart';", barrel)

    def run_in_project(self, root: Path, out: str) -> None:
        source = root / "vars.json"
        source.write_text(json.dumps(self.pen_variables()), encoding="utf-8")
        argv = ["gen_dart.py", "--from-json", str(source), "--out", str(root / out)]
        argv += ["--barrel", "app_ui"]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")),
        ):
            gen_dart.main()

    def test_theme_uses_the_material_library_of_the_app(self) -> None:
        for dependency, expected in (
            ("  material_ui: ^1.1.0", "package:material_ui/material_ui.dart"),
            ("  # material_ui: ^1.1.0", "package:flutter/material.dart"),
            ("  cupertino_icons: ^1.0.8", "package:flutter/material.dart"),
        ):
            with self.subTest(dependency=dependency), tempfile.TemporaryDirectory() as tmp:
                pubspec = f"name: app\ndependencies:\n{dependency}\n"
                Path(tmp, "pubspec.yaml").write_text(pubspec, encoding="utf-8")
                self.run_in_project(Path(tmp), "lib/src/design")
                for path in Path(tmp, "lib", "src", "design").iterdir():
                    imports = re.findall(r"import '(package:.*?)';", path.read_text("utf-8"))
                    self.assertLessEqual(
                        set(imports), {expected, "package:google_fonts/google_fonts.dart"}
                    )
                theme = Path(tmp, "lib", "src", "design", "theme.dart").read_text("utf-8")
                self.assertIn(f"import '{expected}';", theme)

    def test_files_of_the_app_are_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            own = Path(tmp, "lib", "core", "theme", "theme.dart")
            own.parent.mkdir(parents=True)
            own.write_text("final myTheme = 1;\n", encoding="utf-8")
            with self.assertRaises(SystemExit) as stopped:
                self.run_in_project(Path(tmp), "lib/core/theme")
            self.assertIn("theme.dart", str(stopped.exception.code))
            self.assertEqual([p.name for p in own.parent.iterdir()], ["theme.dart"])
            self.assertEqual(own.read_text("utf-8"), "final myTheme = 1;\n")

    def test_generated_files_are_replaced_on_the_next_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.run_in_project(Path(tmp), "lib/src/design")
            self.run_in_project(Path(tmp), "lib/src/design")

    def test_generated_headers_name_no_path_the_app_lacks(self) -> None:
        palettes = hct_palette.generate("#6750A4")["palettes"]
        palette = gen_dart.gen_semantic_color_palette(palettes, "#6750A4")
        for text in (palette, gen_dart.gen_barrel("app_ui")):
            self.assertNotIn("gen_dart.py <seed_hex>", text)


class HctPaletteTest(unittest.TestCase):
    def test_neutral_has_every_tone_the_library_uses(self) -> None:
        palettes = hct_palette.generate("#6750A4")["palettes"]
        used = {
            reference
            for roles in scheme_references(
                json.loads(PEN_FILE.read_text(encoding="utf-8"))["variables"]
            ).values()
            for reference in roles.values()
        }
        self.assertIn("neutral/94", used)
        made = {f"{name}/{tone}" for name, tones in palettes.items() for tone in tones}
        self.assertLessEqual(used, made)
        self.assertEqual(palettes["neutral"]["94"], "#5E5E5E")

    def test_seed_forms(self) -> None:
        for seed in ("#6750A4", "6750a4", " #6750A4 "):
            with self.subTest(seed=seed):
                self.assertEqual(hct_palette.generate(seed)["seedColor"], "#6750A4")
        self.assertEqual(hct_palette.generate("#67A")["seedColor"], "#6677AA")

    def test_a_mistyped_seed_stops_the_run(self) -> None:
        for seed in ("#6750A", "#6750A4 junk", "#6750A4FF", "purple", "0xFF6750A4", ""):
            with self.subTest(seed=seed), self.assertRaises(SystemExit) as stopped:
                hct_palette.generate(seed)
            self.assertIn("not a #RRGGBB color", str(stopped.exception.code))


if __name__ == "__main__":
    unittest.main()
