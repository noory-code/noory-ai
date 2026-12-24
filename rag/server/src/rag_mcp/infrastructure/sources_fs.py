"""Filesystem implementation of :class:`SourcesPort`."""

from __future__ import annotations

import os
import re
import unicodedata
from collections.abc import Iterator
from functools import lru_cache
from pathlib import Path

from ..domain.models import SourceSpec
from .manifest_json import hash_file
from .paths import is_network_path


@lru_cache(maxsize=256)
def _glob_to_regex(pattern: str) -> re.Pattern[str]:
    """Translate a forward-slash glob to a regex matching the whole path.

    Case is ignored: scanners and cameras write ``SCAN.PDF`` and ``IMG_1.JPG``.

    Supports:
      ``*``   – any chars except ``/``
      ``**``  – zero or more path segments (with a trailing ``/`` consumed too)
      ``?``   – single char except ``/``
    """
    out: list[str] = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c == "*" and i + 1 < n and pattern[i + 1] == "*":
            if i + 2 < n and pattern[i + 2] == "/":
                out.append("(?:.*/)?")
                i += 3
            else:
                out.append(".*")
                i += 2
        elif c == "*":
            out.append("[^/]*")
            i += 1
        elif c == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(c))
            i += 1
    return re.compile("^" + "".join(out) + "$", re.IGNORECASE)


def same_name(a: str, b: str) -> bool:
    """Compare names as people read them. Files from a Mac can store an accented or Korean
    letter as several code points, and an assistant writes it back as one."""
    return unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b)


def _is_utf8(name: str) -> bool:
    try:
        name.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def _matches_any(rel: str, patterns: tuple[str, ...]) -> bool:
    normalised = rel.replace("\\", "/")
    return any(_glob_to_regex(p).match(normalised) for p in patterns)


def _is_link_out(source: SourceSpec, project_root: Path) -> bool:
    """True for a source written as a path inside the project that a symbolic link
    leads out of it. ``../elsewhere`` is not one: `_walk_source` refuses that."""
    path = project_root / source.path
    return (
        ".." not in path.parts
        and path.is_relative_to(project_root)
        and not path.resolve().is_relative_to(project_root)
    )


def _walk_source(source: SourceSpec, project_root: Path) -> Iterator[Path]:
    base = (project_root / source.path).resolve()
    try:
        base.relative_to(project_root.resolve())
    except ValueError:
        raise ValueError(f"source path escapes project root: {source.path}")
    if not base.exists():
        return
    if base.is_file():
        yield base
        return
    if not source.recursive:
        for child in sorted(base.iterdir()):
            if child.is_file():
                yield child
        return
    for path in sorted(base.rglob("*")):
        if path.is_file():
            yield path


class FilesystemSources:
    """Concrete adapter that walks the local filesystem."""

    def __init__(self, project_root: Path):
        self.project_root = project_root.resolve()
        self.skipped_links: list[str] = []
        self.skipped_names: list[str] = []
        self.missing: list[str] = []

    def walk(self, sources: list[SourceSpec]) -> list[Path]:
        self.skipped_links = []
        self.skipped_names = []
        self.missing = []
        seen: set[Path] = set()
        out: list[Path] = []
        for source in sources:
            if is_network_path(source.path) and not (
                self.project_root / source.path
            ).is_relative_to(self.project_root):
                raise ValueError(f"source path escapes project root: {source.path}")
            if _is_link_out(source, self.project_root):
                self.skipped_links.append(Path(source.path).as_posix())
                continue
            base = (self.project_root / source.path).resolve()
            base_is_dir = base.is_dir()
            if not base.exists():
                self.missing.append(source.path)
            for path in _walk_source(source, self.project_root):
                rel_from_base = (
                    str(path.relative_to(base)) if base_is_dir else path.name
                )
                if source.include and not _matches_any(rel_from_base, source.include):
                    continue
                if source.exclude and _matches_any(rel_from_base, source.exclude):
                    continue
                if path in seen:
                    continue
                seen.add(path)
                name = path.relative_to(self.project_root).as_posix()
                if not _is_utf8(name):  # an old archive: no answer can carry such a path
                    self.skipped_names.append(os.fsencode(name).decode("utf-8", "replace"))
                    continue
                if not path.resolve().is_relative_to(self.project_root):
                    self.skipped_links.append(name)
                    continue
                out.append(path)
        out.sort()
        return out

    def on_disk(self, file: str) -> Path:
        """The path of ``file``, with every name spelled as the folder lists it."""
        path = self.project_root / file
        if file.isascii() or not path.is_relative_to(self.project_root):
            return path
        found = self.project_root
        for part in path.relative_to(self.project_root).parts:
            try:
                names = os.listdir(found)
            except OSError:
                return path
            if part not in names:
                part = next((n for n in names if same_name(n, part)), part)
            found /= part
        return found

    def rel_to_project(self, path: Path) -> str:
        return str(path.resolve().relative_to(self.project_root)).replace("\\", "/")

    def hash_file(self, path: Path) -> str:
        return hash_file(path)
