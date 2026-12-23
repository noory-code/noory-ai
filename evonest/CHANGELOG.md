# Changelog

All notable changes to Evonest are documented here.

<!-- Sections before 1.1.3 gained lines before `release_plugin.py --check-released` existed. -->
<!-- check-released-since: 1.1.3 -->

## Unreleased

### Behaviour to know about

- **Exit code 1 on failure.** `improve`, `analyze`, `evolve`, `backlog`, and `personas` exit with 1 and
  print the reason on stderr. They exited with 0, so `evonest improve . && git push` pushed after a
  failure. `evolve` fails when no cycle succeeded and at least one went wrong.
- **A Git repository with a commit is required** by `improve` and `evolve`. Without one they edited files
  that nothing could revert. They also refuse to start during an unfinished merge, rebase, cherry-pick,
  revert, or bisect; a commit went into the middle of your rebase.
- **A failed Execute is reverted.** When the agent fails or is cut short, its edits are taken out, not
  verified and committed, and the files it created are removed too. In `improve` the proposal stays
  pending; it was archived as done.
- **A cycle in which the agent ran Git itself fails** (a commit, another branch, `git stash pop`). You are
  returned to your branch and your changes come back.
- **Wrong settings are refused** instead of ignored: `"code_output": "PR"` (it committed to your branch),
  an unknown level, a value of the wrong type. `"false"` in quotes is now false.
- **Unknown names are refused** before a paid run. A mistyped `--group`, persona, or adversarial id ran a
  random persona, or no challenge.
- **`"dry_run": true` in `config.json` works**: `evolve` then only analyzes. It was ignored, and the code
  was changed.
- **A closed Claude Code or Codex does not stop a started `evonest_improve`.** It finishes in the
  background, as `analyze` and `evolve` do, with the result in `.noory/evonest/logs/current.log`. It was
  killed, with half of an improvement in the working tree and your own changes in `git stash`.

### Fixed: your files and commits

- Your uncommitted changes survive a successful cycle. They were stashed before Execute, and the stash
  entry was then dropped. They are now put back after every run, exactly as they were (staged changes,
  line endings, content a Git filter strips), also when it fails, crashes, or is stopped. When they
  overlap the committed change they stay in the stash, and the result gives the command to restore them.
- Your older `git stash` entries are left alone. A cycle that started from a clean working tree dropped
  or applied the latest one.
- Untracked and ignored files of yours are never committed or pushed with an improvement, also when
  `.gitignore` changes during the run. An `.env` could be committed after a success and deleted after a
  failure. What the verify commands leave behind stays out of the commit too.
- An untracked file of yours that the agent deletes is put back. For one that it edits, the result says
  where the earlier version is. Both were lost.
- When a cycle cannot be reverted, the result says so; only the log did. After a crash that nothing can
  catch, the next run says where your files are.
- Edits you make while the verify commands run are no longer wiped when your changes overlap the commit.
- `"code_output": "pr"`: you always return to your own branch, and each branch name is new. A failed push
  left you on the new branch, and a name used before (or a generated persona id with spaces) put the
  commit on yours. When no pull request can be opened, the commit waits on its own branch.
- A commit that Git refuses (a failing hook, no `user.name`) is reported as a failure, and the verified
  changes are kept in the stash. It was reported as a success.
- A plan that only creates new files is committed. It was reported as "no changes", and `improve` archived
  the proposal as done.
- Projects in a subdirectory of a repository, submodules, a file that became a directory, and an editor
  that holds Git's index lock no longer break a cycle or its revert.

### Fixed: runs

- Two runs of one project can no longer work at the same time. In a test, four simultaneous starts all
  ran on the same working tree. A command that finds another run active says so without a stack trace. A
  crashed run no longer blocks later ones or shows as "Running: yes",
  and on Windows the check no longer sends Ctrl+C to another program.
- `evonest_evolve` obeys `resume`. `resume=False`, which cancels a paused cautious plan, started several
  cycles that edit code, and so did `resume=True`. A resumed plan uses the model and the decisions of the
  paused run, and appears in progress and history.
- `evonest_improve(all=True)` ends. A proposal that failed verification was picked again without end, with
  a paid run each time. Each proposal is now tried once, and the answer lists those still pending.
