#!/usr/bin/env python3
"""Stage hook guard.

The hook keeps Stage rules executable without depending on host-specific shell
scripts. It accepts Claude hook JSON on stdin and writes hook JSON on stdout.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Sibling modules load by bare name; make the hooks dir importable whether this
# file is run directly (hooks.json), imported (`import stage_guard`), or loaded
# by file path (`spec_from_file_location` in the CLI and tests).
_HOOKS_DIR = str(Path(__file__).resolve().parent)
if _HOOKS_DIR not in sys.path:
    sys.path.insert(0, _HOOKS_DIR)

from stage_paths import (  # noqa: E402  (after sys.path bootstrap)
    ACTIVE_TOPOLOGY_V4,
    DEFAULT_EXCLUDED_PREFIXES,
    STAGE_SCHEMA_VERSION,
    active_topology,
    clean_path_text,
    configured_write_tools,
    containing_checkout,
    entry_relative_to_workspace,
    governance_broken,
    is_outside_workspace,
    is_source_path,
    is_stage_internal_path,
    LANGUAGE_TAG_RE,
    load_governance,
    REVIEW_STAGES,
    REVIEW_STRENGTHS,
    load_review_config,
    normalize_path_text,
    path_has_prefix,
    path_targets_stage_archive,
    path_targets_stage_official,
    resolve_review_command,
    schema_migration_banner,
    path_targets_stage_past,
    path_targets_stage_root,
    relative_to_workspace,
    stage_real_root,
    stage_relative_forms,
)
import stage_topology  # noqa: E402
import stage_agent_tier  # noqa: E402
from stage_record_paths import (  # noqa: E402
    hierarchy_parent_record_path,
    work_record_scale,
)
from stage_roadmap_gate import (  # noqa: E402
    projected_closure_promotion_blocker,
    reattribution_blocker,
)
from stage_shell import (  # noqa: E402  (after sys.path bootstrap)
    _command_groups,
    _restore_sentinels,
    _variable_values,
    command_deletes_stage,
    expand_variable_operand,
    shell_mutation_targets,
    shell_readings,
    shell_tokens,
)
from stage_git import (  # noqa: E402  (after sys.path bootstrap)
    command_has_git_commit,
    GitCommand,
    command_keeps_merge_in_progress,
    git_commands_in,
    git_commit_all_requested,
    git_pathspecs,
    iter_git_commands,
)
from stage_work import (  # noqa: E402  (after sys.path bootstrap)
    AUDIT_FIELD_DEFAULTS,
    VENUE_EXCEPTION_AUTHORIZATION,
    VENUE_SPLIT_TOKEN,
    decision_backlink_error,
    decision_status,
    venue_exception_error,
    PROMOTION_FINAL,
    PROMOTION_VALUES,
    RETROSPECTIVE_DONE,
    RETROSPECTIVE_VALUES,
    REVIEW_DONE,
    REVIEW_VALUES,
    STATUS_VALUES,
    VERIFICATION_DONE,
    VERIFICATION_VALUES,
    WORK_FINAL_STATUSES,
    WORK_OPEN_STATUSES,
    WORK_PLANNED_STATUSES,
    WorkItem,
    archive_target_item_id,
    archive_target_retro_id,
    changed_files,
    commit_blocker,
    frontmatter_field_from_text,
    item_completion_blockers,
    load_work_items,
    parse_frontmatter,
    item_from_fields,
    item_is_completed,
    item_is_open,
    item_promotes_path,
    load_all_work_items,
    merge_in_progress,
    parse_index_rows,
    projected_file_text,
    projected_patch_text,
    read_existing_text,
    retrospective_ref_id,
    source_registration_blocker,
    split_scope,
    stage_completion_blockers,
    staged_files,
    work_item_enum_error,
    work_item_relative,
)
from stage_runtime import (  # noqa: E402  (after sys.path bootstrap)
    INTENTS_DIR,
    QUESTION_ACK_DIR,
    SESSION_SUMMARY_KEEP,
    consume_claims_for,
    migrate_legacy_runtime,
    pending_intent_files_for_work_item,
    promotion_blocker,
    prune_session_markers,
    prune_session_summaries,
    runtime_slot_name,
    write_intent_file,
    write_session_summary,
)
from stage_runtime_paths import (  # noqa: E402  (after sys.path bootstrap)
    is_link,
    runtime_dir,
    runtime_refusal,
)
from stage_context import (  # noqa: E402  (after sys.path bootstrap)
    CONSUMER_CONTEXT_MAX_LINES,
    SESSION_CONTEXT_LINE_LIMIT,
    consumer_context_lines,
    open_question_lines,
    session_context,
    summarize_stage,
)

from stage_card_context import (  # noqa: E402  (after sys.path bootstrap)
    card_context,
    current_leaves,
)

SHELL_TOOLS = {"Bash", "run_in_terminal"}
WRITE_TOOLS = {
    "Edit",
    "MultiEdit",
    "NotebookEdit",
    "Write",
    "apply_patch",
    "create_file",
    "editFiles",
    "edit_files",
    "edit_notebook_file",
    "multi_replace_string_in_file",
    "replace_string_in_file",
}

OS_SCRIPT_SUFFIXES = (".sh", ".bash", ".zsh", ".fish", ".ps1", ".cmd", ".bat")
SOURCE_EXTENSIONS = {
    ".c",
    ".cc",
    ".cpp",
    ".cs",
    ".css",
    ".dart",
    ".go",
    ".java",
    ".js",
    ".jsx",
    ".kt",
    ".mjs",
    ".php",
    ".py",
    ".rb",
    ".rs",
    ".scala",
    ".scss",
    ".swift",
    ".ts",
    ".tsx",
    ".vue",
}
DOC_EXTENSIONS = {".md", ".mdx", ".rst", ".txt", ".adoc"}
PATCH_FILE_RE = re.compile(r"^\*{3} (?:Add|Update|Delete) File: (?P<path>.+)$|^\*{3} Move to: (?P<move>.+)$", re.MULTILINE)
FLAT_WORK_CARD_RE = re.compile(r"^W-[0-9]+\.md$")


def configure_stdio() -> None:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def load_payload() -> dict[str, Any]:
    try:
        raw = sys.stdin.read()
    except OSError:
        return {}
    if not raw.strip():
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def _linked_git_dir(dot_git_file: Path) -> Path | None:
    """The private git dir a linked worktree's `.git` file points at."""

    try:
        first_line = dot_git_file.read_text(encoding="utf-8").splitlines()[0]
    except (OSError, UnicodeDecodeError, IndexError):
        return None
    prefix = "gitdir:"
    if not first_line.startswith(prefix):
        return None
    target = Path(first_line[len(prefix):].strip()).expanduser()
    if not target.is_absolute():
        target = dot_git_file.parent / target
    return target.resolve()


