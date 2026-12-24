#!/usr/bin/env python3
"""Compile and test the Dart samples of the guides.

Each directory in tests/samples/ is a Flutter app whose Dart files are templates. A line like this one
stands for the first sample under the heading "Resize" of that guide:

    // <<skills/flutter-svg/SKILL.md > Resize #1>>

Options after the name, separated by " | ", fit a sample into the file. They apply in the order given:

    from TEXT     start at the first line that begins with TEXT
    until TEXT    stop before the first line that begins with TEXT
    list          add a comma after each expression, for a sample that shows several in a row
    OLD -> NEW    replace what the guide leaves to the reader, such as "child: ..."

The filled apps are written to a temporary directory. The imports of a sample move to the top of its file.

Usage: python3 compile_samples.py [--app NAME] [--latest]
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path
from typing import NamedTuple

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
APPS = PLUGIN_ROOT / "tests" / "samples"
PLACEHOLDER = re.compile(r"\s*// <<(.+)>>")
# "lib/a.dart:3:5" (analyzer), "test/a.dart 3:5" (test), "line 3, column 5 of package:app/a.dart" (build_runner)
PLACE = re.compile(r"(?:line (\d+), column \d+ of )?([\w:./\\-]+\.dart)(?:[: ](\d+):\d+)?")


class SampleError(Exception):
    pass


class Line(NamedTuple):
    text: str
    origin: str  # name of the sample, or path of the template
    number: int  # line in that sample or template


def read_samples() -> dict[str, list[str]]:
    samples: dict[str, list[str]] = {}
    for guide in sorted([*PLUGIN_ROOT.glob("skills/**/*.md"), *PLUGIN_ROOT.glob("scaffold/**/*.md")]):
        path = guide.relative_to(PLUGIN_ROOT).as_posix()
        heading, seen = "", Counter[str]()
        in_fence, sample = False, None
        for text in guide.read_text(encoding="utf-8").splitlines():
            if text.lstrip().startswith("```"):
                in_fence, sample = not in_fence, None
                if in_fence and text.strip() == "```dart":
                    seen[heading] += 1
                    sample = samples[f"{path} > {heading} #{seen[heading]}"] = []
            elif sample is not None:
                sample.append(text)
            elif text.startswith("#") and not in_fence:
                heading = text.lstrip("#").strip()
    return samples


def fill(template: Path, samples: dict[str, list[str]]) -> list[Line]:
    path = template.relative_to(PLUGIN_ROOT).as_posix()
    lines: list[Line] = []
    for number, text in enumerate(template.read_text(encoding="utf-8").splitlines(), 1):
        if placeholder := PLACEHOLDER.fullmatch(text):
            try:
                lines += cut(placeholder[1], samples)
            except SampleError as error:
                raise SampleError(f"{path}, line {number}: {error}") from None
        else:
            lines.append(Line(text, path, number))
    return lines


def cut(placeholder: str, samples: dict[str, list[str]]) -> list[Line]:
    name, *options = placeholder.split(" | ")
    if name not in samples:
        guide = name.split(" > ")[0]
        others = "".join(f"\n    {other}" for other in samples if other.startswith(f"{guide} > "))
        raise SampleError(f"there is no sample {name}. This guide has:{others or ' no samples'}")
    lines = [Line(text, name, number) for number, text in enumerate(samples[name], 1)]
    for option in options:
        word, _, start = option.partition(" ")
        if option == "list":
            lines = [line._replace(text=end_with_comma(line.text)) for line in lines]
        elif " -> " in option:
            old, new = option.split(" -> ")
            if not any(old in line.text for line in lines):
                raise SampleError(f'{name} has no "{old}"')
            lines = [line._replace(text=line.text.replace(old, new)) for line in lines]
        elif word in ("from", "until"):
            at = next((i for i, line in enumerate(lines) if line.text.lstrip().startswith(start)), None)
            if at is None:
                raise SampleError(f'{name} has no line that begins with "{start}"')
            lines = lines[at:] if word == "from" else lines[:at]
        else:
            raise SampleError(f'unknown option "{option}"')
    return lines


def end_with_comma(text: str) -> str:
    """An expression ends on the unindented line that opens no bracket."""
    code = text.split("  //")[0].rstrip()
    if not code or code.startswith((" ", "//", "import ")) or code[-1] in "([{,;":
        return text
    return f"{code},{text[len(code):]}"


def unused(samples: dict[str, list[str]], filled: list[Line]) -> list[str]:
    """Samples, or parts of one, that no template holds. Comments and blank lines may be left out."""
    used = {(line.origin, line.number) for line in filled}
    names = {line.origin for line in filled}
    problems = []
    for name, sample in samples.items():
        code = [i for i, text in enumerate(sample, 1) if text.strip() and not text.lstrip().startswith("//")]
        missing = [str(number) for number in code if (name, number) not in used]
        if name not in names:
            problems.append(f"{name}: no template in tests/samples/ holds this sample")
        elif missing:
            problems.append(f"{name}: no template in tests/samples/ holds its lines {', '.join(missing)}")
    return problems


def in_dart_order(lines: list[Line]) -> list[Line]:
    """Imports, then parts, then the rest, with no import twice."""

    def rank(line: Line) -> int:
        return 0 if line.text.startswith("import ") else 1 if line.text.startswith("part ") else 2

    first = {line.text.split(";")[0]: line for line in reversed(lines) if rank(line) < 2}
    return sorted((x for x in lines if rank(x) == 2 or first[x.text.split(";")[0]] is x), key=rank)


class App:
    def __init__(self, directory: Path, files: dict[str, list[Line]]) -> None:
        self.directory = directory
        self.files = files
        for path, lines in files.items():
            text = "".join(f"{line.text}\n" for line in lines)
            (directory / path).write_text(text, encoding="utf-8")

    def check(self, latest: bool) -> bool:
        pubspec = (self.directory / "pubspec.yaml").read_text(encoding="utf-8")
        if latest:
            if not self.run("flutter", "pub", "upgrade", "--major-versions", show=True):
                return False
        elif not self.run("flutter", "pub", "get"):
            return False
        if "build_runner:" in pubspec and not self.run("dart", "run", "build_runner", "build"):
            return False
        # The infos name what the newest packages have deprecated.
        if not self.run("flutter", "analyze", "--no-pub", "--no-fatal-infos", show=latest):
            return False
        passed = True
        if (self.directory / "test").is_dir():
            passed = self.run("flutter", "test", "--no-pub", "--reporter", "failures-only")
        if (self.directory / "web").is_dir():
            # A build compiles only what its entry file reaches.
            imports = "".join(f"import '{path[4:]}';\n" for path in self.files if path.startswith("lib/"))
            entry = self.directory / "lib" / "all_samples.dart"
            entry.write_text(f"{imports}\nvoid main() {{}}\n", encoding="utf-8")
            fast = ("-O1", "--no-wasm-dry-run")
            passed &= self.run("flutter", "build", "web", "--no-pub", *fast, "--target", "lib/all_samples.dart")
        return passed

    def run(self, program: str, *arguments: str, show: bool = False) -> bool:
        command = " ".join([program, *arguments])
        start = time.monotonic()
        # which() finds flutter.bat on Windows
        result = subprocess.run(
            [shutil.which(program) or program, *arguments],
            cwd=self.directory,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        failed = result.returncode != 0
        verdict = "FAILED" if failed else "ok"
        print(f"{self.directory.name}: {command}: {verdict}, {time.monotonic() - start:.0f} s", flush=True)
        if failed or show:
            for text in result.stdout.splitlines():
                print(f"  {text}{self.origin(text)}")
        return not failed

    def origin(self, text: str) -> str:
        """The sample or template line that a message is about."""
        for before, path, after in PLACE.findall(text):
            path = path.replace("\\", "/").replace(f"package:{self.directory.name}/", "lib/")
            path = path.split(f"/{self.directory.name}/")[-1]
            number = int(before or after or 0)
            if number == 0:
                continue
            if path in self.files and number <= len(self.files[path]):
                line = self.files[path][number - 1]
                return f"\n    ^ {line.origin}, line {line.number}"
            source = re.sub(r"\.(g|freezed|mocks)\.dart$", ".dart", path)
            if source != path and source in self.files:
                return f"\n    ^ generated from {source}"
        return ""


def main() -> int:
    # Flutter's output has characters that a Windows console may not know.
    sys.stdout.reconfigure(errors="replace")
    names = sorted(path.parent.name for path in APPS.glob("*/pubspec.yaml"))
    parser = argparse.ArgumentParser(description="Compile and test the Dart samples of the guides.")
    parser.add_argument("--app", choices=names, help="check one app only")
    parser.add_argument("--latest", action="store_true", help="use the newest versions of all packages")
    options = parser.parse_args()
    if shutil.which("flutter") is None:
        print("Flutter is not on your PATH. Install it, or add its bin directory to PATH.")
        return 1

    samples = read_samples()
    try:
        filled = {path: fill(path, samples) for path in sorted(APPS.rglob("*.dart"))}
    except SampleError as error:
        print(error)
        return 1
    problems = unused(samples, [line for lines in filled.values() for line in lines])

    work = Path(tempfile.mkdtemp(prefix="flutter-cask-"))
    shutil.copytree(APPS, work, dirs_exist_ok=True)
    failed = []
    for name in [options.app] if options.app else names:
        files = {
            path.relative_to(APPS / name).as_posix(): in_dart_order(lines)
            for path, lines in filled.items()
            if path.is_relative_to(APPS / name)
        }
        if not App(work / name, files).check(options.latest):
            failed.append(name)
    if failed:
        print(f"\nFailed: {', '.join(failed)}. The filled apps are in {work}")
    else:
        shutil.rmtree(work)
    for problem in problems:
        print(problem)
    return 1 if failed or problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
