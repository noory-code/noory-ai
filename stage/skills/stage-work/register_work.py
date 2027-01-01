#!/usr/bin/env python3
"""Scaffold a Stage work item card.

The human plans and confirms scope; this turns that decision into the files so
the enum/index bookkeeping manual edits get wrong is done once, correctly.
`.stage/` is not governed source, so this write passes no registration/intent
gate — the value is correctness, not gate-bypass.

Usage:
    register_work.py --project-root . --title "..." --kind feature \
        --scope "stage/skills, stage/scripts" --scale story \
        [--parent W-00000007] [--venue claude] \
        --purpose "..." --success-criterion "..." [--id W-00000008]
"""

from __future__ import annotations

import argparse
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "hooks"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from lifecycle_paths import (  # noqa: E402
    milestone_record_roots,
    v4_lifecycle_paths,
)
from stage_record_paths import (  # noqa: E402
    EPIC_RECORD_NAME,
    STORY_RECORD_NAME,
    record_path,
    record_paths,
    work_record_scale,
)
from stage_paths import (  # noqa: E402
    ACTIVE_TOPOLOGY_V4,
    active_topology,
    load_review_config,
    load_environment_venues,
    load_venue_routing,
    resolve_review_command,
    schema_migration_banner,
    settings_name,
)
from stage_work import (  # noqa: E402
    VENUE_SPLIT_TOKEN,
    format_yaml_string_list,
    join_scope_args,
    parse_frontmatter,
    cloud_environment_error,
    environment_venue_error,
    venue_exception_error,
)
from stage_purposes import (  # noqa: E402
    MAINTENANCE_MARK,
    SERVES_FIELD,
    Purposes,
    load_purposes,
    purpose_name,
)
import stage_roadmap  # noqa: E402
from stage_model_tiers import TierConfig, load_tier_config  # noqa: E402
from stage_programs import python_name  # noqa: E402
from stage_record_ids import IdReserver, branch_record_numbers, used_numbers  # noqa: E402

ID_RE = re.compile(r"^W-(\d{8})$")
MILESTONE_RE = re.compile(r"^M-\d{8}$")
SENTENCE_END_RE = re.compile(r"[.!?](?=\s|$)")
_PLUGIN_ROOT = Path(__file__).resolve().parents[2]
_TEMPLATE = _PLUGIN_ROOT.joinpath(
    "templates", "project-stage", "present", "work", "items", "_template.md"
)


def set_field(text: str, field: str, value: str) -> str:
    return re.sub(
        rf"^({re.escape(field)}:)[ \t]*.*$", rf"\g<1> {value}", text, count=1, flags=re.MULTILINE
    )


def set_optional_field(text: str, field: str, value: str, *, after: str) -> str:
    """Set an optional scalar field, inserting it only when a value was supplied."""

    if not value:
        return text
    if re.search(rf"^{re.escape(field)}:", text, re.MULTILINE):
        return set_field(text, field, value)
    match = re.search(rf"^{re.escape(after)}:[^\n]*", text, re.MULTILINE)
    if match is None:
        raise ValueError(f"template has no `{after}:` anchor for `{field}:`")
    return text[: match.end()] + f"\n{field}: {value}" + text[match.end() :]


def set_list_field(text: str, field: str, values: list[str], *, after: str) -> str:
    rendered = format_yaml_string_list(values)
    separator = "" if rendered.startswith("\n") else " "
    replacement = f"{field}:{separator}{rendered}"
    pattern = rf"^{re.escape(field)}:[^\n]*(?:\n[ \t]+-[^\n]*)*"
    if re.search(pattern, text, re.MULTILINE):
        return re.sub(
            pattern,
            lambda _match: replacement,
            text,
            count=1,
            flags=re.MULTILINE,
        )
    match = re.search(rf"^{re.escape(after)}:[^\n]*", text, re.MULTILINE)
    if match is None:
        raise ValueError(f"template has no `{after}:` anchor for `{field}:`")
    return text[: match.end()] + f"\n{replacement}" + text[match.end() :]


def _v4_template(template_source: str) -> Path:
    return _PLUGIN_ROOT / "templates" / "v4" / template_source


def purpose_has_multiple_sentences(purpose: str) -> bool:
    """Return whether purpose text continues after its first sentence boundary."""

    one_line = " ".join(purpose.split())
    first_end = SENTENCE_END_RE.search(one_line)
    return first_end is not None and bool(one_line[first_end.end() :].strip())


# A maintenance card answers two questions: what broke, and how it stands again.
MAINTENANCE_OMITTED_SECTIONS = ("User value", "Risks", "Next action", "Related truth")