- A phase that succeeded, or was cut off after 10 minutes, is no longer run again up to three times because
  its progress mentions `429` or `overloaded`. Only a failure that names a rate limit is repeated.
- Phases that only read can no longer use Claude's `Edit`, `Write`, and `NotebookEdit` tools:
  Observe, Plan, meta-observe, scout, the identity draft, and `evonest_update_docs` (also Codex's
  read-only sandbox there). Claude keeps `Bash`, and a shell command can still write a file.
- `analyze` and `evolve` no longer run the tests of a project that does not use pytest while they gather
  context: `npm test --collect-only` runs them.
- A long prompt no longer ends the run with `Argument list too long`, and the log no longer repeats it.
- Stopping a run (Ctrl+C, `kill`, a closed terminal, the 10-minute limit) also stops the agent and every
  command it started. They went on editing the project. Ctrl+C no longer prints a traceback.
- `evonest_analyze` and `evonest_evolve` report at once a project that is not initialized, an invalid
  config, an unknown option, and a run in progress. They answered "started" and failed unseen; a mistyped
  path became an initialized project, and the log of the active run was emptied.
- Failures are shown as failures, with the reason: an `analyze` whose agent did not work ("Analyze complete:
  0 proposals"), an `evolve` without a success ("0/5 cycles succeeded"), a crashed `evonest_improve`
  ("Improve complete."), a failed `evonest_scout`, and the notification after a background run.
- Background runs work in a project with a file named like a Python module, such as `logging.py`. The run
  died without a word after "started".
- A verify command that does not exist fails the cycle instead of ending the run with a traceback. An agent
  CLI that cannot start fails the phase. On Windows, `npm`, `claude`, `codex`, and other `.cmd` programs
  are found.
- `--cycles 0` or a negative number is refused instead of reporting "0/-3 cycles succeeded".
- The MCP server answers other calls while `evonest_scout`, `evonest_identity_refresh`,
  `evonest_update_docs`, `evonest_init`, or `evonest_run` waits for its agent. All of them hung.
- Require `mcp` below 2. An environment built without `uv.lock` got a server that stops at import.

### Fixed: proposals, progress, and notes

- An interrupted write of `progress.json` no longer resets the project to cycle 0. Reads fall back to
  `progress.json.bak`, an unreadable file is kept as `<name>.corrupt-<timestamp>`, and a restarted counter
  does not overwrite old `history/` files.
- Two processes changing one file keep both changes and no longer fail with `FileNotFoundError`.
  `evonest backlog add` or `evonest config --set` during a background run undid what the run had saved, and
  on Windows `evonest status` could make a cycle fail with `PermissionError`.
- Stimuli and decisions are no longer lost: they go back when the cycle fails before using them, two added
  in the same moment are both kept, a processed one does not overwrite an earlier one of the same name,
  and used decisions move to `decisions/.processed/` instead of being deleted.
- A proposal, stimulus, decision, or `identity.md` that is not UTF-8 is read in the system encoding (or
  UTF-16, as Windows PowerShell 5 writes). One such file stopped every cycle. One that is locked by an
  editor on Windows waits for the next cycle.
- Proposals are listed and carried out in one order: by priority, then oldest first, as documented. Within
  a priority it was the file name, and one without a priority was last in the list but not in the run.
- Proposals with a title in a non-Latin script keep it in the file name. All were `<persona>-untitled-…`.
- `improve` names its commit after the proposal, not `evolve: auto-improvement (cycle 0)`, and a commit
  message with quotation marks is no longer cut at the first one.
- An agent's answer that is not quite in the expected format (a second code block, no code fence, text
  before the JSON, `null` or text where a list belongs) is read instead of dropped, and no longer ends this
  run and every later one with a traceback. A plan that mentions "no improvements" does not stop the run.
- Scout and ecosystem findings are no longer dropped because the model reused an id. The example id in the
  prompt alone reduced an answer to its first finding.
- One `auto_stimuli` text from meta-observe no longer becomes one stimulus per letter.
- An area counts as touched once per cycle, as documented. One commit with three files under `src/` flagged
  it as converged for good.
- One truncated history file no longer stops every cycle and `evonest history`, and cycle 10000 no longer
  sorts before 9999.
- `evonest backlog` shows the ids that `remove` needs, `remove` with an unknown id is an error, the actions
  work without a project path, and pruning keeps a completed item for 20 cycles.
