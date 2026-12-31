# AGENTS.md

This file guides Codex when working in this repository.

**The repository guide SSOT is [CLAUDE.md](CLAUDE.md) — read it and follow it in full.** It covers the package layout, commands, language rules, core principles, cross-platform rules, code conventions, and plugin release steps. Everything there applies to Codex sessions identically. Do not duplicate its content here: duplication drifts.

## Codex-specific notes

- Create worktrees and temporary repositories only at `.worktree/<job>` inside this repository (skill
  [`work-folder`](.agents/skills/work-folder/SKILL.md)).
- References to Claude inside CLAUDE.md are factual product references, not host-specific phrasing — e.g. Evonest's `core/claude_runner.py` invokes `claude -p`. Never mechanically rewrite them to Codex.
- Every plugin except `plainly/`, which is Claude Code only, ships Claude Code and Codex manifests; a release bumps every host manifest the plugin ships.
- When working under `evonest/`, also read and follow `evonest/CLAUDE.md`; Codex does not discover
  that filename automatically.