def as_maintenance_card(text: str) -> str:
    """Mark a filled card as maintenance and drop the sections it does not answer."""

    text = set_optional_field(text, "maintenance", "true", after="kind")
    for heading in MAINTENANCE_OMITTED_SECTIONS:
        text = re.sub(
            rf"^## {re.escape(heading)}\n.*?(?=^## |\Z)",
            "",
            text,
            count=1,
            flags=re.MULTILINE | re.DOTALL,
        )
    return text.rstrip() + "\n"


def as_short_card(text: str, args: argparse.Namespace) -> str:
    """The card of a project with long-term purposes: the one it serves, and three sections."""

    end = text.index("\n---", 4) + len("\n---")
    frontmatter = re.sub(r"^milestone:[^\n]*\n", "", text[:end], flags=re.MULTILINE)
    if args.maintenance:
        frontmatter = set_optional_field(frontmatter, "maintenance", "true", after="kind")
    frontmatter = set_optional_field(frontmatter, SERVES_FIELD, args.serves, after="venue")
    title = next(line for line in text[end:].splitlines() if line.startswith("# "))
    criteria = "\n".join(f"- {criterion}" for criterion in args.success_criterion)
    return (
        f"{frontmatter}\n\n{title}\n\n## Purpose\n\n{args.purpose}\n\n"
        f"## Success criteria\n\n{criteria}\n\n## Next action\n\n{args.next_action}".rstrip()
        + "\n"
    )


def rerun_command(argv: list[str], needed: dict[str, str], drop: set[str]) -> str:
    """This command again, with a place for each needed option and without those in `drop`."""

    kept: list[str] = []
    index = 0
    while index < len(argv):
        flag, attached, value = argv[index].partition("=")
        takes_value = flag in {*needed, *drop} - {"--maintenance"}
        width = 2 if takes_value and not attached else 1
        if width == 2:
            value = "".join(argv[index + 1 : index + 2])
        if flag not in drop and (flag not in needed or value.strip()):
            kept += argv[index : index + width]
        index += width
    command = [python_name(), Path(__file__).resolve().as_posix(), *kept]
    return " ".join([shlex.join(command), *(f'{flag} "<{text}>"' for flag, text in needed.items())])


def missing_options(args: argparse.Namespace) -> dict[str, str]:
    """Each option the card still needs, with what to write there."""

    table = (
        ("--purpose", not args.purpose, "one sentence: what the human wants to achieve"),
        (
            "--success-criterion",
            not args.success_criterion or not all(args.success_criterion),
            "how the human will know it is done",
        ),
        (
            "--next-action",
            not (args.next_action or args.backlog or args.maintenance),
            "the first thing to do",
        ),
        ("--parent", args.scale == "action" and not args.parent, "the story's W-NNNNNNNN"),
        ("--acceptance", args.autonomous and not args.acceptance, "a command that checks it"),
    )
    return {flag: text for flag, missing, text in table if missing}


def purposes_refusal(
    purposes: Purposes | None, args: argparse.Namespace, settings: str
) -> tuple[str, int]:
    """Settle `args.serves` on one listed purpose, or return why no card is made and the code."""

    if purposes is None:
        if args.serves is not None or args.next_action:
            return f"--serves and --next-action need `purposes` in {settings}", 2
        return "", 0
    # A line break in an argument would start another section in the card.
    args.purpose = " ".join(args.purpose.split())
    args.next_action = " ".join(args.next_action.split())
    args.success_criterion = [" ".join(line.split()) for line in args.success_criterion]
    # What is wrong, and the options that the next call leaves out or answers again.
    problems, drop = [], set()
    name = purpose_name(args.serves or "")
    if purposes.problem:
        problems.append(purposes.problem)
    elif args.maintenance and not purposes.maintenance:
        problems.append(
            f"no heading in `{purposes.path}` ends with `{MAINTENANCE_MARK}`, which "
            "--maintenance needs; ask the human to mark one, or name a purpose with --serves"
        )
        drop.add("--maintenance")
        args.maintenance = False
    elif args.maintenance:
        if name and name != purposes.maintenance:
            problems.append(f"a --maintenance card serves `{purposes.maintenance}`, without --serves")
            drop.add("--serves")
        name = purposes.maintenance
    # A list with a problem settles no name, so the given one stays for the next call.
    if name not in purposes.texts and not (name and purposes.problem):
        if name:
            problems.append(f"`{name}` is not in `{purposes.path}`")
        drop.add("--serves")
        name = ""
    if any(args.milestone):
        problems.append("this project has no --milestone; a card names one purpose with --serves")
        drop.add("--milestone")
    if args.scale == "epic":
        problems.append("this project has no --scale epic; register each story")
        drop.add("--scale")
    if args.purpose.startswith("#") or purpose_has_multiple_sentences(args.purpose):
        problems.append("--purpose is one sentence, not a heading")
        drop.add("--purpose")
        args.purpose = ""
    if args.next_action.startswith("#"):
        problems.append("--next-action is one sentence, not a heading")
        drop.add("--next-action")
        args.next_action = ""
    needed = missing_options(args)
    if "--scale" in drop:
        needed["--scale"] = "story or action"
    if not name and not (args.maintenance and purposes.problem):
        needed["--serves"] = "name"
    if not needed and not problems:
        args.serves = name
        return "", 0
    lines = [f"refusing: {problem}" for problem in problems]
    if needed:
        lines.append(
            f"{'The' if problems else 'refusing: the'} card needs {', '.join(needed)}. "
            "Ask the human for what you do not know."
        )
    if not purposes.problem and drop & {"--serves", "--maintenance"}:
        lines.append(f"Long-term purposes of `{purposes.path}`:")
        lines += [
            f"- {entry}" + (" (use --maintenance)" if entry == purposes.maintenance else "")
            for entry in purposes.texts
        ]
        lines.append("When none fits, ask the human; only they add one.")
    lines.append(f"Run again: {rerun_command(sys.argv[1:], needed, drop)}")
    return "\n".join(lines), 1


