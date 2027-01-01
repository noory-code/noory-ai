# The hook must run wherever `python3` points on a host machine (3.9+), so this
# module keeps the same annotation-laziness contract as stage_guard.py.
"""What a session reads about the card it works under: the scope and why the work exists.

A session gets one card's text once, and again when that text changed. Which text a session has
seen is kept in `.stage/.runtime/card-context/<session_id>--<card id>`.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path
from typing import Iterable

_HOOKS_DIR = str(Path(__file__).resolve().parent)
if _HOOKS_DIR not in sys.path:
    sys.path.insert(0, _HOOKS_DIR)

from stage_paths import (  # noqa: E402
    ACTIVE_TOPOLOGY_V4,
    active_topology,
    entry_relative_to_workspace,
    is_source_path,
)
import stage_topology  # noqa: E402
from stage_purposes import card_purpose, load_purposes  # noqa: E402
from stage_record_paths import work_record_scale  # noqa: E402
from stage_runtime import CARD_CONTEXT_DIR, runtime_slot_name  # noqa: E402
from stage_runtime_paths import (  # noqa: E402
    is_plain_file,
    is_writable_slot,
    real_path,
    runtime_dir,
)
from stage_work import (  # noqa: E402
    WorkItem,
    item_matches_path,
    load_work_items,
    parse_frontmatter,
)

# With more candidate cards than this, the text names the folder instead of the cards.
CARD_CONTEXT_MAX_CARDS = 3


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
            if selected_path and real_path(item.path) == real_path(os.path.expanduser(selected_path))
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


def purpose_lines(stage_root: Path, chain: tuple[WorkItem, ...]) -> list[str]:
    """One purpose per level, from the theme or the long-term purpose down to the card itself."""

    purposes = load_purposes(stage_root)
    # An action can serve another purpose than its story, so the nearest card decides.
    own = card_purpose(purposes, (item.path for item in reversed(chain)))
    lines = [own] if own else []
    milestones = (str(parse_frontmatter(item.path).get("milestone") or "") for item in chain)
    milestone_id = next(filter(None, map(str.strip, milestones)), "") if purposes is None else ""
    milestone_path = purpose_record_path(stage_root, milestone_id) if milestone_id else None
    if milestone_path is not None:
        theme_id = str(parse_frontmatter(milestone_path).get("theme") or "").strip()
        theme_path = purpose_record_path(stage_root, theme_id) if theme_id else None
        if theme_path is not None:
            intent = first_sentence(markdown_section(theme_path, "Intent"))
            if intent:
                lines.append(f"Theme {theme_id}: {intent}")
        purpose = first_sentence(markdown_section(milestone_path, "Purpose"))
        if purpose:
            lines.append(f"Milestone {milestone_id}: {purpose}")
    for item in chain:
        purpose = first_sentence(markdown_section(item.path, "Purpose"))
        if purpose:
            lines.append(f"{work_scale_label(stage_root, item)} {item.item_id}: {purpose}")
    return lines


def _unseen(stage_root: Path, session: str, texts: dict[str, str]) -> list[str]:
    """The keys whose text this session has not been given, recording that it now has.

    Each key has its own file, so calls for different cards at once do not undo each other.
    With nowhere to record it, nothing is given: repeating it on every call is what this avoids.
    """

    folder = runtime_dir(stage_root, CARD_CONTEXT_DIR, create=True)
    unseen: list[str] = []
    for key, text in texts.items() if folder is not None else ():
        marker = folder / f"{session}--{runtime_slot_name(key)}"
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        try:
            if is_plain_file(marker) and marker.read_text(encoding="utf-8") == digest:
                os.utime(marker)  # a session at work keeps its record when old ones are pruned
            elif is_writable_slot(marker):
                marker.write_text(digest, encoding="utf-8")
                unseen.append(key)
        except (OSError, ValueError):
            continue
    return unseen


def _covering(
    chains: tuple[tuple[WorkItem, ...], ...], paths: Iterable[str], workspace_root: Path
) -> tuple[tuple[WorkItem, ...], ...]:
    """The leaves these paths fall under. A card's own file is that card's alone, so the file of
    a card with open children brings none of them."""

    owners = {
        entry_relative_to_workspace(str(item.path), workspace_root): item.path
        for item in load_work_items(workspace_root / ".stage")
    }
    targets = [
        (path, owners.get(entry_relative_to_workspace(path, workspace_root))) for path in paths
    ]
    return tuple(
        chain
        for chain in chains
        if any(
            owner == chain[-1].path if owner else item_matches_path(chain[-1], path, workspace_root)
            for path, owner in targets
        )
    )


def card_context(workspace_root: Path, session: str, targets: Iterable[str] = ()) -> str:
    """The scope and purposes of the cards a call falls under, or "" when already given.

    The cards are the driver's selected one or the only active leaf, else the active leaves a
    target falls under. When none does, a governed file brings one line and no card.
    """

    stage_root = workspace_root / ".stage"
    if not stage_root.is_dir():
        return ""
    chains = active_work_chains(stage_root)
    found = ""
    if len(chains) > 1:
        paths = list(targets)
        chains = _covering(chains, paths, workspace_root)
        if len(chains) > CARD_CONTEXT_MAX_CARDS:
            found = f"more than {CARD_CONTEXT_MAX_CARDS} open cards may cover"
        elif not chains and any(is_source_path(path, workspace_root) for path in paths):
            found = "no open card's scope covers"
    if found:
        folder = stage_topology.card_location_for_status("active")
        text = (
            f"Stage work context: {found} this work. Read the one you work under in "
            f"`.stage/{folder}/`, and report every scope boundary crossing."
        )
        return text if _unseen(stage_root, session, {"*" if chains else "none": text}) else ""
    if not chains:
        return ""

    scopes = {
        chain[-1].item_id: f"Scope for {chain[-1].item_id}: {', '.join(chain[-1].scope) or '(none)'}"
        for chain in chains
    }
    purposes = {chain[-1].item_id: purpose_lines(stage_root, chain) for chain in chains}
    unseen = _unseen(
        stage_root, session, {key: "\n".join([scopes[key], *purposes[key]]) for key in scopes}
    )
    if not unseen:
        return ""
    return "\n".join(
        [
            "Stage work context:",
            *(scopes[key] for key in unseen),
            "Report every scope boundary crossing.",
            *dict.fromkeys(line for key in unseen for line in purposes[key]),
        ]
    )
