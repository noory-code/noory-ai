# The hook must run wherever `python3` points on a host machine (3.9+), so this
# module keeps the same annotation-laziness contract as stage_guard.py.
from __future__ import annotations

import glob
import itertools
import os
import re
import shlex
import sys
import tempfile
from pathlib import Path
from typing import Iterator, Optional

# Sibling modules load by bare name; make the hooks dir importable whether this
# module is reached through stage_guard (already bootstrapped) or imported on
# its own by name or file path.
_HOOKS_DIR = str(Path(__file__).resolve().parent)
if _HOOKS_DIR not in sys.path:
    sys.path.insert(0, _HOOKS_DIR)

from stage_paths import (  # noqa: E402  (after sys.path bootstrap)
    clean_path_text,
    normalize_path_text,
    stage_real_root,
)


# find options legal BEFORE the start paths (GNU `-H/-L/-P/-O/-D`, BSD adds
# `-E/-X/-x/-s/-d/-f`). Argument-consuming ones (`-D`, `-f`) are handled at the
# scan site. BSD clusters the argument-less ones into one token (`-Lx`, `-dsx`)
# — FIND_PRE_PATH_CLUSTER_RE matches any such cluster.
FIND_PRE_PATH_FLAGS = {"-H", "-L", "-P", "-E", "-X", "-x", "-s", "-d"}
FIND_PRE_PATH_CLUSTER_RE = re.compile(r"-[HLPEXdsx]+")
SHELL_SEPARATORS = {"&&", "||", ";", "|", "&", "\n"}
INLINE_INTERPRETERS = {
    "python",
    "python2",
    "python3",
    "node",
    "nodejs",
    "deno",
    "bun",
    "ruby",
    "perl",
    "sh",
    "bash",
    "zsh",
}
INLINE_E_INTERPRETERS = {"node", "nodejs", "ruby", "perl"}
INTERPRETER_VERSION_SUFFIX_RE = re.compile(r"(?:\d+(?:\.\d+)*|\.\d+(?:\.\d+)*)")
# normalize_shell_control masks quoted `<` and leaves arithmetic shifts inside
# `$((...))` embedded in non-command tokens. A real heredoc redirect is either
# a redirection token (optionally fd-prefixed) or attached to a command word.
HEREDOC_TOKEN_RE = re.compile(r"^(?:\d*|[^$()=<> \t]+)<<-?(?!<)")


SHELL_OPERATOR_CHARS = ";&|"
def _parse_heredoc_delimiter(command: str, pos: int) -> tuple[str, bool, int] | None:
    """Delimiter word after `<<`/`<<-`, with shell quote removal: `<<\\EOF`,
    `<<'EOF'`, and `<<E"OF"` all yield `EOF`. Returns (delimiter, dash, end
    index) — `dash` is True for `<<-` (body lines may be tab-indented) — or None
    if no word follows."""
    index = pos
    length = len(command)
    dash = index < length and command[index] == "-"
    if dash:
        index += 1
    while index < length and command[index] in " \t":
        index += 1
    delim: list[str] = []
    quote: str | None = None
    while index < length:
        char = command[index]
        if quote:
            if char == quote:
                quote = None
            else:
                delim.append(char)
            index += 1
            continue
        if char in ("'", '"'):
            quote = char
            index += 1
            continue
        if char == "\\" and index + 1 < length:
            delim.append(command[index + 1])
            index += 2
            continue
        if char in " \t\n\r;&|<>()`":
            break
        delim.append(char)
        index += 1
    if not delim:
        return None
    return "".join(delim), dash, index
# Sentinels stand in for QUOTED/ESCAPED control chars and for the `&` inside an
# fd redirection, so the shlex pass never treats them as real separators. They
# are private-use code points that cannot occur in a real command; the path and
# name extractors restore them via _restore_sentinels before use.
_SENTINELS = {";": "", "&": "", "|": "", "<": "", ">": ""}
# Double-quoted `<`/`>` mask differently: text in double quotes can still
# EXECUTE via command substitution, so the substitution scan restores these
# (soft) while single-quoted/escaped ones (hard, above) stay data.
_SENTINELS_DQ = {";": "", "&": "", "|": "", "<": "", ">": ""}
_SOFT_REDIRECT_REVERSE = {0xE005: "<", 0xE006: ">"}
_SENTINEL_REVERSE = {ord(v): k for k, v in _SENTINELS.items()}
_SENTINEL_REVERSE.update({ord(v): k for k, v in _SENTINELS_DQ.items()})


def _restore_sentinels(text: str) -> str:
    return text.translate(_SENTINEL_REVERSE)


def normalize_shell_control(command: str, drop_comments: bool = False) -> str:
    """Prepare a command for single-pass tokenization with a quote/escape state
    machine — the only structure the delete/write gates need above shlex:

    - splice backslash-newline line continuations,
    - turn UNQUOTED newlines into `;` separators (multiline quotes stay intact),
    - replace quoted/escaped `;`/`&`/`|` and fd-redirection `&` (`2>&1`, `&>`,
      `>&`) with sentinels so they are not read as command separators,
    - drop heredoc BODIES (`cat <<EOF … EOF`) — data, not commands — but ONLY
      for an unquoted `<<` outside `$(( ))` arithmetic (a quoted `'<<EOF'` and
      the shift in `$((1<<2))` are not heredocs). `<<<` never triggers this,
    - with drop_comments, drop from an unquoted `#` that starts a word to the end of its line.
      Quotes nested in `"$(…)"` are not followed here, so this can cut real text; only a command
      that does not tokenize otherwise is read this way.
    """
    out: list[str] = []
    quote: str | None = None
    pending_delims: list[tuple[str, bool]] = []
    arith_depth = 0  # `$((` nesting — a `<<` inside is a shift, not a heredoc
    in_backticks = False
    brace_depth = 0  # `${` nesting — a `#` inside is part of the expansion
    escaped_until = 0  # len(out) right after an escaped character, which ends no word
    index = 0
    length = len(command)
    while index < length:
        char = command[index]
        if quote:
            quote_map = _SENTINELS_DQ if quote == '"' else _SENTINELS
            out.append(quote_map.get(char, char) if char in quote_map else char)
            if char == "\\" and quote == '"' and index + 1 < length:
                nxt = command[index + 1]
                out.append(_SENTINELS.get(nxt, nxt))
                index += 2
                continue
            if char == quote:
                quote = None
            index += 1
            continue
        if char in ("'", '"'):
            quote = char
            out.append(char)
            index += 1
            continue
        if char == "`" and in_backticks:
            # The end of a POSIX substitution escapes nothing: "`date`; rm x" is two commands.
            in_backticks = False
            out.append(char)
            index += 1
            continue
        if command[index : index + 2] == "${":
            brace_depth += 1
            out.append("${")
            index += 2
            continue
        if char == "}" and brace_depth:
            brace_depth -= 1
        starts_word = not out or (out[-1][-1] in " \t;&|" and escaped_until != len(out))
        if (
            drop_comments
            and char == "#"
            and starts_word
            and not arith_depth
            and not brace_depth
        ):
            line_end = command.find("\n", index)
            index = length if line_end == -1 else line_end
            continue
        if char in ("\\", "`") and index + 1 < length:
            # `\` (POSIX) and PowerShell backtick both escape the next char.
            nxt = command[index + 1]
            if char == "\\" and nxt == "\n":  # line continuation → splice lines
                index += 2
                continue
            if nxt in _SENTINELS:  # escaped operator is a literal, not a separator
                out.append(_SENTINELS[nxt])
                escaped_until = len(out)
                index += 2
                continue
            # A backtick before a line end continues the line in PowerShell.
            in_backticks = char == "`" and nxt not in "\r\n"
            out.append(char)
            out.append(nxt)
            escaped_until = len(out) if char == "\\" else 0
            index += 2
            continue
        if command[index : index + 3] == "$((":
            arith_depth += 1
            out.append("$((")
            index += 3
            continue
        # Bare arithmetic command `(( … ))` — a `<<` inside is a shift, not a
        # heredoc. Distinct from a subshell `( ( … ) )` (a space between parens).
        if command[index : index + 2] == "((":
            arith_depth += 1
            out.append("((")
            index += 2
            continue
        if arith_depth and command[index : index + 2] == "))":
            arith_depth -= 1
            out.append("))")
            index += 2
            continue
        if char == "&":  # fd redirection `&` (`2>&1`, `&>`, `>&`) is not background
            prev = out[-1] if out else ""
            nxt = command[index + 1 : index + 2]
            if prev.endswith(">") or nxt == ">":
                out.append(_SENTINELS["&"])
                index += 1
                continue
        if (
            char == "<"
            and not arith_depth
            and command[index + 1 : index + 2] == "<"
            and command[index + 2 : index + 3] != "<"  # not a `<<<` here-string
        ):
            parsed = _parse_heredoc_delimiter(command, index + 2)
            if parsed is not None:
                delimiter, dash, end = parsed
                pending_delims.append((delimiter, dash))
                out.append(command[index:end])
                index = end
                continue
        if char in "\n\r":
            out.append(";")  # unquoted newline separates commands
            index += 1
            if pending_delims:
                index = _skip_heredoc_bodies(command, index, pending_delims)
                pending_delims = []
            continue
        out.append(char)
        index += 1
    return "".join(out)


def _skip_heredoc_bodies(command: str, start: int, delimiters: list[tuple[str, bool]]) -> int:
    """Advance past heredoc body lines, one delimiter at a time (a command may
    open several: `cmd <<A <<B`). The terminator line must equal the delimiter
    EXACTLY for `<<` (a space- or tab-indented line is still body); for `<<-`
    only leading TABS are stripped. If a delimiter line never appears, the `<<`
    was not really a heredoc (a misdetection) — return to `start` so the body is
    scanned conservatively rather than swallowing the rest of the command."""
    length = len(command)
    cursor = start
    for delimiter, dash in delimiters:
        found = False
        while cursor < length:
            line_end = command.find("\n", cursor)
            if line_end == -1:
                line_end = length
            line = command[cursor:line_end]
            cursor = line_end + 1 if line_end < length else length
            candidate = line.lstrip("\t") if dash else line
            if candidate.rstrip("\r") == delimiter:
                found = True
                break
        if not found:
            return start
    return cursor


