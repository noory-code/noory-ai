"""evonest_improve — Execute a selected proposal."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from evonest.core.background import check_startable, runner_command, runner_log
from evonest.core.state import ProjectState
from evonest.server import mcp
from evonest.tools.proposals import sort_by_priority

logger = logging.getLogger(__name__)


def _log_after(log_path: Path, marker: str) -> str:
    """Return the text that follows the marker in the runner's log, or an empty string."""
    try:
        text = log_path.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        logger.warning("Failed to read log file: path=%s, error=%s", log_path, e)
        return ""
    return text.partition(marker)[2].strip()


async def _run_one(project: str, proposal_id: str | None) -> tuple[bool, str]:
    """Run a single improve cycle and wait for it.

    Returns whether the runner finished, and the result or the error. A proposal that failed
    verification is a finished run.
    """
    state = check_startable(project)
    cmd = runner_command("improve", project)
    if proposal_id:
        cmd += ["--proposal-id", proposal_id]

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    log_path = runner_log(state)

    if proc.returncode != 0:
        # A runner that failed early leaves the log of the run before it, so the log is not read.
        errors = stderr.decode("utf-8", errors="replace").strip()
        logger.error("improve process failed (exit code %s): %s", proc.returncode, errors)
        reason = errors.partition("evonest improve failed: ")[2] or errors[-1000:]
        reason = reason.partition("\n\n")[0] or "(no error output)"
        return False, (
            f"Error: improve stopped with exit code {proc.returncode}: {reason}\nLog: {log_path}"
        )

    result = _log_after(log_path, "evonest improve completed:\n")
    return True, result or f"Improve finished, but its result is not in the log: {log_path}"


async def _run_all(project: str) -> str:
    """Execute every proposal that is pending now, each once."""
    state = ProjectState(project)
    names = [p.name for p in sort_by_priority(state.list_proposals())]
    if not names:
        return "No pending proposals found."

    results: list[str] = []
    for name in names:
        finished, result = await _run_one(project, name)
        results.append(result)
        if not finished:
            break  # the cause is the project or the setup, so the next proposal would hit it too

    # A proposal whose changes failed verification stays pending.
    pending = {p.name for p in state.list_proposals()}
    left = [name for name in names if name in pending]
    summary = f"Batch complete: {len(names) - len(left)} of {len(names)} proposal(s) processed."
    if left:
        summary += f"\nStill pending: {', '.join(left)}"
    return summary + "\n\n" + "\n\n---\n\n".join(results)


@mcp.tool()
async def evonest_improve(
    project: str,
    proposal_id: str | None = None,
    all: bool = False,
) -> str:
    """Execute a proposal: select → Execute → Verify → commit/PR.

    No Observe or Plan phases run. The proposal content IS the plan.
    Blocks until the proposal is fully processed (build + tests + commit).

    Args:
        project: Absolute path to target project.
        proposal_id: Bare filename of the proposal to execute
                     (e.g. 'security-auditor-shell-injection-risk-103000.md').
                     If omitted, auto-selects by priority (high first) then age (oldest first).
        all: If True, execute every pending proposal once, in the same order. A proposal whose
             changes fail verification stays pending, and the batch goes on with the next one.
    """
    if all:
        return await _run_all(project)
    return (await _run_one(project, proposal_id))[1]
