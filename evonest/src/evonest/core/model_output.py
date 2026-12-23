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

_FENCE = re.compile(r"```(?:json[c5]?)?\s*(?=\{)", re.IGNORECASE)
# Without a fence, an object starts on its own line, whatever prose stands above it
_BARE = re.compile(r"^[ \t]*(?=\{)", re.MULTILINE)


def extract_json_object(output: str, expected_keys: Iterable[str]) -> dict[str, Any] | None:
    """Return the JSON object in the output's code blocks, or in its text, or None.

    With several objects, the last one that has any of expected_keys wins, because
    the answer comes after whatever the model quoted on the way. The object is parsed
    from its opening brace, so a ``` inside a string does not cut it short.
    """
    keys = set(expected_keys)
    fenced = _objects(_FENCE, output)
    # In a truncated answer the bare objects are parts of it, which never have the keys
    for data in reversed(fenced or _objects(_BARE, output)):
        if keys & data.keys():
            return data
    return fenced[-1] if fenced else None


def clean_text(text: str) -> str:
    """Drop what a JSON escape can hold and a file, a command line, or a terminal cannot.

    That is half of a surrogate pair (an emoji cut in two) and control characters such as NUL.
    """
    text = text.encode("utf-8", errors="replace").decode("utf-8")
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)


def _clean(value: Any) -> Any:
    if isinstance(value, str):
        return clean_text(value)
    if isinstance(value, list):
        return [_clean(v) for v in value]
    if isinstance(value, dict):
        return {clean_text(k): _clean(v) for k, v in value.items()}
    return value


def _objects(start: re.Pattern[str], output: str) -> list[dict[str, Any]]:
    """Return every JSON object that begins right after a match of start."""
    decoder = json.JSONDecoder()
    found: list[dict[str, Any]] = []
    pos = 0
    while match := start.search(output, pos):
        pos = match.end() + 1
        try:
            data, pos = decoder.raw_decode(output, match.end())
        except (ValueError, RecursionError):
            continue
        found.append(_clean(data))
    return found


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
