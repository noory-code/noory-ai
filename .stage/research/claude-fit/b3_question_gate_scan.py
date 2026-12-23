#!/usr/bin/env python3
"""Count what a session did after the Stage question gate (B3) denied a question (W-00000472).

The gate (`stage/hooks/stage_guard.py`, `question_purpose_reminder`) denies a call of the
question tool once and lets the next one pass. This script reads Claude Code transcripts and
counts, for every denied `AskUserQuestion` call, what the same transcript did next, up to the
next message the person typed or the end of the file:

- `asked_same`: the next `AskUserQuestion` call has the same question texts;
- `asked_changed`: the next call has different question texts (`asked_reworded` is the part of
  these whose similarity ratio is 0.9 or more);
- `not_asked`: no further `AskUserQuestion` call in that span;
- `asked_unreadable`: a next call exists but one of the two calls carries no question text.

The output file holds numbers only: no question text, no path, no project folder name and no
session id. Projects appear under opaque labels (`project-1`, ...). `--show-pairs N` prints
question pairs to the terminal for the person running the script and never writes them.

Usage (from the project root):
    python3 .stage/research/claude-fit/b3_question_gate_scan.py \\
        --out .stage/research/claude-fit/b3-load.json \\
        [--transcripts ~/.claude/projects] [--since YYYY-MM-DD] [--show-pairs N]
    python3 .stage/research/claude-fit/b3_question_gate_scan.py --self-test
"""

from __future__ import annotations

import argparse
import contextlib
import difflib
import hashlib
import io
import json
import re
import statistics
import sys
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

VERSION = "1.1.0"
QUESTION_TOOL = "AskUserQuestion"
# A text the assistant wrote, kept in the stream as a pseudo call. It is never a tool call.
TEXT_EVENT = "<assistant text>"
QUESTION_MARKS = ("?", "\uff1f")
DENIAL_MARKER = "Stage question gate:"
REWORDED_RATIO = 0.9
OUTCOMES = ("asked_same", "asked_changed", "not_asked", "asked_unreadable")
TALLY_KEYS = (
    "question_calls",
    "denied",
    "asked_same",
    "asked_changed",
    "asked_reworded",
    "not_asked",
    "asked_unreadable",
    "passed_without_denial",
    "no_result_recorded",
)
RATIO_BUCKETS = ("below_0.50", "0.50_to_0.75", "0.75_to_0.90", "0.90_and_above")
STATE_RANK = {"denied": 2, "passed": 1, "no_result": 0}


@dataclass
class ToolUse:
    """One assistant tool call, in transcript order."""

    call_id: str
    name: str
    tool_input: dict[str, Any]
    timestamp: str


@dataclass
class FileEvents:
    """What one transcript file holds. A `None` event is a message the person typed."""

    streams: dict[str, list[Optional[ToolUse]]] = field(default_factory=dict)
    results: dict[str, tuple[str, bool]] = field(default_factory=dict)
    session_id: str = ""
    unparsed_lines: int = 0


@dataclass
class Call:
    """One `AskUserQuestion` call and, when it was denied, what followed it."""

    key: str
    project: str
    file_key: str
    timestamp: str
    state: str
    is_error: bool = False
    outcome: str = ""
    ratio: Optional[float] = None
    other_tools: int = 0
    span_end: str = ""
    span_events: int = 0
    follow_up_denied: bool = False
    last_text: str = "no_text"
    options_changed: bool = False
    first_text: str = ""
    second_text: str = ""
    saw_denial: bool = False


def normalise(text: str) -> str:
    return " ".join(text.split()).lower()


def result_text(content: Any) -> str:
    """Text of a `tool_result`: a string, or the `text` items of a list."""

    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [
            str(item.get("text", ""))
            for item in content
            if isinstance(item, dict) and item.get("type") == "text"
        ]
        return "\n".join(parts)
    return ""


def raw_questions(tool_input: dict[str, Any]) -> list[str]:
    questions = tool_input.get("questions")
    if isinstance(questions, list):
        return [
            item["question"]
            for item in questions
            if isinstance(item, dict) and isinstance(item.get("question"), str)
        ]
    single = tool_input.get("question")
    return [single] if isinstance(single, str) else []


