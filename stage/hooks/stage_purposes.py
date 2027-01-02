"""The long-term purposes a project lists for its cards: the one reader of `purposes`.

A project that sets `"purposes": ".stage/purposes.md"` in `.stage/settings.json` names there what
its work is for, one heading and one or two lines each:

    ## Readers find an answer fast

    A reader opens the page and sees the answer first.

    ## Keep what works working (maintenance)

    What worked yesterday works today.

Each new card then names one of them in `serves:`. `(maintenance)` marks the one that a card
registered with `--maintenance` takes; the mark is not part of the name. With no setting, or an
empty one, nothing here applies.
"""

# The hook must run wherever `python3` points on a host machine (3.9+).
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Mapping

_HOOKS_DIR = str(Path(__file__).resolve().parent)
if _HOOKS_DIR not in sys.path:
    sys.path.insert(0, _HOOKS_DIR)

from stage_paths import read_settings  # noqa: E402
from stage_runtime_paths import real_path  # noqa: E402
from stage_work import parse_frontmatter, parse_yaml_string  # noqa: E402

PURPOSES_KEY = "purposes"
SERVES_FIELD = "serves"
MAINTENANCE_MARK = "(maintenance)"
# Lines under a heading that a session reads with a card.
PURPOSE_TEXT_LINES = 2


@dataclass(frozen=True)
class Purposes:
    """The listed purposes, or why the list gives no usable names."""

    path: str = ""
    texts: Mapping[str, str] = field(default_factory=dict)
    maintenance: str = ""
    problem: str = ""


def purpose_name(text: str) -> str:
    """The name in a heading or an argument, without the maintenance mark."""

    name = " ".join(text.split())
    if name.lower().endswith(MAINTENANCE_MARK):
        name = name[: -len(MAINTENANCE_MARK)].rstrip()
    return name


def _parse(path: str, text: str) -> Purposes:
    found: list[tuple[str, list[str]]] = []
    maintenance: list[str] = []
    in_code = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            continue
        heading = None if in_code else re.match(r"##(?!\S)[ \t]*(.*?)(?:[ \t]+#+)?[ \t]*$", line)
        if heading is not None:
            name = purpose_name(heading.group(1))
            found.append((name, []))
            if heading.group(1).lower().endswith(MAINTENANCE_MARK):
                maintenance.append(name)
        elif found and line.strip() and len(found[-1][1]) < PURPOSE_TEXT_LINES:
            found[-1][1].append(line.strip())
    names = [name for name, _lines in found]
    problem = ""
    if not names:
        problem = "has no `## <name>` heading"
    elif any(
        not name or re.fullmatch(r"\[.*\]", name) or parse_yaml_string(name) != name
        for name in names
    ):
        problem = "has a heading with no name, or with a name in quotes or brackets"
    elif len(set(names)) != len(names):
        problem = "has the same heading twice"
    elif len(maintenance) > 1:
        problem = f"marks more than one heading with `{MAINTENANCE_MARK}`"
    return Purposes(
        path,
        {name: " ".join(lines) for name, lines in found},
        maintenance[0] if maintenance else "",
        problem and f"the purposes file `{path}` {problem}",
    )


def load_purposes(stage_root: Path) -> Purposes | None:
    """The project's long-term purposes, or None when it sets none."""

    settings_path, data, error = read_settings(stage_root)
    value = data.get(PURPOSES_KEY) if error is None and isinstance(data, dict) else None
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        return Purposes(problem=f"{settings_path.name} `purposes` must be the path of a file")
    project = real_path(stage_root.parent)
    target = real_path(project / value)
    if project not in target.parents:
        return Purposes(
            value, problem=f"{settings_path.name} `purposes` names a path outside the project: `{value}`"
        )
    try:
        return _parse(value, target.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return Purposes(value, problem=f"the purposes file `{value}` cannot be read")


def card_purpose(purposes: Purposes | None, paths: Iterable[Path]) -> str:
    """The name and text of the long-term purpose in the first of these cards that names one."""

    for path in paths if purposes is not None else ():
        name = purpose_name(str(parse_frontmatter(path).get(SERVES_FIELD) or ""))
        if name:
            text = purposes.texts.get(name)
            return f"Long-term purpose {name}: {text}" if text else ""
    return ""
