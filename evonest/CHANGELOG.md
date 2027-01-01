# Changelog

All notable changes to Evonest are documented here.

<!-- Sections before 1.1.3 gained lines before `release_plugin.py --check-released` existed. -->
<!-- check-released-since: 1.1.3 -->

## Unreleased

### Changed

- Moved development rules to `AGENTS.md` (`W-00000481`). Nothing changes for users.

## 1.3.1 — 2026-12-24

### Security

- How Evonest finds and starts other programs is stricter. They must be on `PATH`.
- Settings and the data folder are checked more strictly. `model` must be a model name, and the
  documentation of `logging.output` says when a file outside the project is used.
- In a partial clone (`git clone --filter`) whose recent files are not there yet, the Observe prompt has
  no recent history.

## [1.3.0] — 2026-12-24

### Security

- Only the Execute phase runs with full permissions. In Claude Code, the agents of Observe, Plan,
  meta-observe, scout, the identity draft, and `evonest_update_docs` get file reading and search
  tools for the project directory (scout also fetches web pages), without a shell, edits, or MCP
  servers. In Codex they run in the read-only sandbox.
- `analyze`, and the phases of `evolve` before Execute, start no command from the project's config and
  import none of its code. The test list in the Observe prompt is read from the source text, and the
  prompts ask the agent to read tests, build files, and dependency manifests, not to run them.
- `README.md`, `PRIVACY.md`, and the docs say what each phase may do: Execute has full permissions and
  Verify runs the project's own commands, so use `improve` and `evolve` only on projects you trust.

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
- `improve` names the proposal that failed and is still pending, `evolve` says how many cycles changed no
  files, and commands that Evonest prints work for a project path with a space. In a terminal,
  `evolve --cautious` no longer names the MCP call that continues it next to its own question.
- `--cycles 0` or a negative number is refused instead of reporting "0/-3 cycles succeeded".
- The MCP server answers other calls while `evonest_scout`, `evonest_identity_refresh`,
  `evonest_update_docs`, `evonest_init`, or `evonest_run` waits for its agent. All of them hung.
- `evonest_run` no longer hangs on Windows. `git`, started from the MCP server, waited for the server's own
  input until its time limit, once for every command.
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

- Plugin description: it said every proposal is reviewed before it runs, which is not true of
  `evolve`. The Claude Code and Codex descriptions now say the same thing: review proposals, or let
  it run full cycles.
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
- The README starts with what Evonest does, what it needs (`uv`, Git), what it may do to your files,
  that agents run without permission prompts, where your code goes, and what a run costs. The first
  use is a list of things to say or type, up to undoing a commit and uninstalling; it used to be MCP
  calls such as `evonest_init(path=...)`, which nobody types.
- PRIVACY.md says at the top that the project files an agent reads go to your model provider, and
  what stays after `.noory/evonest/` is deleted. It opened with "operates entirely on your local
  machine".
- `/evonest:help` explains personas, the three modes, cost, and the settings to make before the first
  change. The `identity.md` template no longer says that some personas run only when Product
  Direction is filled in (they always run), and says that boundaries are not enforced.

### Fixed

- A commit message can no longer switch off your CI. Text such as `[skip ci]`, quoted in a proposal
  from an issue or a web page, ended up in the commit; such markers are now taken out.
- Half an emoji or a NUL character in a model's answer no longer ends the run with a traceback, nor
  empties the file `evonest_update_docs` was about to write.
- A cloned repository can no longer make Evonest overwrite your files. When it shipped, for example,
  `.noory/evonest/logs/current.log` as a symbolic link to a file outside the project, the next run
  replaced that file. Evonest now stops and names the link. Links you made yourself still work.
- Resuming a cautious run executes only the plan you were shown. After an `improve` in between, it
  executed that proposal again in place of the plan. A changed plan is now shown first, and a second
  resume runs it. A plan summary that is cut at 500 characters says so.
- The result says when `config.json`, a Git hook, or a Git setting changed while the agent worked.
  Those can run commands later, and stay when the change is reverted. `evonest_improve` with
  `all=True` stops when the verify commands changed; it ran the new ones with the next proposal.
- Logs and lock files are no longer committed when a project keeps `.noory/evonest/` in Git. The log
  holds error output of your tests, which can include a password. If yours are tracked already:
  `git rm -r --cached .noory/evonest/logs`.