def _git_common_dir(root: Path) -> Path | None:
    """The repository's shared git dir, for a main checkout or a linked worktree."""

    dot_git = root / ".git"
    if dot_git.is_dir():
        return dot_git.resolve()
    if not dot_git.is_file():
        return None
    git_dir = _linked_git_dir(dot_git)
    if git_dir is None:
        return None
    commondir = git_dir / "commondir"
    try:
        shared = commondir.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError):
        return git_dir
    return (git_dir / shared).resolve() if shared else git_dir


PINNED_ROOT_VARIABLES = ("PROJECT_ROOT", "STAGE_PROJECT_ROOT")


def _entered_worktree(cwd: Path, project_root: Path) -> Path | None:
    """The linked worktree of `project_root`'s repository that holds `cwd`.

    Claude Code keeps CLAUDE_PROJECT_DIR on the main checkout where the session
    started, while the hook payload `cwd` follows the session into a worktree.
    Only that shape qualifies: the project root is a main checkout (a `.git`
    directory) and `cwd` sits in a linked worktree (a `.git` file) of the same
    repository. A root the driver pinned (it also sets PROJECT_ROOT, and
    STAGE_PROJECT_ROOT for executors), a session started in a worktree, another
    repository, or a directory outside any checkout keeps the project root."""

    if any(os.environ.get(name) for name in PINNED_ROOT_VARIABLES):
        return None
    if not (project_root / ".git").is_dir():
        return None
    for candidate in (cwd, *cwd.parents):
        dot_git = candidate / ".git"
        if not dot_git.exists():
            continue
        if candidate == project_root or not dot_git.is_file():
            return None
        shared = _git_common_dir(project_root)
        if shared is not None and _git_common_dir(candidate) == shared:
            return candidate
        return None
    return None


def resolve_workspace_root(payload: dict[str, Any]) -> Path:
    # Claude Code sets CLAUDE_PROJECT_DIR; Codex sets no workspace env var and
    # instead runs hooks with cwd = workspace plus a `cwd` payload field.
    for key in ("CLAUDE_PROJECT_DIR", "PROJECT_ROOT"):
        value = os.environ.get(key)
        if value:
            project_root = Path(value).expanduser().resolve()
            cwd = payload.get("cwd")
            if isinstance(cwd, str) and cwd:
                entered = _entered_worktree(Path(cwd).expanduser().resolve(), project_root)
                if entered is not None:
                    return entered
            return project_root

    for key in ("cwd", "workspace_root", "workspaceRoot", "project_root", "projectRoot"):
        value = payload.get(key)
        if isinstance(value, str) and value:
            return Path(value).expanduser().resolve()

    return Path.cwd().resolve()


def normalize_event(event: str | None, payload: dict[str, Any]) -> str:
    candidate = event or payload.get("hook_event_name") or payload.get("hookEventName") or ""
    return str(candidate).strip().replace("_", "-").lower()


def tool_name(payload: dict[str, Any]) -> str:
    value = payload.get("tool_name") or payload.get("toolName") or payload.get("tool")
    return str(value or "")


def tool_input(payload: dict[str, Any]) -> dict[str, Any]:
    value = payload.get("tool_input") or payload.get("toolInput") or {}
    return value if isinstance(value, dict) else {}


def iter_strings(value: Any) -> list[str]:
    strings: list[str] = []
    if isinstance(value, str):
        strings.append(value)
    elif isinstance(value, dict):
        for item in value.values():
            strings.extend(iter_strings(item))
    elif isinstance(value, list):
        for item in value:
            strings.extend(iter_strings(item))
    return strings


