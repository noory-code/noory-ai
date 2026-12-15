# Cloud Execution

This document owns how a work card runs in an execution environment that lacks the
venue `venue_routing` would pick — typically a Claude Code cloud session, which has
no Stage hooks, no `.stage/.runtime/`, and no Codex. The policy behind it is
DE-00000082; the card field is `environment:` (`docs/SCHEMA_V4.md`).

## Policy

`settings.json` declares which venue runs in each environment:

```json
"environment_venues": { "cloud": "claude" }
```

A card may contradict `venue_routing` without a venue exception decision when all
three hold. `register_work.py`, `start_work.py`, and the audit (VENUE006) check the
same conditions through `stage_work.environment_venue_error()`:

| Condition | Why |
|---|---|
| `environment:` names a declared environment | the project chose that environment on purpose |
| `venue:` is the venue declared for it | `venue` records who actually executed |
| `review:` is `pending` (or `passed` after close) | the routed reviewer venue is absent, so an independent close review is required |

The split rule for mixed kinds still applies; it separates design from
implementation and is not about who executes.

## Register or start

```bash
python3 stage/skills/stage-work/register_work.py --project-root . --title "..." \
  --kind fix --scale story --environment cloud --review --scope "..." \
  --purpose "..." --success-criterion "..."
python3 stage/scripts/start_work.py --project-root . W-00000001 --scope "..." \
  --environment cloud --review
```

`--environment` fills an omitted `--venue` with the environment's venue.

An epic that closes with a review hands that review to its stories (W-00000432), so each story
is judged on its own success criteria when it closes:

```yaml
when:
  - `start_work.py` starts an epic whose `review` is `pending` after the start (`--review`, or
    the value already on the planned epic)
  - `register_work.py --parent <epic>` registers a story under a started epic whose `review` is
    `pending`
each_story_gets:
  - `review: pending`, when its `review` is `not_required`
  - if: the epic has an `environment`
    then: that `environment` and the venue declared for it
refused, nothing_written:
  - a story that names another `venue` than the environment's venue
  - a story that names another `environment` than the epic's
not_touched:
  - a rejected story
  - an action under a story
  - a story of an epic whose `review` is not `pending`
```

An epic of n stories therefore runs n + 1 close reviews: one per story and one for the epic.

Take
decision and other record numbers from `stage/scripts/stage_record_ids.py`; parallel
sessions work on parallel branches. That command, `register_work.py`, and
`manage_roadmap.py` reserve each new id on the remote as `refs/stage-ids/<id>`
(DE-00000092). A cloud session's git proxy may refuse that push — this repository's
did with HTTP 403 (W-00000378) — and the id is then chosen from fetched refs only,
with a `not reserved on the remote` line; fetch before registering and push right after.

## Execute (in the environment)

- Commit and push only to the session branch; never to the base branch.
- Stage hooks do not run, so scope is checked at close by comparing
  `git diff --name-only` with the card's `scope`.
- The shared work log does not exist, so write the `### Executor report` in the
  commit body. Keep each field on one line; the importer also joins wrapped lines.
- The SessionStart text does not exist either. A session started with
  `scripts/subsession_brief.py` gets the same index at the end of its brief ("Session index").

## Session index

A session on the device starts with the SessionStart hook's text: Stage's standing rules and an
index made from the records (DE-00000100). A cloud session has no hook, so
`subsession_brief.py` ends every brief with that index, built by the same function
(`hooks/stage_context.py`, `session_index`).

| The index carries | One line is | Read the body at |
|---|---|---|
| what is being done now | an active milestone, a current card, an open observation, an open question, a selected planned card | the record the line names |
| decisions | a decision's id and title, newest first | `.stage/decisions/pending/<id>.md` or `.stage/official/decisions/records/<id>.md` |
| where rules live | the path of a project instruction file or a `.stage/operations/` file | that file |
| rule candidates | a `proposed: promote` candidate from `.stage/state/rule-candidates.md` with how often it was seen; the other candidates are one line that counts them | that list, then the retrospectives it cites |
| how to find a record | where decision bodies and retrospectives are | — |

