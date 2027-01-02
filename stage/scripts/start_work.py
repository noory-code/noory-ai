#!/usr/bin/env python3
"""Start a planned work card: move it from work/planned to work/current.

The card keeps its identity (DE-00000007); starting is a physical move plus the
work-field upgrade. This script enforces at the move what registration enforces
for direct present items: venue derivation from `venue_routing`, refusal of
split-marked kinds and policy-contradicting venues without a validated
exception decision (DE-00000005), and the mandatory `scope` declaration the
registration gate matches writes against.

Usage:
    start_work.py --project-root . W-00000001 --scope "src, docs" \
        [--venue claude] [--decision DE-00000001]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks"))
from stage_record_paths import (  # noqa: E402
    record_path,
    record_paths,
    top_level_item_path,
    work_record_scale,
)
from stage_paths import (  # noqa: E402
    load_environment_venues,
    load_venue_routing,
    schema_migration_banner,
)
from stage_card_context import markdown_section  # noqa: E402
from stage_purposes import SERVES_FIELD, load_purposes  # noqa: E402
from stage_work import (  # noqa: E402
    VENUE_SPLIT_TOKEN,
    WORK_PLANNED_STATUSES,
    format_yaml_string_list,
    join_scope_args,
    parse_bool_field,
    parse_frontmatter,
    parse_string_list,
    cloud_environment_error,
    decision_backlink_error,
    environment_venue_error,
    resolve_decision_record,
    split_scope,
    venue_exception_error,
)
from stage_model_tiers import TierConfig, load_tier_config  # noqa: E402
from started_cards import lifecycle_roots, ref_paths, unmerged_refs  # noqa: E402

# Work fields a present card must carry, in template order, with start values.
WORK_FIELD_DEFAULTS = (
    ("status", "active"),
    ("verification", "pending"),
    ("retrospective", "pending"),
    ("retrospective_ref", ""),
    ("promotion", "pending"),
    ("review", "not_required"),
    ("autonomous", "false"),
    ("scope", ""),
    ("promotes", ""),
    ("decision_refs", ""),
)
FRONTMATTER_ORDER = (
    "id",
    "title",
    "kind",
    "venue",
    "autonomous",
    "acceptance",
    "status",
    "verification",
    "retrospective",
    "retrospective_ref",
    "promotion",
    "review",
    "scope",
    "promotes",
    "decision_refs",
)
# The retrospective file owns the retrospective and the promotion decision; a card
# carries no copy of them.
# `## Sessions` names the sessions that worked on the card, so their transcripts can be read
# again (DE-00000100; `operations/cloud-execution.md`, "Sessions on the card").
RECORD_SECTIONS = (
    "## Related truth",
    "## Sessions",
    "## Progress",
    "## Verification",
)
# A maintenance card restores what broke, so it has no upstream truth to relate.
MAINTENANCE_OMITTED_RECORD_SECTIONS = ("## Related truth",)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Move a planned card to present and start work.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("item", help="Planned card id (W-*) in work/planned.")
    parser.add_argument(
        "--scope",
        action="append",
        required=True,
        help=(
            "Paths this work may modify; repeat it or separate paths with commas. "
            "The registration gate matches writes against these."
        ),
    )
    parser.add_argument("--venue", default="", help="Override the venue derived from venue_routing.")
    parser.add_argument(
        "--decision",
        default="",
        help="Decision record id authorizing a venue-policy exception "
        "(decided/promoted with `authorizes: venue_exception`).",
    )
    parser.add_argument(
        "--environment",
        default="",
        help="Execution environment declared in settings.json environment_venues (e.g. cloud).",
    )
    parser.add_argument(
        "--review",
        action="store_true",
        help="Require a review (review: pending) before this item can complete.",
    )
    parser.add_argument(
        "--autonomous",
        action="store_true",
        help="Mark the work item eligible for autonomous execution.",
    )
    parser.add_argument(
        "--acceptance",
        action="append",
        default=[],
        help="Stored verification command to add (repeatable).",
    )
    args = parser.parse_args()
    args.scope = join_scope_args(args.scope)
    return args


def body_after_frontmatter(text: str) -> str:
    if not text.startswith("---\n"):
        return text
    end = text.find("\n---", 4)
    if end == -1:
        return text
    return text[end + 4 :].lstrip("\n")


def build_frontmatter(fields: dict[str, Any]) -> str:
    lines = ["---"]
    order = list(FRONTMATTER_ORDER)
    if (fields.get("parent") or "").strip():
        order.insert(order.index("venue") + 1, "parent")
    if "milestone" in fields:
        anchor = "parent" if "parent" in order else "venue"
        order.insert(order.index(anchor) + 1, "milestone")
    if (fields.get(SERVES_FIELD) or "").strip():
        order.insert(order.index("parent" if "parent" in order else "venue") + 1, SERVES_FIELD)
    if (fields.get("environment") or "").strip():
        order.insert(order.index("venue") + 1, "environment")
    if (fields.get("tier") or "").strip():
        anchor = "environment" if "environment" in order else "venue"
        order.insert(order.index(anchor) + 1, "tier")
    if is_maintenance(fields):
        order.insert(order.index("kind") + 1, "maintenance")
    for key in order:
        if key == "acceptance":
            values = parse_string_list(fields.get(key))
            rendered = format_yaml_string_list(values)
            separator = "" if rendered.startswith("\n") else " "
            lines.append(f"{key}:{separator}{rendered}")
        else:
            lines.append(f"{key}: {fields.get(key, '')}".rstrip())
    lines.append("---")
    return "\n".join(lines) + "\n"


def is_maintenance(fields: dict[str, Any]) -> bool:
    return str(fields.get("maintenance") or "").strip().lower() == "true"


def ensure_record_sections(body: str, *, maintenance: bool = False) -> str:
    for section in RECORD_SECTIONS:
        if maintenance and section in MAINTENANCE_OMITTED_RECORD_SECTIONS:
            continue
        if section + "\n" not in body and not body.rstrip().endswith(section):
            body = body.rstrip() + f"\n\n{section}\n"
    return body.rstrip() + "\n"


def started_fields(
    fields: dict[str, Any],
    *,
    scope: str | None,
    decision: str,
) -> dict[str, Any]:
    fields = dict(fields)
    fields.pop("priority", None)
    if not (fields.get("parent") or "").strip():
        fields.pop("parent", None)
    original_status = (fields.get("status") or "").strip().lower()
    for key, default in WORK_FIELD_DEFAULTS:
        if key == "scope":
            if scope is not None:
                fields[key] = scope
        elif key == "decision_refs":
            existing = (fields.get(key) or "").strip()
            if decision and decision not in existing:
                fields[key] = f"{existing}, {decision}".strip(", ")
            else:
                fields[key] = existing
        elif key == "status":
            fields[key] = original_status if original_status == "rejected" else "active"
        else:
            fields.setdefault(key, default)
            if not fields[key]:
                fields[key] = default
    return fields


def inherit_epic_review(story: dict[str, Any], *, environment: str, venue: str) -> str:
    """Give a story the close review of its epic, and the epic's environment with the venue
    that runs there. Return '' when done, or why the story contradicts the epic.

    A story's `review` changes only from `not_required`. A story that names another
    environment or another venue than the epic's is refused, never overwritten."""

    if environment:
        story_environment = (story.get("environment") or "").strip().lower()
        if story_environment and story_environment != environment:
            return (
                f"the story names environment `{story_environment}`, but its epic runs in "
                f"`{environment}`; remove the story's `environment` or make it `{environment}`"
            )
        story_venue = (story.get("venue") or "").strip()
        if story_venue and story_venue != venue:
            return (
                f"the story names venue `{story_venue}`, but its epic's environment "
                f"`{environment}` runs venue `{venue}`; remove the story's `venue` or make "
                f"it `{venue}`"
            )
        story["environment"] = environment
        story["venue"] = venue
    if (story.get("review") or "not_required").strip().lower() == "not_required":
        story["review"] = "pending"
    return ""