def _leading_operator(token: str) -> str:
    """An operator without the newlines or operators that ran into it.

    A line may end with `&&`, `||`, `|`, or `&`, and normalization turns the newline after it into
    `;`, so the tokenizer gives `&&;`. Read as one unknown word, it would join two commands.
    """

    if not token or set(token) - set(SHELL_OPERATOR_CHARS):
        return token
    for operator in ("&&", "||", "|", "&"):
        if token.startswith(operator):
            return operator
    return token


class _UnreadShell(Exception):
    """The text holds something this module does not follow, such as a heredoc."""


SUBSHELL_LIMIT = 20
# A `case` pattern ends in a parenthesis that opened nowhere; a function runs where it is called.
UNSPLIT_RE = re.compile(r"\b(?:case|esac|function)\b|\(\s*\)")
SUBSHELL_OPENERS = {"then", "do", "else", "elif", "if", "while", "until", "!", "time", "{"}


def _skip_quoted(text: str, position: int) -> int:
    """The position after the quoted string, escape, or substitution that starts at one."""

    char = text[position]
    if char == "\\":
        return position + 2
    if char in "'`":
        end = text.find(char, position + 1)
        if end < 0 or (char == "`" and "\\" in text[position:end]):
            raise _UnreadShell
        return end + 1
    if char == '"':
        position += 1
        while position < len(text) and text[position] != '"':
            nested = text[position] in "\\`" or text.startswith(("$(", "${"), position)
            position = _skip_quoted(text, position) if nested else position + 1
        if position >= len(text):
            raise _UnreadShell
        return position + 1
    if text.startswith("${", position):
        end = text.find("}", position)
        if end < 0 or set(text[position + 2 : end]) & set("{('\"`\\"):
            raise _UnreadShell
        return end + 1
    return _skip_parentheses(text, position + 1)  # `$(`


def _skip_parentheses(text: str, position: int) -> int:
    """The position after the parenthesis that closes the one at a position."""

    position += 1
    while position < len(text):
        if text[position] == ")":
            return position + 1
        position = _skip_word(text, position)
    raise _UnreadShell


def _skip_word(text: str, position: int) -> int:
    """The position after the next piece of shell text: a comment, a quoted part, or a character."""

    char = text[position]
    if text.startswith("<<<", position):
        return position + 3
    if text.startswith("<<", position) or text.startswith("((", position):
        raise _UnreadShell
    if char == "#" and (position == 0 or text[position - 1] in " \t\n;&|("):
        end = text.find("\n", position)
        return len(text) if end < 0 else end
    if char in "\\'`\"" or text.startswith(("$(", "${"), position):
        return _skip_quoted(text, position)
    return _skip_parentheses(text, position) if char == "(" else position + 1


def _first_subshell(command: str) -> tuple[int, int] | None:
    """Where the first `( … )` that runs commands starts and ends, outside quotes."""

    position = 0
    while position < len(command):
        if command[position] == "(" and not command.startswith("((", position):
            before = command[:position].rstrip(" \t")
            last = re.split(r"[\s;&|]", before)[-1]
            if not before or before[-1] in ";&|\n" or last in SUBSHELL_OPENERS:
                return position, _skip_parentheses(command, position)
        position = _skip_word(command, position)
    return None


def _without_subshells(command: str) -> list[str]:
    """A command as texts that hold no subshell: `a; (b; c) > d` is `a; : > d` and `a; b; c`.

    A `cd` or an assignment in a subshell changes nothing outside it, so its commands are judged in
    a text of their own, behind what ran before it. Where the text's order is not the order things
    run in, what follows the subshell counts behind it too. A command this cannot take apart for
    certain stays as it is.
    """

    if "(" not in command or UNSPLIT_RE.search(command):
        return [command]
    texts: list[str] = []
    todo = [command]
    try:
        while todo:
            text = todo.pop()
            span = _first_subshell(text)
            if span is None:
                texts.append(text)
                continue
            if len(texts) + len(todo) >= SUBSHELL_LIMIT:
                return [command]
            before, inside, after = text[: span[0]], text[span[0] + 1 : span[1] - 1], text[span[1] :]
            loops = re.search(r"\b(?:do|done)\b|[{}]", before + after) is not None
            todo += [f"{before}: {after}", f"{before}{inside}" + (f"\n{after}" if loops else "")]
    except (_UnreadShell, RecursionError):
        return [command]
    return texts


def shell_readings(command: str) -> list[str]:
    """Every reading of a command that the gates judge (see _comment_readings)."""

    texts = _without_subshells(command)
    return list(dict.fromkeys(reading for text in texts for reading in _comment_readings(text)))


def _comment_readings(command: str) -> list[str]:
    """The command as written, without its comments, and with PowerShell's escapes.

    A quote in a comment (`# it's here`) can swallow the lines up to the next one, and dropping
    comments can cut a `#` that is none. A backtick ends a substitution in one shell and escapes
    the next character in the other. The gates judge every reading, so no wrong guess hides a
    command.
    """

    readings = [command]
    if "#" in command:
        readings.append(normalize_shell_control(command, drop_comments=True))
        if readings[1] == normalize_shell_control(command):
            readings.pop()
    if "`" in command:
        readings.append(_with_powershell_escapes(command))
    return readings


def _with_powershell_escapes(command: str) -> str:
    """A command with each backtick outside quotes and the character it escapes made literal.

    PowerShell reads every backtick so; a POSIX shell reads them in pairs.
    """

    out: list[str] = []
    quote = ""
    index = 0
    while index < len(command):
        char = command[index]
        if char == "`" and not quote and index + 1 < len(command):
            following = command[index + 1]
            out.append(" " if following in "\r\n" else _SENTINELS.get(following, following))
            index += 2
            continue
        if char in "'\"":
            quote = "" if quote == char else quote or char
        out.append(char)
        index += 1
    return "".join(out)


def shell_tokens(command: str) -> list[str]:
    """Tokenize a command with shell control operators (`;`, `&`, `&&`, `|`,
    `||`) as their OWN tokens even without surrounding whitespace, so the
    delete-gate grouping is not fooled by `true;find .stage -delete`. Quoting is
    honored (a `;` inside quotes stays in its word), line continuations are
    spliced, heredoc bodies are dropped, and unquoted newlines become `;`
    separators — the whole command is tokenized once so multiline quotes
    survive. Comments stay in as words, so nothing the gates judge is lost to a wrong guess about
    a `#`; only when an open quote stops the tokenizer (`# it's here`) are they dropped."""
    for drop_comments in (False, True):
        reading = normalize_shell_control(command, True) if drop_comments else command
        lexer = shlex.shlex(
            normalize_shell_control(reading),
            posix=os.name != "nt",
            punctuation_chars=SHELL_OPERATOR_CHARS,
        )
        lexer.whitespace_split = True
        lexer.commenters = ""  # shlex.split does not treat `#` as a comment
        try:
            return [_leading_operator(token) for token in lexer]
        except ValueError:
            continue
    return []


def _is_traversable_dir(path: Path) -> bool:
    """An existing directory the shell can actually cd into — `is_dir()` alone
    is not enough, a directory without execute/traverse permission fails."""
    try:
        return path.is_dir() and os.access(path, os.X_OK)
    except (OSError, RuntimeError):
        return False


def _walk_cd(anchor: Path, target: str, created: set[Path] | None = None) -> Path | None:
    """LOGICAL directory after `cd <target>` from `anchor`, or None when the
    real shell's cd would FAIL. Bash `cd -L` (the default) applies `..` to the
    logical path — `cd link ; cd ..` (link -> build/deep) returns to link's
    logical parent, not the physical one — so `..` pops a segment lexically and
    symlinks stay UNRESOLVED in the returned path. Each visited prefix must be a
    traversable directory (existence + execute permission), so
    `cd build/missing/..` and a permission-denied `cd` both fail. A prefix in
    `created` (an earlier `mkdir` in the same command) counts as traversable —
    it will exist by the time the cd runs. Write classification resolves this
    logical path later (relative_to_workspace)."""
    text = clean_path_text(target)
    try:
        candidate = Path(text).expanduser()
    except RuntimeError:
        candidate = Path(text)
    if candidate.is_absolute():
        cursor = Path(candidate.anchor)
        segments = candidate.parts[1:]
    else:
        cursor = anchor
        segments = candidate.parts
    for segment in segments:
        if segment == ".":
            continue
        cursor = cursor.parent if segment == ".." else cursor / segment
        if not _is_traversable_dir(cursor) and (created is None or cursor not in created):
            return None
    return cursor


REDIRECT_OPERATOR_RE = re.compile(r"^(?:\d*(?:>>?|<)|[&]>>?|>[&]|<<<?)$")
REDIRECT_ATTACHED_RE = re.compile(r"^(?:\d*(?:>>?|<)|[&]>>?)")
# The fd-redirect `&` (`&>`, `2>&1`) arrives as its SENTINEL (normalization
# marks it so it is not a background separator), while a QUOTED `>`/`<` is a
# different sentinel that stays data — so the redirect patterns accept the
# `&` sentinel before a LITERAL `>` and nothing else.
# Wrappers that can run the shell BUILTIN `cd` (`command cd x`, `builtin cd x`).
# External-process wrappers (`nohup`, `nice`, `time`, `stdbuf`) cannot — they
# would fail to find an external `cd`, leaving the shell put — so they are not
# peeled: their `cd` is treated as a no-op, which keeps the caller anchor.
# Commands before which an assignment lasts in a POSIX shell.
SPECIAL_COMMANDS = {":", ".", "eval", "set", "shift", "trap", "unset"}
COMMAND_WRAPPERS = {"command", "builtin", "exec"}
# PowerShell cwd verbs/aliases mapped to their POSIX cwd-command equivalent.
POWERSHELL_CWD = {
    "set-location": "cd",
    "sl": "cd",
    "chdir": "cd",
    "push-location": "pushd",
    "pop-location": "popd",
}


