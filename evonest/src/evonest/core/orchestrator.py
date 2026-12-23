"""Main cycle loop — the evolution engine.

Orchestrates: Meta-observe → Mutation selection → Observe → Plan → Execute → Verify
for each cycle. Tracks progress, archives history, handles git checkpoints.
"""

from __future__ import annotations

import hashlib
import logging
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from evonest.core import claude_runner
from evonest.core.backlog import prune
from evonest.core.config import EvonestConfig
from evonest.core.delivery import Delivery, apply_plan
from evonest.core.lock import EvonestLock
from evonest.core.meta_observe import apply_meta_results, build_meta_prompt, should_run_meta
from evonest.core.mutations import select_mutation
from evonest.core.notify import notify
from evonest.core.phases import _gather_static_context, run_observe, run_plan
from evonest.core.progress import recalculate_weights, update_progress
from evonest.core.scout import apply_scout_results, build_scout_prompt, should_run_scout
from evonest.core.state import ProjectState
from evonest.core.worktree import repository_problem

logger = logging.getLogger("evonest")


async def run_analyze(
    project: str,
    persona_id: str | None = None,
    adversarial_id: str | None = None,
    group: str | None = None,
    all_personas: bool = False,
    observe_mode: str | None = None,
    level: str | None = None,
) -> str:
    """Run Observe-only pass, saving ALL improvements to proposals/.

    No Plan, Execute, or Verify phases are run.
    No backlog storage: every improvement item becomes a proposal.
    Returns a summary string.
    """
    config = EvonestConfig.load(project)
    if level is not None:
        config.active_level = level
        config._apply_level(level)
    if observe_mode is not None:
        config.observe_mode = observe_mode

    state = ProjectState(project)
    state.ensure_dirs()

    file_count = _count_source_files(project)
    config.max_turns.observe = max(
        config.observe_turns_min_quick,
        int(file_count * config.observe_turns_quick_ratio),
    )
    config.max_turns.observe_deep = max(
        config.observe_turns_min_deep,
        int(file_count * config.observe_turns_deep_ratio),
    )

    # Build persona sweep queue if --all-personas requested
    persona_queue: list[str] | None = None
    if all_personas:
        from evonest.core.mutations import load_personas

        persona_queue = [p["id"] for p in load_personas(state)]

    total = len(persona_queue) if persona_queue is not None else 1
    saved_total = 0
    failures: list[str] = []

    state.log(f"Evonest analyze starting ({total} persona(s))")

    # Gather static context once — shared across all personas to avoid redundant LLM tool calls
    static_context = _gather_static_context(project, config)
    if static_context:
        state.log(f"  [Analyze] Static context gathered ({len(static_context)} chars)")

    with EvonestLock(state.lock_path):
        for i in range(total):
            effective_persona_id = persona_queue[i] if persona_queue is not None else persona_id

            mutation = select_mutation(
                state,
                config.adversarial_probability,
                config,
                persona_id=effective_persona_id,
                adversarial_id=adversarial_id,
                group=group,
            )

            progress = state.read_progress()
            total_so_far = progress.get("total_cycles", 0)
            if config.observe_mode == "deep":
                deep_observe = True
            elif config.observe_mode == "quick":
                deep_observe = False
            else:
                deep_observe = (
                    config.deep_cycle_interval > 0
                    and total_so_far > 0
                    and total_so_far % config.deep_cycle_interval == 0
                )

            state.log(f"  [Analyze {i + 1}/{total}] persona={mutation['persona_name']}")
            result = run_observe(
                state,
                config,
                mutation,
                deep=deep_observe,
                analyze_mode=True,
                static_context=static_context,
            )

            if result.success:
                count = result.metadata.get("proposals_saved", 0)
                saved_total += count
                state.log(f"  [Analyze] {count} proposals saved")
            else:
                stderr_detail = f" stderr: {result.stderr[:200]}" if result.stderr else ""
                state.log(f"  [Analyze] Observe failed.{stderr_detail}")
                failures.append(result.stderr.strip()[-200:] or "no output")
                # The next persona, or the next run, still needs what this one was given.
                state.stimuli.restore()
                state.decisions.restore()

    summary = f"{saved_total} proposals saved from {total} persona(s)"
    if failures and len(failures) == total:
        summary = f"Error: Observe failed: {failures[-1]}\n{summary}"
    else:
        summary = f"Analyze complete: {summary}"
        if failures:
            summary += f"\n{len(failures)} persona(s) failed. The last one: {failures[-1]}"
    state.log(summary)
    return summary