def collect_explicit_paths(payload: dict[str, Any]) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()

    def add(path: str) -> None:
        # Keep `..` (clean, not normalize): a symlink-then-`..` target must reach
        # relative_to_workspace intact so the filesystem resolve — not a lexical
        # pre-collapse — decides where the write truly lands.
        cleaned = clean_path_text(path)
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            found.append(cleaned)

    def visit(value: Any, key: str = "") -> None:
        if isinstance(value, dict):
            for child_key, child_value in value.items():
                visit(child_value, str(child_key))
            return
        if isinstance(value, list):
            for child_value in value:
                visit(child_value, key)
            return
        if not isinstance(value, str):
            return

        lowered_key = key.lower()
        if "path" in lowered_key or "file" in lowered_key:
            add(value)

    # Only the tool's own input names targets; the hook envelope carries paths the
    # tool never touches, such as `transcript_path`.
    visit(tool_input(payload))
    return found


def command_text(payload: dict[str, Any]) -> str:
    data = tool_input(payload)
    for key in ("command", "cmd", "script"):
        value = data.get(key)
        if isinstance(value, str):
            return value
    return ""


def pre_tool_allow() -> dict[str, Any]:
    """Allow = empty output (exit 0, no stdout).

    Cross-host contract: Claude Code treats exit 0 with no stdout as "no opinion"
    — the call falls through to the host's normal permission flow (an explicit
    `permissionDecision: "allow"` would bypass permission prompts, which is not
    this gate's job). Codex additionally rejects `permissionDecision: "allow"`
    without `updatedInput` as unsupported output (the hook run is marked failed).
    """
    return {}


def deny(reason: str) -> dict[str, Any]:
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }


def continue_output(message: str | None = None) -> dict[str, Any]:
    """Non-blocking event output: `systemMessage` only, or empty.

    Cross-host contract: Codex's Stop parser accepts `decision` only as the
    literal `"block"` — any other value fails deserialization and marks the hook
    run failed ("invalid stop hook JSON output"). Both hosts accept a bare
    `systemMessage` and treat empty stdout as "proceed".
    """
    if message:
        return {"systemMessage": message}
    return {}




def session_slot(payload: dict[str, Any]) -> str:
    """Concurrency dimension for `.runtime/`: both hosts send `session_id` in hook stdin."""
    return runtime_slot_name(str(payload.get("session_id") or "default"))


# AskUserQuestion = Claude Code; request_user_input = Codex (core tool name).
QUESTION_TOOLS = {"AskUserQuestion", "request_user_input"}


def question_purpose_reminder(workspace_root: Path, payload: dict[str, Any]) -> dict[str, Any]:
    """Remind once per question to derive the answer from purpose and principles first.

    The ack marker is per session: another session's pending question must not
    consume this session's reminder (or vice versa).
    """
    stage_root = workspace_root / ".stage"
    if not stage_root.exists():
        return pre_tool_allow()
    try:
        ack_dir = runtime_dir(stage_root, QUESTION_ACK_DIR, create=True)
    except OSError:
        return pre_tool_allow()
    if ack_dir is None:
        return pre_tool_allow()
    marker = ack_dir / session_slot(payload)
    if marker.exists() or is_link(marker):
        try:
            marker.unlink()
        except OSError:
            pass
        return pre_tool_allow()
    try:
        marker.write_text(datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), encoding="utf-8")
    except OSError:
        return pre_tool_allow()
    if active_topology(stage_root) == ACTIVE_TOPOLOGY_V4:
        principles_path = next(
            path
            for path in stage_topology.get_zone("canon", "official").index_surfaces
            if path.endswith("principles.md")
        )
        return deny(
            "Stage question gate: before asking, re-read the work item's Purpose and "
            f"`{principles_path}`. If the answer follows from the purpose or a principle, "
            "decide and report in one line instead of asking. If the user's decision is genuinely "
            "required (value judgment, conflicting principles, irreversible impact), ask again — "
            "this reminder fires once per question."
        )
    return deny(
        "Stage question gate: before asking, re-read the work item's Purpose and "
        "`past/canon/principles.md`. If the answer follows from the purpose or a principle, "
        "decide and report in one line instead of asking. If the user's decision is genuinely "
        "required (value judgment, conflicting principles, irreversible impact), ask again — "
        "this reminder fires once per question."
    )


def commit_target_files(checkout: Path, commands: list[GitCommand]) -> list[str]:
    """Every path the commit gate can observe for the git commands that run in one checkout."""

    files = staged_files(checkout)
    for name, args, folder in commands:
        if name not in {"add", "commit"}:
            continue
        paths = git_pathspecs(args)
        if name == "add" and not paths:
            untracked = not {"-u", "--update"} & set(args)
            files += changed_files(checkout, include_untracked=untracked)
        for path in paths:
            # A magic pathspec (`:/a.py`) and a name the hook cannot read stay as written.
            if path[:1] != ":" and not re.search(r"[$`]", path):
                target = str(folder / Path(path).expanduser())
                whole = os.path.realpath(target) == os.path.realpath(checkout)
                path = "." if whole else entry_relative_to_workspace(target, checkout)
            if path in {".", ":", ":/"}:
                files += changed_files(checkout, include_untracked=name == "add")
            else:
                files.append(path)
    if git_commit_all_requested(commands):
        files += changed_files(checkout)
    return list(dict.fromkeys(files))