The index never carries a record's body. A title says the topic and not what was chosen, so open
the record before relying on it.

```yaml
limit:
  hook_text: 10000 characters, the rules and the index together
  brief: 10000 characters, the brief and the index together
over_the_limit:
  never_shortened: what is being done now, and the rules or the brief itself
  shortened_in_this_order:
    - rule candidates, from the end of the shown list. The index lists only the
      `proposed: promote` candidates, in the list's order. The line that counts the other
      candidates is never shortened.
    - decision titles, from the oldest
    - the previous session's handoff
    - the list of project instruction files
    - the list of `.stage/operations/` files
  each_shortened_block: keeps one line `…<n> <what> not shown — read <where>`
  if_still_over: the end of the text is cut and its last line says so
```

The limit is a first value taken from the size the text had when it was chosen, not from a
measurement. When decision titles start to be left out, that is the reason to look at the number
and the order again (DE-00000100, "Follow-up"). The order was looked at once (W-00000413): with
39 rule candidates the index showed 36 of them and no decision title, so candidates now give way
first. A decision binds work; a candidate is not yet a rule.

## Sessions on the card

A card's `## Sessions` section names each session that worked on it, so a later reader can open
that session's transcript. The PO session writes the line when it records the session's report;
a session that works alone on the device writes its own.

```markdown
## Sessions

- session_01AbC… — pm — 2026-11-23 — opened from the index: DE-00000094, DE-00000100 — cost 4.29 USD at close 2026-11-25
- session_01XyZ… — verify — 2026-11-24 — opened from the index: none — cost not available: get_session has no usage
```

```yaml
one_line_per_session:
  - the session id as the platform prints it; `unknown` when the host gives the session none
  - its role: `po`, `plan`, `pm`, `verify`, or `research` (DE-00000103; `po` aside, the
    `--role` values of `subsession_brief.py`). A line written before that decision keeps its
    role: `work` is today's `pm`, `orchestrator` is `po`, `planning` is `plan`, and
    `discussion` and `consolidation` are seats that no longer exist
  - the date it reported
  - "opened from the index: <ids>": the records the session says it opened because the session
    index listed them, copied from its report; `none` when it opened none; `not reported` when
    the report does not say
  - the cost tail (DE-00000112), on the line of every session the PO session handed the card
    to — every role but `po`; a session working alone on the device writes none. The PO session
    adds it right before the close ("Close a PM session's card", `before_closing`):
    - if: `get_session` for that session id returns `external_metadata.usage.cost_usd`
      then: append `— cost <usd> USD at close <date>`, the value rounded to two decimals and
      the date the PO session read it
    - if: the result has no `usage.cost_usd`, or the call fails
      then: append `— cost not available: <reason>`, for example `get_session has no usage`
      (a session whose first turn has not ended has none)
```

The "opened from the index" item is the only record of whether a session used the lines it was
given. It is the session's own account, not a measurement.

The cost tail is a measurement, but a snapshot: turns the session takes after the close (the
review result it is sent) are not in it, and neither is the PO session's own cost. Whether the
cost of a session's sub-agents is inside its `usage` has not been confirmed.

What the line does not give: a transcript the platform no longer keeps, a session that ran on
another device, and a run by another executor (codex, agy) cannot be read from this id. Keeping
the raw work log in a committed place is a separate matter and is not decided here.

## Import the report

```bash
python3 stage/scripts/import_executor_report.py --project-root . W-00000001 --commit <code-commit>
```

It validates the report against the executor contract and that commit's changed
paths, and appends it to the work log only when it passes. When the card took
several attempts, pass `--commit` once per attempt commit, oldest first: the
report is read from the last one, and its `Changed paths (JSON)` must list every
path those commits changed, as the contract requires. List the commits instead
of a range so another card's commits in between are left out.

The importer ends the imported report with `Attempt commits: <n> (<sha>, ...)`, the distinct
commits it was given. The close counts the card's `attempts` from that line
(`operations/review.md`), so a squashed card keeps its attempt count although the work log is
not committed.

## Close