- A project with a file named `HEAD` works. Every cycle failed there and left your uncommitted
  changes in `git stash`.
- Text the scout phase takes from a web page is quoted in the next prompt and marked as information.
  A heading in it could pass for a section of Evonest's own, such as your decisions.
- A desktop notification on Linux whose text begins with a dash is shown, not read as an option.
- `evonest init` names the build and test commands of a `config.json` that is already there, such as
  one that came with a cloned repository. Evonest runs them without asking.
- A run is refused while another one of the same project is starting. When a host sent two calls at
  once, or the second one came while the first still collected the test list, both answered
  "started", the second emptied the log of the first, and `improve` answered with lines of that log.
- `evonest improve`, `analyze`, `evolve`, `backlog`, and `personas` exit with 1 and print the reason
  on stderr when they fail. They exited with 0, so `evonest improve . && git push` pushed after a
  failure. A command that finds another run active says so without a stack trace.
- Closing Claude Code or Codex while `evonest_improve` runs no longer kills the run in the middle.
  Half of an improvement stayed in the working tree, your own uncommitted changes were left in
  `git stash`, and nothing said so. The run now finishes in the background, as `analyze` and
  `evolve` do, with the result in `.noory/evonest/logs/current.log`.
- A successful cycle no longer deletes your uncommitted changes. They were stashed before Execute and
  the stash entry was dropped after the commit. They are now put back after every cycle, staged
  changes included, and also when the run fails, crashes or is stopped. When they overlap the
  committed change they stay in the stash, and the result gives the command to restore them.
- An older `git stash` entry of yours is no longer dropped or applied. That happened in every cycle
  that started from a clean working tree.
- Your untracked files are no longer committed (or pushed, with `"code_output": "pr"`) together with
  an improvement. Only the files Execute changed are, and not what the verify commands leave behind.
- A plan that only creates new files counts as a change. It was reported as "no changes", the files
  stayed uncommitted, and `improve` archived the proposal as done.
- Files that Git ignores are never committed because a `.gitignore` changed during the run. Your own
  uncommitted line in `.gitignore` was set aside with the rest, so the `.env` it covers looked like a
  new file: a success committed it, and a failure deleted it.
- An untracked file of yours that the agent deletes is put back, and one that it edits is named in
  the result with the place of the earlier version. Both were lost.