def commits_by_checkout(
    command: str, start: Path, workspace_root: Path
) -> list[tuple[Path, list[GitCommand]]]:
    """Each checkout of the workspace a command commits in, with the git commands it runs there.

    The folder of a git command comes from the tracking the write targets use, and from
    `git -C`. A `cd` that may not have run, or that fails, leaves the earlier folder possible too.
    A commit outside the workspace is left out, and one the hook cannot place is the workspace's.
    """

    if not command_has_git_commit(command):
        return []
    root = workspace_root.resolve()

    def checkout_at(place: Path) -> tuple[Path, Path] | None:
        """The checkout that holds a folder, and the folder; the root when it cannot be read."""

        readable = re.split(r"[$`]", str(place), maxsplit=1)[0]
        if readable != str(place):
            # An unread name can lead into the workspace only from a folder around or in it.
            folder = Path(os.path.dirname(readable)).resolve()
            around = is_relative_to(folder, root) or is_relative_to(root, folder)
            return (workspace_root, root) if around else None
        try:
            folder = place.resolve()
        except (OSError, RuntimeError):
            return workspace_root, root
        if not is_relative_to(folder, root):
            return None
        return containing_checkout(str(folder), workspace_root, True), folder

    found: list[tuple[Path, list[GitCommand]]] = []
    placed = False
    for reading in shell_readings(command):
        here: dict[Path, list[GitCommand]] = {}
        groups = _command_groups(reading, start, True, True)
        for (places, _name, group), values in zip(groups, _variable_values(reading)):
            for folders, subcommand, args in git_commands_in(group):
                placed = placed or subcommand == "commit"
                for folder in folders:
                    places = [
                        root if form[:1] in {"$", "`"} else place / Path(form).expanduser()
                        for place in places
                        for form in expand_variable_operand(folder, values, for_cd=True)
                    ]
                for checkout, folder in {checkout_at(place) for place in places} - {None}:
                    here.setdefault(checkout, []).append((subcommand, args, folder))
        for entry in here.items():
            if entry not in found and any(name == "commit" for name, *_rest in entry[1]):
                found.append(entry)
    return found if placed else [(workspace_root, iter_git_commands(command, root))]


def is_relative_to(path: Path, base: Path) -> bool:
    try:
        path.relative_to(base)
    except ValueError:
        return False
    return True


def call_targets(payload: dict[str, Any], workspace_root: Path) -> dict[Path, list[str]]:
    """The paths one call may write or commit, by the checkout of the workspace that holds them."""

    name = tool_name(payload)
    write_tools = WRITE_TOOLS | configured_write_tools(workspace_root / ".stage")
    if name not in SHELL_TOOLS and name not in write_tools:
        return {}
    command, explicit_paths, _written, operands = mutation_targets(payload, name, workspace_root)
    targets: dict[Path, list[str]] = {}
    for path in (
        explicit_paths
        if name in write_tools
        else [path for operand in operands for path in operand]
    ):
        if is_outside_workspace(entry_relative_to_workspace(path, workspace_root)):
            continue
        follows = name in {"Write", "Edit", "MultiEdit"}
        checkout = containing_checkout(path, workspace_root, follows)
        if checkout != workspace_root:
            path = str(workspace_root / path)
        targets.setdefault(checkout, []).append(path)
    start = shell_start_folder(payload, workspace_root)
    for checkout, commands in commits_by_checkout(command, start, workspace_root):
        targets.setdefault(checkout, []).extend(commit_target_files(checkout, commands))
    return {checkout: paths for checkout, paths in targets.items() if paths}


def append_card_context(
    result: dict[str, Any], workspace_root: Path, payload: dict[str, Any]
) -> dict[str, Any]:
    """Add the card context to a call that changes the project or was refused."""

    hook_output = result.get("hookSpecificOutput")
    denied = isinstance(hook_output, dict) and hook_output.get("permissionDecision") == "deny"
    targets = call_targets(payload, workspace_root)
    if denied and not targets:
        targets = {workspace_root: []}
    texts = [
        card_context(checkout, session_slot(payload), paths) for checkout, paths in targets.items()
    ]
    context = "\n\n".join(text for text in texts if text)
    if not context:
        return result
    updated = dict(hook_output) if isinstance(hook_output, dict) else {}
    field = "permissionDecisionReason" if denied else "additionalContext"
    existing = str(updated.get(field) or "").rstrip()
    updated["hookEventName"] = "PreToolUse"
    updated[field] = f"{existing}\n\n{context}" if existing else context
    return {**result, "hookSpecificOutput": updated}


def hierarchy_item_targets(workspace_root: Path, payload: dict[str, Any], name: str) -> list[tuple[str, str]]:
    """(relative_path, projected_post_edit_text) for every targeted work item file."""
    data = tool_input(payload)
    targets: list[tuple[str, str]] = []

    if name == "apply_patch":
        for text_value in iter_strings(data):
            for match in PATCH_FILE_RE.finditer(text_value):
                raw = match.group("path") or match.group("move") or ""
                relative = work_item_relative(raw, workspace_root)
                if relative:
                    targets.append(
                        (relative, projected_patch_text(text_value, relative, workspace_root))
                    )
        return targets

    target = ""
    for key in ("file_path", "path", "filePath"):
        value = data.get(key)
        if isinstance(value, str) and value:
            target = value
            break
    if not target:
        return []
    relative = work_item_relative(target, workspace_root)
    if not relative:
        return []
    existing = read_existing_text(workspace_root, relative)
    targets.append((relative, projected_file_text(existing, name, data)))
    return targets


