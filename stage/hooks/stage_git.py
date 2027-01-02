# The hook must run wherever `python3` points on a host machine (3.9+), so this
# module keeps the same annotation-laziness contract as stage_guard.py.
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import List, Tuple

# Sibling modules load by bare name; make the hooks dir importable whether this
# module is reached through stage_guard (already bootstrapped) or imported on
# its own by name or file path.
_HOOKS_DIR = str(Path(__file__).resolve().parent)
if _HOOKS_DIR not in sys.path:
    sys.path.insert(0, _HOOKS_DIR)

from stage_paths import clean_path_text  # noqa: E402
from stage_shell import (  # noqa: E402  (after sys.path bootstrap)
    SHELL_SEPARATORS,
    _restore_sentinels,
    shell_tokens,
)


GIT_PROGRAM_NAMES = {"git", "git.exe"}
GIT_GLOBAL_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}


# A git subcommand, its arguments, and the folder it runs in.
GitCommand = Tuple[str, List[str], Path]


def iter_git_commands(command: str, folder: Path = Path()) -> list[GitCommand]:
    return [(name, args, folder) for _folders, name, args in git_commands_in(shell_tokens(command))]


def git_commands_in(tokens: list[str]) -> list[tuple[list[str], str, list[str]]]:
    """(the folders to enter, subcommand, arguments) of each git command among the tokens.

    The folders are those of `-C`, then the one whose `.git` the option `--git-dir` names. With any
    other `--git-dir` the last one is `$`, a folder that cannot be read.
    """

    commands: list[tuple[list[str], str, list[str]]] = []

    for index, token in enumerate(tokens):
        if Path(token).name not in GIT_PROGRAM_NAMES:
            continue

        folders: list[str] = []
        git_dir = ""
        cursor = index + 1
        while cursor < len(tokens):
            current = tokens[cursor]
            if current in GIT_GLOBAL_OPTIONS_WITH_VALUE:
                if current == "-C":
                    folders += map(_restore_sentinels, tokens[cursor + 1 : cursor + 2])
                elif current == "--git-dir":
                    git_dir = "".join(tokens[cursor + 1 : cursor + 2])
                cursor += 2
                continue
            if current.startswith("--git-dir="):
                git_dir = current.partition("=")[2]
            if current.startswith("-"):
                cursor += 1
                continue
            args: list[str] = []
            arg_cursor = cursor + 1
            while arg_cursor < len(tokens) and tokens[arg_cursor] not in SHELL_SEPARATORS:
                args.append(_restore_sentinels(tokens[arg_cursor]))
                arg_cursor += 1
            if git_dir:
                # Git reads it from the folder that every `-C` leads to, wherever it is written.
                place = Path(clean_path_text(_restore_sentinels(git_dir)))
                folders.append(place.parent.as_posix() if place.name == ".git" else "$")
            commands.append((folders, _restore_sentinels(current), args))
            break
    return commands


def command_has_git_commit(command: str) -> bool:
    return any(subcommand == "commit" for subcommand, _args, _folder in iter_git_commands(command))


# Git subcommands that leave a merge in progress as it is. `MERGE_HEAD` is read before the
# shell command runs, so it describes the commit only when nothing earlier in the same
# command can end the merge (`git merge --abort`, `git reset`, a branch switch). What runs after
# the last commit does not matter.
GIT_MERGE_KEEPING_SUBCOMMANDS = {"add", "commit", "diff", "log", "mv", "rm", "show", "status"}
GIT_CHECKOUT_CONFLICT_SIDE_FLAGS = {"--ours", "--theirs"}


def command_keeps_merge_in_progress(commands: list[GitCommand]) -> bool:
    """True when every git subcommand up to the last commit leaves a merge in progress untouched.
    A `git checkout` counts only when it takes one side of a conflict."""

    last = max((i for i, (name, _args, _folder) in enumerate(commands) if name == "commit"), default=-1)
    for subcommand, args, _folder in commands[: last + 1]:
        if subcommand in GIT_MERGE_KEEPING_SUBCOMMANDS:
            continue
        if subcommand == "checkout" and GIT_CHECKOUT_CONFLICT_SIDE_FLAGS.intersection(args):
            continue
        return False
    return True


# Options of `git add` and `git commit` whose value can be the next token.
GIT_VALUE_LONG_FLAGS = {
    "--author", "--cleanup", "--date", "--file", "--fixup", "--message", "--pathspec-from-file",
    "--reedit-message", "--reuse-message", "--squash", "--template", "--trailer",
}
GIT_VALUE_SHORT_LETTERS = set("mFCct")

# A shell redirection token (`>`, `>>`, `2>`, `2>&1`, `&>`, `>&2`, `<`, `<<`).
# `>`/`<` are not in SHELL_OPERATOR_CHARS, so a token like `2>&1` survives whole
# and would otherwise be read as a commit pathspec — a redirection ends the git
# command's arguments, so arg scanning stops at the first one.
_REDIRECTION_RE = re.compile(r"^([0-9]*(>>?|<<?)|[0-9]*[<>]&[0-9-]*|&>>?)")


def _is_shell_redirection(token: str) -> bool:
    return bool(_REDIRECTION_RE.match(_restore_sentinels(token)))


def git_operands(args: list[str]) -> tuple[list[str], set[str]]:
    """The paths a `git add` or `git commit` names, as written, and its options without values.

    A cluster of short options gives one entry per letter: `-am x` is `-a` and `-m`.
    """
    paths: list[str] = []
    options: set[str] = set()
    index = 0
    while index < len(args):
        arg = args[index]
        index += 1
        if _is_shell_redirection(arg):
            break  # redirection + everything after is not a git argument
        if arg == "--":
            rest = args[index:]
            end = next((i for i, token in enumerate(rest) if _is_shell_redirection(token)), None)
            return paths + rest[:end], options
        if arg.startswith("--"):
            name, attached, _value = arg.partition("=")
            options.add(name)
            index += name in GIT_VALUE_LONG_FLAGS and not attached
        elif arg.startswith("-"):
            for position, letter in enumerate(arg[1:], start=2):
                options.add(f"-{letter}")
                if letter in GIT_VALUE_SHORT_LETTERS:
                    index += position == len(arg)  # else the value is attached, as in -mMSG
                    break
        else:
            paths.append(arg)
    return paths, options