def _cd_has_unknown_option(positional: list[str]) -> bool:
    """A `cd` flag bash does not support (`cd -Z`) makes the real cd fail. Only
    `-L`/`-P`/`-e`/`-@` are valid; `--` ends option parsing, `-` is OLDPWD."""
    for token in positional:
        if token == "--":
            return False
        if token in ("-", "") or not token.startswith("-"):
            continue
        if not set(token[1:]) <= set("LPe@"):
            return True
    return False


def _cd_operands(positional: list[str]) -> list[str]:
    """cd/pushd path operands. A `--` ends option parsing, so a dash-led path
    after it (`cd -- -foo`) is a real operand, not a flag."""
    operands: list[str] = []
    after_ddash = False
    for token in positional:
        if after_ddash:
            operands.append(token)
        elif token == "--":
            after_ddash = True
        elif token == "-" or token.startswith("-"):
            continue
        else:
            operands.append(token)
    return operands


REDIRECT_INFIX_RE = re.compile(r"\d*(?:>>?|<)|[&]>>?")


def _strip_redirections(tokens: list[str]) -> list[str]:
    """Drop redirection operators and their targets so `cd build >/dev/null`
    parses as a single-operand `cd build`, not a multi-operand error. A bare
    operator (`>`, `2>`, `<`) consumes the following target token; an attached
    prefix (`>/dev/null`) is dropped whole; and a redirection glued to an
    operand (`build>/dev/null`) keeps only the operand prefix."""
    positional: list[str] = []
    skip_next = False
    for token in tokens:
        if skip_next:
            skip_next = False
            continue
        if REDIRECT_OPERATOR_RE.match(token):
            skip_next = True
            continue
        if REDIRECT_ATTACHED_RE.match(token):
            continue
        match = REDIRECT_INFIX_RE.search(token)
        if match and match.start() > 0:  # `build>/dev/null` → keep `build`
            positional.append(token[: match.start()])
            continue
        positional.append(token)
    return positional


def _is_separator(token: str) -> bool:
    """A command separator: a known operator, or a run of only `;` (`;;`, from a
    `;` immediately followed by a newline that normalization turns into `;`)."""
    return token in SHELL_SEPARATORS or (bool(token) and set(token) == {";"})


def _dedup_dirs(paths: list[Path]) -> list[Path]:
    out: list[Path] = []
    for path in paths:
        if path not in out:
            out.append(path)
    return out


class _CwdTracker:
    """Best-effort effective-cwd tracker for the delete gate.

    The shell's cwd is dynamic, so this keeps a SET of POSSIBLE cwds and denies
    if ANY of them would delete the Stage tree — fail closed. A definite change
    (first group, or after `;`/`&`/newline) replaces the set; a change whose
    own execution is uncertain (after `&&`/`||`/`|`, or feeding a pipeline that
    runs it in a subshell) UNIONS the new state with the prior one. Failed cd
    (missing directory) and unknown targets keep the prior anchors."""

    def __init__(self, anchors: list[Path]):
        self.anchors = list(anchors)
        self.oldpwd = list(anchors)  # `cd -` destination
        self.stack: list[list[Path]] = []  # pushd/popd directory stack
        # Directories an earlier `mkdir` in the same command will create —
        # they do not exist at hook time but a following cd into them succeeds.
        self.created: set[Path] = set()

    def _home(self) -> list[Path]:
        try:
            return [Path.home().resolve()]
        except (OSError, RuntimeError):
            return list(self.anchors)

    def _walk_all(self, operand: str) -> tuple[list[Path], bool]:
        # Per anchor: the rebased dir if cd succeeds there, else the anchor
        # itself (the real shell stays put on a failed cd) — both branches kept.
        # `ok` is True if the cd succeeded from ANY branch.
        dirs: list[Path] = []
        ok = False
        for anchor in self.anchors:
            dest = _walk_cd(anchor, operand, self.created)
            dirs.append(dest if dest is not None else anchor)
            ok = ok or dest is not None
        return dirs, ok

    def apply(self, name: str, operands: list[str], has_dash: bool, conditional: bool) -> None:
        old = list(self.anchors)
        succeeded = True  # OLDPWD/stack mutate only when the change really ran
        pushed = False
        if name == "cd":
            if has_dash:  # cd - → OLDPWD
                rebased = list(self.oldpwd)
            elif not operands:  # bare cd → HOME
                rebased = self._home()
            elif len(operands) > 1:  # `cd a b` is a bash error — shell stays put
                rebased, succeeded = old, False
            else:
                rebased, succeeded = self._walk_all(operands[0])
        elif name == "pushd":
            if operands and not has_dash:
                # `pushd +N`/`-N` (indexed stack rotation) is best-effort: the
                # operand is not a path, so _walk_all fails and the anchor is
                # kept. Deliberately not modelled (see hooks/README.md §Limits).
                rebased, succeeded = self._walk_all(operands[0])
                if succeeded:
                    self.stack.append(old)
                    pushed = True
            elif self.stack:  # bare pushd swaps cwd with stack top
                rebased = list(self.stack[-1])
                self.stack[-1] = old
            else:
                rebased, succeeded = old, False
        elif name == "popd":
            if self.stack:
                rebased = list(self.stack[-1])
                if not conditional:
                    self.stack.pop()
            else:  # empty stack → popd fails, shell stays put
                rebased, succeeded = old, False
        else:
            rebased = old
        # OLDPWD advances only on a successful cd/pushd that is not a phantom.
        if succeeded and (name != "pushd" or pushed or not operands):
            self.oldpwd = _dedup_dirs(old + self.oldpwd) if conditional else old
        self.anchors = _dedup_dirs(old + rebased if conditional else rebased)

    def apply_any(self, name: str, forms: list[str], conditional: bool) -> None:
        """One cd or pushd whose operand may name any of `forms`: keep every resulting cwd."""

        anchors, oldpwd, stack = self.anchors, self.oldpwd, list(self.stack)
        reached: list[Path] = []
        left: list[Path] = []
        for form in forms:
            self.anchors, self.oldpwd, self.stack = list(anchors), oldpwd, list(stack)
            self.apply(name, [form], False, conditional)
            reached += self.anchors
            left += self.oldpwd
        self.anchors, self.oldpwd = _dedup_dirs(reached), _dedup_dirs(left)


def _targets_stage_root(
    arg: str,
    workspace_root: Path | None = None,
    follow_symlinks: bool = False,
    base_dir: Path | None = None,
) -> bool:
    """follow_symlinks: the caller's tool TRAVERSES a symlink operand (find
    -H/-L/-follow) instead of acting on the link itself — classify by the fully
    dereferenced location and drop the link-only exemption. base_dir: anchor
    for relative operands when a preceding `cd` moved the shell off the
    workspace root."""
    if workspace_root is not None:
        # `rm`/`find -delete` unlink what the operand NAMES: parent symlinks and
        # `..` are traversed, but a final symlink operand removes only the LINK
        # (its target survives). So resolve the parent, keep the final entry —
        # `find link/.. -delete` (link -> .stage/present) hits `.stage`, while
        # `rm -rf alias` (alias -> .stage) removes only `alias`.
        try:
            text = clean_path_text(arg)
            # A trailing slash OR `/.` forces the OS to dereference a symlink
            # operand (`rm -rf alias/`, `find alias/. -delete` delete the target
            # dir), so classify by the fully resolved location in that case.
            stripped = arg.rstrip()
            trailing_slash = (
                stripped.endswith("/")
                or stripped.endswith("\\")
                or stripped.endswith("/.")
                or stripped.endswith("\\.")
            )
            base = Path(text).expanduser()
            if not base.is_absolute():
                anchor = base_dir if base_dir is not None else workspace_root.resolve()
                base = anchor / text
            stage_real = stage_real_root(workspace_root)
            try:
                logical_entry = workspace_root.resolve() / ".stage"
            except (OSError, RuntimeError):
                logical_entry = workspace_root / ".stage"

            def removes_stage(candidate: Path) -> bool:
                # The real tree, or the workspace's logical `.stage` ENTRY (an
                # ancestor delete detaches an externally symlinked harness). A
                # candidate that IS the `.stage` entry is always blocked; a
                # STRICT ancestor (`rm -rf .`) is blocked only when a `.stage`
                # actually exists, so a pre-init workspace is not over-denied.
                for base in (stage_real, logical_entry):
                    if base is None:
                        continue
                    try:
                        rel = base.relative_to(candidate).as_posix()
                    except ValueError:
                        continue
                    if rel == ".":  # candidate is the stage entry itself
                        return True
                    if base.exists() or base.is_symlink():  # strict ancestor
                        return True
                return False

            # Canonical classification is authoritative: allow/deny is decided
            # here, and the lexical fallback below serves only resolution
            # failures or calls without a workspace root — otherwise a foreign
            # `.stage` basename (`cd build && rm -rf .stage` = build/.stage)
            # would be denied by spelling alone.
            if trailing_slash:
                return removes_stage(base.resolve())
            name = base.name
            parent_real = base.parent.resolve()
            if name in ("", "."):
                target = parent_real
            elif name == "..":
                target = parent_real.parent
            else:
                target = parent_real / name
            if follow_symlinks and name not in ("", ".", ".."):
                target = target.resolve()
            if removes_stage(target):
                # A final symlink operand deletes the link, not the tree —
                # unless the tool follows it (find -H/-L/-follow), and never
                # for the workspace's own `.stage` entry, whose removal
                # detaches the harness even when only the link goes.
                if (
                    not follow_symlinks
                    and name not in ("", ".", "..")
                    and target != logical_entry
                    and target.is_symlink()
                ):
                    return False
                return True
            return False
        except (OSError, RuntimeError, ValueError):
            pass
    normalized = normalize_path_text(arg)
    return normalized == ".stage" or normalized.endswith("/.stage")


LEADING_SHELL_VARIABLE_RE = re.compile(r"^\$(?:\{(?P<braced>\w+)\}|(?P<bare>\w+))(?P<rest>.*)$")


