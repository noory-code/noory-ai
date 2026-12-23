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
    LEADING_SHELL_VARIABLE_RE,
    _command_groups,
    _restore_sentinels,
    command_deletes_stage,
    interpreter_inline_stage_write,
    shell_delete_paths,
    shell_tokens,
    shell_write_paths,
)
from stage_git import (  # noqa: E402  (after sys.path bootstrap)
    command_has_git_commit,
    command_keeps_merge_in_progress,
    git_commit_all_requested,
    git_commit_pathspec_files,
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
    git_add_paths_from_command,
    item_completion_blockers,
    item_from_fields,
    item_is_completed,
    item_is_open,
    item_matches_path,
    item_promotes_path,
    load_all_work_items,
    load_work_items,
    merge_in_progress,
    parse_frontmatter,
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
    prune_question_ack_markers,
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


def markdown_section(path: Path, heading: str) -> str:
    """Return one Markdown H2 body without copying durable purpose into hook code."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return ""
    match = re.search(
        rf"^##[ \t]+{re.escape(heading)}[ \t]*$(.*?)(?=^##[ \t]+|\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    return match.group(1).strip() if match is not None else ""


def purpose_record_path(stage_root: Path, record_id: str) -> Path | None:
    try:
        candidates = stage_topology.resolve_artifact_reference(record_id).candidate_paths
    except ValueError:
        return None
    paths = tuple(stage_root / candidate for candidate in candidates)
    return next((path for path in paths if path.is_file()), None)


def first_sentence(text: str) -> str:
    """Collapse Markdown prose and return its first sentence on one line."""
    one_line = " ".join(text.split())
    match = re.match(r"^.*?[.!?](?=\s|$)", one_line)
    return match.group(0) if match is not None else one_line


def active_work_chains(stage_root: Path) -> tuple[tuple[WorkItem, ...], ...]:
    """Return ancestor-to-leaf chains for the selected or active leaf work."""
    items = load_work_items(stage_root)
    by_id = {item.item_id: item for item in items}
    active_items = [item for item in items if item.status == "active"]
    selected_path = os.environ.get("STAGE_WORK_ITEM_PATH", "")
    selected = next(
        (
            item
            for item in active_items
            if selected_path and item.path.resolve() == Path(selected_path).expanduser().resolve()
        ),
        None,
    )
    if selected is not None:
        leaves = [selected]
    else:
        active_parent_ids = {item.parent for item in active_items if item.parent}
        leaves = [item for item in active_items if item.item_id not in active_parent_ids]

    chains: list[tuple[WorkItem, ...]] = []
    for leaf in sorted(leaves, key=lambda item: (item.item_id, item.path.as_posix())):
        chain: list[WorkItem] = []
        seen: set[str] = set()
        current: WorkItem | None = leaf
        while current is not None and current.item_id not in seen:
            seen.add(current.item_id)
            chain.append(current)
            current = by_id.get(current.parent)
        chains.append(tuple(reversed(chain)))
    return tuple(chains)


def current_leaves(stage_root: Path) -> list[WorkItem]:
    """The leaf of every chain `active_work_chains` selects; [] when unreadable."""

    if not stage_root.is_dir():
        return []
    try:
        return [chain[-1] for chain in active_work_chains(stage_root) if chain]
    except Exception:  # noqa: BLE001 - the model-tier hook must never break a call
        return []


def work_scale_label(stage_root: Path, item: WorkItem) -> str:
    if active_topology(stage_root) != ACTIVE_TOPOLOGY_V4:
        return "Work"
    items_root = stage_root / stage_topology.card_location_for_status("active")
    try:
        return work_record_scale(items_root, item.path).title()
    except ValueError:
        return "Work"


def commit_target_files(workspace_root: Path, command: str) -> list[str]:
    """Return every path the commit gate can observe for one shell command."""
    files = staged_files(workspace_root)
    files.extend(
        path
        for path in git_add_paths_from_command(command, workspace_root)
        if path not in files
    )
    files.extend(
        path
        for path in git_commit_pathspec_files(command, workspace_root)
        if path not in files
    )
    if git_commit_all_requested(command):
        files.extend(path for path in changed_files(workspace_root) if path not in files)
    return files


def purpose_context_targets(
    workspace_root: Path, payload: dict[str, Any]
) -> tuple[list[str], bool]:
    name = tool_name(payload)
    stage_root = workspace_root / ".stage"
    write_tools = WRITE_TOOLS | configured_write_tools(stage_root)
    if name not in SHELL_TOOLS and name not in write_tools:
        return [], False
    command, explicit_paths, shell_write_targets = mutation_targets(
        payload, name, workspace_root
    )
    follows_symlinks = name in {"Write", "Edit", "MultiEdit"} or (
        name not in WRITE_TOOLS
        and isinstance(tool_input(payload).get("content"), str)
    )
    targets = list(explicit_paths if name in write_tools else shell_write_targets)
    if (
        name in SHELL_TOOLS
        and command
        and command_has_git_commit(command)
        and not git_runs_outside_workspace(command, workspace_root)
    ):
        targets.extend(
            path
            for path in commit_target_files(workspace_root, command)
            if path not in targets
        )
    return targets, follows_symlinks


# Only known device names, so a workspace such as C:/dev/proj is never taken for one.
WINDOWS_ANCHORED_DEVICE_RE = re.compile(
    r"^[A-Za-z]:/dev/(?:null|zero|full|random|urandom|tty|stdin|stdout|stderr|fd/\d+)$"
)
SHELL_ASSIGNMENT_RE = re.compile(r"^(?P<name>[A-Za-z_]\w*)=(?P<value>.*)$", re.DOTALL)
# Words that keep the next word in command position: `export NAME=value`.
ASSIGNMENT_PREFIX_WORDS = {"export", "declare", "readonly", "local", "typeset"}


def same_command_assignments(command: str) -> dict[str, str]:
    """`NAME=value` words a command assigns in command-word position.

    `S=/tmp/x && sed -i '' s/a/b/ "$S"` names its target through a variable the hook's
    environment never sees. An assignment counts only where a command word may stand —
    at the start of a command, after a separator, after another assignment, or after
    `export` and its kin — so `echo X=/y` assigns nothing. A later assignment of the
    same name wins. A value that itself names a variable is left out: the hook cannot
    tell what it holds.
    """

    values: dict[str, str] = {}
    at_command_word = True
    for token in shell_tokens(command):
        if token and set(token) <= {";", "&", "|", "\n"}:
            at_command_word = True
            continue
        if not at_command_word:
            continue
        if token in ASSIGNMENT_PREFIX_WORDS:
            continue
        match = SHELL_ASSIGNMENT_RE.match(_restore_sentinels(token))
        if not match:
            at_command_word = False
            continue
        value = match.group("value")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]  # non-POSIX shlex keeps the quotes
        if "$" in value or "`" in value:
            values.pop(match.group("name"), None)
            continue
        values[match.group("name")] = os.path.expanduser(value) if value else value
    return values


def _anchored_variable_operand(
    target: str, command: str | None
) -> tuple[str, re.Match[str]] | None:
    """Split `<folder>/$NAME/rest` when the command wrote that operand as `$NAME/rest`.

    After `cd src`, the shell parser anchors `"$S/a.md"` at the folder it entered, so the
    target reads `<workspace>/src/$S/a.md`. The split is taken only when the command holds
    the operand as written from the variable on; `out/$S/a.md` stays as it is.
    """

    if not command:
        return None
    text = str(target).replace("\\", "/")
    index = text.find("/$")
    if index < 0:
        return None
    operand = text[index + 1 :]
    match = LEADING_SHELL_VARIABLE_RE.match(operand)
    if not match:
        return None
    for token in shell_tokens(command):
        word = _restore_sentinels(token)
        if len(word) >= 2 and word[0] == word[-1] and word[0] in "'\"":
            word = word[1:-1]  # non-POSIX shlex keeps the quotes
        if word.replace("\\", "/") == operand:
            return text[:index], match
    return None


def expand_leading_shell_variable(
    target: str,
    workspace_root: Path,
    assignments: dict[str, str] | None = None,
    command: str | None = None,
) -> str:
    """Expand a shell variable the parser left at the start of a write target.

    `cp a "$TMPDIR/x"` reaches the hook as `<workspace>/$TMPDIR/x`. An assignment
    earlier in the same command wins; otherwise the hook's environment supplies the
    value. A variable neither knows keeps the target so the report still names it.

    Given the command, an operand that starts with the variable is expanded even after
    the parser anchored it at a `cd` folder: an absolute value replaces that folder, a
    relative one stays under it.
    """

    relative = entry_relative_to_workspace(target, workspace_root)
    anchor: str | None = None
    match = LEADING_SHELL_VARIABLE_RE.match(relative)
    if not match:
        anchored = _anchored_variable_operand(target, command)
        if anchored is None:
            return target
        anchor, match = anchored
    name = match.group("braced") or match.group("bare") or ""
    value = (assignments or {}).get(name) or os.environ.get(name, "")
    if not value:
        return target
    if anchor is None or Path(value).is_absolute():
        return value + match.group("rest")
    return f"{anchor}/{value}{match.group('rest')}"


def git_runs_outside_workspace(command: str, workspace_root: Path) -> bool:
    """Return whether every `git` in a command runs in a directory outside the workspace.

    `cd ../other-repo && git add README.md && git commit` stages and commits another
    repository's files, yet the commit-target paths read as workspace-relative. The scope
    report follows each `cd` as taken and honors `git -C <dir>`; a `cd` it cannot place
    leaves the directory unknown, which counts as inside. Only the report uses this —
    the commit gate keeps its fail-closed view of every possible directory.
    """

    try:
        root = workspace_root.resolve()
    except (OSError, RuntimeError):
        return False
    assignments = same_command_assignments(command)

    def enter(current: Path | None, operand: str) -> Path | None:
        if current is None:
            return None
        text = expand_leading_shell_variable(operand, Path(""), assignments)
        if "$" in text or "`" in text:
            return None
        try:
            path = Path(text).expanduser()
            return (path if path.is_absolute() else current / path).resolve()
        except (OSError, RuntimeError):
            return None

    current: Path | None = root
    git_dirs: list[Path | None] = []
    for _anchors, name, group in _command_groups(command, None):
        tokens = [_restore_sentinels(token) for token in group]
        operands = [token for token in tokens[1:] if token != "--" and not token.startswith("-")]
        if name == "cd":
            if "-" in tokens[1:]:
                current = None  # `cd -` returns to a directory the report cannot see
            elif len(operands) == 1:
                current = enter(current, operands[0])
            elif not operands:
                current = enter(current, "~")
            continue
        if name != "git":
            continue
        directory = current
        for index, token in enumerate(tokens[1:-1], start=1):
            if token == "-C":
                directory = enter(directory, tokens[index + 1])
        git_dirs.append(directory)
    return bool(git_dirs) and all(
        directory is not None and not is_relative_to(directory, root) for directory in git_dirs
    )


def outside_report_target(target: str, workspace_root: Path) -> bool:
    """Return whether a write target lands outside the workspace.

    Scope is a plan for project files, so a scope report leaves out devices, temporary
    copies, notes, and every other path outside the workspace; the registration gate
    does not govern them either. Only the report uses this: the `.stage` gates still
    see every target.
    """

    # A POSIX device path such as /dev/null has no drive on Windows, so path math there
    # turns it into <drive>:/dev/null, and the shell parser already anchors it so;
    # judge it from the text first.
    text = str(target).replace("\\", "/")
    if text.startswith("/dev/") or WINDOWS_ANCHORED_DEVICE_RE.match(text):
        return True
    path = Path(target)
    if not path.is_absolute():
        # Relative targets name workspace paths, whatever the hook process's cwd is.
        path = workspace_root / path
    try:
        resolved = path.resolve()
    except (OSError, RuntimeError):
        return False
    if sys.platform == "win32" and path.name.lower() == "nul":
        return True
    try:
        return not is_relative_to(resolved, workspace_root.resolve())
    except (OSError, RuntimeError):
        return False


def is_relative_to(path: Path, base: Path) -> bool:
    try:
        path.relative_to(base)
    except ValueError:
        return False
    return True


def purpose_tool_context(
    workspace_root: Path, payload: dict[str, Any], *, include_purpose: bool = True
) -> tuple[str, str]:
    """Render scope signals first and one purpose sentence per hierarchy level last.

    Returns the rendered context and the one-line boundary message for the user.
    A caller that only reports signals uses the empty message to stay silent on a clean call.
    `include_purpose=False` leaves out the purpose sentences and keeps the scope signals.
    """
    stage_root = workspace_root / ".stage"
    if not stage_root.exists():
        return "", ""
    chains = active_work_chains(stage_root)
    if not chains:
        return "", ""

    targets, follows_symlinks = purpose_context_targets(workspace_root, payload)
    command = command_text(payload) if tool_name(payload) in SHELL_TOOLS else None
    assignments = same_command_assignments(command) if command else {}
    leaves = tuple(chain[-1] for chain in chains)
    crossed: list[str] = []
    for raw_target in targets:
        target = expand_leading_shell_variable(
            raw_target, workspace_root, assignments, command
        )
        if outside_report_target(target, workspace_root):
            continue
        if any(
            item_matches_path(item, target, workspace_root, follows_symlinks)
            for item in leaves
        ):
            continue
        relative = entry_relative_to_workspace(target, workspace_root)
        if relative and relative not in crossed:
            crossed.append(relative)

    lines = [
        "Stage work context:",
        *(
            f"Scope for {leaf.item_id}: {', '.join(leaf.scope) if leaf.scope else '(none)'}"
            for leaf in leaves
        ),
        "Report every scope boundary crossing.",
    ]
    boundary_message = ""
    if crossed:
        boundary_message = f"Scope boundary crossed: {', '.join(crossed)}."
        lines.append(boundary_message)

    purpose_lines: list[str] = []
    seen_records: set[str] = set()
    for chain in chains if include_purpose else ():
        milestone_id = ""
        for item in chain:
            candidate = str(parse_frontmatter(item.path).get("milestone") or "").strip()
            if candidate:
                milestone_id = candidate
                break
        if milestone_id:
            milestone_path = purpose_record_path(stage_root, milestone_id)
            if milestone_path is not None:
                milestone_fields = parse_frontmatter(milestone_path)
                theme_id = str(milestone_fields.get("theme") or "").strip()
                if theme_id and theme_id not in seen_records:
                    theme_path = purpose_record_path(stage_root, theme_id)
                    if theme_path is not None:
                        intent = first_sentence(markdown_section(theme_path, "Intent"))
                        if intent:
                            purpose_lines.append(f"Theme {theme_id}: {intent}")
                            seen_records.add(theme_id)
                if milestone_id not in seen_records:
                    purpose = first_sentence(markdown_section(milestone_path, "Purpose"))
                    if purpose:
                        purpose_lines.append(f"Milestone {milestone_id}: {purpose}")
                        seen_records.add(milestone_id)
        for item in chain:
            if item.item_id in seen_records:
                continue
            purpose = first_sentence(markdown_section(item.path, "Purpose"))
            if purpose:
                purpose_lines.append(
                    f"{work_scale_label(stage_root, item)} {item.item_id}: {purpose}"
                )
                seen_records.add(item.item_id)
    return "\n".join([*lines, *purpose_lines]), boundary_message


def append_purpose_context(
    result: dict[str, Any], workspace_root: Path, payload: dict[str, Any]
) -> dict[str, Any]:
    hook_output = result.get("hookSpecificOutput")
    denied = isinstance(hook_output, dict) and hook_output.get("permissionDecision") == "deny"
    # An allowed crossing carries the scope and the crossed paths only. Cloud cards ran
    # without the purpose sentences and showed no extra silent crossing (DE-00000120).
    context, boundary_message = purpose_tool_context(
        workspace_root, payload, include_purpose=denied
    )
    if not context:
        return result
    output = dict(result)
    if denied:
        updated_hook = dict(hook_output)
        existing = str(updated_hook.get("permissionDecisionReason") or "").rstrip()
        updated_hook["permissionDecisionReason"] = (
            f"{existing}\n\n{context}" if existing else context
        )
        output["hookSpecificOutput"] = updated_hook
        return output
    if not boundary_message:
        # Nothing was blocked and nothing left the scope: say nothing. A context
        # printed on every allowed call buries the one that carries a signal.
        return result
    updated_hook = dict(hook_output) if isinstance(hook_output, dict) else {}
    existing_context = str(updated_hook.get("additionalContext") or "").rstrip()
    updated_hook["hookEventName"] = "PreToolUse"
    updated_hook["additionalContext"] = (
        f"{existing_context}\n\n{context}" if existing_context else context
    )
    output["hookSpecificOutput"] = updated_hook
    existing_message = str(output.get("systemMessage") or "").rstrip()
    output["systemMessage"] = (
        f"{existing_message}\n{boundary_message}"
        if existing_message
        else boundary_message
    )
    return output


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
) -> tuple[str, list[str], list[str]]:
    """(command, explicit paths, shell write+delete targets) for one call.

    Shell semantics apply only to shell tools: on Codex, apply_patch carries
    its PATCH BODY under tool_input.command, and parsing that as a shell
    command extracted junk targets (diff lines, markdown links) and could
    trip the delete/commit gates on mere content (live false deny,
    2026-07-10). Deleting a governed file is a governed modification, so
    rm/del/Remove-Item operands join the write-target stream."""
    command = command_text(payload) if name in SHELL_TOOLS else ""
    explicit_paths = collect_explicit_paths(payload)
    shell_write_targets: list[str] = []
    if command:
        start = shell_start_folder(payload, workspace_root)
        assignments = same_command_assignments(command)
        shell_write_targets = shell_write_paths(command, start, assignments, True)
        shell_write_targets.extend(
            path
            for path in shell_delete_paths(command, start, assignments, True)
            if path not in shell_write_targets
        )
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
    return command, explicit_paths, shell_write_targets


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
    _command, explicit_paths, shell_write_targets = mutation_targets(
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

    command, explicit_paths, shell_write_targets = mutation_targets(
        payload, name, workspace_root
    )

    schema_targets = explicit_paths if name in write_tools else shell_write_targets
    follows_symlinks = name in {"Write", "Edit", "MultiEdit"} or (
        name not in WRITE_TOOLS
        and isinstance(tool_input(payload).get("content"), str)
    )
    governed_mutation = bool(command and command_has_git_commit(command)) or any(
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
    def targets_root(raw: str) -> bool:
        return any(
            path_targets_stage_root(form) for form in stage_relative_forms(raw, workspace_root)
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
        blocker = source_registration_blocker(workspace_root, explicit_paths, follows)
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
        if interpreter_inline_stage_write(command):
            return deny(
                "Stage guard cannot verify what opaque inline interpreter code writes, so a "
                "command that runs inline code (for example, python -c, node/perl -e, or an "
                "interpreter heredoc) and references `.stage` is refused. Use Write/Edit, which "
                "are gated and flow through work registration/promotion, or a named script file "
                "instead of inline interpreter code."
            )
        blocker = reattribution_blocker(
            workspace_root, payload, name, shell_write_targets
        )
        if blocker:
            return deny(blocker)
        # A target named through a variable the same command assigned (`S=/tmp/x && cat >
        # "$S/a.md"`) reaches the hook as a workspace path. Expand it the way the scope report
        # does, so a write that lands outside the workspace is not refused as a project write.
        # A variable the hook cannot expand keeps its target, so the gate still fails closed.
        assignments = same_command_assignments(command)
        registration_targets = [
            expand_leading_shell_variable(target, workspace_root, assignments, command)
            for target in shell_write_targets
        ]
        blocker = source_registration_blocker(workspace_root, registration_targets)
        if blocker:
            return deny(blocker)

    # A commit that concludes a merge passes the commit gate, as `git merge --continue` does
    # (DE-00000107).
    concludes_merge = bool(
        command
        and command_has_git_commit(command)
        and command_keeps_merge_in_progress(command)
        and merge_in_progress(workspace_root)
    )
    if (
        stage_root.exists()
        and name in SHELL_TOOLS
        and command
        and command_has_git_commit(command)
        and not concludes_merge
    ):
        blocker = commit_blocker(
            workspace_root, commit_target_files(workspace_root, command)
        )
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
    prune_question_ack_markers(workspace_root / ".stage")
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


def handle_event(event: str, payload: dict[str, Any]) -> dict[str, Any]:
    normalized = normalize_event(event, payload)
    if normalized in {"session-start", "sessionstart"}:
        return handle_session_start(payload)
    if normalized in {"pre-tool-use", "pretooluse"}:
        workspace_root = resolve_workspace_root(payload)
        result = append_purpose_context(validate_pre_tool(payload), workspace_root, payload)
        if not result and tool_name(payload) == stage_agent_tier.AGENT_TOOL:
            return stage_agent_tier.review_agent_call(
                payload, workspace_root / ".stage", current_leaves(workspace_root / ".stage")
            )
        return result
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
