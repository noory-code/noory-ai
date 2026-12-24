# Evonest Architecture

## Key Differentiators

### Multi-Persona System
Single-AI tools (Aider, Cursor) offer only one perspective at a time. Evonest picks one persona per cycle, runs it as a fully isolated Claude Code or Codex process, and rotates through 20 built-in perspectives over time. security-auditor, chaos-engineer, and performance-engineer run independently with no shared context between them.

### Adaptive Learning
GitHub Copilot Workspace uses a fixed workflow. Evonest recalculates persona weights after every cycle — successful personas run more often; underperforming ones are deprioritized. After 50 cycles, the distribution reflects what actually works for your specific project.

### MCP-Native Integration
Aider is a standalone CLI with no context sharing. Copilot Workspace is isolated in a web UI. Evonest runs as a plugin in Claude Code or Codex and selects the matching CLI for its isolated phases.

## Module Map

```
src/evonest/
├── __init__.py           # Version, entry point router (MCP server vs CLI)
├── __main__.py           # python -m evonest
├── server.py             # FastMCP server (stdio transport)
├── cli.py                # argparse CLI (init, run, status, config, ...)
├── _runner.py            # Background process for analyze / evolve / improve started by MCP tools
│
├── tools/                 # MCP tool definitions (thin wrappers)
│   ├── analyze.py         # evonest_analyze → _runner → core.orchestrator.run_analyze
│   ├── improve.py         # evonest_improve → _runner → core.improve.run_improve
│   ├── evolve.py          # evonest_evolve → _runner → core.orchestrator.run_cycles
│   ├── run.py             # evonest_run (deprecated → evonest_evolve)
│   ├── init.py            # evonest_init → core.initializer.init_project
│   ├── proposals.py       # evonest_proposals → core.state, core.improve.sort_by_priority
│   ├── personas.py        # evonest_personas → core.mutations list/enable/disable
│   ├── status.py          # evonest_status → core.state.ProjectState.summary
│   ├── history.py         # evonest_history → core.history.get_recent_history
│   ├── config.py          # evonest_config → core.config.EvonestConfig
│   ├── identity.py        # evonest_identity, evonest_identity_refresh → core.state / core.initializer
│   ├── progress.py        # evonest_progress → core.progress.get_progress_report
│   ├── backlog.py         # evonest_backlog → core.backlog.manage_backlog
│   ├── stimuli.py         # evonest_stimuli → core.state.add_stimulus
│   ├── decide.py          # evonest_decide → core.state.add_decision
│   ├── scout.py           # evonest_scout → core.scout
│   └── update_docs.py     # evonest_update_docs → core.doc_updater.run_update_docs
│
├── core/                  # Engine logic (MCP-agnostic)
│   ├── state.py           # ProjectState — all .noory/evonest/ paths + file I/O
│   ├── data_root.py       # evonest_data_root() — resolves .noory/evonest/, migrates legacy .evonest/
│   ├── paths.py           # EvonestPaths — pure path calculations, no I/O
│   ├── repositories.py    # Per-concern repositories (Identity, Proposal, Stimulus, ...) — file I/O
│   ├── config.py          # EvonestConfig — 3-tier resolution dataclass
│   ├── lock.py            # EvonestLock — one run per project (OS lock on a lock file)
│   ├── initializer.py     # init_project — create data root + templates
│   ├── orchestrator.py    # run_cycles — main cycle loop
│   ├── phases.py          # run_observe, run_plan, run_execute, run_verify
│   ├── programs.py        # Finds programs on PATH; Git calls that only read
│   ├── static_inventory.py # Test list read from source text, without running project code
│   ├── delivery.py        # apply_plan — checkpoint → Execute → Verify → commit/PR or revert → restore
│   ├── worktree.py        # The git operations of apply_plan
│   ├── model_output.py    # Reads the JSON in an agent's answer
│   ├── improve.py         # run_improve — select_proposal → apply_plan; the order of proposals
│   ├── background.py      # Checks and starts _runner processes for the MCP tools
│   ├── claude_runner.py   # Claude Code / Codex subprocess wrapper
│   ├── process_manager.py # ProcessManager — subprocess retry/timeout/stderr abstraction
│   ├── mutations.py       # load + merge + weighted select; refuses unknown names
│   ├── progress.py        # update_progress, recalculate_weights
│   ├── backlog.py         # save_observations, update_status, prune
│   ├── meta_observe.py    # build_meta_prompt, apply_meta_results, expire
│   ├── scout.py           # run_scout, apply_scout_results, should_run_scout
│   ├── doc_updater.py     # run_update_docs — sync skills/commands/agents/rules/CLAUDE.md
│   ├── notify.py          # notify() — cross-platform desktop notification
│   └── history.py         # build_history_summary, get_recent_history
│
├── prompts/               # Phase prompt templates (markdown)
│   ├── observe.md
│   ├── observe_deep.md
│   ├── plan.md
│   ├── execute.md
│   ├── verify.md
│   ├── meta_observe.md
│   ├── scout.md
│   ├── identity_draft.md
│   └── update_docs.md
│
└── templates/             # Copied to the project's data root on init
    ├── config.json
    ├── identity.md
    ├── progress.json
    └── backlog.json
```

