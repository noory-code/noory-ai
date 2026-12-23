# Privacy Policy

**Evonest** is a Claude Code and Codex plugin that operates entirely on your local machine.

## Data Collection

Evonest does **not** collect, transmit, or store any data on external servers. There is no telemetry, analytics, or usage tracking.

## How Data Is Stored

All Evonest data is stored locally in the `.noory/evonest/` directory within your project
(a legacy `.evonest/` directory is migrated automatically on first access):

| File | Purpose |
|------|---------|
| `config.json` | Engine configuration (turn limits, verify commands) |
| `identity.md` | Project identity document |
| `proposals/` | Analysis proposals, pending and done |
| `progress.json`, `history/` | Cycle statistics and results |
| `backlog.json`, `stimuli/`, `decisions/` | Improvement ideas and your input for later cycles |
| `scout.json`, `environment.json`, `advice.json` | Findings and guidance from earlier cycles |
| `observe.md`, `plan.md`, `execute.md`, `meta-observe.md`, `scout.txt` | Latest agent output per phase |
| `logs/` | Run logs |
| `dynamic-personas.json` | Runtime-generated personas |
| `dynamic-adversarials.json` | Runtime-generated challenges |

You have full control: delete `.noory/evonest/` to remove all Evonest data from a project.

## Code Execution Safety

Evonest modifies code in your local repository. With `"code_output": "pr"` it also pushes a branch to
`origin` and opens a pull request with `gh`; the default only commits locally. Safety mechanisms:
- **Git stash checkpoint** before every code change
- **Auto-revert** on test/build failure
- **Lock file** prevents concurrent execution
- **A 10-minute limit** per phase, and turn limits on the Claude backend

## Third-Party Services

Evonest does not add a separate telemetry or data service. It launches `claude -p` or `codex exec`, selected by the active plugin host, so model traffic, including the project files the agent reads, follows the account and provider configuration of that installed CLI.

The scout phase asks the agent to look up public web pages about the technologies your `identity.md` names. Set `"scout_enabled": false` in `config.json` to turn it off.

## Changes to This Policy

Updates will be documented in the [CHANGELOG](./CHANGELOG.md) and reflected in the plugin version.

## Contact

For questions, open an issue at [github.com/noory-code/noory-ai](https://github.com/noory-code/noory-ai/issues).

---

*Last updated: 2026-12-23*
