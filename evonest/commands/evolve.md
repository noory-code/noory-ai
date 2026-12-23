---
description: Run evonest evolve — full cycle (Observe → Plan → Execute → Verify → commit/PR).
argument-hint: "[project path] [--cycles N] [--cautious] [--all-personas]"
---

Run **evonest evolve** on the target project using the `evonest_evolve` MCP tool.

Determine the project path:
- If the user specifies a path, use that.
- If the user says "evonest" or no path given and cwd is inside the noory-ai monorepo, use the absolute path of the `evonest/` package directory.
- If the user says "distill" and a sibling checkout exists at
  `../novel-ai/plugins/distill/`, use its absolute path.
- If the user says "distill" and that sibling checkout does not exist, ask for
  the Distill project path instead of guessing another location.
- Never use the monorepo root as the project path.

Call `evonest_evolve` with:
- `project`: absolute path to the target project
- `cycles`: number of cycles if the user gave one; otherwise omit it (`max_cycles_per_run` in the
  config, 5 unless changed)
- `cautious`: true if the user said `--cautious` (pause after Plan for review)
- `all_personas`: true if the user said `--all-personas`
- `observe_mode`: "quick", "deep", or "auto" if the user asked for one; otherwise omit it, so the
  project's level decides

The tool only **starts** the run and returns a PID and a log path. Tell the user that it runs in the
background and that a desktop notification appears at the end.

**Cautious mode flow**:
1. Call `evonest_evolve` with `cautious=true`
2. Wait until `.noory/evonest/logs/current.log` contains `CAUTIOUS MODE: Paused after Plan phase`
3. Show `.noory/evonest/plan.md` to the user and ask: "Proceed? [y/N]"
4. If yes: call `evonest_evolve` again with `resume=true` (starts another background run)
5. If no: call `evonest_evolve` with `resume=false` to cancel

When the log contains `evonest evolve completed:` or `evonest evolve failed:`, summarize it:
- How many cycles succeeded
- Which files were changed
- Commit message or PR link
