#!/usr/bin/env python3
"""Initialize a project-local .stage harness from the bundled templates."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = PLUGIN_ROOT / "templates" / "v4" / "project-stage"
LOCALE_ROOT = PLUGIN_ROOT / "templates" / "v4" / "locales"
# Same contract as stage_paths.LANGUAGE_TAG_RE; duplicated literal only because
# this script must stay runnable standalone before any .stage exists.
LANGUAGE_TAG_RE = re.compile(r"^[a-z]{2,8}(-[a-z0-9]{2,8})*$")
DEFAULT_LANGUAGE = "en"
CURRENT_SCHEMA_VERSION = 5
RUNTIME_IGNORE_ENTRY = ".stage/.runtime/"
# The official archive indexes only gain rows, so git may keep both sides' rows when
# two branches each archive a record (DE-00000091). Lists that delete rows must never
# carry this attribute: a union merge resurrects rows the other side removed.
UNION_MERGE_ENTRY = ".stage/official/**/archive/index.md merge=union"
# The pending-decision index deletes rows and carries the attribute all the same
# (DE-00000122): `refresh_decision_index.py` writes its table again from the records after
# a merge, and audit rule DECISION004 reports an index that differs from them.
DECISION_INDEX_MERGE_ENTRY = ".stage/decisions/index.md merge=union"
UNION_MERGE_ENTRIES = (UNION_MERGE_ENTRY, DECISION_INDEX_MERGE_ENTRY)
HOOK_ROOT = PLUGIN_ROOT / "hooks"
if str(HOOK_ROOT) not in sys.path:
    sys.path.insert(0, str(HOOK_ROOT))

from stage_paths import read_settings, write_setting_preserving_comments  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Initialize the .stage project harness.")
    parser.add_argument(
        "--project-root",
        default=".",
        help="Project root where .stage is created. Defaults to the current directory.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace existing .stage files with template files.",
    )
    parser.add_argument(
        "--language",
        default=DEFAULT_LANGUAGE,
        help=(
            "Human-readable Stage document language (lowercase IETF-style tag, e.g. en, ko). "
            "Locale template files are used when bundled; other files fall back to English. "
            "Machine-readable fields stay language-neutral."
        ),
    )
    return parser.parse_args()


def template_source(relative_path: Path, language: str) -> Path:
    """The canonical English template, or its locale overlay when bundled."""
    if language != DEFAULT_LANGUAGE:
        candidate = LOCALE_ROOT / language / relative_path
        if candidate.is_file():
            return candidate
    return TEMPLATE_ROOT / relative_path


def copy_templates(
    project_root: Path, force: bool, language: str = DEFAULT_LANGUAGE
) -> tuple[list[Path], list[Path]]:
    if not TEMPLATE_ROOT.exists():
        raise FileNotFoundError(f"Template root not found: {TEMPLATE_ROOT}")

    stage_root = project_root / ".stage"
    settings_path, existing_settings, settings_error = read_settings(stage_root)
    if settings_path.exists():
        if settings_error is not None:
            existing_settings = None
        existing_version = (
            existing_settings.get("schema_version")
            if isinstance(existing_settings, dict)
            else None
        )
        if type(existing_version) is not int or existing_version != CURRENT_SCHEMA_VERSION:
            displayed = (
                f"v{existing_version}"
                if type(existing_version) is int
                else "missing/invalid"
            )
            raise RuntimeError(
                f"this project is on schema {displayed}; the plugin requires v5 — run the "
                "stage-migrate skill before stage-init so flat and hierarchical work "
                "records are never mixed"
            )
    created: list[Path] = []
    skipped: list[Path] = []

    for template_path in sorted(TEMPLATE_ROOT.rglob("*")):
        if template_path.is_dir():
            continue

        relative_path = template_path.relative_to(TEMPLATE_ROOT)
        target_path = (
            settings_path
            if relative_path == Path("settings.jsonc") and settings_path.exists()
            else stage_root / relative_path
        )
        target_path.parent.mkdir(parents=True, exist_ok=True)

        if target_path.exists() and not force:
            skipped.append(target_path)
            continue

        shutil.copyfile(template_source(relative_path, language), target_path)
        created.append(target_path)

    if settings_path in created and language != DEFAULT_LANGUAGE:
        settings_path, settings, settings_error = read_settings(stage_root)
        if settings_error is not None:
            raise settings_error
        write_setting_preserving_comments(settings_path, settings, "language", language)

    return created, skipped


def ensure_runtime_ignore_entry(project_root: Path) -> str:
    """Ensure a git project ignores Stage's machine-owned runtime state."""
    git_path = project_root / ".git"
    if not git_path.is_dir() and not git_path.is_file():
        return "skipped (not a git repository)"

    gitignore_path = project_root / ".gitignore"
    if not gitignore_path.exists():
        gitignore_path.write_bytes(f"{RUNTIME_IGNORE_ENTRY}\n".encode())
        return f"created .gitignore with {RUNTIME_IGNORE_ENTRY}"

    content = gitignore_path.read_bytes()
    present_entries = {
        RUNTIME_IGNORE_ENTRY.encode(),
        RUNTIME_IGNORE_ENTRY.rstrip("/").encode(),
    }
    if any(line.strip() in present_entries for line in content.splitlines()):
        return f"preserved existing {RUNTIME_IGNORE_ENTRY} entry"

    separator = b"" if not content or content.endswith((b"\n", b"\r")) else b"\n"
    gitignore_path.write_bytes(content + separator + f"{RUNTIME_IGNORE_ENTRY}\n".encode())
    return f"appended {RUNTIME_IGNORE_ENTRY} to .gitignore"


