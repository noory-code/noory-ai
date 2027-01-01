# AGENTS.md — Stage

Guidance for work inside `stage/`. Repository-wide rules live in the root [AGENTS.md](../AGENTS.md).

## What Stage is for

**A stage the heroes can run wild on — but it has to have a purpose.**

Execution stays free; purpose stays strict. Stage never tells the executor how to work. It insists
that work hangs from a purpose and that someone independent judges whether that purpose landed.

Read [docs/PHILOSOPHY.md](docs/PHILOSOPHY.md) before changing gates, skills, or the work contract.
It owns why Stage is shaped this way — who it is for, what counts as an achievement and what is
only maintenance, and why choosing where to cut the work is the design. Changing a rule without reading
it usually means re-deciding something already decided.

Read [docs/BLUEPRINT.md](docs/BLUEPRINT.md) before changing code. It owns which layer a file belongs
to and what the code does not say about itself, such as why the shared modules live in `hooks/`. A
change that adds a code file under `hooks/`, `scripts/`, or `skills/` (tests excepted) adds that
file to the blueprint's layer table in the same change (R-00000389: W-00000381 and W-00000388 both
added files the table did not list).

## Document language

Explanation is written in Korean, contracts in English.

- Korean: `docs/PHILOSOPHY.md`, `docs/BLUEPRINT.md`, `docs/DISCUSSION.md`,
  `docs/IMPLEMENTATION_AUDIT.md` — a person reads these to understand.
- English: `docs/SCHEMA_V4.md`, `docs/SCHEMA_V5.md`, `README.md`, skills, hooks, scripts, and this
  file — hooks and agents follow these.

## Antigravity packaging

Stage also ships `.antigravity-plugin/plugin.json` and a plugin-root `hooks.json`. Install with
`agy plugin install` from a repository URL or local path. Antigravity's `marketplace.json` requires
archive `sha256` checksums and cannot use relative local paths.

## Tests

Stage carries no uv, mypy, or ruff target. It is plain stdlib and runs on any host `python3` 3.9+.
Run these commands from the repository root.

```bash
python3 -m unittest discover -s stage/hooks/tests -q
python3 -m unittest discover -s stage/scripts/tests -q
python3 stage/scripts/audit_stage.py
```

The scripts suite takes about eighty seconds; the hooks suite takes about one. Store the narrow
command on a work card and run the full suites at close — `operations/documentation.md` and the
`stage-work` skill own that rule.

## Release

Do not hand-edit the manifests. Follow [`release-plugin`](../.agents/skills/release-plugin/SKILL.md).