- An agent that runs Git itself no longer gets your work committed. After `git stash pop` your
  uncommitted changes went into Evonest's commit, or were reverted with it, and after `git stash
  clear` or `drop` they were gone. Such a cycle now fails and your changes come back. The same holds
  when the agent commits or changes the branch: you are returned to yours, and told what it committed.
- Stopping a run (Ctrl+C, `kill`) while it sets your work aside or puts it back no longer leaves it in
  the stash. After a crash that nothing can catch, the next run says where your files are.
- Your changes are put back exactly. Content that a Git filter strips (notebook outputs), line
  endings, and staged content that the file itself no longer had were lost.
- Edits made while the verify commands ran are no longer wiped when your changes overlap the commit.
- A project in a subdirectory with other work staged outside it: a failed cycle left its changes there.
- A file that became a directory, or a repository the agent created, no longer ends the run halfway.
  A submodule on another commit of yours is no longer committed.
- `evolve` and `improve` do not start during an unfinished merge, rebase, cherry-pick, revert or
  bisect. A commit went into the middle of your rebase.
- An editor that holds Git's index lock for a moment no longer makes a cycle fail.
- When a failed cycle cannot be reverted, the result says so. Only the log did.
- A failed cycle also removes the files Execute created. They stayed and went into the next commit.
- `"code_output": "pr"`: a failed push or `gh pr create` left you on the new branch, and a branch
  name used before put the commit on your own branch. Each branch name is now unique, you are always
  returned to your branch, and the commit waits on its own branch when no pull request can be opened.
- A commit that Git refuses (a failing hook, no `user.name`) is a failure instead of a success, and
  the verified changes are kept in the stash.
- An Execute phase that fails or is cut short is reverted instead of verified. In `improve` the
  proposal stays pending; it was archived as done when the agent was not signed in or rate limited.
- A verify command that does not exist fails the cycle instead of ending the run with a traceback
  that left your changes in the stash. On Windows, `npm` and other `.cmd` programs are found.
- `evolve` and `improve` say at once that they need a Git repository with a commit. Without one they
  edited files that nothing could revert.
- `improve` names its commit after the proposal, not `evolve: auto-improvement (cycle 0)`, and a
  commit message with quotation marks is no longer cut at the first one.
- Proposals of the same priority are taken oldest first, as documented, not by file name.
- A resumed cautious session takes the project lock, uses the model and the decisions of the paused
  run, and appears in progress and history.
- Stimuli and decisions go back to their directory when the cycle that took them fails before using
  them.
- Two decisions or stimuli added in the same moment are both kept. On Windows, whose clock moves in
  steps, the second one overwrote the first.
- One proposal that is not UTF-8 no longer stops `improve` from choosing or running any.
- `--cycles 0` or a negative number is refused instead of reporting "0/-3 cycles succeeded".
- An `evolve` run in which no agent worked says why and fails, and one that found nothing to improve says
  that. Both ended with "0/5 cycles succeeded".
- An `analyze` run whose agent failed says so. It ended with "Analyze complete: 0 proposals".
- `evonest status` no longer says "Running: yes" after a crashed run.
- An observe answer with wrong JSON types or a code fence inside a string no longer ends the run or
  loses every improvement, ecosystem findings that reuse an id are kept, and a plan that mentions
  "no improvements" in its text no longer stops the run.
- Require `mcp` below 2. mcp 2.0 renamed the module the server imports, so an environment built
  without `uv.lock` got a server that stops at import.
- The slash commands work on the project you are in. They carried path rules for the maintainer's own
  repositories, so Claude was told to look for sibling checkouts you do not have. In a project that
  is not set up yet they now offer to do it; the answer was "Run: evonest init", a command the
  plugin does not install.
- A half-written `progress.json` no longer resets the project to cycle 0. Reads now fall back to
  `progress.json.bak`, a file that does not parse is kept as `<name>.corrupt-<timestamp>` instead
  of being overwritten, and a restarted cycle counter no longer overwrites old
  `history/cycle-NNNN.json` files.
- Two processes writing the same data file (the MCP server and a background run) no longer fail with
  `FileNotFoundError`: each write uses its own temporary file.
- Two processes changing the same file no longer undo each other. `evonest backlog add` or
  `evonest config --set` during a background run wrote back the whole file as it was read before, so
  the other side's items or settings were gone. Updates now wait for each other (`.update-lock` in
  the data folder), and saving the config keeps what changed in the file since it was read.
- A stimulus, decision, or `identity.md` that is not UTF-8 (many Windows editors save the local code page) no
  longer stops every cycle with `UnicodeDecodeError`; it is read in the system encoding, and UTF-16
  (what `echo` writes in Windows PowerShell 5) is recognized.
- One stimulus or decision that cannot be read or moved, such as a file still open in an editor on
  Windows, no longer stops the cycle and loses the ones taken before it. It waits for the next cycle.
- On Windows, a cycle no longer fails with `PermissionError` because another process, such as
  `evonest status`, reads `progress.json` at the moment it is replaced. The operation is tried again
  for about a second.
- A decision taken by a cycle that then fails is no longer lost: consumed decisions move to
  `decisions/.processed/`, as stimuli already did, instead of being deleted.
- A processed stimulus or finished proposal no longer overwrites an earlier one of the same name.
- Proposals with a title in a non-Latin script are no longer all named
  `<persona>-untitled-<time>.md`; the file name keeps the title in any language.
- A backlog item the model wrote with the wrong JSON types (`"files": null`, a list as title) no
  longer raises `TypeError` in that cycle and in every later one.
- History after cycle 9999 is shown in the right order; cycle 10000 sorted before cycle 9999, so the
  recent history stood still.
- One truncated `history/cycle-NNNN.json` no longer stops every cycle and `evonest history`.
- An area counts as touched once per cycle, as documented. One commit with three files under `src/`
  used to flag `src` as converged for good.
- `evonest backlog` lists the item ids that `remove` needs, and `remove` with an unknown id says so
  instead of answering "Removed item".
- Pruning no longer drops a completed item of the first cycle before it is 20 cycles old.
- Meta-observe and scout answers with a second code block, no code fence, a sentence before the JSON,
  or a code fence inside a string are read instead of dropped, and one with wrong JSON types no longer ends the run with a
  traceback that the next run hits again. A single `auto_stimuli` string no longer becomes one
  stimulus per letter.
- Scout no longer drops new findings as duplicates because the model reused an id. The prompt's
  example id alone reduced a whole answer to its first finding. The already-reported list now
  carries the titles, not only hashes.
- The id of a generated persona is reduced to letters, digits, `_`, and `-`. An id with spaces made
  the branch of `"code_output": "pr"` fail, which committed to the current branch instead.
- `--adversarial-id` runs a challenge that the config disables, as `--persona-id` already did, and
  the log says when a forced id does not exist.
- `evonest config . --set active_level deep` takes effect. Saving wrote every resolved value to
  `config.json`, and the written `model`, `observe_mode`, and `max_turns` then overrode the new
  level, so runs stayed on sonnet. Saving now writes only the project's own settings and the change,
  keeps keys it does not know, and copies a file with `//` comments to `config.json.bak` first.
  A file an earlier version saved is repaired by the next `active_level` change.