def fill_list_section(text: str, heading: str, values: list[str]) -> str:
    """Fill an empty Markdown section with one bullet per supplied value."""

    rendered = "".join(f"- {value}\n" for value in values)
    return text.replace(f"## {heading}\n\n", f"## {heading}\n\n{rendered}", 1)


def hierarchy_template(paths, lifecycle: str, scale: str) -> Path:
    template_source = getattr(paths, f"{lifecycle}_{scale}_template")
    return _v4_template(template_source)


def hierarchy_item_path(
    items_dir: Path,
    item_id: str,
    scale: str,
    parent_path: Path | None,
) -> Path:
    if scale == "epic":
        return items_dir / item_id / EPIC_RECORD_NAME
    if scale == "story":
        story_root = items_dir / item_id if parent_path is None else parent_path.parent / item_id
        return story_root / STORY_RECORD_NAME
    if parent_path is None:
        raise ValueError("an action requires a story parent")
    return parent_path.parent / f"{item_id}.md"


def hierarchy_parent_path(
    items_dir: Path,
    parent_id: str,
    *,
    scale: str,
) -> Path | None:
    if not parent_id:
        return None
    parent_path = record_path(items_dir, parent_id)
    if not parent_path.is_file():
        raise ValueError(f"parent work item not found in this lifecycle: {parent_id}")
    expected = "epic" if scale == "story" else "story"
    actual = work_record_scale(items_dir, parent_path)
    if actual != expected:
        raise ValueError(
            f"{scale} requires a {expected} parent, but {parent_id} is {actual}"
        )
    return parent_path


def create_hierarchy_item_atomic(
    items_dir: Path,
    numbers: set[int],
    scale: str,
    parent_path: Path | None,
    content_for,
    reserver: IdReserver | None = None,
) -> tuple[str, Path]:
    candidate = (max(numbers) + 1) if numbers else 1
    for _ in range(1000):
        item_id = f"W-{candidate:08d}"
        path = hierarchy_item_path(items_dir, item_id, scale, parent_path)
        if path.exists() or (reserver is not None and not reserver.claim(item_id)):
            candidate += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(path, "x", encoding="utf-8") as handle:
                handle.write(content_for(item_id))
            return item_id, path
        except FileExistsError:
            candidate += 1
    raise RuntimeError("could not allocate a free work-item id")


def inherit_epic_review(args: argparse.Namespace, items_dir: Path) -> str:
    """Give a story registered under a started epic that closes with a review the same
    review, and the epic's environment with the venue that runs there (W-00000432).
    `start_work.py` does the same for the stories an epic has when it starts.

    Return '' when done or when the epic asks for no review, else why the story's own
    `--environment` or `--venue` contradicts the epic. A missing parent is reported by
    the later parent lookup."""

    parent_path = record_path(items_dir, args.parent)
    if not parent_path.is_file() or work_record_scale(items_dir, parent_path) != "epic":
        return ""
    epic = parse_frontmatter(parent_path)
    if (epic.get("review") or "").strip().lower() != "pending":
        return ""
    environment = (epic.get("environment") or "").strip().lower()
    if environment:
        venue = (epic.get("venue") or "").strip()
        own_environment = args.environment.strip().lower()
        if own_environment and own_environment != environment:
            return (
                f"--environment `{own_environment}` differs from the environment "
                f"`{environment}` of the epic {args.parent}; omit it or pass `{environment}`"
            )
        if args.venue and args.venue != venue:
            return (
                f"--venue `{args.venue}` differs from the venue `{venue}` that the "
                f"environment `{environment}` of the epic {args.parent} runs; omit it or "
                f"pass `{venue}`"
            )
        args.environment = environment
        args.venue = venue
    args.review = True
    print(f"review: pending inherited from the epic {args.parent}")
    return ""