# An assignment word, with the forms the hook cannot read: `NAME[i]=` and `NAME+=`. A group may
# open with `(` or `{` glued to the word.
SHELL_ASSIGNMENT_RE = re.compile(
    r"^[({]*(?P<name>[A-Za-z_]\w*)(?P<partial>\[[^\]]*\]\+?|\+)?=(?P<value>.*)$", re.DOTALL
)
# An assignment inside a substitution or a group that shares a word with other text.
NESTED_ASSIGNMENT_RE = re.compile(r"[({`;\s](?P<name>[A-Za-z_]\w*)(?:\[[^\]]*\])?\+?=")
DEFAULT_ASSIGNMENT_RE = re.compile(r"\$\{(?P<name>[A-Za-z_]\w*):?=(?P<value>[^}]*)\}")
SHELL_VARIABLE_RE = re.compile(r"\$(?:\{(?P<braced>\w+)\}|(?P<bare>[A-Za-z_]\w*))")
SHELL_NAME_RE = re.compile(r"^[A-Za-z_]\w*$")
ASSIGNMENT_COMMANDS = {"export", "declare", "readonly", "local", "typeset"}
# Commands that set or clear the variables their operands name, to values the hook cannot read.
VARIABLE_SETTERS = {"read", "unset", "mapfile", "readarray", "getopts", "let"}
NAME_COMMANDS = VARIABLE_SETTERS | {"for", "select", "printf"}
# Words that may stand before a command, and that end or join the parts of a compound command.
COMMAND_OPENERS = {"if", "then", "elif", "else", "while", "until", "do", "{", "(", "!", "time"}
COMPOUND_WORDS = {"do", "done", "then", "fi", "case", "esac", "{", "}"}
# `mktemp` without a template or a folder of its own, which makes a path in the temporary folder.
MKTEMP_RE = re.compile(r"^([A-Za-z_]\w*)=\$\(mktemp(?: -[dqu]+| --directory)*\)")
MKTEMP_NAME = "tmp.XXXXXXXXXX"  # stands for the name mktemp picks
# Commands that print a name without a folder.
NAME_OUTPUT_RE = re.compile(r"\$\((date|basename|whoami|hostname|uname|uuidgen)(?: [^()`]*)?\)")
ARITHMETIC_RE = re.compile(r"\$\(\([^()]*\)\)")
# A default value the hook takes as written: a plain path, on Windows with its drive and `~1`.
DEFAULT_VALUE_RE = re.compile(r"[\w./-]+|[A-Za-z]:[\w./\\~-]+")
UNREAD_NAME = "\ue00f"  # stands for the `$` of a value that names its own variable
SHELL_FOLDER_RE = re.compile(
    r"^(?P<name>[A-Za-z_]\w*)=(?:\$\(pwd\)|`pwd`|\$PWD(?!\w)|\$\{PWD\})(?=/|$)"
)
START_FOLDER_RE = re.compile(
    r"^(?P<name>[A-Za-z_]\w*)=[\"']?(?:\$\(pwd\)|`pwd`|\$PWD|\$\{PWD\}"
    r"|\$\(git rev-parse --show-toplevel\))[\"']?$"
)
RETURN_FOLDER_RE = re.compile(
    r"^[\"']?(?:~-|\$(?:\{(?P<braced>\w+)\}|(?P<bare>\w+)))[\"']?(?P<rest>/.*?)?[\"']?$"
)
MAX_VARIABLE_FORMS = 256
MAX_MATCHES = 64  # how many paths of a pattern in a loop are looked at

# The values each variable may hold at one point of a command; None is a value the hook cannot read.
VariableValues = dict[str, list[Optional[str]]]


def _opaque_value(value: str) -> bool:
    """Whether a value names a variable or holds a substitution or an array.

    The tokenizer may split such a value into several words.
    """

    return value.startswith("(") or "$" in value or "`" in value


def _assigned_value(match: re.Match[str]) -> str | None:
    """The value one assignment word gives, or None when the hook cannot read it."""

    value = match.group("value")
    if match.group("partial") or not value or _opaque_value(value):
        return None
    plain = value.replace('"', "").replace("'", "")  # non-POSIX shlex keeps the quotes
    plain = plain.replace(UNREAD_NAME, "$")
    if plain.startswith("~"):
        # The shell expands a tilde only where it is not quoted.
        return os.path.expanduser(plain) if value.startswith("~") else None
    return plain or None


def _group_assignments(raw_group: list[str]) -> list[tuple[str, str | None]]:
    """The variables one command group sets for the commands after it.

    A group sets variables when it is only assignment words, `export` and its kin with such
    operands and the assignment words before it, or a command such as `read` or `unset`. `NAME=value command` sets the variable for
    that command's environment alone, and the shell expands the command's own operands before it,
    so it sets nothing. After a value that the tokenizer may have split, the rest of the group is
    not readable: every variable it seems to assign holds an unknown value.
    """

    words: list[str] = []
    for token in _strip_redirections(list(raw_group)):
        if token.startswith("#"):
            break  # a trailing comment
        words.append(_restore_sentinels(token))
    while words and words[0] in COMMAND_OPENERS:
        words.pop(0)
    wrapped = bool(words) and words[0] in COMMAND_WRAPPERS
    while words and words[0] in COMMAND_WRAPPERS:
        words.pop(0)
    if not words or (wrapped and SHELL_ASSIGNMENT_RE.match(words[0])):
        return []  # `command NAME=value` looks for a program of that name
    if words[0] == "local":
        return []  # an error outside a function, and a function is read by _variable_values
    declares = words[0] in ASSIGNMENT_COMMANDS
    found: list[tuple[str, str | None]] = []
    opaque = False
    for index, word in enumerate(words[1:] if declares else words):
        match = SHELL_ASSIGNMENT_RE.match(word)
        if match:
            opaque = opaque or _opaque_value(match.group("value"))
            found.append((match.group("name"), None if opaque else _assigned_value(match)))
        elif word in ASSIGNMENT_COMMANDS:
            declares = True  # `S=lib export S`: the shell keeps S
        elif not declares:
            if word.startswith("$") or word in SPECIAL_COMMANDS:
                # With an empty `$NAME` as its command, or in a POSIX shell, the group may set them.
                found += [(name, f"./${name}") for name, _value in found]
                return found + _set_by_command(words[index:])
            if not opaque:
                return _set_by_command(words[index:])
            found += _set_by_command(words[index:])
    return found


def _matches(pattern: str) -> list[str] | None:
    """The paths an absolute pattern matches now, or None when that is not looked up."""

    folders = [part for part in Path(pattern).parts if re.search(r"[*?\[]", part)]
    if not os.path.isabs(pattern) or len(folders) > 1 or re.search(r"\*\*|[{(\0]", pattern):
        return None
    found = list(itertools.islice(glob.iglob(pattern), MAX_MATCHES + 1))
    return None if len(found) > MAX_MATCHES else found


def _listed(word: str, name: str) -> list[str]:
    """The values one listed word gives the loop variable `name`.

    A pattern also gives the paths it matches now, since one of them may be a link to the project.
    With too many to look at, over several folders, or in a folder the hook may not know, a match
    stays unread.
    """

    plain = os.path.expanduser(word)
    if not re.search(r"[*?\[]", plain):
        return [plain]
    found = _matches(plain)
    return [plain, f"./${name}"] if found is None else [plain, *found]


def _set_by_default(words: list[str]) -> list[tuple[str, str | None]]:
    """The variables that `${NAME:=value}` in any word sets when they are empty."""

    return [
        (m.group("name"), m.group("value") if DEFAULT_VALUE_RE.fullmatch(m["value"]) else None)
        for word in words
        for m in DEFAULT_ASSIGNMENT_RE.finditer(word)
    ]


def _set_by_command(words: list[str]) -> list[tuple[str, str | None]]:
    """The variables a command such as `read NAME` or `for NAME in a b` sets.

    The value is unknown and read as a name in the folder the shell is in, because such a command
    most often lists or reads names. A loop variable holds one of the listed words.
    """

    if words[0] in {"for", "select"}:
        listed = words[3:] if words[2:3] == ["in"] else []
        # `$(seq 3)` lists numbers, which name no folder.
        if listed and re.fullmatch(r"\$\(seq [\w ]+\)", " ".join(listed)):
            listed = ["1"]
        if listed and SHELL_NAME_RE.match(words[1]) and not any(map(_opaque_value, listed)):
            return [(words[1], value) for word in listed for value in _listed(word, words[1])]
        if any(
            "$" in word and ("/" in word.rpartition(")")[2] or after.startswith("/"))
            for word, after in zip(listed, [*listed[1:], ""])
        ):
            # `for f in "$S"/*.py` lists paths, which may lie in the project from any folder. The
            # Windows tokenizer splits that word behind its quote.
            return [(words[1], None)] if SHELL_NAME_RE.match(words[1]) else []
        names = words[1:2]
    elif words[0] == "printf":
        names = words[2:3] if words[1:2] == ["-v"] else []
    elif words[0] in VARIABLE_SETTERS:
        names = [re.split(r"[+\-*/%&|^<>=\[]", word, maxsplit=1)[0] for word in words[1:]]
    else:
        return []
    return [(name, f"./${name}") for name in names if SHELL_NAME_RE.match(name)]


class _AnyOrderValues(dict):
    """The values of a command whose order is not known, as one of its groups sees them.

    Until the first assignment in the text a variable may still be unset, so None counts there.
    After it the variable may be empty, unless an assignment is sure to have run (see _surely_set).
    """

    def __init__(
        self,
        seen: dict[str, dict[str | None, None]],
        first: dict[str, int],
        position: int,
        surely_set: set[str],
    ) -> None:
        super().__init__()
        self._seen, self._first, self._position = seen, first, position
        self._surely_set = surely_set

    def __contains__(self, name: object) -> bool:
        return name in self._seen

    def __getitem__(self, name: str) -> list[str | None]:
        values = list(self._seen[name])
        if name not in self._first or os.environ.get(name) or name in self._surely_set:
            return values
        unset = None if self._position <= self._first[name] else ""
        return values if unset in values else values + [unset]