def question_texts(tool_input: dict[str, Any]) -> tuple[str, ...]:
    """Normalised question texts, sorted so that the order of questions does not matter."""

    return tuple(sorted(text for text in map(normalise, raw_questions(tool_input)) if text))


def option_labels(tool_input: dict[str, Any]) -> tuple[str, ...]:
    labels: list[str] = []
    questions = tool_input.get("questions")
    for item in questions if isinstance(questions, list) else []:
        options = item.get("options") if isinstance(item, dict) else None
        for option in options if isinstance(options, list) else []:
            if isinstance(option, dict) and isinstance(option.get("label"), str):
                labels.append(normalise(option["label"]))
    return tuple(sorted(labels))


def read_events(path: Path) -> FileEvents:
    """Read one transcript. Lines that are not JSON or lack the expected keys are skipped."""

    events = FileEvents()
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return events
    has_question = any(QUESTION_TOOL in line for line in lines)
    for line in lines:
        if not has_question and events.session_id:
            break
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            events.unparsed_lines += 1 if line.strip() else 0
            continue
        if not isinstance(event, dict):
            events.unparsed_lines += 1
            continue
        if not events.session_id and isinstance(event.get("sessionId"), str):
            events.session_id = event["sessionId"]
        message = event.get("message")
        if not has_question or not isinstance(message, dict):
            continue
        kind = event.get("type") or message.get("role")
        stream_key = "main"
        if event.get("isSidechain") is True:
            stream_key = f"side:{event.get('agentId') or ''}"
        stream = events.streams.setdefault(stream_key, [])
        content = message.get("content")
        items = content if isinstance(content, list) else []
        blocks = [block for block in items if isinstance(block, dict)]
        stamp = event.get("timestamp")
        timestamp = stamp if isinstance(stamp, str) else ""
        if kind == "assistant":
            for block in blocks:
                text = block.get("text")
                if block.get("type") == "text" and isinstance(text, str) and text.strip():
                    asks = any(mark in text for mark in QUESTION_MARKS)
                    stream.append(ToolUse("", TEXT_EVENT, {"question_mark": asks}, timestamp))
                    continue
                if block.get("type") != "tool_use":
                    continue
                tool_input = block.get("input")
                stream.append(
                    ToolUse(
                        call_id=str(block.get("id") or ""),
                        name=str(block.get("name") or ""),
                        tool_input=tool_input if isinstance(tool_input, dict) else {},
                        timestamp=timestamp,
                    )
                )
        elif kind == "user":
            has_result = False
            for block in blocks:
                if block.get("type") != "tool_result":
                    continue
                has_result = True
                call_id = str(block.get("tool_use_id") or "")
                if call_id:
                    events.results[call_id] = (
                        result_text(block.get("content")),
                        block.get("is_error") is True,
                    )
            # Lines the host wrote in the person's place (`isMeta`, compaction summaries) are
            # not something the person typed and do not end the span.
            injected = event.get("isMeta") is True or event.get("isCompactSummary") is True
            has_text = isinstance(content, str) or any(
                block.get("type") == "text" for block in blocks
            )
            if has_text and not has_result and not injected:
                stream.append(None)
    return events


def classify(
    stream: list[Optional[ToolUse]],
    index: int,
    results: dict[str, tuple[str, bool]],
    call: Call,
) -> None:
    """Fill in what followed the denied call at `stream[index]`."""

    first = stream[index]
    assert first is not None
    call.first_text = "\n".join(raw_questions(first.tool_input))
    call.outcome, call.span_end = "not_asked", "end_of_file"
    for later in stream[index + 1 :]:
        call.span_events += 1
        if later is None:
            call.span_end = "person_message"
            return
        if later.name == TEXT_EVENT:
            asks = later.tool_input.get("question_mark") is True
            call.last_text = "has_question_mark" if asks else "no_question_mark"
            continue
        if later.name != QUESTION_TOOL:
            call.other_tools += 1
            continue
        call.span_end = "next_question"
        call.second_text = "\n".join(raw_questions(later.tool_input))
        call.follow_up_denied = DENIAL_MARKER in results.get(later.call_id, ("", False))[0]
        before, after = question_texts(first.tool_input), question_texts(later.tool_input)
        if not before or not after:
            call.outcome = "asked_unreadable"
        elif before == after:
            call.outcome = "asked_same"
            call.options_changed = option_labels(first.tool_input) != option_labels(
                later.tool_input
            )
        else:
            call.outcome = "asked_changed"
            call.ratio = difflib.SequenceMatcher(
                None, "\n".join(before), "\n".join(after), autojunk=False
            ).ratio()
        return