1. Close from a worktree checked out at the card's code commit
   (`git worktree add --detach <path> <code-commit>`), because the review receives
   the paths of the HEAD commit. When the code is in other commits than HEAD, pass
   `--review-commit <rev>` to `close_work.py` once per commit instead: the review then receives
   every path those commits changed (O-00000058). `close_work.py` prints a WARNING when the
   paths it is about to hand over are all under `.stage/`.
2. Import the report there, reserve the retrospective
   (`close_work.py --allocate-retrospective` prints its id), and write it. Then link it on the
   card: set `retrospective: completed` and `retrospective_ref: <R-id>` in the card's frontmatter.
   `close_work.py` stops before the checks and the review while either field is unset.
3. When the routed reviewer venue is unavailable too, keep `settings.json`
   unchanged and run the project's configured review through the Claude stand-in:

   ```bash
   STAGE_CODEX_COMPANION=stage/scripts/claude_review_companion.py \
     python3 stage/skills/stage-retrospective/close_work.py --project-root . W-00000001 \
     --check "<suite>" --promotion <final-choice>
   ```

   `close_work.py` runs the card's stored `acceptance` checks by itself. Pass `--check` only for
   a command the card does not store; one that repeats a stored check runs and is recorded once.
   It appends what those checks printed to the work log as `### Checks at close` before the
   review command starts, so the reviewer reads their output there (`operations/review.md`).

   The reviewer judges by running (DE-00000101; `operations/review.md`, "How the reviewer
   judges"), so the stand-in lets it run any shell command: the card's checks (for example
   `audit_stage.py`) and commands it chooses itself. Its file-edit tools may write only the
   verdict file, and it may read the changed-path folder. The project's own Claude reviewer
   command runs through the same stand-in. Never write a verdict file by hand.

   | What could go wrong | What holds it |
   |---|---|
   | a shell command, or code the tests run, writes a project file | `close_work.py` compares the repository before and after every review command: when any file other than the verdict changed, or was changed and restored, it removes the verdict, names the paths, and fails the close review. Inspect and discard those changes before closing again. |
   | the reviewer writes a file Git ignores, or reads the session record folder (`~/.claude`) or GitHub | `close_work.py` prints a `WARNING` and writes a `- Reviewer traces at close` line on the card; the review is not failed. `operations/review.md`, "What the close sees of the reviewer", says what to do with it and what is not seen. |
   | the reviewer commits or pushes | the stand-in denies `git push` and `git commit`, alone or inside a compound command line. A command hidden inside another program (`sh -c`, a script) is not seen. |
   | the reviewer changes something outside the repository (another checkout, the home folder, a remote service) | nothing. DE-00000101 accepted this weakness; when you see one case, record an observation, because it is that decision's stated reason to be revisited. |
4. State on the card's `## Verification` that the close review was a same-model
   review, not a cross-venue one.

   When the review fails, `close_work.py` leaves a `- Review at close ... rejected` line on the
   worktree's card. Copy that line onto the branch's card and commit it before the next attempt:
   the next close counts those lines into the card's `- Load at close` line
   (`operations/review.md`), and a line left in a removed worktree is lost.
5. Copy the closed card and retrospective back to the branch and run
   `close_work.py <id>` there once more; its reconcile path refreshes the decision index.

## Close a PM session's card

A card handed to a cloud PM session (`stage-orchestra`, "Start a PM session") is closed
by the PO session, never by the PM session (DE-00000094, DE-00000103). The PM session's branch
starts at the PO session's start commit, so its diff is exactly the card's change.

1. Send the PM session one message before anything else: the review of commit `<reported-sha>`
   starts, and it pushes no commit until the PO session answers. Then
   `git fetch origin <pm-session-branch>` and compare `git rev-parse FETCH_HEAD` with the
   reported commit. When they differ, the PM session pushed after its report: ask it which
   commit to review, and restart this step with its answer.
   Add the PM session's line to the card's `## Sessions` ("Sessions on the card") in the same
   commit that records its report.
