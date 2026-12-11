"""Count the lines of archived Stage cards and their retrospectives at one commit.

A card is a folder named `W-<8 digits>` under `.stage/official/work/archive/items/`, at any
depth. Its size is the number of newline characters in the `.md` files directly inside that
folder, which is what `cat <folder>/*.md | wc -l` prints. Its retrospective is the file its
`retrospective_ref` names. Everything is read from git objects, so the working tree does not
change the numbers.

Usage:
    python3 .stage/research/card-document-lines/measure.py --rev 591b076a --first 353 --last 362
    python3 .stage/research/card-document-lines/measure.py --rev <commit> --registered-after ee8eee7a
    python3 .stage/research/card-document-lines/measure.py --rev <commit> --first 443 --top-level-only
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import PurePosixPath
from typing import Any

ITEMS = ".stage/official/work/archive/items"
RETROSPECTIVES = ".stage/official/work/archive/retrospectives"
CARD_DIR = re.compile(r"^W-\d{8}$")


def git(*args: str) -> bytes:
    done = subprocess.run(["git", *args], capture_output=True, check=False)
    if done.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {done.stderr.decode('utf-8', 'replace')}")
    return done.stdout


def blob(rev: str, path: str) -> bytes | None:
    done = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, check=False)
    return done.stdout if done.returncode == 0 else None


def frontmatter(text: str) -> dict[str, str]:
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    return dict(re.findall(r"^(\w+):[ ]*(.*)$", parts[1], re.M))


def registered_at(rev: str, card: str) -> int:
    """Committer time of the oldest commit that added a file to this card's folder."""
    out = git(
        "log", rev, "--no-renames", "--diff-filter=A", "--format=%ct", "--",
        f":(glob).stage/**/{card}/*.md",
        f":(glob).stage/**/{card}.md",
    ).split()
    if not out:
        sys.exit(f"no commit adds a file to {card}")
    return min(int(value) for value in out)


def cards(rev: str, top_level_only: bool) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    listing = git("ls-tree", "-r", "--name-only", rev, "--", ITEMS).decode("utf-8")
    for line in listing.splitlines():
        path = PurePosixPath(line)
        if path.suffix != ".md" or not CARD_DIR.match(path.parent.name):
            continue
        if top_level_only and CARD_DIR.match(path.parent.parent.name):
            continue
        found.setdefault(path.parent.name, []).append(line)
    return found


def measure(rev: str, card: str, paths: list[str]) -> dict[str, Any]:
    lines = 0
    meta: dict[str, str] = {}
    level = ""
    for path in sorted(paths):
        data = blob(rev, path) or b""
        lines += data.count(b"\n")
        fields = frontmatter(data.decode("utf-8"))
        if fields.get("id") == card:
            meta = fields
            level = PurePosixPath(path).stem.lstrip("_")
    ref = meta.get("retrospective_ref", "").strip()
    retro = blob(rev, f"{RETROSPECTIVES}/{ref}.md") if ref else None
    return {
        "card": card,
        "level": level,
        "kind": meta.get("kind", ""),
        "disposition": meta.get("terminal_disposition", "").strip() or "-",
        "lines": lines,
        "retro": ref,
        "retro_lines": retro.count(b"\n") if retro is not None else None,
    }


def span(rows: list[dict[str, Any]], key: str, name: str) -> str:
    have = [row for row in rows if row[key] is not None]
    if not have:
        return "-"
    low = min(have, key=lambda row: row[key])
    high = max(have, key=lambda row: row[key])
    return f"{low[key]}~{high[key]} ({low[name]}, {high[name]})"


def main() -> None:
    parser = argparse.ArgumentParser(description="Count the lines of archived Stage cards.")
    parser.add_argument("--rev", required=True, help="commit whose archive is measured")
    parser.add_argument("--first", type=int, help="lowest card number to include")
    parser.add_argument("--last", type=int, help="highest card number to include")
    parser.add_argument(
        "--registered-after",
        help="include only cards whose first commit is newer than this commit (committer time)",
    )
    parser.add_argument(
        "--top-level-only",
        action="store_true",
        help="leave out a card whose folder is inside another card's folder",
    )
    args = parser.parse_args()

    after = None
    if args.registered_after:
        after = int(git("log", "-1", "--format=%ct", args.registered_after))
    rows = []
    for card, paths in sorted(cards(args.rev, args.top_level_only).items()):
        number = int(card[2:])
        if args.first is not None and number < args.first:
            continue
        if args.last is not None and number > args.last:
            continue
        if after is not None and registered_at(args.rev, card) <= after:
            continue
        rows.append(measure(args.rev, card, paths))

    print("| card | level | kind | closed as | card lines | retrospective | retrospective lines |")
    print("|---|---|---|---|---|---|---|")
    for row in rows:
        retro_lines = "-" if row["retro_lines"] is None else row["retro_lines"]
        print(
            f"| {row['card']} | {row['level']} | {row['kind']} | {row['disposition']} "
            f"| {row['lines']} | {row['retro'] or '-'} | {retro_lines} |"
        )
    print()
    print("| group | cards | card lines (smallest, largest) | retrospective lines (smallest, largest) |")
    print("|---|---|---|---|")
    groups = [("all", rows)]
    for kind in sorted({str(row["kind"]) for row in rows}):
        groups.append((f"kind {kind}", [row for row in rows if row["kind"] == kind]))
    for name, group in groups:
        print(
            f"| {name} | {len(group)} | {span(group, 'lines', 'card')} "
            f"| {span(group, 'retro_lines', 'retro')} |"
        )


if __name__ == "__main__":
    main()
