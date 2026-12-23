---
name: evonest
user-invocable: true
description: >
  Use evonest MCP tools to analyze, improve, and evolve a project — observe, plan, execute, verify.
  Triggers when the user asks to run evonest, analyze code, find improvements, execute a proposal,
  or improve a project with evonest.
metadata:
  version: "1.0.5"
  category: evolution
  type: unit
  style: guide
  triggers: [run evonest, analyze code, find improvements, execute proposal, improve project, evolve code, evonest status, evonest history, show proposals]
  uses: []
---

# evonest

Use this skill when the user asks to **analyze**, **improve**, or **evolve** a project with evonest, or when they mention:
- "run evonest", "analyze my code", "find improvements"
- "execute a proposal", "apply a proposal", "improve my project"
- "run a full evolution cycle", "evolve my code"
- "show proposals", "list proposals"
- "evonest status", "evonest history"

## Available MCP Tools

All tools take `project` (absolute path) as their first argument, except `evonest_init`, which takes `path`.

| Tool | When to use |
|------|-------------|
| `evonest_init` | First time setup — creates `.noory/evonest/` in the target project |
| `evonest_analyze` | Scan and save ALL improvements as proposals (no code changes). Runs in the background |
| `evonest_improve` | Execute one proposal (blocks until complete; use `all=True` for batch) |
| `evonest_evolve` | Full cycle: Observe → Plan → Execute → Verify → commit/PR. Runs in the background |
| `evonest_status` | Show project status summary |
| `evonest_proposals` | List pending proposals, or mark one as done |
| `evonest_history` | Show cycle history |
| `evonest_config` | Read or update `.noory/evonest/config.json` |
| `evonest_identity` | Read or write `.noory/evonest/identity.md` |
| `evonest_identity_refresh` | Re-draft identity.md by having an agent explore the project (returns current + draft for review) |
| `evonest_backlog` | Manage the improvement backlog |
| `evonest_stimuli` | Add a stimulus: a note the next cycle takes into account, such as "users report slow startup" |
| `evonest_decide` | Record a user's decision that the next cycle must follow, such as "keep the CLI flags as they are" |
| `evonest_progress` | Show progress report |
| `evonest_scout` | Look on the web now for changes in the technologies the project uses, and add them as stimuli |
| `evonest_personas` | List, enable, or disable personas (review perspectives) and adversarials (what-if challenges) |
| `evonest_update_docs` | Sync skills/commands/agents/rules/CLAUDE.md with current code (dry_run=True by default) |

## Typical Workflows

`evonest_analyze` and `evonest_evolve` return as soon as the run has started. The run is over when
`.noory/evonest/logs/current.log` contains `completed:` or `failed:`. Do the next step after that:
until then the proposals are incomplete, and `evonest_improve` refuses to run.

### First time on a new project
1. `evonest_init(path)` — initialize `.noory/evonest/`
2. `evonest_identity(project)` — show the drafted description, ask the user to correct it and to name
   files Evonest must not touch. If `evonest_init` said that it is the blank template, fill it in with them
3. Ask for the build and test commands, then `evonest_config(project, settings={"verify": {"build": ..., "test": ...}})`.
   Without them every change is committed unchecked
4. `evonest_analyze(project)` — run first analysis

### Analyze → review → improve loop
1. `evonest_analyze(project)` — generates proposals
2. `evonest_proposals(project)` — show proposals to user
3. User picks one → `evonest_improve(project, proposal_id=...)` — execute it
4. If proposals remain, ask the user whether to continue

### Batch improve (process all proposals)
1. `evonest_analyze(project)` — generates proposals
2. `evonest_improve(project, all=True)` — process all pending proposals sequentially

### Fully autonomous evolution
1. `evonest_evolve(project, cycles=3)` — run 3 full cycles

### Sync documentation after code changes
1. `evonest_update_docs(project)` — Review change diff (dry_run=True by default)
2. After reviewing, if OK → write the reviewed `new_content` to those files, or call
   `evonest_update_docs(project, dry_run=False)`, which asks the agent again and can write something else

### Cautious mode (review before executing)
1. `evonest_evolve(project, cautious=True)` — ends after Plan; the log says
   `CAUTIOUS MODE: Paused after Plan phase`
2. Show `.noory/evonest/plan.md` to user, ask: "Proceed? [y/N]"
3. Yes → `evonest_evolve(project, resume=True)`
4. No → `evonest_evolve(project, resume=False)`

## Key Notes

- **`analyze` does NOT modify code** — it only saves proposals to `.noory/evonest/proposals/`
- **`improve` and `evolve` run code** — Execute starts an agent with full permissions, and Verify runs
  the project's `verify.build` and `verify.test` commands; use them only on projects the user trusts
- **`improve` requires existing proposals** — run `analyze` first if none exist
- **`improve` is synchronous** — it blocks until the full cycle (Execute → Verify → commit) completes.
  If the call ends without an answer, the run goes on in the background; its result is in the same log
- **A result with a `Note:` line** — pass it on unchanged: it says what the user has to do, such as where
  a file of theirs is that could not be put back
- **`improve(all=True)` executes every pending proposal once** — one that fails verification stays pending
- **`evolve` is the full pipeline** — combines observe + plan + execute + verify in one call
- **identity.md matters** — the richer the project identity, the better the proposals
- The `project` path must be **absolute** (not relative)
