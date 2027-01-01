#!/usr/bin/env python3
"""Print the brief that gives a session of the PO session its role.

DE-00000103 names the layers. The PO session is the one session the user talks with:
it registers and starts cards, holds record ids for them, and later closes and merges
them (DE-00000094). Every session under it gets its role through its first message
instead of a skill. It never asks the user anything itself, and it makes no decision:
it sends the options and its recommendation to the PO session before building:

- `--role pm` (default): the session manages one card. A card that splits into two or
  more pieces goes to specialist sub-agents and the session inspects what they return;
  a card that is one piece the session does itself. When the card is an epic, each
  story runs in a specialist sub-agent and gets its own commit.
- `--role verify`: the session observes the success criteria that only a whole
  session can observe, named with `--criterion`, and reports what it saw. It changes
  nothing and is not the gate on closing (DE-00000101): the PO session writes the
  observation on the card's `## Verification`, where the close reviewer reads it.
- `--role plan`: the session turns the PO session's digest of its talk with the user
  into card drafts for `--topic` (purposes, success criteria, where to cut the work),
  never how. The PO session registers them.
- `--role research`: the session looks into the question in `--topic` and returns
  options with their evidence; it decides nothing and writes nothing. With
  `--task rule-candidates` its task is instead to group the retrospectives' rule
  candidates into `.stage/state/rule-candidates.md` and mark each one promote or hold
  (DE-00000100, DE-00000104); that task is the only one in which a research session
  writes a file.

The role names are the ones a session's `stage-role:<role>` tag and a card's
`## Sessions` line use (`operations/cloud-execution.md`, "Sessions on the card").
`pm` and `verify` need a started card. `plan` and `research` take one when the topic
is about a started card; the rule-candidates task takes none. `plan` and `research`
write no card and no decision record: the PO session registers what they report.

This prints the session's whole instruction from the records, so the PO session
never writes the rules into a prompt by hand. A session receives it in one of two ways:

- The session prints it itself. `--first-message` prints a short first message that
  names the role and this same command without that flag; the session runs the
  command in its own checkout and reads its brief. The brief and its index together
  run to the hook's limit, more than a first message carries well.
- The PO session pastes stdout as the session's first message, when the session's
  host cannot run this script.

Every brief ends with the session index a SessionStart hook gives a session on the
device (DE-00000100): Stage hooks do not run in a cloud session, so the brief is the
only way that session learns which decisions and rule candidates exist. The index is
shortened so the whole brief stays within the hook's limit.

Usage:
    python3 stage/scripts/subsession_brief.py --project-root . W-00000001 \
        --po-session session_0123 --branch claude/w1-feature
    python3 stage/scripts/subsession_brief.py --project-root . W-00000001 \
        --po-session session_0123 --branch claude/w1-feature --role verify --commit <sha> \
        --criterion "<a success criterion copied from the card>"
    python3 stage/scripts/subsession_brief.py --project-root . \
        --po-session session_0123 --role research --topic "<question>"
    python3 stage/scripts/subsession_brief.py --project-root . \
        --po-session session_0123 --branch claude/candidates --role research \
        --task rule-candidates
    python3 stage/scripts/subsession_brief.py --project-root . W-00000001 \
        --po-session session_0123 --branch claude/w1-feature --first-message
"""

from __future__ import annotations

import argparse
import re
import shlex
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
STAGE_ROOT = SCRIPTS.parent
sys.path.insert(0, str(STAGE_ROOT / "hooks"))
sys.path.insert(0, str(SCRIPTS))
from stage_id_blocks import current_card_path  # noqa: E402
from stage_record_ids import RESERVED_FIELD  # noqa: E402
from stage_record_paths import record_paths  # noqa: E402
from stage_work import WORK_FINAL_STATUSES, parse_frontmatter, parse_string_list  # noqa: E402
from stage_purposes import card_purpose, load_purposes  # noqa: E402
import stage_context  # noqa: E402
from import_executor_report import REPORT_LABELS  # noqa: E402
from stage_memory_index import SESSION_CONTEXT_CHAR_LIMIT  # noqa: E402

