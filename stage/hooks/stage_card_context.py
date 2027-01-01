# The hook must run wherever `python3` points on a host machine (3.9+), so this
# module keeps the same annotation-laziness contract as stage_guard.py.
"""What a session reads about the card it works under: the scope and why the work exists.

A session gets one card's text once, and again when that text changed. Which text a session has
seen is kept in `.stage/.runtime/card-context/<session_id>`.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Iterable

_HOOKS_DIR = str(Path(__file__).resolve().parent)
if _HOOKS_DIR not in sys.path:
    sys.path.insert(0, _HOOKS_DIR)

from stage_paths import ACTIVE_TOPOLOGY_V4, active_topology  # noqa: E402
import stage_topology  # noqa: E402
from stage_purposes import SERVES_FIELD, load_purposes, purpose_name  # noqa: E402
from stage_record_paths import work_record_scale  # noqa: E402
from stage_runtime import CARD_CONTEXT_DIR  # noqa: E402
from stage_runtime_paths import is_plain_file, is_writable_slot, runtime_dir  # noqa: E402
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


def purpose_lines(stage_root: Path, chain: tuple[WorkItem, ...]) -> list[str]:
    """One purpose per level, from the theme or the long-term purpose down to the card itself."""

    def named(field: str) -> str:
        values = (str(parse_frontmatter(item.path).get(field) or "").strip() for item in chain)
        return next((value for value in values if value), "")

    lines: list[str] = []
    purposes = load_purposes(stage_root)
    if purposes is not None:
        name = purpose_name(named(SERVES_FIELD))
        if purposes.texts.get(name):
            lines.append(f"Long-term purpose {name}: {purposes.texts[name]}")
    milestone_id = named("milestone") if purposes is None else ""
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

    With nowhere to record it, nothing is given: repeating it on every call is what this avoids.
    """

    folder = runtime_dir(stage_root, CARD_CONTEXT_DIR, create=True)
    if folder is None:
        return []
    marker = folder / session
    if not is_writable_slot(marker):
        return []
    seen: dict[str, str] = {}
    if is_plain_file(marker):
        try:
            loaded = json.loads(marker.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            loaded = {}
        seen = loaded if isinstance(loaded, dict) else {}
    digests = {
        key: hashlib.sha256(text.encode("utf-8")).hexdigest()[:16] for key, text in texts.items()
    }
    unseen = [key for key, digest in digests.items() if seen.get(key) != digest]
    try:
        if unseen:
            # Two calls at once may both give a text; neither may read half a file.
            staged = folder / f"{session}.{os.getpid()}.tmp"
            staged.write_text(json.dumps({**seen, **digests}), encoding="utf-8")
            os.replace(staged, marker)
        else:
            os.utime(marker)  # a session at work keeps its record when old ones are pruned
    except OSError:
        return []
    return unseen


def card_context(workspace_root: Path, session: str, targets: Iterable[str] = ()) -> str:
    """The scope and purposes of the cards a call falls under, or "" when already given.

    The cards are the driver's selected one, else the active leaves whose scope holds a target,
    else every active leaf.
    """

    stage_root = workspace_root / ".stage"
    if not stage_root.is_dir():
        return ""
    chains = active_work_chains(stage_root)
    if len(chains) > 1:
        paths = list(targets)
        chains = (
            tuple(
                chain
                for chain in chains
                if any(item_matches_path(chain[-1], path, workspace_root) for path in paths)
            )
            or chains
        )
    if not chains:
        return ""
    if len(chains) > CARD_CONTEXT_MAX_CARDS:
        folder = stage_topology.card_location_for_status("active")
        text = (
            f"Stage work context: more than {CARD_CONTEXT_MAX_CARDS} open cards may cover this "
            f"work. Read the one you work under in `.stage/{folder}/`, and report every scope "
            "boundary crossing."
        )
        return text if _unseen(stage_root, session, {"*": text}) else ""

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