2. Squash it onto the PO session's branch as one commit that carries the PM session's executor
   report: `git merge --squash FETCH_HEAD`, then commit with a message of your own. Its subject
   is `<type>(<scope>): <the card's whole change> (<W-id>)`; the last commit of the PM session's
   branch names only its last step. Its body is that commit's body, unchanged:
   `git log -1 --format=%b FETCH_HEAD` prints it. Write both to a file outside the repository and
   run `git commit -F <file>`. The review receives the paths of HEAD (O-00000058), so one squash
   commit hands the reviewer every path; no local-only commit is needed.
3. Re-run the card's checks yourself; do not trust the PM session's transcript.
4. When a verify session observed a criterion that only a session can observe
   (`stage-orchestra`, "Start a verify session"), its observation is on the card's
   `## Verification` before this step, committed on the PO session's branch. The close review
   is the only gate; no verify session has to pass first.

   ```yaml
   before_closing:
     - always: for each line of the card's `## Sessions` other than `po` that has no cost tail,
         call `get_session` with its session id and append the cost tail ("Sessions on the
         card"). Commit it before `close_work.py` runs, so the close review reads it.
     - if: the card's `## Sessions` has a `verify` line
       then: confirm `## Verification` has a `- Observed ... by verify session <that id>`
         line for each criterion that session was given (a line written before DE-00000103 says
         `verification session`). When one is missing, write it from the
         session's observation and commit it first: the reviewer fails a criterion it has no
         evidence for, and an observation left in a session's message does not reach it.
     - if: a criterion names something only the user's machine or the user can show
       then: confirm `## Verification` has a `- Checked` or `- User verdict` line for it
         (`operations/review.md`, "A check recorded on the card"). When the check ran and only
         prose records it, write the line from that prose and commit it first. When a device
         session recorded it in a check file, copy the line onto the card and delete the file
         first (`when_the_users_check_arrives`). When no check ran,
         take "Merge a card that waits for the user's machine" or ask the user.
     - if: a criterion states a trial of a changed procedure or a new path
         (`operations/verification.md`, "Rules")
       then: confirm `## Verification` has a `- Observed` or `- Checked` line for it. When the
         trial can run before the merge and no line exists, run the trial and write the line
         first. When it can run only after the merge, take "Merge a card that waits for the
         user's machine".
     - always: confirm the card's `## Progress` has the line
         `Follow-up candidates: registered <n>, discarded <m>` (`stage-orchestra`, "Close and
         merge"). A candidate is registered only with evidence that it is broken now or with one
         quoted line of an open milestone's completion criteria; `operations/before.md`,
         "Follow-up candidates", owns the conditions.
   ```

   Import the report (`import_executor_report.py <W-id> --commit HEAD`), reserve and write the
   retrospective, link it on the card, and close with the review as in "Close" above. When the
   review fails, commit the card with its new `rejected` review line on the PO session's
   branch, keep `.stage/.runtime/driver/logs/<W-id>.md` in place, send the failed criteria to the
   PM session, and repeat from step 1 after it pushes ("Import again after a rejected close
   review"). The close that passes counts the rejected lines and the reports in that log into the
   card's `- Load at close` line.
5. Archive the card, push, and open the pull request from the PO session's branch. The
   PM session's branch is not merged on its own. Merge the pull request by "Merge a pull
   request" below.

A PM session that managed an epic leaves one commit per story, each with that story's executor
report. Bring them over one by one instead of squashing (`git cherry-pick <story-commit>`, oldest
first), and run steps 3 and 4 for each story at its commit. Each story of an epic started with
`--review` is `review: pending` ("Register or start"), so its close runs the review and accepts
`--review-commit <story-commit>`. Close the stories without `--archive`, then close and archive
the epic.

### Import again after a rejected close review

The PO session's branch already holds the first squash commit and, above it, the commit that
records the `rejected` line. The PM session's branch holds the first change and the fix as its
own commits, so the second `git merge --squash FETCH_HEAD` conflicts in every file both attempts
changed (W-00000410: six files).

```yaml
first_squash_commit:
  - leave it where it is: do not reset, revert, amend, or rebase it. The branch is pushed, and
    the commit that records the `rejected` line stands on it.
second_squash:
  - run `git merge --squash FETCH_HEAD` as in step 2
  - if: a path conflicts and the PM session's branch changed it
    then: take the PM session's file whole — `git checkout FETCH_HEAD -- <path>`
  - if: a path conflicts and it is a `.stage/` record the PO session wrote
    then: keep the PO session's file — `git checkout HEAD -- <path>`
  - confirm the code equals the PM session's branch before committing:
    `git diff FETCH_HEAD -- <the card's scope paths and every path the report lists>`
    prints nothing. When it prints a difference, the squash is wrong: resolve again, do not commit.
  - commit as in step 2. The body is the newest report, whose `Changed paths (JSON)` lists every
    path of both attempts.
then:
  - step 3 as before
  - import with one `--commit` per squash commit, oldest first ("Import the report"):
    `import_executor_report.py <W-id> --commit <first-squash> --commit HEAD`
  - the review receives the paths of HEAD, which are the paths the second attempt changed; the
    first attempt's paths are in the imported report. To hand the reviewer both attempts' paths,
    close with `--review-commit <first-squash> --review-commit HEAD`.
  - the retrospective keeps its id: commit it together with the `rejected` line, and rewrite it
    to cover both attempts before the second close
```

### Merge a card that waits for the user's machine

A success criterion that only the user's machine can show (another OS, an installed plugin, a
device) cannot be judged by a command in a cloud session. The close review judges it from a check
recorded on the card (`operations/review.md`, "A check recorded on the card") and fails it while
no check is recorded. Such a card's code may be merged while the card stays open and the check is
outstanding (W-00000372, W-00000407).

The same path applies to a success criterion that states a trial of a changed procedure or a new
path (`operations/verification.md`, "Rules") when the trial can run only after this card's change
is merged: a changed close procedure whose first real use is the next card's close, a new brief
that only the next session receives (R-00000404, R-00000418, R-00000420).

A criterion that names the machine the PO session itself runs on does not wait for the user: the
PO session writes no `Waiting on user:` line for it, runs the check itself, and writes the
`- Checked` line (`operations/review.md`, "A check recorded on the card", owns the form). A PO
session running on the MacBook its card named deferred that check to a new device session until
the user pointed it out (R-00000443).

```yaml
take_this_path_when:
  - every criterion still open after step 3 names something only the user's machine can show,
    or states a trial that can run only after this card's change is merged, and its check or
    trial is not recorded on the card yet
  - and, for each open criterion that only the user's machine can show, the user has said to
    merge without waiting for that check
  - and, for each open criterion that names the machine the PO session runs on, its check can
    run only after the merge (for example it needs the released, installed plugin) (R-00000443)
  - an open criterion that states such a trial needs no word from the user for this card: the
    rule itself lets the code merge while the card stays open (`operations/verification.md`,
    "Rules")
otherwise:
  - if: an open criterion names the machine the PO session runs on, and its check can run before
      the merge
    then: this path does not apply; run the check on a tree that holds the card's change, write
      its `- Checked` line on the card's `## Verification`, and close as in step 4 (R-00000443)
  - if: an open criterion names something only the user's machine can show, and the user has not
      said to merge without waiting for its check
    then: ask the user: wait for the check, or merge with the card open
  - if: an open criterion can be judged by a command the reviewer can run
    then: this path does not apply; close as in step 4
  - if: every such criterion already has its `- Checked` or `- User verdict` line on the card,
      or for a trial its `- Observed` or `- Checked` line
    then: this path does not apply; close as in step 4
  - if: an open criterion states a trial that can run before the merge
    then: this path does not apply; run the trial, record its line, and close as in step 4
before_the_merge:
  - steps 1 to 3 as written
  - no close review runs, and no report is imported, no retrospective is written, and the card
    is not closed or archived: it stays in `.stage/work/current/` with its status unchanged
written_on_the_card:
  - under `## Progress` — which checks the PO session re-ran at the squash commit, and the
    sentence `This change was merged without a close review.`
  - under `## Progress` — for an open criterion that states a trial, one sentence more: the code
    merged with the card open under the trial rule of `operations/verification.md`, and the user
    was not asked for this card
  - under `## Next action` — one line per open criterion that only a machine other than the one
    the PO session runs on can show:
    `Waiting on user: <what to run or look at, and on which machine> (<which criterion>). <the device-session sentence>`
  - the device-session sentence is one sentence on the same line, written in the project's
    document language (`.stage/settings.json`, `language`). It says four things: the session
    that runs this check writes its `- Checked` line in a new file under
    `.stage/state/checks/<this card's id>/`, it does not edit this card, it opens a pull
    request, and it does not close the card. It ends with the pointer, kept in English as written:
    ``(`operations/cloud-execution.md`, "Merge a card that waits for the user's machine")``.
    The token `- Checked` and the path, with the card's real id, stay in English too. A device
    session gets no brief (DE-00000106): the user points it at this card, so this sentence is
    where it reads where to write and where to stop. The
    whole line stays one line; `started_cards.py` prints it by its `Waiting on user:` start.
  - under `## Next action` — for an open criterion that states a trial, the next step in words:
    which work will run the trial and which session does it (<which criterion>). It is not a
    `Waiting on user:` line, because the trial does not wait for the user.
  - under `## Next action` — for an open criterion that names the machine the PO session runs
    on, the next step in words: the PO session runs the check on that machine after the merge
    (<which criterion>). It is not a `Waiting on user:` line, because the check does not wait
    for the user (R-00000443).
written_outside_the_card:
  - one unchecked line per open criterion, with the card id, in the project's open observation
    that collects checks deferred to the user's machine; open that observation when none exists
    (this repository's is O-00000062)
then: step 5 without archiving — push, open the pull request with the card still open, and
  merge it by "Merge a pull request"
when_the_check_runs_on_the_users_machine:
  device_session: a session on the user's machine that is not the PO session. The user opens it
    to run the check; the PO session gives it no brief.
  the_device_session:
    - runs the check on a tree that holds the card's change
    - writes one new file per criterion, `.stage/state/checks/<W-id>/<name>.md` (a check
      file). The file holds one `- Checked` line and nothing else (`operations/review.md`,
      "A check recorded on the card", owns the line's form)
    - names the file `<criterion number>-<os>-<UTC time as YYYYMMDDTHHMMSSZ>.md`, for example
      `2-windows-20261212T031500Z.md`: the criterion's number in the card's
      `## Success criteria`, one lowercase word for the OS, and the time the check ran
    - commits its check files alone on a branch of its own, pushes the branch, and opens a pull
      request against the base branch
    - if: the check shows that a criterion does not hold
      then: writes the line with `did not hold` and opens the pull request all the same; it
        fixes nothing
    - stops there (DE-00000105). It does not run `close_work.py` or `archive_work.py`, does not
      merge a pull request, its own included, and does not push to the base branch. It does not
      change the card (its frontmatter or any section), a check file another session wrote,
      or the observation that collects the deferred checks.
  why_a_file_per_check: the card has one writer, the PO session. Two device sessions that
    check different criteria of one card add different files, so their branches merge without
    a conflict and both checks remain.
  the_user:
    - tells the PO session that the check is done, and names the pull request or the card
  the_po_session:
    - closes the card when the user has said so, by `when_the_users_check_arrives` below. Until
      then the card stays open, and the pull request stays unmerged.
    - if: the criterion names the machine the PO session runs on
      then: runs the check itself after the merge, without waiting for the user's word, and
        closes by `when_the_users_check_arrives` below (R-00000443)
when_the_users_check_arrives:
  - if: a device session recorded the check
    then: what arrives is the user's word that the check is done. Read the pull request's diff.
      When it only adds files under `.stage/state/checks/<that card's id>/`, merge it by
      "Merge a pull request" and continue from the updated base branch. When it changes anything else, do not merge it:
      tell the user which paths it changes. Then, in one commit, copy each check file's
      `- Checked` line onto the card's `## Verification` unchanged and delete the file. A check
      file that exists is a check the card does not carry: `started_cards.py` lists it under
      `## Checks recorded, not on the card yet`, and `close_work.py` stops while the card has
      one, because the reviewer reads the card and not the file.
  - if: the user reports the result and no device session recorded it
    then: write it on the card's `## Verification` as one `- Checked` line per criterion
      (`operations/review.md`, "A check recorded on the card", owns the form: the date, the
      machine, the commit, the command or action, and what it showed)
  - if: the criterion names the machine the PO session runs on
    then: what arrives is the PO session's own check, not the user's word. Run it on a tree that
      holds the card's change and write it on the card's `## Verification` as one `- Checked`
      line per criterion, in the same form (R-00000443)
  - always: remove the criterion's `Waiting on user:` line, or its `## Next action` line that
      names the PO session's own check, and check the observation's line
  - if: the check does not match the criterion's words and the user says how to judge it
    then: add a `- User verdict` line with the user's words under the `- Checked` line
  - if: the open criterion states a trial
    then: what arrives is the trial, not the user's check. When the work that runs it is done,
      write one line for the criterion on the card's `## Verification`: the `- Observed` line
      when a verify session did the work (`stage-orchestra`, "Start a verify session", owns
      the form), else a `- Checked` line in the form above. Remove the criterion's
      `## Next action` line and check the observation's line.
  - close from a worktree at the squash commit as in step 4; that close review is the card's
    first, and it judges every criterion: the ones a command can show by running, the ones
    only a whole session, the user's machine, or the user can show with method `read` from
    those lines
  - if: the check or trial shows a criterion does not hold, and no user verdict says it holds
    then: the card goes back to a PM session; its fix merges through a new pull request
```

## Merge a pull request

The PO session merges every pull request of its project: a closed PM session's card, a card
that stays open, a device session's pull request, a release. Before it presses the merge button
it merges the base branch into the pull request's branch with git and pushes. It does so for
every pull request, not only for one the button reports as conflicting.

GitHub's merge button ignores `merge=union`. Two branches that each add a line to a plugin
`CHANGELOG.md` or a row to an official archive index merge cleanly in git (DE-00000091), and the
button refuses the second pull request as conflicting. A pull request branch that already holds
the base branch gives the button nothing to merge by content, so the button's answer no longer
depends on that attribute.

```yaml
before_the_merge_button:
  - `git fetch origin`
  - check out the pull request's branch at its pushed head. For a branch another session
    pushed (a device session's): `git fetch origin <branch>` and
    `git switch <branch>`.
  - `git merge origin/<base branch>`
  - if: git prints `Already up to date.`
    then: the branch already holds the base branch; push nothing
  - if: git makes a merge commit and stops on no path
    then: edit no line of the merge; continue with `after_the_merge`
  - if: git stops on a conflict
    then: the path has no `merge=union`. Resolve it in the files git names and commit the
      merge (DE-00000107: the commit gate lets a merge commit that resolves a conflict
      through, whichever command makes it). Do not press the merge button to find out.
after_the_merge:
  - if: the pull request's branch holds a release commit and the merge brought a card's
      changelog entry from the base branch
    then: follow the project's rule for a release branch that takes the base branch before
      pushing. A project that releases with `scripts/release_plugin.py` runs
      `release_plugin.py <plugin-directory> --check-released`; when it fails, move each entry
      it names from the released section to `## Unreleased` and commit.
  - push the branch
  - the push changes the pull request's head commit, so CI runs again. Wait for that run, then
    count its jobs by `ci_jobs_before_merge`. A run on an earlier head does not count.
ci_jobs_before_merge:
  read: the whole list of jobs of the CI run on the pull request's head commit, not the end of
    its output — a failed job earlier in the list does not show at its end (R-00000372)
  count: the jobs whose result is not a pass — failed, cancelled, timed out, or not finished
  rules:
    - if: the count is 0
      then: press the merge button
    - if: the count is not 0
      then: do not merge, and name each job that did not pass
between_the_push_and_the_button:
  - if: the base branch gained a commit after `git fetch origin`
    then: start `before_the_merge_button` again. One PO session merges at a time
      (`stage-orchestra`, "One PO session at a time"), so this happens only when something
      else pushed to the base branch.
```

What the merge leaves: a pull request may gain one merge commit. Lines that union keeps may
stand in another order than the two branches added them.

## What this does not cover

- Running Codex itself in the cloud.
- Promotion of the cards' decisions; those follow the usual promotion path.
