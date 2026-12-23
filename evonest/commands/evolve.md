---
description: Find improvements, change the code, run your build and tests, and commit, without asking in between. 5 cycles unless you set --cycles; --cautious shows the first plan and asks.
argument-hint: "[project path] [--cycles N] [--cautious] [--all-personas]"
---

Run **evonest evolve** on the target project using the `evonest_evolve` MCP tool.

Determine the project path:
- If the user gave a path, use its absolute path.
- Otherwise use the nearest directory that holds `.noory/evonest/` (or the older `.evonest/`), from
  the current one upward.
- If there is none, use the current project directory.

Call `evonest_evolve` with:
- `project`: absolute path to the target project
- `cycles`: number of cycles if the user gave one; otherwise omit it (`max_cycles_per_run` in the
  config, 5 unless changed)
- `cautious`: true if the user said `--cautious` (pause after Plan for review)
- `all_personas`: true if the user said `--all-personas`
- `observe_mode`: "quick", "deep", or "auto" if the user asked for one; otherwise omit it, so the
  project's level decides

If the tool answers `Project not initialized`, ask the user whether to set up Evonest in that directory.
If yes, call `evonest_init` with `path`, show the user the drafted `.noory/evonest/identity.md` (if the
answer says it is the blank template, ask them to describe the project and fill it in), ask for their
build and test commands and save them with `evonest_config`, then call the tool again.

The tool only **starts** the run and returns a PID and a log path. Tell the user that it runs in the
background and that a desktop notification appears at the end.

**Cautious mode flow**:
1. Call `evonest_evolve` with `cautious=true`
2. Wait until `.noory/evonest/logs/current.log` contains `CAUTIOUS MODE: Paused after Plan phase`
3. Show `.noory/evonest/plan.md` to the user and ask: "Proceed? [y/N]"
4. If yes: call `evonest_evolve` again with `resume=true` (starts another background run)
5. If no: call `evonest_evolve` with `resume=false` to cancel

When the log contains `evonest evolve completed:` or `evonest evolve failed:`, summarize it:
- How many cycles succeeded, and why the others failed
- Which files were changed
- Commit message or PR link
- Every line that starts with `Note:`, unchanged: it says what is left for the user to do, such as
  where a file of theirs is that could not be put back
