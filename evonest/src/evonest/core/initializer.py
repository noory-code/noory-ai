"""Project initialization — create .noory/evonest/ with templates."""

from __future__ import annotations

import json
import logging
import os
import re
from datetime import UTC, datetime
from importlib import resources
from pathlib import Path

from evonest.core.config import EvonestConfig, _default_levels
from evonest.core.data_root import (
    GITIGNORE_ENTRY,
    evonest_data_root,
    refuse_foreign_links,
    shell_path,
)
from evonest.core.repositories import _atomic_write_text

logger = logging.getLogger("evonest")


def _get_template(name: str) -> str:
    """Read a template file from the package."""
    ref = resources.files("evonest") / "templates" / name
    return ref.read_text(encoding="utf-8")


def _clean_identity_draft(raw: str) -> str:
    """Strip LLM preamble and code fences from identity.md draft output."""
    text = raw.strip()

    # If the document is wrapped in a code fence, extract the content inside. A fence after
    # the first heading belongs to the document (a command example), and so do the ones
    # between the wrapping fence and the last one. A heading of any level counts: in a draft
    # without a title, the first "# " may be a comment in a shell example.
    heading_match = re.search(r"^#{1,6}\s+.+$", text, re.MULTILINE)
    fence_match = re.search(r"^(`{3,}|~{3,})(?:markdown|md)?[ \t]*\n", text, re.MULTILINE)
    if fence_match and (not heading_match or fence_match.start() < heading_match.start()):
        text = text[fence_match.end() :]
        fence = re.escape(fence_match.group(1))
        closing = [m.start() for m in re.finditer(rf"^{fence}[ \t]*$", text, re.MULTILINE)]
        if closing:
            text = text[: closing[-1]]

    # Strip any preamble before the first markdown heading
    heading_match = re.search(r"^#{1,6}\s+.+$", text, re.MULTILINE)
    if heading_match:
        text = text[heading_match.start() :]

    return text.strip()


def _draft_identity_via_claude(project: Path) -> str | None:
    """Have the selected agent backend draft identity.md. Returns None when it could not."""
    if os.environ.get("EVONEST_SKIP_IDENTITY_DRAFT") == "1":
        return None
    try:
        from evonest.core import claude_runner

        prompt_ref = resources.files("evonest") / "prompts" / "identity_draft.md"
        prompt = prompt_ref.read_text(encoding="utf-8")
        result = claude_runner.run(
            prompt,
            model="haiku",
            max_turns=15,
            allowed_tools=claude_runner.OBSERVE_TOOLS,
            cwd=str(project),
        )
        if result.success and result.output.strip():
            return _clean_identity_draft(result.output)
    except Exception:
        logger.debug("identity draft via claude failed", exc_info=True)
    return None