CARD_ROLES = ("pm", "verify")
TOPIC_ROLES = ("plan", "research")
ROLES = (*CARD_ROLES, *TOPIC_ROLES)
ROLE_NAMES = {"pm": "PM"}
RULE_CANDIDATES_TASK = "rule-candidates"
TASKS = (RULE_CANDIDATES_TASK,)
SPECIALISTS = ("developer", "designer", "planner", "writer", "tester")
RULE_CANDIDATES = ".stage/state/rule-candidates.md"
INDEX_REPORT_ITEM = (
    "the ids of the records you opened because the session index below listed them, or `none`"
)
FOLLOW_UP_REPORT_ITEM = (
    "follow-up work candidates (do not register them), each with its evidence: the command that "
    "reproduces what is broken now and what it prints{milestone}. The PO session registers "
    "only a candidate that carries {one} and discards the rest unrecorded "
    "(DE-00000102); write `none` when there is no candidate"
)
MILESTONE_EVIDENCE = (
    ", or one line quoted from an open milestone's `## Completion criteria` with that "
    "milestone's id"
)
LIFECYCLE_RULE = (
    "- Do not run `start_work.py`, `register_work.py`, `close_work.py`, or `archive_work.py`"
    " (DE-00000094)."
)
USER_RULE = (
    "- Do not ask the user anything in this session's conversation: the user talks with the PO",
    "  session only (DE-00000103). Put every question for the user in your report to the PO",
    "  session; it asks the user and sends you the answer.",
    "- When the user writes in this session anyway, send the user's words, quoted, to the PO",
    "  session in your next message.",
)
DECISION_RULE = (
    "- Do not make a decision yourself: every decision is made at the PO session (DE-00000103).",
    "  A decision is a choice that selects between two or more viable options, that would need",
    "  more than one file edited to reverse, that sets a value another card depends on (a name,",
    "  a path, a schema, an interface), that changes a file under `official/`, or that changes a",
    "  card's scope or leaves a success criterion unmet.",
    "- Before you build what depends on a decision, send the PO session the options and the one",
    "  you recommend, and wait for its answer. Send the decisions you can see ahead in one",
    "  message, and continue with the parts that do not depend on them.",
    "- A how-detail that touches one file and is undone by undoing that file is yours to settle.",
)
RECORD_FIELDS = ("status", "verification", "review", "retrospective", "retrospective_ref", "promotion")
# What a PM session writes after each label of its `### Executor report`. The labels and their
# order are the importer's (`import_executor_report.REPORT_LABELS`); the review dispositions
# answer a failed close review and are left out of a first report (DE-00000115).
REPORT_PLACEHOLDERS = {
    "What changed": "...",
    "Why": "...",
    "Decisions made": "... or None",
    "Work not done": "... or None",
    "Changed paths (JSON)": '["<path>", ...]',
    "Review request": "...",
}
REPORT_ITEMS = (
    "branch and head commit",
    "every path changed for the card",
    "checks run and their results",
    "decisions made",
    "paths changed outside the card's scope, and why",
    INDEX_REPORT_ITEM,
    "anything that needs the user's confirmation",
)
OBSERVATION_ITEMS = (
    "each criterion above copied exactly, then every command or action you took for it and what "
    "it showed",
    "for each criterion one of `held`, `did not hold`, or `could not observe` with the reason",
    "anything that needs the user's confirmation",
)


SESSION_INDEX_INTRO = (
    "",
    "## Session index",
    "",
    "Stage hooks do not run in this session. This is the index a SessionStart hook gives a",
    "session on the device, made from the records when this brief was written: one line per",
    "record, never its content. When a line bears on your work, open the record it names.",
)


def with_session_index(project_root: Path, lines: list[str]) -> str:
    """The brief followed by the SessionStart index, the whole within the hook's limit."""

    brief = "\n".join(lines) + "\n"
    intro = "\n".join(SESSION_INDEX_INTRO) + "\n"
    room = SESSION_CONTEXT_CHAR_LIMIT - len(brief) - len(intro) - 1
    index = stage_context.session_index(project_root, room) if room > 0 else ""
    return brief + intro + index + "\n" if index else brief


def stage_path(project_root: Path, relative: str) -> str:
    """Name a file in the Stage plugin as the session will find it."""

    target = STAGE_ROOT / relative
    try:
        return target.relative_to(project_root).as_posix()
    except ValueError:
        return f"<installed Stage plugin>/{relative}"