def _plainly_assigned(group: list[str]) -> set[str]:
    """The variables a group of assignments alone sets to a value the hook can read."""

    names: set[str] = set()
    for token in group:
        if token in ASSIGNMENT_COMMANDS:
            continue
        match = SHELL_ASSIGNMENT_RE.match(_restore_sentinels(token))
        if not match or match.start("name"):
            if group[0] in ASSIGNMENT_COMMANDS or re.match(r"[#)]|\d*[<>]", token):
                break
            return set()  # `NAME=value command` and `(NAME=value)` leave the shell's own as it was
        if _assigned_value(match) is not None:
            names.add(match.group("name"))
    return names


# The words that end a block, and the words that may have opened it.
BLOCK_ENDS = {
    "fi": {"if"},
    "done": {"while", "until", "for", "select"},
    "esac": {"case"},
    "}": {"{"},
}


def _surely_set(entries: list[tuple[str, list[str]]]) -> list[set[str]]:
    """The variables taken as set, not empty, where each group of a compound command runs.

    Only an assignment at the start of a command counts. One behind `then`, `do`, `{`, or `(`
    never does, and one further on in such a block counts until the block ends. One that may not
    have run, after `&&` or `||` or in the background, counts for the rest of its own chain.
    """

    result: list[set[str]] = []
    # Each open block: its word, the names set in it, and those its running && chain has set.
    blocks: list[tuple[str, set[str], set[str]]] = [("", set(), set())]
    for index, (separator, group) in enumerate(entries):
        before = set(blocks[-1][2])
        if separator != "&&":
            blocks[-1][2].clear()
        if set(separator) == {";"} and len(separator) > 1:
            blocks[-1][1].clear()  # the next branch of a `case`
        words = [_restore_sentinels(token) for token in group]
        start = 0
        if words[0] == "function" or words[1:3] == ["(", ")"]:
            start = 3 if words[1:3] == ["(", ")"] else 2
        elif words[0].endswith("()"):
            start = 1
        for word in words[start:]:
            if word in BLOCK_ENDS:
                if len(blocks) > 1 and blocks[-1][0] in BLOCK_ENDS[word]:
                    blocks.pop()
            elif word in {"else", "elif"}:
                blocks[-1][1].clear()
            elif word in {"if", "while", "until", "for", "select", "case", "{"}:
                blocks.append((word, set(), set()))
            elif word.startswith("("):
                blocks.append(("(", set(), set()))
            if word not in COMMAND_OPENERS and word not in BLOCK_ENDS:
                break
        result.append({name for _word, names, chain in blocks for name in names | chain})
        following = entries[index + 1][0] if index + 1 < len(entries) else "\n"
        names = _plainly_assigned(group)
        if blocks[-1][0] in {"for", "select"} and words[start:][:1] == [blocks[-1][0]]:
            blocks[-1][1].update(words[start + 1 : start + 2])  # set wherever the loop's body runs
        elif separator == "||":
            blocks[-1][1].update(names & before)  # `test && NAME=a || NAME=b` sets one of the two
        elif separator == "&&":
            blocks[-1][2].update(names)
        elif separator != "|" and following not in {"|", "&"}:
            ends = index + 1
            while ends < len(entries) and entries[ends][0] == "&&":
                ends += 1
            if ends == len(entries) or entries[ends][0] != "&":
                blocks[-1][1].update(names)
        if words[-1].endswith(")") and words[-1].count(")") > words[-1].count("("):
            if blocks[-1][0] == "(":
                blocks.pop()
    return result


def _runs_out_of_order(entries: list[tuple[str, list[str]]]) -> bool:
    """Whether a command holds anything whose text order is not the order things run in.

    That is a loop, a condition, a function, a group, a substitution, or a job in the background.
    The closing words count as much as the opening ones, so a form the opening word does not show
    (`time for`, `while((…))`, `w ( )`) is still seen. A quoted word that looks like one counts
    too: that only adds possible values. So does a comment, whose words may look like commands.
    """

    return any(
        separator == "&"
        or any(
            word in COMPOUND_WORDS or word.startswith("#") or set(word) & set("()`")
            for word in group
        )
        for separator, group in entries
    )


def _quotes_a_tilde(command: str) -> bool:
    """Whether a ~ in a command may be something else than the hook's home folder.

    A quoted one is a file name, and the tokens no longer show which one was quoted. After
    `HOME=…` it is another folder.
    """

    return re.search(r"['\"\\]~|\bHOME=", command) is not None


def _changes_folder(entries: list[tuple[str, list[str]]]) -> bool:
    return any(word in {"cd", "pushd", "popd"} for _separator, group in entries for word in group)


# Words that may move the shell in a way the hook cannot follow.
FOLDER_WORDS = {"cd", "pushd", "popd", "eval", "source", ".", *POWERSHELL_CWD}


def _followed_folders(entries: list[tuple[str, list[str]]]) -> list[bool]:
    """Whether the hook knows the shell's folder, for each group of a command.

    After one `cd` it does: a `cd` the hook cannot follow counts as failed, and the shell then still
    is in the project. A second one may lead back from an outside folder.
    """

    result: list[bool] = []
    moves = 0
    for _separator, group in entries:
        result.append(moves < 2)
        moves += sum(_restore_sentinels(word).lower() in FOLDER_WORDS for word in group)
    return result


def _names_of_start_folder(entries: list[tuple[str, list[str]]]) -> set[str]:
    """The variables that hold the folder a command starts in: `ROOT=$PWD` before any cd."""

    names: set[str] = set()
    for entry in entries:
        if _changes_folder([entry]):
            break
        group = entry[1]
        for word in _with_whole_substitutions(group):
            match = START_FOLDER_RE.match(_restore_sentinels(word))
            if match:
                names.add(match.group("name"))
    return names


def _with_shell_folder(words: list[str]) -> list[str]:
    """The words with `NAME=$(pwd)` and `NAME=$PWD` read as a name in the shell's folder.

    The name stays the variable's own, so inside the project the gates see the same target as for
    any value the hook cannot read.
    """

    return [
        SHELL_FOLDER_RE.sub(lambda m: f"{m.group('name')}=./{UNREAD_NAME}{m.group('name')}", word)
        for word in words
    ]


def _with_whole_substitutions(words: list[str]) -> list[str]:
    """The words with each `$(…)` that the tokenizer split joined again."""

    result: list[str] = []
    index = 0
    while index < len(words):
        word, taken = words[index], 1
        if "$(" in word:
            while word.count("(") > word.count(")") and index + taken < len(words):
                word = f"{word} {words[index + taken]}"
                taken += 1
            if word.count("(") > word.count(")"):
                word, taken = words[index], 1  # it ends in another group
        result.append(word)
        index += taken
    return result


def _with_known_outputs(words: list[str]) -> list[str]:
    """The words of a group with the substitutions whose output is known in kind read as that.

    `$(date …)`, `$(basename …)` and `$((…))` give a name without a folder.
    """

    result: list[str] = []
    for word in _with_whole_substitutions(words):
        read = NAME_OUTPUT_RE.sub(lambda m: f"{UNREAD_NAME}{m.group(1)}", word)
        # A number is such a name too.
        result.append(ARITHMETIC_RE.sub(f"{UNREAD_NAME}date", read))
    return result


def _with_mktemp_paths(words: list[str]) -> list[str]:
    """The words of a group with `NAME=$(mktemp)` read as a path in the temporary folder."""

    made = f"{tempfile.gettempdir()}/{MKTEMP_NAME}"
    return [
        word if ".." in word else MKTEMP_RE.sub(lambda m: f"{m.group(1)}={made}", word)
        for word in _with_whole_substitutions(words)
    ]


def _variable_values(command: str) -> list[VariableValues]:
    """The values each variable may hold where each group of `_command_entries` runs.

    A command that runs once from start to end gives each variable the value of its latest
    assignment. One that may not have run (after `&&`, `||`, or `|`, or feeding a pipe or the
    background) leaves the earlier value possible too, except for the rest of its own `&&` chain,
    which runs only if it did. Where the text's order is not the order things run in (see
    _runs_out_of_order), a variable may hold any value the command assigns anywhere.
    """

    def before(values: VariableValues, name: str) -> list[str | None]:
        return values.get(name, [os.environ.get(name, "")])

    def merged(*parts: list[str | None]) -> list[str | None]:
        return list(dict.fromkeys(value for part in parts for value in part))

    def read(value: str | None) -> list[str | None]:
        return [value, None] if home_like and value and value.startswith(home) else [value]

    entries = _command_entries(command)
    if "TMPDIR=" not in command:  # it may set the folder mktemp uses to one in the project
        entries = [(separator, _with_mktemp_paths(group)) for separator, group in entries]
    entries = [(separator, _with_known_outputs(group)) for separator, group in entries]
    followed = _followed_folders(entries)
    last_move = max(
        (index for index, entry in enumerate(entries) if _changes_folder([entry])), default=-1
    )
    if not _runs_out_of_order(
        [(separator, _with_shell_folder(group)) for separator, group in entries]
    ):
        # The folder still is the shell's own one if nothing after the assignment changes it.
        entries = [
            (
                separator,
                _with_shell_folder(group)
                if followed[index] and index >= last_move
                else group,
            )
            for index, (separator, group) in enumerate(entries)
        ]
    home_like = _quotes_a_tilde(command)
    home = os.path.expanduser("~")
    if _runs_out_of_order(entries):
        seen: dict[str, dict[str | None, None]] = {}  # each name's values, in order
        first: dict[str, int] = {}  # the first group that assigns each name
        for position, (_separator, group) in enumerate(entries):
            found: list[tuple[str, str | None]] = []
            words = [_restore_sentinels(token) for token in group]
            for index, word in enumerate(words):
                if word in NAME_COMMANDS:
                    found += _set_by_command(words[index:])
                match = SHELL_ASSIGNMENT_RE.match(word)
                if match:
                    found.append((match.group("name"), _assigned_value(match)))
                    word = match.group("value")
                found += [(m.group("name"), None) for m in NESTED_ASSIGNMENT_RE.finditer(word)]
            for name, value in found + _set_by_default(words):
                if name not in seen:
                    seen[name] = dict.fromkeys(value for value in before({}, name) if value)
                    first[name] = position
                seen[name].update(dict.fromkeys(read(value)))
        if _changes_folder(entries):
            # A cd inside a subshell or a branch may leave the shell where it was.
            seen.setdefault("PWD", dict.fromkeys([".", None]))
        return [
            _AnyOrderValues(seen, first, position, names)
            for position, names in enumerate(_surely_set(entries))
        ]

    timeline: list[VariableValues] = []
    values: VariableValues = {}
    held: VariableValues = {}  # values from before an assignment inside the current && chain
    latest: VariableValues = {}  # what the group before this one assigned
    for index, (separator, group) in enumerate(entries):
        chosen = latest if separator == "||" else {}
        latest = {}
        if separator != "&&":
            for name, earlier in held.items():
                values[name] = merged(earlier, values[name])
            held = {}
        timeline.append(dict(values))
        if not followed[index]:
            timeline[-1].setdefault("PWD", [".", None])
        for name, value in _set_by_default([_restore_sentinels(token) for token in group]):
            values[name] = merged([known for known in before(values, name) if known], [value])
        following = entries[index + 1][0] if index + 1 < len(entries) else "\n"
        for name, value in _group_assignments(group):
            latest[name] = read(value)
            if name in chosen:  # `test && NAME=a || NAME=b` sets one of the two
                values[name] = merged(chosen[name], read(value))
                continue
            maybe_unset = value == f"./${name}"  # `read` may fail and keep the earlier value
            if maybe_unset or following in {"|", "&"} or separator in {"||", "|"}:
                values[name] = merged(before(values, name), read(value))
                continue
            if separator == "&&":
                held[name] = merged(held.get(name, []), before(values, name))
            values[name] = read(value)
    return timeline


