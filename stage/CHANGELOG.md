# Changelog

<!-- Sections before 0.67.0 gained lines before `release_plugin.py --check-released` existed. -->
<!-- check-released-since: 0.67.0 -->

## Unreleased

- **Commit tests start no background Git maintenance** (`W-00000484`). The commit table copies a
  repository right after committing to it, and `git maintenance` could still be changing `.git`.
  This prevents that race; it was not seen failing here. Test change only.

## 0.74.0 — 2027-01-02

- **Inline code is no longer refused** (`W-00000482`). A shell command that ran `python -c`,
  `node -e`, `bash -c`, or an interpreter heredoc and mentioned `.stage` was denied, and most
  refusals hit read-only code. The gate is removed. Writes that the command itself shows
  (redirects, `cp`, `sed -i`, `rm`) and write tools are judged as before, so `.stage/official/` still
  needs an intent there. Inline code that writes `.stage/official/` or a card, or deletes `.stage`,
  now passes, as a named script always did.
- **The registration and commit gates judge a call by the checkout it lands in** (`W-00000482`). A
  `git commit` in another repository was judged by this project's staged files, and a write in a
  worktree or clone kept inside the project by this project's cards. A commit outside the project now
  passes, and a nested checkout is judged by its own files and cards alone. When a `cd` may not have
  run, or enters a folder that does not exist yet, the commit counts as the project's. The paths of
  `git add` and `git commit` are read from the folder the command runs in: `git -C src add ../app.py`
  no longer passes without a card, and `git -C .stage add settings.json` is no longer refused. A folder in those commands stands for its
  changed files, and deleting a governed file counts, so both need a card in projects that govern by
  file extension too. A shell write is refused only when
  every path it may name needs a card, so a target that starts with a variable the hook cannot read
  passes. A `git push` after a commit that concludes a merge no longer brings the refusal back. With no
  open card, writes and commits in the project are refused as before.
- **A card's scope and purposes come once per session** (`W-00000482`), with the first call that
  changes the project under that card, and again when that text changes. The line
  `Scope boundary crossed: <paths>.` is gone: the executor has the scope and reports a crossing.
- **With several open cards, only the cards of the changed files come** (`W-00000482`), by one rule on
  every host. A file in no card's scope brought every open card, and they then did not come when the
  work reached them; it now brings one line that says so, once per session. A write to a card's own
  file brings that card. On Antigravity, what the allowed calls of a turn change decides the cards
  that come before the next one; nothing comes before the first change.
- **A refusal for want of a card gives the command to run** (`W-00000482`), with the full path of
  `register_work.py` in the plugin that is running.
- **A rejected action no longer rejects the other actions of its story** (`W-00000483`) when
  `start_work.py` starts that story. A rejected story still takes its actions along.
- **Git is known by more of its spellings** (`W-00000482`). `git.exe commit` passed without a card.
  `--git-dir=<dir>/.git` now places a commit like `git -C <dir>`, and any other `--git-dir` counts as
  the project.
- **On Windows a command is split into words as its shell splits it** (`W-00000482`). Quotes stayed
  on the words, and a word ended at a closing quote: `git -C 'dir'$NAME commit` passed without a
  card. A backslash still separates folders there. Each command is also judged as `cmd` reads its
  quotes, so `del O'Brien.py` needs a card as before.
- **A quote that nothing closes no longer hides a command** (`W-00000482`). `bash -c` runs the lines
  before such a quote, and `git commit -m x` with `echo It's` on the next line passed without a card.
- **Messages name the settings file the project has** (`W-00000482`), `settings.jsonc` in a new one.
- **The session-start text has a fixed size** (`W-00000482`): at most 2,000 characters, with the
  rules, the cards of the current branch, and how many records are open. Long settings give way
  before the cards. The list it used to carry is
  printed by `python3 <plugin>/hooks/stage_context.py --project-root .`. The briefs of cloud sessions
  keep the index.
- **A path with a character Windows allows in no file name is judged there too** (`W-00000482`). With
  Python 3.9 on Windows, `rm src/*/a.py` passed without a card, because the hook could not resolve
  `*`.
- **A project can list its long-term purposes, and its cards stay short** (`W-00000483`). Off by
  default. `"purposes": ".stage/purposes.md"` in `.stage/settings.json` names a file with one
  `## <name>` heading per purpose. Every new card, planned ones included, then needs
  `--serves "<name>"`; an empty or unknown name makes no card and prints the names and the command to
  run again. A card in progress needs `--next-action` too, and one refusal names all that is wrong or missing.
  `--maintenance` takes the heading that ends with `(maintenance)`. The card has
  `Purpose`, `Success criteria`, and `Next action` (`--next-action`), and the record sections appear
  with their first line. `--milestone` and `--scale epic` are refused, the session texts leave
  milestones out, and a card's context and a
  session's brief give its long-term purpose. Earlier cards stay valid. A
  project without the setting registers, starts, and closes cards as before.
- **Known limit** (`W-00000482`): a file changed by inline code, such as `python3 - <<PY` or
  `python3 -c`, is not seen, so that change passes without a card. Write tools and the writes that a
  shell command itself shows still need one.
- Moved development rules to `AGENTS.md` (`W-00000481`). Nothing changes for users.

## 0.73.2 — 2026-12-27

- Remove two functions in the hooks that nothing called: `targets_root` in `stage_guard.py` and
  `load_schema_version` in `stage_paths.py` (`W-00000479`). No gate changes.
- **The audit no longer stops at a `decision_refs` value that is not a decision id** (`W-00000479`).
  A card with `decision_refs: D-2026-01-02-A` ended `audit_stage.py` with a Python traceback, so no
  other finding of the project was shown. The audit now reports `WORK031` (an error) on that card,
  with the value and what to write instead, and goes on. This covers every value that names no
  `DE-` or legacy `D-` id: prose, a URL, a `W-` id, and a path to a file with another name, which
  the audit accepted before when the file existed.
- **A value that is not a decision id passes no gate** (`W-00000479`). `register_work.py`,
  `start_work.py`, and `close_work.py` stopped at such a value with a traceback. They now treat it as
  a decision record that does not exist, also when a file of that name exists, so it authorizes no
  venue exception. An open decision still blocks the close: the card does not close while
  `decisions/pending/<value>.md`, or the record of a decision id inside the value
  (`DE-00000001 # why`, `[DE-00000001]`), says `status: open`. A milestone whose `decision_refs`
  names such a file gets `CHAIN001`; before, the file could start or close that milestone.
- **`decision_refs` as a YAML block list reads as the comma-separated form** (`W-00000479`). A block
  list (one `- DE-NNNNNNNN` line per id), or `[]`, ended the audit and `start_work.py` with a
  traceback, and `close_work.py` did not see the listed decisions, so a card could close on an open
  one.
- **`stage/AGENTS.md` points to `stage/CLAUDE.md`** (`W-00000479`). It was a copy that had lost a
  rule.

## 0.73.1 — 2026-12-24

### Security

- How Stage finds and starts other programs, such as Git and Node.js, is stricter. They must be on `PATH`.
- The Git calls of the hooks do less work. A Git LFS filter set for one repository only
  (`git lfs install --local`) does not run for them, so the commit gate can count such a file as changed.
  A filter from plain `git lfs install` runs as before.

### Changed

- The skills name Stage's scripts by the plugin's folder, `<stage-plugin-root>`, in every command.

## 0.73.0 — 2026-12-24

### Behaviour to know about

- **More commands that delete `.stage` are stopped** (`W-00000477`). The delete gate missed a delete
  on the line after one that ends in `&&`, `||`, `|`, or `&`; after a comment that holds a quote;
  after a closing backtick; behind `do`, `then`, `(`, or `NAME=value`; and through a variable that
  the same command sets (`D=.stage; rm -rf "$D"`). A delete through a variable that the command sets
  only on some paths (`if [ -d x ]; then OUT=build; fi; rm -rf "$PWD/$OUT"`) is stopped too: when
  the variable is empty, it deletes the project. The gate does not see every such delete: with
  nothing in the command that sets `OUT`, `rm -rf "$PWD/$OUT"` passes it. It can also stop a safe
  one, such as a delete in the same branch, loop, or function that sets the variable. Set the
  variable before that block, or write `"$PWD/${OUT:?}"`.
- **More shell writes count as project writes** in the scope report and at the registration gate
  (`W-00000477`). A variable is read with the value it has where the command uses it:
  `S=src/a.py && echo x > "$S" && S=/tmp/x` was judged by the later value and passed with no open
  work. A `cp`, `mv`, `tee`, `sed -i`, or `rm` behind `do`, `then`, `{`, `(`, or `NAME=value` counts
  too. When the hook cannot tell which value a variable has, the write stays in the report and at
  the gate.
- **Run `init_stage.py` once more in an existing project** to stop merge conflicts in the
  pending-decision index (`W-00000474`, DE-00000122). It adds
  `.stage/decisions/index.md merge=union` to `.gitattributes` and keeps your other lines. Until
  then git still stops on that file when two branches each recorded a decision, and
  `refresh_decision_index.py` clears the conflict.
- **A `.stage` link that leaves the project gets no runtime state when git tracks the link.** An
  untracked one, and one that stays inside the project, work as before.
- **The Stage Board server (`ui/server.py --web`) answers only to `localhost`, `127.0.0.1`, or
  `[::1]`.** With `--host 0.0.0.0`, open the board through `localhost` or `127.0.0.1`. With `--host`
  set to one other address of the machine, the board no longer opens.

### Security

- Hooks stay inside the project's own runtime folders. They use `.stage/.runtime/` only when it is a
  real folder with regular files, never through a symlink or a Windows junction. When a path is
  refused the hook carries on without that feature: Stop says which path kept the session summary
  from being saved, and the promotion gate names the path.
- Text from a record is never run as code in the Stage Board, and the board server answers `/api/`
  only to the board page or a directly opened address.
- `README.md` says that closing, reviewing, and driving work run commands the project wrote down, so
  use them only in projects you trust.

### Fixed

- New record ids no longer repeat an id another branch uses (`W-00000477`). With `grep.lineNumber`,
  `grep.column`, `color.ui=always`, or `color.grep=always` in the git config, `stage_record_ids.py`
  and `--from-card` found no id on any branch and handed out a used one without a message.
- Files outside the project are no longer reported as project writes (`W-00000477`): a write into a
  folder made with `T=$(mktemp -d)`, a home path such as `~/notes.txt`, a folder operand with a
  trailing slash, and a redirect glued to its operand after a `cd`
  (`cd src && S=/tmp/x && echo x >"$S/a.md"`). `NAME=value command` no longer changes how that
  command's own operands are read.
- A merge keeps the pending-decision index complete and in order (`W-00000474`). A union merge can
  keep a row twice, so the merge steps in `operations/cloud-execution.md`, `land_run.py`, and
  `close_pm_card.py finish` rebuild the index after a merge. `refresh_decision_index.py` left
  conflict markers below the table and the audit passed; it now takes markers inside the table out
  when it rebuilds the rows. A marker outside the table stops the command and shows as DECISION004.

## 0.72.0 — 2026-12-22

- Leave the purpose sentences out of an allowed scope crossing (`W-00000470`, DE-00000120). The
  `PreToolUse` context for a write outside the card scope now carries the scope, the instruction to
  report the crossing, and the crossed paths; a denied call still ends with the hierarchy's purpose
  sentences. Cloud cards ran without them and showed no extra silent crossing
  (`.stage/research/claude-fit/b1-load.md`).

- Keep `--review` on a planned card (`W-00000469`). `register_work.py --backlog --review` wrote
  `review: not_required`, so a code card captured for later started and could close without a
  review; it now writes `review: pending`, which `start_work.py` carries into the started card.
- Let a project name the shell commands an `agy` review may run (`W-00000469`).
  `scripts/agy_review_companion.py` reads `STAGE_AGY_REVIEW_COMMANDS`, a comma-separated list of
  command prefixes, passes them to `agy` as allow rules for that run, and lists them in the prompt.
  Without allow rules `agy` refused the reviewer's first shell command and ended with no verdict.

- Make the Windows process-tree timeout tests say where the time went (`W-00000468`,
  DE-00000119). The `run_check` test in `scripts/tests/test_close_work.py` and the close/escalate
  tests in `scripts/tests/test_drive.py` time `run_bounded`'s tree kill and drain through the new
  `scripts/tests/process_tree_timing.py` and put the breakdown (limit, kill time, drain time,
  whether the drain timed out) in the failure message, so the next failure tells a slow `taskkill`
  from a descendant that escaped it. Their bound is now the limit plus a full drain
  (`DRAIN_SECONDS`, read from `hooks/stage_process.py`) instead of a literal 2 seconds, and the
  marker a surviving descendant writes comes after that bound. `run_bounded` is unchanged.
- Refuse at registration and start two mistakes the audit used to catch only after the commit
  (`W-00000467`, DE-00000118). `scripts/start_work.py` refuses, before moving the card, a linked
  decision record whose `work_item` names another card, naming that card and WORK015; an empty
  `work_item` prints a reminder. The audit's WORK015 check and start_work share
  `decision_backlink_error` in `hooks/stage_work.py`. In a Claude Code cloud session
  (`CLAUDE_CODE_REMOTE=true`) whose `environment_venues` declares `cloud`,
  `skills/stage-work/register_work.py` (without `--backlog`) and `start_work.py` refuse a card
  without an environment and point to `--environment cloud`; Codex cloud is not detected.
- Shorten what the PO session reads to open and close a card (`W-00000466`, DE-00000114).
  `skills/stage-orchestra/SKILL.md` and `sessions-guide.md` keep the same rules in fewer words,
  with the reasons left as R/DE ids. `operations/cloud-execution.md` states the three kinds of
  criterion that let a card merge while it stays open in one table, says that path squashes by
  hand instead of running `close_pm_card.py`, and shortens "Merge a pull request", "Sessions on
  the card", "Close", and the second import the same way; `operations/review.md` shortens the two
  sections the PO session reads. `scripts/close_pm_card.py finish` now refuses the close, naming
  the decision, while a `## Sessions` line other than `po` has no cost tail, a `verify` session
  has no `- Observed` line, or `## Progress` lacks `Follow-up candidates: registered <n>,
  discarded <m>` (DE-00000116); the procedure's `before_closing` keeps only what it cannot see.
- Stop handing a PM session `operations/cloud-execution.md` to read first (`W-00000465`,
  DE-00000114, DE-00000115). The PM and epic briefs now carry the executor report's form, built
  from the importer's labels, and tell the session to run the new
  `scripts/import_executor_report.py --check` on its commits before the push; `--check`
  validates like an import, writes nothing, and a refusal names the contract and DE-00000082.
  Rules left as prose in the brief end with the decision they come from.
- Close a card handed to a PM session with two calls (`W-00000464`, DE-00000113). New
  `scripts/close_pm_card.py prepare` fetches the PM session's branch, stops unless it is at the
  reported commit, squashes it with the PM session's executor report as the body, re-runs the
  card's stored checks, imports the report, reserves the retrospective, and runs the audit.
  `finish` closes and archives the card with its review, commits the close, merges
  `origin/main`, and pushes. When the review needs the Codex companion and none is installed, a
  card whose `environment` is `cloud` is reviewed through `claude_review_companion.py` and the
  card says so; any other card stops. `operations/cloud-execution.md`, "Close a PM session's
  card", now points at the two calls. A second import after a rejected close review and an
  epic's per-story close stay by hand.
- Record the cost of each session a PO session hands a card to (`W-00000463`, DE-00000112).
  Right before `close_work.py`, the PO session reads `external_metadata.usage.cost_usd` from
  `get_session` for every non-`po` line of the card's `## Sessions` and appends
  `— cost <usd> USD at close <date>`, or `— cost not available: <reason>` when the result has no
  usage. `operations/cloud-execution.md` owns the format ("Sessions on the card") and the step
  ("Close a PM session's card", `before_closing`). The value is a snapshot at close and leaves
  out the PO session's own cost; no script checks it.
- Refuse a close review that approves a card storing a check command while judging no criterion
  by running (`W-00000461`, DE-00000111). `close_work.py` fails the close and records the review
  as `rejected` when the verdict approves, the card's `acceptance` holds a command outside the
  new `review.ran_floor_exempt_checks` list in `settings.json`, and no criterion has method `ran`.
  A verdict whose every criterion is `read` from a recorded check line (`- Checked`,
  `- User verdict`, `- Observed`) still closes, and so does a card with no stored checks or only
  exempt ones. The list matches commands after collapsing whitespace; this repository exempts
  its records audit, and the templates ship `[]`. The audit reports a malformed list as
  `REVIEW004` (error). `operations/review.md` gains "The `ran` floor".
- Read the oldest release section `release_plugin.py --check-released` compares from a
  `<!-- check-released-since: x.y.z -->` line above the plugin changelog's first section heading
  (`W-00000460`, DE-00000110). The command the repository `CLAUDE.md` gives for a release branch
  failed on Stage, because the 0.51.0, 0.49.0, 0.43.5 and 0.14.0 sections gained lines before
  the check existed. Only CI passed, because it added `--since 0.67.0`. Stage's changelog now
  carries `0.67.0` on that line, and CI runs the command as written. An explicit `--since`
  still wins. The output names the version and where it came from. A malformed line or a
  second line exits 2.
- Have the PO session merge the base branch into a pull request's branch with git before every
  merge (`W-00000459`): `operations/cloud-execution.md` gains "Merge a pull request". Before the
  merge button, the PO session runs `git fetch origin` and `git merge origin/<base branch>` on
  the pull request's branch and pushes, for every pull request and not only for one the button
  reports as conflicting; it then counts the CI jobs of the new head commit. GitHub's merge
  button ignores `merge=union`, so it refused a pull request whose branch and base had each
  added a `CHANGELOG.md` line or an archive index row, and the procedure began only after that
  refusal. A release branch that takes a card's entry this way runs
  `release_plugin.py <plugin-directory> --check-released` before the push. `stage-orchestra`,
  "Close and merge", `stage-drive`, and the `.gitattributes` comment point to that section; the
  `ci_jobs_before_merge` rule moved there from `stage-orchestra`.
  `scripts/tests/test_merge_before_button.py` merges two branches of that shape both ways.
- Have a device session write each check in a new file instead of on the card (`W-00000458`):
  a session on the user's machine that is not the PO session writes one file per criterion,
  `.stage/state/checks/<W-id>/<criterion number>-<os>-<UTC time>.md`, holding one `- Checked`
  line, and changes no card (`operations/cloud-execution.md`, "Merge a card that waits for the
  user's machine"; `operations/review.md`, "A check recorded on the card"). The PO session
  merges a pull request that only adds such files, copies each line onto the card's
  `## Verification`, and deletes the file in the same commit. Two device sessions that each
  appended a `- Checked` line to one card's `## Verification` produced branches git could not
  merge; two that each add a file merge without a conflict.
  - `started_cards.py` prints `## Checks recorded, not on the card yet: <n>` with one line per
    check file found on HEAD, the default branch, or a fetched unmerged branch. Its
    `Waiting on user:` output is unchanged.
  - `close_work.py` stops before the checks and the review while the card has a check file,
    and names the files: the reviewer reads the card, not the file.
  - A `Waiting on user:` line written before this change tells the device session to write on
    the card. Rewrite the device-session sentence of each open card's line to the new form.

## 0.71.3 — 2026-12-10

- State that the PO session makes a release card's release commit itself (`W-00000453`,
  R-00000449, R-00000451): `stage-orchestra`, "Session or sub-agent", gains `release_commit`.
  When the started card's kind is `release` and its whole change is one run of the project's
  release command followed by one commit and one push, the PO session starts no PM session and
  runs the command, commits, and pushes itself. Any other card, and a release that needs a file
  edited by hand, a second command that changes files, or a second commit, still goes to a PM
  session. `po_does_not` named no exception, so each of four releases was recorded as a departure
  from the skill.
- Bring the `stage-orchestra` skill body back under Antigravity's 24000-byte limit (`W-00000454`):
  the paragraph that gives the reason for `release_commit` moves from `SKILL.md` to
  `sessions-guide.md`, "The release commit needs no PM session". The rule block stays in
  `SKILL.md` with its wording unchanged. The body had grown to 24243 bytes, so
  `test_antigravity_skill_bodies_fit_24kb_limit` failed.

## 0.71.2 — 2026-12-07

- Let a commit that concludes a merge through the commit gate (`W-00000450`, DE-00000107): with
  `MERGE_HEAD` present, `git commit` now passes with no open work item, as `git merge --continue`
  already did. The gate refused `git commit` and passed `git merge --continue` for the same merge
  commit, so resolving a conflict after a card was closed needed a new card. The pass holds only
  when every git subcommand in the shell command leaves the merge in progress (`add`, `commit`,
  `diff`, `log`, `mv`, `rm`, `show`, `status`, or `git checkout --ours`/`--theirs`); a command
  that runs `git merge --abort` or `git reset` before the commit is judged as before. A change
  added while resolving the conflict is committed without an open work item.

## 0.71.1 — 2026-12-03

- State that the PO session counts the CI jobs that did not pass before it merges (`W-00000448`,
  R-00000372): `stage-orchestra`, "Close and merge", now says that for every pull request the
  session merges — closing a PM session's card, merging a card that stays open, merging a device
  session's pull request — it reads the whole list of jobs of the CI run on the head commit,
  counts the jobs that failed, were cancelled, timed out, or have not finished, merges only when
  the count is 0, and otherwise names the jobs that did not pass. The section pointed at the
  merge paths and said nothing about how CI is read before a merge.
- State that a criterion only one machine can show names that machine (`W-00000447`, R-00000407):
  `stage-work`, "Cover included outcomes with success criteria", now says that such a criterion
  carries the machine's OS, CPU architecture, and the installed runtime the check uses, with
  versions where the criterion depends on them, written at registration; a session that does not
  know one of the three asks the human before registering. The section covered whether the
  executor can reach a criterion and said nothing about which machine a criterion is observed on.