def report_lines(project_root: Path, item_id: str, unit: str, paths: str) -> list[str]:
    """How a PM session writes and checks its executor report, without a document to read."""

    template = ["### Executor report"]
    for label in REPORT_LABELS:
        if label not in REPORT_PLACEHOLDERS:
            continue
        if label.endswith("(JSON)"):
            template += [f"{label}:", REPORT_PLACEHOLDERS[label]]
        else:
            template.append(f"{label}: {REPORT_PLACEHOLDERS[label]}")
    importer = stage_path(project_root, "scripts/import_executor_report.py")
    return [
        f"- Write it in the body of {unit}, each field on one line and a blank line after it",
        f"  (DE-00000082). `Changed paths (JSON)` lists every path {paths}, across commits:",
        "  ```",
        *[f"  {line}" for line in template],
        "  ```",
        "- Push only when this passes, one `--commit` per commit of yours, oldest first",
        f"  (DE-00000115): `python3 {importer} --project-root . {item_id} --check --commit <rev>...`",
    ]


def decision_paths(stage_root: Path, refs: str) -> list[str]:
    paths = []
    for record_id in re.findall(r"DE-\d{8}", refs):
        for root in ("decisions/pending", "official/decisions/records"):
            path = stage_root / root / f"{record_id}.md"
            if path.is_file():
                paths.append(f".stage/{root}/{record_id}.md")
                break
    return paths


def story_cards(card: Path) -> list[Path]:
    """The story cards directly inside an epic, in id order; empty for any other card."""

    if card.name != "_epic.md":
        return []
    return [
        path
        for path in record_paths(card.parent)
        if path.name == "_story.md" and path.parent.parent == card.parent
    ]


def success_criteria_text(card: Path) -> str:
    """A card's `## Success criteria` section with every run of whitespace as one space."""

    text = card.read_text(encoding="utf-8")
    match = re.search(r"(?ms)^## Success criteria[ \t]*\n(.*?)(?=^## |\Z)", text)
    return " ".join((match.group(1) if match else "").split())


def unknown_criteria(card: Path, criteria: list[str]) -> list[str]:
    """The given criteria that neither the card nor one of an epic's stories states."""

    stated = [success_criteria_text(path) for path in (card, *story_cards(card))]
    return [
        criterion
        for criterion in criteria
        if not criterion.split() or not any(" ".join(criterion.split()) in text for text in stated)
    ]


def story_lines(project_root: Path, stories: list[Path]) -> list[str]:
    lines = []
    for story in stories:
        fields = parse_frontmatter(story)
        status = (fields.get("status") or "").strip()
        lines.append(
            f"- {(fields.get('id') or '').strip()} {(fields.get('title') or '').strip()} "
            f"(`{status}`): `{story.relative_to(project_root).as_posix()}`"
        )
        lines.append(f"  - scope: `{(fields.get('scope') or '').strip()}`")
        lines += [f"  - check: `{command}`" for command in parse_string_list(fields.get("acceptance"))]
    return lines


def read_first_entries(
    project_root: Path, card: Path | None, decisions: list[str], last: str
) -> list[str]:
    """What a session reads first; `last` is a Stage document, or empty for none."""

    read_first = ["the project's `CLAUDE.md` or `AGENTS.md`, whichever exists"]
    purposes = load_purposes(project_root / ".stage")
    if purposes is not None and purposes.path:
        read_first.append(f"`{purposes.path}`, the long-term purposes of this project")
    closing = [f"`{stage_path(project_root, last)}`"] if last else []
    if card is None:
        return [*read_first, *closing]
    stage_root = project_root / ".stage"
    ancestors = [
        parent_card.relative_to(project_root).as_posix()
        for directory in reversed(card.parent.parents)
        if stage_root / "work" / "current" in directory.parents
        for parent_card in (directory / "_epic.md", directory / "_story.md")
        if parent_card.is_file() and parent_card != card
    ]
    if card.name != "_story.md" and card.name != "_epic.md":
        ancestors += [
            sibling.relative_to(project_root).as_posix()
            for sibling in (card.parent / "_epic.md", card.parent / "_story.md")
            if sibling.is_file()
        ]
    read_first += [f"`{path}` (ancestor)" for path in ancestors]
    serves = card_purpose(purposes, [card])
    read_first.append(
        f"`{card.relative_to(project_root).as_posix()}`" + (f". {serves}" if serves else "")
    )
    read_first += [f"`{path}`" for path in decisions]
    return [*read_first, *closing]


