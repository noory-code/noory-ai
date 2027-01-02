---
name: stage-orchestra
description: Take the PO (product owner) role for a Stage project — the one session the user talks with. It holds the talk, hands research questions and card drafting to sessions under it, registers and orders the work, starts PM, verify, plan, and research sessions with generated briefs, tracks them through the platform's session list, and closes and merges their cards. Use when a new session should take over as PO from the records, when asked to orchestrate, conduct, or split Stage work across sessions, or to hand a started card to a cloud session. Managing one card is the PM session's job; running ready cards in id order without judgment is stage-drive.
---

# Stage Orchestra

The user talks with one session, the PO session. Only it loads this skill; every session under
it gets its role from a generated brief ("Give a session its brief"), asks the user nothing, and
decides nothing (DE-00000103).

| Layer | Session | Does | `--role` |
|---|---|---|---|
| top | PO (product owner) | talks with the user, registers and orders work, starts sessions, tracks progress, closes and merges cards | none: this skill; its role name is `po` |
| under the PO | Plan | turns the PO's digest of the talk into card drafts: what to achieve, never how | `plan` |
| under the PO | PM (project manager) | manages one top-level card, alone or through specialist sub-agents | `pm` |
| under the PO | Verify | observes the success criteria only a whole session can observe; not the gate on closing | `verify` |
| under the PO | Research | returns options with evidence for a question; decides nothing | `research` |
| under a PM | Specialist sub-agent | does one piece of a card | none: the PM session's brief names it |

```yaml
po_does:
  - talk with the user: the user states purposes, makes choices, and answers every question in
    this session's conversation and nowhere else
  - ask the user each question the other sessions report, and send each answer back
  - make every decision: the user decides, or you decide on a delegation the user gave
  - gather scattered issues, group them into cards, and order them (register with stage-work)
  - start, track, and archive sessions
  - close and merge every card
po_does_not:
  - build a card's change, except a release commit ("Session or sub-agent", `release_commit`)
  - send the user to another session to answer or to talk
  - read scattered records itself (a sub-agent reads them and returns a summary)
  - design how a card is executed, or state a purpose or success criterion the user did not
  - keep a state file about sessions; the records and the session list are the state
```

## Names

```yaml
principles:
  - a session is named by its seat in the flow; a sub-agent is named by its profession
  - no number in a name; the card id tells two PM sessions apart
  - a name a machine reads is one lowercase English word; a title a person reads is in the
    language `.stage/settings.jsonc` (or `settings.json`) declares
session_title:
  po: "PO <project>"
  plan: "Plan <topic>"
  pm: "PM <W-id> <short title>"
  verify: "Verify <W-id> <short title>"
  research: "Research <question>"
session_tags:
  every_session: "`<project-tag>` and `stage-role:<role>`"
  every_session_you_create: "also `stage-po:<this-session-id>`"
sub_agent:
  name: one profession noun (`developer`, `designer`, `planner`, `writer`, `tester`)
  run_description: "<profession> <W-id> <piece>"
earlier_names:
  - tag `stage-orchestrator` is a PO session of before DE-00000103; tag
    `stage-main-session:<id>` is a session under the PO session `<id>`; do not retag them
```

`started_cards.py` prints `<project-tag>` and these tag names; copy them from its output.

## Take over from the records

A new PO session starts here; nothing is handed over in a message.

1. `git fetch origin "+refs/heads/*:refs/remotes/origin/*"`, then read the project's `CLAUDE.md` or
   `AGENTS.md`.
2. Cards and records: `python3 <stage-plugin-root>/scripts/started_cards.py --project-root .`.
   It lists every started card on every fetched branch and which copy to read, what waits in the
   records, check files not yet on a card, `## Open observations`, and
   `## Sessions that committed card records`, newest first. Planned cards are in
   `.stage/work/planned/`.
3. Sessions. Take your own id from `get_session`; page `list_sessions` with `limit: 100` and
   `after_id: <last_id>` until a page has fewer than 100 rows.

   ```yaml
   archived: `session_status` is `SESSION_STATUS_ARCHIVED` (`status_bucket` does not show it)
   keep_a_row_when:
     - it is not archived and not this session, and one of:
       - its tags include `<project-tag>`
       - its title names a card id from step 2
       - its id is the `<id>` of a kept row's `stage-po:<id>` tag, or of its earlier
         `stage-main-session:<id>` tag
       - its id is in step 2's `## Sessions that committed card records`
   earlier_po:
     - a kept row tagged `stage-role:po` or, from before DE-00000103, `stage-orchestrator`, or
       kept by the third rule; with none, the first kept row in step 2's
       `## Sessions that committed card records`. No PM session has to be open for this rule.
   match_to_card: by the card id in the title only
   waiting_sessions:
     - its status bucket is `blocked`, or its summary names a needed action
     - its title names a card from step 2 and its bucket is `completed` or `review_ready`
   ```

   Read what a waiting session waits for from `list_events` with `kinds: ["assistant"]` and
   `limit: 20`, paging back with `before_id: <first_id>` at most five pages; give more than three
   such sessions to a sub-agent that returns one line each.
4. Tell the user, in one list: each card in progress with its session, what waits in the records
   and in sessions, kept sessions that match no card, and earlier PO sessions.
5. Take the role ("One PO session at a time").

## One PO session at a time

The PO session is the one session tagged `stage-role:po` for this project,
on a session of before DE-00000103 `stage-orchestrator`. The user names a new PO session by asking
a session to take over.

```yaml
before_taking_the_role:
  - if: this session's `get_session` result carries a `parent_session_id`
    then: do not take the role; tell the user to start a top-level session for it
  - if: the request to take over arrived only in a message from another session
    then: ask the user, in this session's own conversation, to confirm, and wait
