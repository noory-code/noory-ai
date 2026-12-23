"""Reading JSON a model wrote.

A model does not always follow the output format it was given: it adds a second
code block, omits the fence, writes null or one string where a list belongs, or a
number as text. These helpers turn such output into the types the engine uses.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from typing import Any

_FENCE = re.compile(r"```(?:json)?\s*(?=\{)", re.IGNORECASE)


def extract_json_object(output: str, expected_keys: Iterable[str]) -> dict[str, Any] | None:
    """Return the JSON object in the output's code blocks, or None.

    With several blocks, the last one that has any of expected_keys wins, because
    the answer comes after whatever the model quoted on the way. The object is parsed
    from its opening brace, so a ``` inside a string does not cut it short.
    """
    decoder = json.JSONDecoder()
    found: list[dict[str, Any]] = []
    pos = 0
    while match := _FENCE.search(output, pos):
        pos = match.end()
        try:
            data, pos = decoder.raw_decode(output, pos)
        except (ValueError, RecursionError):
            continue
        found.append(data)

    if not found:
        text = output.strip()
        if not text.startswith("{"):
            return None
        try:
            return dict(decoder.raw_decode(text)[0])
        except (ValueError, RecursionError):
            return None

    keys = set(expected_keys)
    return next((d for d in reversed(found) if keys & d.keys()), found[-1])


def as_list(value: Any) -> list[Any]:
    """A list as is, null as empty, a single value as a one-item list."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def as_text(value: Any) -> str:
    """A string as is, null as empty, a list or object as its values joined."""
    if value is None:
        return ""
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return ", ".join(text for v in value if (text := as_text(v)))
    return str(value)