def specialist_lines(item_id: str, unit: str) -> list[str]:
    """How a PM session names a specialist sub-agent and inspects it (DE-00000103)."""

    return [
        f"- Name a specialist by one profession noun: `{'`, `'.join(SPECIALISTS)}`;",
        "  use another single lowercase noun when none of these fits. Put no number in the name.",
        "- Describe each run as `<profession> <card id> <piece>`, for example",
        f"  `developer {item_id} parser`.",
        f"- Hand a specialist its {unit}, that {unit}'s completion condition (what must be true, and",
        "  the command or the reading that shows it), the card, and the rules below.",
        f"- Inspect each {unit} yourself against its completion condition: run its checks and read",
        "  its diff. A specialist's summary is a claim.",
        "- A specialist decides nothing either: it returns a decision to you, and you send it to",
        "  the PO session as the rules below say.",
    ]


def pm_brief(
    project_root: Path, card: Path, fields: dict[str, object], po_session: str, branch: str
) -> list[str]:
    item_id = str(fields.get("id") or "").strip()
    scope = str(fields.get("scope") or "").strip()
    acceptance = list(parse_string_list(fields.get("acceptance")))
    reserved = str(fields.get(RESERVED_FIELD) or "").strip()
    stories = story_cards(card)

    if stories:
        lines = [
            f"You are a PM session of the PO session `{po_session}`. You manage one Stage epic;",
            "its stories run in specialist sub-agents inside this session and you inspect what they",
            "return. The PO session started the epic and will close and merge it, and the close",
            "review judges each story (DE-00000094, DE-00000101, DE-00000103).",
        ]
    else:
        lines = [
            f"You are a PM session of the PO session `{po_session}`. You manage one Stage card:",
            "a card of several pieces goes to specialist sub-agents and you inspect what they",
            "return; a card of one piece you do yourself. The PO session started the card and will",
            "review, close, and merge it (DE-00000094, DE-00000103).",
        ]
    lines += [
        "",
        f"## Card: {item_id} {str(fields.get('title') or '').strip()}".rstrip(),
        "",
        "Read first, in order:",
        *[
            f"- {entry}"
            for entry in read_first_entries(
                project_root,
                card,
                decision_paths(project_root / ".stage", str(fields.get("decision_refs") or "")),
                "",
            )
        ],
        "",
        f"Scope: `{scope}`. Work outside it when the card's purpose needs it, and report each crossing.",
    ]
    if acceptance:
        lines += ["", "Run these checks before reporting:", *[f"- `{command}`" for command in acceptance]]
    if stories:
        lines += [
            "",
            "## Stories",
            "",
            *story_lines(project_root, stories),
            "",
            f"- Build every story whose status is not one of `{'`, `'.join(sorted(WORK_FINAL_STATUSES))}`.",
            "- Give each story to a specialist sub-agent of this session, in this working folder. Do",
            "  not create another cloud session for a story. Hand it the story card too.",
            *specialist_lines(item_id, "story"),
            "- Run two stories at the same time only when their scopes share no path; otherwise run",
            "  them one after another in id order.",
            "- Commit each story as its own commit, with the story's id in the commit message.",
        ]
    else:
        lines += [
            "",
            "## Pieces and specialists",
            "",
            "- if: the card's change splits into two or more pieces that can each be finished and",
            "  checked on its own",
            "  then: give each piece to a specialist sub-agent of this session, in this working",
            "  folder, and inspect what it returns. Do not create another cloud session for a piece.",
            "- else: do the card yourself, and start no sub-agent for it.",
            *specialist_lines(item_id, "piece"),
        ]
    lines += ["", "## Record ids", ""]
    if reserved:
        lines += [
            f"The PO session reserved `{reserved}` for this card. Take each id with",
            f"`python3 {stage_path(project_root, 'scripts/stage_record_ids.py')} --project-root . "
            f"--from-card {item_id} <PREFIX>` and never pick a number any other way.",
        ]
    else:
        lines += [
            "No ids are reserved for this card. Do not create records that need a new id (decisions,",
            "observations, cards); put what you would have recorded in your report instead.",
        ]
    card_word = "any card's" if stories else "the card's"
    lines += [
        "",
        "## Rules",
        "",
        *USER_RULE,
        *DECISION_RULE,
        LIFECYCLE_RULE,
        f"- Do not edit {card_word} `{'`, `'.join(RECORD_FIELDS)}` fields.",
        f"- Do not edit {card_word} `## Progress` or `## Next action` section; the PO session writes",
        "  them from your report (DE-00000103).",
        "- Do not open or merge a pull request (DE-00000094).",
        f"- Commit and push only to your own branch{f' `{branch}`' if branch else ''} (DE-00000082).",
    ]
    lines += [
        "- Name every path you changed outside the scope, and why, in the report's `Decisions made:`",
        "  line too. The reviewer reads only the commit's report, not your message (W-00000382).",
        "- Checks that must run on another OS (for example Windows) are not yours to run: say which",
        "  ones in your report. The PO session opens the pull request and reads its CI jobs.",
        "- Do not write a `- Checked` or `- User verdict` line on the card's `## Verification`; the",
        f"  close reviewer judges from them (`{stage_path(project_root, 'operations/review.md')}`,",
        "  \"A check recorded on the card\").",
        "",
        "## Executor report",
        "",
        *report_lines(
            project_root,
            "<story id>" if stories else item_id,
            "each story's commit" if stories else "your last commit",
            "changed for that story" if stories else "you changed for the card",
        ),
        "",
        "## Report",
        "",
        f"When the change is pushed, send the PO session `{po_session}` one message with:",
    ]
    if stories:
        lines.append("- each story's id and the commit that carries its executor report")
    milestones = load_purposes(project_root / ".stage") is None
    follow_up = FOLLOW_UP_REPORT_ITEM.format(
        milestone=MILESTONE_EVIDENCE if milestones else "",
        one="one of the two" if milestones else "that evidence",
    )
    lines += [
        *[f"- {item}" for item in (*REPORT_ITEMS, follow_up)],
        "",
        "Then wait, and push no commit until the PO session answers: it reviews the commit you",
        "reported. The PO session answers with a review result or a user decision.",
    ]
    return lines