def expand_variable_operand(
    operand: str, values: VariableValues, for_cd: bool = False, for_delete: bool = False
) -> list[str]:
    """What an operand `$NAME/rest` or `${NAME}/rest` may name, given the variables' values.

    A name the command does not assign is read from the hook's environment. A form the hook
    cannot expand stays as written. For a cd that reads as failed, so the shell is kept where it
    was — the fail-closed reading the tracker already applies. So does a cd to an empty value,
    which moves the shell nowhere. For a delete, `"$NAME/"` with an empty value would be `/`, which
    no command means, so that form is left out.
    """

    text = operand
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"":
        text = text[1:-1]  # non-POSIX shlex keeps the quotes
    if not SHELL_VARIABLE_RE.match(text) and not re.match(r"/|~|\.\./|[A-Za-z]:[\\/]", text):
        return [operand]

    def drop_root(forms: list[str], following: str) -> list[str]:
        if for_delete and text.startswith("$") and following.startswith("/"):
            return [form for form in forms if form]
        return forms

    forms = [""]
    as_written = False
    position = 0
    for match in SHELL_VARIABLE_RE.finditer(text):
        name = match.group("braced") or match.group("bare")
        if name in values:
            known = values[name]
        elif name == "PWD":
            known = ["."]  # the folder the shell is in here, not the hook process's
        else:
            known = [None if name == "OLDPWD" else os.environ.get(name) or None]
        if match.start() == 0:
            forms = [value for value in known if value is not None]
            as_written = None in known
        else:
            between = text[position : match.start()]
            # A value the hook cannot read keeps the reading as written beside the known ones.
            read = [
                match.group(0) if value in {None, f"./${name}"} else value for value in known
            ]
            forms = drop_root(forms, between)
            forms = [form + between + value for form in forms for value in dict.fromkeys(read)]
        position = match.end()
        if len(forms) > MAX_VARIABLE_FORMS:
            return [operand]
    expanded = [form + text[position:] for form in drop_root(forms, text[position:])]
    as_written = as_written or (for_cd and "" in expanded)
    expanded = [form for form in expanded if form]
    return list(dict.fromkeys(expanded + ([operand] if as_written or not expanded else [])))


def _command_entries(command: str) -> list[tuple[str, list[str]]]:
    """(separator before it, sentinel-carrying tokens) per simple command."""

    simple: list[str] = []
    entries: list[tuple[str, list[str]]] = []
    previous_separator = ""
    # Grouping uses the sentinel-carrying tokens: only a REAL (unquoted,
    # unescaped) `;`/`&`/`|` is a separator. A find `-exec … \;` terminator is a
    # sentinel, so it never splits the group and a trailing `-delete` stays in.
    for token in shell_tokens(command) + ["\n"]:
        if _is_separator(token):
            if simple:
                entries.append((previous_separator, simple))
            elif previous_separator in {"&&", "||", "|", "&"}:
                continue  # a line may end with an operator and a comment
            simple = []
            previous_separator = token
        else:
            simple.append(token)
    return entries


def _command_groups(
    command: str,
    workspace_root: Path | None = None,
    expand_variables: bool = False,
    follow_and_chains: bool = False,
) -> list[tuple[list[Path], str, list[str]]]:
    """(possible-cwd anchors, command name, restored tokens) per simple
    command, with cd/pushd/popd groups consumed into the anchor tracking.

    Relative operands are anchored where the shell IS: a preceding `cd` group
    rebases them (`cd build && find . -delete` traverses build, not the
    workspace). Control flow is not evaluated, so the tracker keeps a SET of
    possible cwds: a cd whose own execution is conditional (preceded by
    `&&`/`||`/`|`, e.g. `false && cd build ; rm -rf .stage`) ADDS the rebased
    state alongside the previous ones; a definite cd (first group or after
    `;`/newline) replaces them. Consumers must treat a hit from ANY possible
    anchor as a hit — fail closed.

    Two opt-ins serve the write and delete target lists. `expand_variables` expands a
    leading variable in a cd/pushd/mkdir operand (`S=/x && cd $S`) to every value it may
    hold there (see _variable_values). `follow_and_chains`
    reads a cd joined only by `&&` as taken for the rest of that chain: in
    `a && cd d && b`, `b` runs only if the cd ran. The anchors from before the
    cd come back when the chain ends at `;`/newline or meets `||`/`|`/`&`,
    because the chain may have stopped before the cd. The `.stage` delete check
    passes neither, so it keeps every possible cwd."""
    anchors: list[Path] = []
    if workspace_root is not None:
        try:
            anchors = [workspace_root.resolve()]
        except (OSError, RuntimeError):
            anchors = [workspace_root]
    tracker = _CwdTracker(anchors)

    entries = _command_entries(command)
    timeline = _variable_values(command) if expand_variables else []
    groups: list[tuple[list[Path], str, list[str]]] = []
    held: list[Path] = []  # anchors from before a cd taken inside the current && chain
    start_names = _names_of_start_folder(entries)
    for index, (separator, raw_group) in enumerate(entries):
        values = timeline[index] if expand_variables else {}
        if held and separator != "&&":
            # The chain ended or branched, and it may have stopped before the cd.
            tracker.anchors = _dedup_dirs(held + tracker.anchors)
            held = []
        # Groups carry their SENTINELS: a quoted/escaped operator must stay
        # distinguishable from a real one until each consumer has classified
        # redirects; consumers restore per token. Names classify on a
        # restored copy. Peel leading builtin-capable wrappers
        # (`command cd x`) so the real command is classified, and map
        # PowerShell cwd verbs to POSIX.
        group = list(raw_group)
        head = 0
        while head < len(group) - 1 and Path(_restore_sentinels(group[head])).name.lower() in COMMAND_WRAPPERS:
            head += 1
        group = group[head:]
        head_name = Path(_restore_sentinels(group[0])).name.lower()
        name = POWERSHELL_CWD.get(head_name, head_name)
        # cwd-changing groups are consumed into the tracker but still yielded
        # (with their PRE-change anchors): a redirect on the cd itself
        # (`cd build > log`) writes where the shell was.
        if name in {"mkdir", "md"} and workspace_root is not None:
            # A later cd may enter a directory this very command creates
            # (`mkdir scratch && cd scratch && …`) — record every prefix the
            # mkdir would materialize so the tracker can follow. Extra
            # candidates only ADD possible anchors (fail closed).
            names = [_restore_sentinels(t) for t in _strip_redirections(list(group[1:]))]
            names = [token for token in names if not token.startswith("-")]
            if expand_variables:
                names = [form for token in names for form in expand_variable_operand(token, values)]
            for token in names:
                text = clean_path_text(token)
                if not text:
                    continue
                try:
                    base = Path(text).expanduser()
                except RuntimeError:
                    base = Path(text)
                starts = (
                    [Path(base.anchor)] if base.is_absolute() else list(tracker.anchors)
                )
                segments = base.parts[1:] if base.is_absolute() else base.parts
                for start in starts:
                    cursor = start
                    for segment in segments:
                        if segment == ".":
                            continue
                        cursor = cursor.parent if segment == ".." else cursor / segment
                        tracker.created.add(cursor)
        if name in {"cd", "pushd", "popd"} and workspace_root is not None:
            groups.append((list(tracker.anchors), name, group))
            positional = [_restore_sentinels(t) for t in _strip_redirections(list(group[1:]))]
            if name == "cd" and _cd_has_unknown_option(positional):
                continue  # bash rejects the option → cwd unchanged
            pushd_no_cd = name == "pushd" and "-n" in positional
            operands = _cd_operands(positional)
            has_dash = "-" in positional and not operands
            if pushd_no_cd:  # `pushd -n DIR` edits the stack only — cwd unchanged
                continue
            # A cd whose own execution is conditional (after `&&`/`||`/`|`) may
            # not have run; a cd feeding a pipeline (`cd build | …`) or backgrounded
            # (`cd build & …`) runs in a subshell and never changes the caller's
            # cwd. Keep both states in those cases.
            next_separator = entries[index + 1][0] if index + 1 < len(entries) else "\n"
            conditional = separator in {"&&", "||", "|"} or next_separator in {"|", "&"}
            if follow_and_chains and separator == "&&" and next_separator not in {"|", "&"}:
                # The rest of this && chain runs only if the cd ran; hold the earlier
                # anchors until the chain ends.
                held = _dedup_dirs(held + tracker.anchors)
                conditional = False
            back = RETURN_FOLDER_RE.match(operands[0]) if len(operands) == 1 else None
            # Where `cd "$ROOT/lib"`, `cd "$OLDPWD"`, or `cd /project/l*` may lead.
            returns: list[Path] = []
            if len(operands) == 1 and re.search(r"[*?\[]", operands[0]):
                for anchor in tracker.anchors:
                    pattern = os.path.join(anchor, os.path.expanduser(operands[0].strip("\"'")))
                    returns += [Path(found) for found in _matches(pattern) or []]
            if back:
                named = back.group("braced") or back.group("bare")
                earlier = tracker.oldpwd if named in {None, "OLDPWD"} else []
                for folder in anchors if named in start_names else earlier:
                    rest = clean_path_text((back.group("rest") or "").strip("\"'"))
                    reached = _walk_cd(folder, f".{rest}", tracker.created)
                    returns.append(reached or folder / rest.lstrip("/"))
            if expand_variables and len(operands) == 1:
                forms = expand_variable_operand(operands[0], values, for_cd=True)
                guessed = isinstance(values, _AnyOrderValues) and (
                    len(forms) > 1 or "$" in operands[0][1:]
                )
                if guessed or any(MKTEMP_NAME in form for form in forms):
                    conditional = True  # the folder is a guess, so the earlier one counts too
                tracker.apply_any(name, forms, conditional)
            else:
                tracker.apply(name, operands, has_dash, conditional)
            tracker.anchors = _dedup_dirs(tracker.anchors + returns)
            continue
        groups.append((list(tracker.anchors), name, group))
        if name == "eval" and any("cd" in word or "popd" in word for word in group):
            tracker.anchors = _dedup_dirs(tracker.anchors + tracker.oldpwd)  # `eval "cd -"`
    return groups