def calls_in_file(path: Path, project: str, events: FileEvents) -> list[Call]:
    calls: list[Call] = []
    for stream_key, stream in sorted(events.streams.items()):
        for index, event in enumerate(stream):
            if event is None or event.name != QUESTION_TOOL:
                continue
            # A call without an id cannot be matched to a result or to a copy in another file.
            key = event.call_id or f"{path}#{stream_key}#{index}"
            call = Call(
                key=key,
                project=project,
                file_key=str(path),
                timestamp=event.timestamp,
                state="no_result",
            )
            if event.call_id in events.results:
                text, call.is_error = events.results[event.call_id]
                call.state = "denied" if DENIAL_MARKER in text else "passed"
            if call.state == "denied":
                classify(stream, index, events.results, call)
            calls.append(call)
    return calls


def month_of(timestamp: str) -> str:
    return timestamp[:7] if re.match(r"^\d{4}-\d{2}-\d{2}", timestamp) else "unknown"


def tally(calls: list[Call]) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for call in calls:
        counts["question_calls"] += 1
        if call.state == "denied":
            counts["denied"] += 1
            counts[call.outcome] += 1
            if call.ratio is not None and call.ratio >= REWORDED_RATIO:
                counts["asked_reworded"] += 1
        elif call.state == "passed":
            counts["passed_without_denial"] += 1
        else:
            counts["no_result_recorded"] += 1
    return {key: counts[key] for key in TALLY_KEYS}


def spread(values: list[int]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "median": None, "max": None}
    return {"count": len(values), "median": statistics.median(values), "max": max(values)}


def ratio_bucket(ratio: float) -> str:
    if ratio < 0.5:
        return RATIO_BUCKETS[0]
    if ratio < 0.75:
        return RATIO_BUCKETS[1]
    if ratio < REWORDED_RATIO:
        return RATIO_BUCKETS[2]
    return RATIO_BUCKETS[3]