def verify_brief(
    project_root: Path,
    card: Path,
    fields: dict[str, object],
    po_session: str,
    branch: str,
    commit: str,
    criteria: list[str],
) -> list[str]:
    item_id = str(fields.get("id") or "").strip()
    scope = str(fields.get("scope") or "").strip()
    stories = story_cards(card)
    unit = "one Stage epic" if stories else "one Stage card"
    where = f"branch `{branch}`" if branch else "the branch you were created from"
    if commit:
        change = f"The change is commit `{commit}` on {where}."
    else:
        change = (
            f"The change is on {where}: for each card, the last commit whose message names its id."
        )

    lines = [
        f"You are a verify session of the PO session `{po_session}`. For {unit} you",
        "observe what only a whole session can observe; you change nothing. A PM session built",
        "it, and the PO session closes and merges it (DE-00000103).",
        "",
        "You are not the gate on closing (DE-00000101). The PO session writes what you observed",
        "on the card's `## Verification`; the close reviewer reads it there and judges every",
        "success criterion.",
        "",
        f"## Card: {item_id} {str(fields.get('title') or '').strip()}".rstrip(),
        "",
        "Read first, in order:",
        *[
            f"- {entry}"
            for entry in read_first_entries(
                project_root,
                card,
                decision_paths(project_root / ".stage", str(fields.get("decision_refs") or "")),
                "operations/review.md",
            )
        ],
        "",
        f"Scope: `{scope}`.",
    ]
    if stories:
        lines += ["", "## Stories", "", *story_lines(project_root, stories)]
    lines += [
        "",
        "## What to observe",
        "",
        change,
        "",
        "Only a session that does the thing itself can judge these success criteria:",
        "",
        *[f"- {' '.join(criterion.split())}" for criterion in criteria],
        "",
        "- Do what each criterion describes yourself, in this session. The PM session's",
        "  transcript and the `### Executor report` in the commit body are claims.",
        "- Keep each command or action and what it showed; the PO session copies them onto the",
        "  card.",
        "- Leave the card's other success criteria alone: the close reviewer judges them.",
        "",
        "## Rules",
        "",
        *USER_RULE,
        *DECISION_RULE,
        "- Do not edit, commit, or push anything. When a command writes files, restore the working",
        "  tree (`git status --short` prints nothing) before you report.",
        "- Do not fix what you find. A criterion that did not hold goes into your observation.",
        LIFECYCLE_RULE,
        "- Do not write a review verdict file; the close reviewer owns it.",
        "- Do not open or merge a pull request.",
        "- What must be observed on another OS (for example Windows) is not yours to observe: say",
        "  which criteria in your observation.",
        "",
        "## Observation",
        "",
        f"Send the PO session `{po_session}` one message with:",
        *[f"- {item}" for item in OBSERVATION_ITEMS],
        "",
        "Then wait. The PO session answers with a new commit to observe or a user decision.",
    ]
    return lines


