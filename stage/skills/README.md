# Stage Skills

Stage provides lifecycle entry skills including:

- `stage-init`: creates or repairs `.stage/`.
- `stage-migrate`: migrates schema v3 or v4 projects to schema v5 and supports an exact pre-commit abort.
- `stage-audit`: audits the `.stage/` structure and work status.
- `stage-decision`: applies the principle-based decision gates.
- `stage-retrospective`: performs the mandatory post-work retrospective.
- `stage-close-record`: closes or reopens observations, questions, and proposals as one transaction.
- `stage-discuss`: runs asynchronous file-based discussions between different LLM sessions.
- `open-board`: opens the Stage Kanban, Waiting-lane, and Roadmap UI via `open_stage_board` (Antigravity MCP App) or `ui/server.py --web` (local browser).
- `stage-orchestra`: takes the PO role, the one session the user talks with — the talk,
  organizing work, starting plan, PM, verify, and research sessions with generated briefs,
  closing and merging.

These skills operate on Markdown and plain files, so they work on Codex, Claude, Windows, Linux, and macOS.