def hierarchy_blocker(workspace_root: Path, payload: dict[str, Any], name: str) -> str:
    targets = hierarchy_item_targets(workspace_root, payload, name)
    if not targets:
        return ""

    stage_root = workspace_root / ".stage"
    items = load_all_work_items(stage_root)

    # Post-state status per work-item ID: disk first, then this call's projected
    # edits overlaid — so a patch that finalizes a parent AND opens a child under
    # it in the same call is judged against the parent's FINAL status, not its
    # stale on-disk status.
    status_by_id: dict[str, str] = {}
    item_by_path: dict[Path, WorkItem] = {}
    for item in items:
        status_by_id.setdefault(item.item_id, item.status)
        item_by_path[item.path] = item
    projected_id_by_stem: dict[str, str] = {}
    projected_by_path: dict[Path, tuple[str, str]] = {}
    for relative, projected in targets:
        projected_id = frontmatter_field_from_text(projected, "id") or Path(relative).stem
        projected_id_by_stem[Path(relative).stem] = projected_id
        projected_status = (frontmatter_field_from_text(projected, "status") or "active").lower()
        status_by_id[projected_id] = projected_status
        projected_by_path[workspace_root / relative] = (projected_id, projected_status)

    for relative, projected in targets:
        target_path = workspace_root / relative
        hierarchy_root = None
        for candidate in (
            stage_root / stage_topology.card_location_for_status("captured"),
            stage_root / stage_topology.card_location_for_status("active"),
            stage_root / stage_topology.card_location_for_status("archived"),
        ):
            try:
                target_path.relative_to(candidate)
            except ValueError:
                continue
            hierarchy_root = candidate
            break

        if hierarchy_root is not None:
            if (
                target_path.parent == hierarchy_root
                and target_path.suffix == ".md"
                and FLAT_WORK_CARD_RE.fullmatch(target_path.name) is None
            ):
                continue
            try:
                scale = work_record_scale(hierarchy_root, target_path)
            except ValueError as exc:
                return f"Stage hierarchy gate violation: {exc}"
            self_id, child_status = projected_by_path[target_path]
            parent_path = hierarchy_parent_record_path(hierarchy_root, target_path)
            if parent_path is None:
                continue
            projected_parent = projected_by_path.get(parent_path)
            disk_parent = item_by_path.get(parent_path)
            if projected_parent is not None:
                parent_id, parent_status = projected_parent
            elif disk_parent is not None:
                parent_id, parent_status = disk_parent.item_id, disk_parent.status
            else:
                expected = "story" if scale == "action" else "epic"
                return (
                    "Stage hierarchy gate violation: "
                    f"{expected} record not found at folder parent: {parent_path}. "
                    f"Register the {expected} first, then place this record inside it."
                )
            if parent_id == self_id:
                return (
                    "Stage hierarchy gate violation: a work item cannot be "
                    f"its own folder parent: {parent_id}. Move the record into the "
                    "folder of the item it belongs under."
                )
            if (
                parent_status in WORK_FINAL_STATUSES
                and child_status not in WORK_FINAL_STATUSES
            ):
                return (
                    "Stage hierarchy gate violation: cannot open a child under "
                    f"a finalized folder parent ({parent_status}): {parent_id}. "
                    "Register the new work under an open parent, or at top level."
                )
            continue

        parent_id = frontmatter_field_from_text(projected, "parent")
        if not parent_id:
            continue

        target_stem = Path(relative).stem
        self_id = projected_id_by_stem.get(target_stem, target_stem)
        if parent_id in {target_stem, self_id}:
            return (
                "Stage hierarchy gate violation: a work item cannot be its own parent: "
                f"{parent_id}. Name the item this one belongs under, or drop the field."
            )

        parent_status = status_by_id.get(parent_id)
        if parent_status is None:
            return (
                "Stage hierarchy gate violation: parent work item not found: "
                f"{parent_id}. Register that item first, or name one that exists."
            )

        child_status = (frontmatter_field_from_text(projected, "status") or "active").lower()
        if parent_status in WORK_FINAL_STATUSES and child_status in WORK_OPEN_STATUSES:
            return (
                "Stage hierarchy gate violation: cannot open a child under a finalized parent "
                f"({parent_status}): {parent_id}. Register the new work under an open "
                "parent, or at top level."
            )
    return ""


def enum_validity_blocker(workspace_root: Path, payload: dict[str, Any], name: str) -> str:
    """Reject a work-item write whose PROJECTED frontmatter carries an invalid
    status/verification/retrospective/promotion value — the same enums the audit
    checks, caught before the bad value lands instead of after. Reuses the
    hierarchy projection (disk + this call's edits), so a patch that only touches
    the body is judged on the merged result, not the raw fragment."""
    for relative, projected in hierarchy_item_targets(workspace_root, payload, name):
        error = work_item_enum_error(projected, relative)
        if error:
            return error
    return ""