TOPIC_PARTS = {
    "plan": {
        "opening": (
            "The PO session talks with the user and sends you its digest of that talk, with the",
            "user's words quoted. From the digest you write card drafts: purposes, success criteria,",
            "and where to cut the work into cards (DE-00000103). You never design how a card is",
            "executed; its executor chooses that. You build nothing and register nothing: the PO",
            "session registers your drafts.",
        ),
        "heading": "Topic",
        "after_topic": (
            "",
            "The digest arrives as a message from the PO session in this conversation. When you",
            "have this brief and no digest, ask the PO session for it and wait.",
        ),
        "last": "docs/PHILOSOPHY.md",
        "rules": (
            "- A card draft carries a purpose, success criteria that someone independent can",
            "  judge, what is included and excluded, and the user's choices. It carries no steps,",
            "  no file-level design, and no method.",
            "- Take every purpose and success criterion from the user's words in the digest or from",
            "  the records. When neither states one, do not invent it: leave it empty in the draft",
            "  and name the gap in your report.",
        ),
        "when": "When the drafts are complete",
        "report": (
            "each card draft, in the order to run them and why that order: title, kind, purpose, "
            "success criteria, what is included and excluded",
            "for each purpose and success criterion, the user's words that back it, quoted from "
            "the digest",
            "each purpose or success criterion that no user's words back; the PO session asks the "
            "user before it registers that card",
            "each success criterion that only the user's machine or a whole session can observe",
        ),
        "then": "The PO session answers with what it registered or a question.",
    },
    "research": {
        "opening": (
            "You look into one question that came up while the PO session talked with the user,",
            "and return the options and the evidence for each (DE-00000103). You decide nothing and",
            "build nothing. Keep the work as small as the question.",
        ),
        "heading": "Question",
        "after_topic": (),
        "last": "",
        "rules": (
            "- Do not choose among the options; the user chooses, through the PO session.",
            "- Back each statement with where it comes from: a file path and line, a command and",
            "  what it printed, or a URL. Say so when something could not be found out.",
        ),
        "when": "When the question is answered",
        "report": (
            "the question, copied",
            "each option, with the evidence for and against it and where each piece of evidence "
            "comes from",
            "what you could not find out",
        ),
        "then": "The PO session answers with a further question or tells you the research is done.",
    },
}
NO_RECORD_RULES = (
    "- Do not edit, commit, or push anything, and do not create a card, a decision record, or",
    "  any record that needs a new id: the PO session registers what you report.",
    LIFECYCLE_RULE,
    "- Do not open or merge a pull request.",
)


def topic_brief(
    project_root: Path, role: str, card: Path | None, po_session: str, topic: str
) -> list[str]:
    """The brief of a plan or research session; `card` only adds what to read."""

    parts = TOPIC_PARTS[role]
    fields = parse_frontmatter(card) if card else {}
    decisions = decision_paths(project_root / ".stage", str(fields.get("decision_refs") or ""))
    purposes = load_purposes(project_root / ".stage") if role == "plan" else None
    serves = (
        [
            f"- for each card draft, the one name in `{purposes.path}` that it serves; "
            "no draft is an epic"
        ]
        if purposes is not None
        else []
    )
    return [
        f"You are a {role} session of the PO session `{po_session}`.",
        *parts["opening"],
        "",
        f"## {parts['heading']}",
        "",
        topic,
        *parts["after_topic"],
        "",
        "Read first, in order:",
        *[
            f"- {entry}"
            for entry in read_first_entries(project_root, card, decisions, str(parts["last"]))
        ],
        "",
        "## Rules",
        "",
        *USER_RULE,
        *DECISION_RULE,
        *parts["rules"],
        *NO_RECORD_RULES,
        "",
        "## Report",
        "",
        f"{parts['when']}, send the PO session `{po_session}` one message with:",
        *[f"- {item}" for item in parts["report"]],
        *serves,
        f"- {INDEX_REPORT_ITEM}",
        "- anything that needs the user's confirmation",
        "",
        f"Then wait. {parts['then']}",
    ]