def fill_item(
    template: str,
    *,
    item_id: str,
    title: str,
    kind: str,
    venue: str,
    scope: str,
    purpose: str,
    success_criteria: list[str],
    review: bool,
    autonomous: bool,
    acceptance: list[str],
    decision: str = "",
    milestone: str = "",
    environment: str = "",
    tier: str = "",
    maintenance: bool = False,
) -> str:
    text = template.replace("W-00000000 Title", f"{item_id} {title}")
    text = set_field(text, "id", item_id)
    text = set_field(text, "title", title)
    text = set_field(text, "kind", kind)
    text = set_field(text, "venue", venue)
    text = set_optional_field(text, "environment", environment, after="venue")
    text = set_optional_field(
        text, "tier", tier, after="environment" if environment else "venue"
    )
    text = set_optional_field(text, "milestone", milestone, after="parent")
    text = set_optional_field(
        text, "autonomous", "true" if autonomous else "false", after="parent"
    )
    text = set_list_field(text, "acceptance", acceptance, after="autonomous")
    text = set_field(text, "scope", scope)
    if review:
        text = set_field(text, "review", "pending")  # opt this item into a required review
    if decision:
        text = set_field(text, "decision_refs", decision)
    text = text.replace("## Purpose\n\n", f"## Purpose\n\n{purpose}\n", 1)
    text = fill_list_section(text, "Success criteria", success_criteria)
    return as_maintenance_card(text) if maintenance else text


def create_item_atomic(
    items_dir: Path,
    numbers: set[int],
    content_for,
    reserver: IdReserver | None = None,
) -> str:
    """Allocate the next free id with O_EXCL so two concurrent windows never
    take the same number. On a race (file appeared between scan and create),
    step to the next candidate and retry. With a reserver, an id another
    session already reserved on the remote is skipped the same way."""
    candidate = (max(numbers) + 1) if numbers else 1
    for _ in range(1000):
        item_id = f"W-{candidate:08d}"
        path = record_path(items_dir, item_id)
        if path.exists() or (reserver is not None and not reserver.claim(item_id)):
            candidate += 1
            continue
        try:
            with open(path, "x", encoding="utf-8") as handle:
                handle.write(content_for(item_id))
            return item_id
        except FileExistsError:
            candidate += 1
    raise RuntimeError("could not allocate a free work-item id")


def report_unreserved(reserver: IdReserver, item_id: str) -> None:
    note = reserver.unreserved_note(item_id)
    if note:
        print(note, file=sys.stderr)


_BACKLOG_TEMPLATE = (
    _PLUGIN_ROOT.joinpath(
        "templates", "project-stage", "future", "backlog", "items", "_template.md"
    )
)