- `evonest status`, `progress`, and `history` no longer print `None` for what is missing.

### Fixed: configuration and setup

- `evonest config . --set active_level deep` takes effect. Saving wrote the old level's `model`,
  `observe_mode`, and `max_turns` into `config.json`, where they won. It now writes only your own settings
  and the change, keeps keys it does not know, and copies a file with `//` comments to `config.json.bak`.
  The next `active_level` change repairs a file saved by an earlier version.
- `evonest init . --level deep` (or `quick`) gets that level's turn limits. In a project initialized
  before, delete the top-level `max_turns` from `config.json` to get the same.
- `//` inside a string, such as `"test": "curl http://localhost"`, is no longer cut off as a comment, and a
  file with a byte order mark loads. Both stopped every command.
- `evonest_config` with `{"verify": {"build": "make"}}` or `{"personas": {…}}` changes only what it names.
  It erased `verify.test`, or enabled every disabled persona.
- `evonest config --set` rejects a value that the next command would fail on, `--set verify.test null`
  removes the command instead of running one named `null`, and `null` in the file means the default.
- `init` says when `identity.md` is only the blank template because no agent could draft it, refuses an
  unknown `level`, and says so when an existing `config.json` keeps its own.
- An `identity.md` draft with code blocks is kept whole. It was cut to the text between two blocks.
- `init` and the move from `.evonest/` no longer fail on a `.gitignore` that is not UTF-8, and a project
  that ignored `.evonest` without the slash keeps ignoring the moved data.
- `--adversarial-id` can force a challenge that the config disables, as `--persona-id` already could.
- `EVONEST_LOG_LEVEL` works again. `"logging": {"output": "stdout"}` no longer breaks the MCP server's
  answers, and log files are UTF-8 on Windows.

### Fixed: commands, tools, and documents

- `evonest_update_docs` works: every call failed with "Project not initialized". It writes only instruction
  files of the requested `target` inside the project, and says so when the agent failed or its answer is
  unusable instead of "all files are up to date".
- The slash commands work on the project you are in, not on the maintainer's own repositories, and offer to
  set up a project that is not. They wait for a background run and show the plan of a cautious one.
- The notice about remaining proposals after `evonest_improve` appears, also for a path with
  non-English characters on Windows. Its hook never ran.
- A notification whose text holds a quote appears on macOS and Windows. The text was part of a script, so
  a commit message written by the model could run a command on your machine.
- A mistyped command (`evonest anaylze .`) is an error. It started the MCP server, which waits in silence.
  An unknown `action` of `evonest_proposals` is an error instead of a plain listing.
- Built-in personas and prompts fit any kind of project, not only a Python, npm, or Rust command line tool,
  and name the target of a challenge as an area instead of a directory no project has.
- Commands in the documents that failed are corrected: `pip install evonest` and `uvx evonest` (Evonest is
  not on PyPI), `~/.claude/mcp.json`, `evonest analyze -p .`, and `evonest_init(project=…)`. Missing
  settings and environment variables are listed in `docs/configuration.md`.

### Changed

- The README and `/evonest:help` start with what Evonest does, what it needs, what it may do to your files,
  that agents run without permission prompts, and what a run costs. The first use is a list of things to
  say or type, up to undoing a commit and uninstalling.
- PRIVACY.md says at the top that the project files an agent reads go to your model provider, and lists what
  is kept in the Git directory and what stays after `.noory/evonest/` is deleted.
- The `identity.md` template says that boundaries are not enforced, and no longer that some personas need
  the Product Direction section; they always run.
- Running the test suite no longer starts the installed `claude` CLI, at the developer's expense, and a test
  compares the names in the documents with the code.
- Start the release check at 1.1.3: the 0.3.0, 1.0.0, 1.0.4, and 1.1.2 sections gained lines
  after their release, before `release_plugin.py --check-released` existed, so the check the
  repository `CLAUDE.md` gives for a release branch failed on this plugin (`W-00000462`,
  DE-00000117).

## [1.2.1] — 2026-11-20

### Fixed

- Read child-process output as UTF-8 whatever the host locale is. On Windows in Korean (cp949),
  the engine decoded the UTF-8 output of `claude`, `codex`, `git`, and `gh` with the locale,
  which raises `UnicodeDecodeError` or garbles the text. The 12 text-mode `subprocess` calls in
  `phases.py`, `orchestrator.py`, and `process_manager.py` now pass
  `encoding="utf-8", errors="replace"`, and a test fails when a new text-mode call leaves the
  encoding out.
