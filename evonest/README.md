# Evonest

**A code reviewer that can also make the change, for Claude Code and Codex.**
Evonest starts an agent that reads your project from one specialist's point of view, such as a
security auditor, an API designer, or a first-time user, and writes down what it would improve. You
read those proposals and pick one. Evonest makes the change, runs your build and tests, and commits
it, or reverts it if they fail.

It calls each point of view a **persona**; there are 20.

| Mode | What it does |
|------|--------------|
| **analyze** | One persona reads the code and saves its ideas as proposals. |
| **improve** | Carries out one proposal, checks it, and commits. |
| **evolve** | Does all of it without asking you: find, plan, change, check, commit. Repeats 5 times (**cycles**) by default. |

## Before You Install

- **You need** [uv](https://docs.astral.sh/uv/), `git`, a signed-in `claude` or `codex` CLI, and a
  project in Git with at least one commit.
- **Your files:** `improve` and `evolve` edit files and commit to your current branch. They never
  push, unless you turn on [pull requests](#pull-requests). Commit your own work first.
- **No permission prompts:** in `improve` and `evolve` the agent that changes the code has full
  permissions: it can run any command and read or write any file your account can, without asking
  you. After it, Evonest runs the build and test commands in the project's `config.json`. Use these
  two modes only on projects you trust and would let an agent work on alone.
- **`analyze` only reads:** its agent can read and search files but not change them, and Evonest runs
  none of the project's commands. In Claude Code it has no shell; in Codex a read-only sandbox applies.
  See [Safety](#safety).
- **Your code** goes to the model provider of that CLI, as in any other session, and nowhere else.
  See [PRIVACY.md](PRIVACY.md).
- **Cost:** every step is a separate agent run on that CLI's account, an estimated $0.05–0.15 for
  one `analyze`. See [Cost](#cost).

## Install

### Claude Code Plugin

```
/plugin marketplace add noory-code/noory-ai
/plugin install evonest@noory-ai
```

This adds `/evonest:analyze`, `/evonest:improve`, `/evonest:evolve`, `/evonest:identity`, and
`/evonest:help`. If they do not appear, run `/reload-plugins`.

### Codex Plugin

```text
codex plugin marketplace add noory-code/noory-ai
codex plugin add evonest@noory-ai
```

There are no slash commands in Codex: ask in words, for example "Analyze this project with Evonest."
The agents then run through `codex exec`.

### Manual

Evonest is not on PyPI; `uvx` runs it from this repository:

```bash
claude mcp add --scope user evonest -- \
  uvx --from "git+https://github.com/noory-code/noory-ai#subdirectory=evonest" evonest
```

For a manual Codex MCP setup, use the same server command and set
`EVONEST_AGENT_BACKEND=codex`. Set `EVONEST_CODEX_MODEL` only when you want to override Codex's
configured default model.

For the `evonest` command in a terminal:

```bash
uv tool install "git+https://github.com/noory-code/noory-ai#subdirectory=evonest"
```

## Quick Start

Open Claude Code or Codex in your project.

1. **Set up.** Say *"Initialize Evonest in this project."* It creates `.noory/evonest/`, adds that
   folder to `.gitignore`, and has an agent draft `identity.md`, a description of your project.
2. **Check two files** in `.noory/evonest/`, then commit the `.gitignore` change:
   - `identity.md`: correct the draft, and list what must not be touched under Boundaries.
   - `config.json`: set your build and test commands ([example](#safety)). **Without them nothing is
     checked, so every change is committed.**
3. **Analyze.** Run `/evonest:analyze`. It works in the background for a few minutes and shows a
   desktop notification at the end. No code is changed.
4. **Read the proposals.** Say *"Show me the Evonest proposals."* Each one is a Markdown file in
   `.noory/evonest/proposals/`; delete those you do not want.
5. **Improve.** Run `/evonest:improve <file name>`. Without a name, it takes the one with the highest
   priority.
6. **Look at the commit** with `git show`. To undo it: `git revert HEAD`.

The same in a terminal, with the [`evonest` command](#manual):

```bash
evonest init .
evonest analyze .
ls .noory/evonest/proposals
evonest improve . --proposal-id <filename>
```

A command that fails prints the reason on stderr and exits with 1, so `evonest improve . && git push`
does not push after a failure. `evolve` fails when no cycle succeeded and at least one went wrong.

### Uninstall

Run `/plugin uninstall evonest@noory-ai` in Claude Code, or remove it with `codex plugin` in Codex.
After a manual install: `claude mcp remove --scope user evonest` and `uv tool uninstall evonest`. Then
delete `.noory/evonest/` and its line in `.gitignore` from each project. Commits stay.

## Safety

- **Your uncommitted work stays yours** — it is stashed before each change and put back afterwards,
  also when the run fails or is stopped. If it overlaps a change Evonest committed, it stays in the
  stash and the result says how to restore it. Your untracked files are never committed. If the agent
  deletes one, it is put back; if it edits one, the result says where the earlier version is.
- **What is not protected** — do not edit the project while `improve` or `evolve` runs: what you save
  then counts as Evonest's change, and is committed or taken out with it. The agent can also change
  files that Git ignores (such as `.env`), and untracked files over 10 MB, and there is no copy of those.
- **Code and text of strangers** — what the agent reads (issues, dependencies, web pages) can steer it,
  and in Execute it runs with your user account and your environment variables, tokens included. In a
  repository you did not write, read `.noory/evonest/config.json` first if it has one: `improve` and
  `evolve` run the `verify` commands in it, as written and with your account's permissions.
- **Git stays yours** — nothing is committed when the agent ran Git commands itself (a commit, another
  branch, `git stash pop`), and neither `improve` nor `evolve` starts during an unfinished merge or rebase.
  An agent that runs `git stash apply` is not noticed: your changes would then be in the commit.
- **Only Execute can change files** — in Claude Code the agents of the other phases, the `identity.md`
  draft, and documentation sync can only read and search files, without a shell or your MCP servers.
  They read inside the project, and outside it only what your own Claude Code settings allow without
  asking. The scout can also read web pages. In Codex they run in the
  read-only sandbox, where the agent may still start commands that cannot write files.
- **Execute has full permissions** — Claude runs with `--dangerously-skip-permissions`, Codex without
  a sandbox.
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

Each phase is one agent run. Estimated cost per cycle on the Claude backend with `sonnet` (default):

| Phase | Max turns | Typical cost |
|-------|-----------|--------------|
| Observe (quick) | 15, or 10% of the number of `.py` files if that is more | ~$0.05–0.15 |
| Plan | 15 | ~$0.03–0.08 |
| Execute | 25 | ~$0.05–0.15 |
| **Per cycle** | | **~$0.15–0.40** |

- `analyze` is one Observe phase, and `improve` is one Execute phase.
- `evolve` runs 5 cycles (`max_cycles_per_run`), roughly **$0.75–2.00**, plus a review run
  every 5 cycles and a web lookup every 10.
- `--all-personas` runs all 20 personas, so 20 times the cost of one.

Actual cost depends on codebase size and complexity; phases typically use 5–15 of the configured
maximum turns. Codex runs follow the model and account configured in Codex; Evonest does not estimate
them.

**To reduce cost:**
- Use the `quick` level (`haiku`) — 5–7× cheaper
- Use `observe_mode: "quick"` — shorter observe phase
- Use `evolve --cautious` — cancel if the plan doesn't look worth executing

## Commands

The slash commands take the same options as the `evonest` command in a terminal, except `--level`:

```bash
evonest analyze . [--all-personas] [--observe-mode auto|quick|deep] [--level quick|standard|deep]
evonest improve . [--proposal-id <filename>]
evonest evolve  . [--cycles N] [--cautious] [--level quick|standard|deep]
```

`/evonest:improve --all` carries out every pending proposal. For status, history, notes for the next
cycle, and the rest, ask in words: the agent has a tool for each ([list](docs/mcp-tools.md)).

## How a Cycle Works

A cycle has four phases: **Observe** (a persona reads the code), **Plan** (pick one improvement),
**Execute** (change the code), and **Verify** (run your build and tests). Each of the first three is a
fresh agent. It sees your `identity.md`, recent results, and the phase before it, not your chat.

### Personas (20 built-in)

| Group | Personas |
|-------|----------|
| **tech** (8) | performance-engineer, new-user, api-designer, architect, future-proofer, contrarian, ecosystem-scanner, domain-modeler |
| **biz** (8) | product-thinker, product-strategist, spec-reviewer, growth-hacker, monetization-analyst, ux-critic, competitor-analyst, cto-reviewer |
| **quality** (4) | security-auditor, chaos-engineer, refactoring-expert, observability-advocate |

Each cycle picks one at random, weighted by past success: a persona whose changes pass comes up more
often, and one that has not run for 3 cycles gets a bonus. Turn personas on or off in `config.json`.

### Adversarial Challenges (8 built-in)

One cycle in five also gets a challenge, a what-if to test the code against:
`break-interfaces`, `corrupt-state`, `scale-100x`, `dependency-apocalypse`, and more.
Set `adversarial_probability` to `0.0` to turn them off.

### Adapting to your project

`evolve` also adjusts itself as it runs:

- Every 5 cycles an agent reviews the results so far (**meta-observe**) and can add personas and
  challenges made for your project. Each is dropped after 15 cycles.
- Every 10 cycles an agent looks on the web for news about the technologies you use (**scout**). Set
  `scout_enabled` to `false` to turn it off.
- After 3 successful cycles in the same top-level directory, later cycles are told to look elsewhere.

See [docs/architecture.md](docs/architecture.md) for the details.

## identity.md

The file that shapes the results most. It holds your project's mission, values, current phase, quality
standards, and boundaries, and every cycle reads it. Boundaries are an instruction to the agent, not a
technical lock, so check the commit.

`/evonest:identity` drafts it again from the current state of the project and asks before replacing it.

## Configuration

Settings are in `.noory/evonest/config.json`; command-line options win over them. See
[docs/configuration.md](docs/configuration.md) for all of them.

### Pull requests

Set `"code_output": "pr"` to push each change to a new branch and open a pull request instead of
committing to the current branch. This needs the [GitHub CLI](https://cli.github.com/) (`gh`), signed
in, and a remote named `origin`.

Nothing is committed to the branch you are on. When the push or the pull request fails, the commit
stays on its own local branch, which the result names.

### Files in .noory/evonest/

```
.noory/evonest/
├── identity.md        ← your project's description (edit this)
├── config.json        ← build and test commands, model, limits
├── proposals/         ← improvements waiting for you
├── logs/              ← current.log is the latest background run
├── history/           ← one file per cycle
├── progress.json      ← persona weights and results
├── backlog.json       ← ideas evolve found but has not used
├── stimuli/           ← notes for the next cycle, from you or the web lookup
├── decisions/         ← your decisions the next cycle must follow
└── (generated)        ← the last output of each phase, and caches
```

## Proven on Evonest itself

Evonest evolves its own codebase through the same cycle. Real findings from 164 executed proposals:

| Finding | Persona | Outcome |
|---------|---------|---------|
| `subprocess.run(shell=True)` with user config values — shell injection | security-auditor | Fixed: `shlex.split()` + `shell=False` |
| `TimeoutExpired` handler missing `process.kill()` — zombie processes | chaos-engineer | Fixed: `process.kill()` + `process.wait()` in timeout handler |
| Bare `except Exception: pass` in 19 locations — silent failures | observability-advocate | Fixed: module-level logger with `exc_info=True` throughout |
| Path slugification allows `../../../etc/passwd` traversal | security-auditor | Fixed: validate resolved path stays within the data root |

0 regressions — auto-revert caught everything.

## How It Compares

| | Aider / Cursor | GitHub Copilot Workspace | **Evonest** |
|--|--|--|--|
| Integration | Standalone CLI / editor | Web UI | **MCP-native — lives inside Claude Code or Codex** |
| Perspectives | Single AI | Predefined workflow | **20 rotating personas, weighted by success** |
| Context Continuity | Session-local | Isolated web session | **A fresh agent per phase, given your project description and recent results** |
| Safety | Manual recovery | Manual recovery | **Auto-revert when your build or test command fails** |
| Learning | None | None | **Adaptive weights — successful personas run more often** |
| Output | Local commits | PR (web) | **Commit or PR — your choice** |

## Self-Evolution

Evonest evolves its own code through the same cycle. See [docs/self-evolution.md](docs/self-evolution.md).

## License

MIT
