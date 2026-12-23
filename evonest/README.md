# Evonest

**MCP-native autonomous code evolution engine for Claude Code and Codex.**
Evonest connects to the active host's tool ecosystem and launches isolated Claude Code or Codex agent subprocesses for each evolution phase.

## Why Evonest?

Most AI coding tools give you a single perspective. Evonest rotates through 20 specialist personas — picking one per cycle, weighted by past success, so perspectives that actually improve your project run more often over time.

| | Aider / Cursor | GitHub Copilot Workspace | **Evonest** |
|--|--|--|--|
| Integration | Standalone CLI / editor | Web UI | **MCP-native — lives inside Claude Code or Codex** |
| Perspectives | Single AI | Predefined workflow | **20 rotating personas, weighted by success** |
| Context Continuity | Session-local | Isolated web session | **Uses the active host's project context + tools** |
| Safety | Manual recovery | Manual recovery | **Auto-revert on failed build/test** |
| Learning | None | None | **Adaptive weights — successful personas run more often** |
| Output | Local commits | PR (web) | **Commit or PR — your choice** |

Each cycle, Evonest picks **one specialist persona**, runs it as a fully independent agent process with no shared context from prior cycles, and lets natural selection determine which perspectives deserve more weight. Aider launches a single AI per conversation; Evonest launches a fresh process per cycle.

## Proven on Evonest itself

Evonest evolves its own codebase through the same cycle. Real findings from 164 executed proposals:

| Finding | Persona | Outcome |
|---------|---------|---------|
| `subprocess.run(shell=True)` with user config values — shell injection | security-auditor | Fixed: `shlex.split()` + `shell=False` |
| `TimeoutExpired` handler missing `process.kill()` — zombie processes | chaos-engineer | Fixed: `process.kill()` + `process.wait()` in timeout handler |
| Bare `except Exception: pass` in 19 locations — silent failures | observability-advocate | Fixed: module-level logger with `exc_info=True` throughout |
| Path slugification allows `../../../etc/passwd` traversal | security-auditor | Fixed: validate resolved path stays within the data root |

0 regressions — auto-revert caught everything.

## Install

### Claude Code Plugin

```
/plugin marketplace add noory-code/noory-ai
/plugin install evonest@noory-ai
```

Slash commands (`/evonest:analyze`, `/evonest:improve`, `/evonest:evolve`, `/evonest:identity`)
become available immediately.

### Codex Plugin

```text
codex plugin marketplace add noory-code/noory-ai
codex plugin add evonest@noory-ai
```

Invoke the installed `evonest` skill by name or through a natural-language request such as
"Analyze this project with Evonest." The Codex manifest selects `codex exec` as the isolated agent
backend automatically.

### Manual

