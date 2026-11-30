---
name: open-board
description: >-
  Open the interactive Stage Board UI (Roadmap, Kanban with Waiting lane, 3-tier
  Epic/Story/Action hierarchy, Drawers, Archive, and Audit) via the
  open_stage_board MCP App tool in Antigravity or the local --web server in
  Claude Code and Codex. Use whenever the user asks to show, open, or view the
  Stage board, Kanban, Waiting lane, milestones, or Stage UI.
---

# Open Stage Board

Launch the read-only Stage Board UI for the active workspace (`.stage/`).

## 1. Choose the host path

### Antigravity / MCP Apps host (`open_stage_board` available)

Call the `open_stage_board` MCP tool exposed by the `stage_stage-ui` (or `stage-ui`) server:

- Pass `{"project_root": "<workspace-root>"}` — or `{}` when the workspace root is already active.
- This opens or updates the right-hand side pane (`aux_pane`) directly inside Antigravity without starting a separate local HTTP server.
- Remind the user if helpful that the same board is also available full-page from the left sidebar (`Stage` / `global` entrypoint) or the side pane `+` menu.
- Do **not** spawn an extra `--web` HTTP daemon unless the user explicitly asks for a browser URL.

### Claude Code, Codex, or explicit browser URL request

Start the bundled local web server against the repository root (`<plugin-root>` is the installed `stage/` directory):

```bash
python3 "<plugin-root>/ui/server.py" --project-root "<workspace-root>" --web --port 8765
```

- Run it as a background daemon so the server stays reachable.
- If port `8765` is already bound by an earlier instance or another tool, either reuse the live board if it points to the same workspace or pass `--port 0` to bind an available ephemeral port.
- Share the printed `http://127.0.0.1:<port>/` URL (or open it in the browser when using Antigravity's browser subagent).

## 2. Read-only governance boundary

The Stage Board is **read-only**: it inspects `.stage/` records (`Roadmap`, `Waiting` lane, `Epic → Story → Action` Kanban, `Drawers`, `Archive`) and can run `audit_stage.py`, attach selected card context to chat (`updateModelContext`), or send a chosen `Q-*` option (`sendMessage`).

All record mutations—registering, starting, escalating, closing, or archiving work items and decisions—still run through the corresponding Stage skills and scripts (`stage-work`, `stage-decision`, `stage-retrospective`, `stage-archive`).