def rule_candidates_brief(project_root: Path, po_session: str, branch: str) -> list[str]:
    """A research session's brief for the one task in which it writes a file."""

    promotion_doc = stage_path(project_root, "skills/stage-retrospective/rule-promotion.md")
    return [
        f"You are a research session of the PO session `{po_session}`. Your task is to gather",
        "rule candidates: you group the candidates the retrospectives state into one list and",
        "mark each one `proposed: promote` or `proposed: hold`. You edit no rule file",
        "(DE-00000100, DE-00000103, DE-00000104).",
        "",
        "Read first, in order:",
        "- the project's `CLAUDE.md` or `AGENTS.md`, whichever exists",
        f"- `{promotion_doc}`;",
        '  its "When a candidate becomes a rule" section owns the two tests, and its',
        '  "Consolidating candidates" section owns the list\'s place and format',
        f"- `{RULE_CANDIDATES}`, when it exists",
        "- every retrospective newer than that list's `through:` id; with no list, every",
        "  retrospective that has a `## Rule candidate` section",
        "",
        "## Rules",
        "",
        *USER_RULE,
        *DECISION_RULE,
        f"- Write only `{RULE_CANDIDATES}`: a research session writes a file in this task only.",
        f"  Commit and push it only to your own branch{f' `{branch}`' if branch else ''}.",
        "- Do not edit a retrospective, a decision record, a rule file, a skill, or a card.",
        "- Mark a candidate `proposed: promote` only when one of the two tests in that document",
        "  holds; else `proposed: hold`. Stop there: the PO session registers the rule cards.",
        "- Count a candidate whose retrospective states its second occurrence as `seen 2`.",
        "- For a candidate seen once, write who caught it inside the parentheses after the R-id.",
        "  Mark it `proposed: hold` when the close reviewer or CI caught it, and when the",
        "  retrospective does not name who caught it.",
        "- Keep a bullet marked `user declined` at `proposed: hold` until a second occurrence is",
        "  seen. Never write that mark yourself: the PO session writes it.",
        LIFECYCLE_RULE,
        "- Do not open or merge a pull request.",
        "",
        "## Report",
        "",
        f"When the list is pushed, send the PO session `{po_session}` one message with:",
        "- branch and head commit",
        "- how many retrospectives you read and how many candidates the list holds",
        "- each `proposed: promote` line seen twice or more, with the retrospectives it cites:",
        "  these become rules without the user's verdict",
        "- one table of the `proposed: promote` lines seen once: the behavior, the retrospective,",
        "  who caught it",
        "- how many lines are `proposed: hold`",
        "- each candidate left out because a rule file already states it, and that file",
        f"- {INDEX_REPORT_ITEM}",
        "- anything that needs the user's confirmation",
        "",
        "Then wait. The PO session merges the list, registers a rule card for each line seen",
        "twice, and shows the user the table of lines seen once.",
    ]


def first_message(project_root: Path, role: str, po_session: str, arguments: list[str]) -> str:
    """The short first message that has a session print its own brief with this script."""

    script = stage_path(project_root, "scripts/subsession_brief.py")
    installed = script.startswith("<")
    command = f"python3 {script if installed else shlex.quote(script)} --project-root . "
    lines = [
        f"You are a {ROLE_NAMES.get(role, role)} session of the PO session `{po_session}`. Your",
        "brief is what this command prints. Run it in the root of the checkout you were created",
        "in, read all of its output, and follow it:",
        "",
        f"    {command}{shlex.join(arguments)}",
        "",
        "Use `python` where the host has no `python3`. When the command fails, send its error",
        f"text to the PO session `{po_session}` and wait; do not start without the brief.",
    ]
    if installed:
        lines.append(
            "Replace `<installed Stage plugin>` with the folder of the Stage plugin on this host."
        )
    return "\n".join(lines) + "\n"