def shell_start_folder(payload: dict[str, Any], workspace_root: Path) -> Path:
    """Folder the shell command starts in: the hook's `cwd` when it is a real folder.

    Claude Code keeps the shell where the previous command left it and sends that folder as
    `cwd`, so `sed -i '' s/a/b/ MEMORY.md` run from a folder outside the project edits that
    folder's file. A missing or nonexistent `cwd` falls back to the workspace root, which keeps
    relative targets on the project and the gates closed.
    """

    cwd = payload.get("cwd")
    if isinstance(cwd, str) and cwd:
        try:
            folder = Path(cwd).expanduser().resolve()
            if folder.is_dir():
                return folder
        except (OSError, RuntimeError):
            pass
    return workspace_root


def mutation_targets(
    payload: dict[str, Any], name: str, workspace_root: Path
) -> tuple[str, list[str], list[str], list[list[str]]]:
    """(command, explicit paths, shell write+delete targets, what each operand may name).

    The `.stage` gates judge the shell targets as written. The registration gate judges the
    operands, each with every path it may name where the command uses it.

    Shell semantics apply only to shell tools: on Codex, apply_patch carries
    its PATCH BODY under tool_input.command, and parsing that as a shell
    command extracted junk targets (diff lines, markdown links) and could
    trip the delete/commit gates on mere content (live false deny,
    2026-07-10). Deleting a governed file is a governed modification, so
    rm/del/Remove-Item operands join the write-target stream."""
    command = command_text(payload) if name in SHELL_TOOLS else ""
    explicit_paths = collect_explicit_paths(payload)
    shell_write_targets: list[str] = []
    operands: list[list[str]] = []
    if command:
        start = shell_start_folder(payload, workspace_root)
        shell_write_targets, operands = shell_mutation_targets(command, start)
        for path in shell_write_targets:
            if path and path not in explicit_paths:
                explicit_paths.append(path)
    if name == "apply_patch":
        for text_value in iter_strings(tool_input(payload)):
            for match in PATCH_FILE_RE.finditer(text_value):
                # Keep `..` (clean, not normalize) for symlink-safe resolve.
                cleaned = clean_path_text(match.group("path") or match.group("move") or "")
                if cleaned and cleaned not in explicit_paths:
                    explicit_paths.append(cleaned)
    return command, explicit_paths, shell_write_targets, operands


def claim_owner_id(payload: dict[str, Any]) -> str:
    """Correlates a reservation with the post that completes it: the host's
    tool_use_id when present (Codex sends it on both events), else the
    session slot — a mismatch is safe, the claim just ages into restore."""
    return str(payload.get("tool_use_id") or "") or session_slot(payload)


def handle_post_tool(payload: dict[str, Any]) -> dict[str, Any]:
    """Complete two-phase intent reservations after the tool ran.

    The pre gate reserved by renaming the intent to a claim; the arrival of
    PostToolUse confirms the tool executed, so the matching claims are
    consumed. This handler never blocks — the write already happened. A run
    whose post never arrives (crash, rejected permission, a host without the
    event) leaves its claim to the age-based restore instead."""
    name = tool_name(payload)
    workspace_root = resolve_workspace_root(payload)
    stage_root = workspace_root / ".stage"
    if not stage_root.exists():
        return {}
    write_tools = WRITE_TOOLS | configured_write_tools(stage_root)
    if name not in SHELL_TOOLS and name not in write_tools:
        return {}
    _command, explicit_paths, shell_write_targets, _operands = mutation_targets(
        payload, name, workspace_root
    )

    def targets_past(raw: str) -> bool:
        if active_topology(stage_root) == ACTIVE_TOPOLOGY_V4:
            return any(
                path_targets_stage_official(form)
                for form in stage_relative_forms(raw, workspace_root)
            )
        return any(
            path_targets_stage_past(form) for form in stage_relative_forms(raw, workspace_root)
        )

    past_gate_raw = explicit_paths if name in write_tools else shell_write_targets
    target_past_paths = [
        entry_relative_to_workspace(raw, workspace_root)
        for raw in past_gate_raw
        if targets_past(raw)
    ]
    if target_past_paths:
        consume_claims_for(
            stage_root, workspace_root, target_past_paths, claim_owner_id(payload)
        )
    return {}


