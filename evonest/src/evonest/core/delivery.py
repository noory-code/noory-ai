"""Carry out a plan: Execute, Verify, then deliver or revert.

`evolve`, a resumed cautious session, and `improve` all end this way. The working tree a user left
is the working tree they get back, plus the commit when there is one.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from evonest.core import worktree
from evonest.core.config import EvonestConfig
from evonest.core.notify import notify
from evonest.core.phases import run_execute, run_verify
from evonest.core.state import ProjectState

logger = logging.getLogger("evonest")


@dataclass
class Delivery:
    """How a plan ended."""

    status: str  # "delivered" | "unchanged" | "failed"
    commit_message: str = ""
    changed_files: list[str] = field(default_factory=list)
    reason: str = ""  # why it failed
    notes: list[str] = field(default_factory=list)  # what the user has to know or do

    @property
    def note_lines(self) -> str:
        """The notes as lines to append to a summary."""
        return "".join(f"\nNote: {note}" for note in self.notes)


def pr_body(mutation: dict[str, Any] | None) -> str:
    persona = mutation.get("persona_name", "unknown") if mutation else "unknown"
    adversarial = mutation.get("adversarial_name") if mutation else None
    lines = [f"Automated improvement by Evonest.\n\nPersona: **{persona}**"]
    if adversarial:
        lines.append(f"Adversarial: **{adversarial}**")
    lines.append("\n---\n*Review and merge if this looks good.*")
    return "\n".join(lines)


def apply_plan(
    state: ProjectState,
    config: EvonestConfig,
    *,
    cycle_num: int,
    branch: str,
    mutation: dict[str, Any] | None = None,
    decisions_section: str = "",
    commit_message: str | None = None,
) -> Delivery:
    """Execute the plan in plan.md, verify it, and commit it or take it back.

    Args:
        branch: Branch name to start from in pull request mode.
        commit_message: Used instead of the one in the plan.
    """
    project = state.project
    try:
        checkpoint = worktree.create_checkpoint(project)
    except worktree.GitError as exc:
        # Execute has not run, so nothing has to be put back.
        return _logged(state, Delivery("failed", reason=f"cannot set your changes aside: {exc}"))

    finished = False
    try:
        result = _execute_and_deliver(
            state,
            config,
            checkpoint,
            cycle_num=cycle_num,
            branch=branch,
            mutation=mutation,
            decisions_section=decisions_section,
            commit_message=commit_message,
        )
        finished = True
    finally:
        # Also when the run is stopped or crashes: its half-done edits are taken out first.
        if not finished:
            _take_back(state, checkpoint)
        warning = _restore(state, checkpoint)
    if warning:
        result.notes.append(warning)
    return _logged(state, result)


def _execute_and_deliver(
    state: ProjectState,
    config: EvonestConfig,
    checkpoint: worktree.Checkpoint,
    *,
    cycle_num: int,
    branch: str,
    mutation: dict[str, Any] | None,
    decisions_section: str,
    commit_message: str | None,
) -> Delivery:
    execute = run_execute(state, config, decisions_section)
    state.log(f"  Execute complete ({len(execute.output)} bytes)")
    if not execute.success:
        # Cut short or never started: what it left may pass the tests and still be half of a plan.
        _take_back(state, checkpoint)
        reason = execute.stderr.strip()[-300:] or execute.output.strip()[:300] or "no output"
        return Delivery("failed", reason=f"execute: {reason}")

    notify(f"Evonest [{state.project.name}] — Execute ✓", "→ Verify phase")
    state.log("  [4/4] Verify...")
    verify = run_verify(state, config, cycle_num, checkpoint.untracked)
    message = commit_message or verify.commit_message

    if not verify.changed_files:
        return Delivery("unchanged", commit_message=message)
    if not verify.overall:
        _take_back(state, checkpoint)
        return Delivery("failed", message, verify.changed_files, reason=verify.notes)

    delivery = Delivery("delivered", message, verify.changed_files)
    try:
        if config.code_output == "pr":
            delivery.notes.append(
                worktree.open_pull_request(
                    state.project, message, verify.changed_files, branch, pr_body(mutation)
                )
            )
        else:
            worktree.commit(state.project, message, verify.changed_files)
    except worktree.GitError as exc:
        kept = worktree.revert(state.project, checkpoint, keep=True)
        delivery.status, delivery.reason = "failed", f"cannot commit: {exc}"
        if kept:
            delivery.notes.append(
                f"the verified changes are in the stash. Get them with: git stash apply {kept[:12]}"
            )
    return delivery


def _take_back(state: ProjectState, checkpoint: worktree.Checkpoint) -> None:
    try:
        reverted = worktree.revert(state.project, checkpoint)
    except worktree.GitError as exc:
        state.log(f"  WARNING: Could not revert all changes: {exc}")
        return
    if reverted:
        state.log(f"  Reverted. To see what was tried: git stash apply {reverted[:12]}")


def _restore(state: ProjectState, checkpoint: worktree.Checkpoint) -> str | None:
    try:
        return worktree.restore_checkpoint(state.project, checkpoint)
    except worktree.GitError as exc:
        logger.warning("Restoring the checkpoint failed: %s", exc)
        return (
            f"your uncommitted changes could not be put back ({exc}). "
            f"Restore them with: git stash apply {(checkpoint.stash or '')[:12]}"
        )


def _logged(state: ProjectState, delivery: Delivery) -> Delivery:
    for note in delivery.notes:
        state.log(f"  NOTE: {note}")
    return delivery