def build_brief(
    project_root: Path,
    item_id: str,
    po_session: str,
    branch: str,
    role: str = "pm",
    commit: str = "",
    criteria: list[str] | None = None,
    topic: str = "",
    task: str = "",
) -> str:
    if role not in ROLES:
        raise LookupError(f"{role}: unknown role; use one of {', '.join(ROLES)}")
    if task and task not in TASKS:
        raise LookupError(f"{task}: unknown task; use one of {', '.join(TASKS)}")
    if task and role != "research":
        raise LookupError(f"--task {task} is a research session's task: pass --role research")
    topic = " ".join(topic.split())
    if task:
        if item_id:
            raise LookupError(f"--task {task} reads retrospectives, not a card: pass no W-id")
        if topic:
            raise LookupError(f"--task {task} is the whole task: pass no --topic")
        return with_session_index(
            project_root, rule_candidates_brief(project_root, po_session, branch)
        )
    if role in CARD_ROLES and not item_id:
        raise LookupError(f"--role {role} needs the started card's W-id")
    card = current_card_path(project_root / ".stage", item_id) if item_id else None
    if item_id and card is None:
        raise LookupError(f"{item_id}: no started card in .stage/work/current; start it first")
    if role in TOPIC_ROLES:
        if not topic:
            raise LookupError(f"--role {role} needs --topic: one sentence that says what it is about")
        return with_session_index(
            project_root, topic_brief(project_root, role, card, po_session, topic)
        )
    assert card is not None
    fields = parse_frontmatter(card)
    if role == "verify":
        criteria = criteria or []
        if not criteria:
            raise LookupError(
                "a verify session is started only for success criteria that only a whole "
                "session can observe (DE-00000101): name each with --criterion, copied from the "
                "card. The close review judges every other criterion without one"
            )
        unknown = unknown_criteria(card, criteria)
        if unknown:
            raise LookupError(
                f"{item_id}: not under `## Success criteria` of the card or its stories: "
                + "; ".join(repr(criterion) for criterion in unknown)
            )
        lines = verify_brief(project_root, card, fields, po_session, branch, commit, criteria)
    else:
        lines = pm_brief(project_root, card, fields, po_session, branch)
    return with_session_index(project_root, lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project-root", default=".")
    parser.add_argument(
        "--po-session", required=True, help="The PO session's id: every report goes to it."
    )
    parser.add_argument(
        "--branch",
        default="",
        help=(
            "PM role and the rule-candidates task: the session's own branch. Verify role: the "
            "branch that holds the change."
        ),
    )
    parser.add_argument(
        "--role",
        choices=ROLES,
        default="pm",
        help=(
            "pm: manage the card; pieces and an epic's stories go to specialist sub-agents. "
            "verify: observe the --criterion items only. "
            "plan: write card drafts for --topic from the PO session's digest. "
            "research: return options and evidence for the question in --topic."
        ),
    )
    parser.add_argument(
        "--topic",
        default="",
        help=(
            "Plan and research roles, required: one sentence that says what it is about; for "
            "research, the question. Refused with --task."
        ),
    )
    parser.add_argument(
        "--task",
        choices=TASKS,
        default="",
        help=(
            "Research role only. rule-candidates: group the retrospectives' rule candidates "
            "into one list, the one task in which a research session writes a file."
        ),
    )
    parser.add_argument(
        "--first-message",
        action="store_true",
        help=(
            "Print, instead of the brief, the short first message that has the session print "
            "its own brief with this command. The brief is still built, so a refusal shows here."
        ),
    )
    parser.add_argument("--commit", default="", help="Verify role: the commit to observe.")
    parser.add_argument(
        "--criterion",
        action="append",
        default=[],
        help=(
            "Verify role, repeatable and required: a success criterion, copied from the card or "
            "one of its stories, that only a whole session can observe."
        ),
    )
    parser.add_argument(
        "item",
        nargs="?",
        default="",
        help=(
            "The started card's W-id. Required for pm and verify, optional for plan and "
            "research, refused with --task."
        ),
    )
    args = parser.parse_args()
    project_root = Path(args.project_root).expanduser().resolve()
    try:
        brief = build_brief(
            project_root,
            args.item,
            args.po_session,
            args.branch,
            args.role,
            args.commit,
            args.criterion,
            args.topic,
            args.task,
        )
    except LookupError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if args.first_message:
        arguments = [args.item] if args.item else []
        arguments += ["--po-session", args.po_session, "--role", args.role]
        for flag, value in (
            ("--branch", args.branch),
            ("--commit", args.commit),
            ("--topic", args.topic),
            ("--task", args.task),
        ):
            arguments += [flag, value] if value else []
        for criterion in args.criterion:
            arguments += ["--criterion", criterion]
        brief = first_message(project_root, args.role, args.po_session, arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(brief)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