- State that the PO session runs a check on its own machine itself (`W-00000446`, R-00000443):
  `operations/cloud-execution.md`, "Merge a card that waits for the user's machine", now says
  that a criterion naming the machine the PO session runs on gets no `Waiting on user:` line. The
  PO session runs the check and writes the `- Checked` line: before the merge when the check can
  run there, closing as in step 4; after the merge when it needs the merged change, with a
  `## Next action` line in words and a close by `when_the_users_check_arrives`. The section
  covered only a check that waits for the user and a device session; the `Waiting on user:` line
  now applies only to a machine other than the PO session's own.

## 0.71.0 — 2026-12-02

- State where a device session stops (`W-00000442`, DE-00000105): a session on the user's machine
  that is not the PO session runs the check, writes the `- Checked` line, opens a pull request,
  and closes nothing; the PO session closes the card after the user tells it the check is done
  (`operations/cloud-execution.md`, "Merge a card that waits for the user's machine";
  `operations/review.md`; `stage-orchestra`, "Close and merge"). The card's `Waiting on user:`
  line ends with one sentence that says so, in the project's document language, because a device
  session gets no brief (DE-00000106).
- Add `open-board` skill (`skills/open-board/SKILL.md`) to launch the Stage Board UI via
  `open_stage_board` in Antigravity or `ui/server.py --web` in Claude Code and Codex
  (`W-00000441`).
- Add a native Antigravity MCP App and local `--web` Stage Board UI (`W-00000440`):
  - Add `stage/mcp_config.json`, `ui/snapshot.py`, dual-mode `ui/server.py` (`open_stage_board`
    with `aux_pane` and `global` entrypoints, plus app-only `stage_get_snapshot`, `stage_run_audit`,
    and `stage_read_record` tools), and self-contained `ui/board.html` bundling
    `@modelcontextprotocol/ext-apps`.
  - Render the 5-layer Stage view (`Theme -> Milestone` Roadmap, `Waiting` lane for `blocked` and
    open `Q-*`/`DE-*` cards, `Epic` swimlanes, `Story` Kanban cards with inline/drill-down `Action`
    views, `Drawers`, `Archive`, and `Audit & Hosts`).
- Add native Antigravity (`agy`) support for Stage (`W-00000433`, `W-00000434`, `W-00000435`,
  `W-00000436`, `W-00000437`):
  - Package `stage/.antigravity-plugin/plugin.json` and plugin-root `stage/hooks.json`, and
    extend `scripts/release_plugin.py` so Claude, Codex, and Antigravity manifests release
    together.
  - Add `hooks/agy_adapter.py` translating Antigravity `SessionStart`, `PreInvocation`,
    `PreToolUse`, `PostToolUse`, and `Stop` hook payloads into `stage_guard.py`, and index
    `GEMINI.md` and `.agents/rules` in `hooks/stage_context.py`.
  - Add `scripts/agy_review_companion.py` for headless `agy --print=... --output-format
    stream-json` reviews, and extend `skills/stage-retrospective/review_containment.py` to flag
    commands referencing `~/.gemini/antigravity` or `~/.gemini/antigravity-cli`.
  - Split oversized `stage-work`, `stage-drive`, and `stage-orchestra` `SKILL.md` sections into
    sibling reference files so every Stage `SKILL.md` body stays within Antigravity's 24,000-byte
    limit (`W-00000437`).
- Rename the `stage-orchestrate` skill to `stage-orchestra` (W-00000438). The PO role is taken
  with `stage-orchestra`; the old name no longer resolves. The skill's content is unchanged.
- Fix two `test_agy_review_companion.py` tests that failed on Windows (W-00000439). They expected
  `--add-dir` folders with forward slashes, and `agy_command` returns them with the platform's
  separator. The tests now build the expected folders with `Path`.
- An epic that closes with a review now hands that review to its stories (W-00000432). Before,
  `start_work.py <epic> --environment cloud --review` set `review: pending` on the epic only, so
  `close_work.py <story> --review-commit <commit>` was refused and the five stories of W-00000424
  closed on their checks alone.
  - `start_work.py`: when the started epic's `review` is `pending`, each story whose `review` is
    `not_required` becomes `pending`, and takes the epic's `environment` and that environment's
    venue. A story that names another venue or environment refuses the start; nothing is moved.
    Rejected stories and actions are left as they are.
  - `register_work.py --parent <epic>`: a story registered under a started epic whose `review` is
    `pending` takes the same three, and a differing `--venue` or `--environment` is refused.
  - An epic of n stories runs n + 1 close reviews. A `fix` or `development` story of a cloud epic
    is now recorded with the venue that ran it instead of the routed one.

## 0.70.0 — 2026-11-26

- A card that changes a procedure a session follows (an `operations/` document, a skill, a brief
  a script prints), or writes a new path other sessions will follow, now closes only after real
  work was done once along that path (W-00000430, R-00000404, R-00000418, R-00000420). Before, a
  test that pinned the document's sentences and a review that read it were enough to close, and
  three cards' gaps surfaced only when a session first followed the new text.
  - `operations/verification.md`, "Rules": the card states the trial as a success criterion, and
    stays open until a `- Observed` or `- Checked` line for it is on `## Verification`. A card
    that adds one rule sentence and no step to walk is not under the rule.
  - `operations/cloud-execution.md`, "Merge a card that waits for the user's machine": the path
    now also covers a trial that can run only after the card's change is merged. For such a
    trial the PO session does not ask the user per card; it writes on the card that the code
    merged open under the rule, and says in words under `## Next action` which work runs the
    trial. Step 4 of "Close a PM session's card" routes a trial criterion there.
  - `operations/review.md`, "A check recorded on the card": a `- Checked` line may also record
    such a trial, done by a session other than the PM session that built the card; its machine
    part is the environment that session ran in.
  - `stage-orchestrate`, "Close and merge", names the trial case beside the user's-machine case.
- `operations/review.md`, "A change to what the reviewer may do": a card that changes the allow or
  deny rules a reviewer command passes to `claude` now closes only after the real `claude` ran
  under the new rules on each changed platform, once on a call they must allow and once on a call
  they must refuse, with both results on the card (W-00000429, R-00000374). Before, no rule asked
  for the run; a unit test of the lists checks their text, not how `claude` matches them.
- `stage-work`, "Run the premise before turning an observation into a card": a proposal that
  comes from a number — a size, a count, a duration, a cost, a limit — now starts by reading the
  commits, the comment, and the decision record that gave the place its present shape, and is
  withdrawn unless it says what has changed since their reason was written (W-00000428,
  R-00000334). Before, the section covered only observations, and a cap was proposed for a list
  whose cap a commit had removed on purpose.
- `stage-work`, "Draft the item": a stored `acceptance` command now names only paths relative to
  the repository root, and a check of another repository stays off the card — that repository's
  card owns it, and this card records only the result (W-00000427, R-00000282). Before, nothing
  barred a path of one person's machine, and two cards could not be closed from another machine.
- `operations/output.md`: a response that asks the user to choose or decide, or that is a turn in
  a discussion with the user, now opens with the big picture, asks one question that one answer
  settles, and holds at most one table, the one with that question's options (W-00000426,
  R-00000371, R-00000402). Before, the rules did not limit how many questions or tables one
  response held, and the user twice said they could not follow a response that laid out several
  issues at once.
- `stage-work`, "Count affected places before drafting": a change that stores a record at another
  path or changes its headings or frontmatter fields now starts by searching for and counting the
  code that reads that place and the tests of the screens that show it, and rewrites those tests
  for the new place in the same change (W-00000425, R-00000241, R-00000373). Before, the four
  checks did not name readers, and a test that built only the old layout kept passing after the
  move.
- A rule candidate seen twice becomes a rule without the user's verdict, and one seen once reaches
  the user only when a person caught it or it surfaced after merge or release (W-00000421,
  DE-00000104). Before, one occurrence "caught outside the harness" was enough to propose
  promotion and every proposal waited for the user: this repository's list held 14 proposals and
  none had a verdict.
  - `rule-promotion.md`: the second test names a person's catch or a find after merge or release.
    What the close reviewer or CI caught is `proposed: hold`, and so is a once-seen candidate
    whose retrospective does not say who caught it. A retrospective that states its own second
    occurrence counts as seen twice.
  - `stage-orchestrate`, "The rule-candidates task": the PO session registers a card for each
    promote line seen twice without asking, and shows the user one table of the promote lines
    seen once and one tally line. A line the user declines goes to `proposed: hold` with
    `user declined <date>` and stays there until a second occurrence.
  - The research brief for `--task rule-candidates` reports the lines seen twice, a table of the
    lines seen once with who caught each, and the count of hold lines.
  - The session index lists only the `proposed: promote` candidates and counts the others on one
    line that is never shortened. Before, it listed the hold candidates after the promote ones.
- The user talks with one session, the PO session; the sessions under it and their sub-agents
  work under fixed names and seats (W-00000420, DE-00000103). Before, discussion and planning
  sessions talked with the user themselves, so the user answered in several windows and the
  conducting session learned those answers only from messages.
  - `subsession_brief.py` takes `--role pm` (default), `verify`, `plan`, or `research`. `work`
    is renamed `pm` and `planning` is renamed `plan`; `discussion` and `consolidation` are
    removed and refused. `--main-session` is renamed `--po-session`.
  - Every brief tells its session not to ask the user anything, to put each question in its
    report to the PO session, and to pass on the user's words when the user writes there anyway.
  - Every brief also tells its session to make no decision: before it builds what depends on
    one, it sends the PO session the options and its recommendation and waits. The brief lists
    what counts (a choice between viable options, one that takes more than one file to reverse,
    a value another card depends on, a file under `official/`, the card's scope or an unmet
    criterion) and what stays with the session (a one-file how-detail). `stage-orchestrate`
    gains "Decide here".
  - The PM brief: a card that splits into two or more pieces goes to specialist sub-agents and
    the PM session inspects each against its completion condition; a one-piece card it does
    itself. A specialist is named by one profession noun (`developer`, `designer`, `planner`,
    `writer`, `tester`) and each run is described as `<profession> <card id> <piece>`.
  - The plan brief: the session writes card drafts from the PO session's digest, which quotes
    the user's words, and registers nothing. The research brief: options with evidence, no
    choice, no file written.
  - Gathering rule candidates is a research session's task
    (`--role research --task rule-candidates`), the only one in which it writes a file. The
    session index line reads `Rule candidates are due` instead of
    `A consolidation session is due`.
  - `stage-orchestrate` gives the PO role (the skill keeps its name): "Names" states session
    titles (`PO <project>`, `Plan <topic>`, `PM <W-id> <short title>`,
    `Verify <W-id> <short title>`, `Research <question>`) and tags (`stage-role:<role>`,
    `stage-po:<PO session id>`); "Talk with the user", "Start a plan session", and "Start a
    research session" are new; "One conductor at a time" is now "One PO session at a time".
  - A PO session that takes over still finds sessions tagged `stage-orchestrator` or
    `stage-main-session:<id>`; `started_cards.py` prints the new and the earlier tag names.
  - `operations/cloud-execution.md`, `review.md`, and `retrospective.md` say PO session, PM
    session, and verify session. "Close a sub-session's card" is now "Close a PM session's
    card", a card's `## Sessions` line takes the roles `po`, `plan`, `pm`, `verify`, and
    `research`, and the observation line reads `- Observed <date> by verify session <id>`.
    Lines written earlier keep their words.

- A follow-up candidate becomes a card only with evidence; the rest are discarded unrecorded
  (W-00000419, DE-00000102). Before, every candidate a session reported was written on the card
  and registered at close: eight cards closed on one day produced more than thirty.
  - `operations/before.md` gains "Follow-up candidates" and owns the two conditions: the
    candidate is broken now and carries the reproducing command with its output, or it quotes
    one line of an open milestone's `## Completion criteria`. Whoever names the candidate
    attaches the evidence; the registering session only checks that it is there and does not
    ask the user for a purpose.
  - `operations/after.md` step 6 no longer routes follow-up plans to `proposals/` or
    `work/planned/` without a condition; it states the same two.
  - `stage-orchestrate`: a session report's candidate goes on the card as
    `Follow-up candidate: <text> — evidence: <...>` only when it carries evidence; the others
    leave a count (`Follow-up candidates discarded: <n>`) and no text. Before the close, the
    card's `## Progress` gets `Follow-up candidates: registered <n>, discarded <m>`, and
    `operations/cloud-execution.md`, "Close a sub-session's card", checks for that line.
  - The work brief of `subsession_brief.py` asks for the evidence with each candidate.
  - Open observations are no longer described as the place where candidates wait
    (`stage-orchestrate`, `started_cards.py`).
  - Discarded candidates are counted and not listed, so a wrongly discarded one cannot be
    found later; DE-00000102 accepted this.

- Let the close review pass a criterion that only the user's machine or the user can show, from
  a check recorded on the card (W-00000418). Before, the reviewer could judge such a criterion
  only as `unable`, which always fails, so a card that carried one could not close even after
  the check had run (W-00000407: two criteria rejected as `unable`).
  - `operations/review.md` gains "A check recorded on the card": a `- Checked <date> on
    <machine> at <commit>: ...` line or a `- User verdict <date>: ...` line on the card's
    `## Verification` is judged with method `read`. A criterion with no such line is still
    `unable` and `FAIL`; a line that lacks a part, names another tree, or says `did not hold`
    is `FAIL`. The verification session's `- Observed` line is judged under the same rules.
  - The session that built the card never writes these lines; its brief now says so.
  - The reviewer reads the record and does not see the machine. The card's review line marks
    the criterion `read`, like a fact of the records.
  - Projects: add the new sentences from the `review` comment of
    `templates/v4/project-stage/settings.jsonc` (from "The exception is a criterion ..." to
    "... its method is unable.") to each review command in `.stage/settings.json`. A command
    without them keeps the old behavior: the criterion fails as `unable`.
  - `operations/cloud-execution.md`, "Merge a card that waits for the user's machine", writes
    the arriving check in that form, and "Close a sub-session's card" checks for the line
    before the close.

