---
name: help
user-invocable: true
description: Explain what Evonest does, what it costs and may change, list its tools, and guide the first step.
metadata:
  version: "1.0.0"
  category: meta
  type: reference
  style: guide
  triggers: [what is evonest, evonest help, evonest tools, how to use evonest, evonest get started]
  uses: []
---

# Evonest Help

## Overview

Evonest reads your project from the point of view of one of 20 specialists, called personas (security auditor, performance engineer, first-time user, ...), and finds things to improve.

- **analyze** saves its ideas as proposals in `.noory/evonest/proposals/`. No code changes.
- **improve** carries out one proposal, runs your build and tests, and commits to the current branch.
- **evolve** does both without asking, 5 times unless you give a number. Cautious mode shows the first plan and asks.

Before the first `improve` or `evolve`: commit your own work, and set `verify.build` and `verify.test` in `.noory/evonest/config.json`; without them every change is committed unchecked. Each step is a paid agent run on your `claude` or `codex` account, and in `improve` and `evolve` the agent that changes the code has full permissions and does not ask: use them only on projects you trust. The README has the details and the costs: https://github.com/noory-code/noory-ai/tree/main/evonest

Each tool takes `project` (absolute path) as its first argument, except `evonest_init`, which takes `path`.

## Available MCP Tools

| Tool | When to use |
|------|-------------|
| `evonest_init` | First-time setup — creates `.noory/evonest/` in the target project |
| `evonest_analyze` | Look for improvements and save them as proposals (no code changes) |
| `evonest_improve` | Execute one proposal (`proposal_id=...`) or all (`all=True`) |
| `evonest_evolve` | Full cycle: Observe → Plan → Execute → Verify → commit/PR |
| `evonest_status` | Show project status summary |
| `evonest_proposals` | List pending proposals, or mark one as done |
| `evonest_history` | Show cycle history |
| `evonest_config` | Read or update `.noory/evonest/config.json` |
| `evonest_identity` | Read or write `.noory/evonest/identity.md`, the project description every cycle reads |
| `evonest_identity_refresh` | Have an agent read the project and draft identity.md again |
| `evonest_backlog` | Manage the improvement backlog |
| `evonest_stimuli` | Add a note the next cycle takes into account ("users report slow startup") |
| `evonest_decide` | Record a decision the next cycle must follow ("keep the CLI flags as they are") |
| `evonest_progress` | Show progress report |
| `evonest_scout` | Look on the web for changes in the technologies you use, as notes for the next cycle |
| `evonest_personas` | List, enable, or disable personas and adversarials (what-if challenges) |
| `evonest_update_docs` | Sync skills/commands/agents/rules/CLAUDE.md with current code |

## Quick Start

**First time on a new project — say:**

> Initialize evonest for this project, then analyze it for improvements.

Evonest will run `evonest_init`, set up `.noory/evonest/`, then `evonest_analyze` to generate the first batch of proposals. The analysis runs in the background; a desktop notification appears when it is done.

**Review and apply proposals:**

> Show me the evonest proposals, then apply the top one.

**Fully autonomous — say:**

> Run 3 evonest evolution cycles on this project.
