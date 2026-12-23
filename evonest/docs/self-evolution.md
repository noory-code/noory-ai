# Self-Evolution — Running Evonest on Evonest

For contributors: how to run Evonest on its own code. It works as in any other project; read the
[Quick Start](../README.md#quick-start) first.

## Setup

`.noory/evonest/` is not committed, so initialize it once in your checkout, then edit
`.noory/evonest/identity.md`:

```bash
# From the evonest/ package directory, after `uv sync`
uv run evonest init .
```

Set at least these boundaries in it:
```markdown
## Boundaries (DO NOT touch)
- .noory/evonest/
- src/evonest/mutations/
- .claude/
- .claude-plugin/
- .codex-plugin/
```

They cover the plugin manifests, the built-in personas, and Evonest's own data. Boundaries are an
instruction to the agent, not a technical lock: check each commit.

## Running analysis

```bash
# From the evonest/ package directory
uv run evonest analyze .

# All personas (one agent run for each of the 20)
uv run evonest analyze . --all-personas
```

## Cautious mode (recommended for self-evolution)

Before executing any proposal on the engine itself, review the plan:

```bash
uv run evonest evolve . --cautious
# → shows plan, waits for [y/N] before executing
```

Or via MCP:
```
evonest_evolve(project="...", cautious=True)
# → wait until logs/current.log says "Paused after Plan phase", then review plan.md
evonest_evolve(project="...", resume=True)   # proceed
evonest_evolve(project="...", resume=False)  # cancel
```

## What to watch for

- **Test gate**: `uv run pytest` must pass before any commit. Set in `config.json`:
  ```json
  { "verify": { "test": "uv run pytest" } }
  ```
- **Type safety**: proposals touching `core/` should pass `uv run mypy src/evonest/`
- **Boundaries**: check that the list in `identity.md` is complete before running evolve

## Workflow

```
analyze → review proposals → improve one → verify tests pass → repeat
```

Not every proposal has to be carried out. They stay in `.noory/evonest/proposals/`; delete those you do
not want.