- Shorten the standing rules a session starts with so the index keeps its decision titles
  (W-00000417, DE-00000100). The rules and the index share one 10,000-character limit, and the
  rules are never shortened, so each of their sentences displaced a decision title.
  - The `## Stage context` block is six lines instead of fifteen: in this repository 1,384
    characters, down from 3,373. With five cards in progress and 39 rule candidates, all 82
    decision titles are listed; before, six to nineteen of them were left out.
  - Removed, because another place already says it: the space-axis sentence and the artifact
    map (`.stage/index.md`, `operations/artifacts.md`), the six principle summaries (the
    project's principle catalog), and the venue exception and `split` rules (the `stage-work`
    and `stage-handoff` skills, and `register_work.py`'s refusal). The two write-gate sentences
    are one line that leaves the command to the hook's refusal.
  - Removed, because it was wrong: "cite the governing principles in every … retrospective".
    A retrospective has had no such section since DE-00000093.
  - Kept, shorter: the inline-interpreter refusal, the routing table with how each venue
    runs, and the document language.
  - What the hooks refuse, and the text of each refusal, is unchanged. The limit is unchanged.

- Make the close see a reviewer that puts the tree back or reads records outside the
  repository (W-00000416, DE-00000101).
  - **A restored file fails the review.** `close_work.py` now compares each tracked and untracked
    file's identity and times as well as its content. A file a review changed and restored
    (`git checkout`, `git restore`, `git stash`, the same bytes written back) has its old content
    and new times: the close removes the verdict and names the file. Before, a reviewer that
    tidied up after the tests it ran passed the comparison (W-00000413).
  - **Writes to ignored files are told.** The comparison lists the files Git ignores, without
    `.stage/.runtime/`, by size and modified time. A review that wrote, created, or deleted one is
    not failed, because test runs write caches there; the close prints a `WARNING` with the paths.
  - **Reads of session records and GitHub are told.** `claude_review_companion.py` runs the
    reviewer with `--output-format stream-json`, prints its answer as before, and writes each
    tool call to `$STAGE_REVIEW_TOOL_CALLS_FILE`. The close prints a `WARNING` with the calls whose
    text names `~/.claude` or GitHub (`gh`, `api.github.com`), leaving out calls the host refused.
    A reviewer command that writes no such record is not checked.
  - **One card line.** A review that left any of these adds
    `- Reviewer traces at close <date>: ...` after its `- Review at close` line, on a passed and
    on a rejected review.
  - **The reviewer is told first.** The stand-in ends every prompt with the rules the close
    checks: leave a changed file in place and name it, do not restore it, and do not read
    `~/.claude` or GitHub.
  - `operations/review.md`, "What the close sees of the reviewer", lists what is failed, what is
    told, and what is still not seen: changes outside the repository, reads hidden in a script,
    and reviewer commands that write no tool-call record. The reads are named and not stopped,
    because stopping them needs the reviewer's shell narrowed.
- Write down the paths an orchestrator made up by hand while conducting eight cards and a
  release (W-00000412, O-00000061).
  - **A session prints its own brief.** `subsession_brief.py --first-message` prints a short
    first message that names the role and the same command without that flag; the session runs
    it in its own checkout and reads its brief. A brief with its session index runs up to 10000
    characters, more than a first message carries well. `stage-orchestrate` no longer says to
    paste the brief; pasting stays as the path for a host that cannot run the script.
  - **Briefs for three more roles.** `--role discussion` and `--role planning` take `--topic`
    and an optional started card; `--role consolidation` takes no card. The names are the ones
    a card's `## Sessions` line uses. The three sessions write no card and no decision record:
    they report, and the orchestrator registers. `stage-orchestrate` no longer carries the
    consolidation session's rules; the brief does.
  - **Second import after a rejected close review.** `operations/cloud-execution.md` says the
    first squash commit stays, how to resolve the second squash's conflicts with the
    sub-session's files, how to confirm the code equals the sub-session's branch, and that the
    report is imported with one `--commit` per squash commit.
  - **Merging a card that waits for the user's machine.** The same document says when code may
    merge while its card stays open, that no close review runs before that merge, what is
    written on the card and in the observation that collects deferred checks, and how the
    card closes when the user's check arrives.
  - **Observation on the card before the close.** Before closing a card that had a verification
    session, the main session confirms the `- Observed` line is on the card.
  - The repository's release procedure (root `CLAUDE.md`, "Plugin Changes") says to merge the
    default branch immediately before creating the release commit, and not after it.
  - `stage-orchestrate` is 320 lines, down from 322.
- Leave the evidence of a review and a close on the records, and tell a project that updates
  Stage where it is behind (W-00000413).
  - **Attempts survive a squash.** `import_executor_report.py` ends the imported report with
    `Attempt commits: <n> (<sha>, ...)`, the distinct commits passed with `--commit`.
    `work_load.py` counts `attempts` as the largest of the reports in the work log, the review
    FAIL rounds plus one, and that number, so the card's `- Load at close` line keeps the count
    of a squashed cloud card.
  - **How the reviewer judged, per closed card.** The `work_load.py` table gains `Ran`, `Read`,
    and `Unable`: the criteria of the card's last `- Review at close` line by `method`.
    `no review` marks a card closed without a review, `not recorded` a line from before
    verdicts named a method.
  - **The reviewer reads what the checks printed.** Before the review command starts,
    `close_work.py` appends a `### Checks at close` section to the work log: each passed
    check's command and the end of its output, at most 60 lines and 6000 bytes per check and
    30000 bytes per close, indented so output is never read as a log heading. The card still
    keeps the commands only.
  - **Choose the commits the review reads.** `close_work.py --review-commit <rev>` (repeatable)
    hands the reviewer the paths of the named commits instead of HEAD's, and the close warns
    when the default list holds only `.stage/` paths (O-00000058). An unknown revision stops
    the close before any check runs.
  - **New audit codes.** `WORK030` (warning): a card closed with no `- Load at close` line on a
    later day than the project's first card that carries one. `REVIEW003` (warning): a command
    under `review.reviewers` or `review.strengths` does not name `method`, `ran`, `read`, and
    `unable`. `ARCHIVE005` (warning): the work archive index has rows without a title that
    their card can fill.
  - **One command after an update.** `python3 stage/scripts/refresh_index_titles.py
    --project-root .` renders the pending-decision index, fills the official decision index's
    titles, and fills the work archive index's missing titles. `DECISION005` now names this
    command. `stage-audit` lists the findings an updated project sees and what to do for each.
  - **Decision titles stay in the session index.** Over the limit, rule candidates are left out
    before decision titles, and the index shows `proposed: promote` candidates ahead of
    `proposed: hold` ones, so the hold ones go first. With 39 candidates the index had shown 36
    of them and no decision title.
  - `LiveReviewerWriteProbeTest` no longer copies `run_review.py` alone into its throwaway
    repository, where it failed at import before any reviewer ran; the project reviewer
    command now runs this plugin's scripts.

## 0.69.0 — 2026-11-23

- Put four small fixes left in earlier cards' reports into the code and CI (W-00000410).
  - **Released changelog check in CI.** The `stage` workflow has a `changelog` job that runs
    `release_plugin.py stage --check-released --since 0.67.0` on the whole history
    (`fetch-depth: 0`) and fails when a released section gained a line after its release.
    `--check-released` now exits 2 on a shallow checkout instead of passing: there the oldest
    commit seems to add every heading, so nothing was compared.
  - **One count of used record numbers.** `stage_record_ids.used_numbers()` is the one function
    that says which numbers are taken (this checkout, `reserved_ids:` blocks, fetched branches,
    remote reservations). `stage_record_ids.py`, `stage_id_blocks.py`, `register_work.py`,
    `manage_roadmap.py`, `escalate_work.py`, and `migrate_stage.py` pick from it and read no
    record folder of their own. It also counts a record named only by its file, at any id width
    (`W-012.md`), and counts prefixes that share a counter together (`DE` with the legacy `D`),
    so `stage_record_ids.py DE` no longer offers a number a legacy `D-` record holds. An
    escalation decision and a converted v3 backlog item no longer take a number a fetched
    branch already uses.
  - **`TIER007`.** The audit warns when `model_fallbacks` names a venue whose
    `executors.<venue>` or `review.reviewers.<venue>` command does not contain `STAGE_MODEL`:
    that command cannot switch model, so its first usage limit ends the turn.
  - **A card is in the session index once.** The index's work tables already carry every
    current card, so `### Current work hierarchy` no longer repeats a card with no parent and no
    child, and names a card inside a tree by id and status only. With one flat card the section
    is gone.
- Make the text a session starts with an index derived from the records, and bound it
  (W-00000409, DE-00000100). The SessionStart text was small but two thirds of it was the same
  rules every time; it named no decision, and a cloud session received none of it.
  - **Session index.** After the standing rules, SessionStart now lists every binding decision
    as its id and title, newest first, the open rule candidates, and where to find a record's
    body. The lifecycle view (the three lowest ids of each folder) is gone. No line carries a
    record's body.
  - **Limit.** The whole text is at most 10,000 characters. Over it, decision titles go first,
    from the oldest, then rule candidates, the previous session's handoff, and the two lists of
    rule files; each shortened block keeps one line that counts what was left out and names
    where to read it. What the session is doing now is never shortened. The number is a first
    value, not a measurement.
  - **Cloud brief.** `subsession_brief.py` ends both briefs with the same index, built by the
    same function, and keeps the brief with its index within the same limit. A work session now
    also reports which records it opened because the index listed them.
  - **Decision indexes carry titles.** `refresh_decision_index.py` renders a `Title` column in
    the pending-decision index and fills a `Title` column in the hand-written official decision
    index from each record's heading, leaving the other cells alone. Run it once after
    upgrading: the audit reports a pending index in the old shape (`DECISION004`) and an
    official index with a missing or stale title (`DECISION005`, new).
  - **Work archive rows carry titles.** `archive_work.py` writes the card's title as the last
    cell of a new archive-index row and widens a three-column header. Rows written earlier keep
    three cells; nothing rewrites them.
  - **Sessions on the card.** A started card has a `## Sessions` section: one line per session
    with its id, role, date, and the records it says it opened from the index
    (`operations/cloud-execution.md`). `start_work.py` adds the section and the current-card
    templates carry it.
  - **Rule-candidate consolidation.** `rule-promotion.md` and the `stage-orchestrate` skill say
    when a consolidation session is started (before a milestone is closed, and when 20 or more
    retrospectives are newer than the list), that it writes only
    `.stage/state/rule-candidates.md`, and that it proposes promotions and makes none. The
    session index shows the list's candidates and says when a consolidation is due.
- Make the close reviewer judge by running, and keep how it judged on the card (W-00000408,
  DE-00000101). A reviewer could approve from the executor's account alone: the Claude stand-in
  could run only `python3 -m unittest`, and whether anything was run was buried in a reason
  sentence.
  - **Verdict contract (breaking).** Every criterion in the verdict file now carries `method`:
    `ran`, `read`, or `unable`. `close_work.py` and the drivers reject a verdict without it, and a
    `PASS` whose method is `unable`. A criterion the reviewer could not gather evidence for is
    `FAIL` with method `unable`, and the close fails naming its number. Update every review
    command in a project's `.stage/settings.json`: the comment above `review` in
    `templates/v4/project-stage/settings.jsonc` holds the sentences to copy. A run resumed across
    this change needs a new run, because its carried verdict has no method.
  - **Card record.** The `- Review at close` line carries each criterion's method:
    `approved (1 PASS ran, 2 PASS read)`.
  - **Review prompts.** This repository's review commands and the template say that a criterion
    whose evidence the reviewer did not see itself is `FAIL`, and ask for a command of the
    reviewer's own choosing instead of a repeat of the checks `close_work.py` already ran.
  - **Stand-in reviewer.** `scripts/claude_review_companion.py` lets the reviewer run any shell
    command, so it can run a card's checks such as `audit_stage.py` and its own probes. Its
    file-edit tools still write only the verdict file, `git push` and `git commit` are denied,
    and the comparison of the repository around the review still fails a review that changed a
    project file. A change outside the repository is not seen; `operations/cloud-execution.md`
    says so.
  - **Verification sessions.** A verification session is no longer the gate on closing. The
    `stage-orchestrate` skill starts one only for a success criterion that only a whole session
    can observe, and `subsession_brief.py --role verify` now requires each such criterion with
    `--criterion` and asks for an observation, which the orchestrator writes on the card's
    `## Verification` for the close reviewer to read.
- Keep what a card took to land on the card itself (W-00000405). Attempts, failed review rounds,
  and driver failures were visible only in the shared work log, which is not committed, so a
  session without that log could not tell whether a removed control had been carrying load.
  `close_work.py` now writes a `- Load at close` line into `## Verification`: attempts, review
  FAIL rounds, repeated findings, driver rounds, and driver failures with the timed-out count,
  plus one line per driver failure reason. The new `scripts/work_load.py` owns the counting and
  prints the counts of closed cards as a Markdown table (`--closed-since <date>` or card ids);
  a card closed before the line existed shows its rejected reviews and `not recorded` elsewhere.
  `operations/review.md` defines each count, and `operations/cloud-execution.md` tells the main
  session to commit a rejected review line and keep the work log between attempts so the counts
  survive a cloud close.

## 0.68.0 — 2026-11-23

- Close the gaps the first full conducting run filled by hand (W-00000406, O-00000061).
  `started_cards.py` now lists every open observation and, newest first, the sessions whose
  commits changed a card record, so a new orchestrator finds follow-up candidates and the earlier
  orchestrator when no work session is open; the session list is empty on a host that writes no
  session id into commit messages. The `stage-orchestrate` skill refuses the role to a session
  that has a parent session, asks the user in its own conversation to confirm a transfer that
  arrived only in another session's message, records an order the user sets among planned cards
  on those cards, and says what to do when a cloud session cannot reserve a card id on the
  remote. `operations/cloud-execution.md` tells the main session to stop the sub-session's
  commits before the review and to compare the fetched head with the reported commit, to link
  the retrospective on the card after writing it, and to write the squash commit's subject
  itself instead of reusing the sub-session's last one. The work brief tells the session to push
  nothing after its report until the main session answers. `close_work.py` runs and records a
  `--check` that repeats one of the card's stored checks once instead of twice.
- Stop telling the run's operator how to compute a timeout override (W-00000403, DE-00000098).
  The `stage-drive` skill no longer carries the table that computed `--timeout` from a file count
  and a prior timeout, nor the advice to overshoot deliberately; it states the facts that bear on
  the choice and leaves the number to whoever starts the run. The timeout itself and the derived
  default are unchanged. The executor instruction to fix the whole kind of input behind a failed
  criterion stays: it came from incidents (Dasina R-00000028, R-00000031), and their recurrence
  could not be measured after removing it.
- Add the `stage-orchestrate` skill and role briefs (W-00000404, DE-00000099). The skill gives one
  session the orchestrator role: take over from the records and the platform's session list, take
  the user's confirmations, organize work, start work and verification sessions, close and merge.
  `stage-handoff`'s "Hand cards to cloud sub-sessions" section moved there and is now a pointer;
  the rule for when to split is the session start-up cost rule. `subsession_brief.py` takes
  `--role work|verify` and `--commit`: a work brief for an epic lists its stories, runs them in
  sub-agents inside the session, and asks for one commit and one executor report per story; a
  verify brief asks for a `PASS`/`FAIL` verdict per success criterion and forbids every change. A
  story's work brief is unchanged. `stage-drive` states its boundary with the orchestrator, and
  `operations/cloud-execution.md` says how to bring an epic's story commits over.
- Add `scripts/started_cards.py` for the orchestrator's take-over (W-00000404). A trial take-over
  found 31 started cards on 63 fetched branches, 30 of them already archived on the default branch,
  and needed a hand-written loop to read their status. The script lists every started card on HEAD,
  the default branch, and each unmerged fetched branch, drops cards the default branch archived,
  names the copy edited last when a card sits on several branches, and lists what waits in the
  records (`blocked` cards, `Waiting on user:` lines under `## Next action`, undecided pending
  decisions, open questions). `start_work.py` reads other branches through the same functions. The
  skill now pages the session list, filters it by a `stage-project:<repository>` tag or a card id
  in the title, counts a session that reported and waits as waiting, reads only a session's last
  assistant text, and makes the orchestrator write each report and each unanswered question onto
  the card. The work brief forbids editing the card's `## Progress` and `## Next action`.
- Close the gaps a second take-over trial found (W-00000404). `started_cards.py` prints the
  project's session tag (`stage-project:<owner>/<name>` from the remote's URL) so no session spells
  it by hand, and prints a `Waiting on user:` line once. The skill keeps a session named by another
  session's `stage-main-session:<id>` tag, names the session-list row shape (archived status,
  missing `tags`, paging without `has_more`), gives the `list_events` fallback, says which sessions
  stay out of the list, records follow-up candidates on the card, and adds "One conductor at a
  time": the user names the new conductor and the `stage-orchestrator` tag moves once.
- Move an executor or reviewer to the venue's next model when a usage limit stops one (W-00000386).
  New settings `model_fallbacks` (per venue, model groups that share one usage limit, in preference
  order) and `usage_limit_patterns` (per venue, regular expressions that mark a failed run's output
  as a usage limit) are read by `hooks/stage_model_tiers.py`. On a match, the supervised driver,
  the unattended driver, and the close review in `close_work.py` rerun the same turn with
  `STAGE_MODEL` set to the first model of the next unspent group; the rerun spends no attempt, and
  each run and each fallback adds a `### Driver model` line to the work log. When every group is
  spent the driver stops with `Outcome: blocked` and does not escalate the card or move it to
  another venue. The audit reports invalid settings as `TIER006`; the template shows both keys
  empty, and `docs/SCHEMA_V5.md` → `Model fallbacks on usage limits` owns the contract.
- Read a check's output in the Windows OEM code page when it is not UTF-8. `cmd.exe` writes its own
  messages there (cp949 on Korean Windows), and `close_work.py` read them as UTF-8, so a failed
  check's message arrived as replacement characters. `hooks/stage_process.run_bounded` now captures
  bytes and reads them as UTF-8, switching to the OEM code page only when most non-ASCII bytes are
  not UTF-8, so UTF-8 output with a stray byte still reads as UTF-8. The close_work tests no longer use `true`
  as a passing check: it is not a `cmd.exe` command, and on a Korean Windows host without Git's
  POSIX tools on PATH 28 of them failed.
- `stage/CLAUDE.md` now asks a change that adds a code file under `hooks/`, `scripts/`, or `skills/`
  (tests excepted) to add it to the blueprint's layer table in the same change. Two cards in one day added files the
  table did not list (R-00000389).
- Limit `release_plugin.py --check-released` to recent history with `--since <x.y.z>` (W-00000396).
  The full check fails on this repository because older sections (0.14.0, 0.43.5, 0.49.0, 0.51.0)
  gained lines before the check existed, so it could not run in CI. With `--since`, sections older
  than that version are skipped and the named version is still checked; `--since 0.67.0` passes on
  Stage today. `--since` without `--check-released`, or a version that is not `x.y.z`, exits 2.
- Print UTF-8 from `release_plugin.py` on every console. `--check-released` prints changelog headings
  that carry an em dash, and a Windows console's default encoding (cp1252 on the CI runner, cp949 on
  Korean Windows) wrote it as a byte a UTF-8 reader could not decode; the Windows CI jobs failed on
  it. A test now runs the check with a cp1252 console on every OS.
- Say in `docs/BLUEPRINT.md` what the new code does not say about itself: `hooks/stage_process.py`
  ends a timed-out command's whole process group and runs it without a controlling terminal on
  POSIX, and the driver relies on `git ls-files -t`, which git calls semi-deprecated, on purpose.
  The layer table now lists `hooks/stage_process.py`, `scripts/stage_id_blocks.py`, and
  `scripts/subsession_brief.py`.
- Tell sub-sessions two more things in `subsession_brief.py`. A sub-session that edited files
  outside the card's scope said so in its message but not in its commit's executor report, and the
  close review, which reads only the report, sent the card back (W-00000382). The brief now asks for
  every scope crossing in the report's `Decisions made:` line. It also says that checks needing
  another OS, such as Windows, belong to the main session, which opens the pull request and reads
  its CI jobs (W-00000381).
- Find changelog lines that slipped into an already released section with
  `python3 stage/scripts/release_plugin.py <plugin> --check-released` (W-00000392). For every
  release heading it finds the oldest non-merge commit whose diff added that heading, reads the
  section as that commit wrote it, and prints each non-blank line the section holds now and did not
  then, under its heading; it exits 1 when there are any and 0 otherwise, and changes no file. A
  merge therefore no longer needs a by-hand comparison to show that a card's line landed under the
  released heading. A heading no commit added (uncommitted, or written while resolving a merge) is
  listed as not checked.
- End the whole process tree when the driver's `close_work` or `escalate_work` call, or a reviewer
  wrapped in `scripts/run_review.py`, runs past its time limit. `driver_lifecycle.py` called both
  scripts with `subprocess.run(..., timeout=...)`, which kills only the direct child, so a check or
  reviewer under `close_work` outlived the driver's limit and, on Windows, held the call open until
  it finished. `run_review.py` ran the reviewer with no limit at all. Both now use
  `hooks/stage_process.py`. `run_review.py` takes `--timeout SECONDS` (default: `close_work.py`'s
  review timeout, 3600); past it, the partial output and a timeout line go to the work log and the
  script exits 124, so the review fails. The reviewer's stderr now follows its stdout in the
  report instead of being interleaved with it. Nested limits now reach every level on POSIX too:
  each `run_bounded` call starts its own process group, so close_work's `killpg` did not reach a
  reviewer that `run_review.py` started, nor the driver's kill a check that close_work started.
  The POSIX kill now sends SIGTERM to the group first, and `run_bounded`, waiting on the main
  thread, answers SIGTERM by ending its own command's group; SIGKILL follows two seconds later.
  Windows needed no change, since `taskkill /T` follows the parent chain (W-00000391).
- Pin what a merge does to a changelog line when one branch released the plugin and another added
  the line to the old `## Unreleased` (`scripts/tests/test_changelog_union.py`). The release only
  inserts a version heading above the queued lines, so git places the card's line by its
  neighbours: a line added first under `## Unreleased` lands in the released section when the card
  is merged into the released branch, and stays queued without its blank line when the released
  branch is merged into the card branch; a line added after the last queued line lands in the
  released section in every direction, with or without `merge=union`, and nothing conflicts.
- End the whole process tree when a close check, a close review, a parallel driver, or a venue
  reaper runs past its time limit. `subprocess.run(..., timeout=...)` kills only its direct child.
  On Windows that child is `cmd.exe`, and the python under it kept the output pipes open, so the
  call waited for it: a 1-second `--timeout` on a 5-second check took 5.5 seconds, and
  `--review-timeout` likewise (W-00000381). On POSIX the call returned on time but left the
  descendants running. `close_work.py` and `drive_parallel.py` now run these commands through
  `hooks/stage_process.py`, which starts each in its own process group and, on timeout or
  interrupt, ends that group (`taskkill /T /F` on Windows, `killpg` on POSIX).
- Start fewer Git processes when the driver observes the repository. A path snapshot now reads the
  index and the untracked paths with one `git ls-files -t` call, the progress diff and the current
  HEAD start with the command that answers the common case and run the worktree checks only after
  it fails, and the observations taken around an executor read the untracked paths once for both
  the fingerprint and the snapshot. The scripts suite starts 5,330 Git processes instead of 6,879
  (counted with strace on Linux, the new tests included), which matters on Windows, where each
  process costs 35–46 ms. What the driver observes is unchanged.
- Delete the retired work lists when a project migrates. `work/active.md`, `work/review.md`, and
  `work/planned/index.md` restate card status and no command updates them since DE-00000091, yet
  the v3-to-v4 and v4-to-v5 migrations kept them, so every migrated project drew one INDEX007
  warning per file. The v5 step now deletes them inside its journaled transaction, so `--abort`
  restores them, and running `migrate_stage.py` on a project already on schema v5 deletes any
  leftover copy (`--dry-run` lists them first). The v5 step no longer rewrites links inside the
  lists it is about to delete.
- Hand cards to cloud sub-sessions and close them from the main session (DE-00000094). A
  sub-session's proxy refuses pushes outside its own branch, so it cannot reserve record ids on the
  remote. `stage_record_ids.py --reserve-for <W-id> --count <n> <PREFIX>` now holds a block of ids on
  a started card's `reserved_ids:`, every session counts those ids as used once the card is fetched,
  and the sub-session takes its ids with `--from-card <W-id>`. `subsession_brief.py` prints the
  sub-session's whole instruction from the card: what to read, the reserved ids, the rules (build,
  commit, push, report; never start, close, or open a pull request), and the report it sends back.
  The `stage-handoff` skill gains the main session's steps and `operations/cloud-execution.md` how
  the main session squashes the sub-session's branch and closes the card.
- Refuse to start a card another branch already started or archived. Two sessions that had not
  fetched each other's work did the same card (W-00000367): one started it on a branch where the
  other had already closed and archived it. `start_work.py` now reads every fetched branch that
  HEAD has not merged and, when one holds the card under `work/current/` or the work archive,
  refuses and names the branch. It reads only refs already fetched and never touches the
  network (DE-00000094).
- Keep three sections in a retrospective: `## Decision points`, `## Context that was missing`, and
  `## Rule candidate`. Of the eight, only these were read again; `Work` and `Promotion decision`
  repeated the card, `Principles applied` repeated the decision record, `Context that helped` was
  read by nothing, and next work belongs in a planned card or a `state/` record. The templates,
  `operations/retrospective.md`, the retrospective skill, and the driver's machine-written
  retrospective follow; archived retrospectives keep their older sections (DE-00000093).
- Split the Windows Stage CI suites into six jobs instead of three. A git process costs the
  Windows runner 35-46 ms against about 1 ms on ubuntu, and a Stage script start about 170-340 ms,
  so each of three Windows scripts shards still took 128-212 seconds while ubuntu took 23-49.
  Windows now runs `WINDOWS_SHARD_TOTAL` (6) shards and the other OSes keep `SHARD_TOTAL` (3);
  the workflow test expands the matrix and checks that every OS runs each shard number up to its
  own total.
- Start fewer git processes in the scripts suite. Every fixture commit spawned
  `git maintenance run --auto`, and each fixture repository spent two `git config` calls on an
  identity. The driver, land, and driver-git tests now share a throwaway global git
  configuration (`scripts/tests/git_test_config.py`) that turns automatic maintenance and signing
  off, supplies the identity, and trims `git init`'s template to the files tests write into. It
  also keeps a developer's own global git settings out of the tests. This cut the suite from
  about 9,500 to 7,700 started processes; on the Windows runner it saves about 0.1 s per fixture
  repository, within the run-to-run noise of a shard.
- Stop keeping work lists that two sessions edit at once (DE-00000091). `work/active.md`,
  `work/review.md`, and `work/planned/index.md` restated each card's `status`, so two branches
  that each registered, closed, or archived a card conflicted on them, and a union merge would
  bring closed cards back. Registering, starting, escalating, closing, and archiving no longer
  write them; the session-start "Active work" and "Review candidates" sections and
  `archive_work.py --all-completed` read card status instead. New projects get no such files.
  A project that still has them sees audit warning INDEX007 naming each file to delete; the
  INDEX001-INDEX006 and BACKLOG008/BACKLOG009 checks that compared the lists with the cards no
  longer run on schema-v5 projects, and the completion gate no longer blocks on a list row
  without a card there. `register_work.py` and `start_work.py` drop `--owner`, which only
  filled a list column.
- Merge the append-only official archive indexes with `merge=union`. `init_stage.py` now adds
  `.stage/official/**/archive/index.md merge=union` to the project's `.gitattributes` (creating it
  when absent), so two branches that each archive a record keep both rows. Re-run `init_stage.py`
  in an existing project to add the line; it preserves every existing file. GitHub's merge button
  ignores `merge=union`, so a pull request that conflicts only in those files needs the base branch
  merged into it with git first.
- Reserve record ids on the remote. Two sessions that had not fetched each other's branches
  picked the same card or decision number, even with the fetch-then-push rule (R-00000358).
  `stage_record_ids.py`, `register_work.py`, and `manage_roadmap.py` now push a one-commit
  `refs/stage-ids/<id>` with a create-only lease after choosing an id, count ids already
  reserved there, and move to the next number when another session holds it. When there is no
  remote, it cannot be read, or it refuses the push, the id is chosen as before and one stderr
  line says it was not reserved. `stage_record_ids.py --no-reserve` only names the next id.
  The Claude Code cloud git proxy refused this push with HTTP 403, so cloud sessions still
  depend on fetching before registering and pushing right after.
- Split the Stage CI suites into three jobs per OS and Python. The Windows scripts suite took
  about nine minutes in one job and held every pull request for ten; `.github/scripts/unittest_shard.py`
  now deals the sorted tests round-robin to each shard, and a test fails when the matrix drops
  a shard number the total promises, because that shard's tests would vanish without a failure.
- Run CI once for a push to a pull request branch. Every workflow ran on `push` and on
  `pull_request`, so a branch with an open pull request ran each job twice. `push` is now
  limited to `main`, and a test fails when a workflow drops that limit.
- Let the Claude reviewer run tests through the PowerShell tool on Windows. Claude Code
  offers a PowerShell tool beside Bash there, and `claude_review_companion.py` allowed
  `python3 -m unittest` with a `Bash(...)` rule only, so a reviewer that picked PowerShell
  was denied and judged from records instead of a run. On Windows the reviewer now also
  gets `PowerShell(python3 -m unittest:*)`; macOS and Linux are unchanged.
- Drop the removed `avatar` plugin from `scripts/tests/test_ci_workflows.py` and from the handoff packet producer contract (`scripts/handoff_packet.py`, `scripts/handoff_producers.py`, `docs/HANDOFF_PACKET.md`, and `README.md`).
- Put the blueprint in one place. `docs/BLUEPRINT.md` now opens with the goal, a table of the seven
  layers the code is divided into, and what the code does not say about itself: why the shared
  modules live in `hooks/`, and why `close_work.py` and the driver import each other. The existing
  diagrams follow as the record layer's drawings.
- Show folder cards in the session-start text. A planned card kept as `W-…/_story.md` or
  `_epic.md` never appeared under `### Selected backlog`, and the lifecycle view reported
  `planned — none` and left folder cards out of the archive count, because both views
  skipped every file whose name starts with an underscore.
