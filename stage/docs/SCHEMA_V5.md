# Schema v5 — Work Hierarchy

Schema v5 makes the filesystem path the single source of truth for work scale and parentage.
Runtime scanners accept one shape only: epic, story, or action records below a lifecycle root.

## Record shapes

The same shape applies under `work/planned/`, `work/current/`, and
`official/work/archive/items/`.

```text
W-EPIC/
  _epic.md
  W-STORY/
    _story.md
    W-ACTION.md

W-INDEPENDENT-STORY/
  _story.md
  W-ACTION.md
```

- An epic is `<root>/<id>/_epic.md`.
- A top-level independent story is `<root>/<id>/_story.md`.
- A story below an epic is `<root>/<epic-id>/<story-id>/_story.md`.
- An action is a named Markdown file next to its story record.
- Actions cannot have children.
- Work records do not carry `parent` frontmatter. Their directory placement owns parentage.

Lifecycle moves operate on the top-level directory. A hierarchy is therefore started, closed,
and archived as one move unit while each record keeps its own lifecycle fields and retrospective.

## Work record questions

Every planned and current work record asks for `Purpose`, `User value`, `Scope`, `Risks`,
`Success criteria`, and `Next action`. `Purpose` is exactly one sentence at each scale, with no
character limit. A child states only its own contribution instead of repeating an ancestor's
purpose.

Scale determines the remaining planning questions:

| Scale | Questions |
|---|---|
| Epic | `Stories` lists the stories that combine into the epic. |
| Story | `Actions` lists the actions that combine into the story. |
| Action | `Source` names what produced the indivisible step, and `Dependencies` names what it waits for. |

A current record keeps the same questions as its planned counterpart. It additionally carries
`Related truth`, `Sessions`, `Progress`, and `Verification`, which are filled as execution
advances (`Sessions`: `operations/cloud-execution.md`, "Sessions on the card"). The
retrospective and the promotion decision are owned by the retrospective file; a card carries no
section for either. Record-section headings are machine tokens and remain English for every
project language.

A story or action registered with `register_work.py --maintenance` restores something that
worked before. It carries `maintenance: true` in frontmatter after `kind:`, asks only `Purpose`
(what broke) and `Success criteria` (how it stands again) beside `Scope` and its scale section,
and omits `User value`, `Risks`, `Next action`, and `Related truth`. It has no `milestone:`.
Cards registered before these rules keep the sections they were written with.

### Long-term purposes

A project can list what its work is for in one file and have each new card name one entry. It is
off until `.stage/settings.json` names the file, relative to the project root:

```json
"purposes": ".stage/purposes.md"
```

Each `## <name>` heading in that file is one long-term purpose, with one or two lines under it:

```markdown
## Readers find an answer fast

A reader opens the page and sees the answer first.

## Keep what works working (maintenance)

What worked yesterday works today.
```

`(maintenance)` at the end of one heading marks the purpose a `--maintenance` card takes. The mark
is not part of the name, and a name has no quotes or brackets around it. `hooks/stage_purposes.py` is the only reader of the setting and the file.

With the setting:

- `register_work.py` needs `--serves "<name>"` on every card, planned cards and actions included.
  With an empty or unknown name it makes no card, and prints the names and the command to run again.
  A current card that is not a maintenance card also needs `--next-action`. One refusal names all
  that is wrong or missing, and its command leaves out the options that were wrong.
  `--maintenance` fills the name in, and is refused when no heading carries the mark.
- The card carries that name in `serves:` and has no `milestone:`. Its sections are `Purpose`,
  `Success criteria`, and `Next action` (`--next-action`). `Verification`, `Progress`, and
  `Sessions` are added with their first line; `close_work.py` adds the first two.
- `start_work.py` starts no card with `serves:` and an empty `Next action`, a maintenance card aside.
  It looks at every card of the tree that is not rejected.
- `--milestone` and `--scale epic` are refused. The session-start text and the session index leave
  milestones out, and a card's context gives the long-term purpose in place of its theme and
  milestone.
- Cards without `serves:` stay valid, and keep their milestone, parent, and sections.
- A brief of `subsession_brief.py` names the file and the card's long-term purpose, and asks a plan
  session for the purpose of each draft.
- The audit reports `PURPOSE001` when the file cannot be read, has no `##` heading, has one without a
  usable name, repeats one, or marks more than one as maintenance.

Turning the setting off turns all of this off. A short card that is still open then needs
`## Verification`, and `## Progress` when its executor reported, added by hand before it closes.

## Rejected planned work

`rejected` is a terminal status in both `work/planned/` and `work/current/`, but the two locations
record different histories.

