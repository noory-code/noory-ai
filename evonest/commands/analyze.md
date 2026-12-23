---
description: Look for improvements in the project and save them as proposals to review. No code changes.
argument-hint: "[project path] [--all-personas] [--observe-mode quick|deep|auto]"
---

Run **evonest analyze** on the target project using the `evonest_analyze` MCP tool.

Determine the project path:
- If the user gave a path, use its absolute path.
- Otherwise use the nearest directory that holds `.noory/evonest/` (or the older `.evonest/`), from
  the current one upward.
- If there is none, use the current project directory.

Call `evonest_analyze` with:
- `project`: absolute path to the target project
- `all_personas`: true if the user said `--all-personas`
- `observe_mode`: "quick", "deep", or "auto" if the user gave the flag; otherwise omit it, so the
  project's level decides

If the tool answers `Project not initialized`, ask the user whether to set up Evonest in that directory.
If yes, call `evonest_init` with `path`, show the user the drafted `.noory/evonest/identity.md` (if the
answer says it is the blank template, ask them to describe the project and fill it in), ask for their
build and test commands and save them with `evonest_config`, then call the tool again.

The tool only **starts** the run and returns a PID and a log path. Tell the user that it runs in the
background and that a desktop notification appears at the end.

When `.noory/evonest/logs/current.log` contains `evonest analyze completed:` or `evonest analyze failed:`,
summarize the text after it:
- How many proposals were saved, or what failed
- Where to find them (`.noory/evonest/proposals/`)
- Suggest running `/evonest:improve` to execute a proposal