def validate_pre_tool(payload: dict[str, Any]) -> dict[str, Any]:
    name = tool_name(payload)
    workspace_root = resolve_workspace_root(payload)
    if name in QUESTION_TOOLS:
        return question_purpose_reminder(workspace_root, payload)
    stage_root = workspace_root / ".stage"
    # A project registers host/MCP file-writing tools the built-in allowlist
    # does not know (`extra_write_tools`); they are classified BEFORE the
    # unknown-name early allow, or the seam would never see them.
    write_tools = WRITE_TOOLS | configured_write_tools(stage_root)
    if name and name not in SHELL_TOOLS and name not in write_tools:
        return pre_tool_allow()

    command, explicit_paths, shell_write_targets, operands = mutation_targets(
        payload, name, workspace_root
    )
    commits = commits_by_checkout(
        command, shell_start_folder(payload, workspace_root), workspace_root
    )

    schema_targets = explicit_paths if name in write_tools else shell_write_targets
    follows_symlinks = name in {"Write", "Edit", "MultiEdit"} or (
        name not in WRITE_TOOLS
        and isinstance(tool_input(payload).get("content"), str)
    )
    governed_mutation = bool(commits) or any(
        is_stage_internal_path(raw, workspace_root)
        or is_source_path(raw, workspace_root, follows_symlinks)
        for raw in schema_targets
    )
    if stage_root.exists() and governed_mutation:
        maintenance_marker = stage_root / stage_topology.MAINTENANCE_MARKER
        if maintenance_marker.exists():
            return deny(
                "Stage schema migration maintenance is active; governed project and `.stage` "
                "mutations are denied while the migration marker exists. Close other agent "
                "windows. The migration owner must finish or run the stage-migrate abort path."
            )

    # An explicit `.stage` delete is always blocked; a strict-ancestor delete
    # (`rm -rf .`) is filtered inside command_deletes_stage to fire only when a
    # `.stage` exists, so a pre-init workspace is not over-denied.
    if command and command_deletes_stage(command, workspace_root):
        return deny(
            "Stage rule violation: deleting `.stage` entirely is blocked. "
            "Modify only the specific files you need so official artifacts, current work status, "
            "and plans are not lost."
        )

    if stage_root.exists() and not governance_broken(stage_root):
        schema_blocker = schema_migration_banner(stage_root)
        # Once a project is behind the enforced contract, every mutation gate
        # fails closed for governed source and Stage-internal writes. Deliberately
        # excluded paths remain outside governance. A direct invocation of
        # stage-migrate/--abort has no shell write target and remains callable;
        # read-only commands likewise pass through.
        if governed_mutation and schema_blocker:
            return deny(schema_blocker)

    # Classify each write target by the UNION of its forms (resolved, entry,
    # lexical — see stage_relative_forms). Union is fail-closed: the resolved
    # form catches symlink/`..` re-entry into `.stage`, the entry form catches
    # an aliased parent whose leaf is an outward symlink, the lexical form
    # catches a degenerate `.stage -> .` and an unlink/move of a symlink whose
    # leaf sits in `.stage/past` (where resolve would deref away).
    def targets_past(raw: str) -> bool:
        if active_topology(stage_root) == ACTIVE_TOPOLOGY_V4:
            return any(
                path_targets_stage_official(form)
                for form in stage_relative_forms(raw, workspace_root)
            )
        return any(
            path_targets_stage_past(form) for form in stage_relative_forms(raw, workspace_root)
        )

    if stage_root.exists() and active_topology(stage_root) == ACTIVE_TOPOLOGY_V4:
        write_targets = explicit_paths if name in write_tools else shell_write_targets
        for raw in write_targets:
            legacy_form = next(
                (
                    form
                    for form in stage_relative_forms(raw, workspace_root)
                    if stage_topology.is_legacy_path(form)
                ),
                None,
            )
            if legacy_form is None:
                continue
            replacements = stage_topology.legacy_replacement_paths(legacy_form)
            replacement_text = ", ".join(f"`.stage/{path}`" for path in replacements)
            retired_root = stage_topology.legacy_root(legacy_form)
            return deny(
                "Stage schema-v4 legacy-root violation: the write target resolves under a "
                f"retired schema-v3 root. `.stage/{retired_root}/` is retired in v4. Use the "
                f"registry-derived v4 replacement {replacement_text}."
            )

    for raw in explicit_paths:
        # Per-form conjunction: the SAME form must be both stage-internal and
        # script-suffixed — `.stage/run.sh -> outside.txt` leaves an executable
        # `.sh` entry inside `.stage` even though its resolve ends `.txt`, while
        # a `.md` entry pointing at an outside `.sh` leaves none.
        if any(
            path_targets_stage_root(form) and form.lower().endswith(OS_SCRIPT_SUFFIXES)
            for form in stage_relative_forms(raw, workspace_root)
        ):
            return deny(
                "Stage portability rule violation: OS-specific executable scripts are not allowed "
                "inside `.stage`. Use the Python standard library or Markdown artifacts so behavior "
                "stays identical on Codex, Claude, Windows, Linux, and macOS."
            )

    if stage_root.exists() and governance_broken(stage_root):
        write_targets = explicit_paths if name in write_tools else shell_write_targets
        external_targets = [
            path for path in write_targets if not is_stage_internal_path(path, workspace_root)
        ]
        if external_targets:
            return deny(
                "Stage governance violation: `.stage/settings.json` exists but is unreadable or "
                "malformed, so the governed scope cannot be trusted. Repair `.stage/settings.json` "
                "before modifying other files."
            )

    if stage_root.exists() and name in write_tools:
        blocker = hierarchy_blocker(workspace_root, payload, name)
        if blocker:
            return deny(blocker)
        blocker = enum_validity_blocker(workspace_root, payload, name)
        if blocker:
            return deny(blocker)
        blocker = reattribution_blocker(
            workspace_root, payload, name, shell_write_targets
        )
        if blocker:
            return deny(blocker)
        # Write/Edit/MultiEdit are CONTENT writes — they follow a symlink target
        # and modify the dereferenced file (not the entry). apply_patch mixes
        # add/update/delete, so it stays entry-based (best-effort). A
        # registered extra tool carrying a whole-file `content` is a content
        # write too.
        follows = name in {"Write", "Edit", "MultiEdit"} or (
            name not in WRITE_TOOLS and isinstance(tool_input(payload).get("content"), str)
        )
        blocker = source_registration_blocker(
            workspace_root, [[path] for path in explicit_paths], follows
        )
        if blocker:
            return deny(blocker)

    if stage_root.exists():
        projected_targets = (
            explicit_paths if name in write_tools else shell_write_targets
        )
        blocker = projected_closure_promotion_blocker(
            workspace_root,
            payload,
            name,
            projected_targets,
            shell_write_targets,
        )
        if blocker:
            return deny(blocker)

    if stage_root.exists() and name in SHELL_TOOLS and command:
        blocker = reattribution_blocker(
            workspace_root, payload, name, shell_write_targets
        )
        if blocker:
            return deny(blocker)
        blocker = source_registration_blocker(workspace_root, operands)
        if blocker:
            return deny(blocker)

    for checkout, commands in commits if stage_root.exists() else ():
        # A commit that concludes a merge passes the commit gate, as `git merge --continue` does
        # (DE-00000107).
        if command_keeps_merge_in_progress(commands) and merge_in_progress(checkout):
            continue
        if checkout != workspace_root and not (checkout / ".stage").is_dir():
            continue
        blocker = commit_blocker(checkout, commit_target_files(checkout, commands))
        if blocker:
            return deny(blocker)

    # The promotion gate runs LAST: it consumes a pending intent by an atomic
    # rename reservation, so every deny-capable gate above must have passed —
    # otherwise a call denied later would burn the honest actor's one-shot
    # authorization. It takes the entry-canonical form (parents resolved,
    # leaf kept as named), the shape exact-entry authorizations compare.
    past_gate_raw = explicit_paths if name in write_tools else shell_write_targets
    target_past_paths = [
        entry_relative_to_workspace(raw, workspace_root)
        for raw in past_gate_raw
        if targets_past(raw)
    ]
    if target_past_paths:
        blocker = promotion_blocker(
            workspace_root, target_past_paths, claim_owner_id(payload)
        )
        if blocker:
            return deny(blocker)

    return pre_tool_allow()