- A hierarchy rejected in `work/planned/` never entered the current lifecycle. Every record in the
  move unit must be `rejected`; its card body owns the rejection reason, and archiving requires no
  retrospective.
- A hierarchy rejected in `work/current/` was started. Every record still requires a completed
  retrospective and its `retrospective_ref` before archiving.
- An archive intent may name a rejected planned card. A promotion intent may not use a planned
  card as its work item.
- Starting a rejected planned card remains invalid. Its next lifecycle transition is direct
  archival, not start.

## Model and effort tiers

A project may name model and effort tiers in `.stage/settings.json`. Without `model_tiers` no
card records a tier, no tool exports or fills a model, and every behavior below is off.

```json
"model_tiers": {
  "scout":    {"claude": {"model": "haiku",  "effort": "low"},    "codex": {"model": "<model>", "effort": "low"}},
  "standard": {"claude": {"model": "sonnet", "effort": "medium"}, "codex": {"model": "<model>", "effort": "medium"}},
  "strong":   {"claude": {"model": "opus",   "effort": "high"}},
  "lead":     {"claude": {"model": "fable",  "effort": "high"}}
},
"tier_routing": {"*": "standard", "chore": "scout", "development": {"action": "standard", "*": "standard"}}
```

- `model_tiers` is a non-empty object of tier names. Declaration order is cost order: the first
  tier is the cheapest, and every reader compares cost only by that order.
- Each tier maps venue names to an object holding `model`, `effort`, or both, as non-empty
  strings written in that venue's own vocabulary. Stage never translates a value between venues.
  An omitted key is neither exported nor filled; a tier without a venue gives that venue nothing.
- `tier_routing` maps a work kind to a tier name, or to an object from scale (`epic`, `story`,
  `action`) to tier name with `"*"` as that kind's fallback. The top-level `"*"` covers every
  other kind. When nothing matches, the card records no tier.
- A routing entry that names an undeclared tier, a malformed table, or `tier_routing` without
  `model_tiers` is invalid: registration and start refuse, and runtime readers act as if no tiers
  were declared.
- `stage/hooks/stage_model_tiers.py` is the only reader of both settings.

A card records its tier in frontmatter `tier:`, after `venue:` (after `environment:` when present).
`register_work.py` writes the routed tier, or the declared tier passed with `--tier`, for current
and planned records alike; it refuses `--tier` naming an undeclared tier or used without
`model_tiers`. `start_work.py` fills a missing `tier:` on every record of the started unit and
keeps one already set. A person may edit `tier:` at any time; readers take the card's value at the
moment they run.

The driver exports the card tier's values as `STAGE_MODEL` and `STAGE_EFFORT`: the executor
receives its own venue's values, and the independent reviewer (and the close review in
`close_work.py`) receives the reviewer venue's values. A command applies the tier only by reading
the variables, for example `--model "$STAGE_MODEL" --effort "$STAGE_EFFORT"`; a command with a
literal `--model` keeps working and keeps its literal model. Each round's `### Driver commands`
entry in the work log adds one line when the card has a tier:

```text
Model tier (JSON): {"tier": "standard", "executor": {"venue": "codex", "model": "...", "effort": "...", "command_uses_model_env": true, "command_uses_effort_env": true}, "reviewer": {"venue": "claude", ...}}
```

`command_uses_*_env` records whether the command text names the variable; false means the round
ran without the tier's value.

In Claude Code, the PreToolUse hook applies the tier to `Agent` calls (Codex has no such tool).
The current cards are the driver's `STAGE_WORK_ITEM_PATH` card, or else every open leaf; only
cards with a declared `tier:` count, and nothing happens when none does. The ceiling is the
costliest of their tiers.

- A missing `model` or `effort` is filled from the tier's `claude` values through
  `hookSpecificOutput.updatedInput`, which carries every original input key. When the current
  cards have different tiers the call is denied instead, naming the tiers, because there is no
  single value to fill.
- A `model` that belongs to a costlier tier than the ceiling, or to no declared tier, is denied
  unless the `description` contains `[over-tier: <non-empty reason>]`. Effort never triggers a
  denial.