def _interpreter_family(command_word: str) -> str | None:
    """Explicit interpreter family for a case-sensitive command basename.

    Version suffixes are accepted so names such as `python3.11` count without
    broad prefix matching that would misclassify unrelated commands such as
    `python-config` or `shred`.
    """
    basename = Path(command_word).name
    for name in sorted(INLINE_INTERPRETERS, key=len, reverse=True):
        if basename == name:
            return name
        if basename.startswith(name) and INTERPRETER_VERSION_SUFFIX_RE.fullmatch(
            basename[len(name) :]
        ):
            return name
    return None


def _has_inline_option(family: str, arguments: list[str]) -> bool:
    """Whether interpreter options select inline code before a script/module."""
    for argument in arguments:
        if argument == "--":
            return False
        if argument == "-m":
            return False
        if argument == "-c" and family in INLINE_INTERPRETERS:
            return True
        if argument == "-e" and family in INLINE_E_INTERPRETERS:
            return True
    return False


def interpreter_inline_stage_write(command: str) -> bool:
    """Whether opaque inline interpreter code may act on the Stage tree.

    The `.stage` check deliberately scans the unmodified command, including
    heredoc bodies, so computed paths such as `Path('.stage') / relative` are
    visible. Interpreter bodies remain opaque: `-c`, supported `-e`, or a
    structural heredoc on the interpreter's own command group therefore fail
    closed, while named scripts and `-m` module invocations remain inspectable
    command forms.
    """
    if ".stage" not in command:
        return False

    for _anchors, _name, raw_group in _command_groups(command):
        group_has_heredoc = any(HEREDOC_TOKEN_RE.match(token) for token in raw_group)
        group = [_restore_sentinels(token) for token in raw_group]
        if not group:
            continue
        command_word = group[0]
        heredoc_match = HEREDOC_TOKEN_RE.match(command_word)
        if heredoc_match and heredoc_match.end() < len(command_word):
            command_word = command_word[: command_word.find("<<")]
        family = _interpreter_family(command_word)
        if family is None:
            continue
        if group_has_heredoc or _has_inline_option(family, group[1:]):
            return True
    return False


def command_deletes_stage(command: str, workspace_root: Path | None = None) -> bool:
    """Whether either reading of a shell command removes the whole `.stage` tree."""

    return any(_deletes_stage(reading, workspace_root) for reading in shell_readings(command))


def _deletes_stage(command: str, workspace_root: Path | None) -> bool:
    """Whether a shell command recursively removes the whole `.stage` tree.

    Tokenized (not a free-text regex) so recursive flags in any spelling are
    caught: `rm -r/-R/-rf/--recursive`, PowerShell `Remove-Item -Recurse`,
    Windows `rmdir /s`, and `find <.stage> -delete`/`-exec|-execdir rm`.
    Operands are resolved through symlinks when workspace_root is given.
    Non-recursive `rm .stage` cannot remove a directory, so it is not blocked.
    Classification denies if ANY possible cwd anchor removes the Stage tree
    (see _command_groups) — fail closed.
    """

    def hits_stage(arg: str, anchors: list[Path]) -> bool:
        if not anchors:
            return _targets_stage_root(arg, workspace_root)
        return any(
            _targets_stage_root(arg, workspace_root, base_dir=anchor)
            for anchor in anchors
        )

    readings = _group_readings(command, workspace_root, for_targets=False)
    for anchors, name, raw_group, values in readings:
        group = []
        for tok in raw_group:
            word = _without_group_end(_restore_sentinels(tok))
            if tok and not word:
                continue  # a lone `)` ends a subshell and names no folder
            # The word as written stays judged beside what it may name.
            group += dict.fromkeys([word, *expand_variable_operand(word, values, for_delete=True)])
        flags = [tok for tok in group[1:] if tok.startswith("-") or tok.startswith("/")]
        # Path operands = anything not a `-` flag. A leading `/` is an ABSOLUTE
        # PATH on Unix (`/ws/.stage`), not a flag — Windows switches like `/s`
        # stay in `flags` but never match `_targets_stage_root`, so keeping them
        # in `args` too is harmless and lets absolute `.stage` targets be seen.
        args = [tok for tok in group[1:] if not tok.startswith("-")]
        if name == "rm":
            recursive = any(
                tok == "--recursive" or (tok.startswith("-") and not tok.startswith("--") and "r" in tok.lower())
                for tok in flags
            )
            if recursive and any(hits_stage(arg, anchors) for arg in args):
                return True
        elif name == "rmdir":
            if any(flag.lower() in {"/s", "-s", "--recursive"} for flag in flags) and any(
                hits_stage(arg, anchors) for arg in args
            ):
                return True
        elif name in {"remove-item", "ri", "rd", "del", "erase"}:
            recursive = any(flag.lower() in {"-recurse", "-r", "/s"} for flag in flags)
            force = any(flag.lower() in {"-force", "-f"} for flag in flags)
            if (recursive or force) and any(hits_stage(arg, anchors) for arg in group[1:]):
                return True
        elif name == "find":
            # find's start paths are the operands before the first expression.
            # Pre-path traversal/debug options (`find [-H|-L|-P] [-E…] [-Olevel]
            # [-D opts] [-f path] path…`) are skipped — stopping at them would
            # record no roots and wave `find -L .stage -delete` through. A
            # destructive action is `-delete`, or `-exec|-execdir` running
            # rm/rmdir/unlink ON THE DISCOVERED entry (`{}`) — not on an
            # unrelated file (`find .stage -exec rm /tmp/lock \\;`).
            roots: list[str] = []
            idx = 1
            after_ddash = False  # every operand past `--` is a start path
            while idx < len(group):
                tok = group[idx]
                if after_ddash:
                    if tok in {"(", "!"} or (tok.startswith("-") and len(tok) > 1 and tok[1].isalpha()):
                        break  # first expression primary ends the root list
                    roots.append(tok)
                    idx += 1
                    continue
                if tok == "--":  # end of options — start paths follow
                    after_ddash = True
                    idx += 1
                    continue
                if tok in FIND_PRE_PATH_FLAGS or FIND_PRE_PATH_CLUSTER_RE.fullmatch(tok):
                    idx += 1
                    continue
                if tok.startswith("-O"):  # GNU -Olevel (attached argument)
                    idx += 1
                    continue
                if tok == "-D":  # GNU debug options: consumes one argument
                    idx += 2
                    continue
                if tok == "-f":  # BSD: `-f path` names a start path
                    if idx + 1 < len(group):
                        roots.append(group[idx + 1])
                    idx += 2
                    continue
                if tok.startswith("-") or tok in {"(", "!"}:
                    break
                roots.append(tok)
                idx += 1
            deletes = False
            for idx, tok in enumerate(group):
                if tok == "-delete":
                    deletes = True
                    break
                if tok in {"-exec", "-execdir"} and idx + 1 < len(group):
                    if Path(group[idx + 1]).name in {"rm", "rmdir", "unlink"} and _find_exec_hits_found(group[idx + 1:]):
                        deletes = True
                        break
            if not roots:
                # GNU find roots at the effective current directory when no
                # start path is given (`find -delete`).
                roots.append(".")
            # `-H`/`-L` (pre-path, possibly clustered: `-Lx`) and `-follow`
            # (expression) make find traverse a symlink root instead of
            # visiting the link itself. POSIX honors the LAST of -H/-L/-P, so
            # scan in order (`find -L -P alias` runs in -P mode); a later
            # `-follow` turns following back on. Tokens INSIDE an `-exec`/
            # `-execdir` clause are the program's own arguments (`-exec echo -P
            # {}`) — skip to the terminator so they cannot pose as find options.
            follows = False
            i = 0
            while i < len(group):
                tok = group[i]
                if tok in {"-exec", "-execdir"}:
                    i += 1
                    while i < len(group) and group[i] not in {";", "+", "\\;"}:
                        i += 1
                    i += 1
                    continue
                if tok == "-follow":
                    follows = True
                elif FIND_PRE_PATH_CLUSTER_RE.fullmatch(tok):
                    for ch in tok[1:]:
                        if ch in "HL":
                            follows = True
                        elif ch == "P":
                            follows = False
                i += 1

            def find_root_hits(arg: str) -> bool:
                if not anchors:
                    return _targets_stage_root(arg, workspace_root, follow_symlinks=follows)
                return any(
                    _targets_stage_root(
                        arg, workspace_root, follow_symlinks=follows, base_dir=anchor
                    )
                    for anchor in anchors
                )

            if deletes and any(find_root_hits(arg) for arg in roots):
                return True
    return False