def init_project(path: str | Path, level: str = "standard") -> str:
    """Initialize the project's data root (.noory/evonest/) in a project directory.

    Creates config, identity, progress, backlog templates and required subdirectories.
    Adds .noory/evonest/ to the project's .gitignore if not already present.

    Args:
        path: Path to the target project directory.
        level: Analysis depth preset — "quick", "standard", or "deep".
               Sets active_level in config.json.

    Returns a status message.
    """
    project = Path(path).resolve()
    if not project.is_dir():
        raise FileNotFoundError(f"Directory not found: {project}")
    if level not in _default_levels():
        raise ValueError(f"level must be one of {sorted(_default_levels())}, got '{level}'")

    evonest_dir = evonest_data_root(project, create=True)
    refuse_foreign_links(project, evonest_dir)
    created_files: list[str] = []
    blank_identity = False

    # Create directories
    for d in (
        evonest_dir,
        evonest_dir / "history",
        evonest_dir / "logs",
        evonest_dir / "stimuli",
        evonest_dir / "stimuli" / ".processed",
        evonest_dir / "decisions",
        evonest_dir / "proposals",
    ):
        d.mkdir(parents=True, exist_ok=True)

    # Copy templates (skip if already exists)
    template_files = {
        "config.json": "config.json",
        "identity.md": "identity.md",
        "progress.json": "progress.json",
        "backlog.json": "backlog.json",
    }

    for template_name, target_name in template_files.items():
        target = evonest_dir / target_name
        if not target.exists():
            if template_name == "identity.md":
                # Try to auto-draft identity.md using Claude
                draft = _draft_identity_via_claude(project)
                blank_identity = not draft
                content = draft or _get_template("identity.md")
            else:
                content = _get_template(template_name)
            # Inject selected level and populate full persona toggle maps
            if template_name == "config.json":
                try:
                    from evonest.core.config import _strip_jsonc_comments
                    from evonest.core.mutations import _load_builtin

                    cfg_data = json.loads(_strip_jsonc_comments(content))
                    if level != "standard":
                        cfg_data["active_level"] = level
                    # Populate full toggle maps from built-in mutations
                    cfg_data["personas"] = {
                        p["id"]: True for p in _load_builtin("personas.json") if "id" in p
                    }
                    cfg_data["adversarials"] = {
                        a["id"]: True for a in _load_builtin("adversarial.json") if "id" in a
                    }
                    content = json.dumps(cfg_data, indent=2, ensure_ascii=False) + "\n"
                except (json.JSONDecodeError, ImportError):
                    pass  # Leave as-is if parsing fails
            # Inject initialized_at into progress.json
            if template_name == "progress.json":
                try:
                    prog_data = json.loads(content)
                    prog_data.setdefault("activation", {})["initialized_at"] = datetime.now(
                        UTC
                    ).strftime("%Y-%m-%dT%H:%M:%SZ")
                    content = json.dumps(prog_data, indent=2, ensure_ascii=False) + "\n"
                except json.JSONDecodeError:
                    pass
            _atomic_write_text(target, content)
            created_files.append(target_name)

    # Create empty dynamic mutation files
    for name in ("dynamic-personas.json", "dynamic-adversarials.json"):
        target = evonest_dir / name
        if not target.exists():
            _atomic_write_text(target, json.dumps([], indent=2) + "\n")
            created_files.append(name)

    # Create empty advisor + environment + scout cache files
    for name in ("advice.json", "environment.json", "scout.json"):
        target = evonest_dir / name
        if not target.exists():
            _atomic_write_text(target, json.dumps({}, indent=2) + "\n")
            created_files.append(name)

    # Update .gitignore
    gitignore = project / ".gitignore"
    if gitignore.exists():
        # The check needs ASCII only, and the comments may be in any encoding
        content = gitignore.read_text(encoding="utf-8", errors="replace")
        if GITIGNORE_ENTRY not in content:
            with open(gitignore, "a", encoding="utf-8") as f:
                f.write(f"\n# Evonest evolution data\n{GITIGNORE_ENTRY}\n")
    else:
        gitignore.write_text(f"# Evonest evolution data\n{GITIGNORE_ENTRY}\n", encoding="utf-8")

    lines = [f"Initialized: {evonest_dir}"]
    if created_files:
        lines.append(f"Created: {', '.join(created_files)}")
    if blank_identity:
        lines.append(
            "identity.md is the blank template, because no agent drafted it: is the `claude` or "
            "`codex` CLI installed and signed in? Fill the file in, or have it drafted: "
            f"evonest identity {project} --refresh, or the evonest_identity_refresh tool"
        )
    if level != "standard" and "config.json" not in created_files:
        lines.append(
            f"Kept the existing config.json, level '{level}' not applied. To change it: "
            f"evonest config {shell_path(project)} --set active_level {level}"
        )
    if "config.json" not in created_files:
        # It can have come with a cloned repository, and evolve runs it without asking.
        try:
            verify = EvonestConfig.load(project).verify
        except ValueError as e:
            lines.append(f"The existing config.json cannot be used: {e}")
        else:
            for name, command in (("build", verify.build), ("test", verify.test)):
                if command:
                    lines.append(f"The existing config.json makes Evonest run: {command} ({name})")
    lines.extend(
        [
            "",
            "Next steps:",
            f"  1. Edit {evonest_dir / 'identity.md'} — describe your project",
            f"  2. Edit {evonest_dir / 'config.json'} — set verify commands",
            f"  3. Run first analysis: evonest analyze {shell_path(project)}",
            f'     or via MCP:        evonest_analyze(project="{project}")',
        ]
    )
    return "\n".join(lines)