def scan(transcripts: Path, since: Optional[str]) -> tuple[dict[str, Any], list[Call]]:
    """Read every transcript below `transcripts`; return the summary and the kept calls."""

    files = sorted(path for path in transcripts.rglob("*.jsonl") if path.is_file())
    sessions: set[str] = set()
    projects: set[str] = set()
    unparsed = 0
    found: list[Call] = []
    for path in files:
        relative = path.relative_to(transcripts)
        project = relative.parts[0] if len(relative.parts) > 1 else ""
        projects.add(project)
        events = read_events(path)
        sessions.add(events.session_id or f"file:{path}")
        unparsed += events.unparsed_lines
        found.extend(calls_in_file(path, project, events))

    # A resumed session can carry copies of earlier lines into a second file. Each call is
    # counted once: the copy that shows the most of what followed is kept.
    denial_files = {call.file_key for call in found if call.state == "denied"}
    kept: dict[str, Call] = {}
    for call in found:
        saw_denial = call.file_key in denial_files
        best = kept.get(call.key)
        if best is not None:
            saw_denial = saw_denial or best.saw_denial
            if (STATE_RANK[call.state], call.span_events) <= (
                STATE_RANK[best.state],
                best.span_events,
            ):
                best.saw_denial = saw_denial
                continue
        call.saw_denial = saw_denial
        kept[call.key] = call
    unique = list(kept.values())
    # With `--since`, a call without a readable timestamp cannot be placed and is left out.
    calls = [
        call
        for call in unique
        if since is None
        or (month_of(call.timestamp) != "unknown" and call.timestamp[:10] >= since)
    ]
    denied = [call for call in calls if call.state == "denied"]
    passed = [call for call in calls if call.state == "passed"]

    totals: dict[str, Any] = dict(tally(calls))
    totals["passed_without_denial"] = {
        "total": len(passed),
        "in_sessions_with_denial": sum(1 for call in passed if call.saw_denial),
        "in_sessions_without_denial": sum(1 for call in passed if not call.saw_denial),
    }
    totals["not_asked_span_ended_by"] = {
        "person_message": sum(1 for call in denied if call.span_end == "person_message"),
        "end_of_file": sum(1 for call in denied if call.span_end == "end_of_file"),
    }
    not_asked = [call for call in denied if call.outcome == "not_asked"]
    totals["not_asked_last_assistant_text"] = {
        key: sum(1 for call in not_asked if call.last_text == key)
        for key in ("has_question_mark", "no_question_mark", "no_text")
    }
    totals["asked_same_with_changed_options"] = sum(1 for call in denied if call.options_changed)

    by_month: dict[str, list[Call]] = defaultdict(list)
    by_project: dict[str, list[Call]] = defaultdict(list)
    for call in calls:
        by_month[month_of(call.timestamp)].append(call)
        by_project[call.project].append(call)
    # Projects are ordered by denials; ties are broken by a hash so that the order of the
    # labels says nothing about the folder names.
    ordered_projects = sorted(
        by_project.items(),
        key=lambda item: (
            -sum(1 for call in item[1] if call.state == "denied"),
            -len(item[1]),
            hashlib.sha256(item[0].encode("utf-8")).hexdigest(),
        ),
    )
    project_rows = [tally(group) for _, group in ordered_projects]

    groups = {
        "asked_same": [c.other_tools for c in denied if c.outcome == "asked_same"],
        "asked_changed": [c.other_tools for c in denied if c.outcome == "asked_changed"],
        "asked_reworded": [
            c.other_tools for c in denied if c.ratio is not None and c.ratio >= REWORDED_RATIO
        ],
        "not_asked": [c.other_tools for c in denied if c.outcome == "not_asked"],
    }
    buckets = Counter(ratio_bucket(call.ratio) for call in denied if call.ratio is not None)
    summary: dict[str, Any] = {
        "script": "b3_question_gate_scan.py",
        "version": VERSION,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "since": since,
        "read": {
            "transcript_files": len(files),
            "sessions": len(sessions),
            "projects": len(projects),
            "files_with_question_calls": len({call.file_key for call in found}),
            "files_with_denial": len({call.file_key for call in denied}),
            "unparsed_lines_in_files_with_question_calls": unparsed,
            "duplicate_calls_skipped": len(found) - len(unique),
            "calls_excluded_by_since": len(unique) - len(calls),
        },
        "totals": totals,
        "similarity_of_asked_changed": {key: buckets[key] for key in RATIO_BUCKETS},
        "other_tool_calls_before_next_question_or_span_end": {
            key: spread(values) for key, values in groups.items()
        },
        "format_checks": {
            "denied_with_is_error": sum(1 for call in denied if call.is_error),
            "passed_with_is_error": sum(1 for call in passed if call.is_error),
            "follow_up_also_denied": sum(1 for call in denied if call.follow_up_denied),
        },
        "by_month": {month: tally(group) for month, group in sorted(by_month.items())},
        "by_project": [
            {"label": f"project-{number}", **row}
            for number, row in enumerate(project_rows, start=1)
        ],
        "definitions": {
            "denied": f"{QUESTION_TOOL} call whose tool_result text contains the gate marker",
            "span": "from a denied call to the next message the person typed, or the file end",
            "asked_same": "next question call in the span has the same question texts",
            "asked_changed": "next question call in the span has different question texts",
            "asked_reworded": f"part of asked_changed with similarity ratio >= {REWORDED_RATIO}",
            "not_asked": "no further question call in the span",
            "not_asked_last_assistant_text": "for not_asked: whether the last text the "
            "assistant wrote in the span holds a question mark (a question put in prose "
            "instead of through the tool would show here), holds none, or no text was written",
            "asked_unreadable": "a next call exists but one of the two has no question text",
            "passed_without_denial": "question call with a result that is not a gate denial; "
            "the question asked again after a denial is one of these",
            "no_result_recorded": "question call with no tool_result in the transcript",
            "session": "one transcript file for spans and the passed split; "
            "read.sessions counts distinct sessionId values",
            "month": "from the call's timestamp (UTC)",
        },
    }
    return summary, calls