- Count an open observation's age from the local date. The session-start text compared the
  hand-written `opened:` date with the UTC date, so an observation opened in the morning east
  of Greenwich read `open -1d`.
- List the `SubagentStop` hook in the README. The hook list named four events while
  `hooks/hooks.json` registers five.
- Stop putting `## Retrospective` and `## Promotion decision` on work cards. The retrospective
  file already owns both, and more than half of recent cards left the two sections empty.
  New and newly started cards no longer get them; existing cards are not rewritten.
- Add `register_work.py --maintenance` for work that restores something that worked before.
  The card asks what broke and how it stands again, carries `maintenance: true`, and omits
  `## User value`, `## Risks`, `## Next action`, and `## Related truth`. The flag is refused
  with `--milestone` and for an epic. The `stage-work` skill now starts by telling maintenance
  from achievement with one question and asks maintenance two questions instead of three.
- Shrink what `close_work.py` writes on the card. Command output and the reviewer's
  reasons made up 43% of the lines of closed cards. A close now adds one line naming the
  checks that passed and one line per review with each criterion's verdict; output and
  reasons stay in the uncommitted work log. A review at close that rejects the work now
  leaves its line on the still-open card, so the repository alone shows how often a
  review sent work back. Cards archived earlier are not rewritten, and reviews the
  drivers run between rounds are still recorded in the work log only.
- Add `close_work.py --archive`, which archives a top-level item in the same command that
  closes it. Closing and archiving by hand took two record-only commits and usually two pull
  requests per card; with the flag the close and the archive land in one commit beside the
  work. The flag is refused for an item nested under an epic or a story before any check runs,
  a failing check or review archives nothing, and an archive failure after a successful close
  exits non-zero and names `archive_work.py` as the next step. The drivers still close without
  it, because their landing step commits the closed card from `work/current/`.
- `manage_roadmap.py` no longer hands out a theme, milestone, or chain-decision id that a started
  card's `reserved_ids:` holds for a sub-session or that a record on another local or
  remote-tracking branch already uses (W-00000398). It counted only its own checkout's roadmap and
  decision records plus remote reservations; it now counts the same used numbers
  `stage_record_ids.py` does.

## 0.67.0 — 2026-11-20

- Let the Claude reviewer write its verdict file on Windows. `claude_review_companion.py`
  allowed the write with the rule `Edit(/C:/dir/verdict.json)`, which matches nothing, so
  the reviewer's write was denied and close reported a missing verdict file. The rule is
  now `Edit(//c/dir/verdict.json)`, the spelling Claude Code matches a Windows path by.
- Add `scripts/run_review.py`, so a review command needs no shell syntax. A command that
  captured the reviewer's output and appended it to the work log had to be written as
  `OUT=$(...); STATUS=$?; printf ... >> "$STAGE_WORK_LOG_PATH"`, which `cmd.exe` cannot run,
  so a project with one settings file for every platform could not close a reviewed card on
  Windows. The script runs the reviewer without a shell, appends its output as a
  `### Reviewer report`, exits with the reviewer's status, and expands `$STAGE_NAME` in the
  arguments itself, because `cmd.exe` does not. `docs/SCHEMA_V4.md` and the settings template
  describe the portable form.
- Run the hooks with `python` on Windows. A python.org install ships `python.exe` and no
  `python3.exe`, and Claude Code treats a hook that cannot start as a non-blocking error, so
  every Stage gate was silently off on such a machine. Each hook command now selects `python`
  when `OS` is `Windows_NT` and `python3` everywhere else.
- Read child-process output as UTF-8 in the tests too. On Windows in Korean (cp949), 55 test calls
  that ran a Stage CLI or `git` decoded its output with the locale, raised `UnicodeDecodeError` in
  the reader thread, and then failed with a `TypeError` on the lost output, hiding the real
  result. English-locale CI decoded with cp1252, garbled the text without an error, and passed.
  Those calls now pass `encoding="utf-8", errors="replace"`, and the encoding test now reads test
  files as well; a call that must decode with the locale says so in a comment.

## 0.66.6 — 2026-11-18

- Read child-process output as UTF-8 whatever the host locale is. On Windows in Korean (cp949),
  `close_work.py` ran a check that printed UTF-8 Korean, its `subprocess` reader thread raised
  `UnicodeDecodeError`, and the check's output was lost from the card's evidence. Every text-mode
  `subprocess` call in the plugin (close_work, the drivers, the migrations, the handoff readers,
  and the hooks) now passes `encoding="utf-8", errors="replace"`, and a test fails when a new
  text-mode call leaves the encoding out.
- Give a card a free retrospective number when `R-<card number>` already belongs to another card.
  A project that numbered retrospectives in sequence before Stage derived them from the card could
  not close an older card: `--allocate-retrospective` and the driver stopped with "retrospective
  R-00000040 is already archived for W-00000066, not W-00000040". The owner already has its
  retrospective and never needs its own number, so allocation now tries `R-<owner number>` next and
  follows owners until a number is free. It still never counts records, so parallel worktrees
  cannot pick the same number. A retrospective the card's `retrospective_ref` already names is
  reused.

## 0.66.5 — 2026-11-17

- `register_work.py` and `start_work.py` keep every `--scope` they receive. A repeated `--scope`
  used to replace the earlier ones without a warning, so a card registered with one path per flag
  recorded only the last path.

## 0.66.4 — 2026-11-17

- Follow a `cd` through a same-command variable and along an `&&` chain when reading write and
  delete targets: with no open card, `S=/tmp/x && mkdir -p $S/sub && cd $S/sub && sed -i … f.md`
  was refused as a write to `<project>/f.md`. A leading variable in a `cd`, `pushd`, or `mkdir`
  operand is now expanded like a target, and a `cd` joined only by `&&` counts as taken for the
  rest of its chain; the earlier folder comes back when the chain ends or meets `||`, `|`, or `&`.
  An operand the hook cannot expand still leaves the shell where it was. The `.stage` delete gate
  is unchanged.

## 0.66.3 — 2026-11-16

- Read a relative shell write target from the folder the shell starts in: with no open card and
  the shell sitting in a folder outside the project, `sed -i '' s/a/b/ MEMORY.md` was refused as a
  write to `<project>/MEMORY.md`, because write and delete targets were always read from the
  project folder. They now start at the hook's `cwd` when it names an existing folder; a missing or
  nonexistent `cwd` keeps the project folder, so the gate stays closed there.

## 0.66.2 — 2026-11-16

- Let the registration gate expand a same-command variable before judging a shell target: with
  no open card, `S=/tmp/x && cat > "$S/a.md"` was refused as a write to the workspace path
  `$S/a.md`. A variable the hook cannot expand still keeps its target, so the gate fails closed.
- Warn when an open observation or question and its live index disagree (`RECORD_LIVE001`: a
  record with no index line, which `close_record.py` cannot close and session start keeps
  listing; `RECORD_LIVE002`: an index line with no open record). Proposals already get this
  check both ways from `PROPOSAL001`/`PROPOSAL002`.
- Spell out the order for writing a promotion after the close: `close_work.py` and the
  `stage-retrospective` skill now say to close with `deferred`, then set `promotion: approved`
  with the `promotes:` paths, create each intent, write the paths, and record `promoted`. The
  message used to say only "close with `deferred`", and the promotion gate refuses an intent for a
  card that says `deferred`. Behavior is unchanged.

## 0.66.1 — 2026-11-16

- State the inline-interpreter rule at session start: the Stage context now says in one line that
  a shell command running inline code (`python -c`, `node -e`, `bash -c`, or an interpreter
  heredoc) and mentioning `.stage` is refused, and names Write/Edit or a script file as the way
  through. A session used to learn this only from the denial. The gate and its message are
  unchanged.
- Expand a same-command variable in the scope report after a `cd` too: `cd src && S=/tmp/x &&
  cat > "$S/a.md"` no longer reports `src/$S/a.md` as a project file. The shell parser anchors
  the operand at the folder `cd` entered, so the variable did not lead the target any more. An
  absolute value replaces that folder and a relative one stays under it; a variable in the middle
  of an operand is left as written. The gates are unchanged.

## 0.66.0 — 2026-11-15

- Let a project name model and effort tiers in settings (`model_tiers`, cheapest first, with each
  venue's own model and effort values) and route work kinds and scales to them (`tier_routing`).
  `register_work.py` records the routed tier, or one passed with `--tier`, in a card's `tier:`
  field, and `start_work.py` fills it on cards captured without one. The v4 project template ships
  Claude-only tiers; a project without `model_tiers` behaves as before.
- Export the card tier's model and effort to driver commands as `STAGE_MODEL` and `STAGE_EFFORT`:
  executors get their own venue's values, and the independent reviewer and the `close_work.py`
  close review get the reviewer venue's values, so a command can write `--model "$STAGE_MODEL"`
  instead of a fixed model. Each round's work log records what each role received and whether its
  command reads the variables.
- Keep Claude Code `Agent` calls on the current card's tier: the hook fills a missing `model` or
  `effort` from the tier, denies a costlier model unless the description gives
  `[over-tier: <reason>]`, and records what each call requested and, through a new `SubagentStop`
  hook, the model and effort every subagent actually ran with, foreground or background, under
  `.stage/.runtime/model-usage/`. Subagents no longer silently inherit the parent session's model
  when a project declares `model_tiers`.
- Audit model tiers (`TIER001`–`TIER005`): invalid tier settings and undeclared card tiers are
  errors, and a current card whose latest driver round or subagents ran on other model or effort
  values than its tier gives, or whose command ignores the variables, gets a warning naming the
  card and both values.
- Report a scope crossing only when a write lands inside the workspace: writes to notes, home
  files, and other folders outside the project no longer trigger the crossing line and the full
  work context. A shell target such as `"$S"` now expands from `S=…` assigned earlier in the same
  command, so a scratch copy named through a variable is no longer reported as a project path.
  `cd ../other-repo && git add … && git commit` (or `git -C <dir>`) no longer reports the other
  repository's files as project files. The commit and `.stage` gates are unchanged.

## 0.65.0 — 2026-11-04

- Keep Python 3.9 covered in the Stage, Avatar, and Plainly CI on Ubuntu by running that one
  combination on `ubuntu-24.04`, since `ubuntu-latest` (26.04) no longer ships 3.9, with a test
  that pins every workflow's os and Python combinations.
- Leave POSIX device paths such as `/dev/null` out of scope-crossing reports on Windows too, where
  they have no drive and the shell parser anchors them as `<drive>:\dev\null`; only known device
  names count, so a workspace under `C:\dev\` is unaffected.
- Ask every project review command, and the v4 template's review guidance, to say in a criterion's
  reason which command the reviewer ran and what it showed, or that it did not run it, when the
  criterion asks for a run or an observed behavior.
- Refuse to start the next supervised round while files a failed review wrote are still changed,
  so the item commit cannot take them in unreviewed; restoring them, or accepting them with
  `--reset-attempts`, lets the round run.
- Drop one leading list marker (`- `, `* `, `+ `) from each `--completion-criteria` value when
  creating a milestone, so a criterion passed as a list item is not recorded as `- - …`.
- Run the interrupted role's venue reaper before `drive.py --reset-attempts` resets an item, so a
  job left running by a stopped driver cannot append its report to the next round.
- Count records that name their id only in the title heading, such as proposals, in
  `stage_record_ids.py`, both in the checkout and on other branches, so it no longer offers an id
  that an archived proposal already uses.
## 0.64.0 — 2026-11-01

- Stop reporting paths a call does not change as scope crossings: the hook envelope's
  `transcript_path`, discarded output such as `/dev/null`, and files in the OS temporary folder,
  including shell targets like `"$TMPDIR/x"` once the hook expands the variable. Project files and
  other paths outside scope are still reported, and the `.stage` gates are unchanged.
- Fail any review that changes a repository file other than its verdict: a Claude reviewer's
  permission rules stop its own writes but not those of code `python3 -m unittest` runs, and a
  Codex reviewer may write directly, so `close_work.py` and the supervised driver compare the
  repository around every review command, remove the verdict, and name the changed paths, which
  stay in place. The project's Claude reviewer command now runs through
  `claude_review_companion.py`, and the v4 template says review commands are checked.

## 0.63.5 — 2026-11-01

- Accept planned work cards in state records' `work_items` links while still reporting missing
  cards as `STATE001`.
- Judge a Claude Code session that entered a linked worktree of the same repository by that
  worktree: the hook payload `cwd` follows the session while `CLAUDE_PROJECT_DIR` stays on the
  starting checkout, so the worktree's `.stage/` stays ungoverned and its own open work opens the
  registration gate. Only a session started in the main checkout moves: a root the driver pinned
  (`PROJECT_ROOT` or `STAGE_PROJECT_ROOT` set), a session started in a worktree, Codex hooks, and
  other repositories keep their root.
- Pin the project's six Codex driver commands to `gpt-6-astra` at high effort so they do not use
  the home default, and let the close-time review profiles write their verdict files.
- Ask reviewers to name the kind of input behind a failed criterion and executors to fix that whole
  kind, so driver rounds stop spending the attempt cap on one quoted example at a time.
- Carry every non-record file in an archived card folder, at any depth, into the archive byte for
  byte instead of deleting it with the folder.
- Record every criterion of the passing review verdict, with its reason, in the card's
  `## Verification` at close, because the work log and verdict file are not committed.
- Give close reviews their own `--review-timeout` (default 3600 seconds) so a high-effort review
  no longer fails at the 900-second per-check budget; the driver keeps its single bound.
- Copy the latest executor report's decisions and undone work onto the card's `## Progress` at
  close, require both fields in every report, and ask executors to restate decisions still in
  effect, so executor choices outlive the uncommitted work log.
- Add `stage/scripts/codex_companion.py`, which finds the installed Codex companion script at run time,
  and route this project's seven Codex commands through it instead of a path fixed to one home
  directory and plugin version.
- Add `stage/scripts/import_executor_report.py`, which moves an executor report from a commit body
  into the work log, joins fields the body wrapped, and refuses reports that fail the contract.
- Count record ids on every local and remote-tracking branch: `register_work.py` no longer allocates
  or accepts a W id another branch already uses, and `stage/scripts/stage_record_ids.py` names the
  next free DE, O, or other id the same way.
- Record where a card runs in a new `environment:` field and declare per-environment venues in
  `environment_venues`, so cloud-run cards no longer need one venue exception decision each; add
  `operations/cloud-execution.md` and `stage/scripts/claude_review_companion.py` for the procedure.
- Name the branch that already uses an id when refusing a planned-card registration too.
- Refuse to close with a promotion record the audit would reject (WORK027): close_work.py and the
  audit now share one check, so `approved` or a `promoted` without existing paths cannot close.
- Give the project's claude reviewer and the cloud stand-in only the permissions a review needs: write
  the verdict file, read the changed-path folder, and run unittest, without project-file edits.
- Drop the reviewer's inert `Write(path)` rule; Claude Code governs file writes through `Edit(path)` rules.
- Reject and restore a driver attempt whose executor changed the card's close-owned fields (`status`,
  `verification`, `review`, `retrospective`, `retrospective_ref`), and say so in the executor contract.
- Let unattended driver closes use close_work's longer review budget, capped by the remaining wall
  clock, and size the outer close bound to cover every check plus the review.
- Refresh the pending-decision index after archiving, so a decision the archived card owns but does not
  consume points at the archived card instead of failing the audit.
- Validate review verdicts with one rule set shared by close_work.py and the driver.
- Let `import_executor_report.py` take one `--commit` per attempt and check a cumulative report
  against every path those commits changed.
- Treat service usage-limit messages as infrastructure failures, so a reviewer or executor that stops
  on a usage limit without doing the work does not spend a driver attempt.
- Run a full review instead of a narrow re-review when the card's success criteria changed since the
  last verdict, so an added criterion is neither rejected nor left unjudged.
- Make `drive.py --reset-attempts` remove the previous review verdict and its criteria digest, so the
  redesigned card's next round gets a full review, and drop executor changed paths the person
  reverted while keeping those still changed from the item base, which the item commit includes.

## 0.63.4 — 2026-10-11

- Show one scope-boundary line to the user while sending the full work context to the agent through
  `PreToolUse.additionalContext`.

## 0.63.3 — 2026-10-07

- Compare the two remaining driver-test path assertions after resolving Windows path aliases and separators.

## 0.63.2 — 2026-10-07

### Fixed

- Preserve CRLF record bytes when closing and reopening records, print audit paths with forward slashes, and emit escalation messages through UTF-8 output pipes.
- Run the driver test fixtures through Windows shells without splitting multiline Python, and compare equivalent Windows paths after resolving them.

## 0.63.1 — 2026-10-07

### Fixed

- Keep record scan order consistent on Windows, macOS, and Linux, and make the audit fixture select duplicate IDs deterministically.

## 0.63.0 — 2026-10-07

- Add explicit handoff packets with live criteria, purpose chains, source checks, and prior result evidence.

## 0.62.0 — 2026-09-10

- Print the `PreToolUse` purpose context only when the call carries a signal: a denial, or a write
  or commit that leaves the leaf scope. An allowed call that crosses nothing now returns empty
  output. The context used to print on every tool call, so a session's screen filled with scope and
  purpose lines and the one call that actually crossed a boundary was buried in them.

- Extend the driver's repository-quiet rule to the state the checkout is in before a step starts,
  and name what a violation costs. The rule previously covered only edits made while a step ran and
  described the hazard as shared process-wide state; it now requires a clean working tree at launch
  and says the whole attempt is discarded when the executor's reported change paths disagree with
  what the driver observes.

- Derive every retrospective ID directly from its work item ID, without scanning local records for
  a free number. Driver and manual retrospective creation now stop with the blocking owner when the
  deterministic ID is occupied instead of choosing a fallback that can collide across worktrees.

- Require a decision that fixes something executable to build its losing option once, on a real
  input, before the record is written, and to record what came out under `## Chosen direction`.
  The step fires only when the options differ in what they produce on some input and one run makes
  that difference visible, so decisions settled by counting are left alone.

- Tell new sessions how to execute work after venue routing: spawn a teammate agent for
  `claude`-venue work, hand `codex`-venue work to the driver, and open the named project procedure
  for the full instructions.

- Record when an unattended executor widens its work card's `scope`, while keeping the scope read
  before execution as that round's commit boundary. A scope-only widening is no longer mistaken for
  the executor rejecting the card, and the executor contract now leaves widening to a human.

- Preserve every milestone completion criterion when `--completion-criteria` is repeated, and
  store the supplied values as an ordered Markdown list instead of silently keeping only the last.

- List every project-owned `.stage/operations/` file at session start beside the other project
  instruction sources. The payload carries sorted paths and a direction to read applicable files,
  never copied rule bodies, so newly added rules become discoverable without creating stale copies
  inside an existing session.

- Name the `.stage/operations/` rule files a `land_run.py` merge carried, so a session that read
  them earlier does not keep working from the version it remembers. Only those files are named:
  host instruction files like `CLAUDE.md` are outside what a landing may carry, and the wording
  says so rather than implying wider coverage.

- Let unattended item commits continue when a declared path was never created. The driver now
  keeps paths that exist or select tracked files, records omitted paths in the shared work log,
  and still stages whole-directory deletions.

- Add `land_run.py` to bring one completed leaf run into the project checkout in one guarded
  command. It preserves the ignored run log, records the work item and source branch in both the
  run and merge commits, accepts only declared scope plus the target-and-ancestor lifecycle
  records and registry-derived indexes, aborts conflicts before a merge commit, and reuses the
  parallel driver's cleanup contract. The Claude teammate procedure now declares
  `stage/teammate/<card>-<name>` branches and points successful runs at this command.

- Give session start an `### Open observations` list derived from the observation records
  themselves: every open record, newest first, one bounded line carrying its ID, title, and how
  many days it has been open. It replaces the character-capped dump of the observation index,
  which cut its tail — and the tail is always the newest records, so the problem written down
  yesterday was the one nobody saw today. The list is uncapped by count and never carries a record
  body, so it stays complete without growing the payload. Observations declare `opened:` in
  frontmatter; a record without it still lists, marked `(open ?)`. Filesystem timestamps cannot
  serve here — a fresh clone or a worktree checkout stamps every record with today.

- Close the record a decision answered in the same pass that promotes the decision. Nothing in the
  harness notices when the two disagree — the audit checks links, not whether a `## Next action`
  has gone false — so the record keeps asking for a decision that already stands, and the next
  reader registers a card for work that shipped. That happened one day after a promotion here.

- Extend the stale-premise check to observations that call for an artifact rather than a change.
  The existing rule says to run the behavior once, which catches a premise that stopped being true
  in code. A decision record, a document, or a command has no behavior to run: it can already
  exist, promoted and superseding the record the observation cites, while the observation still
  reads as if nothing happened. Open the place the artifact would live before writing the card.

- Require a stored verification check to discriminate: revert the change and the check must break.
  A pass observed on a command that already passed before the change is not evidence. Pattern
  selection (`-k`, `-p`, a path glob) is where this goes wrong — the pattern can select a suite
  that never touches the changed code, or select nothing at all, which unittest reports as
  `Ran 0 tests ... OK` with exit zero. The rule asks for the confirmation when the check is
  stored, not at close, because by close the card is already resting on it.

- Say what a truncated session snippet is hiding. `Active work` and `Review candidates` are still
  read under a character cap, and the cap used to end in a bare `...`, which reads as a complete
  document. It now names how many lines are missing and which file to open for the rest.

- Split the driver into thirteen modules, one job each: reading the repository and writing to it,
  the supervised round and the unattended loop, run state, lifecycle calls, per-venue commands,
  the work log and screen output, child-process environments, the isolated worktree, reviewer
  verdicts, and work-tree queries. `drive.py` is now the entry point and nothing else — it
  validates arguments, resolves the target, checks limits, prints the plan, and hands off. No file
  exceeds 1000 lines; the largest is the unattended loop. Function bodies moved unchanged, so the
  only rewritten call is the supervised round's new signature.

