# Self-Evolution — Running Evonest on Evonest

Evonest runs on itself, through the same cycle as every other project. Dogfooding is a first-class use case.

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

These protect the plugin manifests, built-in personas, and the evolution data itself from being auto-modified.

## Running analysis

```bash
# From the evonest/ package directory
uv run evonest analyze .

# Or via MCP tool
evonest_analyze(project="/path/to/evonest")

# All personas (broader coverage)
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
- **Boundaries**: double-check `identity.md` Boundaries before running evolve — the engine will respect them but verify they're complete

## Workflow

```
analyze → review proposals → improve one → verify tests pass → repeat
```

Not every proposal needs to be executed immediately. The `proposals/` queue accumulates — pick the ones that align with the current phase.