- `evonest init` no longer crashes when its output is piped on a locale that cannot encode
  everything it prints. On Korean Windows the depth prompt contains an em dash, and `input()`
  raised `UnicodeEncodeError` on a cp949 pipe. The CLI now replaces a character the stream
  cannot encode instead of stopping.
- Documentation sync reports relative paths with forward slashes on Windows too. The keys used
  to come back as `skills\mypkg\SKILL.md`, so the paths sent to the model differed by OS.
- The tests read and write files as UTF-8 and take a file name with `Path.name` instead of
  splitting on `/`. On Korean Windows 239 of 438 tests failed or errored before this change.
- `uv run mypy src/evonest/` passes on Windows. Two `# type: ignore[attr-defined]` comments on
  `subprocess.CREATE_NEW_PROCESS_GROUP` were reported as unused there, because the attribute
  exists on Windows. The comments were never needed: the calls sit in a
  `sys.platform == "win32"` branch, which mypy does not check on other platforms.
- Run the `evonest_improve` hook with `python` on Windows. A python.org install ships
  `python.exe` and no `python3.exe`, so the hook never started there. The command now selects
  `python` when `OS` is `Windows_NT` and `python3` everywhere else, and quotes the plugin path.

**441 tests passing**

## [1.2.0] — 2026-07-12

### Added

- Added a Codex plugin manifest with the same MCP server and skills as the Claude Code plugin.
- Added host-selected agent execution: Claude Code installations use `claude -p`; Codex
  installations use non-interactive `codex exec` with phase-appropriate read/write access.
- Codex subprocesses use `--ignore-user-config` so an Evonest phase does not recursively load user
  plugins, MCP servers, or hooks; authentication remains available through `CODEX_HOME`.
- Added Codex repository instruction and project-skill discovery to documentation synchronization.
- Added `EVONEST_SKIP_IDENTITY_DRAFT=1` for deterministic automation that must initialize without
  launching either external agent backend.

### Fixed

- Updated the post-improve hook to use `.noory/evonest/proposals` and host-neutral continuation
  guidance.
- Replaced dynamically typed `Popen` keyword dictionaries with explicit platform branches so the
  strict mypy contract remains valid on Windows and POSIX.
- Documented installation, privacy, architecture, and manual backend selection for both hosts.

## [1.1.6] — 2026-07-12

### Fixed

Second documentation-accuracy pass, following up on [1.1.5]:

