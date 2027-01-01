#!/usr/bin/env python3
"""PostToolUse hook: report a new commit that adds a text-mode call without `encoding`.

Called as `encoding_notice.py --host claude|codex|agy` with the hook JSON on stdin.
It only reads the repository and never blocks. Anything it cannot understand is silence.
"""
from __future__ import annotations

import ast
import io
import json
import os
import re
import subprocess
import sys
import time
import tokenize
import warnings
from pathlib import Path
from typing import Optional

MARKER = "decodes with the locale on purpose"
SUBPROCESS_CALLS = {"run", "Popen", "check_output", "check_call", "call"}
COMMIT_COMMAND = re.compile(r"\bgit\b.*\bcommit\b", re.DOTALL)
NAMED_DIRECTORY = re.compile(r"""(?:\bcd|(?<!\S)-C)[ \t]+(?:"([^"]*)"|'([^']*)'|([^\s;&|()<>]+))""")
MAX_AGE = 60
MAX_FILES = 200
MAX_REPORTED = 5
GIT_TIMEOUT = 5


def git(directory: Path, *args: str) -> Optional[str]:
    """The output of one git call, or None when git reports a failure."""

    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env["GIT_NO_LAZY_FETCH"] = "1"  # a partial clone would download files
    done = subprocess.run(
        ["git", *args],
        cwd=directory,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=GIT_TIMEOUT,
    )
    return done.stdout if done.returncode == 0 else None


def repository(directory: Path) -> Optional[tuple[Path, Path]]:
    """(common git directory, worktree top) of `directory`."""

    query = ("rev-parse", "--path-format=absolute", "--git-common-dir", "--show-toplevel")
    out = git(directory, *query)
    if out is None:
        return None
    common, top = out.splitlines()
    return Path(common).resolve(), Path(top).resolve()


def worktrees(command: str, cwd: Path) -> list[Path]:
    """Worktrees of this repository that the command may have committed in."""

    own = repository(Path(__file__).resolve().parent)
    if own is None:
        return []
    candidates = [cwd]
    for match in NAMED_DIRECTORY.finditer(command):
        name = next(group for group in match.groups() if group is not None)
        candidates.append(cwd / Path(name).expanduser())
    tops: dict[Path, None] = {}
    for candidate in dict.fromkeys(candidates):
        found = repository(candidate) if candidate.is_dir() else None
        if found and found[0] == own[0]:
            tops[found[1]] = None
    return list(tops)


def new_commit(top: Path) -> Optional[str]:
    """The short id of HEAD when it was just committed and is not a merge."""

    log = ("-c", "log.showSignature=false", "log", "-1", "--format=%ct %h %P", "HEAD")
    fields = (git(top, *log) or "").split()
    if len(fields) < 2 or len(fields) > 3 or not 0 <= time.time() - int(fields[0]) <= MAX_AGE:
        return None
    return fields[1]


def added_lines(top: Path) -> dict[str, set[int]]:
    """The line numbers HEAD adds to each Python file."""

    patch = git(
        top, "-c", "core.quotePath=false", "-c", "diff.interHunkContext=0", "diff-tree",
        "--root", "--no-commit-id", "-r", "-p", "-U0", "-M", "--no-ext-diff", "--no-textconv",
        "--no-color", "HEAD", "--", "*.py",
    )
    added: dict[str, set[int]] = {}
    path, number = "", 0  # number is 0 while in the header of a file
    for line in (patch or "").split("\n"):
        if line.startswith("diff --git "):
            path, number = "", 0
        elif line.startswith("@@ "):
            number = int(line.split("+", 1)[1].split()[0].split(",")[0])
        elif number and line.startswith("+"):
            if path:
                added.setdefault(path, set()).add(number)
            number += 1
        elif not number and line.startswith("+++ b/"):
            path = line[6:].rstrip("\t")  # git ends a name that has a space with a tab
    return added


