#!/usr/bin/env python3
"""Close a Stage work item by RUNNING its verification checks.

`verification: passed` becomes a byproduct of executing the checks and observing
their output, not a hand-typed claim (the honesty gap behind commit 79c86ee9).

Honest scope: this runs the checks you give it and captures their evidence. It
does NOT judge whether those checks are sufficient for the item's kind — supply
the kind-appropriate checks (see operations/verification.md). A check that runs
nothing (e.g. `true`, or unittest over an empty dir) will pass; that is the
caller's responsibility.

Closing also requires what the completion gate and audit require: a completed
retrospective (with an existing retrospective_ref) and a FINAL promotion
decision — otherwise the item would audit-fail (WORK008) and block later commits.

Usage:
    close_work.py --project-root . W-00000008 --allocate-retrospective

    close_work.py --project-root . W-00000008 \
        --check "python3 -m unittest discover -s stage/hooks/tests -q" \
        --check "python3 stage/scripts/audit_stage.py" \
        [--promotion <final-choice>] [--timeout 900] [--review-timeout 3600] [--archive]
        [--review-commit <rev>]...

A review at close reads the paths of the HEAD commit. `--review-commit` (repeatable) names
the commits whose paths it reads instead, for a card whose code is not in HEAD (O-00000058).
The output of the checks reaches the reviewer as a `### Checks at close` section of the work
log (`review_material.py`).

`--archive` archives the closed top-level item in the same command. Without it the
completed card waits in `work/current/`, which the drivers rely on: their landing
step commits the closed card from there.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

# The review resolver lives in the hook package (one owning definition, shared
# with the audit). close_work is stdlib-only and stage_paths is too, so a path
# insert is safe and side-effect-free.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "hooks"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from lifecycle_paths import v4_lifecycle_paths  # noqa: E402
from stage_process import run_bounded  # noqa: E402
from stage_record_paths import check_file_paths, record_path  # noqa: E402
from stage_paths import (  # noqa: E402
    ACTIVE_TOPOLOGY_V4,
    active_topology,
    load_review_config,
    resolve_independent_review_command,
    resolve_independent_reviewer_venue,
    resolve_review_command,
    schema_migration_banner,
)
from stage_purposes import sections_on_demand, with_section  # noqa: E402
from stage_work import (  # noqa: E402
    GATE_FIELD_DEFAULTS,
    VENUE_EXCEPTION_AUTHORIZATION,
    decision_status,
    item_from_fields,
    load_all_work_items,
    non_terminal_children,
    parse_frontmatter,
    resolve_decision_record,
    split_scope,
)
from worktree_guard import ORDER_CONTRACT, dirty_paths_in_scope  # noqa: E402
from driver_repository import changed_repository_paths  # noqa: E402
from driver_environment import (  # noqa: E402
    EFFORT_ENV,
    MODEL_ENV,
    model_tier_environment,
)
from driver_model_fallback import run_with_model_fallbacks  # noqa: E402
import audit_stage  # noqa: E402
import ran_floor  # noqa: E402
import review_containment  # noqa: E402
import review_material  # noqa: E402
import work_load  # noqa: E402
import refresh_decision_index  # noqa: E402

OPEN_TO_CLOSE = {"active", "review"}
PROMOTION_FINAL = {"approved", "promoted", "deferred", "not_applicable", "rejected"}
_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
MAX_LINES = 40
MAX_BYTES = 4000
# A reviewer reads the card, the log, and every changed path at high reasoning
# effort, so it gets its own budget instead of the per-check one.
DEFAULT_REVIEW_TIMEOUT = 3600
WORK_LOG_RELATIVE_DIR = Path(".stage/.runtime/driver/logs")
REVIEW_VERDICT_RELATIVE_DIR = Path(".stage/.runtime/driver/verdicts")
# How a reviewer reached one criterion's verdict (DE-00000101). `ran`: it ran a command
# or observed the behavior itself. `read`: it read files or records. `unable`: it could
# not gather the evidence the criterion needs, which is never a pass.
REVIEW_METHODS = ("ran", "read", "unable")
REVIEW_METHOD_UNABLE = "unable"
WORK_LOG_PREAMBLE = """\
# Stage 작업 로그 — {item_id}

## 책임 경계