`scout.json`, `dynamic-personas.json`, `dynamic-adversarials.json`, `advice.json`, and
`environment.json` are generated directly by `initializer.py` as empty JSON (`{}` or `[]`) —
they are not copied from a file under `templates/`.

## Orchestrator Flow

```
evonest evolve
  │
  ├─ Load EvonestConfig (3-tier: defaults < .noory/evonest/config.json < runtime args)
  ├─ Create ProjectState (validates .noory/evonest/ exists)
  ├─ Refuse: no Git commit, an unfinished merge or rebase, cycles < 1, an unknown persona,
  │   adversarial, or group (before any agent starts)
  ├─ Acquire EvonestLock (prevents concurrent runs)
  │
  └─ For each cycle (1..N):
      │
      ├─ Meta-observe check (every N cycles, if not --no-meta)
      │   ├─ Build prompt (history + stats + personas + backlog + identity)
      │   ├─ Run selected agent backend with meta_observe.md
      │   ├─ Expire old dynamic mutations (TTL check)
      │   ├─ Apply results (new personas, adversarials, auto-stimuli)
      │   └─ Save strategic advice → .noory/evonest/advice.json
      │
      ├─ Scout check (every scout_cycle_interval cycles, if scout_enabled and not --no-scout)
      │   ├─ Extract keywords from identity.md
      │   ├─ Run selected agent backend with scout.md
      │   ├─ Score findings 1–10 against project identity/values
      │   ├─ Inject findings ≥ scout_min_relevance_score as stimuli
      │   └─ Cache all findings → .noory/evonest/scout.json (dedup)
      │
      ├─ Select mutation (weighted random)
      │   ├─ Pick persona (built-in + dynamic, weighted by success rate)
      │   ├─ Maybe pick adversarial (20% chance, weighted)
      │   ├─ Consume stimuli (.noory/evonest/stimuli/*.md → .processed/)
      │   └─ Consume decisions (.noory/evonest/decisions/*.md → .processed/)
      │
      ├─ Phase 1: OBSERVE
      │   ├─ Assemble prompt (observe.md + identity + history + convergence
      │   │   + advisor guidance + environment cache
      │   │   + persona + adversarial + stimuli + decisions)
      │   ├─ Run selected agent backend that can only read
      │   ├─ Save output to .noory/evonest/observe.md
      │   ├─ Extract improvements → .noory/evonest/backlog.json
      │   ├─ Proposal items → .noory/evonest/proposals/{persona}-{title}-{HHMMSS}.md (no code change)
      │   └─ Cache ecosystem items → .noory/evonest/environment.json
      │
      ├─ Phase 2: PLAN
      │   ├─ Assemble prompt (plan.md + identity + observe.md + backlog context)
      │   ├─ Run selected agent backend that can only read
      │   ├─ Save output to .noory/evonest/plan.md
      │   └─ Check for "no improvements" → stop loop
      │
      ├─ [cautious mode: save pending.json and end the run; resume executes the plan]
      │
      ├─ Phase 3: EXECUTE
      │   ├─ Checkpoint: stash the user's uncommitted changes, copy them and the untracked files
      │   │   to `evonest/` in the Git directory, note the branch and the last commit
      │   ├─ Assemble prompt (execute.md + identity + plan.md + decisions)
      │   ├─ Run selected agent backend with full permissions
      │   ├─ Save output to .noory/evonest/execute.md
      │   └─ Agent failed or was cut short → revert → failure
      │
      ├─ Phase 4: VERIFY
      │   ├─ List the files Execute changed or created
      │   ├─ Run build command (if configured)
      │   ├─ Run test command (if configured)
      │   └─ Decision, the first that applies:
      │       ├─ Branch, last commit or stash entry changed since the checkpoint, or a merge
      │       │   started → revert → failure
      │       ├─ No changes → skip
      │       ├─ FAIL → revert → failure
      │       ├─ PASS + changes + code_output=="commit" → commit those files → success
      │       └─ PASS + changes + code_output=="pr"     → branch + PR, back to the user's branch → success
      │
      ├─ Always, also when the run is stopped: put the user's changes back
      │
      └─ Post-cycle:
          ├─ update_progress (persona stats, area touches, convergence)
          ├─ recalculate_weights (all personas + adversarials)
          ├─ prune backlog (remove old completed/stale)
          └─ save cycle history (.noory/evonest/history/cycle-NNNN.json)
```