Evonest is not on PyPI; `uvx` runs it from this repository
([uv](https://docs.astral.sh/uv/) and `git` must be installed):

```bash
claude mcp add --scope user evonest -- \
  uvx --from "git+https://github.com/noory-code/noory-ai#subdirectory=evonest" evonest
```

To write the entry by hand, use `.mcp.json` in the project (one project) or `~/.claude.json` (all
projects):

```json
{
  "mcpServers": {
    "evonest": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/noory-code/noory-ai#subdirectory=evonest",
        "evonest"
      ]
    }
  }
}
```

For a manual Codex MCP setup, use the same server command and set
`EVONEST_AGENT_BACKEND=codex`. Set `EVONEST_CODEX_MODEL` only when you want to override Codex's
configured default model.

For the `evonest` command in a terminal:

```bash
uv tool install "git+https://github.com/noory-code/noory-ai#subdirectory=evonest"
```

See [docs/mcp-tools.md](docs/mcp-tools.md) for the full MCP tool reference.

## Quick Start

```
1. evonest_init(path="/path/to/project")
   → creates .noory/evonest/ (identity.md, config.json, proposals/, history/, ...)
   → edit identity.md: mission, values, boundaries

2. evonest_analyze(project="...")
   → scans codebase, saves all improvements as proposals — no code changes
   → runs in the background; a desktop notification tells you when it is done

3. evonest_proposals(project="...")
   → review pending proposals, then:
   evonest_improve(project="...", proposal_id="<filename>")
   → execute one proposal → verify → commit/PR
```

**First time? Start with `analyze`.** No code is changed — you review proposals before anything executes.

### .noory/evonest/ layout

```
.noory/evonest/
├── identity.md        ← describe your project (edit this!)
├── config.json        ← verify commands, model, turn limits
├── progress.json      ← persona weights and area touch counts
├── backlog.json       ← tracked improvements across cycles
├── proposals/         ← pending improvement proposals
├── history/           ← cycle logs
├── stimuli/           ← injected external context
├── decisions/         ← human decisions for next cycle
├── logs/              ← current.log (latest background run), orchestrator.log
└── (generated)        ← observe.md, plan.md, execute.md, advice.json per cycle
```

## Safety

- **Your uncommitted work stays yours** — it is stashed before each change and put back afterwards,
  also when the run fails or is stopped. If it overlaps a change Evonest committed, it stays in the
  stash and the result says how to restore it. Your untracked files are never committed.
- **Verify phase** — runs `verify.build` and `verify.test` after every change
- **Auto-revert on failure** — if verification fails, changes are discarded; the log names a `git stash apply` command that brings them back until Git cleans up
- **Lock file** — prevents concurrent runs from colliding
- **Execution bounds** — every phase stops after 10 minutes; Claude also has turn limits
- **Cautious mode** — `--cautious` shows the plan and waits for approval before executing

Configure verify commands in `.noory/evonest/config.json`:

```json
{
  "verify": {
    "build": "npm run build",
    "test":  "npm test"
  }
}
```

## Cost

On the Claude backend, Evonest runs Claude subprocesses. Estimated cost per cycle with `claude-sonnet` (default):

| Phase | Max turns | Typical cost |
|-------|-----------|--------------|
| Observe (quick) | 15, or 10% of the number of `.py` files if that is more | ~$0.05–0.15 |
| Plan | 15 | ~$0.03–0.08 |
| Execute | 25 | ~$0.05–0.15 |
| **Per cycle** | | **~$0.15–0.40** |

With `max_cycles_per_run: 5` (default), one run costs roughly **$0.75–2.00**. Actual cost depends on codebase size and complexity; phases typically use 5–15 of the configured maximum turns.

Codex usage follows the model and account configured in Codex; Evonest does not estimate or alter
that pricing. Set `EVONEST_CODEX_MODEL` to opt into a specific Codex model.

**To reduce cost:**
- Use the `quick` level (`haiku`) — 5–7× cheaper
- Use `observe_mode: "quick"` — shorter observe phase
- Use `--cautious` — cancel if the plan doesn't look worth executing
- Use `analyze` mode first — read-only, lets you review before spending on execution

## Modes

| Mode | What it does |
|------|--------------|
| **analyze** | Observe codebase → save all improvements as proposals. No code changes. |
| **improve** | Execute one proposal → verify → commit/PR. |
| **evolve** | Full cycle: Observe → Plan → Execute → Verify → commit/PR. |

```bash
/evonest:analyze
/evonest:improve
/evonest:evolve

evonest analyze . [--all-personas] [--observe-mode auto|quick|deep] [--level quick|standard|deep]
evonest improve . [--proposal-id <filename>]
evonest evolve  . [--cycles N] [--cautious] [--level quick|standard|deep]
```

## How Mutations Work

Every cycle, Evonest picks a **persona** and optionally pairs it with an **adversarial challenge**.

### Personas (20 built-in)

| Group | Personas |
|-------|----------|
| **tech** (8) | performance-engineer, new-user, api-designer, architect, future-proofer, contrarian, ecosystem-scanner, domain-modeler |
| **biz** (8) | product-thinker, product-strategist, spec-reviewer, growth-hacker, monetization-analyst, ux-critic, competitor-analyst, cto-reviewer |
| **quality** (4) | security-auditor, chaos-engineer, refactoring-expert, observability-advocate |

Selection is weighted by past success. You can enable/disable any persona or group in `.noory/evonest/config.json`.

### Adversarial Challenges (8 built-in)

With 20% probability per cycle, a challenge layers on top of the persona:
`break-interfaces`, `corrupt-state`, `scale-100x`, `dependency-apocalypse`, and more.

Set `adversarial_probability: 0.0` to disable, or force one with `adversarial_id`.

### Dynamic Mutations

Evonest generates project-specific personas and adversarials via meta-observe — stored in `.noory/evonest/dynamic-personas.json` and `.noory/evonest/dynamic-adversarials.json`, each removed after 15 cycles (`dynamic_mutation_ttl_cycles`).

## Adaptive Intelligence

Persona weights update after every cycle (floor: 0.2, cap: 3.0). Successful personas run more often; underperforming ones are deprioritized but never silenced. A recency bonus brings back a persona that has not run for 3 cycles.

When successful cycles have changed the same top-level directory 3 times, it's flagged as a convergence zone — later cycles receive a warning to look elsewhere.

See [docs/architecture.md](docs/architecture.md) for weight formula and convergence details.

## identity.md

The most important file. Lives at `.noory/evonest/identity.md` — created by `evonest_init`.

Describe your project's mission, core values, current phase, quality standards, and boundaries (files Evonest must not touch). Evonest reads this at the start of every cycle — the richer it is, the better the proposals.

Run `evonest_identity_refresh` to have Claude re-draft the identity by exploring your project.

## Configuration

Settings in `.noory/evonest/config.json`. Engine defaults < project config < runtime args.

See [docs/configuration.md](docs/configuration.md) for all options.

### Team Workflow (Pull Request Mode)

Set `code_output: "pr"` to have Evonest open pull requests instead of direct commits — designed for teams where changes go through code review.
It needs a remote named `origin` and the [GitHub CLI](https://cli.github.com/) (`gh`), signed in. Nothing is committed to the branch you are on: when the push or the pull request fails, the commit stays on its own local branch, which the result names.

## Self-Evolution

Evonest evolves its own code through the same cycle. See [docs/self-evolution.md](docs/self-evolution.md).

## License

MIT
