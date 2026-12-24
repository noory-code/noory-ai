# noory-ai

Plugins for coding agents: Claude Code, Codex, and Antigravity. Each one installs on its own, so
take only the one you need.

| If you want to | Plugin | Works in | Status |
|---|---|---|---|
| Have your code reviewed from many angles, and the fixes tried and tested for you | [Evonest](#evonest--autonomous-code-evolution) | Claude Code, Codex | Active |
| Get replies from Claude Code that are plain, short, and open about what is not verified | [Plainly](#plainly--clear-response-styles) | Claude Code | Active |
| Portable `.stage/` harness for LLM-led long-running projects | [Stage](#stage--durable-execution-harness) | Claude Code, Codex, Antigravity | Active |
| Give the agent reference guides for common Flutter packages | [Flutter Cask](#flutter-cask--flutter-package-guide-skills) | Claude Code, Codex | Paused |
| Search your own documents by meaning, with no API key | [RAG](#rag--local-graphrag-plugin) | Claude Code, Codex | Paused |
| Set up a Material Design 3 theme for a Flutter app in the Pencil design tool | [Pencil M3 Flutter](#pencil-m3-flutter--flutter-material-design-3-automation) | Claude Code, Codex | Paused |

**Paused** means no new features or releases are planned. You can still install the plugin, and
existing installs keep working.

## Install

Evonest is the example here. For another plugin, use the name shown in its section below.

**Claude Code**, typed inside a session:

```text
/plugin marketplace add noory-code/noory-ai
/plugin install evonest@noory-ai
```

**Codex**, typed in a terminal; start a new Codex session afterwards:

```text
codex plugin marketplace add noory-code/noory-ai
codex plugin add evonest@noory-ai
```

**Antigravity** runs Stage only. Its command is in the [Stage section](#stage--durable-execution-harness).

## Active plugins

### [Evonest](evonest/) — Autonomous Code Evolution

Reviews your codebase through 20 specialist personas (security auditor, chaos engineer, performance
engineer, and others), one per cycle, and turns what they find into proposals or tested changes.
Personas whose changes succeed in your project are picked more often.

- **Look first:** `/evonest:analyze` only writes proposals. No code changes until you run
  one with `/evonest:improve`.
- **Or let it run:** `/evonest:evolve` goes through **Observe → Plan → Execute → Verify** and
  commits the result, or opens a pull request with `code_output: "pr"`.
- **When a change breaks something:** Evonest runs the build and test commands you configure, and
  reverts the change if they fail.

In Codex, ask in words instead of using the slash commands: "Analyze this project with Evonest."
Needs [uv](https://docs.astral.sh/uv/). Each run starts separate Claude Code or Codex sessions, which
count toward your usage there.

**Install:** Claude Code: `/plugin install evonest@noory-ai` · Codex: `codex plugin add evonest@noory-ai`

### [Plainly](plainly/) — Clear Response Styles

Changes how Claude Code writes to you, in any language: it answers directly, skips the closing
summary, explains terms you may not know, and marks what it has not verified. It is one
output style, a text file added to the system prompt while the plugin is enabled. Claude Code's own
coding instructions stay in place, and no code runs.

It also has a section of rules for Korean. Those apply only when Claude writes Korean. See the
[before and after in English](plainly/README.md#what-changes-in-english).

**Install:** Claude Code: `/plugin install plainly@noory-ai` (Claude Code only)

### [Stage](stage/) — Durable Execution Harness

Portable `.stage/` harness for LLM-led long-running projects. Stage separates artifact status, context ownership, decision gates, verification, and retrospectives.

- Global artifact time: `past` / `present` / `future`
- Local work lifecycle: `before` / `during` / `after` / `retrospective`
- Plain Markdown templates for Antigravity, Codex, Claude, Windows, Linux, and macOS

**Install:** Claude Code: `/plugin install stage@noory-ai` · Codex: `codex plugin add stage@noory-ai` · Antigravity: `agy plugin install https://github.com/noory-code/noory-ai/tree/main/stage` (or `agy plugin install ./stage` locally)

## Paused plugins

### [Flutter Cask](flutter-cask/) — Flutter Package Guide Skills

32 package guide skills for Flutter: usage patterns, best practices, and code examples that Claude
Code or Codex reads when it works with a package. They cover riverpod, go-router, freezed, hive,
admob, and 27 more, across state management, routing, Firebase, UI, and testing. Nothing else to
install.

**Install:** Claude Code: `/plugin install flutter-cask@noory-ai` · Codex: `codex plugin add flutter-cask@noory-ai`

### [RAG](rag/) — Local GraphRAG Plugin

Searches documents you put in `.noory/rag/raw/`, one index per project. It combines search by
meaning (vectors) with a graph of the people, things, and terms the documents mention (GraphRAG).

- The index and the embedding model (`intfloat/multilingual-e5-small`) stay on your machine, in
  sqlite-vec and Kuzu, with no API key. Your Claude Code or Codex session reads the documents to
  split them and pick out the terms.
- You can save questions you often ask and check how well the index answers them.

Needs [uv](https://docs.astral.sh/uv/). It downloads its Python packages and the embedding model on
first use.

**Install:** Claude Code: `/plugin install rag@noory-ai` · Codex: `codex plugin add rag@noory-ai`

### [Pencil M3 Flutter](pencil_m3_flutter/) — Flutter Material Design 3 Automation

Connects the [Pencil](https://www.pen.dev) design app with Claude Code or Codex: it creates a Material
Design 3 library for your app, generates the matching Flutter theme code from one seed color, and
adds a skill for designing screens.

- `pmf-init` creates the design guide, seed color, logo, and the project's design skill
- `pmf-change-seed-color` and `pmf-change-logo` update them later

Needs the Pencil app with its MCP server connected, and Python 3.

**Install:** Claude Code: `/plugin install pencil-m3-flutter@noory-ai` · Codex: `codex plugin add pencil-m3-flutter@noory-ai`

## No longer offered

**Distill** left this repository in July 2026 and gets no updates here. If you still have it,
uninstall it: `/plugin uninstall distill@noory-ai` in Claude Code.

## Also in this repository

[ai-instructions/](ai-instructions/) is a guidebook on writing instructions for AI. It is written in
Korean and is not a plugin.

## Development

```bash
git clone https://github.com/noory-code/noory-ai.git
```

Each package is independent: work inside its own directory. Claude Code reads
[CLAUDE.md](CLAUDE.md); Codex starts from [AGENTS.md](AGENTS.md), which points to the same rules.

## License

[MIT](LICENSE).
