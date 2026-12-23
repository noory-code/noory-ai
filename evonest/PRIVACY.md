# Privacy Policy

**Evonest** is a Claude Code and Codex plugin that runs on your machine. It has no server of its own
and sends nothing to its authors. Your code does reach the model provider of your `claude` or `codex`
CLI, as in any other session: see [Third-Party Services](#third-party-services).

## Data Collection

None. There is no telemetry, analytics, or usage tracking.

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

While a change is made, your uncommitted work is kept in `git stash`, with a copy in `evonest/` inside
the project's `.git` directory. Both are removed when it is back in place; what could not be put back
stays there, on your machine.

Delete `.noory/evonest/` to remove all Evonest data from a project. What stays is its line in
`.gitignore` and the commits it made.

## Changes to Your Code

Only `improve` and `evolve` change code. Their Execute phase starts an agent with full permissions,
and their Verify phase runs the project's own build and test commands. The agents of all other phases
can read but not change files. See [Safety](README.md#safety) for the permissions of each phase; use
`improve` and `evolve` only on projects you trust.

Evonest changes and commits code in your local repository. With `"code_output": "pr"` it also pushes
a branch to `origin` and opens a pull request with `gh`; the default only commits locally. The same
section says how a change is checked and undone.

## Third-Party Services

Evonest runs `claude -p` (in Claude Code) or `codex exec` (in Codex). The agent sends the project files
it reads to the model provider that CLI is set up with, under your account and that provider's terms.

Every 10 cycles of `evolve`, and when you ask for it, the scout phase asks the agent to look up public web pages about the technologies your `identity.md` names. Set `"scout_enabled": false` in `config.json` to turn it off.

## Changes to This Policy

Updates will be documented in the [CHANGELOG](./CHANGELOG.md) and reflected in the plugin version.

## Contact

For questions, open an issue at [github.com/noory-code/noory-ai](https://github.com/noory-code/noory-ai/issues).

---

*Last updated: 2026-12-23*