def fill_missing_tier(
    fields: dict[str, Any], config: TierConfig, planned_dir: Path, path: Path
) -> dict[str, Any]:
    """Record the routed tier on a card captured without one; keep a set tier."""

    if (fields.get("tier") or "").strip():
        return fields
    try:
        scale = work_record_scale(planned_dir, path)
    except ValueError:
        scale = "story"
    tier = config.route(str(fields.get("kind") or ""), scale)
    if tier:
        fields = dict(fields)
        fields["tier"] = tier
    return fields


def started_on_other_branches(
    project_root: Path, item_id: str, roots: dict[str, str]
) -> dict[str, str]:
    """Name each fetched branch that already started or archived this card.

    Two sessions that never fetched each other started the same card (W-00000367):
    one on a branch where the other had already closed and archived it. Only
    branches HEAD has not merged are read; a merged branch's state is already in
    this checkout, so a card it started and this checkout planned again stays
    startable. `roots` maps a card location under the project root (for example
    `.stage/work/current`) to the state reported for it. This reads only refs
    already fetched; it never touches the network.
    """

    refs = unmerged_refs(project_root, "HEAD")
    if not refs:
        return {}
    found: dict[str, str] = {}
    for ref in refs:
        for path in ref_paths(project_root, ref, list(roots)):
            parts = Path(path).parts
            if item_id in parts or Path(path).stem == item_id:
                state = next(
                    (label for root, label in roots.items() if path.startswith(root + "/")),
                    "",
                )
                if state:
                    found[ref] = state
                    break
    return found


