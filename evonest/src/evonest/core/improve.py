"""Improve engine — select a proposal and apply it (Execute + Verify + commit).

This module is the core of the `evonest improve` mode:
1. Select a proposal from .noory/evonest/proposals/ (auto or explicit)
2. Use the proposal content as the plan
3. Run Execute + Verify
4. Commit/PR on success, revert on failure
5. Mark proposal as done
"""

from __future__ import annotations

import logging
import re
import time
from pathlib import Path

from evonest.core.config import EvonestConfig
from evonest.core.delivery import apply_plan
from evonest.core.lock import EvonestLock
from evonest.core.phases import plan_commit_message
from evonest.core.repositories import _read_user_text
from evonest.core.state import ProjectState
from evonest.core.worktree import repository_problem

logger = logging.getLogger("evonest")

_PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


def select_proposal(state: ProjectState, proposal_id: str | None = None) -> Path | None:
    """Select a proposal file to implement.

    Priority ordering:
      1. If proposal_id is given, look up that exact file.
      2. Otherwise: sort by priority (high > medium > low),
         then by file time (oldest first within the same priority).

    Returns the Path to the selected proposal file, or None if nothing available.

    Raises:
        FileNotFoundError: If proposal_id is given but file does not exist.
    """
    if proposal_id:
        name = Path(proposal_id).name
        candidate = state.proposals_dir / name
        if not candidate.exists():
            raise FileNotFoundError(f"Proposal not found: {candidate}")
        return candidate

    proposals = state.list_proposals()
    if not proposals:
        return None

    def _priority(p: Path) -> int:
        # Read first 10 lines to find priority value (always English: high/medium/low)
        try:
            text = _read_user_text(p)
            for line in text.splitlines()[:10]:
                lower = line.lower()
                if "priority" in lower:
                    for prio in ("high", "medium", "low"):
                        if prio in lower:
                            return _PRIORITY_ORDER.get(prio, 1)
        except OSError:
            pass
        return 1  # default: medium priority

    # The name starts with the persona, so its order says nothing about age.
    proposals.sort(key=lambda p: (_priority(p), p.stat().st_mtime_ns, p.name))
    return proposals[0]


def _commit_message_from_proposal(proposal_content: str) -> str | None:
    """Extract a commit message from a proposal's title line."""
    for line in proposal_content.splitlines():
        if line.startswith("# Proposal:"):
            title = line.split(":", 1)[-1].strip()
            # Convert to lowercase, replace whitespace
            slug = re.sub(r"\s+", " ", title).strip().lower()
            return f"improve: {slug}"
    return None


async def run_improve(
    project: str,
    proposal_id: str | None = None,
) -> str:
    """Select a proposal from proposals/ and execute it.

    Steps:
      1. Select proposal (by proposal_id or auto by priority+age)
      2. Load proposal content as the "plan"
      3. Write it to .noory/evonest/plan.md (so run_execute() can read it)
      4. Run Execute + Verify
      5. Commit or PR on success, revert on failure
      6. Mark proposal as done

    Returns a summary string.
    """
    config = EvonestConfig.load(project)
    state = ProjectState(project)
    state.ensure_dirs()
    if problem := repository_problem(state.project):
        return f"Error: {problem}"

    with EvonestLock(state.lock_path):
        try:
            proposal_path = select_proposal(state, proposal_id)
        except FileNotFoundError as e:
            return f"Error: {e}"

        if proposal_path is None:
            return "No pending proposals. Run `evonest analyze` first."

        proposal_content = _read_user_text(proposal_path)

        # Extract title and priority for logging
        _title = "(no title)"
        _priority = ""
        for _line in proposal_content.splitlines()[:15]:
            if _line.startswith("# Proposal:"):
                _title = _line.split(":", 1)[-1].strip()
            if "priority" in _line.lower():
                for _p in ("critical", "high", "medium", "low"):
                    if _p in _line.lower():
                        _priority = _p
                        break
        state.log(f"  [Improve] Selected proposal: {proposal_path.name}")
        state.log(f"  [Improve] Title: {_title} [{_priority}]")

        # Write proposal content as plan so run_execute() can read it
        state.write_text(state.plan_path, proposal_content)

        cycle_start = time.time()

        delivery = apply_plan(
            state,
            config,
            cycle_num=0,
            branch=f"evonest/improve-{proposal_path.stem}",
            commit_message=(
                plan_commit_message(proposal_content)
                or _commit_message_from_proposal(proposal_content)
            ),
        )

        if delivery.status == "failed":
            # The proposal stays pending: what stopped it may be gone in the next run.
            return f"Improve failed: {delivery.reason}. Changes reverted.{delivery.note_lines}"

        dest = state.mark_proposal_done(proposal_path.name)
        if delivery.status == "unchanged":
            # Archived so it doesn't block the queue: the code may already have the improvement.
            state.log(f"  [Improve] Proposal archived (no changes): {dest}")
            return (
                f"Improve skipped: Execute produced no file changes.\n"
                f"Proposal archived: {dest.name}{delivery.note_lines}"
            )

        state.log(f"  [Improve] PASS: {delivery.commit_message}")
        state.log(f"  [Improve] Proposal archived to: {dest}")
        duration = int(time.time() - cycle_start)
        return (
            f"Improve complete: {delivery.commit_message}\n"
            f"Changed files: {', '.join(delivery.changed_files)}\n"
            f"Proposal archived: {dest.name}\n"
            f"Duration: {duration}s{delivery.note_lines}"
        )