- `.stage/.runtime/model-usage/<session_id>.jsonl` holds one JSON object per line, each with
  `event`, `session_id`, `cards`, `tier` (the shared tier, or empty), and `ceiling`:
  - PreToolUse writes `over_tier_allowed` (`model`, `reason`) for an allowed over-tier call.
  - PostToolUse writes `agent_requested` for every Agent call that returns a subagent id,
    finished or launched in the background: `agent_id`, `status`, `requested_model`,
    `requested_effort`, `over_tier_reason`.
  - SubagentStop writes `agent_finished` when any subagent stops: `agent_id`, `agent_type`, and the
    `model` and `effort` it actually ran with. Effort comes from the event's `effort.level`; model
    comes from the last model request in `agent_transcript_path` (`api-request` `params.model`,
    or an assistant line's `message.model` when one is already written), and stays empty when
    that file is unreadable.
  The audit joins `agent_finished` with `agent_requested` on `agent_id` to find a stated reason.

`audit_stage.py` checks tiers through `scripts/audit_model_tier.py` (codes `TIER001`–`TIER007`,
listed in the `stage-audit` skill). Invalid tier settings and a current card naming an undeclared
tier are errors. For current cards only, it warns when the latest `Model tier (JSON)` line in the
card's work log differs from what the card's tier gives now or shows a command that does not read
the variables, and when an `agent_finished` record differs from the tier's `claude` values. A
model matches when the tier's model, without a trailing `[...]` qualifier, occurs in the recorded
model id (`haiku` matches `claude-haiku-5-5`).

## Model fallbacks on usage limits

A venue that offers several models can stop one of them on a usage limit while the others still
run. Two settings let the driver move to the venue's next model instead of failing the attempt or
treating the whole venue as down. Both stand without `model_tiers`, and without them nothing below
happens.

```json
"model_fallbacks": {
  "agy": [
    ["claude-sonnet-5-5-high", "gpt-oss"],
    ["gemini-4-argon-medium"],
    ["gemini-3.8-flash"]
  ]
},
"usage_limit_patterns": {"agy": ["RESOURCE_EXHAUSTED", "code 429"]}
```

- `model_fallbacks` maps a venue name to a non-empty list of model groups in preference order.
  A group is a non-empty list of models, written as the venue's command accepts them, that share
  one usage limit. A model appears at most once per venue (compared case-insensitively, without a
  trailing `[...]` qualifier).
- `usage_limit_patterns` maps a venue name to a non-empty list of Python regular expressions,
  matched case-sensitively against the role command's whole output. Stage hardcodes no venue's
  wording, because each CLI words its limit differently and may change it.
- A malformed setting is an audit error (`TIER006`); at runtime the driver then falls back for
  no venue. `stage/hooks/stage_model_tiers.py` is the only reader of both settings.

The rule applies to the executor and the independent reviewer, in the supervised driver
(`driver_supervised.py`), the unattended driver (`driver_unattended.py`), and the close review in
`close_work.py`. `scripts/driver_model_fallback.py` runs the turn:

- A run is a usage limit when the command exits non-zero and its output matches one of its venue's
  patterns. A passing run, or a failing run that matches no pattern, ends the turn as before.
- The first run uses the card tier's `STAGE_MODEL` (none when the card has no tier). After a usage
  limit the driver reruns the same turn with `STAGE_MODEL` set to the first model of the first
  group, in list order, that holds none of the models that already hit a limit in this turn. The
  tier's model outside every group spends no group, so the list then starts from its first group.
- A command switches model only by reading `$STAGE_MODEL`. When the command text does not name
  `STAGE_MODEL`, its first usage limit ends the turn as exhausted. The audit warns about it before
  a run (`TIER007`): for each venue in `model_fallbacks`, when `executors.<venue>` or
  `review.reviewers.<venue>` is set and does not contain `STAGE_MODEL`.
- Reruns stay inside the one turn and do not count as attempts. The executor's partial output stays
  in the working tree for the next model; a reviewer's partial verdict file is removed first.
  The number of reruns is bounded by the number of groups.
- When no unspent group remains, the turn ends with the line
  `[stage: every model group hit its usage limit] ...`. That spends no attempt and does not escalate
  the card: the supervised driver stops the round, the unattended driver discards the item's output
  and stops the run, and a close review run by the unattended driver restores the card and stops.
  Each prints `Outcome: blocked` with the next action to wait for the reset, add a group, or move
  the card to another venue through a venue exception decision. Moving to another venue is never
  automatic.

For a venue either setting names, each run adds one entry to the work log, and each usage limit
adds another:

```text
### Driver model
Model run: executor on agy with model "claude-sonnet-5-5-high"

### Driver model
Model fallback: executor model "claude-sonnet-5-5-high" on agy hit a usage limit (matched "RESOURCE_EXHAUSTED"); rerunning with "gemini-4-argon-medium"; the rerun is not an attempt
```

A run with no `STAGE_MODEL` is shown as `"(command default)"`.

## Finished record locations

A record's directory owns whether it is still live. Live drawers hold only records that still
apply; a finished record moves to its family's archive zone under `official/`. No record type
carries a status field for this — the location is the single owner (DE-00000057).

| Live zone | Archive zone | Mover |
|---|---|---|
| `decisions/pending` | `official/decisions/archive` | `archive_work.py`, with the card that consumed the pass |
| `proposals` | `official/proposals/archive` | the close command |
| `state/observations`, `state/questions` | `official/state/archive` | the close command |

`official/decisions/records` is unchanged: it holds decisions that still bind future work.

- A one-shot venue pass (`authorizes: venue_exception`) is never promoted into
  `official/decisions/records`. It moves to the decision archive when its work item archives.
- A proposal records its outcome as `accepted`, `rejected`, or `partial`. Location states that it
  is finished; the outcome field states which of the three.
- An observation or question keeps its closure reason in its body. Reopening is the same
  command in reverse.
- No lifecycle path moves these records by hand, and no path deletes one.

## Runtime boundary

`stage_record_paths.record_paths()` is the recursive filesystem boundary. Runtime work consumers
validate every returned work record with `work_record_scale()` and reject flat root-level
`W-*.md` files. There is no schema-v4 fallback in hooks, audit, close, archive, escalation,
drivers, or context rendering.

Indexes never assemble a flat work filename. They resolve the real record first and write a
relative link to that path.

## Migration

`stage-migrate` accepts schema v3 or v4 and finishes on schema v5.

- A v3 project first performs the historical responsibility relocation to schema v4.
- Every flat v4 card without a parent becomes an independent story.
- A card with an existing parent is placed below that parent's folder. A three-level chain maps
  to epic, story, and action; deeper chains fail before mutation.
- `parent` frontmatter is removed from every migrated card.
- If an archived child belongs to a live parent, the hierarchy is rejoined under the parent's
  lifecycle root. Its terminal disposition becomes `completed` or `rejected`, and its
  retrospective moves back to the live retrospective root.
- Active, review, planned, and archive indexes are rebuilt with actual relative record paths.
- The pending-decision index is refreshed after migrated work cards reach their final paths.
- Work guidance and templates are refreshed before schema activation.
- Audit findings present before migration form a baseline. The migration lists carried findings
  and fails only on findings introduced by the migration.

The direct `glob("B-*.md")` in `migrate_stage.py` remains solely as v3 migration input. B cards
are not work records in schema v5 and no runtime scanner recognizes them.

## Guidance refresh safety

The default guidance refresh derives each file's project-owned container from its current
localized template. One empty table or one empty list item declares that container. An empty
table carries the project's table data rows into the current template. An empty list carries each
project bullet item together with its indented continuation lines. Both merges preserve all
template text outside the container span byte for byte.

A template without an empty container is refreshed only when every non-empty, non-separator
project line also exists in the template. Otherwise the command skips the file, reports the
unexplained line count, and requires the operator to name the path explicitly for full
replacement. A populated list does not declare a container and stays in this branch. A template
with populated tables is skipped by default.

If the project document does not contain the container declared by the template, the default
refresh skips it instead of failing the command. Naming that path authorizes full replacement.
Two or more empty containers are refused as ambiguous, whether they are tables, lists, or one of
each.

An empty table standing beside a populated table is refused for the same reason: a template that
carries reference rows of its own leaves no way to tell which rows the project owns. An empty list
standing beside a populated list is not refused, because guidance prose routinely uses bullets and
refusing that shape would forbid a template from explaining itself above its own container. The
merge then aligns the project's lists with the template's by position.

## Failure and rollback

Before changing durable Stage files, the v4-to-v5 pass records the original `HEAD` and a
byte-for-byte snapshot of the durable `.stage/` tree, excluding `.stage/.runtime/`. It then
installs a maintenance marker. An interruption or verification failure leaves the marker and
journal in place so governed writes in that project fail closed. Excluded project paths and
paths outside that project remain writable. A successful migration removes its completed
journal.

After an interrupted or failed migration and before commit:

```bash
python3 stage/scripts/migrate_stage.py --project-root . --abort
```

The abort restores the exact snapshot and preserves unrelated runtime state. A chained v3
migration then restores its matching original git transaction as well. Journals from unrelated
older transactions are reported and ignored. A successful migration removes its journals and is
not abortable; review its working-tree changes before committing. After commit, rollback uses
`git revert`.

The migration is a topology relocation of existing Stage truth, not a promotion of new official
truth. Like the schema-v3-to-v4 transaction, it runs under the maintenance marker and refuses
concurrent pending promotion machinery rather than creating one archive intent per historical
card.