def decision_backlink_check(
    stage_root: Path, item_id: str, decision_refs: str
) -> tuple[str, list[str]]:
    """The refusal for a linked decision record whose `work_item` names another
    card, else ('', reminders for records whose `work_item` is still empty).

    Uses the audit's WORK015 comparison (DE-00000118). A record that does not
    exist, or a ref that is not a decision id, is left to the audit (WORK014,
    WORK031)."""
    reminders: list[str] = []
    for ref in split_scope(decision_refs):
        path = resolve_decision_record(stage_root, ref)
        if path is None or not path.is_file():
            continue
        decision_fields = parse_frontmatter(path)
        error = decision_backlink_error(decision_fields, item_id)
        if not error:
            continue
        linked_item = (decision_fields.get("work_item") or "").strip()
        if linked_item:
            return (
                f"{ref} is bound to {linked_item} (work_item), not {item_id}; "
                f"WORK015: {error}. Link a decision record of this card, or register a "
                "new decision for it",
                [],
            )
        reminders.append(
            f"decision {ref} has no work_item: set its work_item to {item_id}; "
            "the audit checks the back-link (WORK015)"
        )
    return "", reminders


def main() -> int:
    args = parse_args()
    project_root = Path(args.project_root).expanduser().resolve()
    stage_root = project_root / ".stage"
    schema_blocker = schema_migration_banner(stage_root)
    if schema_blocker:
        print(schema_blocker, file=sys.stderr)
        return 2
    planned_root, current_root, archive_root = lifecycle_roots(stage_root)

    source_path = record_path(stage_root / planned_root, args.item)
    if not source_path.is_file():
        candidates = record_paths(
            stage_root / planned_root, pattern=f"{args.item}-*.md"
        )
        if len(candidates) == 1:
            source_path = candidates[0]
        else:
            print(f"{args.item}: no planned card in {planned_root}", file=sys.stderr)
            return 1
    planned_dir = stage_root / planned_root
    current_dir = stage_root / current_root
    source_unit = top_level_item_path(planned_dir, source_path)
    target_unit = current_dir / source_unit.name
    if source_unit.is_dir():
        scale = work_record_scale(planned_dir, source_path)
        if scale not in {"epic", "story"} or source_path.parent != source_unit:
            print(
                f"{args.item}: start the top-level epic or story, not a nested item",
                file=sys.stderr,
            )
            return 1
        target_path = target_unit / source_path.relative_to(source_unit)
    else:
        target_path = target_unit
    if target_unit.exists():
        print(f"{args.item}: already exists in {current_root}", file=sys.stderr)
        return 1
    other_branches = started_on_other_branches(
        project_root,
        args.item,
        {
            (Path(".stage") / current_root).as_posix(): "started",
            (Path(".stage") / archive_root).as_posix(): "archived",
        },
    )
    if other_branches:
        detail = ", ".join(f"{ref} ({state})" for ref, state in sorted(other_branches.items()))
        print(
            f"refusing: {args.item} is already started on another branch: {detail}. "
            "Merge that branch, or delete it if the work was abandoned, before starting here.",
            file=sys.stderr,
        )
        return 1
    if not args.scope.strip() or args.scope.strip() == ".":
        print(f"{args.item}: --scope must declare the paths this work owns", file=sys.stderr)
        return 1

    text = source_path.read_text(encoding="utf-8")
    fields = parse_frontmatter(source_path)
    status = (fields.get("status") or "").strip().lower()
    if status not in WORK_PLANNED_STATUSES or status == "rejected":
        print(f"{args.item}: status `{status}` is not a startable planned status", file=sys.stderr)
        return 1

    acceptance = list(parse_string_list(fields.get("acceptance")))
    acceptance.extend(command for command in args.acceptance if command.strip())
    autonomous = args.autonomous or parse_bool_field(fields.get("autonomous"))
    if autonomous and not acceptance:
        print(
            f"{args.item}: autonomous work requires at least one --acceptance command",
            file=sys.stderr,
        )
        return 1
    fields["autonomous"] = "true" if autonomous else "false"
    fields["acceptance"] = acceptance

    kind = (fields.get("kind") or "").strip().lower()
    venue = args.venue or (fields.get("venue") or "").strip()
    routing = load_venue_routing(stage_root)
    routed = routing.get(kind, "")
    exception_reason = ""
    if args.review:
        fields["review"] = "pending"
    environment = (args.environment or fields.get("environment") or "").strip().lower()
    # Cloud session policy (DE-00000118), the same check register uses.
    cloud_error = cloud_environment_error(stage_root, environment)
    if cloud_error:
        print(f"refusing: {cloud_error}; pass --environment cloud", file=sys.stderr)
        return 1
    # Execution environment policy (DE-00000082), the same contract register uses.
    if environment:
        if not venue:
            venue = load_environment_venues(stage_root).get(environment, "")
        environment_error = environment_venue_error(
            stage_root, environment, venue, fields.get("review") or ""
        )
        if environment_error:
            print(f"refusing: {environment_error}", file=sys.stderr)
            return 1
        fields["environment"] = environment
    if routed == VENUE_SPLIT_TOKEN:
        exception_reason = (
            f"kind `{kind}` is declared mixed (`{VENUE_SPLIT_TOKEN}`): split this card into "
            "design and implementation hierarchy records, or pass --decision <DE-id> "
            "naming a decided decision with `authorizes: venue_exception`"
        )
    elif not venue and routed:
        venue = routed
        print(f"venue derived from venue_routing: {kind} -> {routed}")
    elif venue and routed and venue != routed and environment:
        print(
            f"venue `{venue}` permitted by environment `{environment}` "
            f"(environment_venues; venue_routing {kind} -> {routed})"
        )
    elif venue and routed and venue != routed:
        exception_reason = (
            f"venue `{venue}` contradicts venue_routing ({kind} -> {routed}); pass "
            "--decision <DE-id> naming a decided decision with `authorizes: venue_exception`"
        )

    if args.decision:
        error = venue_exception_error(stage_root, args.decision)
        if error:
            print(f"refusing: {error}", file=sys.stderr)
            return 1
        print(f"venue exception authorized by {args.decision}")
    elif exception_reason:
        print(f"refusing: {exception_reason}", file=sys.stderr)
        return 1

    fields["venue"] = venue
    tier_config = load_tier_config(stage_root)
    if tier_config.errors:
        print(
            f"refusing: model tier settings are invalid: {'; '.join(tier_config.errors)}",
            file=sys.stderr,
        )
        return 1
    fields = fill_missing_tier(fields, tier_config, planned_dir, source_path)
    fields = started_fields(fields, scope=args.scope, decision=args.decision)
    item_id = (fields.get("id") or args.item).strip()
    backlink_refusal, backlink_reminders = decision_backlink_check(
        stage_root, item_id, fields.get("decision_refs") or ""
    )
    if backlink_refusal:
        print(f"refusing: {backlink_refusal}", file=sys.stderr)
        return 1
    for reminder in backlink_reminders:
        print(reminder)

    body = body_after_frontmatter(text)
    # With long-term purposes a card stays short: a section is added when it gets its first line.
    short_cards = load_purposes(stage_root) is not None
    if not short_cards:
        body = ensure_record_sections(body, maintenance=is_maintenance(fields))

    source_records = (
        tuple(
            path
            for path in record_paths(planned_dir)
            if top_level_item_path(planned_dir, path) == source_unit
        )
        if source_unit.is_dir()
        else (source_path,)
    )
    deferred = [
        path
        for path in source_records
        if (parse_frontmatter(path).get("status") or "").strip().lower()
        == "deferred"
    ]
    if deferred:
        detail = ", ".join(
            (parse_frontmatter(path).get("id") or path.stem)
            for path in deferred
        )
        print(
            f"{args.item}: deferred descendants must be resolved before the "
            f"top-level hierarchy starts: {detail}",
            file=sys.stderr,
        )
        return 1
    # A rejected story takes its actions along. A rejected action stands for itself only.
    rejected_containers = {
        path.parent
        for path in source_records
        if path.name.startswith("_")
        and (parse_frontmatter(path).get("status") or "").strip().lower()
        == "rejected"
    }
    unplanned = [
        path.relative_to(project_root).as_posix()
        for path in source_records
        if short_cards
        and not any(folder in path.parents for folder in rejected_containers)
        and (record := parse_frontmatter(path)).get(SERVES_FIELD)
        and (record.get("status") or "").strip().lower() != "rejected"
        and not is_maintenance(record)
        and not markdown_section(path, "Next action")
    ]
    if unplanned:
        print(
            "refusing: write the first thing to do under `## Next action` in "
            f"{', '.join(unplanned)}, then run this again",
            file=sys.stderr,
        )
        return 1
    # An epic that closes with a review hands that review to each of its stories, so a story
    # is judged on its own success criteria when it closes (W-00000432).
    epic_review_pending = (
        source_unit.is_dir()
        and work_record_scale(planned_dir, source_path) == "epic"
        and (fields.get("review") or "").strip().lower() == "pending"
    )
    started_records: dict[Path, tuple[dict[str, Any], str]] = {
        source_path.relative_to(source_unit): (
            fields,
            build_frontmatter(fields) + "\n" + body,
        )
    }
    for child_path in source_records:
        if child_path == source_path:
            continue
        child_fields = parse_frontmatter(child_path)
        if any(
            container == child_path.parent or container in child_path.parents
            for container in rejected_containers
        ):
            child_fields["status"] = "rejected"
        child_kind = (child_fields.get("kind") or "").strip().lower()
        child_venue = (child_fields.get("venue") or "").strip()
        child_id = (child_fields.get("id") or child_path.stem).strip()
        if (
            epic_review_pending
            and (child_fields.get("status") or "").strip().lower() != "rejected"
            and work_record_scale(planned_dir, child_path) == "story"
        ):
            inherit_error = inherit_epic_review(
                child_fields, environment=fields.get("environment") or "", venue=venue
            )
            if inherit_error:
                print(f"refusing: {child_id}: {inherit_error}", file=sys.stderr)
                return 1
            child_venue = (child_fields.get("venue") or "").strip()
        child_routed = routing.get(child_kind, "")
        if not child_venue and child_routed and child_routed != VENUE_SPLIT_TOKEN:
            child_fields["venue"] = child_routed
        child_fields = fill_missing_tier(child_fields, tier_config, planned_dir, child_path)
        child_fields = started_fields(
            child_fields,
            scope=(
                str(child_fields.get("scope") or "").strip()
                or args.scope
            ),
            decision=args.decision,
        )
        child_body = body_after_frontmatter(child_path.read_text(encoding="utf-8"))
        if not short_cards:
            child_body = ensure_record_sections(
                child_body, maintenance=is_maintenance(child_fields)
            )
        started_records[child_path.relative_to(source_unit)] = (
            child_fields,
            build_frontmatter(child_fields) + "\n" + child_body,
        )

    source_unit.rename(target_unit)
    for relative, (_record_fields, content) in started_records.items():
        (target_unit / relative).write_text(content, encoding="utf-8")

    print(f"{args.item}: started (moved to {current_root}, status active)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