## Key Design Decisions

### ProjectState as single access point
All `.noory/evonest/` file I/O goes through `core/state.py:ProjectState`. No other module constructs `.noory/evonest/` paths. This makes testing easy (mock the state) and prevents path bugs.

### Static/Dynamic mutation separation
Built-in mutations live in the `src/evonest/mutations/` package directory (read-only). Dynamic mutations from meta-observe go to `.noory/evonest/dynamic-{personas,adversarials}.json`. They merge at runtime via `load_personas()` / `load_adversarials()`.

### Tool/Core separation
`tools/` modules are thin wrappers that import `core/` functions. All business logic lives in `core/`. This means CLI and MCP server share the same logic.

### 3-tier config resolution
1. Engine defaults (EvonestConfig dataclass field defaults)
2. Project config (`.noory/evonest/config.json`)
3. Runtime parameters (MCP tool args / CLI flags)

Each tier overrides the previous. Supports dot-notation for nested keys (`verify.build`, `max_turns.observe`).

### Weight formula
```
weight = 1.0 + (success_rate * 0.5) - (failure_rate * 0.3) + recency_bonus
```
- `success_rate` = successes / uses
- `failure_rate` = failures / uses
- `recency_bonus` = 0.3 if used before, but not in the last 3 cycles (encourages exploration)
- A persona that has never run has weight 1.0
- Clamped to [0.2, 3.0]. The formula itself stays within 0.7 and 1.8, so the clamp is a safeguard

**Why [0.2, 3.0]?**
- Floor 0.2: prevents any persona from being permanently silenced. Even a poorly performing persona may become relevant again as the codebase evolves.
- Cap 3.0: prevents a single successful persona from monopolizing every cycle. Diversity is structurally enforced even when one persona dominates.

**Convergence threshold: why 3?**
Only successful cycles that changed files count, by top-level directory. 1–2 touches of the same directory are normal iteration. From the 3rd on, further changes there tend to bring less, so the prompt of later cycles asks to focus elsewhere. The flag stays set.

### Backlog lifecycle
```
pending → in_progress → completed
                      → pending (attempt++)
                      → stale (after 3 failed attempts)
completed/stale → pruned (after 20 cycles)
```

`core/backlog.py:update_status` implements the transitions, but no phase calls it yet: an item stays
`pending`, and is offered to the Plan phase, until you remove it with
`evonest_backlog(action="remove")`.

## Phase Summary

| Phase | Agent? | Tools | Max Turns (`standard`) | Output |
|-------|---------|-------|-----------|--------|
| Meta-Observe | Yes | Read, Glob, Grep | 10 | Dynamic mutations + auto-stimuli + advice |
| Scout | Yes | Read, Glob, Grep, WebFetch | 15 | `.noory/evonest/scout.txt` (raw output) + `.noory/evonest/scout.json` (dedup cache) + stimuli |
| Observe | Yes | Read, Glob, Grep | [computed](configuration.md#observe-depth-scaling-advanced) | `.noory/evonest/observe.md` + backlog + proposals |
| Plan | Yes | Read, Glob, Grep | 15 | `.noory/evonest/plan.md` |
| Execute | Yes | Read, Glob, Grep, Edit, Write, Bash | 25 | `.noory/evonest/execute.md` |
| Verify | No | subprocess (build/test), git | — | commit / PR / revert |

### Phase permissions

| Phases | Claude Code backend | Codex backend |
|--------|---------------------|---------------|
| Execute | `--dangerously-skip-permissions` | `--sandbox danger-full-access` |
| All others, the `identity.md` draft, documentation sync | `--tools` with the list above (`Read,Glob,Grep` for the last two), `--permission-mode dontAsk`, `--strict-mcp-config` | `--sandbox read-only` |

With these flags the Claude file tools reach the project directory only, unless the permission rules
in your own Claude Code settings allow more. Before Observe, Evonest itself runs Git and reads the test
list from the source text (`core/static_inventory.py`). It starts no command from `config.json` there,
and no helper program or download that the repository's Git configuration names.

Execute has the permissions of the account that runs Evonest, and Verify runs `verify.build` and
`verify.test` with the same permissions.