- `evonest init . --level deep` (or `quick`) gets that level's turn limits. The template carried the
  standard ones at the top level, where they win. In a project initialized before, delete the
  top-level `max_turns` from `config.json` to get the same.
- `//` inside a string in `config.json`, such as `"test": "curl http://localhost"`, is no longer cut
  off as a comment, and a file saved with a byte order mark loads. Both stopped every command.
- `evonest_config` with `{"verify": {"build": "make"}}` or `{"personas": {…}}` changes the named
  entries only; it used to erase `verify.test` or enable every persona that was disabled.
- `evonest config --set` rejects a value the next load would fail on (`active_level depe`), and
  `--set verify.test null` removes the command instead of running one named `null`.
- `"code_output": "PR"` is reported as an error instead of committing to the current branch, a
  boolean written as `"false"` is false, and `null` means the default instead of `AttributeError`.
- An `identity.md` draft with code blocks is kept whole. `evonest init` and `identity --refresh`
  used to reduce it to the text between two blocks.
- Built-in personas and prompts no longer assume a Python, npm, or Rust project, or a command line
  tool. The dependency check names the tools of more languages and installs none, the UX critic also
  looks at the screens of an app and at use in another language, identity drafts read `go.mod`,
  `pom.xml`, `pubspec.yaml`, and others, and the scout example is no longer about FastMCP.
- An adversarial challenge names its target as an area. The prompt said "Target directory: storage
  and persistence layer", a directory no project has.
- `evonest_init` rejects an unknown `level` instead of writing a config that no later command can
  load, and says so when an existing `config.json` keeps its own level.
- `evonest init` and the `.evonest/` migration no longer fail on a `.gitignore` that is not UTF-8,
  and a project that ignored `.evonest` without the trailing slash keeps ignoring the moved data.
- `evonest status`, `progress`, and `history` no longer print `Last run: None`, `Adversarial: None`,
  and `Change: None`.
- Two runs started at the same moment no longer both get the project lock. The lock was a check
  followed by a write, and in a test with four simultaneous starts all four ran on the same working
  tree. It is now an operating system lock, which the system also drops when a run dies: a crashed
  run whose PID went to another program used to block every later run until the lock file was
  deleted by hand, and on Windows the check itself sent Ctrl+C to the process with that PID.
- A phase with a long prompt no longer stops the run with `Argument list too long`. The prompt went
  to `claude -p` and `codex exec` as one argument, limited to 128 KiB on Linux and about 32,000
  characters on Windows; both now read it from stdin. The log no longer repeats the whole prompt.
- A phase that succeeded is no longer run again, up to three more times, because its stderr mentions
  `429`, `rate limit`, or `overloaded`. `codex exec` writes its progress there, so reading a file
  with "429" in it was enough, also for the phase that edits code. Only a failed run whose last
  lines name a rate limit is repeated.
- A phase that reaches the 10-minute limit no longer leaves the commands the agent started running
  on the project. The whole process tree is stopped, not only `claude` or `codex`.
- An agent CLI that is present but cannot start is reported as a failed phase. It raised an error
  after the working tree had been stashed. On Windows, the `.cmd` files npm installs for `claude`
  and `codex` are found.