def print_pairs(calls: list[Call], limit: int) -> None:
    """Print question pairs for the person at the terminal. Never written to a file."""

    order = {"asked_changed": 0, "not_asked": 1, "asked_unreadable": 2, "asked_same": 3}
    denied = sorted(
        (call for call in calls if call.state == "denied"),
        key=lambda call: (order[call.outcome], call.timestamp),
    )
    shown = denied[:limit]
    print(f"\nQuestion pairs (terminal only, never written to the output file): {len(shown)}")
    for number, call in enumerate(shown, start=1):
        ratio = "" if call.ratio is None else f"  similarity {call.ratio:.2f}"
        print(
            f"\n[{number}] {call.outcome}  {month_of(call.timestamp)}{ratio}"
            f"  other tool calls after the denial: {call.other_tools}"
        )
        print(f"  first : {call.first_text or '(no question text)'}")
        second = call.second_text or f"(no further question; span ended by {call.span_end})"
        print(f"  second: {second}")


def print_summary(summary: dict[str, Any]) -> None:
    read, totals = summary["read"], summary["totals"]
    print(
        f"transcript files {read['transcript_files']}, sessions {read['sessions']}, "
        f"files with a denial {read['files_with_denial']}"
    )
    print(
        f"denied {totals['denied']}: asked_same {totals['asked_same']}, "
        f"asked_changed {totals['asked_changed']} (asked_reworded {totals['asked_reworded']}), "
        f"not_asked {totals['not_asked']}, asked_unreadable {totals['asked_unreadable']}"
    )
    passed = totals["passed_without_denial"]
    print(
        f"passed_without_denial {passed['total']}: in sessions with a denial "
        f"{passed['in_sessions_with_denial']}, without {passed['in_sessions_without_denial']}"
    )


def run(arguments: argparse.Namespace) -> int:
    transcripts = Path(arguments.transcripts).expanduser()
    if not transcripts.is_dir():
        print(f"transcript folder not found: {transcripts}", file=sys.stderr)
        return 2
    summary, calls = scan(transcripts, arguments.since)
    print_summary(summary)
    if arguments.out:
        out = Path(arguments.out).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"wrote {out}")
    else:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    if arguments.show_pairs > 0:
        print_pairs(calls, arguments.show_pairs)
    return 0


# --- self-test -------------------------------------------------------------------------------


def _ask(call_id: str, question: str, stamp: str, session: str) -> dict[str, Any]:
    options = [{"label": "A", "description": "a"}, {"label": "B", "description": "b"}]
    block = {
        "type": "tool_use",
        "id": call_id,
        "name": QUESTION_TOOL,
        "input": {"questions": [{"question": question, "header": "h", "options": options}]},
    }
    return {
        "type": "assistant",
        "sessionId": session,
        "timestamp": stamp,
        "message": {"role": "assistant", "content": [{"type": "text", "text": "x"}, block]},
    }


def _said(text: str, stamp: str, session: str) -> dict[str, Any]:
    return {
        "type": "assistant",
        "sessionId": session,
        "timestamp": stamp,
        "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
    }


def _tool(call_id: str, stamp: str, session: str) -> dict[str, Any]:
    block = {"type": "tool_use", "id": call_id, "name": "Read", "input": {"file_path": "f"}}
    return {
        "type": "assistant",
        "sessionId": session,
        "timestamp": stamp,
        "message": {"role": "assistant", "content": [block]},
    }


def _result(call_id: str, text: str, session: str, error: bool, as_list: bool) -> dict[str, Any]:
    content: Any = [{"type": "text", "text": text}] if as_list else text
    block = {"type": "tool_result", "tool_use_id": call_id, "content": content, "is_error": error}
    return {
        "type": "user",
        "sessionId": session,
        "message": {"role": "user", "content": [block]},
    }


def _denied(call_id: str, session: str, as_list: bool = False) -> dict[str, Any]:
    text = f"{DENIAL_MARKER} before asking, re-read the work item's Purpose."
    return _result(call_id, text, session, True, as_list)