def ensure_union_merge_entry(project_root: Path) -> str:
    """Ensure a git project union-merges the archive indexes and the pending-decision index."""
    git_path = project_root / ".git"
    if not git_path.is_dir() and not git_path.is_file():
        return "skipped (not a git repository)"

    attributes_path = project_root / ".gitattributes"
    existed = attributes_path.exists()
    original = attributes_path.read_bytes() if existed else None
    content = original or b""
    present = {line.split()[0] for line in content.splitlines() if line.split()}
    outcomes = []
    for entry in UNION_MERGE_ENTRIES:
        pattern = entry.split()[0]
        if pattern.encode() in present:
            outcomes.append(f"preserved existing {pattern} entry")
            continue
        separator = b"" if not content or content.endswith((b"\n", b"\r")) else b"\n"
        content += separator + f"{entry}\n".encode()
        verb = "appended" if existed else "created .gitattributes with"
        outcomes.append(f"{verb} {entry}" + (" to .gitattributes" if existed else ""))
        existed = True
    if content != original:
        attributes_path.write_bytes(content)
    return "; ".join(outcomes)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    args = parse_args()
    project_root = Path(args.project_root).expanduser().resolve()
    if not project_root.exists():
        raise FileNotFoundError(f"Project root not found: {project_root}")
    if not project_root.is_dir():
        raise NotADirectoryError(f"Project root is not a directory: {project_root}")
    if not LANGUAGE_TAG_RE.match(args.language):
        raise ValueError(
            f"Invalid language tag: {args.language!r} (expected e.g. 'en', 'ko', 'pt-br')"
        )

    created, skipped = copy_templates(project_root, args.force, args.language)
    ignore_outcome = ensure_runtime_ignore_entry(project_root)
    merge_outcome = ensure_union_merge_entry(project_root)

    print(f"Stage root: {project_root / '.stage'}")
    print(f"Language: {args.language}")
    print(f"Created or updated files: {len(created)}")
    print(f"Preserved existing files: {len(skipped)}")
    print(f"Runtime ignore entry: {ignore_outcome}")
    print(f"Union merge entries: {merge_outcome}")
    for path in created:
        print(f"  write {path.relative_to(project_root)}")
    for path in skipped:
        print(f"  keep  {path.relative_to(project_root)}")


if __name__ == "__main__":
    main()
