"""Phase execution — Observe, Plan, Execute, Verify prompt assembly + runner.

Each phase function:
1. Assembles a prompt from template + context
2. Calls claude_runner.run()
3. Saves output to .noory/evonest/
4. Returns a PhaseResult
"""

from __future__ import annotations

import json
import logging
import re
import shlex
import subprocess
import textwrap
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any

from evonest.core import claude_runner
from evonest.core.backlog import build_context as build_backlog_context
from evonest.core.backlog import save_observations
from evonest.core.config import EvonestConfig
from evonest.core.history import build_history_summary
from evonest.core.model_output import as_list, as_text, extract_json_object
from evonest.core.progress import build_convergence_context
from evonest.core.state import ProjectState

logger = logging.getLogger("evonest")


# ── Static context gathering ──────────────────────────────


def _gather_static_context(project: str, config: EvonestConfig) -> str:
    """Collect deterministic project signals once and return as a markdown string.

    Gathers: recent git log, source file tree, and test list (collection only, no execution).
    This is injected into the Observe prompt so the LLM does not need to re-discover
    these facts via Bash tool calls — reducing turns and cost, especially with --all-personas.

    Silently skips any command that fails or times out.
    """
    sections: list[str] = []

    # 1. Recent git log (last 5 commits with stats)
    try:
        result = subprocess.run(
            ["git", "log", "--stat", "-5", "--oneline", "--", project],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=project,
            timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            sections.append(f"### Recent Git History\n\n```\n{result.stdout.strip()}\n```")
    except (subprocess.SubprocessError, FileNotFoundError):
        pass

    # 2. Source file tree (tracked files, respects .gitignore)
    try:
        result = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", "."],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=project,
            timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            files = [
                line
                for line in result.stdout.splitlines()
                if line.strip()
                and not any(
                    pat in line
                    for pat in (".venv/", "node_modules/", "__pycache__/", ".mypy_cache/")
                )
            ]
            if files:
                file_list = "\n".join(files[:150])  # cap at 150 lines
                sections.append(f"### Source File Tree\n\n```\n{file_list}\n```")
    except (subprocess.SubprocessError, FileNotFoundError):
        pass

    # 3. Test list (pytest --collect-only, no execution)
    test_cmd = config.verify.test or ""
    if test_cmd:
        # Derive pytest invocation from verify.test (e.g. "uv run pytest" → add --collect-only -q)
        # We attempt collection only — never run tests here.
        collect_args = test_cmd.split() + ["--collect-only", "-q", "--no-header"]
        try:
            result = subprocess.run(
                collect_args,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=project,
                timeout=30,
            )
            if result.returncode == 0 and result.stdout.strip():
                lines = result.stdout.strip().splitlines()
                test_lines = [line for line in lines if "::" in line][:100]
                if test_lines:
                    sections.append(
                        f"### Test Inventory ({len(test_lines)} tests)\n\n"
                        f"```\n{chr(10).join(test_lines)}\n```"
                    )
        except (subprocess.SubprocessError, FileNotFoundError):
            pass

    if not sections:
        return ""

    return "## Pre-gathered Project Signals\n\n" + "\n\n".join(sections)


def _load_prompt(name: str) -> str:
    """Load a prompt template by name."""
    ref = resources.files("evonest") / "prompts" / f"{name}.md"
    try:
        return ref.read_text(encoding="utf-8")
    except (FileNotFoundError, OSError):
        return ""


@dataclass
class PhaseResult:
    """Result from a phase execution."""

    phase: str
    output: str
    success: bool
    skipped: bool = False
    stderr: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


# ── Observe ──────────────────────────────────────────────


def run_observe(
    state: ProjectState,
    config: EvonestConfig,
    mutation: dict[str, Any],
    *,
    deep: bool = False,
    analyze_mode: bool = False,
    static_context: str = "",
) -> PhaseResult:
    """Run the observe phase.

    Args:
        analyze_mode: If True, save ALL improvements as proposals (no backlog).
                      Used by `evonest analyze`. Default False (normal evolve behavior).
        static_context: Pre-gathered project signals (git log, file tree, test list)
                        injected into the prompt. Pass the output of
                        `_gather_static_context()` to avoid redundant LLM tool calls.
    """
    parts = [_load_prompt("observe_deep" if deep else "observe")]

    # Pre-gathered static context (injected before LLM exploration begins)
    if static_context:
        parts.append(f"\n---\n\n{static_context}")

    # Identity
    identity = state.read_identity()
    if identity:
        parts.append(f"\n---\n\n## Project Identity\n\n{identity}")

    # History context
    history = build_history_summary(state, count=5)
    if history:
        parts.append(f"\n---\n\n{history}")

    # Convergence warnings
    convergence = build_convergence_context(state)
    if convergence:
        parts.append(f"\n---\n\n{convergence}")

    # Advisor's guidance (from meta-observe guru)
    advice = state.read_advice()
    if advice and advice.get("strategic_direction"):
        advice_parts = [
            "\n---\n\n## Advisor's Guidance (from accumulated experience)\n",
            f"**Strategic direction**: {advice['strategic_direction']}",
        ]
        if advice.get("recommended_focus"):
            advice_parts.append(f"**Recommended focus**: {advice['recommended_focus']}")
        if advice.get("untapped_areas"):
            areas = ", ".join(advice["untapped_areas"])
            advice_parts.append(f"**Untapped areas**: {areas}")
        parts.append("\n".join(advice_parts))

    # Previous environment scan (avoid repeating known issues)
    env = state.read_environment()
    if env and env.get("items"):
        env_summary = json.dumps(env["items"][:10], indent=2)
        parts.append(
            f"\n---\n\n## Previous Environment Scan\n\n"
            f"Already reported (do not repeat):\n```json\n{env_summary}\n```"
        )

    # Persona perspective
    parts.append(
        f"\n---\n\n## Your Perspective This Cycle: {mutation['persona_name']}\n\n"
        f"{mutation['persona_text']}"
    )

    # Adversarial challenge
    if mutation.get("adversarial_section"):
        parts.append(f"\n---\n\n{mutation['adversarial_section']}")

    # External stimuli
    if mutation.get("stimuli_section"):
        parts.append(f"\n---\n\n{mutation['stimuli_section']}")

    # Human decisions
    if mutation.get("decisions_section"):
        parts.append(f"\n---\n\n{mutation['decisions_section']}")

    # Language instruction (only when non-English)
    if config.language.lower() != "english":
        parts.append(
            f"\n---\n\n## Language Instruction\n\n"
            f"Write ALL content — descriptions, observations, titles, rationale, "
            f"commit messages — in **{config.language}**. "
            f"Use {config.language} throughout your entire response."
        )

    prompt = "\n".join(parts)

    mode_label = "analyze" if analyze_mode else "evolve"
    depth_label = "deep" if deep else "standard"
    logger.info(
        "[Observe] starting (persona=%s, mode=%s, depth=%s)",
        mutation["persona_id"],
        mode_label,
        depth_label,
    )

    result = claude_runner.run(
        prompt,
        model=config.model,
        max_turns=config.max_turns.observe_deep if deep else config.max_turns.observe,
        allowed_tools=claude_runner.OBSERVE_TOOLS,
        cwd=str(state.project),
    )

    state.write_text(state.observe_path, result.output)

    if not result.success:
        logger.warning(
            "[Observe] failed (persona=%s, stderr=%s)",
            mutation["persona_id"],
            result.stderr[:200] if result.stderr else "(none)",
        )
        return PhaseResult(
            phase="observe", output=result.output, success=False, stderr=result.stderr
        )

    if analyze_mode:
        count = _save_all_as_proposals(state, result.output, mutation["persona_id"], config)
        logger.info("[Observe] complete — %d proposal(s) saved", count)
        return PhaseResult(
            phase="observe",
            output=result.output,
            success=True,
            metadata={"proposals_saved": count},
        )

    # Save observations to backlog (normal evolve behavior)
    _save_observations_from_output(state, result.output, mutation["persona_id"], config)
    logger.info("[Observe] complete — observations saved to backlog")

    return PhaseResult(phase="observe", output=result.output, success=True)


def _improvements(output: str) -> list[dict[str, Any]]:
    """The improvements in an observe answer. Entries that are not objects are dropped."""
    data = extract_json_object(output, ("improvements",))
    if data is None:
        logger.warning("Observe: no JSON object in the answer, improvements not saved")
        return []
    items = as_list(data.get("improvements"))
    improvements = [item for item in items if isinstance(item, dict)]
    if len(improvements) < len(items):
        logger.warning("Observe: skipped %d malformed item(s)", len(items) - len(improvements))
    return improvements


def _save_observations_from_output(
    state: ProjectState,
    output: str,
    persona_id: str,
    config: EvonestConfig | None = None,
) -> None:
    """Extract improvements JSON from observe output and save to backlog.

    - "proposal" category items → saved to .noory/evonest/proposals/ (not backlog)
    - "ecosystem" category items → cached in environment.json (also in backlog)
    - All other items → saved to backlog as usual
    """
    improvements = _improvements(output)
    if not improvements:
        return

    progress = state.read_progress()
    cycle = progress.get("total_cycles", 0)

    # Separate proposals from regular improvements
    proposals = [imp for imp in improvements if imp.get("category") == "proposal"]
    regular = [imp for imp in improvements if imp.get("category") != "proposal"]

    # Save regular improvements to backlog
    if regular:
        save_observations(state, regular, persona_id, cycle)

    # Save proposals to .noory/evonest/proposals/ (human review required)
    language = config.language if config else "english"
    for proposal in proposals:
        _save_proposal(state, proposal, persona_id, cycle, language=language)

    # Cache ecosystem items to environment.json
    eco_items = [imp for imp in regular if imp.get("category") == "ecosystem"]
    if eco_items:
        env = state.read_environment()
        existing = env.get("items", [])
        # By title: a model numbers its items from 001 again in every answer
        known = {as_text(e.get("title")) for e in existing}
        for item in eco_items:
            title = as_text(item.get("title"))
            if title and title not in known:
                existing.append(item)
                known.add(title)
        env["items"] = existing
        env["last_scan_cycle"] = cycle
        state.write_environment(env)


def _save_all_as_proposals(
    state: ProjectState,
    output: str,
    persona_id: str,
    config: EvonestConfig | None = None,
) -> int:
    """Extract ALL improvements from observe output and save every one as a proposal.

    Used in analyze mode: no backlog, no category filtering — everything becomes a proposal.
    Returns count of proposals saved.
    """
    improvements = _improvements(output)
    cycle = state.read_progress().get("total_cycles", 0)
    language = config.language if config else "english"
    for imp in improvements:
        _save_proposal(state, imp, persona_id, cycle, language=language)
    return len(improvements)


_PROPOSAL_LABELS: dict[str, dict[str, str]] = {
    "korean": {
        "heading": "Proposal",
        "priority": "Priority",
        "persona": "Author Persona",
        "cycle": "Cycle",
        "status": "Status",
        "status_value": "Pending Review",
        "description": "Description",
        "files": "Related Files",
        "footer1": (
            "*This proposal was generated during the analysis phase. "
            "It has not been implemented yet.*  "
        ),
        "footer2": "*Run it with the improve command, or have the team review and action it.*",
    },
    "english": {
        "heading": "Proposal",
        "priority": "Priority",
        "persona": "Author Persona",
        "cycle": "Cycle",
        "status": "Status",
        "status_value": "Pending Review",
        "description": "Description",
        "files": "Related Files",
        "footer1": (
            "*This proposal was generated during the analysis phase. "
            "It has not been implemented yet.*  "
        ),
        "footer2": ("*Run it with the improve command, or have the team review and action it.*"),
    },
}


def _save_proposal(
    state: ProjectState,
    proposal: dict[str, Any],
    persona_id: str,
    cycle: int,
    *,
    language: str = "english",
) -> None:
    """Save a business-logic proposal to .noory/evonest/proposals/."""
    lbl = _PROPOSAL_LABELS.get(language.lower(), _PROPOSAL_LABELS["english"])

    title = " ".join(as_text(proposal.get("title")).split()) or "Untitled Proposal"
    description = as_text(proposal.get("description"))
    priority = as_text(proposal.get("priority")) or "medium"
    files = [as_text(f) for f in as_list(proposal.get("files"))]

    lines = [
        f"# {lbl['heading']}: {title}",
        "",
        f"**{lbl['priority']}**: {priority}  ",
        f"**{lbl['persona']}**: {persona_id}  ",
        f"**{lbl['cycle']}**: {cycle}  ",
        f"**{lbl['status']}**: {lbl['status_value']}",
        "",
        f"## {lbl['description']}",
        "",
        textwrap.fill(description, width=80, break_long_words=False, break_on_hyphens=False),
    ]
    if files:
        lines += ["", f"## {lbl['files']}", ""]
        lines += [f"- {f}" for f in files]

    lines += [
        "",
        "---",
        "",
        lbl["footer1"],
        lbl["footer2"],
    ]

    state.add_proposal("\n".join(lines), title=title, persona_id=persona_id)


# ── Plan ─────────────────────────────────────────────────


def run_plan(
    state: ProjectState,
    config: EvonestConfig,
) -> PhaseResult:
    """Run the plan phase."""
    observe_text = state.read_text(state.observe_path)
    if not observe_text:
        return PhaseResult(phase="plan", output="", success=False)

    parts = [_load_prompt("plan")]

    # Identity
    identity = state.read_identity()
    if identity:
        parts.append(f"\n---\n\n## Project Identity\n\n{identity}")

    # Backlog context
    backlog_ctx = build_backlog_context(state)
    if backlog_ctx:
        parts.append(f"\n---\n\n{backlog_ctx}")

    # Observations
    parts.append(f"\n---\n\n## Observations from Previous Phase\n\n{observe_text}")

    # Language instruction (only when non-English)
    if config.language.lower() != "english":
        parts.append(
            f"\n---\n\n## Language Instruction\n\n"
            f"Write ALL content — descriptions, plans, titles, rationale, "
            f"commit messages — in **{config.language}**. "
            f"Use {config.language} throughout your entire response."
        )

    prompt = "\n".join(parts)

    logger.info("[Plan] starting")

    result = claude_runner.run(
        prompt,
        model=config.model,
        max_turns=config.max_turns.plan,
        allowed_tools=claude_runner.PLAN_TOOLS,
        cwd=str(state.project),
    )

    state.write_text(state.plan_path, result.output)

    if not result.success:
        logger.warning(
            "[Plan] failed. stderr: %s", result.stderr[:200] if result.stderr else "(none)"
        )
        return PhaseResult(phase="plan", output=result.output, success=False, stderr=result.stderr)

    # Check for "no improvements needed"
    if _plan_says_no_improvements(result.output):
        logger.info("[Plan] complete — no improvements selected")
        return PhaseResult(
            phase="plan",
            output=result.output,
            success=True,
            metadata={"no_improvements": True},
        )

    logger.info("[Plan] complete — improvement selected")
    return PhaseResult(phase="plan", output=result.output, success=True)


def _plan_says_no_improvements(output: str) -> bool:
    """Check if plan output indicates no improvements are needed."""
    plan = extract_json_object(output, ("selected_improvement",))
    if plan is not None and "selected_improvement" in plan:
        # A plan can say "no improvements" about something else, so its own field decides.
        return not plan["selected_improvement"]
    lower = output.lower()
    return any(
        phrase in lower
        for phrase in [
            "no improvements",
            "nothing to do",
            '"selected_improvement": null',
            '"selected_improvement":null',
        ]
    )


# ── Execute ──────────────────────────────────────────────


def run_execute(
    state: ProjectState,
    config: EvonestConfig,
    decisions_section: str = "",
) -> PhaseResult:
    """Run the execute phase."""
    plan_text = state.read_text(state.plan_path)
    if not plan_text:
        return PhaseResult(phase="execute", output="", success=False)

    parts = [_load_prompt("execute")]

    # Identity
    identity = state.read_identity()
    if identity:
        parts.append(f"\n---\n\n## Project Identity\n\n{identity}")

    # Plan
    parts.append(f"\n---\n\n## Plan to Execute\n\n{plan_text}")

    # Human decisions (if any remaining)
    if decisions_section:
        parts.append(f"\n## Human Decisions\n\n{decisions_section}")

    # Language instruction (only when non-English)
    if config.language.lower() != "english":
        parts.append(
            f"\n---\n\n## Language Instruction\n\n"
            f"Write ALL content — code comments, commit messages, summaries — "
            f"in **{config.language}**. "
            f"Use {config.language} throughout your entire response."
        )

    prompt = "\n".join(parts)

    logger.info("[Execute] starting")

    result = claude_runner.run(
        prompt,
        model=config.model,
        max_turns=config.max_turns.execute,
        allowed_tools=claude_runner.EXECUTE_TOOLS,
        cwd=str(state.project),
    )

    state.write_text(state.execute_path, result.output)

    if result.success:
        logger.info("[Execute] complete")
    else:
        logger.warning(
            "[Execute] failed. stderr: %s", result.stderr[:200] if result.stderr else "(none)"
        )

    return PhaseResult(
        phase="execute", output=result.output, success=result.success, stderr=result.stderr
    )


# ── Verify ───────────────────────────────────────────────


@dataclass
class VerifyResult:
    """Result from the verify phase."""

    build_passed: bool
    test_passed: bool
    overall: bool
    changed_files: list[str]
    diff_stat: str
    commit_message: str
    notes: str


def run_verify(
    state: ProjectState,
    config: EvonestConfig,
    cycle_num: int,
) -> VerifyResult:
    """Run build + test commands and check git status."""
    build_passed = True
    test_passed = True
    notes_parts: list[str] = []

    # Build check
    if config.verify.build:
        process = None
        try:
            process = subprocess.Popen(
                shlex.split(config.verify.build),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(state.project),
            )
            stdout, stderr = process.communicate(timeout=300)
            if process.returncode == 0:
                notes_parts.append("build: passed")
                state.log("    Build: PASSED")
            else:
                build_passed = False
                notes_parts.append("build: FAILED")
                state.log("    Build: FAILED")
                if stderr:
                    state.log(f"    Build stderr: {stderr.strip()[-500:]}")
        except subprocess.TimeoutExpired:
            build_passed = False
            notes_parts.append("build: FAILED (timeout)")
            state.log("    Build: FAILED (timeout)")
            if process:
                process.kill()
                process.wait()

    # Test check
    if config.verify.test:
        process = None
        try:
            process = subprocess.Popen(
                shlex.split(config.verify.test),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(state.project),
            )
            stdout, stderr = process.communicate(timeout=300)
            if process.returncode == 0:
                notes_parts.append("tests: passed")
                state.log("    Tests: PASSED")
            else:
                test_passed = False
                notes_parts.append("tests: FAILED")
                state.log("    Tests: FAILED")
                if stderr:
                    state.log(f"    Tests stderr: {stderr.strip()[-500:]}")
        except subprocess.TimeoutExpired:
            test_passed = False
            notes_parts.append("tests: FAILED (timeout)")
            state.log("    Tests: FAILED (timeout)")
            if process:
                process.kill()
                process.wait()

    # Git status
    diff_stat = _git_diff_stat(state.project)
    changed_files = _git_changed_files(state.project)

    # Extract commit message from plan
    plan_text = state.read_text(state.plan_path)
    commit_message = _extract_commit_message(plan_text, cycle_num)

    overall = build_passed and test_passed
    return VerifyResult(
        build_passed=build_passed,
        test_passed=test_passed,
        overall=overall,
        changed_files=changed_files,
        diff_stat=diff_stat,
        commit_message=commit_message,
        notes=", ".join(notes_parts),
    )


def _git_diff_stat(project: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "diff", "--stat", "HEAD", "--", "."],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(project),
            timeout=30,
        )
        return result.stdout.strip() if result.returncode == 0 else "no changes"
    except (subprocess.SubprocessError, FileNotFoundError):
        return "no changes"


def _git_changed_files(project: Path) -> list[str]:
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", "HEAD", "--", "."],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(project),
            timeout=30,
        )
        if result.returncode == 0 and result.stdout.strip():
            return [f for f in result.stdout.strip().split("\n") if f]
        return []
    except (subprocess.SubprocessError, FileNotFoundError):
        return []


def plan_commit_message(plan_text: str) -> str | None:
    """The commit message in the plan's JSON, or None when it has none."""
    match = re.search(r'"commit_message"\s*:\s*("(?:\\.|[^"\\])*")', plan_text)
    if not match:
        return None
    try:
        message = json.loads(match.group(1), strict=False)
    except ValueError:
        return None
    return str(message).strip() or None


def _extract_commit_message(plan_text: str, cycle_num: int) -> str:
    """Try to extract commit message from plan JSON output."""
    return plan_commit_message(plan_text) or f"evolve: auto-improvement (cycle {cycle_num})"
