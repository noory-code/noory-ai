"""Checks the text inside the Pencil library that every new app is started from.

Run from the repository root: python3 -m unittest discover -s pencil_m3_flutter/tests -q
"""

from __future__ import annotations

import json
import re
import unittest
from collections.abc import Iterator
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
LIBRARY = PLUGIN_ROOT / "pencil" / "material-design-guide.lib.pen"
# Hangul jamo, compatibility jamo, extended jamo and syllables
KOREAN = re.compile("[\u1100-\u11ff\u3130-\u318f\ua960-\ua97f\uac00-\ud7ff]")


def strings(node: object, owner: str = "") -> Iterator[tuple[str, str]]:
    """Every key and string value, each with the id of the closest node."""
    if isinstance(node, dict):
        owner = str(node.get("id", owner))
        for key, value in node.items():
            yield owner, key
            yield from strings(value, owner)
    elif isinstance(node, list):
        for value in node:
            yield from strings(value, owner)
    elif isinstance(node, str):
        yield owner, node


class LibraryTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.strings = list(strings(json.loads(LIBRARY.read_text(encoding="utf-8"))))

    def test_library_holds_no_korean_text(self) -> None:
        self.assertGreater(len(self.strings), 1000)
        self.assertEqual([s for s in self.strings if KOREAN.search(s[1])], [])


if __name__ == "__main__":
    unittest.main()
