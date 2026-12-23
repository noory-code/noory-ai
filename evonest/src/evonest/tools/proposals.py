"""evonest_proposals — List and manage proposals."""

from __future__ import annotations

from evonest.core.improve import read_proposal, sort_by_priority
from evonest.server import mcp


@mcp.tool()
async def evonest_proposals(
    project: str,
    action: str = "list",
    filename: str = "",
) -> str:
    """List pending proposals or mark one as done (moves to proposals/done/).

    Args:
        project: Absolute path to the target project.
        action:  "list" (default) — show pending proposals.
                 "done" — mark a proposal as completed and move it to done/.
        filename: Required when action="done". Bare filename of the proposal
                  (e.g. 'security-auditor-shell-injection-risk-103000.md').
    """
    from evonest.core.state import ProjectState

    state = ProjectState(project)

    if action == "done":
        if not filename:
            return "Error: filename is required for action='done'."
        try:
            dest = state.mark_proposal_done(filename)
            return f"Proposal marked as done: {dest}"
        except FileNotFoundError as e:
            return f"Error: {e}"

    if action != "list":
        return f"Error: unknown action '{action}'. Use 'list' or 'done'."

    proposals = state.list_proposals()
    if not proposals:
        return "No pending proposals."

    sorted_proposals = sort_by_priority(proposals)

    lines = [f"Pending proposals ({len(proposals)}):"]
    for i, p in enumerate(sorted_proposals, 1):
        title, priority, persona = read_proposal(p)
        lines.append(f"\n  [{i}] {title or p.name}")
        lines.append(f"      priority: {priority or '?'} | persona: {persona or '?'}")
        lines.append(f"      {p.name}")
    lines.append("")
    lines.append("To execute: evonest_improve(project, proposal_id='<filename>')")
    lines.append("To mark done: evonest_proposals(project, action='done', filename='<filename>')")
    return "\n".join(lines)
