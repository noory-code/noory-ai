"""The hook fires for the improve tool, on the interpreter and encoding the host provides.

A python.org install on Windows ships `python.exe` and no `python3.exe`, so every command selects
`python` when `OS` is `Windows_NT` and `python3` everywhere else.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

HOOKS_JSON = Path(__file__).parent.parent / "hooks" / "hooks.json"
SELECTOR = 'case "$OS" in Windows_NT) p=python;; *) p=python3;; esac; "$p" '


def test_every_hook_command_selects_the_interpreter_by_host() -> None:
    config = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))
    commands = [
        hook["command"]
        for groups in config["hooks"].values()
        for group in groups
        for hook in group["hooks"]
        if hook.get("type") == "command"
    ]
    assert commands
    for command in commands:
        assert command.startswith(SELECTOR), command
        assert "python3 " not in command[len(SELECTOR) :], command


def _host_matches(matcher: str, tool_name: str) -> bool:
    """How Claude Code applies a matcher: letters, digits, and `_` alone mean the exact name."""
    if re.fullmatch(r"[A-Za-z0-9_|, -]+", matcher):
        return tool_name in re.split(r"[|,]", matcher)
    return re.search(matcher, tool_name) is not None


def test_matcher_names_the_tool_as_the_host_does() -> None:
    config = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))
    matcher = config["hooks"]["PostToolUse"][0]["matcher"]
    assert _host_matches(matcher, "mcp__plugin_evonest_evonest__evonest_improve")  # the plugin
    assert _host_matches(matcher, "mcp__evonest__evonest_improve")  # a manual server entry
    assert not _host_matches(matcher, "mcp__plugin_evonest_evonest__evonest_proposals")


def test_post_improve_reads_utf8_whatever_the_locale(tmp_path: Path) -> None:
    project = tmp_path / "프로젝트"
    proposals = project / ".noory" / "evonest" / "proposals"
    proposals.mkdir(parents=True)
    (proposals / "a.md").write_text("# Proposal: a", encoding="utf-8")
    event = {"tool_input": {"project": str(project)}}
    result = subprocess.run(
        [sys.executable, str(HOOKS_JSON.parent / "post-improve.py")],
        input=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "cp949"},
        timeout=30,
    )
    assert "1 pending" in json.loads(result.stdout)["systemMessage"]