async def run_cycles(
    project: str,
    cycles: int | None = None,
    dry_run: bool = False,
    no_meta: bool = False,
    no_scout: bool = False,
    observe_mode: str | None = None,
    persona_id: str | None = None,
    adversarial_id: str | None = None,
    group: str | None = None,
    all_personas: bool = False,
    cautious: bool = False,
    resume: bool | None = None,
    level: str | None = None,
) -> str:
    """Run N evolution cycles on a project.

    Args:
        cautious: If True, pause after Plan and return plan summary for review.
                  Call again with resume=True to proceed or resume=False to cancel.
        resume: True = resume a paused cautious session; False = cancel it;
                None = normal run (no pending state interaction).

    Returns a summary string of the run.
    """
    # Handle resume/cancel for cautious mode
    if resume is True:
        return await _resume_cautious(project)

    if resume is False:
        if not _has_pending(project):
            return "No paused cautious session found."
        state_tmp = ProjectState(project)
        state_tmp.clear_pending()
        return "Cautious evolve cancelled. No changes made."

    # Deprecate --dry-run: redirect to run_analyze
    if dry_run:
        import warnings

        warnings.warn(
            "--dry-run is deprecated. Use `evonest analyze` instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        _state_dep = ProjectState(project)
        _state_dep.log("WARNING: --dry-run is deprecated. Redirecting to analyze mode.")
        return await run_analyze(
            project=project,
            persona_id=persona_id,
            adversarial_id=adversarial_id,
            group=group,
            all_personas=all_personas,
            observe_mode=observe_mode,
        )
    if problem := repository_problem(ProjectState(project).project):
        return f"Error: {problem}"
    config = EvonestConfig.load(project, dry_run=dry_run)
    if level is not None:
        config.active_level = level
        config._apply_level(level)
    if cycles is not None:
        if cycles < 1:
            return f"Error: cycles must be 1 or more, got {cycles}"
        config.max_cycles_per_run = cycles
    if observe_mode is not None:
        config.observe_mode = observe_mode

    state = ProjectState(project)
    state.ensure_dirs()

    # Dynamically compute observe max_turns based on project file count
    # Use git ls-files to respect .gitignore (excludes .venv, node_modules, etc.)
    file_count = _count_source_files(project)
    config.max_turns.observe = max(
        config.observe_turns_min_quick,
        int(file_count * config.observe_turns_quick_ratio),
    )
    config.max_turns.observe_deep = max(
        config.observe_turns_min_deep,
        int(file_count * config.observe_turns_deep_ratio),
    )

    # Build persona sweep queue if --all-personas requested
    persona_queue: list[str] | None = None
    if all_personas:
        from evonest.core.mutations import load_personas

        _state_tmp = ProjectState(project)
        persona_queue = [p["id"] for p in load_personas(_state_tmp)]
        config.max_cycles_per_run = len(persona_queue)

    total_cycles = config.max_cycles_per_run
    completed = 0
    notes: list[str] = []
    agent_errors: list[str] = []  # one per cycle that ended before Execute

    state.log(
        f"Evonest starting ({total_cycles} cycles, model={config.model}, "
        f"dry_run={config.dry_run}, files={file_count})"
    )

    proj_name = Path(project).resolve().name

    # Gather static context once — reused across all cycles/personas
    static_context = _gather_static_context(project, config)
    if static_context:
        state.log(f"  Static context gathered ({len(static_context)} chars)")

    with EvonestLock(state.lock_path):
        for cycle in range(1, total_cycles + 1):
            state.log(f"=== Cycle {cycle}/{total_cycles} ===")
            cycle_start = time.time()

            # --- Meta-observe check ---
            if not no_meta and not config.dry_run:
                progress = state.read_progress()
                if should_run_meta(progress, config):
                    state.log("  [META] Running meta-observe...")
                    _run_meta_observe(state, config)

            # --- Scout check (external search) ---
            if not no_scout and not config.dry_run:
                progress = state.read_progress()
                if should_run_scout(progress, config):
                    state.log("  [SCOUT] Running external scout...")
                    _run_scout(state, config)

            # --- Select mutation ---
            effective_persona_id = (
                persona_queue[cycle - 1] if persona_queue is not None else persona_id
            )
            mutation = select_mutation(
                state,
                config.adversarial_probability,
                config,
                persona_id=effective_persona_id,
                adversarial_id=adversarial_id,
                group=group,
            )
            state.log(
                f"  Mutation: persona={mutation['persona_name']} "
                f"({mutation['persona_id']}), "
                f"adversarial={mutation.get('adversarial_name') or 'none'}"
            )

            # --- Phase 1: Observe ---
            progress = state.read_progress()
            total_so_far = progress.get("total_cycles", 0)
            if config.observe_mode == "deep":
                deep_observe = True
            elif config.observe_mode == "quick":
                deep_observe = False
            else:  # "auto"
                deep_observe = (
                    config.deep_cycle_interval > 0
                    and total_so_far > 0
                    and total_so_far % config.deep_cycle_interval == 0
                )
            observe_turns = (
                config.max_turns.observe_deep if deep_observe else config.max_turns.observe
            )
            mode_label = "deep" if deep_observe else "quick"
            state.log(f"  [1/4] Observe ({mode_label}, max_turns={observe_turns})...")
            observe_result = run_observe(
                state,
                config,
                mutation,
                deep=deep_observe,
                static_context=static_context,
            )
            if not observe_result.success:
                stderr_detail = (
                    f" stderr: {observe_result.stderr[:300]}" if observe_result.stderr else ""
                )
                state.log(f"  ERROR: Observe produced no output. Skipping cycle.{stderr_detail}")
                notify(f"Evonest [{proj_name}] — ⚠️ Skipped", "Observe produced no output")
                agent_errors.append(f"Observe failed: {observe_result.stderr[:300] or 'no output'}")
                update_progress(
                    state, False, mutation["persona_id"], mutation["adversarial_id"], []
                )
                _record_cycle(state, cycle, cycle_start, False, mutation, [], "")
                state.stimuli.restore()
                state.decisions.restore()
                continue

            state.log(f"  Observe complete ({len(observe_result.output)} bytes)")
            notify(f"Evonest [{proj_name}] — Observe ✓", "→ Plan phase")

            # --- Phase 2: Plan ---
            state.log("  [2/4] Plan...")
            plan_result = run_plan(state, config)
            if not plan_result.success:
                stderr_detail = f" stderr: {plan_result.stderr[:300]}" if plan_result.stderr else ""
                state.log(f"  ERROR: Plan produced no output. Skipping cycle.{stderr_detail}")
                notify(f"Evonest [{proj_name}] — ⚠️ Skipped", "Plan produced no output")
                agent_errors.append(f"Plan failed: {plan_result.stderr[:300] or 'no output'}")
                update_progress(
                    state, False, mutation["persona_id"], mutation["adversarial_id"], []
                )
                _record_cycle(state, cycle, cycle_start, False, mutation, [], "")
                state.decisions.restore()  # Execute has not seen them
                continue

            if plan_result.metadata.get("no_improvements"):
                state.log("  No improvements needed. Stopping.")
                notes.append(f"Stopped in cycle {cycle}: the plan found nothing worth improving.")
                break

            state.log(f"  Plan complete ({len(plan_result.output)} bytes)")
            notify(f"Evonest [{proj_name}] — Plan ✓", "→ Execute phase")

            # --- Cautious mode: pause after Plan ---
            if cautious:
                plan_summary = _plan_summary(state, plan_result.output)
                pending_data = {
                    "created_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "project": str(state.project),
                    "cycle": cycle,
                    "mutation": {
                        "persona_id": mutation["persona_id"],
                        "persona_name": mutation["persona_name"],
                        "adversarial_id": mutation.get("adversarial_id"),
                        "adversarial_name": mutation.get("adversarial_name"),
                        "decisions_section": mutation.get("decisions_section", ""),
                    },
                    "plan_summary": plan_summary,
                    "plan_path": str(state.plan_path),
                    "plan_digest": _plan_digest(state),
                    "config_snapshot": {
                        "model": config.model,
                        "code_output": config.code_output,
                        "execute_turns": config.max_turns.execute,
                    },
                    "status": "waiting_for_confirmation",
                }
                state.write_pending(pending_data)
                state.log("  [Cautious] Paused after Plan. Awaiting confirmation.")
                return (
                    f"CAUTIOUS MODE: Paused after Plan phase.\n\n"
                    f"Persona: {mutation['persona_name']}\n\n"
                    f"Plan summary:\n{plan_summary}\n\n"
                    f"To proceed: call evonest_evolve(project=..., resume=True)\n"
                    f"To cancel:  call evonest_evolve(project=..., resume=False)"
                )

            # --- Phase 3: Execute (skip if dry-run) ---
            if config.dry_run:
                state.log("  [3/4] Execute: SKIPPED (dry run)")
                state.log("  [4/4] Verify: SKIPPED (dry run)")
                update_progress(state, True, mutation["persona_id"], mutation["adversarial_id"], [])
                completed += 1
                _recalculate(state, mutation)
                _record_cycle(state, cycle, cycle_start, True, mutation, [], "dry-run")
                continue

            state.log("  [3/4] Execute...")

            delivery = apply_plan(
                state,
                config,
                cycle_num=cycle,
                branch=f"evonest/cycle-{cycle}-{mutation['persona_id']}",
                mutation=mutation,
                decisions_section=mutation.get("decisions_section", ""),
            )
            notes += [note for note in delivery.notes if note not in notes]
            if _finish_cycle(state, cycle, cycle_start, mutation, delivery):
                completed += 1

            duration = int(time.time() - cycle_start)
            state.log(f"  Cycle {cycle} complete ({duration}s)")

    summary = f"Evonest complete: {completed}/{total_cycles} cycles succeeded"
    if agent_errors and len(agent_errors) == total_cycles:
        summary = f"Error: {agent_errors[-1]}\n{summary}"
    summary += "".join(f"\nNote: {note}" for note in notes)
    state.log(summary)
    return summary


def _finish_cycle(
    state: ProjectState,
    cycle: int,
    cycle_start: float,
    mutation: dict[str, Any],
    delivery: Delivery,
) -> bool:
    """Report a cycle that reached Execute, and record it in progress and history."""
    title = f"Evonest [{state.project.name}]"
    success = delivery.status == "delivered"
    if success:
        state.log(f"  PASS: {delivery.commit_message}")
        notify(f"{title} — ✅ PASS", delivery.commit_message[:80])
    elif delivery.status == "unchanged":
        state.log("  SKIP: No changes made.")
    else:
        state.log(f"  FAIL: {delivery.reason} — Reverted.")
        notify(f"{title} — ❌ FAIL", "Changes reverted")

    files = delivery.changed_files if success else []
    adversarial_id = mutation.get("adversarial_id")
    update_progress(state, success, mutation["persona_id"], adversarial_id, files)
    _recalculate(state, mutation)
    if success:
        prune(state, state.read_progress().get("total_cycles", 0))
    message = delivery.commit_message if success else ""
    _record_cycle(state, cycle, cycle_start, success, mutation, files, message)
    return success


def _run_meta_observe(state: ProjectState, config: EvonestConfig) -> None:
    """Run the meta-observe sub-phase."""
    prompt = build_meta_prompt(state, config)
    result = claude_runner.run(
        prompt,
        model=config.model,
        max_turns=config.max_turns.meta,
        allowed_tools=claude_runner.META_TOOLS,
        cwd=str(state.project),
    )

    state.write_text(state.meta_observe_path, result.output)

    if result.success:
        progress = state.read_progress()
        current_cycle = progress.get("total_cycles", 0)
        apply_meta_results(state, result.output, config, current_cycle)
        progress["last_meta_cycle"] = current_cycle
        state.write_progress(progress)
        state.log("  [META] Meta-observe complete")
    else:
        state.log("  [META] No output from meta-observe")


def _run_scout(state: ProjectState, config: EvonestConfig) -> None:
    """Run the scout sub-phase (external search-based mutation generation)."""
    prompt = build_scout_prompt(state)
    result = claude_runner.run(
        prompt,
        model=config.model,
        max_turns=config.max_turns.scout,
        allowed_tools=claude_runner.SCOUT_TOOLS,
        cwd=str(state.project),
    )

    state.write_text(state.root / "scout.txt", result.output)

    if result.success:
        progress = state.read_progress()
        current_cycle = progress.get("total_cycles", 0)
        summary = apply_scout_results(state, result.output, config, current_cycle)
        progress["last_scout_cycle"] = current_cycle
        state.write_progress(progress)
        state.log(
            f"  [SCOUT] Scout complete: {summary['findings_injected']} injected, "
            f"{summary['findings_skipped_score']} below threshold"
        )
    else:
        state.log("  [SCOUT] No output from scout")


def _recalculate(state: ProjectState, mutation: dict[str, Any]) -> None:
    """Recalculate weights for the personas/adversarials used."""
    from evonest.core.mutations import load_adversarials, load_personas

    personas = load_personas(state)
    adversarials = load_adversarials(state)
    recalculate_weights(
        state,
        [p["id"] for p in personas],
        [a["id"] for a in adversarials],
    )


def _record_cycle(
    state: ProjectState,
    cycle_num: int,
    start_time: float,
    success: bool,
    mutation: dict[str, Any],
    changed_files: list[str],
    commit_message: str,
) -> None:
    """Archive the cycle result to history."""
    duration = int(time.time() - start_time)
    ts = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    data = {
        "cycle": cycle_num,
        "success": success,
        "duration_seconds": duration,
        "timestamp": ts,
        "mutation": {
            "persona": mutation["persona_name"],
            "persona_id": mutation["persona_id"],
            "adversarial": mutation.get("adversarial_name"),
            "adversarial_id": mutation.get("adversarial_id"),
        },
        "improvement_title": commit_message or None,
        "commit_message": commit_message,
        "files_changed": changed_files,
    }
    progress = state.read_progress()
    total = progress.get("total_cycles", cycle_num)
    state.save_cycle_history(total, data)


# ── File counting ────────────────────────────────────────


def _count_source_files(project: str) -> int:
    """Count tracked Python source files, respecting .gitignore.

    Falls back to rglob excluding common non-source dirs if git is unavailable.
    """
    try:
        result = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.py"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=project,
            timeout=15,
        )
        if result.returncode == 0:
            lines = [line for line in result.stdout.splitlines() if line.strip()]
            return len(lines)
    except (subprocess.SubprocessError, FileNotFoundError):
        pass

    # Fallback: rglob excluding common non-source directories
    exclude_dirs = {
        ".venv",
        "venv",
        "node_modules",
        ".git",
        "dist",
        "build",
        "__pycache__",
        ".tox",
        ".eggs",
        "*.egg-info",
    }
    count = 0
    for p in Path(project).rglob("*.py"):
        if not any(part in exclude_dirs for part in p.parts):
            count += 1
    return count


