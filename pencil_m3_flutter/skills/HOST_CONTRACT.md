# Pencil M3 Flutter Host Contract

Apply these mappings before executing any Pencil M3 Flutter skill.

- The active host may be Claude Code or Codex. Use the host's available question, file, shell,
  image, and Pencil MCP tools; tool names in a workflow describe capabilities, not mandatory IDs.
- Resolve `<plugin-root>` as the directory two levels above the active `SKILL.md`. Use that absolute
  path in shell commands. Do not assume `CLAUDE_PLUGIN_ROOT` is available in an agent shell.
- Claude Code project skills live under `.claude/skills/`; Codex repository skills live under
  `.agents/skills/`. When `pmf-init` creates the project `design` skill, write the same generated
  content to both locations.
- Claude Code plugin management uses `/plugin ...`; Codex plugin management uses
  `codex plugin ...` in a terminal.
- If `python3` is missing or only opens the Microsoft Store (Windows), run the same commands with
  `python` or `py -3`.
- Pencil is now called pen.dev. Its MCP server is still named `pencil`, but newer versions have other
  tools. If a tool that a workflow names does not exist, call `read_skill` first for the exact syntax,
  then use:

  | Named in the workflow | In newer versions |
  |---|---|
  | `get_editor_state` | `get_app_state` |
  | `get_variables`, `set_variables` | `execute` with `GetVariables`, `SetVariables` |
  | `batch_get` | `execute` with `Get` |
  | `batch_design`: `I`, `U`, `D`, `G(id, "ai", prompt)` | `execute` with `Insert`, `Update`, `Delete`, `Generate("ai", id, prompt)` |
  | `get_screenshot` | `execute` with `TakeScreenshot([id])` |
  | `find_empty_space_on_canvas` | `execute` with `FindEmptySpace` |

- When reconnecting Pencil, use the active host's MCP management surface and start a new session if
  that host requires it.
