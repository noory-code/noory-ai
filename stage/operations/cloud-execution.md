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
  `scripts/subsession_brief.py` gets an index of the records at the end of its brief ("Session index").
- A PM session does not read this document: its brief carries the report's form and the
  command that checks it before the push, `import_executor_report.py --check` (DE-00000115).

## Session index

The session index is made from the records (DE-00000100). A session on the device prints it with
`python3 <plugin>/hooks/stage_context.py --project-root .`; the SessionStart text names that command
and carries only counts. A cloud session has no hook, so `subsession_brief.py` ends every brief with
the index, built by the same function (`hooks/stage_context.py`, `session_index`).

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
  printed: 10000 characters
  brief: 10000 characters, the brief and the index together
over_the_limit:
  never_shortened: what is being done now, and the brief itself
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

A card's `## Sessions` names each session that worked on it, so a later reader can open its
transcript. The PO session writes the line with the session's report; a session working alone on
the device writes its own.

```markdown
## Sessions

- session_01AbC… — pm — 2026-11-23 — opened from the index: DE-00000094, DE-00000100 — cost 4.29 USD at close 2026-11-25
- session_01XyZ… — verify — 2026-11-24 — opened from the index: none — cost not available: get_session has no usage
```

```yaml
one_line_per_session:
  - the session id as the platform prints it; `unknown` when the host gives the session none
  - its role: `po`, `plan`, `pm`, `verify`, or `research` (DE-00000103); an older line keeps
    `work` (`pm`), `orchestrator` (`po`), `planning` (`plan`), `discussion`, or `consolidation`
  - the date it reported
  - "opened from the index: <ids>": the records the session says it opened because the session
    index listed them, copied from its report; `none` when it opened none; `not reported` when
    the report does not say
  - the cost tail (DE-00000112), on every line but `po`'s, which the PO session adds right
    before the close from `get_session`:
    - if: it returns `external_metadata.usage.cost_usd`
      then: append `— cost <usd> USD at close <date>`, rounded to two decimals
    - else: append `— cost not available: <reason>`, for example `get_session has no usage`
```

The cost tail is a snapshot: it leaves out later turns and the PO session's own cost
(DE-00000112).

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

   The reviewer judges by running (DE-00000101), so the stand-in lets it run any shell command
   and write only the verdict file; never write a verdict by hand. What the code holds:
   `close_work.py` fails the review when a project file changed, and warns and writes
   `- Reviewer traces at close` for an ignored file or a read of `~/.claude` or GitHub
   (`operations/review.md`, "What the close sees of the reviewer");
   the stand-in denies `git push` and `git commit` on the command line. Nothing holds the case where
   the reviewer changes something outside the repository: record an observation when you see one
   (DE-00000101).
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
   starts, and it pushes no commit until the PO session answers.
2. Run `prepare` (`stage/scripts/close_pm_card.py`, DE-00000113; its docstring lists each step).
   The subject is `<type>(<scope>): <the card's whole change> (<W-id>)`, not the PM session's last
   step. When the PM session's branch is not at the reported commit, it stops: ask the PM session
   which commit to review and run it again with that commit.

   ```bash
   python3 stage/scripts/close_pm_card.py --project-root . prepare <W-id> --pm-branch <branch> \
     --reported <reported-sha> --subject "<type>(<scope>): <the card's whole change> (<W-id>)"
   python3 stage/scripts/close_pm_card.py --project-root . finish <W-id> \
     --promotion <final-choice> --trailer "<commit trailer>"
   ```

3. Write and commit the retrospective and its link on the card, the PM session's `## Sessions`
   line ("Sessions on the card"), and the report's `## Progress` lines. The close review
   is the only gate; a verify session passes nothing first. `finish` refuses the close until the
   card has a cost tail on every `## Sessions` line but `po`'s, a `- Observed` line from each
   `verify` session, and `Follow-up candidates: registered <n>, discarded <m>` in `## Progress`
   (DE-00000116; `operations/before.md`, "Follow-up candidates"). What it cannot see:

   ```yaml
   before_closing:
     - if: a criterion only the user's machine or the user can show has no `- Checked` or
         `- User verdict` line (`operations/review.md`, "A check recorded on the card")
       then: write it from the prose or check file that records the check; with no check, take
         "Merge a card that waits for the user's machine" or ask the user
     - if: a criterion states a trial (`operations/verification.md`, "Rules") with no
         `- Observed` or `- Checked` line
       then: run the trial and write the line; when it can run only after the merge, take
         "Merge a card that waits for the user's machine"
   ```

4. Run `finish`. When the review needs the Codex companion and none is installed, a card whose
   `environment` is `cloud` is reviewed through `claude_review_companion.py` and the card says so;
   any other card stops. When the review fails, `finish` commits the `rejected` line and pushes
   nothing: keep `.stage/.runtime/driver/logs/<W-id>.md`, send the failed criteria to the PM
   session, and take "Import again after a rejected close review".
