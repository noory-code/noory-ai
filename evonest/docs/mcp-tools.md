# Evonest MCP Tools

## Registration

The Claude Code and Codex plugins register the server. To register it by hand, see
[Install → Manual](../README.md#manual) in the README. A manual Codex entry also needs
`EVONEST_AGENT_BACKEND=codex` in the server's environment.

Evonest data lives under `.noory/evonest/` in the target project (a legacy
`.evonest/` directory is migrated automatically on first access).

## Tools

18 tools are registered (`src/evonest/server.py`), grouped below by purpose.

### Setup

#### evonest_init

Initialize `.noory/evonest/` in a project directory.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `path` | string | yes | — | Path to the target project |
| `level` | string | no | `"standard"` | Analysis depth preset: `"quick"` (haiku), `"standard"` (sonnet), `"deep"` (opus) |

Creates: `config.json`, `identity.md`, `progress.json`, `backlog.json`, dynamic mutation files, `advice.json`, `environment.json`, `scout.json`, subdirectories, updates `.gitignore`. Existing files are kept.

`identity.md` is drafted by an agent that reads the project, so the call can take minutes. When no agent could do it, the blank template is written and the answer says so. Set `EVONEST_SKIP_IDENTITY_DRAFT=1` in the server's environment to write the blank template instead.

---

### Modes

#### evonest_analyze

Run the Observe phase only, saving ALL identified improvements as proposals. No code is changed, and none of the project's commands run.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project` | string | yes | — | Absolute path to target project |
| `persona_id` | string | no | — | Force a specific persona ID |
| `adversarial_id` | string | no | — | Force adversarial ID, or `"none"` to disable |
| `group` | string | no | — | Persona group filter (`"biz"`, `"tech"`, `"quality"`) |
| `all_personas` | bool | no | `false` | Run every persona once; each produces its own batch of proposals |
| `observe_mode` | string | no | — | `"auto"`, `"quick"`, or `"deep"` |
| `level` | string | no | — | Analysis depth preset, overrides `active_level` from config |

Runs in the background and returns immediately with the process PID and log path; `.noory/evonest/logs/current.log` ends with the number of proposals saved. Proposals are saved to `.noory/evonest/proposals/` for human review.

Returns an error, and starts no agent, when the project is not initialized, its config is invalid, another run is active on the project, or an option names something that does not exist (a level, observe mode, persona, adversarial, or group; the error lists the valid names). This also holds for `evonest_evolve` and `evonest_improve`. Those two also need a Git repository with at least one commit and no unfinished merge, rebase, cherry-pick, revert, or bisect.

A run that ends writes `completed:` or `failed:` to the log. A result that starts with `Error:`, `Improve failed`, or `Cautious evolve FAILED` is a failure as well; the same run in a terminal exits with 1. A line that starts with `Note:` says what is left for the user to do, such as where a file of theirs is that could not be put back.

#### evonest_evolve

Run the full evolution cycle: Observe → Plan → Execute → Verify → commit/PR.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project` | string | yes | — | Absolute path to target project |
| `cycles` | int | no | from config | Number of cycles to run, 1 or more |
| `no_meta` | bool | no | `false` | Skip meta-observe |
| `no_scout` | bool | no | `false` | Skip scout phase |
| `observe_mode` | string | no | — | `"auto"`, `"quick"`, or `"deep"` |
| `persona_id` | string | no | — | Force a specific persona |
| `adversarial_id` | string | no | — | Force adversarial, or `"none"` to disable |
| `group` | string | no | — | Persona group filter |
| `all_personas` | bool | no | `false` | Run every persona once |
| `cautious` | bool | no | `false` | End the run after the Plan phase of the first cycle and keep the plan for review |
| `resume` | bool | no | — | With a paused cautious session: `true` to execute the plan, `false` to cancel it. Other options are ignored |
| `level` | string | no | — | Analysis depth preset, overrides `active_level` from config |

Runs in the background and returns immediately with the process PID and log path.

Cautious mode takes two calls. After `cautious=true`, wait until `.noory/evonest/logs/current.log` says `CAUTIOUS MODE: Paused after Plan phase`, review `.noory/evonest/plan.md`, then call again with `resume=true` (runs in the background) or `resume=false`.

#### evonest_improve

Execute a proposal: select → Execute → Verify → commit/PR. No Observe or Plan phases run — the proposal content is the plan.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project` | string | yes | — | Absolute path to target project |
| `proposal_id` | string | no | — | Bare filename of the proposal to execute; if omitted, auto-selects by priority then age |
| `all` | bool | no | `false` | Execute every pending proposal once, sequentially, by priority then age |

Blocks until the proposal is fully processed (build + tests + commit). The work itself runs in a background process: when the call is cancelled, times out, or the host closes, it goes on to the end, and the result is in `.noory/evonest/logs/current.log` after `evonest improve completed:`. With `all`, the proposals after the current one then stay pending.

A proposal whose execution, verification or commit fails is reverted and stays pending; a batch goes on with the next one and lists what is still pending.

#### evonest_run — DEPRECATED

**Deprecated: use [`evonest_evolve`](#evonest_evolve) instead.** Kept for backward compatibility only (`src/evonest/tools/run.py`); emits a `DeprecationWarning` on every call and runs the same `run_cycles` engine call as `evonest_evolve`, but blocks until all cycles are done.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project` | string | yes | — | Path to the project |
| `cycles` | int | no | from config | Number of cycles to run |
| `dry_run` | bool | no | `false` | Run `evonest_analyze`'s Observe pass instead of full cycles; `cycles` is then ignored |
| `no_meta` | bool | no | `false` | Skip meta-observe even if interval reached |
| `no_scout` | bool | no | `false` | Skip scout phase even if interval reached |
| `observe_mode` | string | no | — | `"auto"`, `"quick"`, or `"deep"` |
| `persona_id` | string | no | — | Force a specific persona |
| `adversarial_id` | string | no | — | Force adversarial, or `"none"` to disable |
| `group` | string | no | — | Persona group filter |
| `all_personas` | bool | no | `false` | Run every persona once |

---

### Proposals & Personas

#### evonest_proposals

List pending proposals or mark one as done.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project` | string | yes | — | Absolute path to the target project |
| `action` | string | no | `"list"` | `"list"` — show pending proposals. `"done"` — mark a proposal completed and move it to `proposals/done/` |
| `filename` | string | no | `""` | Required when `action="done"`. Bare filename of the proposal |

#### evonest_personas

List, enable, or disable personas and adversarials.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project` | string | yes | — | Path to the target project |
| `action` | string | no | `"list"` | `"list"`, `"enable"`, or `"disable"` |
| `ids` | list[string] | no | — | Persona or adversarial IDs to enable/disable |
| `group` | string | no | — | Filter by group (`"biz"`, `"tech"`, `"quality"`) — list action only |

---

### Identity

#### evonest_identity

View or replace the project identity document (`.noory/evonest/identity.md`).

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project` | string | yes | Path to the project |
| `content` | string | no | New identity content (replaces entire file) |

Without `content`: returns current identity content. With `content`: replaces the identity file.

#### evonest_identity_refresh

Re-draft `identity.md` by having an agent explore the project (same approach `evonest_init` uses to seed the initial draft).

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project` | string | yes | Path to the project |

Returns a JSON object with `current` and `draft` keys so the caller can review the proposed changes before applying them via `evonest_identity`.

---

### Status & Introspection

#### evonest_status

Show project evolution status.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project` | string | yes | Path to the project |

Returns: project path, cycle count, success/failure/rate, last run time, running state, pending proposal count, converged areas.

#### evonest_history

View recent cycle history.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project` | string | yes | — | Path to the project |
| `count` | int | no | `10` | Number of recent cycles to show |

Returns formatted history with per-cycle: timestamp, status, persona, adversarial, duration, commit message.

#### evonest_progress

Show detailed evolution statistics.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project` | string | yes | Path to the project |

Returns: total cycles, success rate, per-persona weights and stats, per-adversarial stats, area touch counts, convergence flags.

#### evonest_config

View or update project configuration.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project` | string | yes | Path to the project |
| `settings` | dict | no | Key-value pairs to update |

Without `settings`: returns current config as JSON. With `settings`: updates the specified keys and saves to `.noory/evonest/config.json`.

Example: `evonest_config(project=".", settings={"model": "opus", "verify": {"build": "make"}})`

---

### Backlog

#### evonest_backlog

Manage the improvement backlog.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project` | string | yes | — | Path to the project |
| `action` | string | no | `"list"` | One of: `list`, `add`, `remove`, `prune` |
| `item` | dict | no | — | Item data for add/remove actions |

Actions:
- `list` — Show all backlog items
- `add` — Add an item. `item` should have `title` (required), `priority` (optional), `category` (optional)
- `remove` — Remove an item. `item` should have `id`
- `prune` — Remove completed/stale items that are more than 20 cycles old

---

### Guidance for the Next Cycle

#### evonest_stimuli

Inject an external stimulus for the next cycle.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project` | string | yes | Path to the project |
| `content` | string | yes | Stimulus content (markdown) |

The stimulus is saved to `.noory/evonest/stimuli/` and consumed on the next cycle.

Example: `evonest_stimuli(project=".", content="Focus on security vulnerabilities in the auth module")`

#### evonest_decide

Drop a human decision for the next cycle.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project` | string | yes | Path to the project |
| `content` | string | yes | Decision content (markdown) |

The decision is saved to `.noory/evonest/decisions/`. The next cycle takes it and moves the file to `decisions/.processed/`; when that cycle fails before Execute, the file goes back.

Example: `evonest_decide(project=".", content="Use PostgreSQL instead of SQLite for the database layer")`

---

### Scout

#### evonest_scout

Run the Scout phase on-demand to search for external developments.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project` | string | yes | Path to the project |

Extracts keywords from `identity.md`, searches externally, scores findings 1–10 against project alignment, and injects qualifying findings (≥ `scout_min_relevance_score`) as stimuli for the next cycle. Results cached in `.noory/evonest/scout.json` to prevent duplicate injections.

Returns a summary:
```
Scout complete:
  Found: 5
  Injected as stimuli: 3
  Below threshold: 1
  Duplicates skipped: 1
```

---

### Docs Sync

#### evonest_update_docs

Sync Claude Code and Codex instruction files (skills, commands, agents, rules, CLAUDE.md, AGENTS.md) with the project's current MCP tool definitions and docstrings.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project` | string | yes | — | Absolute path to the target project |
| `target` | string | no | `"all"` | One of: `"all"`, `"skills"`, `"commands"`, `"agents"`, `"rules"`, `"claude_md"` |
| `dry_run` | bool | no | `true` | `true` — return proposed changes as JSON without writing. `false` — apply changes to disk |

Only the instruction files themselves are written: `CLAUDE.md`, `AGENTS.md`, and `.md` files under `skills/`, `commands/`, `.claude/{skills,commands,agents,rules}/`, and `.agents/skills/`. When the agent fails, the answer starts with `Error:`.

`dry_run=false` asks the agent again, so what it writes can differ from what `dry_run=true` showed. To apply exactly what was reviewed, write the `new_content` of each file yourself.