def _answered(call_id: str, session: str) -> dict[str, Any]:
    return _result(call_id, "User has answered your questions.", session, False, False)


def _typed(text: str, session: str, as_list: bool = False, meta: bool = False) -> dict[str, Any]:
    content: Any = [{"type": "text", "text": text}] if as_list else text
    line: dict[str, Any] = {
        "type": "user",
        "sessionId": session,
        "message": {"role": "user", "content": content},
    }
    if meta:
        line["isMeta"] = True
    return line


def _write(path: Path, lines: list[Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(line if isinstance(line, str) else json.dumps(line) for line in lines)
    path.write_text(text + "\n", encoding="utf-8")


def self_test() -> int:
    checks = 0

    def check(name: str, actual: Any, expected: Any) -> None:
        nonlocal checks
        if actual != expected:
            raise AssertionError(f"{name}: expected {expected!r}, got {actual!r}")
        checks += 1
        print(f"ok  {name} = {actual!r}")

    q_same = "Which  release channel\nshould this build go to?"
    q_changed_a = "Should the cache be kept in memory or on disk?"
    q_changed_b = "The card's purpose names two readers. Which reader decides the wording?"
    q_reword_a = "Which database should the service use for storing its sessions?"
    q_reword_b = "Which database should this service use for storing its sessions?"
    q_none = "세션을 끝내기 전에 카드를 닫을까요?"
    q_plain = "Do you want the report as a table?"
    q_typed_a = "May I delete the old export folder?"
    q_typed_b = "Which export format do you need?"
    secrets = [q_changed_a, q_changed_b, q_reword_a, q_none, q_plain, q_typed_a, q_typed_b]
    secrets += ["old exports", "-Users-someone-secret-app", "-Users-someone-other", "sess-"]
    secrets += ["release channel"]

    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder) / "projects"
        app, other = root / "-Users-someone-secret-app", root / "-Users-someone-other"
        nov, dec = "2026-11-30T10:00:00.000Z", "2026-12-02T10:00:00.000Z"
        same_lines = [
            _typed("start", "sess-1"),
            _ask("t1", q_same, nov, "sess-1"),
            _denied("t1", "sess-1"),
            _ask("t2", q_same.upper().replace("\n", "  "), nov, "sess-1"),
            _answered("t2", "sess-1"),
        ]
        _write(app / "same.jsonl", same_lines)
        changed_lines = [
            _ask("t3", q_changed_a, dec, "sess-2"),
            _denied("t3", "sess-2", as_list=True),
            _typed("<system-reminder>injected</system-reminder>", "sess-2", meta=True),
            _tool("t4", dec, "sess-2"),
            _result("t4", "file text", "sess-2", False, False),
            _tool("t5", dec, "sess-2"),
            _result("t5", "file text", "sess-2", False, True),
            _ask("t6", q_changed_b, dec, "sess-2"),
            _answered("t6", "sess-2"),
        ]
        _write(app / "changed.jsonl", changed_lines)
        # A resumed copy of the same session that stops right after the denial.
        _write(app / "changed-copy.jsonl", changed_lines[:2])
        _write(
            app / "reworded.jsonl",
            [
                _ask("t7", q_reword_a, dec, "sess-3"),
                _denied("t7", "sess-3"),
                # A subagent's prompt is not a message the person typed.
                {**_typed("sub task", "sess-3"), "isSidechain": True, "agentId": "a1"},
                _ask("t8", q_reword_b, dec, "sess-3"),
                _answered("t8", "sess-3"),
            ],
        )
        _write(
            other / "none.jsonl",
            [
                _ask("t9", q_none, dec, "sess-4"),
                _denied("t9", "sess-4"),
                _tool("t10", dec, "sess-4"),
                _result("t10", f"source text that quotes {DENIAL_MARKER}", "sess-4", False, False),
            ],
        )
        _write(
            other / "plain.jsonl",
            [
                "this line is not JSON {",
                [1, 2, 3],
                {"type": "summary", "summary": "no message key"},
                {"type": "assistant", "message": {"content": "a string, not a list"}},
                _ask("t11", q_plain, dec, "sess-5"),
                _answered("t11", "sess-5"),
            ],
        )
        _write(
            other / "typed.jsonl",
            [
                _ask("t12", q_typed_a, dec, "sess-6"),
                _denied("t12", "sess-6"),
                _said("I will read the folder first.", dec, "sess-6"),
                _said("The folder holds old exports. Should I delete it?", dec, "sess-6"),
                _typed("no, leave it", "sess-6", as_list=True),
                _ask("t13", q_typed_b, dec, "sess-6"),
                _answered("t13", "sess-6"),
            ],
        )
        _write(other / "sub" / "no-questions.jsonl", [_typed("hello", "sess-7")])

        out = Path(folder) / "out" / "b3.json"
        printed = io.StringIO()
        arguments = build_parser().parse_args(
            ["--transcripts", str(root), "--out", str(out), "--show-pairs", "10"]
        )
        with contextlib.redirect_stdout(printed):
            check("exit code", run(arguments), 0)
        written = out.read_text(encoding="utf-8")
        summary = json.loads(written)
        totals, read = summary["totals"], summary["read"]
        check("transcript_files", read["transcript_files"], 8)
        check("sessions", read["sessions"], 7)
        check("files_with_denial", read["files_with_denial"], 5)
        check("duplicate_calls_skipped", read["duplicate_calls_skipped"], 1)
        check("unparsed_lines", read["unparsed_lines_in_files_with_question_calls"], 2)
        check("denied", totals["denied"], 5)
        check("asked_same", totals["asked_same"], 1)
        check("asked_changed", totals["asked_changed"], 2)
        check("asked_reworded", totals["asked_reworded"], 1)
        check("not_asked", totals["not_asked"], 2)
        check("asked_unreadable", totals["asked_unreadable"], 0)
        check(
            "passed_without_denial",
            totals["passed_without_denial"],
            {"total": 5, "in_sessions_with_denial": 4, "in_sessions_without_denial": 1},
        )
        check(
            "not_asked_span_ended_by",
            totals["not_asked_span_ended_by"],
            {"person_message": 1, "end_of_file": 1},
        )
        check(
            "not_asked_last_assistant_text",
            totals["not_asked_last_assistant_text"],
            {"has_question_mark": 1, "no_question_mark": 0, "no_text": 1},
        )
        between = summary["other_tool_calls_before_next_question_or_span_end"]
        check("other tools, asked_changed", between["asked_changed"]["max"], 2)
        check("other tools, not_asked", between["not_asked"], {"count": 2, "median": 0.5, "max": 1})
        check("by_month 2026-11 denied", summary["by_month"]["2026-11"]["denied"], 1)
        check("by_month 2026-12 denied", summary["by_month"]["2026-12"]["denied"], 4)
        check(
            "by_project labels and denials",
            [(row["label"], row["denied"]) for row in summary["by_project"]],
            [("project-1", 3), ("project-2", 2)],
        )
        check("denied_with_is_error", summary["format_checks"]["denied_with_is_error"], 5)
        leaked = [secret for secret in secrets + [folder] if secret.lower() in written.lower()]
        check("private text in the output file", leaked, [])
        check("pairs are printed to the terminal", q_changed_b in printed.getvalue(), True)

        since, _ = scan(root, "2026-12-01")
        check("--since 2026-12-01 denied", since["totals"]["denied"], 4)
        check("--since excluded calls", since["read"]["calls_excluded_by_since"], 2)
    print(f"self-test passed: {checks} checks")
    return 0


def since_date(value: str) -> str:
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"not a YYYY-MM-DD date: {value}") from error


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--transcripts", default="~/.claude/projects", help="transcript folder")
    parser.add_argument("--out", help="JSON file to write (numbers only)")
    parser.add_argument("--since", type=since_date, help="only calls on or after this UTC date")
    parser.add_argument(
        "--show-pairs",
        type=int,
        default=0,
        metavar="N",
        help="print up to N question pairs to the terminal; never written to --out",
    )
    parser.add_argument("--self-test", action="store_true", help="run on synthetic transcripts")
    return parser


def main() -> int:
    arguments = build_parser().parse_args()
    return self_test() if arguments.self_test else run(arguments)


if __name__ == "__main__":
    sys.exit(main())