- A notification whose text holds a quote now appears on macOS and Windows. The text was pasted into
  AppleScript or PowerShell source, so a quote broke the notification, and a commit message written
  by the model could run a command on the machine.
- The notice about remaining proposals after `evonest_improve` appears. The hook was registered for
  a tool named `evonest_improve`, and the host calls the tool
  `mcp__plugin_evonest_evonest__evonest_improve`, so the hook never ran. On Windows it now also
  finds a project whose path has non-English characters.
- `evonest_evolve` obeys `resume`. It was ignored: `resume=False`, which cancels a paused cautious
  plan, started a normal run of several cycles that edits code, and `resume=True` did the same
  instead of executing the plan you had reviewed.
- `evonest_analyze` and `evonest_evolve` report at once a project that is not initialized, an
  invalid config, an unknown `level` or `observe_mode`, and a run already in progress. They answered
  "started" and failed unseen. A mistyped path was created on disk as an initialized project, and a
  second run emptied the log of the one in progress.
- Stopping a background run by its PID also stops its agent and releases the lock. The agent went on
  editing the project by itself.
- The notification at the end of a background run shows a failed improve as failed, not with a check
  mark.
- `evonest_improve(all=True)` ends. A proposal that failed verification stays pending and was picked
  again without end, with a paid agent run each time. Every proposal is now tried once and the
  answer lists the ones still pending.
- `evonest_improve` reports a run that crashed. It answered "Improve complete.", or repeated the
  result of the run before.
- `evonest_update_docs` works. Every call failed with "Project not initialized", because it looked
  for the config one directory too deep. It also no longer answers "all files are up to date" when
  the agent failed or when the proposed content held a code block, writes only instruction files
  inside the project (a proposed path such as `../notes.md` was written outside it), and runs
  Codex in its read-only sandbox, since the default mode promises not to change anything.
- A mistyped command (`evonest anaylze .`) is an error with the list of commands. It started the MCP
  server, which waits for input without a word.
- `evonest backlog add --title …` and the other backlog actions work without a project path, as the
  help says. The action was taken for the project: "Project directory not found: …/add".
- `EVONEST_LOG_LEVEL` takes effect again; the level of the project's config always won.
- `"logging": {"output": "stdout"}` no longer writes log lines between the MCP server's answers, and
  a log file is written as UTF-8 on Windows.
- The MCP server answers other calls while `evonest_scout`, `evonest_identity_refresh`,
  `evonest_update_docs`, `evonest_init`, or `evonest_run` waits for its agent. Every call, `status`
  included, hung until the agent was done, up to 10 minutes per phase.
- Running the test suite no longer starts the installed `claude` CLI. Three tests that initialize a
  project did, at the developer's expense.
- The documents match the code. Commands that failed are corrected: `pip install evonest` and
  `uvx evonest` (Evonest is not on PyPI), `~/.claude/mcp.json` (Claude Code does not read it),
  `evonest analyze -p .`, and `evonest_init(project=…)`. The slash commands and skills now wait for
  the background run and show the plan of a cautious one, instead of reporting a result right after
  the start. Missing settings and environment variables are listed in `docs/configuration.md`, and a
  test compares tool names, parameters, flags, and mutation names in the documents with the code.
- A command stopped with Ctrl+C says where its unfinished edits and your earlier changes are, instead
  of printing a traceback, and a closed terminal stops the run in order, with the lock released.
- A phase cut off at the 10-minute limit is no longer started again, up to three more times, because
  a line of its recent progress mentions `429` or `overloaded`. Only its very last line counts.
- Background runs work in a project that has a file named like a standard Python module, such as
  `logging.py` or `platform.py`, at its root. The runner imported and ran that file in place of the
  standard module, and the run died without a word after "started".
- Two runs started at the same moment no longer both get the project lock on a file system that does
  not support system locks (some network and FUSE mounts).
- `evonest_update_docs` with a `target` writes only files of that target; it wrote any instruction
  file the model named. It reports proposed changes without usable content as an error instead of
  "all files are up to date", and a `null` action no longer ends the call with `AttributeError`.
- One proposal file that is not UTF-8 no longer stops `evonest_proposals` from listing the others, an
  unknown `action` is an error instead of a plain listing, and `evonest_scout` says why it failed
  instead of "Scout produced no output".

**767 tests passing**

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
