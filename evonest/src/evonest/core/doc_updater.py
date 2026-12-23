"""Sync Claude Code and Codex instruction artifacts with source code."""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from importlib import resources
from pathlib import Path, PurePosixPath
from typing import Literal

from evonest.core.model_output import clean_text

logger = logging.getLogger("evonest")

DocAction = Literal["update", "create"]

# Glob patterns for each target category
_TARGET_GLOBS: dict[str, list[str]] = {
    "skills": ["skills/**/*.md", ".claude/skills/**/*.md", ".agents/skills/**/*.md"],
    "commands": ["commands/*.md", ".claude/commands/*.md"],
    "agents": [".claude/agents/*.md"],
    "rules": [".claude/rules/*.md"],
    "claude_md": ["CLAUDE.md", "AGENTS.md"],
}


class DocSyncError(RuntimeError):
    """The agent did not produce a usable answer, so nothing is known about the files."""


@dataclass
class DocChange:
    """A proposed change to a single documentation file."""

    path: str  # relative to project root
    action: DocAction
    current_content: str
    new_content: str
    reason: str


def _load_prompt() -> str:
    ref = resources.files("evonest") / "prompts" / "update_docs.md"
    return ref.read_text(encoding="utf-8")


def _collect_targets(project: Path, target: str) -> dict[str, str]:
    """Return {relative_path: content} for all existing target files."""
    globs = (
        _TARGET_GLOBS.get(target, [])
        if target != "all"
        else [g for patterns in _TARGET_GLOBS.values() for g in patterns]
    )
    result: dict[str, str] = {}
    for pattern in globs:
        for path in sorted(project.glob(pattern)):
            if path.is_file():
                # Forward slashes on every OS: the keys go to the model and come back as paths.
                rel = path.relative_to(project).as_posix()
                try:
                    result[rel] = path.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError) as exc:
                    logger.warning("update_docs: cannot read %s: %s", rel, exc)
    return result


def _parse_llm_output(raw: str) -> list[DocChange]:
    """Extract DocChange list from LLM JSON output. Raises DocSyncError when there is none."""
    # Decode from the first object that has "files". Text or a code fence around it does not
    # matter, and neither does a code fence inside the new content of a file.
    decoder = json.JSONDecoder()
    data: object = None
    for brace in re.finditer(r"\{", raw):
        try:
            data, _ = decoder.raw_decode(raw, brace.start())
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and isinstance(data.get("files"), list):
            break
    if not (isinstance(data, dict) and isinstance(data.get("files"), list)):
        raise DocSyncError(f"the agent's answer has no JSON list of files: {raw.strip()[:200]!r}")

    changes: list[DocChange] = []
    for item in data["files"]:
        try:
            if not isinstance(item["path"], str) or not isinstance(item["new_content"], str):
                raise TypeError("path and new_content must be strings")
            if not item["new_content"].strip():
                raise TypeError(f"new_content of {item['path']} is empty")
            changes.append(
                DocChange(
                    path=item["path"],
                    action="create" if item.get("action") == "create" else "update",
                    current_content=item.get("current_content", ""),
                    new_content=clean_text(item["new_content"]),
                    reason=str(item.get("reason") or ""),
                )
            )
        except (KeyError, TypeError) as exc:
            logger.warning("update_docs: skipping malformed entry: %s", exc)
    if data["files"] and not changes:
        raise DocSyncError("the agent named files to change, but gave no usable content for them")
    return changes


def run_update_docs(
    project: Path,
    target: str,
    model: str = "sonnet",
    max_turns: int = 20,
) -> list[DocChange]:
    """Run the LLM-based docs sync and return proposed changes.

    No files are written — caller decides whether to apply. Raises DocSyncError when the agent
    fails or its answer cannot be read.
    """
    from evonest.core import claude_runner

    targets = _collect_targets(project, target)
    if not targets:
        logger.info("update_docs: no target files found for target=%s", target)
        return []

    prompt = _load_prompt()

    # Append current target file contents so LLM can see what exists
    sections = [prompt, "\n\n---\n\n## Current target file contents\n"]
    for rel, content in targets.items():
        sections.append(f"\n### `{rel}`\n```\n{content}\n```\n")

    full_prompt = "".join(sections)

    result = claude_runner.run(
        full_prompt,
        model=model,
        max_turns=max_turns,
        allowed_tools=claude_runner.OBSERVE_TOOLS,
        cwd=str(project),
    )

    if not result.success:
        raise DocSyncError(
            f"the agent run failed: {(result.stderr or result.output or 'no output')[:500]}"
        )

    return _parse_llm_output(result.output)


def _is_target(project: Path, path: str, target: str) -> bool:
    """Whether the path is one of the target's instruction files, inside the project."""
    if "\\" in path or "\0" in path:  # a backslash separates directories on Windows only
        return False
    rel = PurePosixPath(path)
    if rel.is_absolute() or ".." in rel.parts:
        return False
    if not any(
        path == pattern
        or ("*" in pattern and path.startswith(pattern.split("*")[0]) and rel.suffix == ".md")
        for category, patterns in _TARGET_GLOBS.items()
        if target in ("all", category)
        for pattern in patterns
    ):
        return False
    return (project / path).resolve().is_relative_to(project.resolve())


def apply_doc_changes(project: Path, changes: list[DocChange], target: str = "all") -> list[str]:
    """Write proposed changes to disk. Returns list of modified relative paths.

    The paths come from the model. One that is not an instruction file of the project, or not of the
    requested target, is skipped.
    """
    applied: list[str] = []
    for change in changes:
        if not _is_target(project, change.path, target):
            logger.warning("update_docs: skipped a path that is not a target: %s", change.path)
            continue
        target_path = project / change.path
        if change.action == "create":
            target_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            target_path.write_text(change.new_content, encoding="utf-8")
            applied.append(change.path)
            logger.info("update_docs: wrote %s (%s)", change.path, change.action)
        except OSError as exc:
            logger.warning("update_docs: failed to write %s: %s", change.path, exc)
    return applied


def format_changes_summary(changes: list[DocChange]) -> str:
    """Return a human-readable summary of proposed changes."""
    if not changes:
        return "No documentation changes needed — all files are up to date."

    lines = [f"{len(changes)} file(s) need updating:\n"]
    for change in changes:
        lines.append(f"  [{change.action.upper()}] {change.path}")
        lines.append(f"    → {change.reason}")
    return "\n".join(lines)