def handle_session_start(payload: dict[str, Any]) -> dict[str, Any]:
    workspace_root = resolve_workspace_root(payload)
    prune_session_markers(workspace_root / ".stage")
    return {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": session_context(workspace_root),
        }
    }


def handle_stop(payload: dict[str, Any]) -> dict[str, Any]:
    if payload.get("stop_hook_active"):
        return continue_output()

    workspace_root = resolve_workspace_root(payload)
    stage_root = workspace_root / ".stage"
    if not stage_root.exists():
        return continue_output()

    # One summary per session so concurrent Claude/Codex sessions keep their
    # own handoff instead of last-write-wins on a single slot.
    migrate_legacy_runtime(stage_root)
    try:
        summary_path, refusal = write_session_summary(
            stage_root, session_slot(payload), summarize_stage(stage_root)
        )
    except OSError as exc:
        return continue_output(f"Stage session summary write failed: {exc}")
    if summary_path is None:
        return continue_output(f"Stage session summary not saved: {refusal}.")

    prune_session_summaries(stage_root, keep_path=summary_path)
    return continue_output(
        f"Stage session summary saved: .stage/.runtime/sessions/{summary_path.name}"
    )


def handle_pre_tool(payload: dict[str, Any], *, context_on_allow: bool = True) -> dict[str, Any]:
    """Gate one call, then add the card context and the subagent tier review."""

    workspace_root = resolve_workspace_root(payload)
    stage_root = workspace_root / ".stage"
    result = validate_pre_tool(payload)
    if result or context_on_allow:
        result = append_card_context(result, workspace_root, payload)
    if not result and tool_name(payload) == stage_agent_tier.AGENT_TOOL:
        return stage_agent_tier.review_agent_call(payload, stage_root, current_leaves(stage_root))
    return result


def handle_event(event: str, payload: dict[str, Any]) -> dict[str, Any]:
    normalized = normalize_event(event, payload)
    if normalized in {"session-start", "sessionstart"}:
        return handle_session_start(payload)
    if normalized in {"pre-tool-use", "pretooluse"}:
        return handle_pre_tool(payload)
    if normalized in {"post-tool-use", "posttooluse"}:
        if tool_name(payload) == stage_agent_tier.AGENT_TOOL:
            stage_root = resolve_workspace_root(payload) / ".stage"
            stage_agent_tier.record_agent_request(payload, stage_root, current_leaves(stage_root))
        return handle_post_tool(payload)
    if normalized in {"subagent-stop", "subagentstop"}:
        stage_root = resolve_workspace_root(payload) / ".stage"
        stage_agent_tier.record_agent_finish(payload, stage_root, current_leaves(stage_root))
        return continue_output()
    if normalized == "stop":
        return handle_stop(payload)
    return continue_output()


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    args = list(sys.argv[1:] if argv is None else argv)
    event = args[0] if args else None
    payload = load_payload()
    output = handle_event(event or "", payload)
    # Empty output means "proceed": both hosts accept it, and Codex rejects
    # explicit allow/approve decisions as unsupported.
    if output:
        print(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
