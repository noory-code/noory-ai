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


def parse_proposal(text: str) -> tuple[str, str, str]:
    """Return (title, priority, persona) from the head of a proposal, "" for what it lacks."""
    head = "\n".join(text.splitlines()[:15])
    found = (
        re.search(pattern, head, re.MULTILINE | re.IGNORECASE)
        for pattern in (
            r"^# +(?:proposal: *)?(.+)$",
            r"^\W*priority\W+(\w+)",
            r"\*\*(?:author +)?persona\*\*[: ]+([^\s*]+)",
        )
    )
    title, priority, persona = (match.group(1).strip() if match else "" for match in found)
    return title, priority.lower(), persona


def read_proposal(path: Path) -> tuple[str, str, str]:
    try:
        return parse_proposal(_read_user_text(path))
    except OSError:
        return "", "", ""


def sort_by_priority(proposals: list[Path]) -> list[Path]:
    """High priority first, then oldest first. One without a known priority counts as medium."""

    def key(path: Path) -> tuple[int, int, str]:
        # The name starts with the persona, so its order says nothing about age.
        priority = read_proposal(path)[1]
        return _PRIORITY_ORDER.get(priority, 1), path.stat().st_mtime_ns, path.name

    return sorted(proposals, key=key)


def select_proposal(state: ProjectState, proposal_id: str | None = None) -> Path | None:
    """Select a proposal file to implement.

    If proposal_id is given, that exact file. Otherwise the first one of `sort_by_priority`.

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

    proposals = sort_by_priority(state.list_proposals())
    return proposals[0] if proposals else None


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

        title, priority, _ = parse_proposal(proposal_content)
        state.log(f"  [Improve] Selected proposal: {proposal_path.name}")
        state.log(f"  [Improve] Title: {title or '(no title)'} [{priority}]")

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
            return (
                f"Improve failed: {delivery.reason}. Changes reverted.\n"
                f"Proposal still pending: {proposal_path.name}{delivery.note_lines}"
            )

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