- Repo-wide data-root path correction: `.evonest/` references that describe the
  *current* data location were corrected to `.noory/evonest/` (the location Evonest
  has used since `[1.1.0]`) across `README.md`, `PRIVACY.md`, `CONTRIBUTING.md`,
  `ROADMAP.md`, `docs/architecture.md`, `docs/configuration.md`,
  `docs/self-evolution.md`, `commands/*.md`, `skills/*/SKILL.md`, the root
  monorepo `CLAUDE.md` and this package's own `CLAUDE.md`, and source docstrings/
  comments in `core/paths.py`, `core/state.py`, `core/repositories.py`,
  `core/history.py`, `core/meta_observe.py`, `core/initializer.py`, `core/phases.py`,
  `tools/init.py`, `templates/identity.md`, `prompts/identity_draft.md`,
  `prompts/observe.md`/`observe_deep.md`, and stale test docstrings. Mentions of
  `.evonest/` describing the *legacy* pre-migration location (`core/data_root.py`,
  `cli.py`, migration tests, this CHANGELOG's own `[1.1.0]`/`[1.1.1]` entries) were
  left untouched — those are correct as historical/legacy references.
- `ROADMAP.md`: removed the "Analysis depth levels" item from `## Next` — it was
  already shipped. Retroactively documented under `[0.3.0]`, the release that
  introduced the `analyze`/`improve`/`evolve` tool files the `level` parameter has
  lived in ever since (confirmed via `git log -S`; the original `[0.3.0]` entry
  omitted it).

## [1.1.5] — 2026-07-12

### Fixed

Documentation accuracy pass across README, PRIVACY, CONTRIBUTING, ROADMAP, and
`docs/`:

- `PRIVACY.md`: corrected `proposals.json` to `proposals/` (proposals are
  stored as a directory of files, not a single JSON file); dropped the
  hardcoded `Evonest v1.0.3` footer version, which had drifted from the
  actual release.
- `docs/mcp-tools.md`: regenerated to document all 18 registered MCP tools
  (previously covered 11) — added `evonest_analyze`, `evonest_evolve`,
  `evonest_improve`, `evonest_proposals`, `evonest_personas`,
  `evonest_update_docs`, and `evonest_identity_refresh` — and marked
  `evonest_run` as deprecated in favor of `evonest_evolve`, matching its own
  docstring. Linked from `README.md`, where it was previously unreferenced.
- `ROADMAP.md`: renamed the unshipped "Persona Community" entry from
  `v0.4.0` to `v1.2.0` — `v0.4.0` was already used by a shipped, unrelated
  release (stream-json logging, see the `[0.4.0]` entry below).
- `docs/configuration.md`: removed the "Persona Community (v0.4.0+)" section
  documenting the unshipped `evonest_import` tool, which does not exist in
  `src/evonest/tools/`; the roadmap item remains in `ROADMAP.md` only.
- `docs/architecture.md`: regenerated the `core/` module map to include
  `data_root.py`, `paths.py`, `repositories.py`, `improve.py`,
  `process_manager.py`, `doc_updater.py`, and `notify.py`, and the `tools/`
  map to include `personas.py` and `update_docs.py`; corrected the
  `templates/` tree — `scout.json` (and the dynamic-mutation/advice/
  environment files) are generated directly by `initializer.py`, not copied
  from a template file.
- `CONTRIBUTING.md`: removed the hardcoded "411 tests currently passing"
  count, which had drifted from the suite size recorded in later CHANGELOG
  entries; points to this CHANGELOG's latest entry instead.

**434 tests passing**

## [1.1.4] — 2026-07-11

### Fixed

- Updated built-in Distill target routing after Novel AI became a separate
  sibling repository. Evonest now uses `../novel-ai/plugins/distill/` only
  when that checkout exists and otherwise asks for an explicit path.

## [1.1.3] — 2026-07-10

### Fixed

- Updated the built-in Distill target routing from the removed top-level
  `distill/` path to the `novel-ai/distill/` submodule path.

## [1.1.2] — 2026-06-15

### Added

- **R8 independence build guard** (`tests/test_r8_independence.py`). AST-checks
  every `src/evonest/` module for imports of the Novel app (viewer / Tauri shell)
  or any sibling plugin, and bans `src-tauri` path literals. Mirrors
  `plot/tests/test_r8_independence.py` — the MIT-plugin / proprietary-app
  licence boundary is defended by this structural guard, not by file layout
  (noory-ai overhaul R8 / Track 2.2).

**3 tests passing** (guard); full suite green.

## [1.1.1] — 2026-06-10

### Fixed

- **Migration now carries the gitignore intent.** Moving `.evonest/` →
  `.noory/evonest/` left a project's existing `.evonest/` ignore entry
  pointing at nothing, so the next blanket `git add` silently tracked
  runtime data (this exact accident hit evonest's own dogfooded data —
  ~190 files briefly pushed, verified free of secrets, now untracked).
  `evonest_data_root()` appends the scoped `.noory/evonest/` entry when the
  legacy entry exists; projects that never ignored their data are left
  alone. Evonest's own dogfood data is untracked again and the repo
  `.gitignore` carries the new entry.

**439 tests passing** (two CLI subprocess tests can time out under
full-suite load; they pass in isolation — pre-existing contention flake)

## [1.1.0] — 2026-06-10

### Changed

- **Data root moves to `<project>/.noory/evonest/`** (noory-ai overhaul R9).
  New `core/data_root.py` is the single location resolver: lazy migration of
  a legacy `.evonest/` (one move; if both exist the new root wins and legacy
  is preserved), side-effect-free read path, and `has_data_root()` for the
  CLI walk-up (which now finds both layouts). `init` writes a SCOPED
  gitignore entry `.noory/evonest/` — never a blanket `.noory/`, which would
  silently untrack sibling plugins' source-of-truth data (e.g. plot
  canvases). All path construction (state, initializer, tools, runner)
  resolves through the new module; user-facing doc strings updated.