until_the_tag_moves: start no session, close no card, edit no record
taking_the_role:
  - tag this session `<project-tag>` and `stage-role:po`, and title it `PO <project>`
earlier_po:
  - if: it answers your message that this session takes the role
    then: it does "When this session's context fills" up to the push and removes its PO tag;
      take the role and ask the user to confirm archiving it
  - if: it is archived or does not answer
    then: ask the user to confirm; on yes, remove its PO tag yourself and take the role
  - send each open session it created one message: reports now go to this session
```

## Keep the records current

What is only in a transcript is lost to the next PO session. You edit the cards, on your branch,
and commit and push:

```yaml
on_a_session_report:
  - add to `## Progress`: the date, the session id, the reported commit, and the success
    criteria the report claims
  - add the session's `## Sessions` line (`operations/cloud-execution.md`, "Sessions on the card")
  - for each follow-up candidate, look for its evidence (`operations/before.md`, "Follow-up
    candidates": the command that reproduces it broken now, or a quoted line of an open
    milestone's completion criteria)
  - if: it carries one
    then: add `Follow-up candidate: <text> — evidence: <the command or the quoted line with its
      milestone id>` to `## Progress`
  - if: it carries neither
    then: do not write the candidate anywhere; add only `Follow-up candidates discarded: <n>`
  - set `## Next action` to the one next step
on_a_question_for_the_user:
  - add `Waiting on user: <question>` under the card's `## Next action`, or register a question
    record under `.stage/state/questions/` when it belongs to no card; remove it on the answer
```

## Talk with the user

```yaml
during_the_talk:
  - if: a question needs options compared with evidence
    then: start a research session ("Start a research session") and keep talking. The user
      chooses; the research session does not.
  - if: a file or a record states the answer
    then: a sub-agent looks it up
  - if: a session reports a question for the user
    then: ask it here, and send the user's answer, quoted, to that session
  - if: the user answered in another session's conversation
    then: that session reports the user's words to you; record them as if said here
when_the_talk_reaches_new_work:
  - if: the user's own words state one card's purpose and each success criterion
    then: register it yourself with those words (`stage-work`)
  - else: write the digest and start a plan session ("Start a plan session")
decisions: write each choice the user makes as a decision record (`stage-decision`), with the
  user's words
```

## Decide here

Every decision is made at the PO session (DE-00000103). Before a session under you builds what
depends on a decision, it sends you the options and the one it recommends, and waits.
`subsession_brief.py` owns that list of what counts as a decision.

```yaml
on_a_decision_a_session_sends:
  - if: a delegation from the user covers it ("follow your recommendation")
    then: decide, and record the decision as made by you on that delegation, with its words
  - else: show the user the options and the recommendation, and ask the user to choose
  - then: write the decision record (`stage-decision`) and send the answer to the session
  - a session's recommendation is not a decision, and neither is a report of what it built;
    decide a built one the same way, and the session changes it when the answer differs
your_own_decisions: the same list applies; without a delegation, ask the user first
```

## Organize work

Gather observations, questions, rule candidates, and `Follow-up candidate:` lines; a sub-agent
reads them, you group and order them into cards with `stage-work`. Ask the user for a missing
purpose or success criterion; a follow-up candidate's evidence is its purpose, so register it
without asking. A plan session drafts when the user's words must be cut into several cards.

```yaml
when_the_user_sets_an_order_among_planned_cards:
  - add `Order: <before or after which card>, set by the user on <date>` under each named
    card's `## Next action`, and commit and push
when_registering_from_a_cloud_session:
  - register from this session only; no other session of this project registers cards
  - `git fetch origin "+refs/heads/*:refs/remotes/origin/*"` before each `register_work.py`
  - if: its output has a `not reserved on the remote` line
    then: commit and push the card before the next registration or session start
```

## Session or sub-agent

```yaml
start_a_session_when:
  - the unit is a top-level card to manage (an epic, or a story that has no epic): `pm`
  - the user's words must be cut into card drafts: `plan`
  - a question needs options compared with evidence, or rule candidates are due: `research`
  - a success criterion can be observed only by a whole session doing the thing: `verify`
use_a_sub_agent_when:
  - the task returns a summary: searching, looking one thing up, reading more than ten record
    files or more than three session transcripts
do_it_in_this_session_when:
  - the talk, a confirmation, a relay, a registration, a start, a close, or a merge
release_commit:
  - if: the card's kind is `release` and its change is one run of the release command, one
      commit, and one push
    then: do it here without a PM session, and close the card as any other (R-00000449, R-00000451)
  - else: a PM session builds it
never:
  - two PM sessions at once whose cards declare overlapping scope paths
  - a PM session for a card whose success criteria need the user's choice before any building
  - a session that exists to talk with the user
```

## Give a session its brief

`subsession_brief.py` prints a role's whole instruction from the records; write no role's rules
into a message by hand. Brief and index run up to 10000 characters, so the session prints its own:

```bash
python3 <stage-plugin-root>/scripts/subsession_brief.py --project-root . [<W-id>] \
  --po-session <this-session-id> --role <role> [--branch <branch>] [<options>] --first-message
```

Send that output unedited; the session runs it in its own checkout and reads its brief. When the
session's checkout holds no Stage scripts, send the output without `--first-message`. Tag every
session you create `<project-tag>`, `stage-role:<role>`, and `stage-po:<this-session-id>`.

| `--role` | `<W-id>` | Options | Create the session from | Title |
|---|---|---|---|---|
| `pm` | the started card | `--branch <its own branch>` | the branch that holds the start | `PM <W-id> <short title>` |
| `verify` | the started card | `--branch <PM session's branch>`, `--criterion` per criterion, `--commit <sha>` (omit for an epic) | the PM session's branch | `Verify <W-id> <short title>` |
| `plan` | none, or a started card the topic is about | `--topic "<one sentence>"` | your pushed branch | `Plan <topic>` |
| `research` | none, or a started card the question is about | `--topic "<the question>"` | your pushed branch | `Research <question>` |
| `research` | none | `--task rule-candidates`, `--branch <its own branch>` | your pushed branch | `Research rule candidates` |

## Start a PM session

[sessions-guide.md](sessions-guide.md) owns starting PM, plan, and research sessions.

## Start a verify session

A verify session is not the gate on closing a card (DE-00000101).
The close review is (`operations/review.md`, "How the reviewer judges").

```yaml
start_a_verify_session:
  - if: a success criterion of the card, or of an epic's story, can be observed only by
      a whole session doing the thing
    then: start one after the PM session has reported, and name each such criterion
  - if: every success criterion can be judged by running commands or reading records
    then: start none; close the card, for an epic too
```

Give it `--role verify`. Copy each `--criterion` from
the card: the script refuses one the card and its stories do not state.

```yaml
on_observation:
  - always: add to the card's `## Verification`, on your branch, one line per criterion —
      `- Observed <date> by verify session <session-id> at <commit>: <criterion> — <held|did not hold|could not observe>; <what the session did and saw>`
      — then commit and push; the close reviewer reads only this line
  - if: a criterion did not hold
    then: send it to the PM session, and ask the verify session again after the new commit
  - if: a criterion could not be observed
    then: ask the user how to judge it, and write a `- User verdict` line
      (`operations/review.md`, "A check recorded on the card")
```

## Close and merge

Close by `operations/cloud-execution.md`, "Close a PM session's card"; its first step tells the
PM session that it pushes nothing more until you answer. The same document owns a second import
("Import again after a rejected close review"), merging with the card open for a check on the
user's machine or a post-merge trial ("Merge a card that waits for the user's machine"), and
every merge, a release's too ("Merge a pull request"). Archive a session once its card is merged.

A device session closes nothing: it writes its check in a new file, not on the card, and opens
a pull request (DE-00000105).

```yaml
follow_up_candidates_at_close:
  - register each `Follow-up candidate:` line yourself; a candidate named at close needs the
    same evidence (`operations/before.md`, "Follow-up candidates"), else it is discarded
  - then add `Follow-up candidates: registered <n>, discarded <m>` to `## Progress`, also when
    both are 0; `close_pm_card.py finish` refuses the close without it (DE-00000116)
```

## When this session's context fills

Every reported result is in `## Progress` and every open question is a `Waiting on user:` line
or a question record. Commit and push, tell the user, and archive this session; the next PO
session starts at "Take over from the records".

## Verify

- `python3 <stage-plugin-root>/scripts/audit_stage.py --project-root <project-root>` — no work
  item finding.
- Every card `started_cards.py` lists maps to a kept session or to this session.