- List every gate in `hooks/README.md` — what each one protects, when it fires, and the move that
  clears it. A gate was only discoverable by hitting it, and the existing prose named about half of
  them. Six hierarchy messages, the registration and commit messages, and the enum message now name
  a next step instead of only stating the violation. A test pins the gate surface so a new gate
  cannot land without a row.

- Give a retrospective a separate `## Rule candidate` section, so the sentence that binds all
  future work stops sharing a heading with the card to run next. A candidate becomes a rule on one
  of two countable tests — it happened twice, or something outside the harness had to catch it —
  and `stage-retrospective/rule-promotion.md` owns those tests, where the rule goes, and why
  amending an existing rule usually beats adding a new one. Machine-written retrospectives leave
  the section for whoever merges the run.

- Lift six rules out of the retrospectives that had been carrying them. Deciding now counts six
  kinds of site instead of code alone — the two most often missed, gates and audit rules, are
  exactly what a change that moves a record always touches. Every decision now names what would
  prove it wrong. Registering work rejects a success criterion the executor cannot reach inside
  its own scope, requires running an observation's premise rather than reading it, and forbids
  both coining a word and using your own paraphrase of the human as evidence. Driving treats an
  executor's numbers as a claim to re-count, marks measured facts as measured when briefing, and
  never asks for something to be left out of a report.

## 0.61.0 — 2026-08-07

- Write roadmap pursuit and closure decisions straight into
  `official/decisions/records/`, and add their row to the official decision index in the same
  command. These decisions are settled the moment the command validates the transition and
  writes them, so no one has to remember to carry them out of the pending drawer, and the
  pending decision table now lists only decisions that are genuinely waiting.

- Audit a milestone closure's frozen work-card basis on every run (`ROADMAP010`). The check
  used to run only when a person promoted the closure record; that step no longer exists, so a
  card whose `terminal_disposition` drifts after closure is now caught by the audit instead.

- Derive unattended driver retrospective IDs from their work item IDs, so isolated parallel runs
  cannot select the same retrospective number. Refuse an occupied ID owned by another work item
  instead of silently moving to the next free number.

- Always include the active work card in unattended executor commits. When an executor changes
  only that card, both supervised and unattended runs now record the result as a rejection, keep
  the attempt available, skip acceptance and review, and hand the decision to a person instead of
  escalating a commit failure.

## 0.60.0 — 2026-08-06

- Let the parallel driver pass `--unattended` to every selected card without creating a second
  layer of worktrees. Scope-overlap checks still run before any driver starts, supervised runs keep
  their existing worktree flow, and unattended cleanup reports that the parallel command created
  nothing to remove.

- State in the driver skill where a command's time limit comes from, so an operator can see it
  before a large card is truncated rather than after: the derivation from the card's declared size,
  the conditions that call for an explicit `--timeout`, and what a truncated round costs. Correct
  the same derivation in the schema contract and the `--timeout` help text, which both still
  described the superseded leaf-count-only formula, and correct the unattended wall-clock floor's
  baseline in the skill.

## 0.59.0 — 2026-08-06

- Pin the audit's fail-closed behavior when the same consumed venue-exception decision remains in
  both the pending drawer and the decision archive.

- Keep the Stage guard tests independent of the shell that starts them by clearing inherited
  project and work-item bindings before their fixtures run. A direct test-file discovery now uses
  the same shared environment sanitizer as the full hook suite.

- Resume an interrupted supervised driver with `--resume`: a completed executor checkpoint skips
  straight to acceptance and independent review, while a reviewer checkpoint restarts only the
  independent review. Refuse either shortcut when repository state changed after the checkpoint,
  and make `--reset-attempts` target the item carrying the interrupted role instead of the next
  ready item.

- Let a supervised driver recover work completed by a truncated executor: when the repository is
  unchanged, passing acceptance now counts as progress and still proceeds to independent review,
  while failed acceptance still blocks. Derive the default command timeout from the largest of the
  target card's declared scope, success criteria, and unfinished child count so only small cards use
  the 900-second floor.

- Point the initialization skill's manual fallback at the template tree the helper actually
  deploys. It named the previous topology, so a `.stage/` built by hand from it carried that
  topology's schema marker and every mutation gate refused it. The same sentence now records why
  the older tree remains — the audit and the migration still read it for unmigrated projects — and the
  required-structure block lists the decision, state, and proposal archive containers it omitted.

- Make `archive_work.py --all-completed` select only top-level work hierarchies, so one run
  archives each hierarchy once while still finding an independent story.

## 0.58.0 — 2026-08-06

- Refuse work registration until an agreed purpose and at least one user-observable success
  criterion are supplied, write every supplied criterion into planned and current cards, and make
  the audit reject either answer when it is empty on planned or current work. Report the same
  omissions as non-blocking warnings on archived work, including during schema-v5 migration.

- Draw out what the human wants to achieve before judging how large the work is: registration now
  opens with a procedure that keeps asking until the purpose, the achievement it reaches, and the
  finish line are all answered without invention, and moves scale, kind, scope, and criteria after
  that agreement. An upstream document confirms a purpose rather than supplying one, so the case
  where none exists no longer leaves the answer to be inferred from repository records.

## 0.57.0 — 2026-08-04

- Move one-item venue exceptions into the decision archive when their work hierarchy is archived,
  provide a one-time drain for exceptions whose work was archived earlier, reject reuse as already
  consumed, and keep both decision indexes in sync. The pending-decision table now omits the
  redundant Effect column, and the audit checks decision, proposal, and state archive indexes in
  both directions.

- Close and reopen observations, questions, and proposals with one command that moves the record,
  records the reason and proposal outcome, and updates both indexes as one recoverable transaction.
  Extend archive intents to the exact decision, proposal, and state archive records and indexes
  while keeping every other official path behind the promotion gate. The audit now asks only
  proposals still in the live drawer for a row in `proposals/index.md`, so closing one no longer
  reports the record as missing from an index it deliberately left.

- Register decision, proposal, and state archive zones as official topology, keep references to
  moved records resolvable, create routed archive templates for new projects, and make the audit
  reject observations, questions, and proposals that omit required record sections.

- Settle where a finished record lives and who moves it there: a spent one-shot pass, a settled
  proposal, and a closed observation or question each leave their live drawer for the family's
  archive zone under `official/`, so a reader judges by location instead of opening the file.

- Keep answered question records out of the session's open-question view when references prevent
  moving them, using the existing `answered` token at the start of the record's Status section.

- Show each open milestone's completion criteria before top-level work registration and ask
  whether the proposed work moves one of them, while retaining the count-only CLI for existing
  callers.

- Keep new-project driver instructions safe to copy into shell-executed command strings by
  removing every backtick from the distributed settings template and checking the whole file.

- Make work registration pair every included outcome with a success criterion before confirmation,
  so a card cannot permit a result that its reviewer was never asked to judge.

- Make work registration count affected entry paths, lifecycle changes, replaced responsibilities,
  and durable results before confirmation, then fold the findings into the existing scope, risks,
  and success criteria instead of adding another card field.

- Keep repository-specific driver commands from losing prompt terms to shell command substitution
  by removing backtick quoting and checking every configured executor, reviewer, and review-strength
  command in the project settings regression test.

- Run unattended drivers in per-run Git worktrees so executor retries, cleanup, and commits cannot
  delete or absorb edits made concurrently in the human checkout. Carry only the selected
  subtree's prior driver state into the worktree, return its runtime evidence afterward, remove a
  clean worktree automatically, and retain a dirty or otherwise unremovable worktree with an exact
  recovery path.

## 0.56.0 — 2026-08-03

- Stop spending an attempt when a successful executor leaves the repository unchanged and records
  a valid report. Tell the operator that the work appears complete, keep repeated identical states
  on the existing no-progress stop path, and restore the current driver-command record when an
  executor rewrites the shared log from an otherwise intact pre-attempt snapshot. Prior log loss
  still fails before acceptance or review, but the driver now restores the lost prior record before
  rejecting it. Unattended no-change stops also record their reason and manual next action in the
  shared log.

- Make supervised driver time limits count only executor, acceptance, and reviewer command time,
  so human review and discussion between rounds cannot exhaust the next round's budget. Keep the
  unattended driver on wall-clock time, persist attempt and iteration stops before external work so
  killed rounds cannot restart forever, let an explicit attempt reset clear the interrupted target's
  stale running role while still refusing a running sibling, and treat legacy run state as having
  spent no command time.

- Generate the pending-decision index from decision records and linked work-card status, show when
  one-item venue exceptions have expired, make the audit reject stale or unfamiliar views, and
  refresh and audit the generated index whenever work closes. Escalation, roadmap transitions, and
  migration also refresh it when they change its source records.

- Stop the unattended driver from supplying `promotion: approved` on its own. It now passes the
  choice already stored on each executed card, tells executors to make that choice, and defaults
  only aggregation parents without decisions or promotion paths to `not_applicable`. Audit current
  completed cards that remain `approved` until they record `promoted`, then verify every declared
  file exists.

- Refuse `promotion: not_applicable` at close when a work item owns any decision other than a
  one-time `authorizes: venue_exception`. The person must choose a real final promotion outcome,
  while items with no decisions or only venue exceptions keep their existing close path.

- Give planned and current epic, story, and action cards the same scale-specific questions, add
  the missing user-value and planning sections to direct-current registration, reject a supplied
  purpose when it continues past one sentence, and remove the four unused Korean work-record
  overlays so record headings always come from the canonical machine-token templates. Drop the
  planned-only `priority` field when work starts so both paths produce the same current fields.

- Let commits follow the same registration rule as writes: any open work permits an
  outside-scope target, the purpose context reports that crossing, and no open work still blocks.
  Keep the independent completion gate for files owned by completed items whose verification,
  retrospective, or promotion is unfinished.

- Put purpose at the end of every tool decision, reduced to one live sentence per hierarchy level.
  Scope now signals ownership instead of authorizing writes: work with any open registration may
  cross its leaf scope, and the same hook output names the crossing and requires the executor to
  report it; governed writes with no open work remain blocked.

- Carry the executor autonomy contract into project and new-project driver settings. Executor
  prompts now distinguish needed in-scope work, needed out-of-scope work, and purpose-unneeded
  work; every report names decisions made and needed work left undone, and every reviewer prompt
  reads those fields instead of relying on code inspection to recover hidden choices.

- State what an executor may decide for itself and what it must hand back. Two failures on
  2026-07-31 shared one cause: a choice the design had left blank was made and never mentioned,
  and work the executor could not reach went unmentioned too, both found only by a reviewer
  reading code. Every decision made and every piece of needed work left undone is now reported,
  and judging the work item itself wrong means changing nothing and handing it back.

- Narrow the documentation rules to what a Stage body must contain and leave out. Five of the ten
  rules described how any sentence should read — word-by-word translation, naming before use, one
  new term per sentence, brevity — and the same rules were already stated where response style is
  decided, so a change had to be made in more than one place to hold. Nothing points at the other
  side: a project without a response-style plugin keeps every rule this document still owns.
- Return the live theme, milestone, and top-level work purpose before a session's first write to
  `.stage/` (excluding `.stage/.runtime/`) or any `CLAUDE.md`/`AGENTS.md`. The PreToolUse reminder
  runs only after existing blockers pass and before promotion intent consumption, then retains all
  active top-level work IDs in sorted order so repeating the write proceeds and changing the active
  set reminds again.
- Say what Stage is for, not only what it does. The design documents described the machinery —
  gates, lifecycle, spaces — and the one blueprint branch that reached for purpose listed
  capabilities instead. So a reader learned the rules without their reason, and an agent reading
  only the rules treats the harness as bookkeeping and fills the fields. `docs/PHILOSOPHY.md` now
  owns the reason: a stage the heroes can run wild on, but it has to have a purpose. It states who
  Stage serves and why that person needs it, why discussion is the road to a purpose rather than
  the purpose itself and that it runs between people, between a person and an agent, and between
  agents alike, that every level is an achievement differing only in size, that restoring
  what broke is maintenance and hangs from nothing while making something newly possible is an
  achievement whatever it looks like, that the promise is the purpose and not the scope, and
  that choosing where to cut the work is the design — something the harness can make visible but
  never grade. `README.md`,
  `CLAUDE.md`, and `AGENTS.md` carry the one sentence and point there; the blueprint hands over
  its mission branch.
- Say which command a card should store. Nothing told the writer, so cards stored the whole test
  suite, and the driver paid that cost on every round — twice over when a review sent the work
  back. A card now stores the smallest command that fails when its own result breaks, and the full
  suite runs once at the finish, where `close_work.py` already runs the stored commands together
  with every check passed to it. The trade is stated where the rule is: a narrow command watches
  nothing but this card, so breakage elsewhere surfaces only at close — still before the human
  commits.
- Carry out a rejection. Rejecting a planned card is a human decision that ends the work, and
  nothing could act on it: the archiver looked only in current work, the archive intent could not
  resolve a planned card, editing the card at its archive location demanded the archived status it
  was on the way to receiving, and starting a rejected card is invalid by design. So a rejected
  card sat in the planned index with no exit. Archiving now reaches planned hierarchies, asks for
  no retrospective from work that never started — its card body owns the rejection reason — and
  drops the planned-index row. The audit grants the same narrow exemption, so the archived card no
  longer reports a missing retrospective or the lifecycle fields a planned card never had. Current
  rejected work still needs its completed retrospective, and a promotion intent still cannot name
  a planned card.
- State who reads a Stage document and at what level. The writing rules said only what not to
  write, so the writer picked the audience, and bodies came out readable only to someone who had
  already read the code. The rules now name a reader who has never opened the codebase, list what
  that reader does and does not know, and carve out the terms whose meaning another location owns.
  Four rules follow from the reader: write at that level, name a thing before using its name, one
  new term per sentence, and never buy brevity by dropping a step. A fifth rejects a word
  assembled by translating an English term piece by piece, in every language a body uses.
- Extend safe guidance refresh and drift comparison from empty tables to empty list containers,
  preserving each bullet with its indented continuation lines, skipping project documents that
  lack the declared container, and refusing every combination of multiple empty containers.
- Document what a work item's `decision_refs` holds: the decision records that item settled, not
  the ones it obeys. The audit already enforced the direction, but nothing said so, so cards were
  written against a rule nobody had stated — including one project left with an audit error it
  could not resolve. The docs now also give the reason the link stays one-to-one: a venue
  exception identifies the single item it authorized through exactly that back-link.

- Pin all project driver executor and review commands to their existing models, expose the same
  eight command positions in new-project settings, and record each supervised or unattended
  round's exact executor and reviewer commands in its shared work log.
- Require a work card's title to name the work as an action. Titles written as the finished state
  ("the docs state what the field holds") read as settled facts, so a reader seeing only the title
  cannot tell that anything is still pending; the outcome belongs in `## Purpose` instead.
- State the four questions a work card must answer — what it does, why now, what it achieves, and
  when it is finished — and which section owns each. A card missing any of them is a note, and
  whoever picks it up invents the missing answer; capturing for later does not exempt it.
- Narrow supervised review retries to previously failed criteria and paths changed since the prior
  verdict, merge reviewed results with explicit round provenance, and retain full review when no
  usable prior verdict exists and at close time.

## 0.55.1 — 2026-07-30

- Allow archive intents to reopen schema-v5 epic, story, and action records by deriving
  work-item identity from each hierarchical record path while preserving flat archive paths.
- Skip default guidance replacement when a no-table project document contains lines absent from
  its localized template, while retaining explicit replacement and byte-exact template prose
  around preserved rows in empty-table documents.
- Capture the v4-to-v5 audit baseline immediately after flat work cards enter the v5
  hierarchy so pre-existing card debt remains visible without blocking migration, while
  defects introduced by later migration steps still fail closed.

## 0.55.0 — 2026-07-30

- Reap timed-out parallel work through the persisted executor or reviewer role instead of
  inferring it from report headings, while reporting the legacy log-inference fallback when
  older run state has no active role.
- Sanitize inherited host-project and Stage work-item bindings in hook test helpers so the hook
  and script suites stay hermetic inside agent sessions.
- Keep supervised executor, acceptance, and reviewer infrastructure failures from spending a work
  attempt, using the same transport and tool-failure classification as unattended execution while
  continuing to count substantive executor, acceptance, and review failures.
- Record operator-recovery preflight skips in the selected leaf's shared work log while leaving
  successful, absent, and explicitly disabled venue checks unrecorded.
- Add a reason-required driver command to reset a corrected leaf's attempt counter,
  fingerprint, and wall-clock start, refuse resets during active executor or reviewer turns,
  and record the reason in the leaf's shared work log.
- Bind executor, reviewer, venue preflight, and close-work subprocess project environments to the
  target `--project-root` so inherited checkout variables cannot redirect session hooks, while
  removing those host project bindings from hermetic acceptance checks so spawned-hook tests stay
  isolated from the driver session.
- Require one top-level archive-index row per hierarchy move unit without requiring nested rows,
  preserve valid legacy nested entries, and verify that hierarchy archiving audits at zero errors.
- Reject retired flat work cards at lifecycle roots before allowing root-level indexes, READMEs,
  and templates through the hierarchy gate.
- Describe review approval as the reviewer-owned JSON verdict everywhere the contract is
  explained, state that a reviewer infrastructure failure retries free only while the verdict file
  holds no review result, and separate what a failed verdict starts in unattended mode from what it
  hands to the human in supervised mode.
- Derive the default per-command driver timeout from unfinished subtree leaves with a 900-second
  floor, run optional venue preflights before attempt state or executors, distinguish missing
  checks from explicit `null`, provide an operator recovery bypass, and persist the currently
  running executor or reviewer role for timeout cleanup.
- Take criterion-by-criterion review approval from a reviewer-owned JSON file, preserve prose only
  for human review, carry failed criteria into reasoned executor dispositions in every driver
  mode, state every fail-closed schema condition in review prompts, count malformed verdicts as
  review failures even when prose resembles an infrastructure failure, and document the same
  contract in new-project templates.
- Reap timed-out parallel turns through the active role's venue, preserve uncommitted worktrees by
  default, clean up retained branch-only failures, and compare descendant and rewrite-capable
  changelog scopes before starting parallel cards.
- Reject parallel card batches with overlapping declared scopes before creating any worktree,
  report every conflicting card pair and path, exempt append-only changelog entries, and provide
  an explicit reported override.
- Bound parallel Stage drivers by worker count and per-driver timeout, preserve and verify hook
  project roots, reject dirty or missing-card starts, and provide cleanup that verifies Git
  worktree ownership and preserves unmerged commits.
- Warn that timed-out drivers may leave external jobs writing, run the work item's venue reaper
  when configured, and refuse to describe absent or unsafe cleanup targets as removed.
- Run independent Stage cards concurrently in card-named Git worktrees and branches, report the
  branch to merge for each supervised result, and remove every tree created by a failed setup.
- Move plugin version selection to an explicit release command that titles the queued changelog
  section and updates both host manifests together, while card work records entries without
  changing a running plugin's version.
- Reopen the Unreleased section after each release, preserve host-manifest formatting during the
  version update, and scope the shared release procedure around package-specific version SSOTs.

## 0.54.4 — 2026-07-29

- Accumulate only paths observed during executor turns so human changes committed between retries
  do not become executor claims, while retaining earlier executor output across supervised and
  unattended attempts.
- Keep the bundled executor-prompt test inside the plugin tree instead of reading operator
  settings from the plugin's parent directory.

## 0.54.3 — 2026-07-29

- Compare executor path reports with cumulative card changes from the item's base commit, exclude
  the driver-owned shared log from that comparison, and align executor prompts with ancestor-card
  context and cumulative reporting.

## 0.54.2 — 2026-07-29

- Exclude lifecycle-root Markdown surfaces such as work indexes and templates from hierarchical
  card-shape enforcement while preserving nested story and action parent gates.

## 0.54.1 — 2026-07-29

- Compare post-migration audit findings with the pre-migration baseline so existing project debt
  remains visible without blocking the schema move.
- Bind abort to the active migration transaction, ignore unrelated historical journals, and
  remove completed journals after a successful migration.
- Limit maintenance-marker locking to governed paths in the migrating project and its `.stage/`
  tree so excluded scratchpads and other repositories remain writable.

## 0.54.0 — 2026-07-29

- Activate schema v5 as the only runtime work-card shape and remove the schema-v4 flat-card
  scanner branch.
- Add a fail-closed v4-to-v5 migration with exact abort, parent-chain placement, retrospective
  relocation, actual-path index rewrites, and marker-last schema activation.
- Chain v3 projects through the existing responsibility migration into v5 without leaving
  `parent` frontmatter, while keeping retired B-card scanning migration-only.
- Migrate the repository's work archive and live cards into epic/story/action folders, refresh
  schema-v5 guidance, and document the current contract.

## 0.53.0 — 2026-07-29

- Drive epic and story targets through runnable descendant actions, pass each executor the
  root-first ancestor-card chain, and scale global iteration and time ceilings to the unfinished
  leaf count.
- Block an action's story at the attempt cap, skip that story's remaining actions while continuing
  sibling stories, and route the human response through an explicit re-decomposition decision.
- Preserve descendant scopes and rejected branches when starting a hierarchy, refuse to erase a
  deferred descendant, and exclude lifecycle index files from completion-gate inputs.
- Close nested records with their exact index links, archive a top-level hierarchy and all of its
  retrospectives as one move unit, and render current work as an epic/story/action context tree.
- Align hierarchy audit wording, settings guidance, lifecycle documentation, and all Stage skills
  with the execution, closure, and archive contracts.

## 0.52.0 — 2026-07-28

- Make work registration start with an explicit epic, story, or action scale, reject top-level
  actions with story-first guidance, and place nested records by folder path without `parent`
  frontmatter.
- Move a planned top-level epic or independent story directory as one unit when work starts.
- Derive hierarchy and completion gates from folder placement, including planned records, and ask
  the milestone question whenever top-level work is established even when no milestone is open.
- Require an explicit work scale, preserve valued legacy parents and rejected descendants during
  start, index preserved rejected descendants for review, and audit hierarchical work paths and
  nested index links without temporary error allowances.

## 0.51.0 — 2026-07-28

