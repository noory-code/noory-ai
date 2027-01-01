# Evonest — Development Guide

## Build & Test

Run commands from `evonest/`.

| Command | Action |
|---------|--------|
| `uv sync` | Install dependencies |
| `uv run pytest` | Run all tests |
| `uv run pytest --cov=evonest` | Tests with coverage |
| `uv run mypy src/evonest/` | Type check |
| `uv run ruff check src/ tests/` | Lint |
| `uv run ruff format src/ tests/` | Format |
| `uv run evonest` | Run MCP server (dev) |
| `uv run mcp dev src/evonest/server.py` | MCP inspector |

## Architecture

- `src/evonest/server.py` — MCP server (FastMCP, stdio transport)
- `src/evonest/cli.py` — CLI (argparse, subcommands)
- `src/evonest/tools/` — MCP tool definitions (thin wrappers over core/)
- `src/evonest/core/` — Engine logic (MCP-agnostic, all business logic here)
- `src/evonest/prompts/` — Phase prompt templates (observe, plan, execute, verify, meta)
- `src/evonest/templates/` — Init templates copied to the project's data root (`.noory/evonest/`)
- `src/evonest/mutations/` — Built-in personas and adversarial challenges (read-only at runtime)

## Key Patterns

- **ProjectState**: All file access goes through `core/state.py`. Never construct `.noory/evonest/` paths manually.
- **Updates**: Wrap every read, change, write of a data file in `with state.transaction():` (or decorate the function with `@in_transaction`), and never an agent run. Another process may be updating the same file.
- **Static/Dynamic separation**: `src/evonest/mutations/` is read-only. Dynamic mutations go to `.noory/evonest/dynamic-*.json`.
- **Config 3-tier**: Engine defaults < `.noory/evonest/config.json` < runtime parameters.
- **Tool/Core separation**: `tools/` are thin wrappers. Logic lives in `core/`.
- **User's working tree**: Only `core/worktree.py` runs Git commands that change it, and only `core/delivery.py` calls them. The user's uncommitted work must survive every way a run can end.
- **Agent runner**: All `claude -p` and `codex exec` subprocess calls go through the backwards-compatible `core/claude_runner.py` module.

## Version Management

**Single source of truth: `pyproject.toml`**

| File | Rule |
|------|------|
| `pyproject.toml` | **Only place to change the version** |
| `src/evonest/__init__.py` | Reads version dynamically via `importlib.metadata` — never hardcode |
| `.claude-plugin/plugin.json` | Must match `pyproject.toml` version — update together |
| `.codex-plugin/plugin.json` | Must match `pyproject.toml` version — update together |

Do not use the generic release command. When bumping the version, follow these steps.

1. `pyproject.toml` → update `version`
2. Both host plugin manifests → update `version` to match
3. `CHANGELOG.md` → title the queued `## Unreleased` section with that version (see format below)
4. `uv.lock` — update it and always include it in the same commit
5. Commit all five together with `chore(evonest): bump version to X.Y.Z`

CHANGELOG entry format:
```markdown
## [X.Y.Z] — YYYY-MM-DD

### Added / Fixed / Changed / Removed
- Description of what changed and why

**N tests passing**
```

Do not manually edit either host's installed plugin cache; reinstall through that host's plugin manager.

## Conventions

The [root code conventions](../AGENTS.md#code-conventions) apply.

- `dataclass` for data structures (no Pydantic)
- `pytest` for testing

## Boundaries (DO NOT modify)

- `.noory/evonest/` in target projects — user data, never auto-delete (legacy `.evonest/` migrates automatically)
- `src/evonest/mutations/` — built-in data, never modified at runtime