이 로그는 실행 시도별 작업자의 작업 내용·이유·변경 경로 주장과 리뷰어의 시도별 판정을
소유한다. 작업 카드는 지속되는 수명 주기 상태와 `## Progress`, `## Verification`을
소유한다. 회고와 승격 결정은 회고 파일이 소유한다. 닫을 때 받은 리뷰마다 성공 기준별
판정 한 줄은 카드의 `## Verification`이, 승인된 마지막 판 실행 보고의 `What changed`·`Why`·
`Decisions made`·`Work not done` 네 줄은 카드의 `## Progress`가 소유한다. 이 로그는 커밋되지 않는
`.stage/.runtime/` 아래에 있기 때문이다. 그 밖의 사실은 두 파일에 복제하지 않고 서로의 소유
사실은 경로로 참조한다.
"""
EXECUTOR_REPORT_MARKER = "### Executor report"
# The report lines close copies onto the card; the rest of a report is attempt-local.
CARD_REPORT_LABELS = ("What changed", "Why", "Decisions made", "Work not done")
REVIEW_DISPOSITIONS_LABEL = "Review dispositions (JSON):"
# Card fields only this close tool and the retrospective procedure write; an
# executor that sets them claims an outcome no check produced (O-00000054).
CLOSE_OWNED_FIELDS = ("status", "verification", "review", "retrospective", "retrospective_ref")


def field(text: str, name: str) -> str:
    match = re.search(rf"^{re.escape(name)}:[ \t]*(.*)$", text, re.MULTILINE)
    return match.group(1).strip().strip("'\"") if match else ""


def set_field(text: str, name: str, value: str) -> str:
    updated, count = re.subn(
        rf"^({re.escape(name)}:)[ \t]*.*$",
        rf"\g<1> {value}",
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if count != 1:
        raise ValueError(f"missing lifecycle field `{name}`")
    return updated


def decision_index_preflight_error(stage_root: Path) -> str | None:
    """Reject an index shape that cannot be refreshed before close mutates anything."""

    index_path = stage_root / refresh_decision_index.INDEX_RELATIVE
    if not index_path.exists():
        return None
    try:
        existing = index_path.read_text(encoding="utf-8")
        refresh_decision_index.render_index(stage_root, existing)
    except (OSError, refresh_decision_index.IndexFormatError) as exc:
        return f"pending-decision index cannot be refreshed safely: {exc}"
    return None


def refresh_and_audit_decision_index(project_root: Path) -> str | None:
    """Refresh the optional derived view and run its owning audit check."""

    stage_root = project_root / ".stage"
    index_path = stage_root / refresh_decision_index.INDEX_RELATIVE
    if not index_path.exists():
        return None
    try:
        refresh_decision_index.refresh_index(project_root)
    except (OSError, refresh_decision_index.IndexFormatError) as exc:
        return f"pending-decision index refresh failed after close: {exc}"

    audit = audit_stage.Audit(project_root)
    audit.audit_pending_decision_index()
    errors = [
        finding.message
        for finding in audit.findings
        if finding.severity == "error"
    ]
    if errors:
        return "pending-decision index audit failed after close: " + "; ".join(errors)
    return None


def append_to_section(text: str, heading: str, body: str) -> str:
    # Body goes through a replacement FUNCTION, never an `rf"...\g<1>..."` template:
    # the check output is arbitrary and would otherwise be read as regex escapes
    # (`\1`, `\U…`) — a crash or silent corruption. Tail is a lookahead so the
    # section may be the last heading (\Z) without swallowing the next one.
    pattern = rf"(## {re.escape(heading)}\n)(.*?)(?=\n## |\Z)"

    def append(match: re.Match[str]) -> str:
        return f"{match.group(1)}{match.group(2)}\n{body}\n"

    return re.sub(pattern, append, text, count=1, flags=re.DOTALL)


def decisions_requiring_promotion_choice(
    stage_root: Path, decision_refs: tuple[str, ...]
) -> list[str]:
    """Return linked decisions that are not one-time venue exceptions."""

    required: list[str] = []
    for decision_ref in decision_refs:
        path = resolve_decision_record(stage_root, decision_ref)
        fields = parse_frontmatter(path) if path is not None else {}
        if (fields.get("authorizes") or "").strip() != VENUE_EXCEPTION_AUTHORIZATION:
            required.append(decision_ref)
    return required


def work_log_path(stage_root: Path, item_id: str) -> Path:
    return record_path(stage_root.parent / WORK_LOG_RELATIVE_DIR, item_id)


def work_log_reference(item_id: str) -> str:
    return record_path(WORK_LOG_RELATIVE_DIR, item_id).as_posix()


def ensure_work_log(stage_root: Path, item_id: str) -> Path:
    path = work_log_path(stage_root, item_id)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text(
                WORK_LOG_PREAMBLE.format(item_id=item_id),
                encoding="utf-8",
            )
    except OSError as exc:
        raise RuntimeError(f"cannot create work log for {item_id}: {exc}") from exc
    return path


def read_work_log(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RuntimeError(f"cannot read work log {path}: {exc}") from exc


def review_verdict_path(stage_root: Path, item_id: str) -> Path:
    return stage_root.parent / REVIEW_VERDICT_RELATIVE_DIR / f"{item_id}.json"


def review_written_paths(
    project_root: Path,
    before: dict[str, str],
    after: dict[str, str],
    verdict_file: Path,
) -> list[str]:
    """Repository paths that changed between two snapshots, other than the verdict file."""

    try:
        verdict = verdict_file.resolve().relative_to(project_root.resolve()).as_posix()
    except ValueError:
        verdict = ""
    return [path for path in changed_repository_paths(before, after) if path != verdict]


def reject_review_writes(
    project_root: Path,
    before: dict[str, str],
    after: dict[str, str],
    verdict_file: Path,
) -> str:
    """Fail a review that changed repository files other than its verdict file.

    A reviewer's permission rules govern its own tool calls, not the code its test
    commands run, so the repository is compared around the review command. On a
    change the verdict is removed so no approval survives, the changed files are
    left in place (reverting could discard a person's edits), and the returned
    message names them. Returns "" when only the verdict file changed.
    """

    written = review_written_paths(project_root, before, after, verdict_file)
    if not written:
        return ""
    verdict_file.unlink(missing_ok=True)
    return (
        "the review changed repository files other than its verdict file: "
        + ", ".join(written)
        + "; verdict removed and files left in place: inspect and discard them before the "
        "next review (edits someone made in this checkout during the review count too)"
    )


def clear_review_verdict(path: Path) -> None:
    """Remove the prior verdict so a missing new result cannot reuse stale approval."""

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.unlink(missing_ok=True)
    except OSError as exc:
        raise RuntimeError(f"cannot prepare review verdict file {path}: {exc}") from exc


def load_review_verdict(path: Path) -> tuple[dict[str, object] | None, str]:
    """Load and validate the reviewer-owned JSON verdict."""

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, "review verdict file is missing"
    except json.JSONDecodeError:
        return None, "review verdict file is invalid JSON"
    except OSError as exc:
        return None, f"cannot read review verdict file: {exc}"
    return normalize_review_verdict(raw)


def normalize_review_verdict(
    raw: object, *, merged: bool = False
) -> tuple[dict[str, object] | None, str]:
    """Validate a reviewer verdict object and return its normalized form.

    Every criterion names its `method` (`REVIEW_METHODS`). A criterion the reviewer
    was `unable` to gather evidence for must be `FAIL`, so a review that needed to
    run something and could not never approves the work.

    A driver-merged re-review verdict (`merged`) also carries a positive
    `reviewed_in_round` on every criterion. close_work.py and the driver share
    this one rule set so they never accept the same verdict differently.
    """
    if not isinstance(raw, dict) or set(raw) != {"criteria", "approved"}:
        return None, (
            "review verdict must contain exactly `criteria` and `approved`"
        )
    criteria = raw["criteria"]
    approved = raw["approved"]
    if not isinstance(criteria, list) or not criteria:
        return None, "review verdict criteria must be a non-empty array"
    if type(approved) is not bool:
        return None, "review verdict approved must be a boolean"

    keys = {"criterion", "verdict", "method", "reason"}
    if merged:
        keys.add("reviewed_in_round")
    normalized: list[dict[str, object]] = []
    seen_criteria: set[str] = set()
    for entry in criteria:
        if not isinstance(entry, dict) or set(entry) != keys:
            return None, (
                "each merged review criterion must contain exactly `criterion`, "
                "`verdict`, `method`, `reason`, and `reviewed_in_round`"
                if merged
                else "each review criterion must contain exactly `criterion`, "
                "`verdict`, `method`, and `reason`"
            )
        criterion = entry["criterion"]
        verdict = entry["verdict"]
        method = entry["method"]
        reason = entry["reason"]
        if not all(
            isinstance(value, str)
            for value in (criterion, verdict, method, reason)
        ):
            return None, "review criterion values must be strings"
        if (
            not criterion.strip()
            or not reason.strip()
            or "\n" in criterion
            or "\r" in criterion
            or "\n" in reason
            or "\r" in reason
        ):
            return None, (
                "review criterion and reason must be non-empty one-line strings"
            )
        if criterion in seen_criteria:
            return None, "review verdict criteria must be unique"
        if verdict not in {"PASS", "FAIL"}:
            return None, "review criterion verdict must be `PASS` or `FAIL`"
        if method not in REVIEW_METHODS:
            return None, (
                "review criterion method must be `ran`, `read`, or `unable`"
            )
        if method == REVIEW_METHOD_UNABLE and verdict != "FAIL":
            return None, (
                "a review criterion whose method is `unable` must be `FAIL`: "
                "evidence the reviewer did not gather is not a pass"
            )
        normalized_entry: dict[str, object] = {
            "criterion": criterion,
            "verdict": verdict,
            "method": method,
            "reason": reason,
        }
        if merged:
            reviewed_in_round = entry["reviewed_in_round"]
            if type(reviewed_in_round) is not int or reviewed_in_round < 1:
                return None, "reviewed_in_round must be a positive integer"
            normalized_entry["reviewed_in_round"] = reviewed_in_round
        seen_criteria.add(criterion)
        normalized.append(normalized_entry)

    all_passed = all(entry["verdict"] == "PASS" for entry in normalized)
    if approved != all_passed:
        return None, (
            "review verdict approved must be true exactly when every criterion passes"
        )
    return {"criteria": normalized, "approved": approved}, ""


def rejection_error(verdict: dict[str, object] | None) -> str:
    """Why a valid verdict does not approve the work, or "" when it approves.

    Names the criteria the reviewer was `unable` to judge, so a review that could
    not run what it needed reads differently from one that found a defect.
    """

    if verdict is not None and verdict["approved"] is True:
        return ""
    message = "review verdict did not approve the work item"
    criteria = verdict["criteria"] if verdict is not None else []
    assert isinstance(criteria, list)
    unable = [
        str(number)
        for number, entry in enumerate(criteria, 1)
        if entry["method"] == REVIEW_METHOD_UNABLE
    ]
    if unable:
        message += (
            f": the reviewer could not gather evidence for criterion {', '.join(unable)}"
            " (method `unable`)"
        )
    return message


def review_verdict_error(path: Path) -> str:
    verdict, error = load_review_verdict(path)
    if error:
        return error
    return rejection_error(verdict)


def one_line(text: str) -> str:
    return " ".join(_CTRL_RE.sub("", text).split())


def check_record_line(commands: list[str], day: str) -> str:
    """The card's committed record of the checks that passed at close."""

    listed = "; ".join(f"`{one_line(command)}`" for command in commands)
    return f"- Checks at close {day}: {len(commands)} passed — {listed}"


def reviewer_label(command: str, fallback: str = "reviewer") -> str:
    """Name who judged: the review command's `--label`, or the companion that replaced it."""

    match = re.search(r"--label[ =]([A-Za-z0-9_.-]+)", command)
    label = match.group(1) if match else fallback
    # codex_companion.py hands the review to this override when it is set.
    override = os.environ.get("STAGE_CODEX_COMPANION", "").strip()
    if label == "codex" and override:
        return Path(override).stem
    return label


def review_record_line(
    path: Path, reviewer: str, day: str, *, rejected: bool = False
) -> str:
    """One committed line per review: who judged, the outcome, and each criterion's
    verdict and method.

    `rejected` records the review as rejected although its verdict approves, for a close
    that refused the verdict (the `ran` floor, `ran_floor.py`): every mark then reads PASS.

    Reasons stay in the uncommitted work log. Raises RuntimeError when the verdict
    file holds no valid verdict, because then there is no judgement to record.
    """

    verdict, error = load_review_verdict(path)
    if error or verdict is None:
        raise RuntimeError(error or "review verdict is missing")
    criteria = verdict["criteria"]
    assert isinstance(criteria, list)
    marks = ", ".join(
        f"{number} {entry['verdict']} {entry['method']}"
        for number, entry in enumerate(criteria, 1)
    )
    outcome = "approved" if verdict["approved"] is True and not rejected else "rejected"
    return f"- Review at close {day} by {one_line(reviewer)}: {outcome} ({marks})"


def record_rejected_review(
    item_path: Path,
    verdict_path: Path,
    reviewer: str,
    traces_line: str = "",
    *,
    floor_failed: bool = False,
) -> bool:
    """Leave a rejecting verdict on the still-open card; False when there was none.

    `traces_line` is that review's `- Reviewer traces at close` line, written after it.
    `floor_failed` records an approving verdict the `ran` floor refused as rejected.
    """

    try:
        line = review_record_line(
            verdict_path, reviewer, date.today().isoformat(), rejected=floor_failed
        )
        if traces_line:
            line += f"\n{traces_line}"
        text = item_path.read_text(encoding="utf-8")
        item_path.write_text(
            append_to_section(with_section(text, "Verification"), "Verification", line),
            encoding="utf-8",
        )
    except (OSError, RuntimeError, ValueError):
        return False
    return True


def traces_record_line(traces: list[review_containment.ReviewTraces]) -> str:
    """The card line for what the review at this close left, or "" when it left nothing."""

    return traces[-1].record_line(date.today().isoformat()) if traces else ""


def review_failure_note(recorded: bool) -> str:
    if recorded:
        return "the rejection is recorded on the card; its status is unchanged"
    return "work item unchanged"


def close_owned_fields(card_path: Path) -> dict[str, str | None]:
    """Each close-owned frontmatter line of a card as written, or None when absent."""

    lines = card_path.read_text(encoding="utf-8").split("\n")
    end = lines.index("---", 1) if lines[:1] == ["---"] and "---" in lines[1:] else 0
    found: dict[str, str | None] = dict.fromkeys(CLOSE_OWNED_FIELDS)
    for line in lines[1:end]:
        name = line.split(":", 1)[0]
        if name in found and found[name] is None:
            found[name] = line
    return found


def _field_value(line: str | None) -> str:
    return line.split(":", 1)[1].strip() if line else ""


def close_owned_fields_error(card_path: Path, before: dict[str, str | None]) -> str:
    """Restore each close-owned field an executor changed during its turn and name
    the changes, or return '' when it changed none.

    Restoring keeps a rejected attempt from leaving a hand-set value that the next
    attempt's snapshot would take as the starting point.
    """
    after = close_owned_fields(card_path)
    changed = [name for name in CLOSE_OWNED_FIELDS if after[name] != before.get(name)]
    if not changed:
        return ""
    lines = card_path.read_text(encoding="utf-8").split("\n")
    for name in changed:
        end = lines.index("---", 1)
        index = next(
            (i for i in range(1, end) if lines[i].split(":", 1)[0] == name), None
        )
        original = before.get(name)
        if index is None and original is not None:
            lines.insert(end, original)
        elif index is not None and original is None:
            del lines[index]
        elif index is not None and original is not None:
            lines[index] = original
    card_path.write_text("\n".join(lines), encoding="utf-8")
    changes = "; ".join(
        f"{name}: `{_field_value(before.get(name))}` -> `{_field_value(after[name])}`"
        for name in changed
    )
    return (
        f"executor changed close-owned work card field(s) {changes}"
        " — close_work.py and the retrospective procedure own them; restored them"
    )


def latest_executor_report_lines(log_text: str) -> list[str]:
    """Return the card-owned lines of the last executor report, in contract order."""

    starts = section_marker_starts(log_text, EXECUTOR_REPORT_MARKER)
    if not starts:
        return []
    _marker, _newline, body = log_text[starts[-1] :].partition("\n")
    next_heading = re.search(r"(?m)^#{1,6}[ \t]", body)
    if next_heading:
        body = body[: next_heading.start()]
    lines = []
    for label in CARD_REPORT_LABELS:
        match = re.search(rf"(?m)^{re.escape(label)}:[ \t]*(.+?)[ \t]*\r?$", body)
        if match and match.group(1).strip():
            lines.append(f"{label}: {fence_safe(match.group(1).strip())}")
    return lines


def review_verdict_failures(path: Path) -> list[str]:
    verdict, error = load_review_verdict(path)
    if error or verdict is None:
        return []
    criteria = verdict["criteria"]
    assert isinstance(criteria, list)
    return [
        entry["criterion"]
        for entry in criteria
        if isinstance(entry, dict) and entry.get("verdict") == "FAIL"
    ]


def section_marker_starts(text: str, marker: str) -> list[int]:
    """Return starts of marker heading lines, excluding marker mentions in prose."""

    return [
        match.start()
        for match in re.finditer(
            rf"(?m)^{re.escape(marker)}[ \t]*\r?$",
            text,
        )
    ]


def executor_report_error(
    previous_log: str,
    current_log: str,
    observed_paths: list[str],
    review_findings: list[str] | None = None,
    *,
    ignored_paths: list[str] | None = None,
) -> str:
    if current_log == previous_log:
        return "executor did not append a work log report"
    if not current_log.startswith(previous_log):
        return "executor rewrote existing work log content instead of appending"
    addition = current_log[len(previous_log) :]
    if len(section_marker_starts(addition, EXECUTOR_REPORT_MARKER)) != 1:
        return "executor must append exactly one `### Executor report` per attempt"
    for label in (*CARD_REPORT_LABELS, "Review request"):
        match = re.search(rf"(?m)^{re.escape(label)}:[ \t]*(.+)$", addition)
        if not match or not match.group(1).strip():
            return f"executor work log report is missing non-empty `{label}:`"
    paths_match = re.search(
        r"(?m)^Changed paths \(JSON\):[ \t]*\n([^\r\n]+)$",
        addition,
    )
    if not paths_match:
        return "executor work log report is missing one-line `Changed paths (JSON):`"
    try:
        claimed = json.loads(paths_match.group(1))
    except json.JSONDecodeError as exc:
        return f"executor changed-path claim is invalid JSON: {exc.msg}"
    if (
        not isinstance(claimed, list)
        or any(not isinstance(path, str) or not path for path in claimed)
        or len(set(claimed)) != len(claimed)
    ):
        return "executor changed-path claim must be a JSON array of unique non-empty strings"
    unsafe = [
        path
        for path in claimed
        if Path(path).is_absolute()
        or path == "."
        or ".." in Path(path).parts
        or "\\" in path
    ]
    if unsafe:
        return f"executor changed-path claim contains unsafe repository paths: {unsafe}"
    ignored = set(ignored_paths or [])
    claimed_paths = sorted(path for path in claimed if path not in ignored)
    expected_paths = sorted(path for path in observed_paths if path not in ignored)
    dispositions, disposition_error = executor_review_dispositions(
        previous_log,
        current_log,
        review_findings or [],
    )
    if disposition_error:
        return disposition_error
    reasoned_empty_claim = (
        not claimed_paths
        and bool(dispositions)
        and all(
            entry["disposition"] in {"decline", "defer"}
            for entry in dispositions
        )
    )
    if claimed_paths != expected_paths and not reasoned_empty_claim:
        return (
            "executor claimed changed paths do not match driver observation: "
            f"claimed={claimed_paths}, observed={expected_paths}"
        )
    return ""


def executor_review_dispositions(
    previous_log: str,
    current_log: str,
    review_findings: list[str],
) -> tuple[list[dict[str, str]], str]:
    """Validate one exact, reasoned disposition for each pending review failure."""

    if not review_findings:
        return [], ""
    if not current_log.startswith(previous_log):
        return [], "executor rewrote existing work log content instead of appending"
    addition = current_log[len(previous_log) :]
    match = re.search(
        rf"(?m)^{re.escape(REVIEW_DISPOSITIONS_LABEL)}[ \t]*\n([^\r\n]+)$",
        addition,
    )
    if not match:
        return [], (
            "executor work log report is missing one-line "
            f"`{REVIEW_DISPOSITIONS_LABEL}` for pending review failures"
        )
    try:
        raw_dispositions = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        return [], f"executor review dispositions are invalid JSON: {exc.msg}"
    if not isinstance(raw_dispositions, list):
        return [], "executor review dispositions must be a JSON array"

    dispositions: list[dict[str, str]] = []
    for entry in raw_dispositions:
        if not isinstance(entry, dict) or set(entry) != {
            "finding",
            "disposition",
            "reason",
        }:
            return [], (
                "each executor review disposition must contain exactly "
                "`finding`, `disposition`, and `reason`"
            )
        finding = entry["finding"]
        disposition = entry["disposition"]
        reason = entry["reason"]
        if not all(isinstance(value, str) for value in (finding, disposition, reason)):
            return [], "executor review disposition values must be strings"
        if disposition not in {"accept", "decline", "defer"}:
            return [], (
                "executor review disposition must be `accept`, `decline`, or `defer`"
            )
        if not reason.strip() or "\n" in reason or "\r" in reason:
            return [], "executor review disposition requires a non-empty one-line reason"
        dispositions.append(
            {
                "finding": finding,
                "disposition": disposition,
                "reason": reason,
            }
        )

    claimed_findings = [entry["finding"] for entry in dispositions]
    if claimed_findings != review_findings:
        return [], (
            "executor review dispositions do not match the pending failures: "
            f"claimed={claimed_findings}, pending={review_findings}"
        )
    return dispositions, ""


def fence_safe(text: str) -> str:
    return _CTRL_RE.sub("", text).replace("```", "``​`")  # don't break the evidence fence


def clip(output: str) -> str:
    cleaned = fence_safe(output)
    lines = cleaned.splitlines()
    clipped = lines[-MAX_LINES:]
    text = "\n".join(clipped)
    if len(text.encode("utf-8")) > MAX_BYTES:
        text = text.encode("utf-8")[-MAX_BYTES:].decode("utf-8", "ignore")
    prefix = "" if len(lines) <= MAX_LINES else f"... ({len(lines) - MAX_LINES} earlier lines omitted)\n"
    return prefix + text


def archive_closed_item(stage_root: Path, item_id: str) -> str:
    """Archive one closed top-level item; the result line contains ERROR on failure."""

    archive_dir = Path(__file__).resolve().parents[1] / "stage-archive"
    if str(archive_dir) not in sys.path:
        sys.path.insert(0, str(archive_dir))
    import archive_work

    return archive_work.archive_one(
        stage_root, item_id, archive_work.blocking_children_by_parent(stage_root)
    )


def archive_after_close(stage_root: Path, item_id: str) -> int:
    result = archive_closed_item(stage_root, item_id)
    if "ERROR" in result:
        print(
            f"{item_id}: closed, but archiving failed: {result}\n"
            "Resolve it, then run `archive_work.py` for this item (stage-archive skill).",
            file=sys.stderr,
        )
        return 1
    print(result)
    return 0


def run_check(
    command: str,
    timeout: int,
    cwd: Path,
    env: dict[str, str] | None = None,
    timeout_source: str = "",
) -> tuple[bool, str, str]:
    # Returns (ok, evidence_block, raw_output). cwd is the project root so a
    # check's relative paths resolve the same way whatever directory close_work
    # was launched from.
    try:
        proc = run_bounded(command, shell=True, timeout=timeout, cwd=cwd, env=env)
    except subprocess.TimeoutExpired:
        source = f" ({timeout_source})" if timeout_source else ""
        msg = f"$ {command}\n[TIMED OUT after {timeout}s]{source}"
        return False, msg, msg
    output = (proc.stdout or "") + (proc.stderr or "")
    header = f"$ {command}\n[exit {proc.returncode}]"
    return proc.returncode == 0, f"{header}\n{clip(output)}", output


def committed_paths_in_head(project_root: Path, timeout: int) -> list[str]:
    return review_material.committed_paths(project_root, ["HEAD"], timeout)


def close_review_environment(
    project_root: Path,
    item_path: Path,
    item_id: str,
    changed_paths_file: Path,
    timeout: int,
    review_commits: list[str] | None = None,
) -> dict[str, str]:
    """The environment of one review at close; writes the path list the reviewer reads.

    The list holds the paths of the HEAD commit, or of `review_commits` when given.
    """

    if review_commits:
        paths = review_material.committed_paths(project_root, review_commits, timeout)
    else:
        paths = committed_paths_in_head(project_root, timeout)
        warning = review_material.records_only_warning(paths)
        if warning:
            print(f"{item_id}: {warning}", file=sys.stderr)
    work_log = ensure_work_log(project_root / ".stage", item_id)
    verdict_file = review_verdict_path(project_root / ".stage", item_id)
    clear_review_verdict(verdict_file)
    try:
        changed_paths_file.write_text(
            json.dumps(paths, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except OSError as exc:
        raise RuntimeError(f"cannot write close-owned review path list: {exc}") from exc
    environment = os.environ.copy()
    environment.pop(MODEL_ENV, None)
    environment.pop(EFFORT_ENV, None)
    item = item_from_fields(item_path, parse_frontmatter(item_path), GATE_FIELD_DEFAULTS)
    reviewer_venue = resolve_independent_reviewer_venue(
        load_review_config(project_root / ".stage"), item.venue
    )
    if reviewer_venue:
        environment.update(model_tier_environment(project_root, item, reviewer_venue))
    environment["STAGE_WORK_ITEM_PATH"] = str(item_path.resolve())
    environment["STAGE_CHANGED_PATHS_FILE"] = str(changed_paths_file.resolve())
    environment["STAGE_REVIEW_VERDICT_FILE"] = str(verdict_file.resolve())
    environment["STAGE_WORK_LOG_PATH"] = str(work_log.resolve())
    return environment


def run_close_review(
    project_root: Path,
    item_path: Path,
    item_id: str,
    command: str,
    timeout: int,
    review_timeout: int,
    *,
    review_commits: list[str] | None = None,
    check_output: str = "",
    traces: list[review_containment.ReviewTraces] | None = None,
) -> tuple[bool, str]:
    """Run one review at close and return whether it passed and, if not, why.

    `review_commits` names the commits whose paths the reviewer reads (default: HEAD).
    `check_output` is the `### Checks at close` section appended to the work log before
    the review, so the reviewer sees what the checks printed.
    `traces` receives what the review left that does not fail it (ignored files written,
    commands naming records outside the repository); each is also printed as a WARNING.

    Raises RuntimeError when the review material or the repository snapshots
    cannot be prepared; a failed snapshot after the review removes the verdict.
    """

    with tempfile.TemporaryDirectory(prefix="stage-close-review-") as review_tmp:
        environment = close_review_environment(
            project_root,
            item_path,
            item_id,
            Path(review_tmp) / "changed-paths.json",
            timeout,
            review_commits,
        )
        review_material.append_check_output(
            Path(environment["STAGE_WORK_LOG_PATH"]), check_output
        )
        verdict_file = Path(environment["STAGE_REVIEW_VERDICT_FILE"])
        tool_calls_file = Path(review_tmp) / "tool-calls.jsonl"
        environment[review_containment.TOOL_CALLS_ENV] = str(tool_calls_file)
        before = review_containment.review_snapshot(project_root)
        item = item_from_fields(item_path, parse_frontmatter(item_path), GATE_FIELD_DEFAULTS)
        reviewer_venue = resolve_independent_reviewer_venue(
            load_review_config(project_root / ".stage"), item.venue
        )
        review_run = run_with_model_fallbacks(
            lambda run_env: run_check(
                command,
                review_timeout,
                project_root,
                env=run_env,
                timeout_source="--review-timeout",
            ),
            stage_root=project_root / ".stage",
            venue=reviewer_venue or "",
            role="reviewer",
            command=command,
            env=environment,
            log_path=Path(environment["STAGE_WORK_LOG_PATH"]),
            before_retry=lambda: verdict_file.unlink(missing_ok=True),
        )
        ok, block = review_run.ok, review_run.evidence
        try:
            after = review_containment.review_snapshot(project_root)
        except RuntimeError as exc:
            verdict_file.unlink(missing_ok=True)
            raise RuntimeError(f"cannot inspect the repository after review: {exc}") from exc
        left = review_containment.review_traces(before, after, tool_calls_file)
    for warning in left.warnings():
        print(f"{item_id}: WARNING {warning}", file=sys.stderr)
    if traces is not None:
        traces.append(left)
    # Both are reported together: a review can leave one file changed and restore another.
    write_errors = [
        reject_review_writes(project_root, before.paths, after.paths, verdict_file),
        review_containment.reject_restored_files(project_root, before, after, verdict_file),
    ]
    verdict_error = "\n".join(error for error in write_errors if error) or review_verdict_error(
        verdict_file
    )
    if not ok or verdict_error:
        detail = f"\n{verdict_error}" if verdict_error else ""
        return False, f"{block}{detail}"
    return True, ""


def ran_floor_rejection(
    verdict_path: Path, acceptance: tuple[str, ...], exempt: frozenset[str]
) -> str:
    """Why a passed review's approving verdict does not meet the `ran` floor, or ""."""

    verdict, error = load_review_verdict(verdict_path)
    if error or verdict is None:
        return ""
    return ran_floor.floor_error(verdict, acceptance, exempt)


def main() -> int:
    parser = argparse.ArgumentParser(description="Close a Stage work item by running its checks.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("item", help="Work item id, e.g. W-00000008.")
    parser.add_argument("--check", action="append", default=[], help="A verification command (repeatable). Runs in the platform shell.")
    parser.add_argument("--promotion", default=None, help=f"Set the promotion decision; must be one of {sorted(PROMOTION_FINAL)}.")
    parser.add_argument(
        "--allocate-retrospective",
        action="store_true",
        help="Reserve a retrospective file from the project template, print its id, and exit.",
    )
    parser.add_argument("--timeout", type=int, default=900, help="Per-check timeout in seconds.")
    parser.add_argument(
        "--review-timeout",
        type=int,
        default=DEFAULT_REVIEW_TIMEOUT,
        help=f"Review command timeout in seconds (default: {DEFAULT_REVIEW_TIMEOUT}).",
    )
    parser.add_argument("--review-stage", default="implementation", help="settings.json review stage whose command runs at close.")
    parser.add_argument(
        "--archive",
        action="store_true",
        help="After a successful close, archive this top-level item in the same command.",
    )
    parser.add_argument(
        "--review-commit",
        action="append",
        default=[],
        metavar="REV",
        help=(
            "A commit whose changed paths the review at close reads (repeatable). "
            "Default: the HEAD commit."
        ),
    )
    args = parser.parse_args()

    stage_root = Path(args.project_root).expanduser().resolve() / ".stage"
    schema_blocker = schema_migration_banner(stage_root)
    if schema_blocker:
        print(schema_blocker, file=sys.stderr)
        return 2
    if active_topology(stage_root) == ACTIVE_TOPOLOGY_V4:
        paths = v4_lifecycle_paths()
        current_root = paths.current_cards
        current_retro_root = paths.current_retrospectives
        archive_retro_root = paths.archive_retrospectives
    else:
        current_root = Path("present", "work", "items").as_posix()
        current_retro_root = Path("present", "work", "retrospectives").as_posix()
        archive_retro_root = Path(
            "past", "work", "archive", "retrospectives"
        ).as_posix()
    item_path = record_path(stage_root / current_root, args.item)
    if not item_path.exists():
        if active_topology(stage_root) == ACTIVE_TOPOLOGY_V4:
            print(f"{args.item}: no current item file at {item_path}", file=sys.stderr)
        else:
            print(f"{args.item}: no present item file at {item_path}", file=sys.stderr)
        return 2

    text = item_path.read_text(encoding="utf-8")
    work_item = item_from_fields(
        item_path,
        parse_frontmatter(item_path),
        GATE_FIELD_DEFAULTS,
        items_root=stage_root / current_root,
    )
    status = field(text, "status")

    if args.archive and work_item.parent:
        print(
            f"{args.item}: --archive applies to a top-level item; this one sits under "
            f"{work_item.parent} and is archived with it. Close it without --archive.",
            file=sys.stderr,
        )
        return 1

    if args.allocate_retrospective:
        if status not in OPEN_TO_CLOSE:
            print(
                f"{args.item}: status `{status}` is not active/review; "
                "refusing to allocate a retrospective",
                file=sys.stderr,
            )
            return 1
        template_path = stage_root / current_retro_root / "_template.md"
        if not template_path.is_file():
            print(
                f"{args.item}: retrospective template does not exist at {template_path}",
                file=sys.stderr,
            )
            return 1
        template = template_path.read_text(encoding="utf-8")

        def content_for(retro_id: str) -> str:
            return template.replace("R-00000000", retro_id).replace(
                "W-00000000", args.item
            )

        from driver_lifecycle import reserve_retrospective

        try:
            retro_id = reserve_retrospective(
                stage_root,
                args.item,
                content_for,
            )
        except (OSError, RuntimeError, ValueError) as exc:
            print(
                f"{args.item}: cannot allocate retrospective: {exc}",
                file=sys.stderr,
            )
            return 1
        print(retro_id)
        return 0

    index_error = decision_index_preflight_error(stage_root)
    if index_error:
        print(f"{args.item}: {index_error}; work item unchanged", file=sys.stderr)
        return 1

    # A re-run on a completed card refreshes the derived decision index only:
    # the work views are derived from card status (DE-00000091).
    if status == "completed":
        index_error = refresh_and_audit_decision_index(stage_root.parent)
        if index_error:
            print(f"{args.item}: {index_error}", file=sys.stderr)
            return 1
        print(f"{args.item}: already completed; decision index refreshed")
        if args.archive:
            return archive_after_close(stage_root, args.item)
        return 0
    if status not in OPEN_TO_CLOSE:
        print(f"{args.item}: status `{status}` is not active/review; refusing to close", file=sys.stderr)
        return 1

    blocking_children = non_terminal_children(
        args.item, load_all_work_items(stage_root)
    )
    if blocking_children:
        detail = ", ".join(
            f"{child.item_id} (`{child.status}`)" for child in blocking_children
        )
        print(
            f"{args.item}: non-terminal children block completion: {detail}",
            file=sys.stderr,
        )
        return 1

    try:
        dirty_paths = dirty_paths_in_scope(stage_root.parent, field(text, "scope"))
    except RuntimeError as exc:
        print(f"{args.item}: cannot verify worktree state; refusing to close: {exc}", file=sys.stderr)
        return 1
    if dirty_paths:
        print(
            f"{args.item}: uncommitted path(s) inside scope: {', '.join(dirty_paths)}; "
            f"required order: {ORDER_CONTRACT}",
            file=sys.stderr,
        )
        return 1

    # The reviewer judges a machine-only criterion from the card's `- Checked` line. A check
    # still in its file is one the card does not carry, so the review would not see it
    # (W-00000458).
    pending_checks = check_file_paths(stage_root, args.item)
    if pending_checks:
        names = ", ".join(
            path.relative_to(stage_root.parent).as_posix() for path in pending_checks
        )
        print(
            f"{args.item}: check file(s) not copied onto the card: {names}; copy each file's "
            "`- Checked` line to the card's `## Verification`, delete the file in the same "
            "commit, then close (`operations/cloud-execution.md`, \"Merge a card that waits "
            "for the user's machine\")",
            file=sys.stderr,
        )
        return 1

    if field(text, "retrospective") != "completed":
        print(f"{args.item}: retrospective is not completed — write it first (Completion principle)", file=sys.stderr)
        return 1
    ref = field(text, "retrospective_ref")
    if not ref or not record_path(stage_root / current_retro_root, ref).exists():
        print(f"{args.item}: retrospective_ref `{ref or 'empty'}` has no file", file=sys.stderr)
        return 1
    archive_retro = record_path(stage_root / archive_retro_root, ref)
    if archive_retro.exists():
        archived_work_item = field(archive_retro.read_text(encoding="utf-8"), "work_item")
        if archived_work_item and archived_work_item != args.item:
            print(
                f"{args.item}: retrospective id collision: {ref}.md already belongs to "
                f"{archived_work_item}; refusing to close",
                file=sys.stderr,
            )
            return 1

    # Finished work must not rest on undecided decisions (DE-00000005); the
    # audit reports the same state as DECISION002.
    decision_refs = split_scope(parse_frontmatter(item_path).get("decision_refs") or "")
    for decision_ref in decision_refs:
        if decision_status(stage_root, decision_ref) == "open":
            print(
                f"{args.item}: linked decision {decision_ref} is still open — close it "
                "(decided/promoted) before completing the work",
                file=sys.stderr,
            )
            return 1

    promotion = args.promotion if args.promotion is not None else field(text, "promotion")
    if promotion not in PROMOTION_FINAL:
        print(f"{args.item}: promotion `{promotion}` is not final {sorted(PROMOTION_FINAL)} — pass --promotion", file=sys.stderr)
        return 1
    promotion_errors = audit_stage.completed_promotion_errors(
        promotion, work_item.promotes, stage_root.parent
    )
    if promotion_errors:
        print(
            f"{args.item}: promotion `{promotion}` would fail the audit (WORK027): "
            + " ".join(promotion_errors)
            + " Close with `deferred` until the promotion is written. To write it, set "
            "`promotion: approved` with the `promotes:` paths, create each intent with "
            "`stage/scripts/promote_intent.py` (the promotion gate admits an intent only while "
            "the card says `approved` or `promoted`), write the paths, then record `promoted`; "
            "work item unchanged",
            file=sys.stderr,
        )
        return 1
    if promotion == "not_applicable":
        promotion_decisions = decisions_requiring_promotion_choice(
            stage_root, decision_refs
        )
        if promotion_decisions:
            print(
                f"{args.item}: linked decision(s) {', '.join(promotion_decisions)} are not "
                "one-time venue exceptions; promotion `not_applicable` would skip their "
                "promotion decision — pass --promotion with the actual final choice",
                file=sys.stderr,
            )
            return 1

    # A `--check` that repeats one of the card's stored checks runs and is recorded once
    # (W-00000406); `dict.fromkeys` keeps the first occurrence and the order.
    checks = list(dict.fromkeys([*work_item.acceptance, *args.check]))
    if not checks:
        print(
            f"{args.item}: no --check or acceptance given; closing must run the "
            "verification checks (no silent pass)",
            file=sys.stderr,
        )
        return 1

    fills_sections = sections_on_demand(stage_root, parse_frontmatter(item_path))
    if "## Verification\n" not in text and not fills_sections:
        print(f"{args.item}: no '## Verification' section to record evidence into; refusing", file=sys.stderr)
        return 1

    # Heal drift from earlier lifecycle moves before a declared audit check runs.
    # Closing changes the owner status again, so the same refresh and audit run
    # once more after the item and work indexes have reached their final state.
    index_error = refresh_and_audit_decision_index(stage_root.parent)
    if index_error:
        print(f"{args.item}: {index_error}; close did not proceed", file=sys.stderr)
        return 1

    project_root = stage_root.parent
    review_expected = work_item.autonomous or (field(text, "review") or "not_required") == "pending"
    if args.review_commit:
        if not review_expected:
            print(
                f"{args.item}: --review-commit names what a review reads, and this card runs no "
                "review at close (it is not autonomous and its `review` is not `pending`); "
                "work item unchanged",
                file=sys.stderr,
            )
            return 1
        try:
            # Fail before the checks run, not after them, when a revision does not resolve.
            review_material.committed_paths(project_root, args.review_commit, args.timeout)
        except RuntimeError as exc:
            print(f"{args.item}: {exc}; work item unchanged", file=sys.stderr)
            return 1
    ran_floor_exempt: frozenset[str] = frozenset()
    if review_expected:
        exempt, exempt_error = ran_floor.exempt_checks(load_review_config(stage_root))
        if exempt is None:
            print(
                f"{args.item}: review config unusable (fix .stage/settings.json): "
                f"{exempt_error}; work item unchanged",
                file=sys.stderr,
            )
            return 1
        ran_floor_exempt = exempt
    check_results: list[tuple[str, str]] = []
    for command in checks:
        ok, block, raw = run_check(
            command, args.timeout, project_root, timeout_source="--timeout"
        )
        if not ok:
            print(f"{args.item}: check failed, nothing changed:\n{block}", file=sys.stderr)
            return 1
        check_results.append((command, raw))
        if re.search(r"Ran 0 tests", block):
            print(f"{args.item}: WARNING a check reported 'Ran 0 tests' — it may verify nothing", file=sys.stderr)

    # Autonomous work always requires an opposite-venue reviewer. Non-autonomous
    # review remains field-driven: only an item that DECLARES `review: pending`
    # runs the legacy per-stage command. Both paths require a zero command exit
    # and an approving reviewer-owned JSON verdict.
    review_passed = False
    reviewer = ""
    review_traces: list[review_containment.ReviewTraces] = []
    check_output = review_material.check_output_section(
        check_results, date.today().isoformat()
    )
    if work_item.autonomous:
        review_command, review_error = resolve_independent_review_command(
            load_review_config(stage_root), work_item.venue
        )
        if review_error:
            print(
                f"{args.item}: independent review config unusable; autonomous item "
                f"cannot close (fix .stage/settings.json):\n{review_error}",
                file=sys.stderr,
            )
            return 1
        if not review_command:
            print(
                f"{args.item}: autonomous item cannot close without an opposite-venue "
                "reviewer command in review.reviewers",
                file=sys.stderr,
            )
            return 1
        try:
            passed, detail = run_close_review(
                project_root,
                item_path,
                work_item.item_id,
                review_command,
                args.timeout,
                args.review_timeout,
                review_commits=args.review_commit,
                check_output=check_output,
                traces=review_traces,
            )
        except RuntimeError as exc:
            print(
                f"{args.item}: independent review could not run: {exc}; work item unchanged",
                file=sys.stderr,
            )
            return 1
        reviewer = (
            resolve_independent_reviewer_venue(load_review_config(stage_root), work_item.venue)
            or reviewer_label(review_command)
        )
        if not passed:
            recorded = record_rejected_review(
                item_path,
                review_verdict_path(stage_root, work_item.item_id),
                reviewer,
                traces_record_line(review_traces),
            )
            print(
                f"{args.item}: independent review did not pass; "
                f"{review_failure_note(recorded)}:\n{detail}",
                file=sys.stderr,
            )
            return 1
        review_passed = True
    elif (field(text, "review") or "not_required") == "pending":
        review_command, review_error = resolve_review_command(load_review_config(stage_root), args.review_stage)
        if review_error:
            print(f"{args.item}: review config unusable (fix .stage/settings.json):\n{review_error}", file=sys.stderr)
            return 1
        if not review_command:
            print(f"{args.item}: review is pending but stage `{args.review_stage}` configures no review command in settings.json", file=sys.stderr)
            return 1
        try:
            passed, detail = run_close_review(
                project_root,
                item_path,
                work_item.item_id,
                review_command,
                args.timeout,
                args.review_timeout,
                review_commits=args.review_commit,
                check_output=check_output,
                traces=review_traces,
            )
        except RuntimeError as exc:
            print(
                f"{args.item}: review could not run: {exc}; work item unchanged",
                file=sys.stderr,
            )
            return 1
        reviewer = reviewer_label(review_command)
        if not passed:
            recorded = record_rejected_review(
                item_path,
                review_verdict_path(stage_root, work_item.item_id),
                reviewer,
                traces_record_line(review_traces),
            )
            print(
                f"{args.item}: review did not pass; {review_failure_note(recorded)}:\n{detail}",
                file=sys.stderr,
            )
            return 1
        review_passed = True

    if review_passed:
        floor_error = ran_floor_rejection(
            review_verdict_path(stage_root, work_item.item_id),
            work_item.acceptance,
            ran_floor_exempt,
        )
        if floor_error:
            recorded = record_rejected_review(
                item_path,
                review_verdict_path(stage_root, work_item.item_id),
                reviewer,
                traces_record_line(review_traces),
                floor_failed=True,
            )
            print(
                f"{args.item}: review did not pass; {review_failure_note(recorded)}:\n"
                f"{floor_error}",
                file=sys.stderr,
            )
            return 1

    close_date = date.today().isoformat()
    evidence = check_record_line(checks, close_date)
    if review_passed:
        try:
            review_line = review_record_line(
                review_verdict_path(stage_root, work_item.item_id), reviewer, close_date
            )
        except RuntimeError as exc:
            print(
                f"{args.item}: cannot record review criteria: {exc}; work item unchanged",
                file=sys.stderr,
            )
            return 1
        evidence += f"\n{review_line}"
        traces_line = traces_record_line(review_traces)
        if traces_line:
            evidence += f"\n{traces_line}"
    log_path = work_log_path(stage_root, work_item.item_id)
    try:
        log_text = read_work_log(log_path) if log_path.is_file() else ""
    except RuntimeError as exc:
        print(f"{args.item}: {exc}; work item unchanged", file=sys.stderr)
        return 1
    report_lines = latest_executor_report_lines(log_text)
    # The work log is not committed; its counts reach the committed card here (W-00000405).
    evidence += "\n" + work_load.load_record_lines(
        work_load.count_load(log_text, text), close_date
    )
    if report_lines and "## Progress\n" not in text and not fills_sections:
        print(
            f"{args.item}: no '## Progress' section to record the executor report into; "
            "work item unchanged",
            file=sys.stderr,
        )
        return 1
    try:
        updated = append_to_section(with_section(text, "Verification"), "Verification", evidence)
        if report_lines:
            updated = append_to_section(
                with_section(updated, "Progress"),
                "Progress",
                f"### Executor report at close — {close_date}\n\n```\n"
                + "\n".join(report_lines)
                + "\n```",
            )
        updated = set_field(updated, "verification", "passed")
        updated = set_field(updated, "promotion", promotion)
        if review_passed:
            updated = set_field(updated, "review", "passed")
        updated = set_field(updated, "status", "completed")
    except ValueError as exc:
        print(
            f"{args.item}: cannot close; {exc}; work item unchanged",
            file=sys.stderr,
        )
        return 1
    item_path.write_text(updated, encoding="utf-8")

    index_error = refresh_and_audit_decision_index(stage_root.parent)
    if index_error:
        print(f"{args.item}: {index_error}", file=sys.stderr)
        return 1
    print(f"{args.item}: closed (verification passed on {len(checks)} check(s), status completed)")
    if args.archive:
        return archive_after_close(stage_root, args.item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
