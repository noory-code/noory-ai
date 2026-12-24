# Evonest Configuration Reference

Config lives at `.noory/evonest/config.json` in your project. All fields are optional — defaults are listed below.

The file supports **JSONC** syntax: you can add `//` line comments anywhere.

## 3-Tier Resolution

1. **Engine defaults** — Built into `EvonestConfig` dataclass
2. **Project config** — `.noory/evonest/config.json`
3. **Runtime parameters** — CLI flags (`--level`, `--cycles`, etc.) or MCP tool args

Each tier overrides the previous. Runtime parameters always win.

---

## Core Fields

### `active_level`
**Default:** `"standard"`

Analysis depth preset. Each level sets `model`, `observe_mode`, and `max_turns`.

| Level | Model | Observe mode | Use when |
|-------|-------|--------------|----------|
| `quick` | haiku | quick | Fast feedback, large codebases |
| `standard` | sonnet | auto | Everyday use (default) |
| `deep` | opus | deep | Thorough analysis, before releases |

Select at init: `evonest init .` (interactive prompt) or `evonest init . --level deep`
Override per-run: `evonest analyze . --level deep`

---

### `language`
**Default:** `"english"`

Language for generated files: proposals, identity, advice.

Examples: `"english"`, `"korean"`, `"japanese"`

---

### `code_output`
**Default:** `"commit"`

How evolved changes are delivered:
- `"commit"` — commit directly to current branch
- `"pr"` — create a new branch `evonest/…`, push it to `origin`, open a pull request with `gh`, and return to the current branch

Only the files the Execute phase changed are committed. The project must be in a Git repository with at least one commit.

---

### `verify`
**Default:** `{ "build": null, "test": null }`

Commands to run after each Execute phase. `null` = skip. Each one fails after 5 minutes.

The command is split into words and started directly, not through a shell: `&&`, pipes, `cd`, and
`$VARIABLES` have no effect. Put several steps in a script or a task runner and name that here.

`improve` and `evolve` run these commands with your account's permissions. Read them before you use
either mode in a project you did not set up. `analyze` never runs them.

```json
"verify": {
  "build": "npm run build",
  "test": "uv run pytest -q"
}
```

---

### `max_cycles_per_run`
**Default:** `5`

Maximum evolution cycles per `evonest evolve` call.

---

## Level Presets

### `levels`

Customize per-level defaults. Only the fields you specify are overridden.

```jsonc
"levels": {
  "quick":    { "model": "haiku",  "observe_mode": "quick" },
  "standard": { "model": "sonnet", "observe_mode": "auto"  },
  "deep":     { "model": "opus",   "observe_mode": "deep"  }
}
```

Each level also supports `max_turns` overrides:

```jsonc
"levels": {
  "deep": {
    "model": "opus",
    "observe_mode": "deep",
    "max_turns": { "plan": 25, "execute": 40 }
  }
}
```

---

## Scout & Adversarial

| Field | Default | Description |
|-------|---------|-------------|
| `scout_enabled` | `true` | Let an agent look up releases, changelogs, and docs of the project's dependencies on the web |
| `scout_cycle_interval` | `10` | Run scout every N cycles |
| `scout_min_relevance_score` | `6` | Min relevance score (1–10) to accept scout results |
| `adversarial_probability` | `0.2` | Probability (0.0–1.0) of adversarial challenge per cycle |

---

## Max Turns (Advanced)

Limits the agentic turns of one phase on the Claude backend. Set via top-level `max_turns` or inside level presets.
On both backends a phase also stops after 10 minutes; that limit is fixed.

```jsonc
"max_turns": {
  "observe":      25,   // Quick observe pass
  "observe_deep": 100,  // Deep observe pass
  "plan":         15,
  "execute":      25,
  "meta":         10,
  "scout":        15
}
```

> **Note:** A top-level `model`, `observe_mode`, or `max_turns` entry in `config.json` overrides the active level's preset. The `level` runtime parameter overrides both. To customize per level, set the value inside the level entry.