- Add the schema-v5 epic/story/action path and template contract while leaving schema-v4
  activation unchanged until the dedicated migration moves existing work hierarchies.
- Make record recursion a filesystem-boundary policy, resolve nested records by frontmatter ID,
  and expose each top-level epic or independent story as the lifecycle move unit.
- Remove `parent` from action templates and add localized `_epic.md` and `_story.md` templates.
- Keep record path resolution independent of the process working directory: a relative root now
  composes a path instead of searching the tree it happens to be standing in.

## 0.50.0 — 2026-07-28

- Centralize Stage record scans and ID-to-Markdown path construction behind one filesystem
  boundary without changing the current flat card layout.

## 0.49.2 — 2026-07-27

- Align the unattended driver documentation with the five contract layers now in the code: the
  shared work log, claim-versus-observation checking, failure records, reviewer feedback carried
  into the next round with explicit dispositions, uncommitted handoff at the cap, and turn reaping.

## 0.49.1 — 2026-07-27

- Let a venue set its `reapers` entry to `null` when its synchronous command cannot leave a job
  behind, while continuing to warn when the venue is absent or undecided.

## 0.49.0 — 2026-07-27

- Carry each failed card criterion from the shared reviewer log into the next unattended executor
  round and require an exact accept/decline/defer disposition with a one-line reason.
- Keep one cumulative review checkpoint across rounds, retain it only after every criterion
  passes, and restore capped work as uncommitted files for human handoff.
- Retry executor and reviewer infrastructure failures without spending the per-card round-trip
  limit while preserving the global iteration, wall-clock, and reaper stops.
- Recognize executor and reviewer report markers only as Markdown heading lines, so ordinary prose
  can cite those markers without breaking approval or hiding the next round's failed criteria.

## 0.48.0 — 2026-07-27

- Add optional per-venue `reapers` commands and run them after supervised and unattended executor
  and reviewer turns, including executor failure, reviewer blocking, and attempt-cap handoff.
- Surface missing or failed turn reaping in both driver output and the card's shared work log, and
  stop before another external turn when a configured cleanup command fails.

## 0.47.0 — 2026-07-27

- Preserve driver-observed executor, reviewer, and close failure reasons and command output in each
  card's shared runtime work log across retries and escalation.
- Stage tracked `.stage` updates and explicit non-ignored untracked lifecycle paths separately, so
  ignored `.stage/.runtime` state stays outside escalation commits without requiring `git add -f`.

## 0.46.1 — 2026-07-27

- Fail closure without writing the card or indexes when a required lifecycle frontmatter field is
  missing, instead of silently reporting success after a no-op substitution.
- Give newly captured and legacy planned cards a `review` field when they start, so successful
  autonomous independent review can persist its `passed` state.

## 0.46.0 — 2026-07-27

- Give each work card one shared runtime log for executor rationale, claimed changed paths, review
  requests, and criterion-by-criterion reviewer verdicts across supervised steps and both
  close-time review seats.
- Fail before acceptance or review when an executor omits its report or its changed-path claim
  differs from the driver's repository observation, and fail closure when a reviewer omits the
  required logged verdict.
- Keep per-attempt facts in the shared log while cards retain durable lifecycle progress and
  verification evidence, preventing the same execution or review testimony from being duplicated.

## 0.45.2 — 2026-07-27

- Add a `## Where this applies` section to both decision-record templates and require the
  stage-decision skill to fill it by counting invocation sites in code, so a contract that governs
  behavior names every caller instead of the one the author happened to be reading.

## 0.45.1 — 2026-07-27

- Give both close-time reviewer paths a close-owned JSON list of paths carried by the HEAD commit,
  so autonomous and staged reviews receive the same explicit material contract.
- Make configured close-time review strengths open those committed paths directly without deriving
  review material from Git diff or index state.

## 0.45.0 — 2026-07-26

- Give supervised reviewers a driver-owned JSON list of paths changed by the executor so they open
  repository files directly instead of deriving review material from a disposable Git index.
- Stop passing the executor's isolated index to supervised review while retaining executor-side
  index isolation and support for untracked files and repositories without an index.

## 0.44.0 — 2026-07-26

- Isolate executor staging in a disposable Git index shared with review, protecting the human's
  pending commit, and fail an executor attempt whose repository state does not change.
- Make review judge the work card's criteria, separate out-of-criteria observations, and fail
  closed for every review command that exits unsuccessfully or returns no verdict. Pass the work
  card's absolute path to both supervised and close-time reviewers so each review seat applies
  that contract to the selected work.
- Let the driver target one runnable work card directly, and preserve the latest unattended
  blocking output when closure escalates for human attention.

## 0.43.16 — 2026-07-26

- Pass the closing work card's absolute path to both autonomous independent reviews and opt-in
  per-stage reviews through `STAGE_WORK_ITEM_PATH`. Acceptance and additional verification
  commands remain outside this close-time review environment contract.

## 0.43.15 — 2026-07-26

- Make every configured review command fail closed when its reviewer exits nonzero or produces
  neither a `[P1]` blocker nor an `APPROVED` verdict. A `[P1]` result still blocks, while
  `APPROVED` alone passes.
- Document that a review command unable to produce a verdict must fail with a nonzero exit code or
  a `BLOCK:` verdict.

## 0.43.14 — 2026-07-26

- Preserve the latest failed `close_work` output in unattended escalation records when acceptance
  or the independent review blocks closure. The evidence reuses the passing-close bound of the
  final 40 lines and 4000 bytes, including the omission marker, and a retry carries its latest
  close result instead of the earlier failure.
- Update the unattended-mode status to reflect that W-00000075's known code defects are closed
  while retaining the warning that no real work has completed the loop end to end.

## 0.43.13 — 2026-07-26

- Let supervised and unattended driver runs target a runnable leaf work item directly, without a
  wrapper parent. A target with any unfinished child remains a parent and is never selected
  directly, preserving existing child and subtree selection.

## 0.43.12 — 2026-07-26

- Document the post-review disposition step: stage-retrospective requires every review finding to
  carry an accept/decline/defer disposition with a recorded reason (declines included, P1
  declinable), and stage-drive explains that a BLOCK surfaces the reviewer's voice without
  deciding for the human. Rewrite stage-drive's stale `NO-PROGRESS` description to match the
  current fingerprint (tracked diff against `HEAD` plus untracked hashes) and the repository-state
  no-change failure.

## 0.43.11 — 2026-07-26

- Pass the selected work card's absolute path to the supervised independent reviewer through
  `STAGE_WORK_ITEM_PATH`. The review-command contract now separates criterion-by-criterion verdicts
  from non-blocking out-of-criteria observations and permits P1 blocking only for failed card
  success criteria.

## 0.43.10 — 2026-07-26

- Reject a successful supervised or unattended executor attempt when its repository-only
  pre/post fingerprint is identical. The failure names `close_work.py` as the explicit manual path
  for work that was already complete, while the existing acceptance-output-based `NO-PROGRESS`
  fingerprint remains unchanged.

## 0.43.9 — 2026-07-26

- Run supervised and unattended executors with a copied disposable Git index, then carry that same
  index into independent review. Executor staging no longer touches the human's real index, and the
  driver no longer restores an old snapshot over index updates made while a step is running.
- Warn operators not to edit or run repository-changing Git commands in the shared checkout while
  a driver step is active.

## 0.43.8 — 2026-07-26

- Record a passing close-time review under an explicitly labeled evidence block in the card's
  `## Verification` section, preserving the review command and clipped verdict output alongside
  verification evidence.
- Report the number of verification commands actually executed by `close_work`, including stored
  card acceptance commands as well as additional `--check` arguments.

## 0.43.7 — 2026-07-26

- Initialize a missing disposable reviewer index as empty only when the repository has no `HEAD`.
  A committed repository with no real or executor-created index now fails review preparation closed
  instead of showing the reviewer an empty diff.
- Fail progress fingerprinting closed when tracked-diff inspection cannot start or an unborn-branch
  fallback diff fails. A path outside a Git worktree remains an explicit supported state rather
  than being misreported as a Git failure.
- Preserve trailing backslashes when Windows arguments containing `cmd.exe` metacharacters require
  driver-added quotes, so the closing quote cannot be escaped into the argument.

## 0.43.6 — 2026-07-26

- Fail closed when progress fingerprinting cannot enumerate untracked files instead of silently
  omitting them and potentially reporting false `NO-PROGRESS`.
- Treat a repository with no commits and no Git index as an empty-index review case. The driver
  initializes only the disposable reviewer index and leaves the real absent index unchanged.
- Print executor evidence before reporting index snapshot or restoration failures, including when
  both operations fail, so the operator retains the executor's account of the attempt.
- Quote Windows audit-command arguments containing `cmd.exe` metacharacters as well as whitespace,
  preserving project paths containing `&`, `^`, `|`, `<`, or `>`.

## 0.43.5 — 2026-07-26

- Make unattended lifecycle bookkeeping fail closed. Failures to commit escalation, pre-close
  retry, or ancestor-aggregation records now stop the run for human handoff, matching the existing
  item-close behavior instead of continuing without durable Stage history.
- Always include the Stage audit when closing a ready parent. Parent-declared acceptance commands
  now run in addition to the audit rather than replacing it, preserving the aggregation
  verification contract.
- Join the audit command the way the running platform's shell parses it. The audit string is handed
  to a shell, so a path containing a space split into several arguments and the check failed; that
  now matters on every parent close rather than only on parents without their own acceptance. POSIX
  shells strip single quotes and `cmd.exe` does not, so each gets its own joiner rather than one
  quoting style that breaks the other. This covers spaces; a project path containing a `cmd.exe`
  metacharacter (`&`, `^`, `|`, `<`, `>`) is still unhandled and tracked as W-00000077.
- Let `close_work` merge a card's own acceptance commands. The driver had been passing a parent's
  acceptance list as extra checks, but `close_work` already merges the card's own list, so every
  parent close ran those commands twice.

## 0.43.4 — 2026-07-26

- Harden supervised review preparation after the executor exits. Failure to copy the executor's
  index into the disposable reviewer index can no longer bypass restoration of the human's
  original index; if both snapshot and restoration fail, the escalation reports both failures.
  Untracked-file discovery now fails closed even when Git returns no stderr, new untracked paths
  are frozen before acceptance commands run so verification artifacts do not enter the reviewer
  diff, and progress fingerprints cover staged and unstaged changes in repositories with an
  unborn `HEAD`.

## 0.43.3 — 2026-07-26

- Make supervised execution review and progress detection cover the executor's complete output.
  The driver snapshots and restores the real Git index around the executor, then gives the
  independent reviewer a disposable index where only executor-created untracked files are marked
  intent-to-add. Review commands using `git diff` now see new file contents without mixing
  executor staging into the human's index, including after executor failure. Progress fingerprints
  now cover staged changes, unstaged tracked changes, and hashed untracked files, preventing
  new-file-only or staged-only work from being misclassified as `NO-PROGRESS`.

## 0.43.2 — 2026-07-25

- Correct three defects a second independent review found in the `stage-drive` skill. Command
  examples no longer use `${CLAUDE_PLUGIN_ROOT}` — that variable is injected into hook commands
  only and expands to nothing in the shell that runs skill commands; per decision DE-00000031 the
  skill now locates the driver relative to its own directory (`../../scripts/drive.py`) and every
  example carries a `<driver>` placeholder for the resolved absolute path, with the Stage source
  checkout's repository path kept as the marked exception. The unattended-mode status no longer
  claims all review findings were fixed: the open defects — unchecked Stage bookkeeping commits in
  three of four places, a parent close that skips the structural audit — are stated and routed to
  W-00000075. The `NO-PROGRESS` description is narrowed to what the fingerprint actually sees:
  unstaged edits to tracked files only, so staged changes are as invisible as untracked new files
  (root fix tracked as W-00000073). The `<driver>` placeholder is quoted in every example, so a
  plugin installed under a path containing spaces still runs.

## 0.43.1 — 2026-07-25

- Correct four defects independent review found in the `stage-drive` skill. Command examples now
  use `${CLAUDE_PLUGIN_ROOT}/scripts/drive.py`, the path that resolves in an installed plugin —
  the previous `stage/scripts/drive.py` form only exists in the Stage source checkout, which is
  now called out as the exception. The conditions that end a step in `blocked` are stated as three
  (exhausted limit, `NO-PROGRESS`, independent reviewer `BLOCK:` verdict), not two — a reviewer
  BLOCK escalates unconditionally and must not be answered by rerunning the step. `NO-PROGRESS` is
  described as what the fingerprint actually watches: the tracked-file `git diff` plus acceptance
  output, which cannot see untracked new files, so it is not proof the executor did nothing.
  The unattended-mode status now matches the record: two independent reviews both demanded
  changes, all eleven findings were fixed, and no pass verdict exists — the reviewer's final
  verdict was never retrieved.

## 0.43.0 — 2026-07-25

- Expose the driver as the `stage-drive` skill. Every other lifecycle flow has an entry skill, so
  an agent that reads the plugin's skill list had no way to learn that `drive.py` exists — the
  driver was reachable only from `docs/SCHEMA_V4.md`. The skill states when to reach for the
  driver, that the default invocation is a side-effect-free dry run, the two settings gates that
  fail closed (`executors`, and a reviewer whose venue differs from the item's), what a single
  `--execute` step deliberately leaves for the human, and that `--unattended` refuses to start
  without a `limits` config. It also records that unattended mode, though code-reviewed and
  tested, has never been exercised on real work, so it is not offered as an ordinary alternative
  to supervised execution.

## 0.42.3 — 2026-07-25

- Document the Windows `cmd.exe` syntax for executor environment variables and cover unattended
  executor context injection with a regression test.

## 0.42.2 — 2026-07-25

- Pass the target work item context to executor processes in both supervised and unattended modes
  through `STAGE_WORK_ITEM`, `STAGE_WORK_ITEM_PATH`, and `STAGE_PROJECT_ROOT`. Previously, the
  executor had no way to know which work item it was operating on.

## 0.42.1 — 2026-07-25

- Warn that a delegation bridge must be restarted after a Stage version change. A bridge process
  resolves this plugin's paths once at startup, so a version bump leaves it reaching for a
  directory that no longer exists and the executor fails on its first tool call — often before it
  can read the card it was sent. This bit two delegated runs in one session, each recovered only
  because a human remembered. `stage-handoff` now names the symptom and the fix.

## 0.42.0 — 2026-07-25

- Support comments in project settings through either `settings.json` or `settings.jsonc`.
  Comment removal recognizes JSON strings, so URL and path values containing `//` remain intact;
  projects that contain both filenames fail closed instead of silently selecting one.
- Initialize new projects with an English-commented `settings.jsonc`. Language selection and
  schema migration update only the existing value token in commented files, preserving
  user-authored comments instead of reserializing the whole file.

## 0.41.0 — 2026-07-25

- Centralize project-settings path construction, reading, and JSON parsing in
  `stage_paths.read_settings()`. Hook and script callers keep their existing failure policies:
  permissive readers still use their prior defaults, validation callers still report errors, and
  the governance gate still fails closed when settings are present but untrusted.

## 0.40.3 — 2026-07-25

- State what the hooks can see. `operations/hooks.md` listed the blocked actions without saying
  that a hook only ever sees a tool call, so a program writing to `.stage/official/` passes with no
  intent and nothing consumes one — which reads as a hole to be plugged rather than the edge of
  what a PreToolUse gate can do. An intent is now described for what it is: a declaration of which
  work item authorized a change, enforced on the writes the guard can see, with `audit_stage.py`
  as the independent check afterwards.

## 0.40.2 — 2026-07-25

- Remove a work item's remaining per-path promotion intents when `archive_work.py` archives it,
  without touching intents owned by other work items. `audit_stage.py` now reports `WORK025`
  warnings for pending intents left behind by already archived work.

## 0.40.1 — 2026-07-25

- Say who commits when a card is delegated. `stage-handoff` described what the executing venue
  produces and who reviews it, but never named the agent that turns the change into a record, so
  a delegated run could be told to commit — and a bridged executor that cannot write to `.git`
  discovers this only after the implementation is finished. The skill now walks the delegated run
  end to end: the executor starts the card, produces the change and stops with a dirty tree; the
  host reviews it, re-runs the checks itself, commits while the card is open, then closes and
  archives.

## 0.40.0 — 2026-07-25

Detect and refresh stale project guidance (W-00000057):

- `audit_stage.py` now compares template-backed `.stage` Markdown guidance with the current
  locale overlay and reports `TEMPLATE004` warnings for drift. `guidance_overrides` declares
  intentionally project-owned paths.
- `refresh_guidance.py` supports plan-only `--dry-run`, full replacement for prose-only
  templates, project-row preservation for a single template-empty table, default exclusion for
  templates with populated tables, and explicit path selection for their full replacement.
  Ambiguous templates with multiple empty tables fail closed.
- Schema-v3 migration keeps guidance drift visible but non-blocking so users can run the explicit
  refresh command after structural migration.

## 0.39.1 — 2026-07-25

- Make the `planning` and `design` verification criteria in the project template
  topology-neutral (W-00000055): they named schema-v3 paths (`present/state/questions/`,
  `present/work/decisions/`), yet `operations/verification.md` is shared byte-identical across the
  v3 and v4 template roots, so no single topology path can be correct. Describe the artifacts
  instead of a path.

## 0.39.0 — 2026-07-25

Block opaque inline interpreter access to Stage paths (W-00000054):

- The PreToolUse guard now refuses shell commands that reference `.stage` while running inline
  interpreter code through `-c`, supported `-e` options, or a heredoc. The guard cannot verify
  writes hidden inside those interpreter bodies, so callers must use gated Write/Edit tools or a
  named script file. Named scripts, `-m` module invocations, and inline code without `.stage`
  remain allowed.

## 0.38.0 — 2026-07-24

Register Stage runtime state in git ignores during initialization (W-00000051):

- `init_stage.py` now adds `.stage/.runtime/` to a git project's `.gitignore` on every
  initialization, including worktree and submodule checkouts whose `.git` is a file. Existing
  content is preserved byte-for-byte, equivalent uncommented entries are idempotent, and non-git
  directories remain untouched.

## 0.37.2 — 2026-07-23

Harden the unattended driver loop per a second independent-review pass (W-00000049):

- A failed parent aggregation-close now stops the run with a non-zero exit instead of being
  silently ignored (`close_ready_ancestors` returns an error the loop checks). `commit_item` and
  `commit_lifecycle` refuse to commit unless HEAD is on a `stage/driver/` run branch — guarding the
  base branch on every commit, not only before the executor-output commit. New regression test.

## 0.37.1 — 2026-07-23

Fix the unattended driver loop per the independent review findings (W-00000049):

- Addresses the Codex review (CHANGES-REQUESTED) of `--unattended`: a failed executor now escalates
  instead of being masked by "nothing to commit"; the `.stage` lifecycle records (card status,
  retrospective, indexes) are committed to the run branch alongside the executor output; the loop
  re-checks it is on the run branch before every commit and requires a clean tree to start;
  selection covers the whole subtree, not just direct children; escalation and parent-close results
  are checked (a failed escalation stops the run); subprocess timeouts are bounded by the remaining
  wall-clock budget; the driver-generated retrospective no longer claims success before close
  verifies; and a parent's aggregation-close verification (audit + aggregation gate, children
  already reviewed) is an explicit contract (DE-00000027). New regression tests cover the failure
  paths the first tests dodged. `--unattended` still needs a re-review before use. (DE-00000024,
  DE-00000027)

## 0.37.0 — 2026-07-23

Unattended autonomous-execution driver loop (W-00000048):

- `drive.py --unattended <parent>` runs the whole ready subtree unattended on an ISOLATED
  `stage/driver/<target>-<ts>` branch (full-unattended, DE-00000024) — the base branch is never
  touched. It refuses to start without a `limits` config (no unbounded loop). Each iteration selects
  the next ready autonomous leaf, runs its executor (the `executors` config), commits to the run
  branch, writes a mechanical driver-generated retrospective, and closes the item via `close_work`
  (re-running acceptance + the mandatory independent review); it closes parents up to the target as
  their children become terminal. Any failure / reviewer BLOCK / no-progress / attempt-cap escalates
  the item (`escalate_work` → blocked + a pending decision) rather than fake-completing; a global
  iteration or wall-clock ceiling stops with a non-zero handoff. The loop never creates work,
  promotes official truth, or crosses a human-approval gate. Supervised dry-run/`--execute` is
  unchanged. Real executor commands and live runs are gated behind separate human verification.
  (DE-00000024)

## 0.36.0 — 2026-07-23

Supervised autonomous-execution driver — MVP (W-00000047):

- `drive.py <parent>` plans (and, with `--execute`, runs one supervised step of) the autonomous
  loop for a target parent's subtree, wiring the four controls together: it selects one ready leaf
  child (non-terminal, has acceptance), resolves its executor (new `executors` venue→command
  config), its acceptance checks, its opposite-venue independent reviewer, and the execution limits.
  Dry-run is the default and has ZERO side effects; `--execute` runs exactly one
  executor→acceptance→independent-review sequence, records per-item attempt state and a no-progress
  fingerprint under untracked `.runtime/driver/`, and prints a recommended next action. It never
  commits, closes, escalates, promotes, creates work, or advances a parent — those stay explicit
  steps. Missing executor/reviewer or malformed limits fail closed. The full unattended loop (auto
  commit/close/escalate/aggregate over a whole subtree) is a later ship. (DE-00000013, DE-00000023)

## 0.35.0 — 2026-07-23

Escalation exit and execution-limit config for the autonomous-execution driver (W-00000046):

- `escalate_work.py` transitions an open (active/review) work item to `blocked` and creates a
  linked pending decision recording why the autonomous loop stopped and what human decision is
  needed — the invariant is `blocked` + a decision, never `completed`.
  `stage_paths.load_limits_config` reads an optional settings.json `limits` section (per-item
  attempt cap + global iteration and wall-clock ceilings) with fail-closed validation. This is the
  escalation EXIT and the limit thresholds; the driver (W-00000047) does the attempt counting,
  no-progress detection, and budget enforcement that trigger the exit. (DE-00000017, DE-00000022)

