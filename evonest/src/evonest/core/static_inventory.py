"""Test inventory read from source text. Never imports or runs project code."""

from __future__ import annotations

import ast
import subprocess
import warnings
from collections.abc import Iterator
from pathlib import Path

MAX_FILE_BYTES = 1_000_000


def _test_ids(body: list[ast.stmt], prefix: str) -> Iterator[str]:
    for node in body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            if node.name.startswith("test"):
                yield f"{prefix}::{node.name}"
        elif isinstance(node, ast.ClassDef):
            bases = [ast.unparse(base) for base in node.bases]
            if node.name.startswith("Test") or any(base.endswith("TestCase") for base in bases):
                yield from _test_ids(node.body, f"{prefix}::{node.name}")


def list_python_tests(project: Path) -> list[str]:
    """Return ``path::[Class::]function`` for every pytest-style test in the project.

    Files are the ones git lists (so ``.gitignore`` applies) that match pytest's default names,
    ``test_*.py`` and ``*_test.py``. A parametrized test counts once. Files that cannot be parsed,
    symbolic links, and files over ``MAX_FILE_BYTES`` are skipped.
    """
    try:
        listing = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", "*.py"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=project,
            timeout=10,
        )
    except (subprocess.SubprocessError, OSError):
        return []
    if listing.returncode != 0:
        return []

    tests: list[str] = []
    for name in sorted(set(listing.stdout.split("\0"))):
        stem = Path(name).stem
        if not (stem.startswith("test_") or stem.endswith("_test")):
            continue
        path = project / name
        try:
            if path.is_symlink() or path.stat().st_size > MAX_FILE_BYTES:
                continue
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(path.read_bytes())
            tests.extend(_test_ids(tree.body, name))
        except (OSError, SyntaxError, ValueError, RecursionError, MemoryError):
            continue
    return tests