# ── Cautious mode helpers ─────────────────────────────────


def _has_pending(project: str) -> bool:
    """Check if a cautious-mode pending session exists."""
    try:
        state = ProjectState(project)
        return state.pending_path.exists()
    except Exception:
        return False


def _plan_summary(state: ProjectState, plan: str) -> str:
    if len(plan) <= 500:
        return plan
    return f"{plan[:500]}\n[... cut here; the whole plan is in {state.plan_path}]"


def _plan_digest(state: ProjectState) -> str:
    return hashlib.sha256(state.read_text(state.plan_path).encode("utf-8")).hexdigest()


async def _resume_cautious(project: str) -> str:
    """Resume a paused cautious evolve cycle (Execute + Verify + commit)."""
    state = ProjectState(project)
    if not state.read_pending():
        return "No paused cautious session found."
    if problem := repository_problem(state.project):
        return f"Error: {problem}"

    config = EvonestConfig.load(project)

    with EvonestLock(state.lock_path):
        pending = state.read_pending()
        if not pending:
            return "No paused cautious session found."
        digest = _plan_digest(state)
        if pending.get("plan_digest", digest) != digest:
            # `improve` and another `evolve` write the same file.
            state.write_pending({**pending, "plan_digest": digest})
            plan = _plan_summary(state, state.read_text(state.plan_path))
            return (
                "Error: the plan was changed after it was shown to you, by another run or by hand. "
                f"Nothing was executed. {state.plan_path} now holds:\n\n{plan}\n\n"
                "Resume again to execute this plan, or cancel."
            )
        snap = pending.get("config_snapshot", {})
        if snap.get("code_output"):
            config.code_output = snap["code_output"]
        if snap.get("model"):
            config.model = snap["model"]
        if snap.get("execute_turns"):
            config.max_turns.execute = snap["execute_turns"]

        cycle_num = pending.get("cycle", 1)
        mutation = {
            "persona_id": "unknown",
            "persona_name": "unknown",
            **pending.get("mutation", {}),
        }

        state.log(f"  [Cautious] Resuming cycle {cycle_num} (Execute + Verify)")
        cycle_start = time.time()
        delivery = apply_plan(
            state,
            config,
            cycle_num=cycle_num,
            branch=f"evonest/cycle-{cycle_num}-{mutation['persona_id']}",
            mutation=mutation,
            decisions_section=mutation.get("decisions_section", ""),
        )
        state.clear_pending()
        _finish_cycle(state, cycle_num, cycle_start, mutation, delivery)

    if delivery.status == "delivered":
        duration = int(time.time() - cycle_start)
        return (
            f"Cautious evolve complete: {delivery.commit_message}\n"
            f"Changed: {', '.join(delivery.changed_files)}\n"
            f"Duration: {duration}s{delivery.note_lines}"
        )
    if delivery.status == "unchanged":
        return f"Cautious evolve: No files were changed.{delivery.note_lines}"
    return f"Cautious evolve FAILED: {delivery.reason}. Changes reverted.{delivery.note_lines}"