- Tests: `tests/test_noory_migration.py` (7 cases) + suite-wide path updates.
  Pre-existing intermittent flake + 4 pre-existing mypy errors (Popen
  overload ignores in evolve/analyze) are unchanged — verified identical on
  the unmodified tree.

**436 tests passing**

## [1.0.6] — 2026-03-20

### Fixed
- Add missing `metadata` block to `evonest` skill (version, category, triggers, uses)

---

## [1.0.5] — 2026-03-20

### Added
- `user-invocable: true` frontmatter to all skills for explicit /command invocation

---

## [1.0.4] — 2026-03-18

### Fixed
- Add missing YAML frontmatter (`name`, `description`) to `skills/evonest/SKILL.md`
- Delete empty stale shadow directories: `.claude-plugin/commands/` and `.claude-plugin/skills/evonest/`
- Sync `pyproject.toml` version to `1.0.4` (was out of sync with `plugin.json`)
- Correct `hooks/hooks.json` description: hook notifies of remaining proposals, does not auto-chain

---

## [1.0.2] — 2026-03-17

### Fixed
- Broken `docs/identity.md` link in README — replaced with `evonest_identity_refresh` tool reference
- Missing `evonest_identity_refresh` in help skill "Available MCP Tools" table
- Wrong filename `dynamic-adversarial.json` → `dynamic-adversarials.json` in PRIVACY.md
- Outdated version in PRIVACY.md (v1.0.0 → v1.0.2)

**422 tests passing**

---

## [1.0.1] — 2026-03-17

### Fixed
- **Skill documentation**: added missing `evonest_identity_refresh` tool to Available MCP Tools table
- **CHANGELOG**: added test count to v1.0.0 entry

**422 tests passing**

---

## [1.0.0] — 2026-03-17

### Changed (BREAKING)
- **Version 1.0.0 release**: Evonest graduates from alpha to stable release
- **Reframed messaging**: "AI-assisted code evolution" — emphasizes safety-first design
  (review before execute, auto-revert on failure)
- **Plugin description**: Updated for marketplace submission with safety guarantees

### Added
- **PRIVACY.md**: Privacy policy documenting local-only operation, no telemetry

### Fixed
- **All Korean text translated to English**: skills, ROADMAP, Python docstrings
- **Korean trigger phrases removed** from help skill (English triggers sufficient)

**422 tests passing**

---

## [0.17.2] — 2026-03-07

### Improved
- `claude_runner.py`: preserve partial output on max turns, add `truncated_reason: max_turns` metadata
- `process_manager.py`: add unique retry IDs and retry chain logging for rate limit backoff
- `phases.py`: fix ruff E501 line length violations
- `_runner.py`, `cli.py`: add configurable logging level, format, and handler settings
- `__init__.py`, `config.py`: improve error message actionability in stderr output
- Added diagnostic info (stack trace, command, project path, config) to global exception handler
- New tests: `test_claude_runner.py`, `test_orchestrator.py`, `test_phases.py` covering error message quality

**421 tests passing**

---

## [0.17.1] — 2026-03-07

### Fixed
- `PostToolUse` hook now fires only for `evonest_improve` calls instead of every tool use,
  preventing excessive process spawning visible in Activity Monitor

**411 tests passing**

---

## [0.16.0] — 2026-03-01

### Added
- `evonest_update_docs(project, target, dry_run=True)` — sync Claude Code files
  (skills, commands, agents, rules, CLAUDE.md) with current MCP tool definitions
- `dry_run=True` (default): returns JSON diff for review without writing files
- `dry_run=False`: applies changes to disk directly
- `target` parameter: filter to `"all"` / `"skills"` / `"commands"` / `"agents"` / `"rules"` / `"claude_md"`

### Tests
- 17 new tests in `test_update_docs.py` covering `_collect_targets`, `_parse_llm_output`,
  `apply_doc_changes`, `format_changes_summary`

**411 tests passing**

---

## [0.15.0] — 2026-02-27

### Added
- `evonest_improve` now blocks synchronously until the improve cycle completes — PostToolUse hooks fire at the correct time, enabling auto-chaining
- `all` parameter on `evonest_improve`: process all pending proposals sequentially until the queue is empty