## 0.34.0 — 2026-07-23

Parent aggregation gate for the autonomous-execution driver (W-00000045):

- A parent work item may complete or close only when every direct child is terminal (status in
  {completed, archived, rejected}); children are gathered across the current, planned, and archive
  zones, so an unstarted (planned) or in-progress child blocks the parent. Enforced uniformly at
  `close_work`, the completion/commit gate, `archive_work`, and the audit (WORK024) through a single
  `non_terminal_children` definition. A rejected child counts as terminal; a leaf item with no
  children is unaffected. Auto-advancing the parent is deliberately left to the driver (W-00000047);
  this item builds only the query and the gate. (DE-00000015, DE-00000021)

## 0.33.0 — 2026-07-23

Venue-separated independent review for autonomous items (W-00000044):

- An `autonomous: true` work item must, at close, pass an independent reviewer whose venue differs
  from the item's execution `venue` — an executor cannot grade its own work (the third control of
  the autonomous-execution driver). `review.reviewers` in settings.json maps venue → reviewer
  command; `close_work.py` resolves the sole differing-venue reviewer and runs it, blocking on a
  nonzero exit or a `BLOCK:` line. No differing-venue reviewer, or an ambiguous map, fails closed —
  the item cannot auto-complete and escalates. `WorkItem` gains a parsed `venue`; the completion
  gate requires `review: passed` for autonomous items. Non-autonomous items keep the opt-in
  per-stage review unchanged. (DE-00000016, DE-00000020)

## 0.32.0 — 2026-07-22

Machine-checkable acceptance for autonomous work items (W-00000043):

- Work items gain two frontmatter fields: `autonomous` (boolean eligibility signal, default
  `false`) and `acceptance` (YAML list of shell-command verification steps). `register_work.py` and
  `start_work.py` refuse an `autonomous: true` item that carries no `acceptance` command (Fail
  Fast). `close_work.py` runs the item's stored `acceptance` commands merged with any `--check`
  arguments — all must exit zero — so an autonomous item verifies its own completion without a
  human supplying the checks. The current and planned templates and `docs/SCHEMA_V4.md` document
  the fields. This is the first control of the autonomous-execution driver contract (DE-00000014,
  DE-00000018).

## 0.31.3 — 2026-07-15

Bug fix (enum gate):

- The PreToolUse enum gate validated a planned work card's `status` against the current-work
  enum (`active/blocked/review/completed/archived/rejected`), rejecting the planned statuses the
  audit accepts (`captured/triaged/ready/selected/deferred/rejected`). Writing any new
  `work/planned/` card was denied. The gate now selects the status enum by the card's zone —
  planned cards validate against `WORK_PLANNED_STATUSES`, current/archive cards against
  `STATUS_VALUES` — mirroring the audit split (BACKLOG001 vs WORK005). The other work fields
  never appear on a planned card, so one field table still serves both.

## 0.31.2 — 2026-07-13

Concept-layer docs rewritten to schema v4 (docs only):

- README, the operations docs (before/during/after/artifacts/backlog/hooks/review), and
  docs/BLUEPRINT.md now describe the v4 topology (official/work/decisions/state/proposals/
  roadmap) and the planned/current/official lifecycle vocabulary enforced by gates, instead of
  the retired past/present/future directories. The artifact catalog documents the roadmap
  family (TH-/M-), per-type id counters, the milestone/terminal_disposition fields, and closure
  semantics. Historical design records (docs/DISCUSSION.md, docs/IMPLEMENTATION_AUDIT.md) keep
  their v3 references as history. (W-00000039)

## 0.31.1 — 2026-07-13

Schema-v4 migration and external-project QA hardening:

- Added adversarial v3->v4 fixtures for mutation-free preflight refusals, exact abort,
  customized and Korean content, Contract X decision identity, milestone closure gates, and a
  strict-audit-clean full lifecycle on a migrated project. Fixed `.stage/.runtime/` dirt being
  misclassified as blocking git dirt and made abort remove only migration-created empty runtime
  directories while preserving pre-existing runtime state. (W-00000038)

## 0.31.0 — 2026-07-13

Schema v4 activation and one-shot project migration:

- schema v4 ACTIVATED — enforced contract version is now 4; stage-migrate skill performs the
  one-shot v3->v4 migration; v3 projects fail closed with a banner naming stage-migrate
  (no-stranding invariant); read-only audit and migration remain callable on v3. (W-00000037)

## 0.30.0 — 2026-07-13

Schema-v4 milestone closure with immutable evidence:

- Added v4-only milestone closure snapshot + fail-closed promotion revalidation + preventive
  re-attribution gate; v3 unchanged; enforced version stays 3. `close-milestone` freezes the
  exact linked W ids, card-owned accepted/rejected terminal dispositions, and completion-criteria
  attestation behind the Contract X predecessor chain. Promotion prints exact live-basis diffs,
  effective snapshots prevent milestone changes unless the same change supersedes the closure,
  and superseding reopen decisions return computed milestone status to active. (W-00000036)

## 0.29.0 — 2026-07-13

Schema-v4 roadmap creation and derived state:

- Added the v4-only `stage-roadmap` skill and CLI for registry-allocated Theme/Milestone
  creation, index synchronization, pursuit decisions, and computed roadmap listing. Decision
  chains now reject dangling links, cycles, unresolved forks, and multiple effective heads;
  roadmap audits validate references and family indexes; session context renders the derived
  active-milestone table. Schema v3 is unchanged and the enforced version stays 3.
  (W-00000035)

## 0.28.0 — 2026-07-13

Dormant schema-v4 lifecycle operations and milestone attribution:

- Lifecycle CLIs gain dormant v4 capability + milestone field/question; v3 unchanged; enforced
  version stays 3. `register_work.py`, `start_work.py`, `close_work.py`, and `archive_work.py`
  dispatch through the topology registry for schema-v4 fixtures, while registration accepts one
  optional `milestone:` attribution and the stage-work skill asks about milestones only when its
  open-milestone detector reports at least one. Real-CLI coverage drives a v4 card from planned
  through current and review into the official archive with a clean audit after every step.
  (W-00000034)

## 0.27.1 — 2026-07-13

Dormant schema-v4 lifecycle visibility and stale-topology defense:

- Added v4-only legacy-root denial and derived lifecycle views; v3 unchanged; enforced version
  stays 3. The write gate now rejects attempts to recreate retired v3 roots and points to their
  registry-derived v4 replacement, while session-start context summarizes planned, current,
  official, and decision-derived roadmap records from registry scan roots. (W-00000033)

## 0.27.0 — 2026-07-13

Dormant per-project schema-v4 consumer dispatch:

- `stage_guard`, `stage_work`, `stage_context`, `stage_records`, and `audit_stage` now derive
  schema-v4 project paths from the topology registry when that project's `settings.json`
  declares `schema_version: 4`. Schema-v3 behavior is unchanged; consumers gain dormant v4
  capability gated on the project's `schema_version`; the enforced contract version stays 3.
  Regression fixtures cover both initialized v3 projects and the dormant v4 template across
  write/commit gate decisions, record scans, audit, and session context. (W-00000032)

## 0.26.0 — 2026-07-13

Dormant v4 template tree, no behavior change:

- Added the dormant v4 template tree and Korean prose overlays, including Theme and Milestone
  templates and family indexes. This is a files-only addition with no behavior change; v3
  initialization and consumers remain active and unchanged. (W-00000030)

## 0.25.3 — 2026-07-13

Schema v4 design amendment (design only — no behavior change):

- The v3-to-v4 migration is specified as a user-facing `stage-migrate` skill (not just an
  internal script), and a no-stranding release-ordering invariant is added: no shipped plugin
  version enforces schema v4 unless that same version also ships the migration skill and a
  completed migration path. C3-C6 ship dormant and v3-compatible; the C7 release activates v4
  enforcement and carries the migration skill together (SCHEMA_V4.md, DE-00000011, W-00000029).

## 0.25.2 — 2026-07-13

Git-add redirection leak fix:

- `git_add_paths_from_command` now stops scanning at the first shell redirection, so
  redirection tokens and everything after them are not treated as added paths. (W-00000028)

## 0.25.1 — 2026-07-13

Backlog index row placement fix:

- `register_work.py --backlog` now inserts captured work rows inside the Current backlog
  table, preserving populated tables and any sections that follow them. Direct active-work
  registration uses the same table-aware insertion path, with regression coverage for empty,
  populated, and trailing-section index shapes. (W-00000027)

## 0.25.0 — 2026-07-13

Close/archive ordering guard:

- `close_work.py` and `archive_work.py` now refuse to proceed when git reports staged or
  unstaged paths inside the item's scope, excluding `.stage/` changes. Non-git projects keep
  the existing flow, and regression coverage pins in-scope, out-of-scope, Stage-only, and
  non-git behavior. (W-00000025)

## 0.24.6 — 2026-07-13

Global retrospective identity validation:

- The Stage audit now reports `RETRO003` when an R-id appears in both present and archived
  retrospective locations, including conflicts where the files name different work items.
- `close_work.py` now fails closed before running verification when the item's
  `retrospective_ref` already belongs to a different archived work item. Regression coverage
  pins both enforcement points. (W-00000024)

## 0.24.5 — 2026-07-13

Archive retrospective collision fix:

- `archive_work.py` now refuses to overwrite an archived retrospective whose `work_item`
  belongs to a different work item, while preserving idempotent re-archive behavior for the
  same work item. Regression coverage verifies both paths and prevents partial archive
  mutations on conflict. (W-00000023)

## 0.24.4 — 2026-07-13

Verification evidence preservation fix:

- `close_work.py` now preserves the existing `## Verification` body and appends a dated
  `Executed at close` block with the executed check evidence instead of replacing hand-recorded
  evidence. Regression coverage verifies that both forms of evidence survive. (W-00000022)

## 0.24.3 — 2026-07-13

Archive review-row cleanup fix:

- `stage-archive` now removes a completed card's `review.md` row by its item link, so rows
  with hand-written artifact labels no longer survive archiving and trigger `INDEX002`.
  The regression coverage retains the machine-generated row case and adds the hand-written
  variant. (W-00000021)

## 0.24.2 — 2026-07-13

Cardless board upkeep doctrine (docs only):

- `operations/before.md` declares that board upkeep (registering, moving, indexing, closing,
  archiving cards) is performed directly through skills, scripts, and hooks and never gets its
  own work card; cards exist only for product changes traced to an incident, a user request,
  or a decided design. (W-00000020)

## 0.24.1 — 2026-07-13

Cross-venue delegation and review contract (docs only):

- `stage-handoff` gains the Delegated execution doctrine: `venue` names the surface that
  EXECUTES the work, not the window that hosts it; a bridge-equipped window may carry out
  another venue's card by delegation, monitors the run, and reviews the output before close.
  Decision points and promotion approvals never delegate.
- `operations/review.md` gains the Cross-venue review posture: the executor of a card and the
  reviewer of that card must be different venues; delegated output is reviewed by the hosting
  window at close, and self-closed cards bind the counter-venue through the existing
  `review: pending` + settings strength gate. (W-00000020)

## 0.24.0 — 2026-07-13

Schema-v4 topology registry foundation (dormant until the consumer-adoption cards):

- New `hooks/stage_topology.py` is the tooling SSOT for v4 families and zones, lifecycle and
  status projections, family-local artifact counters, stable `DE-` plus legacy `D-` decision
  resolution, scan roots, retrospective locations, and the bijective v3-to-v4 relocation map.
- `stage_paths.py` exposes the v4 `official/` authorization-zone and work-archive predicates;
  schema-v3 consumers retain their existing predicates until their scheduled rewiring.
- Registry tests cover every public resolver, relocation and identity compatibility, and
  parity between the registry's official root and the authorization boundary. A measured
  conformance ratchet rejects new legacy-topology consumers and count increases while C4-C5
  and C7 reduce the 11 existing schema-v3 consumers to zero (DE-00000010).

## 0.23.2 — 2026-07-12

Schema v4 design amendment (design only — no behavior change):

- The authorization zone renames `past/` → `official/` in the v4 design: the zone name now
  equals the lifecycle state name (planned/current/official), since canon and model are living
  official truth rather than history. The rename rides the same one-shot v4 migration; the
  migration contract gains intent preflight (zero pending intents/claims) and post-relocation
  verification that no durable field still targets legacy roots (DE-00000009 amended).

## 0.23.1 — 2026-07-12

Schema v4 design freeze (design only — no behavior change):

- New `docs/SCHEMA_V4.md`: the canonical PAST-ANCHORED topology design — `past/` retained
  verbatim as the sole authorization zone; `present/`/`future/` wrappers retire in favor of
  responsibility roots (`work/`, `decisions/`, `state/`, `proposals/`, `roadmap/`); lifecycle
  becomes the planned/current/official vocabulary enforced by gates; topology registry,
  Contract X decision identity, W `milestone:`/`terminal_disposition` contracts, roadmap
  closure semantics, migration contract, and the C1-C9 implementation plan (DE-00000009,
  W-00000018).

## 0.23.0 — 2026-07-12

Unified work-card lifecycle — the backlog becomes the planned column of one W-card board
(DE-00000007):

- A work card is ONE `W-*` artifact for its whole life: captured in `future/backlog/items/`
  (planned statuses `captured`/`triaged`/`ready`/`selected`/`deferred`/`rejected`), physically
  moved to `present/work/items/` when work starts, archived as before. The `B-` family and the
  `source`/`realized_by` realization links retire; `parent` is the only work lineage and legacy
  `source:` fields are inert history.
- `register_work.py --backlog` captures a planned card (indexed in the backlog index, no
  venue/split checks yet); new `scripts/start_work.py` performs the move: sets `active`,
  requires the `scope` declaration, derives the venue from `venue_routing`, and enforces the
  split/exception contract (DE-00000005) at start. Card ids are unique across all three
  lifecycle locations (a card in two columns is an SSOT001 error).
- The audit validates planned-card statuses and cross-column parents, keeps the backlog index in
  lock-step with W (and legacy B) rows, and drops the retired realization checks
  (WORK020/WORK023/BACKLOG004/005/006).
- `STAGE_SCHEMA_VERSION` bumps to 3. `migrate_stage.py` converts unrealized `B-` items to
  planned `W-` cards (bodies preserved, parents remapped), removes realized/rejected `B-` items
  (their record lives in the archived work card; git history keeps the files), rewrites the
  backlog index, and stamps the schema — idempotent, dry-runnable.
- English and Korean backlog templates, the plugin backlog/artifacts operation docs, skills, and
  the SessionStart artifact map describe the board model.

## 0.22.0 — 2026-07-12

Routing contract completion — review fixes for the B-00000001..3 releases (DE-00000005):

- Split contract: `venue_routing` values may be the reserved token `split`, declaring a kind
  mixed by definition. `register_work.py` refuses to register such a kind as one item and
  prints the resolution (separate design/implementation items with `parent` lineage); the
  audit reports an open single item of a split kind (`VENUE005` error).
- Validated venue exceptions, one contract for CLI and audit: a policy-contradicting venue or
  a deliberate single split-kind item is accepted only with a linked decision record that
  exists, is `decided`/`promoted`, declares `authorizes: venue_exception`, and names the work
  item. `register_work.py --decision <DE-id>` validates at registration and stamps
  `decision_refs`; message-only acceptance is removed; `VENUE003` becomes an error.
- Completion gate on open decisions: `close_work.py` refuses to complete an item whose
  `decision_refs` names a decision still `status: open`, and the audit reports any
  completed/archived item referencing one (`DECISION002` error).
- Routing SSOT guidance corrected everywhere it was stale: English and Korean templates
  (canon vocabulary, work-item README, decisions README) now state that `settings.json`
  `venue_routing` owns machine routing while canon owns venue meaning only, and no longer
  call audited routing "advisory".
- No-policy, single-venue, and custom-venue projects keep current behavior; every new check
  activates only when a policy is declared or a decision is actually linked.

## 0.21.0 — 2026-07-12

Role-policy-driven venue routing and self-contained handoffs (DE-00000004):

- `settings.json` gains `venue_routing`: a project-declared `kind -> venue` map (venue names
  are project-defined strings; no AI product is hard-coded). Missing or empty → venue stays a
  purely advisory per-item field with zero new findings.
- `register_work.py` derives an omitted `--venue` from the policy and announces a
  policy-contradicting explicit venue as an exception that must carry a `decision_refs` link.
- The audit gains `VENUE001` (routed kind, no venue), `VENUE002` (venue outside the declared
  set), `VENUE003` (policy contradiction without a decision link), and `VENUE004` (malformed
  map) — open present items only; archived history is not judged against today's policy.
- SessionStart injects the declared routing map with the behavior rules: derive venue without
  asking the human, split mixed design+implementation work into separate items with `parent`
  lineage, and route unresolved product/design decisions back to the planning venue with the
  implementation evidence.
- `stage-handoff` now requires each handed-off item to state purpose, completed context,
  remaining problem, success criteria, and the explicit next action, and documents the
  back-routing rule; the machine policy owner moves from canon prose to `settings.json`
  (`stage-work`, `operations/artifacts.md` updated accordingly).

## 0.20.0 — 2026-07-12

Human-readable Stage documents in the user's language (DE-00000003):

- `settings.json` gains `language` (lowercase IETF-style tag, e.g. `en`, `ko`; missing key
  defaults to `en` for full backward compatibility). The audit reports a malformed value
  (`LANG001`) and never attempts semantic language detection; hooks fall open to English.
- `init_stage.py --language <tag>` initializes with bundled locale templates
  (`templates/locales/<tag>/` overlays the canonical English tree file-by-file, English
  fallback) and stamps the tag into the created `settings.json`. Korean (`ko`) is bundled:
  40 translated prose files guarded by a structural parity test (frontmatter keys, backtick
  machine tokens, heading counts, and token-table first cells must match the canonical
  templates).
- SessionStart injects a language directive for non-English projects: human-readable Stage
  content follows the configured language while IDs, paths, frontmatter keys, enum values,
  work kinds, and record section headings stay language-neutral. Record-creation skills need
  no per-skill changes.
- The Stop-hook session summary localizes its labels (`en`, `ko`; unknown tags fall back to
  English).
- Boundary rule: the Stage setting owns `.stage/` document language; host instructions own
  everything outside `.stage/`. Switching the setting affects newly generated content only.

## 0.19.0 — 2026-07-12

Plugin-owned common operations, project-owned policy (DE-00000002):

- Common operational rules (`after`, `artifacts`, `backlog`, `before`, `documentation`,
  `during`, `hooks`, `output`, `portability`, `retrospective`, `review`, and the common
  verification rules) move to the plugin-owned `operations/` directory and are no longer
  copied into consuming projects; initialization now creates `.stage/operations/` with only
  the project-owned `verification.md` (`kind -> passed` criteria table).
- `settings.json` gains `operations_overrides`: the declared list of plugin common docs a
  project intentionally replaces with its own `.stage/operations/<name>`.
- `STAGE_SCHEMA_VERSION` bumps to 2. Hooks stay version-agnostic (they never read
  operations docs); version-dependent behavior lives in the audit and migration.
- The audit gains ownership-drift checks gated to v2 layouts: `OPS001` (byte-identical
  stale copy of a plugin doc), `OPS002` (undeclared differing shadow copy), `OPS003`
  (declared override without a file), `OPS004` (malformed or unknown override declaration).
  The artifact-catalog sync check now reads the plugin-owned catalog when the project
  carries no copy (`CATALOG002` if the plugin copy itself is missing).
- New `scripts/migrate_stage.py` migrates an existing `.stage/` idempotently: deletes
  common-doc copies byte-identical to the plugin's, keeps and reports differing undeclared
  copies (never deletes them), rewrites `verification.md` to the table-only form when its
  prose matches the known legacy template (preserving every project kind row), drops dead
  `index.md` routing rows, and stamps `schema_version: 2` only once no undeclared drift
  remains. `--dry-run` reports without changing files.

## 0.18.0 — 2026-07-12

Optional, field-driven review requirement (design refined with the user; code
red-teamed):

- Work items gain an optional `review` field (`not_required` | `pending` |
  `passed`; absent defaults to `not_required`). Review is bypassed by default — an
  item completes with no review unless it declares one.
- Declaring `review: pending` opts that item in: the completion gate refuses to
  complete it (so a commit of a hand-edited `status: completed` is blocked too)
  until `review: passed`. `close_work.py` runs the configured review only for a
  `pending` item, and sets `passed` when it succeeds — fail-closed if the item is
  pending but its stage configures no command. `register_work.py --review` stamps
  a new item as review-required.
- The PreToolUse enum gate and the audit (`WORK013`) validate the `review` value.
  `operations/review.md` documents the field-driven, opt-in model.
- Behavior change from 0.17.0: the `implementation`-stage review no longer runs on
  every close — it runs only for an item marked `review: pending`. A project that
  wants review on a close must now opt the item in (`register_work.py --review`).
  `register_work --review` warns when no review command is configured yet.

## 0.17.0 — 2026-07-12

Configurable per-stage, per-strength review (design red-teamed before build):

- `.stage/settings.json` gains a `review` block. `strengths` maps each named level
  (`off`, `light`, `standard`, `deep`, `red-team`) to a real, verdict-emitting
  review COMMAND — the harness fixes no command, the project declares it (like
  `venue`). `stages` picks the level per lifecycle stage (`design`,
  `implementation`, `promotion`). Strength is therefore bound to an executable
  review, not a bare label the tooling can't honor.
- `close_work.py` runs the `implementation`-stage review at close (executes the
  command, records its output as evidence, refuses to complete on a failing exit
  or a `BLOCK:` verdict). Fail-closed: a stage set to a strength with no bound
  command, or a typo'd strength, blocks the close until settings are fixed.
- The audit reports an unusable review config as `REVIEW001` (error) and an
  unknown stage as `REVIEW002` (warning); `stage_paths.resolve_review_command`
  is the one owning resolver shared by close_work and the audit.
- `operations/review.md` documents the config; `stage-init`'s settings template
  ships the block with every stage `off` (no behavior change until configured).

Execution scripts and a real field-validity gate (design and code both
red-teamed before landing):