def _find_exec_hits_found(rest: list[str]) -> bool:
    """Whether a `find -exec CMD …` clause passes the discovered path (`{}`) to
    the destructive command before its terminator (`;` / `+`)."""
    for tok in rest[1:]:
        if tok in {";", "+", "\\;"}:
            break
        if "{}" in tok:
            return True
    return False


OUT_REDIRECT_BARE_RE = re.compile(r"^(?:\d*>>?|[&]>>?)$")
OUT_REDIRECT_ATTACHED_RE = re.compile(r"^(?:\d*>>?|[&]>>?)(?P<path>.+)$")


# A redirect INSIDE a command substitution executes when the substitution
# runs — scan a substitution-bearing token's text for output redirects.
SUBSTITUTION_REDIRECT_RE = re.compile(r"(?:^|[\s(])(?:\d*>>?|&>>?)\s*(?P<path>[^&|;\s)]+)")


def _output_redirect_targets(raw_group: list[str]) -> list[str]:
    """OUTPUT-redirect targets among one command group's SENTINEL-carrying
    tokens: a bare operator (`>`, `>>`, `2>`, `&>`) takes the following token;
    an attached form (`>/dev/null`, `2>>log`) carries its own. A quoted or
    escaped `>` is a sentinel here, so it is data, not a redirect; fd
    duplications (`2>&1`) are not file writes. A token carrying a command
    substitution is additionally text-scanned — its inner redirect executes
    with the substitution. Returned targets are sentinel-restored."""
    targets: list[str] = []

    def add(raw: str) -> None:
        restored = _restore_sentinels(raw)
        if restored and not restored.startswith("&"):
            targets.append(restored)

    skip_next = False
    for index, token in enumerate(raw_group):
        if skip_next:
            skip_next = False
            continue
        if OUT_REDIRECT_BARE_RE.match(token):
            if index + 1 < len(raw_group):
                add(raw_group[index + 1])
            skip_next = True
            continue
        match = OUT_REDIRECT_ATTACHED_RE.match(token)
        if match:
            add(match.group("path"))
        if "$(" in token or "`" in token:
            for inner in SUBSTITUTION_REDIRECT_RE.finditer(
                token.translate(_SOFT_REDIRECT_REVERSE)
            ):
                candidate = _restore_sentinels(inner.group("path"))
                if not candidate.startswith("&"):
                    targets.append(candidate)
    return targets


def _positional_operands(tokens: list[str]) -> list[str]:
    """Non-flag operands with `--` ending option parsing."""
    operands: list[str] = []
    after_ddash = False
    for token in tokens:
        if after_ddash:
            operands.append(token)
        elif token == "--":
            after_ddash = True
        elif token.startswith("-"):
            continue
        else:
            operands.append(token)
    return operands


class _TargetList:
    """Targets of one command: as written, and with a leading variable expanded.

    The `.stage` gates judge `paths`, where a variable passes through as a literal. The scope
    report and the registration gate judge `expansions`, which maps each of those paths to what
    it may name where the command uses it. One path used under two values keeps both.
    """

    def __init__(self, command: str) -> None:
        self.quotes_a_tilde = _quotes_a_tilde(command)
        self.paths: list[str] = []
        self.expansions: dict[str, list[str]] = {}

    def add(self, raw: str, anchors: list[Path], values: VariableValues) -> None:
        raw = _without_group_end(raw.strip("\"'"))  # a lone `)` ends a subshell and is no file
        # Keep `..` intact (see collect_explicit_paths) for symlink-safe resolve.
        text = clean_path_text(raw)
        if not text:
            return
        if text.startswith("~") and raw.startswith("./"):
            text = f"./{text}"  # `./~/a` is in a folder named ~ here, not in the home folder
        written = self._anchored(text, anchors)
        # A variable the hook cannot read may name the project from any folder, so its target
        # stays relative, which the callers read as a project path.
        unread = SHELL_VARIABLE_RE.match(text) is not None
        expanded = [
            [form] if unread and form == text else self._anchored(form, anchors)
            for form in expand_variable_operand(text, values)
        ]
        if text.startswith("~") and self.quotes_a_tilde and anchors:
            expanded.append([str(anchor / text) for anchor in anchors])
        for index, path in enumerate(written):
            if path not in self.paths:
                self.paths.append(path)
            named = self.expansions.setdefault(path, [])
            for form in expanded:
                # An expanded absolute path has one form whatever the possible folders are, and a
                # ~ path is written once whatever they are.
                last = len(form) - 1
                values_here = form if len(form) > len(written) else [form[min(index, last)]]
                named.extend(value for value in values_here if value not in named)

    @staticmethod
    def _anchored(text: str, anchors: list[Path]) -> list[str]:
        try:
            path = Path(text)
            absolute = (path.expanduser() if text.startswith("~") else path).is_absolute()
        except (RuntimeError, ValueError):
            absolute = False
        if absolute or not anchors:
            return [text]
        return [str(anchor / text) for anchor in anchors]


def _without_group_end(word: str) -> str:
    """An operand without the parenthesis that ends its subshell: `(rm x)`."""

    return word[:-1] if word.endswith(")") and word.count(")") > word.count("(") else word


def _inner_command(name: str, raw_group: list[str]) -> tuple[str, list[str]]:
    """The command of a group that opens with `do`, `then`, `NAME=value`, or a function's name.

    Only the target lists look past those words: reading a `cd` there as taken could move the
    shell out of the project in a branch that never runs.
    """

    group = list(raw_group)
    while len(group) > 1:
        if group[0] in COMMAND_OPENERS or SHELL_ASSIGNMENT_RE.match(_restore_sentinels(group[0])):
            skip = 1
        elif group[0].endswith("()"):
            skip = 1
        elif group[0] == "function" or group[1] == "()":
            skip = 2
        elif group[1:3] == ["(", ")"]:
            skip = 3
        elif group[0] == "case":  # `case x in x) command`
            skip = next((i for i, word in enumerate(group, start=1) if word.endswith(")")), 0)
        else:
            break
        if not skip or skip >= len(group):
            break
        del group[:skip]
    if ")" in group[1:]:
        # The end of a subshell: `( cp a b ) 2>/dev/null`. Only redirections may follow it.
        del group[group.index(")", 1) :]
    head = _restore_sentinels(group[0])
    if len(group) == len(raw_group) and not head.startswith("("):
        return name, raw_group
    return Path(head.lstrip("(")).name.lower(), group


def _group_readings(
    command: str, workspace_root: Path | None, for_targets: bool = True
) -> Iterator[tuple[list[Path], str, list[str], VariableValues]]:
    """Each group of a command as the tokens show it, and as the command inside it.

    The second reading never replaces the first: what the first names stays judged.
    """

    groups = _command_groups(command, workspace_root, for_targets, for_targets)
    for (anchors, name, raw_group), values in zip(groups, _variable_values(command)):
        yield anchors, name, raw_group, values
        inner_name, inner_group = _inner_command(name, _with_whole_substitutions(raw_group))
        if (inner_name, inner_group) != (name, raw_group):
            yield anchors, inner_name, inner_group, values


def _write_targets(command: str, workspace_root: Path) -> _TargetList:
    """Write targets of a shell command — output-redirect targets plus cp/mv
    destinations, tee targets, and sed -i files — rebased at every possible
    effective cwd (fail closed; see _command_groups). Unexpanded globs and
    variables pass through as literals (best-effort, README §Limits)."""

    targets = _TargetList(command)
    for anchors, name, raw_group, values in _group_readings(command, workspace_root):
        for target in _output_redirect_targets(raw_group):
            targets.add(target, anchors, values)
        positional = [_restore_sentinels(t) for t in _strip_redirections(list(raw_group[1:]))]
        operands = _positional_operands(positional)
        if name in {"cp", "mv"} and len(operands) >= 2:
            targets.add(operands[-1], anchors, values)
        elif name == "tee":
            for operand in operands:
                targets.add(operand, anchors, values)
        elif name == "sed":
            in_place = any(
                token == "-i" or (token.startswith("-i") and token != "-i")
                for token in positional
                if token.startswith("-")
            )
            if in_place and operands:
                targets.add(operands[-1], anchors, values)
    return targets


DELETE_COMMANDS = {"rm", "del", "erase", "remove-item", "ri"}


def _delete_targets(command: str, workspace_root: Path) -> _TargetList:
    """Path operands of file-delete commands, rebased at every possible
    effective cwd (fail closed — any anchor's classification may deny).

    Deleting a governed file is a governed modification, so these operands go
    through the same write-gate pipeline as redirect/cp/mv/tee targets. Flags
    are skipped, `--` ends option parsing, redirections are stripped, and
    unexpanded globs/variables pass through as literals (best-effort, see
    hooks/README.md §Limits)."""

    targets = _TargetList(command)
    for anchors, name, raw_group, values in _group_readings(command, workspace_root):
        if name not in DELETE_COMMANDS:
            continue
        operands: list[str] = []
        after_ddash = False
        for token in [_restore_sentinels(t) for t in _strip_redirections(list(raw_group[1:]))]:
            if after_ddash:
                operands.append(token)
            elif token == "--":
                after_ddash = True
            elif token.startswith("-"):
                continue
            else:
                operands.append(token)
        for operand in operands:
            targets.add(operand, anchors, values)
    return targets


def shell_mutation_targets(
    command: str, workspace_root: Path
) -> tuple[list[str], dict[str, list[str]]]:
    """Write and delete targets of a command, and what each one names once expanded.

    The first value holds the targets as written; the second maps each to its expanded forms.
    """

    expansions: dict[str, list[str]] = {}
    for reading in shell_readings(command):
        for found in (
            _write_targets(reading, workspace_root), _delete_targets(reading, workspace_root)
        ):
            for path in found.paths:
                named = expansions.setdefault(path, [])
                named.extend(value for value in found.expansions[path] if value not in named)
    return list(expansions), expansions
