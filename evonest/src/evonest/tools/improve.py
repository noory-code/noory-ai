"""evonest_improve — Execute a selected proposal."""

from __future__ import annotations

import asyncio
import logging
import tempfile
from pathlib import Path

from evonest.core.background import check_startable, runner_command, runner_log, spawn
from evonest.core.config import EvonestConfig
from evonest.core.improve import sort_by_priority
from evonest.core.state import ProjectState
from evonest.server import mcp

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

    # Not an asyncio subprocess: asyncio kills those when the server ends. Closing the host in the
    # middle of a run then left half of the edits in the working tree and the user's own changes in
    # the stash. For the same reason stderr is a file, not a pipe that the server has to read.
    with tempfile.TemporaryFile() as stderr:
        proc = spawn(cmd, stderr)
        while proc.poll() is None:
            await asyncio.sleep(0.1)
        stderr.seek(0)
        errors = stderr.read().decode("utf-8", errors="replace").strip()
    log_path = runner_log(state)

    if proc.returncode != 0:
        # A runner that failed early leaves the log of the run before it, so the log is not read.
        logger.error("improve process failed (exit code %s): %s", proc.returncode, errors)
        reason = errors.partition("evonest improve failed: ")[2] or errors[-1000:]
        reason = reason.partition("\n\n")[0] or "(no error output)"
        return False, (
            f"Error: improve stopped with exit code {proc.returncode}: {reason}\nLog: {log_path}"
        )

    result = _log_after(log_path, "evonest improve completed:\n")
    return True, result or f"Improve finished, but its result is not in the log: {log_path}"


def _what_runs(project: str) -> object:
    try:
        config = EvonestConfig.load(project)
    except ValueError as e:
        return str(e)
    return config.verify, config.code_output


async def _run_all(project: str) -> str:
    """Execute every proposal that is pending now, each once."""
    state = ProjectState(project)
    names = [p.name for p in sort_by_priority(state.list_proposals())]
    if not names:
        return "No pending proposals found."

    results: list[str] = []
    settings = _what_runs(project)
    for name in names:
        finished, result = await _run_one(project, name)
        results.append(result)
        if finished and _what_runs(project) != settings:
            # The agent can write to config.json, and the next proposal would run what it says.
            results.append(
                "Stopped: verify or code_output in .noory/evonest/config.json changed during this "
                "proposal. Check that file, then run the rest."
            )
            break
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
    Blocks until the proposal is fully processed (build + tests + commit). The run itself goes on
    when this call is cancelled; its result is then in .noory/evonest/logs/current.log.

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
