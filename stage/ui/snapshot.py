"""Read-only Stage workspace snapshot, audit runner, and safe record reader for Stage UI."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence
from urllib.parse import unquote, urlparse
from urllib.request import url2pathname


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
HOOK_ROOT = PLUGIN_ROOT / "hooks"
if str(HOOK_ROOT) not in sys.path:
    sys.path.insert(0, str(HOOK_ROOT))

import stage_roadmap  # noqa: E402
import stage_topology  # noqa: E402
import stage_work  # noqa: E402
from stage_paths import ACTIVE_TOPOLOGY_V4, active_topology  # noqa: E402
from stage_record_paths import work_record_scale  # noqa: E402


ID_NUM_RE = re.compile(r"(\d+)$")
HEADING_TITLE_RE = re.compile(r"^#\s+(?:[A-Z]{1,3}-\d+\s+)?(.+?)\s*$", re.MULTILINE)
RULE_BULLET_RE = re.compile(
    r"^\s*[-*+]\s+\*\*(.+?)\*\*\s*(?:\(([^)]*)\))?\s*(?:—|--|-)\s*proposed:\s*(\S+)",
    re.MULTILINE,
)
SUMMARY_RE = re.compile(r"Summary:\s*errors=(\d+),\s*warnings=(\d+)")
SKILL_BODY_LIMIT_BYTES = 24000
MAX_ARCHIVE_ITEMS = 50
MAX_RECORD_CHARS = 200000


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _parse_section(text: str, heading: str) -> str:
    match = re.search(
        rf"^##[ \t]+{re.escape(heading)}[ \t]*$(.*?)(?=^##[ \t]+|\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    if match is None:
        return ""
    return match.group(1).strip()


def _parse_paragraph(section_text: str) -> str:
    lines = [line.strip() for line in section_text.splitlines() if line.strip()]
    return " ".join(lines)


def _parse_bullets(section_text: str) -> list[str]:
    bullets: list[str] = []
    for raw in section_text.splitlines():
        line = raw.strip()
        if re.match(r"^[-*+]\s+", line):
            bullets.append(re.sub(r"^[-*+]\s+", "", line).strip())
    return bullets


def _parse_markdown_table(section_text: str) -> list[dict[str, str]]:
    rows: list[list[str]] = []
    for raw in section_text.splitlines():
        line = raw.strip()
        if not (line.startswith("|") and line.endswith("|")):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        rows.append(cells)
    if len(rows) < 2:
        return []
    parsed: list[dict[str, str]] = []
    for cells in rows[1:]:
        label = cells[0] if len(cells) > 0 else ""
        detail = cells[1] if len(cells) > 1 else ""
        if label or detail:
            key_match = re.match(r"^([A-Za-z0-9]+)\b", label)
            parsed.append(
                {
                    "key": key_match.group(1) if key_match else label,
                    "label": label,
                    "detail": detail,
                }
            )
    return parsed


def _numeric_id(record_id: str) -> int:
    match = ID_NUM_RE.search(record_id or "")
    return int(match.group(1)) if match else 0


def _title_from_text(text: str, record_id: str, fallback: str) -> str:
    match = re.search(
        rf"^#\s+{re.escape(record_id)}(?:\s+(.*?))?\s*$", text, re.MULTILINE
    )
    if match and match.group(1):
        return match.group(1).strip()
    generic = HEADING_TITLE_RE.search(text)
    if generic:
        return generic.group(1).strip()
    return fallback


def _uri_to_path(raw: str) -> Path | None:
    text = (raw or "").strip()
    if not text:
        return None
    if text.startswith("file://"):
        parsed = urlparse(text)
        local = url2pathname(unquote(parsed.path))
        return Path(local) if local else None
    return Path(text)


def _walk_up_for_stage(start: Path) -> Path | None:
    try:
        current = start.resolve()
    except OSError:
        return None
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / ".stage").is_dir():
            return candidate
    return None


def find_project_root(
    explicit: str | None = None,
    candidate_roots: Sequence[str] = (),
) -> Path | None:
    """Resolve the workspace root containing `.stage/` cleanly and safely."""

    if explicit and explicit.strip():
        path = _uri_to_path(explicit)
        if path is not None:
            found = _walk_up_for_stage(path)
            if found is not None:
                return found
            if path.is_dir():
                return path.resolve()

    env_root = os.environ.get("STAGE_PROJECT_ROOT", "").strip()
    if env_root:
        env_path = _uri_to_path(env_root)
        if env_path is not None:
            found = _walk_up_for_stage(env_path)
            if found is not None:
                return found

    for raw_root in candidate_roots:
        root_path = _uri_to_path(raw_root)
        if root_path is not None:
            found = _walk_up_for_stage(root_path)
            if found is not None:
                return found

    found_cwd = _walk_up_for_stage(Path.cwd())
    if found_cwd is not None:
        return found_cwd
    try:
        return Path.cwd().resolve()
    except OSError:
        return None


def _rel_posix(path: Path, project_root: Path) -> str:
    try:
        return path.resolve().relative_to(project_root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _safe_file_uri(path: Path) -> str:
    try:
        return path.resolve().as_uri()
    except ValueError:
        return ""


def _read_questions(stage_root: Path, project_root: Path) -> list[dict[str, Any]]:
    questions_dir = stage_root / "state" / "questions"
    if not questions_dir.is_dir():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(questions_dir.glob("Q-*.md"), reverse=True):
        fields = stage_work.parse_frontmatter(path)
        text = _read_text(path)
        qid = str(fields.get("id") or path.stem).strip()
        title = str(fields.get("title") or "").strip() or _title_from_text(text, qid, qid)
        work_items = list(stage_work.split_scope(str(fields.get("work_items") or "")))
        status_text = _parse_paragraph(_parse_section(text, "Status"))
        owner = _parse_paragraph(_parse_section(text, "Answer owner"))
        summary = _parse_paragraph(_parse_section(text, "Question"))
        options = _parse_markdown_table(_parse_section(text, "Decision needed"))
        is_closed = status_text.lower().startswith(("closed", "닫힘", "해결"))
        records.append(
            {
                "id": qid,
                "title": title,
                "status": status_text or "열림",
                "isOpen": not is_closed,
                "owner": owner,
                "workItems": work_items,
                "summary": summary,
                "options": options,
                "path": _rel_posix(path, project_root),
                "fileUri": _safe_file_uri(path),
            }
        )
    return records


def _read_observations(stage_root: Path, project_root: Path) -> list[dict[str, Any]]:
    obs_dir = stage_root / "state" / "observations"
    if not obs_dir.is_dir():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(obs_dir.glob("O-*.md"), key=lambda p: _numeric_id(p.stem), reverse=True):
        fields = stage_work.parse_frontmatter(path)
        text = _read_text(path)
        oid = str(fields.get("id") or path.stem).strip()
        title = str(fields.get("title") or "").strip() or _title_from_text(text, oid, oid)
        records.append(
            {
                "id": oid,
                "opened": str(fields.get("opened") or "").strip(),
                "title": title,
                "workItems": list(stage_work.split_scope(str(fields.get("work_items") or ""))),
                "summary": _parse_paragraph(_parse_section(text, "Observation")),
                "path": _rel_posix(path, project_root),
                "fileUri": _safe_file_uri(path),
            }
        )
    return records


def _read_rule_candidates(stage_root: Path, project_root: Path) -> dict[str, Any]:
    path = stage_root / "state" / "rule-candidates.md"
    if not path.is_file():
        return {"through": "", "items": [], "path": "", "fileUri": ""}
    fields = stage_work.parse_frontmatter(path)
    text = _read_text(path)
    items: list[dict[str, str]] = []
    for match in RULE_BULLET_RE.finditer(text):
        meta = (match.group(2) or "").strip()
        tag = (match.group(3) or "hold").strip().lower()
        if "user declined" in meta.lower():
            tag = "declined"
        items.append(
            {
                "text": match.group(1).strip(),
                "meta": meta,
                "tag": tag,
            }
        )
    return {
        "through": str(fields.get("through") or "").strip(),
        "items": items,
        "path": _rel_posix(path, project_root),
        "fileUri": _safe_file_uri(path),
    }


def _read_decisions(stage_root: Path, project_root: Path) -> tuple[list[dict[str, Any]], set[str]]:
    decisions: list[dict[str, Any]] = []
    open_pending_ids: set[str] = set()

    pending_dir = stage_root / "decisions" / "pending"
    if pending_dir.is_dir():
        for path in sorted(pending_dir.glob("DE-*.md"), key=lambda p: _numeric_id(p.stem), reverse=True):
            fields = stage_work.parse_frontmatter(path)
            text = _read_text(path)
            did = str(fields.get("id") or path.stem).strip()
            status = str(fields.get("status") or "open").strip().lower()
            if status == "open":
                open_pending_ids.add(did)
            decisions.append(
                {
                    "id": did,
                    "title": str(fields.get("title") or "").strip() or _title_from_text(text, did, did),
                    "status": status,
                    "owner": str(fields.get("owner") or "").strip() or "-",
                    "path": _rel_posix(path, project_root),
                    "fileUri": _safe_file_uri(path),
                }
            )

    index_path = stage_root / "official" / "decisions" / "index.md"
    if index_path.is_file():
        rows = stage_work.parse_index_rows(index_path)
        for cells in reversed(rows[-20:]):
            did = cells[0].strip()
            title = cells[1].strip() if len(cells) > 1 else did
            status = cells[2].strip() if len(cells) > 2 else "promoted"
            owner = cells[3].strip() if len(cells) > 3 else ""
            rec_path = stage_root / "official" / "decisions" / "records" / f"{did}.md"
            decisions.append(
                {
                    "id": did,
                    "title": title,
                    "status": status,
                    "owner": owner,
                    "path": _rel_posix(rec_path, project_root) if rec_path.is_file() else _rel_posix(index_path, project_root),
                    "fileUri": _safe_file_uri(rec_path if rec_path.is_file() else index_path),
                }
            )
    return decisions, open_pending_ids


def _resolve_scale(items_root: Path, path: Path) -> str:
    try:
        return work_record_scale(items_root, path)
    except ValueError:
        if path.name == "_epic.md":
            return "epic"
        if path.name == "_story.md":
            return "story"
        return "story"


def _serialize_work_item(
    item: stage_work.WorkItem,
    *,
    zone: str,
    items_root: Path,
    project_root: Path,
    open_question_map: dict[str, dict[str, Any]],
    open_pending_decisions: set[str],
) -> dict[str, Any]:
    fields = stage_work.parse_frontmatter(item.path)
    text = _read_text(item.path)
    milestone = str(fields.get("milestone") or "").strip()
    environment = str(fields.get("environment") or "").strip() or "local"
    maintenance = stage_work.parse_bool_field(fields.get("maintenance"))
    decision_refs = list(stage_work.split_scope(str(fields.get("decision_refs") or "")))
    purpose = _parse_paragraph(_parse_section(text, "Purpose"))
    source = _parse_paragraph(_parse_section(text, "Source"))
    deps_section = _parse_section(text, "Dependencies")
    dependencies = _parse_bullets(deps_section)
    if not dependencies and deps_section:
        raw_deps = _parse_paragraph(deps_section)
        if raw_deps and raw_deps.lower() not in {"none", "없음", "-"}:
            dependencies = [raw_deps]

    waiting_kind = ""
    waiting_ref = ""
    waiting_reason = ""
    if item.status == "blocked":
        waiting_kind = "blocked"
        pending_ref = next((d for d in decision_refs if d in open_pending_decisions), "")
        waiting_ref = pending_ref or "DE-open"
        waiting_reason = f"에스컬레이션 정지 상태 ({waiting_ref})"
    elif item.item_id in open_question_map and item.status in stage_work.WORK_OPEN_STATUSES:
        q = open_question_map[item.item_id]
        waiting_kind = "question"
        waiting_ref = q["id"]
        waiting_reason = f"{q['id']}: {q['title']}"
    else:
        pending_ref = next((d for d in decision_refs if d in open_pending_decisions), "")
        if pending_ref and item.status in stage_work.WORK_OPEN_STATUSES:
            waiting_kind = "decision"
            waiting_ref = pending_ref
            waiting_reason = f"미결정 레코드 {pending_ref} 응답 대기"

    return {
        "id": item.item_id,
        "parent": item.parent or None,
        "scale": _resolve_scale(items_root, item.path),
        "zone": zone,
        "milestone": milestone,
        "title": item.title,
        "kind": item.kind or "development",
        "venue": item.venue or "claude",
        "environment": environment,
        "maintenance": maintenance,
        "status": item.status,
        "verification": item.verification,
        "retrospective": item.retrospective,
        "retrospectiveRef": item.retrospective_ref,
        "promotion": item.promotion,
        "review": item.review,
        "scope": list(item.scope),
        "decisionRefs": decision_refs,
        "purpose": purpose,
        "source": source,
        "dependencies": dependencies,
        "waitingKind": waiting_kind,
        "waitingRef": waiting_ref,
        "waitingReason": waiting_reason,
        "path": _rel_posix(item.path, project_root),
        "fileUri": _safe_file_uri(item.path),
    }


def _count_archive_milestones(archive_items: list[stage_work.WorkItem]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in archive_items:
        fields = stage_work.parse_frontmatter(item.path)
        mid = str(fields.get("milestone") or "").strip()
        if mid:
            counts[mid] = counts.get(mid, 0) + 1
    return counts


def _read_roadmap(
    stage_root: Path,
    project_root: Path,
    archive_milestone_counts: dict[str, int],
) -> dict[str, Any]:
    themes: list[dict[str, Any]] = []
    for rec in stage_roadmap.roadmap_records(stage_root, "themes"):
        state = stage_roadmap.roadmap_record_state(stage_root, rec.path)
        text = _read_text(rec.path)
        themes.append(
            {
                "id": rec.record_id,
                "title": rec.title or rec.record_id,
                "status": state.status,
                "intent": _parse_paragraph(_parse_section(text, "Intent")),
                "decisionRefs": list(rec.decision_refs),
                "path": _rel_posix(rec.path, project_root),
                "fileUri": _safe_file_uri(rec.path),
            }
        )

    milestones: list[dict[str, Any]] = []
    for rec in stage_roadmap.roadmap_records(stage_root, "milestones"):
        state = stage_roadmap.roadmap_record_state(stage_root, rec.path)
        text = _read_text(rec.path)
        criteria = _parse_bullets(_parse_section(text, "Completion criteria"))
        milestones.append(
            {
                "id": rec.record_id,
                "theme": rec.theme,
                "title": rec.title or rec.record_id,
                "status": state.status,
                "effectiveHead": state.effective_head or "",
                "period": rec.period,
                "purpose": _parse_paragraph(_parse_section(text, "Purpose")),
                "criteria": criteria,
                "decisionRefs": list(rec.decision_refs),
                "archivedCount": archive_milestone_counts.get(rec.record_id, 0),
                "path": _rel_posix(rec.path, project_root),
                "fileUri": _safe_file_uri(rec.path),
            }
        )

    return {"themes": themes, "milestones": milestones}


def _host_inventory() -> dict[str, Any]:
    manifests = {
        "antigravity": PLUGIN_ROOT / ".antigravity-plugin" / "plugin.json",
        "claude": PLUGIN_ROOT / ".claude-plugin" / "plugin.json",
        "codex": PLUGIN_ROOT / ".codex-plugin" / "plugin.json",
    }
    versions: dict[str, str] = {}
    for host, path in manifests.items():
        if path.is_file():
            try:
                data = json.loads(_read_text(path))
                versions[host] = str(data.get("version") or "")
            except json.JSONDecodeError:
                versions[host] = ""

    skills_dir = PLUGIN_ROOT / "skills"
    skill_count = 0
    oversized_skills: list[str] = []
    max_body_bytes = 0
    if skills_dir.is_dir():
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            skill_count += 1
            text = _read_text(skill_md)
            body = text.split("\n---\n", 1)[1] if text.startswith("---\n") and "\n---\n" in text else text
            body_bytes = len(body.encode("utf-8"))
            if body_bytes > max_body_bytes:
                max_body_bytes = body_bytes
            if body_bytes > SKILL_BODY_LIMIT_BYTES:
                oversized_skills.append(skill_md.parent.name)

    return {
        "version": versions.get("antigravity") or versions.get("claude") or "",
        "versions": versions,
        "skillCount": skill_count,
        "maxSkillBodyBytes": max_body_bytes,
        "oversizedSkills": oversized_skills,
        "hasMcpConfig": (PLUGIN_ROOT / "mcp_config.json").is_file(),
        "hasRootHooksJson": (PLUGIN_ROOT / "hooks.json").is_file(),
    }


def build_snapshot(project_root: Path) -> dict[str, Any]:
    """Build the complete JSON-serializable Stage UI snapshot for ``project_root``."""

    resolved_root = project_root.resolve()
    stage_root = resolved_root / ".stage"
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    hosts = _host_inventory()

    if not stage_root.is_dir():
        return {
            "projectRoot": resolved_root.as_posix(),
            "projectName": resolved_root.name or resolved_root.as_posix(),
            "projectFileUri": _safe_file_uri(resolved_root),
            "generatedAt": generated_at,
            "hasStage": False,
            "roadmap": {"themes": [], "milestones": []},
            "work": {"current": [], "planned": [], "archive": [], "archiveTotal": 0},
            "drawers": {
                "questions": [],
                "observations": [],
                "ruleCandidates": {"through": "", "items": [], "path": "", "fileUri": ""},
                "decisions": [],
            },
            "hosts": hosts,
        }

    questions = _read_questions(stage_root, resolved_root)
    open_question_map: dict[str, dict[str, Any]] = {}
    for question in questions:
        if not question["isOpen"]:
            continue
        for wid in question["workItems"]:
            open_question_map.setdefault(wid, question)

    decisions, open_pending_decisions = _read_decisions(stage_root, resolved_root)
    observations = _read_observations(stage_root, resolved_root)
    rule_candidates = _read_rule_candidates(stage_root, resolved_root)

    is_v4 = active_topology(stage_root) == ACTIVE_TOPOLOGY_V4
    current_root = (
        stage_root / stage_topology.card_location_for_status("active")
        if is_v4
        else stage_root / "present" / "work" / "items"
    )
    planned_root = (
        stage_root / stage_topology.get_zone("work", "planned").canonical_path
        if is_v4
        else stage_root / "future" / "backlog" / "items"
    )
    archive_root = (
        stage_root / stage_topology.card_location_for_status("archived")
        if is_v4
        else stage_root / "past" / "work" / "archive" / "items"
    )

    current_raw = stage_work.load_work_items(stage_root)
    planned_raw = stage_work.load_planned_work_items(stage_root)
    archive_raw = stage_work.load_archive_work_items(stage_root)
    archive_milestone_counts = _count_archive_milestones(archive_raw)

    archive_sorted = sorted(
        archive_raw,
        key=lambda item: (_numeric_id(item.item_id), item.path.as_posix()),
        reverse=True,
    )[:MAX_ARCHIVE_ITEMS]

    current_items = [
        _serialize_work_item(
            item,
            zone="current",
            items_root=current_root,
            project_root=resolved_root,
            open_question_map=open_question_map,
            open_pending_decisions=open_pending_decisions,
        )
        for item in current_raw
    ]
    planned_items = [
        _serialize_work_item(
            item,
            zone="planned",
            items_root=planned_root,
            project_root=resolved_root,
            open_question_map=open_question_map,
            open_pending_decisions=open_pending_decisions,
        )
        for item in planned_raw
    ]
    archive_items = [
        _serialize_work_item(
            item,
            zone="archive",
            items_root=archive_root,
            project_root=resolved_root,
            open_question_map={},
            open_pending_decisions=set(),
        )
        for item in archive_sorted
    ]

    roadmap = _read_roadmap(stage_root, resolved_root, archive_milestone_counts)

    return {
        "projectRoot": resolved_root.as_posix(),
        "projectName": resolved_root.name or resolved_root.as_posix(),
        "projectFileUri": _safe_file_uri(resolved_root),
        "generatedAt": generated_at,
        "hasStage": True,
        "roadmap": roadmap,
        "work": {
            "current": current_items,
            "planned": planned_items,
            "archive": archive_items,
            "archiveTotal": len(archive_raw),
        },
        "drawers": {
            "questions": questions,
            "observations": observations,
            "ruleCandidates": rule_candidates,
            "decisions": decisions,
        },
        "hosts": hosts,
    }


def run_audit(project_root: Path) -> dict[str, Any]:
    """Run `audit_stage.py --project-root <project_root>` and return structured results."""

    resolved_root = project_root.resolve()
    audit_script = PLUGIN_ROOT / "scripts" / "audit_stage.py"
    if not (resolved_root / ".stage").is_dir():
        return {
            "projectRoot": resolved_root.as_posix(),
            "exitCode": 1,
            "errors": 1,
            "warnings": 0,
            "findings": ["No .stage directory found at selected project root."],
            "rawOutput": "",
        }
    proc = subprocess.run(
        [sys.executable, str(audit_script), "--project-root", str(resolved_root)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    combined = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    lines = [line.strip() for line in combined.splitlines() if line.strip()]
    match = SUMMARY_RE.search(combined)
    errors = int(match.group(1)) if match else (0 if proc.returncode == 0 else 1)
    warnings = int(match.group(2)) if match else 0
    findings = [
        line for line in lines if line.startswith(("ERROR ", "WARNING "))
    ][:60]
    return {
        "projectRoot": resolved_root.as_posix(),
        "exitCode": proc.returncode,
        "errors": errors,
        "warnings": warnings,
        "findings": findings,
        "rawOutput": combined.strip(),
    }


def read_stage_record(project_root: Path, rel_path: str) -> dict[str, Any]:
    """Safely read one Markdown/JSON file inside `<project_root>/.stage/`."""

    if not rel_path or not rel_path.strip():
        raise ValueError("path is required")
    resolved_root = project_root.resolve()
    stage_root = (resolved_root / ".stage").resolve()
    if not stage_root.is_dir():
        raise ValueError("project root has no .stage directory")
    candidate = _uri_to_path(rel_path)
    target = (candidate if candidate and candidate.is_absolute() else resolved_root / rel_path).resolve()
    try:
        target.relative_to(stage_root)
    except ValueError as exc:
        raise ValueError("path must stay inside .stage/") from exc
    if not target.is_file():
        raise FileNotFoundError(f"record not found: {rel_path}")
    text = target.read_text(encoding="utf-8", errors="replace")
    truncated = len(text) > MAX_RECORD_CHARS
    return {
        "path": target.relative_to(resolved_root).as_posix(),
        "fileUri": target.as_uri(),
        "content": text[:MAX_RECORD_CHARS],
        "truncated": truncated,
    }