def register_backlog_card(stage_root: Path, args) -> int:
    paths = None
    if active_topology(stage_root) == ACTIVE_TOPOLOGY_V4:
        paths = v4_lifecycle_paths()
        backlog_relative = paths.planned_cards
        backlog_dir = stage_root / backlog_relative
        template_path = (
            hierarchy_template(paths, "planned", args.scale)
            if args.scale
            else _v4_template(paths.planned_template)
        )
    else:
        backlog_relative = Path("future", "backlog", "items").as_posix()
        backlog_dir = stage_root / "future" / "backlog" / "items"
        template_path = _BACKLOG_TEMPLATE
    if not backlog_dir.exists():
        print(f"Stage backlog dir not found: {backlog_dir}", file=sys.stderr)
        return 2
    if not template_path.exists():
        print(f"Planned-card template not found: {template_path}", file=sys.stderr)
        return 2
    template = template_path.read_text(encoding="utf-8")

    def content_for(item_id: str) -> str:
        text = template.replace("W-00000000 Title", f"{item_id} {args.title}")
        text = set_field(text, "id", item_id)
        text = set_field(text, "title", args.title)
        text = set_field(text, "kind", args.kind)
        text = set_optional_field(text, "tier", args.tier, after="venue")
        text = set_optional_field(text, "milestone", args.milestone, after="parent")
        text = set_optional_field(
            text,
            "autonomous",
            "true" if args.autonomous else "false",
            after="priority",
        )
        text = set_list_field(text, "acceptance", args.acceptance, after="autonomous")
        if args.review:
            # start_work.py starts the card with the review it carries, so a planned
            # card must keep --review or a code card can close unreviewed.
            text = set_field(text, "review", "pending")
        text = set_optional_field(text, "scope", args.scope, after="review")
        if args.priority:
            text = set_field(text, "priority", args.priority)
        text = text.replace("## Purpose\n\n", f"## Purpose\n\n{args.purpose}\n", 1)
        text = fill_list_section(text, "Success criteria", args.success_criterion)
        if args.serves:
            return as_short_card(text, args)
        return as_maintenance_card(text) if args.maintenance else text

    parent_path = None
    if paths is not None and args.scale:
        try:
            parent_path = hierarchy_parent_path(
                backlog_dir,
                args.parent,
                scale=args.scale,
            )
        except ValueError as exc:
            print(f"refusing: {exc}", file=sys.stderr)
            return 1
    if args.id:
        match = ID_RE.fullmatch(args.id)
        if match is None:
            print(f"--id must look like W-00000001, got {args.id}", file=sys.stderr)
            return 2
        if int(match.group(1)) in used_numbers(stage_root.parent, "W"):
            other_branches = branch_record_numbers(stage_root.parent, "W").get(
                int(match.group(1)), set()
            )
            where = (
                f" on branch {', '.join(sorted(other_branches))}" if other_branches else ""
            )
            print(f"{args.id}: refusing — id is already used{where}", file=sys.stderr)
            return 1
        item_id = args.id
        item_path = (
            hierarchy_item_path(backlog_dir, item_id, args.scale, parent_path)
            if paths is not None and args.scale
            else record_path(backlog_dir, item_id)
        )
        item_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(item_path, "x", encoding="utf-8") as handle:
                handle.write(content_for(item_id))
        except FileExistsError:
            print(f"{item_id}: refusing — id is already used", file=sys.stderr)
            return 1
    elif paths is not None and args.scale:
        reserver = IdReserver(stage_root.parent)
        item_id, item_path = create_hierarchy_item_atomic(
            backlog_dir,
            used_numbers(stage_root.parent, "W", reserver),
            args.scale,
            parent_path,
            content_for,
            reserver,
        )
        report_unreserved(reserver, item_id)
    else:
        reserver = IdReserver(stage_root.parent)
        item_id = create_item_atomic(
            backlog_dir, used_numbers(stage_root.parent, "W", reserver), content_for, reserver
        )
        report_unreserved(reserver, item_id)
        item_path = record_path(backlog_dir, item_id)
    print(f"{item_id}: captured (planned card in {backlog_relative})")
    return 0


def resolve_tier(
    config: TierConfig, requested: str, kind: str, scale: str
) -> tuple[str, str]:
    """Return (tier, refusal) for a new card; tier is "" when none applies."""

    if config.errors:
        return "", "model tier settings are invalid: " + "; ".join(config.errors)
    if requested.strip():
        if config.tiers is None:
            return "", "--tier needs `model_tiers` in the Stage settings"
        name = requested.strip().lower()
        if config.rank(name) is None:
            return "", (
                f"tier `{requested.strip()}` is not declared in model_tiers "
                f"(declared: {sorted(config.tiers)})"
            )
        return name, ""
    return config.route(kind, scale), ""


def milestone_decision_chain_is_open(stage_root: Path, milestone_path: Path) -> bool:
    """Return whether C6's structural chain evaluator proves open pursuit."""

    state = stage_roadmap.roadmap_record_state(stage_root, milestone_path)
    return state.status == stage_roadmap.ROADMAP_ACTIVE


def count_open_milestones(stage_root: Path) -> int:
    """Count milestones whose decision chain proves pursuit without closure."""

    if active_topology(stage_root) != ACTIVE_TOPOLOGY_V4:
        return 0
    paths = (
        path
        for relative in milestone_record_roots()
        for path in record_paths(stage_root / relative, pattern="M-*.md")
        if path.name not in {"README.md", "_template.md"}
    )
    return sum(milestone_decision_chain_is_open(stage_root, path) for path in paths)


def render_open_milestones(stage_root: Path) -> str:
    """Show the outcome each open milestone expects before work attribution."""

    if active_topology(stage_root) != ACTIVE_TOPOLOGY_V4:
        return "No open milestones."
    milestones = stage_roadmap.active_milestones(stage_root)
    if not milestones:
        return "No open milestones."
    lines = ["Open milestones:"]
    for milestone in milestones:
        title = f" {milestone.title}" if milestone.title else ""
        criteria = milestone.completion_criteria or "(empty)"
        lines.extend(
            (
                f"- {milestone.record_id}{title}",
                f"  Completion criteria: {criteria}",
            )
        )
    return "\n".join(lines)