> **Note:** `observe` and `observe_deep` are replaced in every `analyze` and `evolve` run by the values computed under [Observe Depth Scaling](#observe-depth-scaling-advanced). Change the fields there instead.

---

## Observe Depth Scaling (Advanced)

Sets `max_turns.observe` and `max_turns.observe_deep` for each run from the number of `.py` files in the project (files Git ignores are not counted). A project without Python files gets the minimum.

| Field | Default | Description |
|-------|---------|-------------|
| `observe_turns_quick_ratio` | `0.10` | quick turns = max(min_quick, files × ratio) |
| `observe_turns_deep_ratio` | `0.50` | deep turns = max(min_deep, files × ratio) |
| `observe_turns_min_quick` | `15` | Minimum turns for quick observe |
| `observe_turns_min_deep` | `30` | Minimum turns for deep observe |
| `deep_cycle_interval` | `10` | Run deep observe every N cycles (auto mode) |

---

## Mutation Evolution (Advanced)

| Field | Default | Description |
|-------|---------|-------------|
| `max_dynamic_personas` | `5` | Max auto-generated personas |
| `max_dynamic_adversarials` | `3` | Max auto-generated adversarials |
| `dynamic_mutation_ttl_cycles` | `15` | Cycles before dynamic mutations expire |
| `meta_cycle_interval` | `5` | Run meta-observe every N cycles |

---

## Selection & Logging (Advanced)

| Field | Default | Description |
|-------|---------|-------------|
| `model` | from the level | Claude model for every phase; overrides the level preset |
| `observe_mode` | from the level | `"auto"`, `"quick"`, or `"deep"`; overrides the level preset |
| `active_groups` | `[]` | Persona groups to draw from: `"biz"`, `"tech"`, `"quality"`. Empty = all |
| `personas` | all `true` | Map of persona ID to `true`/`false`. Change it with `evonest personas` or `evonest_personas` |
| `adversarials` | all `true` | The same for adversarial challenges |
| `dry_run` | `false` | Deprecated. `true` makes `evolve` run `analyze` instead, so it changes no code |
| `logging.level` | `"INFO"` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL` |
| `logging.format` | `"text"` | `"text"` or `"json"` |
| `logging.output` | `"stderr"` | `"stderr"`, `"stdout"`, or a file path in an existing directory. The MCP server uses `"stderr"` for `"stdout"`. A file outside the project is used only while Git does not track `config.json` |

`logging` is read from the directory the `evonest` command or server is started in. Background runs
always write to `.noory/evonest/logs/current.log`.

---

## Environment Variables

| Variable | Effect |
|----------|--------|
| `EVONEST_AGENT_BACKEND` | `claude` (default) or `codex`: the CLI that runs each phase |
| `EVONEST_CODEX_MODEL` | Model for `codex exec`; without it, Codex uses its own default |
| `EVONEST_PROJECT` | Project path for CLI commands that get none |
| `EVONEST_LOG_LEVEL` | Log level for CLI commands; overrides `logging.level` |
| `EVONEST_SKIP_IDENTITY_DRAFT` | `1` = `init` writes the blank `identity.md` template and starts no agent |

---

## Viewing & Updating Config

```bash
# View current config
evonest config .

# Set a value (dot notation supported)
evonest config . --set active_level deep
evonest config . --set verify.test "uv run pytest -q"
evonest config . --set max_turns.execute 40
evonest config . --set code_output pr
```

Via MCP:
```
evonest_config(project=".", settings={"active_level": "deep", "max_cycles_per_run": 10})
```

---

## Full Example

```jsonc
{
  // Output language: "english" | "korean" | etc.
  "language": "english",
  // Delivery: "commit" | "pr"
  "code_output": "pr",
  // Analysis depth
  "active_level": "standard",
  // Verify commands (null = skip)
  "verify": {
    "build": null,
    "test": "uv run pytest -q"
  },
  // Level presets
  "levels": {
    "quick":    { "model": "haiku",  "observe_mode": "quick" },
    "standard": { "model": "sonnet", "observe_mode": "auto"  },
    "deep":     { "model": "opus",   "observe_mode": "deep"  }
  },
  "scout_enabled": true,
  "adversarial_probability": 0.2,
  "max_cycles_per_run": 3
}
```
