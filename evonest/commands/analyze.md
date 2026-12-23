---
description: Run evonest analyze — scan the project and save all improvement opportunities as proposals (no code changes).
argument-hint: "[project path] [--all-personas] [--observe-mode quick|deep|auto]"
---

Run **evonest analyze** on the target project using the `evonest_analyze` MCP tool.

Determine the project path:
- If the user specifies a path, use that.
- If the user says "evonest" or no path given and cwd is inside the noory-ai monorepo, use the absolute path of the `evonest/` package directory.
- If the user says "distill" and a sibling checkout exists at
  `../novel-ai/plugins/distill/`, use its absolute path.
- If the user says "distill" and that sibling checkout does not exist, ask for
  the Distill project path instead of guessing another location.
- Never use the monorepo root as the project path.

Call `evonest_analyze` with:
- `project`: absolute path to the target project (use the user's specified path, or ask if unclear)
- `all_personas`: true if the user said `--all-personas`
- `observe_mode`: "quick", "deep", or "auto" if the user gave the flag; otherwise omit it, so the
  project's level decides

The tool only **starts** the run and returns a PID and a log path. Tell the user that it runs in the
background and that a desktop notification appears at the end.

When `.noory/evonest/logs/current.log` contains `evonest analyze completed:` or `evonest analyze failed:`,
summarize the text after it:
- How many proposals were saved, or what failed
- Where to find them (`.noory/evonest/proposals/`)
- Suggest running `/evonest:improve` to execute a proposal
