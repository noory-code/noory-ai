# RAG

## Build & Test

Run these commands in the uv project at `rag/server/`. Tests marked `slow` download the embedding
model. See [CI](../.github/workflows/rag.yml) for the locked install and CI flags.

```bash
uv sync --extra dev
uv run pytest -m "not slow"
uv run ruff check .
uv run mypy src/rag_mcp
```

## Version Management

Do not use the generic release command. Update `rag/server/pyproject.toml`, run `uv lock` in
`rag/server/`, and set both host manifests in `rag/` to the same version. In the same release,
title the queued `## Unreleased` section in `rag/CHANGELOG.md` with that version.