def lacks_encoding(node: ast.Call, own_open: bool, imported: set[str]) -> bool:
    keywords = {keyword.arg: keyword.value for keyword in node.keywords}
    if None in keywords or "encoding" in keywords:  # None is **kwargs
        return False
    if any(isinstance(arg, ast.Starred) for arg in node.args):
        return False
    func = node.func
    name, owner = "", ""
    if isinstance(func, ast.Attribute):
        name = func.attr
        owner = func.value.id if isinstance(func.value, ast.Name) else ""
        if name == "read_text":
            return not node.args
        if name == "write_text":
            return len(node.args) < 2
    elif isinstance(func, ast.Name):
        name = func.id
    if name == "open" and (owner == "io" or (isinstance(func, ast.Name) and not own_open)):
        mode = node.args[1] if len(node.args) > 1 else keywords.get("mode")
        text_mode = mode is None or (
            isinstance(mode, ast.Constant) and isinstance(mode.value, str) and "b" not in mode.value
        )
        return text_mode and len(node.args) < 4
    if not (owner == "subprocess" and name in SUBPROCESS_CALLS):
        if not (isinstance(func, ast.Name) and name in imported):
            return False
    errors = keywords.get("errors")
    if errors is not None and not (isinstance(errors, ast.Constant) and errors.value is None):
        return True
    flags = (keywords.get("text"), keywords.get("universal_newlines"))
    return any(isinstance(flag, ast.Constant) and flag.value is True for flag in flags)


def bad_lines(source: str, added: set[int]) -> list[int]:
    """First lines of the offending calls that touch an added line."""

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # a warning would print the checked source
        nodes = list(ast.walk(ast.parse(source)))
    marked = {
        token.start[0]
        for token in tokenize.generate_tokens(io.StringIO(source).readline)
        if token.type == tokenize.COMMENT and MARKER in token.string
    }
    imported: set[str] = set()
    own_open = False
    for node in nodes:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            own_open = own_open or any((a.asname or a.name) == "open" for a in node.names)
            if isinstance(node, ast.ImportFrom) and node.module == "subprocess":
                calls = (a for a in node.names if a.name in SUBPROCESS_CALLS)
                imported.update(a.asname or a.name for a in calls)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            own_open = own_open or node.name == "open"
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            own_open = own_open or node.id == "open"
    found: list[int] = []
    for node in nodes:
        if isinstance(node, ast.Call) and lacks_encoding(node, own_open, imported):
            span = set(range(node.lineno, (node.end_lineno or node.lineno) + 1))
            if span & added and not span & marked:
                found.append(node.lineno)
    return sorted(found)


def violations(top: Path) -> list[str]:
    """`path:line` for every offending call that HEAD adds."""

    found: list[str] = []
    for path, added in list(added_lines(top).items())[:MAX_FILES]:
        source = git(top, "cat-file", "blob", f"HEAD:{path}")
        try:
            numbers = bad_lines((source or "").lstrip("\ufeff"), added)
        except (SyntaxError, ValueError, tokenize.TokenError):
            continue
        found.extend(f"{path}:{number}" for number in numbers)
    return found


def notice(command: str, cwd: Path) -> str:
    """The one-line message for the agent, or "" when there is nothing to say."""

    if not COMMIT_COMMAND.search(command):
        return ""
    reports: list[str] = []
    for top in worktrees(command, cwd):
        commit = new_commit(top)
        found = violations(top) if commit else []
        if found:
            rest = f" and {len(found) - MAX_REPORTED} more" if len(found) > MAX_REPORTED else ""
            places = ", ".join(found[:MAX_REPORTED])
            reports.append(f"Commit {commit} adds text calls without encoding: {places}{rest}.")
    if not reports:
        return ""
    return (
        " ".join(reports)
        + ' Pass encoding="utf-8" (AGENTS.md, "Cross-Platform Compatibility"), or put '
        + f'"# {MARKER}" on the line when the locale is intended; then amend the commit, '
        + "or add another one if it is already pushed."
    )


def main(argv: list[str]) -> int:
    agy = "agy" in argv
    output: dict[str, object] = {}
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        if agy:
            args = payload["toolCall"]["args"]
            command, cwd = args["CommandLine"], args.get("Cwd") or payload.get("cwd")
        else:
            command, cwd = payload["tool_input"]["command"], payload.get("cwd")
        message = notice(command, Path(cwd)) if cwd else ""
        if message and agy:
            # The only way an agy PostToolUse hook reaches the model.
            output = {"overwriteResult": payload.get("result", "") + "\n\n" + message}
        elif message:
            specific = {"hookEventName": "PostToolUse", "additionalContext": message}
            output = {"hookSpecificOutput": specific}
    except Exception:  # a broken hook says nothing
        output = {}
    if output or agy:
        print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
