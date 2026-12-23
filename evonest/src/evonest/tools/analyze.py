"""evonest_analyze — Observe-only pass, all improvements become proposals."""

from __future__ import annotations

from evonest.core.background import check_startable, runner_command, runner_log, start
from evonest.server import mcp


@mcp.tool()
async def evonest_analyze(
    project: str,
    persona_id: str | None = None,
    adversarial_id: str | None = None,
    group: str | None = None,
    all_personas: bool = False,
    observe_mode: str | None = None,
    level: str | None = None,
) -> str:
    """Run Observe phase only, saving ALL identified improvements as proposals.

    No code is changed. All improvements regardless of category are saved to
    .noory/evonest/proposals/ for human review. Runs in the background — returns immediately.

    Args:
        project: Absolute path to target project.
        persona_id: Force a specific persona ID.
        adversarial_id: Force adversarial ID, or "none" to disable.
        group: Persona group filter ("biz", "tech", "quality").
        all_personas: Run every persona once. Each produces its own batch of proposals.
        observe_mode: "auto" (default), "quick", or "deep".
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
    cmd = runner_command("analyze", project)
    if persona_id:
        cmd += ["--persona-id", persona_id]
    if adversarial_id:
        cmd += ["--adversarial-id", adversarial_id]
    if group:
        cmd += ["--group", group]
    if all_personas:
        cmd += ["--all-personas"]
    if observe_mode:
        cmd += ["--observe-mode", observe_mode]
    if level:
        cmd += ["--level", level]

    pid = start(cmd, state)
    return (
        f"Analyze started (PID {pid}).\n"
        f"Progress log: {runner_log(state)}\n"
        f"A desktop notification will fire when complete."
    )