5. Open the pull request from the PO session's branch and merge it by "Merge a pull request".

A PM session that managed an epic leaves one commit per story, each with that story's executor
report. Bring them over one by one instead of squashing (`git cherry-pick <story-commit>`, oldest
first), re-run each story's checks at its commit, and close it as in "Close" above. Each story of an epic started with
`--review` is `review: pending` ("Register or start"), so its close runs the review and accepts
`--review-commit <story-commit>`. Close the stories without `--archive`, then close and archive
the epic.

### Import again after a rejected close review

The PO session's branch holds the first squash commit and the `rejected` line's commit; the PM
session's branch holds both attempts as its own commits, so the second squash conflicts in every
file both changed (W-00000410).

```yaml
first_squash_commit:
  - leave it where it is: do not reset, revert, amend, or rebase it. The branch is pushed, and
    the commit that records the `rejected` line stands on it.
second_squash:
  - `git fetch origin <pm-session-branch>`, then `git merge --squash FETCH_HEAD` (by hand:
    `close_pm_card.py` stops on a branch that already holds the card's squash commit)
  - if: a path conflicts and the PM session's branch changed it
    then: take the PM session's file whole — `git checkout FETCH_HEAD -- <path>`
  - if: a path conflicts and it is a `.stage/` record the PO session wrote
    then: keep the PO session's file — `git checkout HEAD -- <path>`
  - confirm the code equals the PM session's branch before committing:
    `git diff FETCH_HEAD -- <the card's scope paths and every path the report lists>`
    prints nothing; else resolve again
  - commit with `git commit -F <file>`: the subject `<type>(<scope>): <the card's whole change>
    (<W-id>)`, the body `git log -1 --format=%b FETCH_HEAD` unchanged (the newest report)
then:
  - re-run the card's stored checks
  - import with one `--commit` per squash commit, oldest first ("Import the report"):
    `import_executor_report.py <W-id> --commit <first-squash> --commit HEAD`
  - close with `--review-commit <first-squash> --review-commit HEAD`, so the review gets both
    attempts' paths; the retrospective keeps its id and covers both attempts
  - close with `close_work.py` as in "Close" above, then commit, merge `origin/main`, and push
```

### Merge a card that waits for the user's machine

A card's code may merge while the card stays open (W-00000372, W-00000407) when every criterion
still open after step 3 is one of the kinds below and has no line on `## Verification` yet. The
close review judges such a criterion only from a line on the card (`operations/review.md`,
"A check recorded on the card"), and fails it while there is none.

| Open criterion | Merge with the card open when | Otherwise | `## Next action` line |
|---|---|---|---|
| only a machine other than the PO session's can show it (another OS, an installed plugin, a device) | the user has said to merge without waiting for its check | ask the user: wait for the check, or merge with the card open | `Waiting on user: <what to run or look at, and on which machine> (<which criterion>). <the device-session sentence>` |
| the machine the PO session runs on shows it | its check can run only after the merge, for example on the released, installed plugin | run the check on a tree with the change, write its `- Checked` line, close as in step 4 (R-00000443) | the next step in words: the PO session runs the check after the merge (<which criterion>) |
| a trial of a changed procedure or a new path (`operations/verification.md`, "Rules") | the trial can run only after the merge; no word from the user is needed (R-00000404, R-00000418, R-00000420) | run the trial, record its line, close as in step 4 | the next step in words: which work runs the trial and which session does it (<which criterion>) |

A criterion a command can judge, or one whose line is already on the card, takes step 4. Only
a `Waiting on user:` line waits for the user; the other two rows write the next step in words.

```yaml
before_the_merge:
  - step 1, then squash and re-run the checks by hand: `git fetch origin <pm-session-branch>`,
    `git merge --squash FETCH_HEAD`, commit with the subject of step 2 and the PM commit's body,
    and run the card's stored checks. Run neither `prepare` nor `finish`: `prepare` imports the
    report and reserves the retrospective, which this path leaves to the close
  - no close review runs, no report is imported, no retrospective is written, and the card
    stays in `.stage/work/current/` with its status unchanged
written_on_the_card:
  - under `## Progress` — the checks the PO session re-ran at the squash commit, and the sentence
    `This change was merged without a close review.` For a trial, one sentence more: the code
    merged under the trial rule of `operations/verification.md`, and the user was not asked
  - under `## Next action` — the line of the table above, one per open criterion
  - the device-session sentence is one sentence on the same line, written in the project's
    document language (`.stage/settings.json`, `language`). It says four things: the session
    that runs this check writes its `- Checked` line in a new file under
    `.stage/state/checks/<this card's id>/`, it does not edit this card, it opens a pull
    request, and it does not close the card. It ends with the pointer, kept in English as written:
    ``(`operations/cloud-execution.md`, "Merge a card that waits for the user's machine")``.
    The token `- Checked` and the path, with the card's real id, stay in English too. A device
    session gets no brief (DE-00000106); this sentence is where it reads where to write and
    where to stop. The
    whole line stays one line; `started_cards.py` prints it by its `Waiting on user:` start.