def _run_open_milestone_mode(argv: list[str]) -> int | None:
    """Keep the established required registration arguments byte-for-byte intact."""

    if not {"--count-open-milestones", "--list-open-milestones"}.intersection(argv):
        return None
    parser = argparse.ArgumentParser(description="Inspect open Stage milestones.")
    parser.add_argument("--project-root", default=".")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--count-open-milestones", action="store_true")
    mode.add_argument("--list-open-milestones", action="store_true")
    args = parser.parse_args(argv)
    stage_root = Path(args.project_root).expanduser().resolve() / ".stage"
    if args.count_open_milestones:
        print(count_open_milestones(stage_root))
    else:
        print(render_open_milestones(stage_root))
    return 0


def main() -> int:
    milestone_result = _run_open_milestone_mode(sys.argv[1:])
    if milestone_result is not None:
        return milestone_result

    parser = argparse.ArgumentParser(description="Scaffold a Stage work item card.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--title", required=True)
    parser.add_argument("--kind", required=True)
    parser.add_argument(
        "--scope",
        action="append",
        required=True,
        help="Paths this work expects to modify; repeat it or separate paths with commas.",
    )
    parser.add_argument(
        "--scale",
        choices=("epic", "story", "action"),
        required=True,
        help="Work scale chosen before registration: epic, story, or action.",
    )
    parser.add_argument(
        "--parent",
        default="",
        help="Existing epic parent for a story or story parent for an action.",
    )
    parser.add_argument("--venue", default="")
    parser.add_argument("--purpose", default="")
    parser.add_argument(
        "--success-criterion",
        action="append",
        default=[],
        help="User-observable finish line written under Success criteria (repeatable).",
    )
    parser.add_argument(
        "--milestone",
        action="append",
        default=[],
        help="Optional single milestone attribution (M-NNNNNNNN).",
    )
    parser.add_argument("--id", default=None, help="Explicit W-NNNNNNNN; default allocates the next free id.")
    parser.add_argument("--review", action="store_true", help="Require a review (review: pending) before this item can complete.")
    parser.add_argument(
        "--autonomous",
        action="store_true",
        help="Mark the work item eligible for autonomous execution.",
    )
    parser.add_argument(
        "--acceptance",
        action="append",
        default=[],
        help="Stored verification command (repeatable).",
    )
    parser.add_argument(
        "--decision",
        default="",
        help="Decision record id (DE-*) authorizing a venue-policy exception "
        "(decided/promoted with `authorizes: venue_exception`); stamped into decision_refs.",
    )
    parser.add_argument(
        "--environment",
        default="",
        help="Execution environment declared in settings.json environment_venues (e.g. cloud); "
        "its venue may differ from venue_routing without an exception when --review is set.",
    )
    parser.add_argument(
        "--backlog",
        action="store_true",
        help="Capture a planned card in work/planned (status captured) instead of "
        "starting work in present; the venue/split contract applies later, at start_work.",
    )
    parser.add_argument(
        "--tier",
        default="",
        help="Model and effort tier declared in settings.json model_tiers; "
        "default routes the kind and scale through tier_routing.",
    )
    parser.add_argument(
        "--priority",
        default="",
        help="Optional ordering hint for a planned card (shown in the backlog index).",
    )
    parser.add_argument(
        "--maintenance",
        action="store_true",
        help="Register a maintenance card: it restores what broke, answers only "
        "what broke (--purpose) and how it stands again (--success-criterion), "
        "and hangs from no milestone.",
    )
    parser.add_argument(
        "--serves",
        default=None,
        help="The long-term purpose this card serves: one heading of the file that `purposes` "
        "in settings.json names. Required there, except with --maintenance.",
    )
    parser.add_argument(
        "--next-action",
        default="",
        help="The first thing to do, written under Next action (with `purposes` only).",
    )
    args = parser.parse_args()
    args.scope = join_scope_args(args.scope)
    stage_root = Path(args.project_root).expanduser().resolve() / ".stage"
    schema_blocker = schema_migration_banner(stage_root)
    if schema_blocker:
        print(schema_blocker, file=sys.stderr)
        return 2

    args.acceptance = [command for command in args.acceptance if command.strip()]
    args.purpose = args.purpose.strip()
    args.success_criterion = [
        " ".join(criterion.split()) for criterion in args.success_criterion
    ]
    args.next_action = args.next_action.strip()
    refusal, code = purposes_refusal(
        load_purposes(stage_root), args, settings_name(stage_root)
    )
    if refusal:
        print(refusal, file=sys.stderr)
        return code
    if not args.purpose:
        print(
            "refusing: ask the human what they want to achieve, then pass the answer "
            "with --purpose",
            file=sys.stderr,
        )
        return 1
    if not args.success_criterion or any(
        not criterion for criterion in args.success_criterion
    ):
        print(
            "refusing: ask the human how they will know the work is done, then pass "
            "the answer with --success-criterion",
            file=sys.stderr,
        )
        return 1
    if purpose_has_multiple_sentences(args.purpose):
        print("refusing: purpose must be one sentence", file=sys.stderr)
        return 1
    if args.autonomous and not args.acceptance:
        print(
            "refusing: autonomous work requires at least one --acceptance command",
            file=sys.stderr,
        )
        return 1

    if len(args.milestone) > 1:
        print("--milestone accepts at most one M-NNNNNNNN value", file=sys.stderr)
        return 2
    args.milestone = args.milestone[0] if args.milestone else ""
    if args.milestone and not MILESTONE_RE.fullmatch(args.milestone):
        print(
            f"--milestone must look like M-00000001, got {args.milestone}",
            file=sys.stderr,
        )
        return 2
    if args.maintenance and args.scale == "epic":
        print(
            "refusing: --maintenance applies to a story or an action; an epic combines "
            "stories into an outcome",
            file=sys.stderr,
        )
        return 1
    if args.maintenance and args.milestone:
        print(
            "refusing: --maintenance restores what broke and hangs from no milestone; "
            "work that makes the product do something new registers without "
            "--maintenance",
            file=sys.stderr,
        )
        return 1
    if args.parent and not ID_RE.fullmatch(args.parent):
        print(f"--parent must look like W-00000001, got {args.parent}", file=sys.stderr)
        return 2
    if args.scale == "epic" and args.parent:
        print("refusing: an epic is top-level and cannot have --parent", file=sys.stderr)
        return 1
    if args.scale == "action" and not args.parent:
        print(
            "refusing: an action cannot be top-level; create a story first "
            "and pass it with --parent",
            file=sys.stderr,
        )
        return 1
    if args.parent and args.milestone:
        print(
            "refusing: milestone belongs only on a top-level epic or story",
            file=sys.stderr,
        )
        return 1

    args.tier, tier_refusal = resolve_tier(
        load_tier_config(stage_root), args.tier, args.kind, args.scale
    )
    if tier_refusal:
        print(f"refusing: {tier_refusal}", file=sys.stderr)
        return 1

    hierarchy_paths = None
    if active_topology(stage_root) == ACTIVE_TOPOLOGY_V4:
        paths = v4_lifecycle_paths()
        hierarchy_paths = paths
        planned_relative = paths.planned_cards
        items_relative = paths.current_cards
        archive_relative = paths.archive_cards
        items_dir = stage_root / items_relative
        template_path = hierarchy_template(paths, "current", args.scale)
    else:
        planned_relative = ""
        items_relative = Path("present", "work", "items").as_posix()
        archive_relative = Path("past", "work", "archive", "items").as_posix()
        items_dir = stage_root / "present" / "work" / "items"
        template_path = _TEMPLATE

    # A planned card (DE-00000007) is captured, not started: it waits in
    # work/planned and the venue/split contract applies when
    # scripts/start_work.py moves it to present.
    if args.backlog:
        if args.environment:
            print(
                "refusing: a planned card takes no --environment; pass it to start_work.py",
                file=sys.stderr,
            )
            return 1
        return register_backlog_card(stage_root, args)

    if hierarchy_paths is not None and args.scale == "story" and args.parent:
        inherit_error = inherit_epic_review(args, items_dir)
        if inherit_error:
            print(f"refusing: {inherit_error}", file=sys.stderr)
            return 1

    # Cloud session policy (DE-00000118): after the epic inheritance, before any id.
    cloud_error = cloud_environment_error(stage_root, args.environment)
    if cloud_error:
        print(
            f"refusing: {cloud_error}; pass --environment cloud, or --backlog to capture "
            "a planned card",
            file=sys.stderr,
        )
        return 1

    # Role policy (DE-00000004/DE-00000005): derive an omitted venue from the
    # declared kind -> venue routing. A split-marked kind or a
    # policy-contradicting venue registers only with a validated exception
    # decision (--decision): existing, decided/promoted, and declaring
    # `authorizes: venue_exception` — the same contract the audit enforces.
    routing = load_venue_routing(stage_root)
    routed = routing.get(args.kind.strip().lower(), "")
    exception_reason = ""
    # Execution environment policy (DE-00000082): a declared environment fixes the
    # venue that runs there, and permits a routing mismatch without an exception.
    if args.environment:
        if not args.venue:
            args.venue = load_environment_venues(stage_root).get(
                args.environment.strip().lower(), ""
            )
        environment_error = environment_venue_error(
            stage_root,
            args.environment,
            args.venue,
            "pending" if args.review else "not_required",
        )
        if environment_error:
            print(f"refusing: {environment_error}", file=sys.stderr)
            return 1
    if routed == VENUE_SPLIT_TOKEN:
        exception_reason = (
            f"kind `{args.kind}` is declared mixed (`{VENUE_SPLIT_TOKEN}`): register separate "
            "design and implementation hierarchy records instead, or pass "
            "--decision <DE-id> naming a decided decision with `authorizes: venue_exception` "
            "for a deliberate single item"
        )
    elif not args.venue and routed:
        args.venue = routed
        print(f"venue derived from venue_routing: {args.kind} -> {routed}")
    elif args.venue and routed and args.venue != routed and args.environment:
        print(
            f"venue `{args.venue}` permitted by environment `{args.environment}` "
            f"(environment_venues; venue_routing {args.kind} -> {routed})"
        )
    elif args.venue and routed and args.venue != routed:
        exception_reason = (
            f"venue `{args.venue}` contradicts venue_routing ({args.kind} -> {routed}); pass "
            "--decision <DE-id> naming a decided decision with `authorizes: venue_exception`"
        )

    if args.decision:
        error = venue_exception_error(stage_root, args.decision)
        if error:
            print(f"refusing: {error}", file=sys.stderr)
            return 1
        print(
            f"venue exception authorized by {args.decision} "
            "(set its work_item to the allocated item id; the audit checks the back-link)"
        )
    elif exception_reason:
        print(f"refusing: {exception_reason}", file=sys.stderr)
        return 1

    if not items_dir.exists():
        print(f"Stage present items dir not found: {items_dir}", file=sys.stderr)
        return 2
    if not template_path.exists():
        print(f"Work-item template not found: {template_path}", file=sys.stderr)
        return 2
    template = template_path.read_text(encoding="utf-8")
    parent_path = None
    if hierarchy_paths is not None:
        try:
            parent_path = hierarchy_parent_path(
                items_dir,
                args.parent,
                scale=args.scale,
            )
        except ValueError as exc:
            print(f"refusing: {exc}", file=sys.stderr)
            return 1

    def content_for(item_id: str) -> str:
        text = fill_item(
            template,
            item_id=item_id,
            title=args.title,
            kind=args.kind,
            venue=args.venue,
            scope=args.scope,
            purpose=args.purpose,
            success_criteria=args.success_criterion,
            review=args.review,
            autonomous=args.autonomous,
            acceptance=args.acceptance,
            decision=args.decision,
            milestone=args.milestone,
            environment=args.environment.strip().lower(),
            tier=args.tier,
            maintenance=args.maintenance and not args.serves,
        )
        return as_short_card(text, args) if args.serves else text

    def item_path_for(item_id: str) -> Path:
        if hierarchy_paths is None:
            return record_path(items_dir, item_id)
        return hierarchy_item_path(items_dir, item_id, args.scale, parent_path)

    if args.id:
        if not ID_RE.match(args.id):
            print(f"--id must look like W-00000001, got {args.id}", file=sys.stderr)
            return 2
        item_path = record_path(items_dir, args.id)
        if planned_relative and (
            record_path(stage_root / planned_relative, args.id)
        ).exists():
            print(
                f"{args.id}: refusing — id already used by a planned card",
                file=sys.stderr,
            )
            return 1
        archived = record_path(stage_root / archive_relative, args.id).exists()
        if archived:
            print(f"{args.id}: refusing — id already used by an archived item", file=sys.stderr)
            return 1
        if item_path.exists():
            # A re-run never overwrites authored content.
            print(f"{args.id}: already exists")
            return 0
        other_branches = branch_record_numbers(stage_root.parent, "W").get(
            int(args.id[2:]), set()
        )
        if other_branches:
            print(
                f"{args.id}: refusing — id already used on branch "
                f"{', '.join(sorted(other_branches))}",
                file=sys.stderr,
            )
            return 1
        desired_path = item_path_for(args.id)
        desired_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(desired_path, "x", encoding="utf-8") as handle:
                handle.write(content_for(args.id))
        except FileExistsError:
            print(f"{args.id}: already exists")
            return 0
        item_id = args.id
    else:
        reserver = IdReserver(stage_root.parent)
        numbers = used_numbers(stage_root.parent, "W", reserver)
        if hierarchy_paths is None:
            item_id = create_item_atomic(items_dir, numbers, content_for, reserver)
        else:
            item_id, _created_path = create_hierarchy_item_atomic(
                items_dir,
                numbers,
                args.scale,
                parent_path,
                content_for,
                reserver,
            )
        report_unreserved(reserver, item_id)

    if args.review:
        command, _err = resolve_review_command(load_review_config(stage_root), "implementation")
        if not command:
            print(
                f"{item_id}: WARNING review: pending, but {settings_name(stage_root)} configures no implementation "
                "review command — close_work will refuse to close this item until one is set (or the "
                "review field is cleared).",
                file=sys.stderr,
            )
    print(f"{item_id}: registered ({record_path(items_dir, item_id)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