### Fixed
- `improve`: shell injection risk in subprocess calls — input paths are now validated before execution (`phases.py`, `process_manager.py`)
- `improve`: git operation failures now raise explicitly instead of silently succeeding (`orchestrator.py`)
- JSON/file I/O errors in `repositories.py` and `state.py` now raise instead of returning stale data
- Rate-limit backoff in `claude_runner.py` uses proper exponential delay; zombie subprocess cleanup added to `process_manager.py`
- Subprocess zombie processes in `phases.py` cleaned up via `proc.wait()` after timeout

### Tests
- 40 new tests across `test_backlog.py`, `test_config.py`, `test_server.py`, `test_meta_observe.py`, `test_phases.py`, `test_scout.py`, `test_repositories.py`

**394 tests passing**

---

## [0.14.0] — 2026-02-24

### Fixed
- `improve`: proposals that produce no file changes are now archived to `done/` regardless of test results — prevents design-only proposals from blocking the queue indefinitely
- `improve`: proposal footer changed from "design-level proposal / no code was changed" to neutral text — prevents Execute phase from misinterpreting all proposals as non-actionable
- Plugin hooks path fixed: `post-improve.sh` used `CLAUDE_PROJECT_DIR` prefix on an already-absolute path, causing auto-chain to never fire
- `hooks.json` schema corrected: removed `matcher` field (invalid), switched to `CLAUDE_PLUGIN_ROOT`
- `__version__` now reads from `importlib.metadata` (SSOT: `pyproject.toml`) instead of hardcoded string
- `test_version` made dynamic — no longer breaks on every version bump

**354 tests passing**

---

## [0.13.0] — 2026-02-23

### Added
- **PostToolUse hook** — `hooks/post-improve.sh` auto-notifies Claude when pending proposals remain after improve completes, enabling easy chaining

### Fixed
- Plugin structure: persona command moved from `commands/` to `skills/` (files in wrong directory caused plugin load failure)
- Plugin structure: `commands/` now correctly uses directory path instead of single-file path

---

## [0.12.0] — 2026-02-23

### Fixed
- Commit messages from auto-improve/evolve now written in English (was Korean due to language config bleed)
- `evonestlock` cleanup on force kill: lock file now removed even when process is SIGKILL'd

### Improved
- 5 autonomous evolve cycles applied (personas.py type hints, JSON handling, backlog improvements)

---

## [0.11.0] — 2026-02-23

### Fixed
- `improve`: skipped proposals (Execute succeeded, no files changed) are now properly archived to `done/` instead of staying in the queue
- `improve`: proposal title logged on selection for easier tracking

### Improved
- `personas.py`: generic `dict` type parameters added (mypy strict compliance, auto-fixed by improve)

---

## [0.10.0] — 2026-02-23

### Fixed
- Ruff lint errors resolved: 17 E501/I001 violations across `cli.py`, `claude_runner.py`, `config.py`, `phases.py`, `server.py`

---

## [0.9.0] — 2026-02-23

### Fixed
- Commands now reject monorepo root as project path — must point to a package directory (`evonest/` or `distill/`)
- `--dangerously-skip-permissions` flag added to all `claude -p` subprocess calls (required for non-interactive execution)

### Improved
- Proposal descriptions wrapped at 80 chars for readability

---

## [0.8.0] — 2026-02-23

### Fixed
- `claude_runner`: reverted to `subprocess.run` — `Popen` with `stdout.read()` caused deadlocks when stderr buffer filled
- `claude_runner`: intermediate Popen + stderr streaming attempts also reverted (unstable across environments)

---

## [0.7.0] — 2026-02-23

### Added
- `claude_runner`: stream-json output format with per-turn logging — each assistant turn now logged as it arrives

---

## [0.6.0] — 2026-02-23

### Fixed
- `observe_turns_min` defaults lowered: quick 50→15, deep 100→30 — previous values caused timeouts in normal runs

---

## [0.5.0] — 2026-02-22

### Same as 0.4.0 tag (intermediate bump, no additional changes)

---

## [0.4.0] — 2026-02-22

### Added
- `claude_runner`: stream-json per-turn logging foundation

### Fixed
- `observe_turns_min` defaults aligned with actual LLM behavior

---

## [0.3.0] — 2026-02-22

