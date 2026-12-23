"""evonest_scout — On-demand scout execution."""

from __future__ import annotations

import asyncio

from evonest.server import mcp


@mcp.tool()
async def evonest_scout(project: str) -> str:
    """Run the scout phase immediately to search for external developments.

    Searches for recent changes in the project's ecosystem and injects
    qualifying findings as stimuli for the next evolution cycle.
    """
    from evonest.core.config import EvonestConfig
    from evonest.core.scout import run_scout
    from evonest.core.state import ProjectState

    state = ProjectState(project)
    config = EvonestConfig.load(project)

    # In a thread: the agent runs for minutes, and the server answers nothing else meanwhile.
    result, summary = await asyncio.to_thread(run_scout, state, config)

    if summary is None:
        reason = result.stderr or result.output or "the agent produced no output"
        return f"Error: scout failed: {reason[-500:]}"

    lines = [
        "Scout complete:",
        f"  Found: {summary['findings_found']}",
        f"  Injected as stimuli: {summary['findings_injected']}",
        f"  Below threshold: {summary['findings_skipped_score']}",
        f"  Duplicates skipped: {summary['findings_skipped_duplicate']}",
    ]
    return "\n".join(lines)
