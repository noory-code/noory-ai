"""evonest_evolve — Full evolution cycle (replaces evonest_run)."""

from __future__ import annotations

from evonest.core.background import check_startable, runner_command, runner_log, start
from evonest.core.worktree import repository_problem
from evonest.server import mcp


@mcp.tool()
async def evonest_evolve(
    project: str,
    cycles: int | None = None,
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
    """Run full evolution: Observe → Plan → Execute → Verify → commit/PR.

    Runs in the background — returns immediately with PID and log path. Needs a Git repository with
    a commit and no unfinished merge or rebase. A failed cycle is reverted.

    Args:
        project: Absolute path to target project.
        cycles: Number of cycles to run, 1 or more (default from config).
        no_meta: Skip meta-observe.
        no_scout: Skip scout phase.
        observe_mode: "auto", "quick", or "deep".
        persona_id: Force a specific persona.
        adversarial_id: Force adversarial, or "none" to disable.
        group: Persona group filter ("biz", "tech", "quality").
        all_personas: Run every persona once.
        cautious: If True, the run ends after the Plan phase of the first cycle and writes the
                  plan to .noory/evonest/plan.md. Review it, then call again with resume=True
                  to execute it or resume=False to cancel it.
        resume: None = normal run; True = execute the plan of a paused cautious session;
                False = cancel that session. The other options have no effect with resume.
        level: Analysis depth preset — "quick" (haiku), "standard" (sonnet), "deep" (opus).
               Overrides active_level from config.
    """
    state = check_startable(
        project,
        level=level,
        observe_mode=observe_mode,
        persona_id=persona_id,
        adversarial_id=adversarial_id,
        group=group,
    )
    cmd = runner_command("evolve", project)
    if resume is not None:
        if not state.read_pending():
            return "No paused cautious session found."
        if not resume:
            state.clear_pending()
            return "Cautious evolve cancelled. No changes made."
        cmd += ["--resume"]
        return (
            f"Resumed the paused plan (PID {start(cmd, state)}).\n"
            f"Progress log: {runner_log(state)}\n"
            f"A desktop notification will fire at completion."
        )

    if problem := repository_problem(state.project):
        raise RuntimeError(problem)

    if cycles is not None:
        if cycles < 1:
            raise ValueError(f"cycles must be 1 or more, got {cycles}")
        cmd += ["--cycles", str(cycles)]
    if no_meta:
        cmd += ["--no-meta"]
    if no_scout:
        cmd += ["--no-scout"]
    if observe_mode:
        cmd += ["--observe-mode", observe_mode]
    if persona_id:
        cmd += ["--persona-id", persona_id]
    if adversarial_id:
        cmd += ["--adversarial-id", adversarial_id]
    if group:
        cmd += ["--group", group]
    if all_personas:
        cmd += ["--all-personas"]
    if cautious:
        cmd += ["--cautious"]
    if level:
        cmd += ["--level", level]

    pid = start(cmd, state)
    if cautious:
        return (
            f"Evolve started in cautious mode (PID {pid}). It stops after the Plan phase.\n"
            f"Progress log: {runner_log(state)}\n"
            f"When the log says 'CAUTIOUS MODE: Paused', the plan is in {state.plan_path}.\n"
            f"Then call evonest_evolve with resume=True to execute it, or resume=False to cancel."
        )
    return (
        f"Evolve started (PID {pid}).\n"
        f"Progress log: {runner_log(state)}\n"
        f"A desktop notification will fire on each phase and at completion."
    )