### Mode Redesign
- **`evonest analyze`** — Observe-only pass that saves ALL improvements as proposals (no code changes)
- **`evonest improve`** — Execute a single proposal → Verify → commit/PR
- **`evonest evolve`** — Full autonomous cycle: Observe → Plan → Execute → Verify → commit/PR
- `--dry-run` deprecated (redirects to `analyze`)
- `--cautious` flag: pause after Plan phase for human review before executing
- **Analysis depth levels** — `active_level` config (`quick` / `standard` / `deep`, each setting
  `model` + `observe_mode` + `max_turns`), selectable at `evonest init` and overridable per-run
  with `--level` on `analyze`/`evolve`. Missed from this entry when it was first written; added
  retroactively — the `level` parameter has been present on `init`/`analyze`/`evolve` since these
  tool files were introduced in this same release.

### Observe Efficiency
- `_gather_static_context()`: git log, file tree, test inventory collected once and shared across all personas — eliminates redundant LLM tool calls

### Claude Code Plugin
- `.claude-plugin/plugin.json` manifest with inline `mcpServers`
- Slash commands: `/evonest:analyze`, `/evonest:improve`, `/evonest:evolve`, `/evonest:identity`
- Auto-trigger skill for Claude agent integration

### Monorepo Migration
- Moved to `noory-ai/` monorepo alongside `distill` package
- Replaced `Path(__file__)` resource loading with `importlib.resources` in `mutations.py`, `phases.py`, `meta_observe.py`, `scout.py` — fixes plugin cache directory compatibility
- Added `--` pathspec to all `git ls-files` calls for monorepo file isolation
- Scoped git helper functions (`stash`, `add`, `commit`, `revert`) to project directory via `cwd` + `.` pathspec

### New MCP Tools
- `evonest_analyze` — Run analyze mode via MCP
- `evonest_improve` — Run improve mode via MCP

**329 tests passing**

---

## [0.2.0] — 2026-02-19

### Added
- **Biz-logic proposals** — Three new built-in personas (Domain Modeler, Product Strategist, Spec Reviewer) generate `category: "proposal"` improvements that are saved to `.evonest/proposals/` instead of modifying code. Business logic evolution stays under human review.
- **PR mode** — `code_output: "pr"` config option creates a branch and opens a pull request via `gh pr create` instead of committing directly. Recommended for self-evolution targets.
- **Scout phase** — External search-based mutation generation. Every `scout_cycle_interval` cycles, Scout extracts keywords from `identity.md`, searches externally, scores findings 1–10 against project alignment, and injects qualifying findings (≥ `scout_min_relevance_score`) as stimuli. Results cached in `.evonest/scout.json`.
- **`evonest_scout` MCP tool** — On-demand Scout execution without waiting for the cycle interval.
- **`--no-scout` CLI flag** — Skip Scout phase for a run.

### Configuration
New fields in `.evonest/config.json`:
- `code_output` (default: `"commit"`) — `"commit"` or `"pr"`
- `scout_enabled` (default: `true`)
- `scout_cycle_interval` (default: `10`)
- `scout_min_relevance_score` (default: `6`)
- `max_turns.scout` (default: `15`)

---

## [0.1.0] — 2026-02-17

### Initial release
- **Autonomous evolution engine** — Observe → Plan → Execute → Verify cycle loop
- **12 built-in personas** — Code quality, testing, performance, security, and more
- **3 adversarial challenges** — Break interfaces, performance regression, security scanner
- **Meta-observe phase** — Analyzes evolution performance, generates project-specific dynamic personas
- **MCP server** (FastMCP, stdio transport) with 10 tools: `evonest_init`, `evonest_run`, `evonest_status`, `evonest_history`, `evonest_config`, `evonest_identity`, `evonest_progress`, `evonest_backlog`, `evonest_stimuli`, `evonest_decide`
- **CLI** — `evonest init`, `evonest run`, `evonest status`, `evonest history`, `evonest progress`, `evonest config`, `evonest identity`, `evonest backlog`
- **3-tier config resolution** — Engine defaults < `.evonest/config.json` < runtime args
- **Weighted mutation selection** — Per-persona success rate tracking
- **Convergence detection** — Areas touched 3+ times flagged as converged
- **Stimulus system** — Inject external context to guide the next cycle
- **Decision drop** — Leave human decisions for the execute phase to consume
- **Git integration** — Stash checkpoint before execute, commit on success, revert on failure
- **223 tests** — Full coverage of core engine, phases, config, state, and all MCP tools