- New `stage/skills/stage-work/register_work.py` — scaffold a work item and its
  `active.md` link-row after the human confirms scope. Ids are allocated with
  `open(…, "x")` (O_EXCL) so two concurrent windows never take the same number;
  re-runs reconcile the index instead of duplicating.
- New `stage/skills/stage-retrospective/close_work.py` — close a work item by
  RUNNING its `--check` commands: `verification: passed` is set only when they
  pass, with their (bounded, fenced) output recorded as evidence — passed becomes
  a byproduct of execution, not a hand-typed claim. Also requires a completed
  retrospective and a FINAL promotion decision (what the commit gate and audit
  demand), and runs checks in the project root. Honest scope: it verifies the
  checks ran, not that they were sufficient.
- New PreToolUse enum-validity gate: a work-item write whose projected
  `status`/`verification`/`retrospective`/`promotion` value is invalid (e.g. the
  `retrospective: not_required` typo) is now blocked at write time, reusing the
  hierarchy projection. The gate and `audit_stage.py` share one owning definition
  of the valid sets (SSOT) in `stage_work.py`.

## 0.15.0 — 2026-07-12

Skill cohesion and triggering:

- `archive_work.py` now lives inside its skill at
  `stage/skills/stage-archive/archive_work.py` — a single-owner script belongs with
  the skill that documents it. Shared infrastructure (`audit_stage.py`,
  `promote_intent.py`, `init_stage.py`) stays in `scripts/` because several skills
  and the hook use it.
- Sharpened the `stage-work`, `stage-archive`, and `stage-handoff` trigger
  descriptions to state a concrete "when" and push against undertriggering.

## 0.14.0 — 2026-07-12

Self-service lifecycle skills so mechanical Stage flows are executed, not
re-derived from hook source each session:

- New `stage-archive` skill and `stage/scripts/archive_work.py` one-shot helper.
  Archiving a completed/rejected item is now a single validated, idempotent
  command (`archive_work.py W-… | --all-completed`) that moves the item and its
  retrospective into `past/work/archive/`, records the terminal status in
  `archive/index.md`, and drops the present-flow rows.
- Clarified the archive contract: archiving passes exactly ONE gate — a per-path
  archive intent. `.stage/` is excluded from `is_source_path`, so the
  registration and commit gates never fire on it and NO new work item is needed
  to archive. New `hooks/tests/test_archive_gate.py` locks this, guarding against
  the false "two gates" belief that once spawned a spurious archive work item.
- New `stage-work` skill: plan the work, confirm scope with the human, then
  register the item and its `active.md` row before touching governed files.
- New `stage-handoff` skill: route open work between LLM windows by `venue`, make
  each item self-carrying, and point the human at the window with open work.
- `stage-retrospective` now delegates archiving to `stage-archive` (SSOT) instead
  of carrying its own archive-intent block.
- Fix: a shell redirection after `git commit` (`2>&1`, `> out`, a piped `| tail`)
  was read as a commit pathspec and produced false registration-gate denials on
  ordinary commit invocations. `git_commit_pathspec_files` now stops argument
  scanning at the first redirection; real `-- path` pathspecs are still caught.
- `operations/verification.md` gains the rule that `verification: passed` records
  evidence produced in the session that sets it — the stated checks actually run,
  not the checks that were merely supposed to run (a recurring retrospective
  learning made durable).
- Clarified the SessionStart context line about `past`: it is gated only by an
  intent naming the completed item being promoted/archived — no new work item —
  since `.stage/` is not governed source. This is the ambiguity that once led a
  session to create a spurious archive work item.

## 0.13.0 — 2026-07-12

Work-item routing for multi-agent projects:

- New optional `venue` frontmatter field on work items names the execution
  surface that should carry out the work — the routing hint a human reads to
  open the right window when more than one agent or session works a project.
  Added to `templates/project-stage/present/work/items/_template.md` and
  surfaced as a `Venue` column in `present/work/active.md`.
- Field is advisory: no hook gates on `venue`, and the frontmatter parser
  already ignores/defaults unknown or absent keys — existing work items and
  `.stage/` instances stay valid with no migration.
- Values are project-defined, like `kind`. `operations/artifacts.md` documents
  the field; `past/canon/vocabulary.md` gains a `Venue` term plus a
  clearly-marked two-surface example `kind -> venue` routing table the project
  replaces. The harness fixes no venue names.

## 0.12.1 — 2026-07-12

Documentation-accuracy pass (no runtime behavior change):

- PostToolUse hook coverage synced across docs: root `README.md`'s Hooks
  section, the project-injected `templates/project-stage/operations/hooks.md`
  (plus its delete-gate wording), and both `docs/BLUEPRINT.md` hook diagrams
  (§10, §15) now include the `PostToolUse` hook shipped in `hooks/hooks.json`
  since 0.12.0.
- Evergreen violation removed from `hooks/README.md`: a past-review-round
  citation ("Codex round-10 review, Low") is dropped from the doc body —
  history belongs in CHANGELOG/commit records, not doc bodies.
- `docs/IMPLEMENTATION_AUDIT.md`: P3's stale "Gap" status is closed (it
  conflicted with P26's own claim of having resolved it), and the conclusion
  now matches the scope actually listed in the 구현된 범위 table instead of
  undercounting it.
- `README.md`/`skills/README.md` skill descriptions had drifted between the
  two files; `skills/README.md` is now the sole canonical wording and
  `README.md` links to it instead of restating.

## 0.12.0 — 2026-07-11

The two items the re-review debate deliberately split out
(`.discuss/stage-review-debate-2026-07-11.md` §분리 항목), each through its
own codex review rounds. **Codex hosts must re-trust the plugin's hooks
(TUI `/hooks`) after upgrading — the hook set changed.**

- Shell WRITE extraction joins delete extraction on the shared command-group
  scaffolding: output redirects and cp/mv/tee/`sed -i` targets are anchored
  at the tracked effective cwd (a preceding `cd` rebases them, fail closed),
  `--` ends option parsing, and redirect classification is quote-aware —
  quoted/escaped `<`/`>` carry sentinels through tokenization, so
  `echo "> src/app.py"` is an argument, `cp x 'src>backup.py'` keeps its
  full destination, a redirect inside a DOUBLE-quoted command substitution
  (`echo "$(printf x > rogue.py)"`) is still gated, and a single-quoted
  literal (`echo '$(...)'`) is not.
- Intent consumption is two-phase (measured: both hosts deliver PostToolUse;
  Codex 0.144.0 includes `tool_response`/`tool_use_id`, also for failing
  commands): the promotion gate's rename reservation is held through tool
  execution and PostToolUse completes it, so a tool crash or a rejected
  permission prompt after the allow no longer burns the authorization. A
  claim whose post never arrives is restored to a pending intent after ten
  minutes (measured from reservation, stamped at claim time); posts consume
  only their OWN claim (tool_use_id/session correlation), and a re-planted
  intent wins over a stale claim — one authorization never becomes two.
- hooks.json: new PostToolUse hook; both tool-use matchers widen to `*` so
  the `extra_write_tools` settings seam (0.11.0) actually fires for names
  the static matcher cannot know. Unknown tools still return the early
  allow.

## 0.11.0 — 2026-07-11

Ten agreed items from the v0.10.0 full re-review debate (Claude self-review ↔
Codex, five rounds, joint sign-off — `.discuss/stage-review-debate-2026-07-11.md`
§R5), in the agreed priority order, plus two mid-batch review rounds.

Gates:

- `extra_write_tools` in `.stage/settings.json`: registered host/MCP
  file-writing tool names are classified before the unknown-name early allow,
  putting them behind the registration/promotion/hierarchy/governance gates
  (content payloads project into the hierarchy gate and dereference symlinks
  like `Write`); a mistyped registration marks settings untrusted. Unregistered
  names remain ungated — now documented in §Limits and the host contract.
- Archive transitions keep their evidence: a present item archives only from
  exactly `completed|rejected` (`archived` is maintenance of archive-located
  records), a rejected item requires its completed retrospective
  (`retrospective_ref`) — rejection reasons are learning assets — and the
  archive-index row (Final status = the state the `archived` overwrite erases)
  lands in the same archive intent.
- The promotion gate validates LAST, so a call denied by any other gate no
  longer burns the pending intent (atomic rename reservation); the remaining
  pre-time window and the one-command re-issue are documented.
- File deletions are gated like writes: `rm`/`del`/`erase`/`Remove-Item`/`ri`
  operands (cwd-anchored, `--`-aware, fail closed across possible anchors) run
  the registration/promotion pipeline. The cwd tracker also follows a cd into
  a directory the same command creates (`mkdir s && cd s && …`) — closing a
  pre-existing delete-gate bypass.

Audit (new findings — existing projects may see new errors; run the audit
after upgrading and close them):

- ARCHIVE001–004: archived items indexed with a terminal Final status,
  completed transitions keep closed gates, every archived item keeps a
  completed retrospective, index rows point at real records.
- BACKLOG008/009, ROADMAP001/002, PROPOSAL001/002: each future family's index
  matches its records in both directions (roadmap theme rows are exempt).
- RETRO002 / DECISION002: reverse links — a completed item's
  `retrospective_ref` is the one binding retrospective, and a recorded
  decision must be linked back from its work item's `decision_refs`.
- BACKLOG007: backlog parent chains must not cycle (same contract as WORK018).
- SCHEMA001 (warning): `.stage/settings.json` `schema_version` missing or
  different from the plugin's contract version (`STAGE_SCHEMA_VERSION`,
  independent of the release version; new harnesses are stamped, preserved
  settings are never overwritten).

Infrastructure:

- Cross-platform CI (`.github/workflows/stage.yml`): both suites, an
  init→audit `--strict` smoke, and the real hook entrypoint on
  ubuntu/macos/windows × python 3.9/3.12.
- One frontmatter→WorkItem constructor with an explicit missing-field policy
  (gate: safe progress / audit: empty), both policies pinned.
- stage-retrospective SKILL archives the index row in the same intent.

## 0.10.0 — 2026-07-11

- P31 record-graph audit: `scripts/stage_records.py` scans every frontmattered
  W/R/DE/B/state record once into typed nodes and reference edges (topology
  documented in one table), and every audit link check reads that graph —
  per-check globbing/re-parsing and cross-method side channels are gone. The
  finding surface (codes, messages, paths, order) is unchanged, held by an
  ordered kitchen-sink pin test plus the per-code suite.

## 0.9.0 — 2026-07-11

- P33 module split: `hooks/stage_guard.py` (3,010 lines) is now a thin
  entrypoint — payload plumbing, tool-gate orchestration, event handlers, and
  facade re-exports (597 lines) — over six sibling modules: `stage_paths`
  (path canonicalization + governance), `stage_shell` (shell tokenization,
  cwd tracking, the `.stage` delete gate, write-path extraction), `stage_git`
  (git invocation parsing), `stage_work` (work-item graph + edit projections),
  `stage_runtime` (`.runtime/` intent slots, session summaries, ack pruning),
  and `stage_context` (SessionStart context assembly). Every module
  self-bootstraps `sys.path`, and `stage_guard` re-exports all
  consumer-referenced symbols, so direct execution (`hooks.json`),
  `import stage_guard`, and file-path loading are unchanged. Behavior is
  identical: both test suites pass on python 3.9 and current, guarded by the
  facade coverage pin (`hooks/tests/test_facade.py`).
- Dead code dropped (no caller anywhere): `_contains_stage`, `git_subcommand`,
  `open_items_for_paths`, `latest_session_summary`.
- Codex hosts: the plugin's hook script set changed — re-approve hook trust
  (TUI `/hooks`) after upgrading.

## 0.8.0 — 2026-07-11

- External-review gate (`operations/review.md`, routed in `index.md`): findings
  from an external review (codex, another agent, a human) are not accepted
  uncritically. The gate anchors on the work's purpose and `past/canon` truth,
  rebuts findings that do not serve the goal, sends the rebuttal back for a
  counter-review, and processes only the survivors — recording what was
  accepted and rebutted. Rebuttal is goal-alignment verification, not
  contrarian nitpicking; when rounds stop converging the remaining edges are
  documented best-effort rather than chased. Injected into every project Stage
  creates.

## 0.7.0 — 2026-07-10

- Hardening from the full-audit design proposals (P28-P35):
  relative_to_workspace resolves existing symlink parents + `..` so a symlink
  into `.stage/past` can no longer dodge the promotion gate; recursive-delete
  detection adds `find .stage -delete`/`-exec rm`; SessionStart injects all
  handoffs tied on the newest mtime; the audit verifies operations/artifacts.md
  and RECORD_LOCATIONS stay in lock-step (CATALOG001); vague operation-doc
  thresholds are replaced with explicit conditions; the instruction inventory
  documents its selected-backlog relevance signal. P31 (record-graph audit) and
  P33 (module split) are deliberately deferred — see docs/IMPLEMENTATION_AUDIT.md.
- Final-entry identity for exact-path gates (Codex round-12 review, 5 findings):
  an entry-canonical form (parents resolved, leaf kept as named) now backs
  `promotes`/intent/archive matching, so a grant for one leaf never covers a
  sibling symlink aliasing the same target; patch projection matches headers
  the same way targets are selected (symlinked work-item leaves cannot slip a
  `parent:` change past the hierarchy gate); the OS-script suffix check is a
  per-form conjunction (`.stage/run.sh -> outside.txt` is still an `.sh` entry
  inside `.stage`); governance prefixes match on both canonical and lexical
  forms (an escaping `exclude_paths` symlink keeps excluding); and a symlinked
  `.stage/settings.json` stays classified stage-internal, so the malformed-
  governance gate cannot deny its own repair. Second pass: find's pre-path
  traversal options (`-H/-L/-P`, BSD `-E/-X/-x/-s/-d/-f`, GNU `-O/-D`) no
  longer hide the start paths from the whole-tree deletion check, and the
  registration/scope matchers include the entry-canonical form so `alias/link`
  (alias -> src) is governed — and authorizable — as the entry `src/link`.
  Third pass: `find -- .stage` (end-of-options separator) is scanned past, and
  a recursive delete rooted at an ANCESTOR of `.stage` (`rm -rf .`,
  `find . -delete` — filtered or not, since the hook cannot evaluate find
  expressions) is denied as deleting the Stage tree. Fourth pass: the resolved
  (leaf-dereferenced) form participates only in fail-closed directions —
  find's `-H/-L/-follow` modes traverse a symlink root, so the link-only
  exemption is dropped there; configured governance exclusions win on the
  entry/lexical forms only (deleting `src/link -> generated/file` acts on the
  governed entry, structural `.stage`/`.git` exclusions still win on any
  form); and scope matching drops the target's leaf-deref form so two leaves
  aliasing one file never cross-authorize. Fifth pass: clustered BSD find
  flags (`find -Lx .stage -delete`) are scanned past (and carry follow mode);
  a preceding `cd` rebases relative delete operands (`cd build &&
  find . -delete` cleans build, not the workspace); and ancestor deletes cover
  the workspace's logical `.stage` entry, so removing the workspace cannot
  silently detach an externally symlinked harness. Sixth pass: the workspace's
  own `.stage` symlink entry is never link-exempt (removing it detaches the
  harness); GNU `find -delete` roots at the implicit `.`; a failed `cd`
  (missing directory) keeps the previous anchor; scope authorization uses the
  entry-canonical form alone (a lexical collapse like `alias/../other/x`
  cannot smuggle authorization); canonical classification is authoritative in
  the delete gate, so a foreign `.stage` basename outside the project
  (`cd build && rm -rf .stage`) is no longer denied by spelling; and find's
  follow mode honors the LAST `-H/-L/-P`. Seventh pass: the cwd tracker keeps
  a SET of possible anchors — a conditionally executed cd (`false && cd build
  ; rm -rf .stage`) adds its state instead of replacing the workspace anchor,
  and any anchor hitting the Stage tree denies; structural exclusions join
  configured ones in winning on entry/lexical forms only, so deleting a
  governed entry whose leaf points into `.git` still requires registration.
  Eighth pass: a pipeline-local cd (`cd build | rm -rf .stage`) keeps the
  caller anchor; bare `cd`/`cd -`/`popd` track HOME and the previous anchor
  set instead of acting as no-ops; and declaration parsing (scope, promotes,
  intent paths) keeps `..` intact so a spelling through a symlink
  (`scope: alias/../other`) canonicalizes to its real entry instead of a
  mis-anchored lexical collapse. Ninth pass: shell control operators are
  tokenized as their own tokens even without whitespace (`true;find .stage
  -delete`) and across newlines/background `&`; a cd through a missing
  intermediate (`cd build/missing/..`) fails like the real shell instead of
  collapsing to `build`; `pushd`/`popd` track a directory stack and `cd -`
  tracks OLDPWD; and find's follow-mode scan skips `-exec` program arguments so
  a `-P` handed to the exec'd program cannot cancel `-L`. Tenth pass: the
  tokenizer runs on the whole command (multiline quotes and backslash
  continuations survive), drops heredoc bodies, and turns unquoted newlines
  into separators; the write scan and cwd conditional both recognize `&`
  (background); the cwd model keeps a failed-cd branch, swaps on bare `pushd`,
  fails a multi-operand `cd`, and treats `cd build & …` as a subshell; the find
  grouper keeps an escaped `\;` exec terminator inside the find group; `find --`
  accepts dash-led roots; and a file-valued symlink scope no longer
  cross-authorizes the distinct target it points at (only directory scopes
  dereference). Eleventh pass: heredoc-body removal is quote-aware (a quoted
  `'<<EOF'` is literal text, not a heredoc); the find `-exec … \;` terminator
  is only honored inside an actual `find` group; and redirections
  (`cd build >/dev/null`) are stripped before counting cd operands. Twelfth
  pass: quoted/escaped `;`/`&`/`|` and fd-redirection `&` (`2>&1`) carry
  sentinels so they never read as separators; `<<` inside `$(( ))` arithmetic
  is not a heredoc; heredoc delimiters keep punctuation (`END-MARKER`) and a
  missing delimiter no longer swallows the rest of the command; and `pushd -n`
  edits only the stack without moving the tracked cwd. Thirteenth pass: a
  failed cd/pushd no longer advances OLDPWD or pushes a phantom stack entry;
  attached `&>`/`&>>` redirections are stripped; leading wrappers (`command`,
  `nohup`, …) and PowerShell cwd verbs (`Set-Location`) are normalized; bare
  `(( … ))` arithmetic suppresses heredoc detection; `cd -- -foo` honors the
  end-of-options marker; heredoc delimiters accept backslash/split quoting
  (`<<\EOF`); and the whole-tree delete gate fires for a strict-ancestor delete
  only when a `.stage` exists (a pre-init workspace is not over-denied).
  Fourteenth pass: the cwd tracker follows bash `cd -L` logical semantics (`..`
  pops a segment lexically so `cd link ; cd ..` returns to link's logical
  parent); a cd into a directory without execute permission fails; `pushd
  +N/-N` rotate the directory stack; PowerShell backtick-escaped separators are
  literals; and a heredoc terminator matches exactly (`<<`) or strips only
  leading tabs (`<<-`), so a space-indented delimiter line stays body.
  Fifteenth pass (representative subset — the rest documented as best-effort):
  a redirection glued to a cd operand (`cd build>/dev/null`) is split off; an
  unknown cd option (`cd -Z`) fails closed; and a CONTENT write (Write/Edit)
  that follows a symlink is governed and scope-matched by the resolved target,
  so a write through `.git/link.py -> src/app.py` or `aliases/link.py` cannot
  modify the governed source outside a work item's scope. Rarely-hand-typed
  shell forms (`cd -P`, `pushd +N`, `nohup cd`, find-predicate-spelled options)
  are left as documented best-effort — see hooks/README.md.
- Over-engineering audit (review-gate lens on the accepted findings): removed
  the `pushd +N/-N` indexed stack rotation (contradicted the round-15 decision
  to leave it best-effort) and dropped `nohup`/`nice`/`time`/`stdbuf` from the
  cd-wrapper set (they cannot run the `cd` builtin, so peeling them was
  fail-open — now their `cd` is a no-op that keeps the caller anchor).

## 0.6.0 — 2026-07-10

- Security/correctness fixes from a full adversarial audit (10 findings):
  lexical `..`/`.` normalization closes registration/promotion/delete bypass;
  multi-target registration requires every path covered (not any); recursive
  delete detection is tokenized (rm -R/--recursive, rmdir /s, Remove-Item
  -Recurse); git commit pathspec is registration-checked; hierarchy is judged
  on the patch's post-state; legacy session-summary migration never drops a
  handoff; audit gains bidirectional lineage (WORK023/BACKLOG006), orphan
  decision/retrospective validation (DECISION001/RETRO001), template file-type
  (TEMPLATE003), and exact routing-row matching.

## 0.5.0 — 2026-07-10

- SessionStart inventories host-project instructions (CLAUDE.md, AGENTS.md,
  .cursorrules, copilot-instructions, .claude/rules and skills) and injects a
  use-and-challenge directive: apply them while planning/executing, and when
  one contradicts observed reality, register an open question with a proposed
  correction instead of silently deviating or obeying. Before/During gates and
  the stage-decision Truth Gate carry the same rule.

## 0.4.0 — 2026-07-10

- Audit: SSOT001 (duplicate record IDs across files), OWN001 (records outside
  their owning catalog location, including body-only heading IDs), ROUTE001/002
  (existing artifact locations and operations documents missing from index.md
  routing). Template index now routes the model record directories.

## 0.3.0 — 2026-07-10

- SessionStart injects the newest three open questions and up to three
  `status: selected` backlog records as bounded one-line entries.

## 0.2.0 — 2026-07-10

- Multi-session `.runtime/`: per-(work item, path) promotion intents consumed
  by atomic rename reservation, per-session Stop handoffs with skew-safe
  pruning, per-session question-gate markers, lazy migration of 0.1.0 slots.

## 0.1.0 — 2026-07-10

- Initial release: `.stage/` artifact structure, init/audit/promote-intent
  CLIs, entry skills, and one hook set enforcing registration, promotion,
  hierarchy, commit, and portability gates on Claude Code and Codex.