written_outside_the_card:
  - one unchecked line per open criterion, with the card id, in the project's open observation
    that collects checks deferred to the user's machine (this repository's is O-00000062)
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
  the_user:
    - tells the PO session that the check is done, and names the pull request or the card
  the_po_session:
    - closes the card when the user has said so, by `when_the_users_check_arrives`; until then
      the card stays open and the pull request unmerged
when_the_users_check_arrives:
  - if: a device session recorded the check
    then: what arrives is the user's word that the check is done. Read the pull request's diff.
      When it only adds files under `.stage/state/checks/<that card's id>/`, merge it by
      "Merge a pull request"; when it changes anything else, do not merge it and tell the user
      which paths it changes. Then, in one commit, copy each check file's
      `- Checked` line onto the card's `## Verification` unchanged and delete the file
      (`close_work.py` stops while a check file exists).
  - if: the user reports the result and no device session recorded it, or the criterion names
      the machine the PO session runs on and the PO session ran the check itself (R-00000443)
    then: write it on the card's `## Verification` as one `- Checked` line per criterion
      (`operations/review.md`, "A check recorded on the card", owns the form)
  - always: remove the criterion's `Waiting on user:` line, or its `## Next action` line that
      names the PO session's own check, and check the observation's line
  - if: the check does not match the criterion's words and the user says how to judge it
    then: add a `- User verdict` line with the user's words under the `- Checked` line
  - if: the open criterion states a trial
    then: when the work that runs it is done, write its `- Observed` line (a verify session's,
      `stage-orchestra`, "Start a verify session") or else a `- Checked` line, remove its
      `## Next action` line, and check the observation's line
  - close from a worktree at the squash commit as in step 4; that close review is the card's
    first, and it judges every criterion: the ones a command can show by running, the ones
    only a whole session, the user's machine, or the user can show with method `read` from
    those lines
  - if: the check or trial shows a criterion does not hold, and no user verdict says it holds
    then: the card goes back to a PM session; its fix merges through a new pull request
```

## Merge a pull request

The PO session merges every pull request of its project. Before the merge button it merges the
base branch into the pull request's branch with git and pushes, for every pull request: the
button ignores `merge=union` and refuses two branches that each add a changelog line, which git
merges cleanly (DE-00000091). `close_pm_card.py finish` has already done this for a closed PM
session's card when the base branch has not moved since.

The pending-decision index (`.stage/decisions/index.md`) merges with `merge=union` too
(DE-00000122). It is the one union file whose rows change and disappear, so the merged table can
hold a row twice or in the wrong order. `refresh_decision_index.py` writes the table again from
the records, and the audit reports an index nobody refreshed as DECISION004.

```yaml
before_the_merge_button:
  - `git fetch origin`; check out the pull request's branch at its pushed head (another
    session's branch: `git fetch origin <branch>` and `git switch <branch>`)
  - `git merge origin/<base branch>`
  - if: git prints `Already up to date.`
    then: push nothing
  - if: git stops on a conflict
    then: resolve it and commit the merge (DE-00000107); do not press the button to find out
    one_file_is_resolved_by_a_command: `.stage/decisions/index.md` conflicts only in a checkout
      whose `.gitattributes` lacks its `merge=union` line. Edit no row of it: run
      `python3 stage/scripts/refresh_decision_index.py --project-root .`, which writes the table
      again with the conflict markers inside it, then `git add .stage/decisions/index.md`.
      Resolve every other conflicted file as before, then commit the merge
  - after a merge that was not `Already up to date.`, run
    `python3 stage/scripts/refresh_decision_index.py --project-root .`, then `git status --short`
  - if: `git status --short` names a file (the command wrote `.stage/decisions/index.md` again,
      or filled a title in `.stage/official/decisions/index.md`)
    then: commit what the command changed, alone, as its own commit after the merge commit
  - if: the branch holds a release commit and the merge brought a card's changelog entry
    then: run `release_plugin.py <plugin-directory> --check-released` and move each entry it
      names to `## Unreleased`
  - push the branch, and wait for the CI run on the new head commit
ci_jobs_before_merge:
  - read the whole list of jobs of the run on the head commit, not the end of its output, and
    count the jobs that did not pass: failed, cancelled, timed out, or not finished (R-00000372)
  - if: the count is 0
    then: press the merge button
  - else: do not merge, and name each job that did not pass
  - if: the base branch gained a commit after `git fetch origin`
    then: start `before_the_merge_button` again
```

## What this does not cover

- Running Codex itself in the cloud.
- Promotion of the cards' decisions; those follow the usual promotion path.
