"""The product as a host runs it: the MCP server over stdio and the command line, on a real
repository.

Only the agent is a stand-in. It is first on a PATH from which every directory with a real `claude`
or `codex` was removed, reads the prompt from stdin, and answers by phase.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from tests.conftest import git, init_repository

PACKAGE = Path(__file__).parent.parent
WAIT = 25.0  # only a failing test waits this long

# Runs as `claude`. The scenario of a project is <its directory name>.json next to this script.
FAKE_AGENT = r"""
import json, re, sys, time
from pathlib import Path

here, cwd = Path(__file__).parent, Path.cwd()
sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
prompt = sys.stdin.read()
phases = {
    "# Observe Phase": "observe",
    "# Plan Phase": "plan",
    "# Execute Phase": "execute",
    "You are helping initialize": "identity",
    "# Scout Phase": "scout",
    "# Update Docs": "update_docs",
}
phase = next((name for start, name in phases.items() if prompt.startswith(start)), None)
calls = here / f"{cwd.name}.calls"
earlier = calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
with calls.open("a", encoding="utf-8") as f:
    f.write(f"{phase}\n")
scenario = json.loads((here / f"{cwd.name}.json").read_text(encoding="utf-8"))
if phase is None:
    sys.exit(f"the stand-in does not know this prompt: {prompt[:80]!r}")
if scenario.get("gate") == phase:
    deadline = time.monotonic() + 20
    while not (here / f"{cwd.name}.gate").exists() and time.monotonic() < deadline:
        time.sleep(0.02)
if phase != "execute":
    answers = scenario.get(phase, [])
    if not answers:
        sys.exit(f"no answer to {phase} in the scenario")
    answer = answers[min(earlier.count(phase), len(answers) - 1)]
    print(answer if isinstance(answer, str) else "```json\n" + json.dumps(answer) + "\n```")
    sys.exit()

plan = prompt.partition("## Plan to Execute")[2]
for title, files in scenario["edits"].items():
    if title in plan:
        for name, text in files.items():
            (cwd / name).write_text(text, encoding="utf-8", newline="\n")
        print("Edited", ", ".join(files))
"""

IDENTITY = "# Shop\n\n## Mission\n\nSell bread to everyone. 빵"
FIX = {"title": "Reject empty orders", "description": "An empty order is accepted."}
BREAK = {"title": "Drop the price check", "description": "It looks unused."}
EDITS = {
    FIX["title"]: {"app.py": "two\nthree\n", "orders.py": "checked\n"},
    BREAK["title"]: {"app.py": "broken\n", "left_over.py": "x\n"},
}


def improvement(item: dict[str, str], priority: str) -> dict[str, Any]:
    return {**item, "id": "001", "category": "bug", "priority": priority, "files": ["app.py"]}


def plan(item: dict[str, str], message: str) -> dict[str, Any]:
    return {"selected_improvement": item["title"], "commit_message": message, "steps": ["edit"]}


def _program(directory: Path, name: str, *command: str) -> None:
    """Make `name` start the command when a program looks it up on PATH."""
    if sys.platform == "win32":
        line = " ".join(f'"{part}"' for part in command)
        (directory / f"{name}.cmd").write_text(f"@{line} %*\n", encoding="utf-8")
    else:
        line = " ".join(f"'{part}'" for part in command)
        path = directory / name
        path.write_text(f'#!/bin/sh\nexec {line} "$@"\n', encoding="utf-8")
        path.chmod(0o755)


class Machine:
    """What the user has: a PATH, an agent, and projects."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.bin = root / "bin"
        self.bin.mkdir()
        agent = self.bin / "agent.py"
        agent.write_text(FAKE_AGENT, encoding="utf-8")
        for name in ("claude", "codex"):
            _program(self.bin, name, sys.executable, str(agent))
        for name in ("python", "python3"):
            _program(self.bin, name, sys.executable)

        # Without the desktop's notification programs: a test run should not show messages.
        unwanted = ("claude", "codex", "notify-send", "osascript", "powershell")
        kept = [
            directory
            for directory in os.environ["PATH"].split(os.pathsep)
            if directory and not any(shutil.which(name, path=directory) for name in unwanted)
        ]
        git_path = shutil.which("git")
        assert git_path
        if shutil.which("git", path=os.pathsep.join(kept)) is None:
            _program(self.bin, "git", git_path)
        if sys.platform != "win32":
            for name in ("sh", "env"):
                if shutil.which(name, path=os.pathsep.join(kept)) is None:
                    _program(self.bin, name, str(shutil.which(name)))
        path = os.pathsep.join([str(self.bin), *kept])
        for name in ("claude", "codex"):
            found = shutil.which(name, path=path)
            assert found and Path(found).parent == self.bin, f"a real {name} is within reach"

        (root / "gitconfig").write_text("", encoding="utf-8")
        self.env = {k: v for k, v in os.environ.items() if not k.upper().startswith("EVONEST_")}
        self.env.update(
            PATH=path,
            PYTHONPATH=os.pathsep.join([str(PACKAGE / "src"), os.environ.get("PYTHONPATH", "")]),
            PYTHONUTF8="0",
            GIT_CONFIG_GLOBAL=str(root / "gitconfig"),
            GIT_CONFIG_NOSYSTEM="1",
        )

    def project(self, name: str, **scenario: Any) -> Path:
        """A repository with a test script that fails once app.py says "broken"."""
        path = self.root / name
        path.mkdir()
        init_repository(path)
        files = {
            "app.py": "one\n",
            "notes.txt": "mine\n",
            "check.py": "import sys\nsys.exit('broken' in open('app.py').read())\n",
        }
        for file, text in files.items():
            (path / file).write_text(text, encoding="utf-8", newline="\n")
        git(path, "add", ".")
        git(path, "commit", "-q", "-m", "start")
        scenario = {"identity": [IDENTITY], "edits": EDITS, **scenario}
        (self.bin / f"{name}.json").write_text(json.dumps(scenario), encoding="utf-8")
        return path

    def agent_calls(self, project: Path) -> list[str]:
        calls = self.bin / f"{project.name}.calls"
        return calls.read_text(encoding="utf-8").split() if calls.exists() else []

    def open_gate(self, project: Path) -> None:
        (self.bin / f"{project.name}.gate").touch()

    def cli(self, *args: str | Path, cwd: Path | None = None, answer: str = "") -> Any:
        """Run `evonest <args>`. The console script calls the same main() as `-m evonest`."""
        return subprocess.run(
            [sys.executable, "-m", "evonest", *map(str, args)],
            input=answer,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=cwd or self.root,
            env=self.env | {"PYTHONIOENCODING": "utf-8"},
            timeout=WAIT,
        )


class Host:
    """An MCP host with the server as its child process."""

    def __init__(self, machine: Machine) -> None:
        self._errors = (machine.root / "server-stderr.txt").open("w+", encoding="utf-8")
        self.process = subprocess.Popen(
            [sys.executable, "-m", "evonest"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=self._errors,
            cwd=machine.root,
            env=machine.env,
        )
        self._answers: dict[int, dict[str, Any]] = {}
        self._not_protocol: list[bytes] = []
        self._changed = threading.Condition()
        self._last_id = 0
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        assert self.process.stdout
        for line in self.process.stdout:
            with self._changed:
                try:
                    message = json.loads(line)
                    if "id" in message:
                        self._answers[message["id"]] = message
                except ValueError:
                    self._not_protocol.append(line)
                self._changed.notify_all()

    def _send(self, message: dict[str, Any]) -> None:
        assert self.process.stdin
        line = json.dumps({"jsonrpc": "2.0", **message}, ensure_ascii=False)
        self.process.stdin.write(line.encode("utf-8") + b"\n")
        self.process.stdin.flush()

    def send(self, method: str, **params: Any) -> int:
        self._last_id += 1
        self._send({"id": self._last_id, "method": method, "params": params})
        return self._last_id

    def answered(self, request: int) -> bool:
        return request in self._answers

    def answer(self, request: int) -> dict[str, Any]:
        with self._changed:
            arrived = self._changed.wait_for(lambda: request in self._answers, WAIT)
        assert arrived, f"no answer. stderr:\n{self.errors()}"
        assert not self._not_protocol, self._not_protocol
        return self._answers[request]["result"]  # type: ignore[no-any-return]

    def errors(self) -> str:
        return Path(self._errors.name).read_text(encoding="utf-8", errors="replace")[-3000:]

    def initialize(self) -> dict[str, Any]:
        info = {"name": "test", "version": "1"}
        request = self.send(
            "initialize", protocolVersion="2024-11-05", capabilities={}, clientInfo=info
        )
        result = self.answer(request)
        self._send({"method": "notifications/initialized"})
        return result

    def start(self, tool: str, **arguments: Any) -> int:
        plain = {k: str(v) if isinstance(v, Path) else v for k, v in arguments.items()}
        return self.send("tools/call", name=tool, arguments=plain)

    def text(self, request: int) -> tuple[bool, str]:
        result = self.answer(request)
        text = "\n".join(part["text"] for part in result["content"])
        return bool(result.get("isError")), text

    def call(self, tool: str, **arguments: Any) -> str:
        failed, text = self.text(self.start(tool, **arguments))
        assert not failed, text
        return text

    def close(self) -> int:
        assert self.process.stdin
        self.process.stdin.close()
        try:
            return self.process.wait(timeout=10)
        finally:
            self.process.kill()
            self._errors.close()


@pytest.fixture(scope="module")
def machine(tmp_path_factory: pytest.TempPathFactory) -> Machine:
    return Machine(tmp_path_factory.mktemp("machine"))


@pytest.fixture(scope="module")
def host(machine: Machine) -> Iterator[Host]:
    probe = [sys.executable, "-c", "import mcp.server.fastmcp"]
    if subprocess.run(probe, env=machine.env, capture_output=True).returncode != 0:
        pytest.skip("the server needs mcp 1.x: mcp.server.fastmcp cannot be imported")
    host = Host(machine)
    try:
        host.server = host.initialize()["serverInfo"]  # type: ignore[attr-defined]
        yield host
        assert host.close() == 0  # the host closes stdin to end the server
    finally:
        host.process.kill()


def wait_for(condition: Callable[[], bool], what: Callable[[], str]) -> None:
    deadline = time.monotonic() + WAIT
    while not condition():
        assert time.monotonic() < deadline, what()
        time.sleep(0.02)


def finished_log(project: Path, command: str) -> str:
    """Wait for a background run the way the slash commands tell the host to."""
    log = project / ".noory" / "evonest" / "logs" / "current.log"

    def read() -> str:
        return log.read_text(encoding="utf-8") if log.exists() else "(no log)"

    wait_for(lambda: re.search(rf"evonest {command} (completed|failed):", read()) is not None, read)
    return read()


def committed(project: Path, revision: str = "HEAD") -> tuple[str, list[str]]:
    """Subject and files of a commit."""
    subject, *files = git(project, "show", "--format=%s", "--name-only", revision).splitlines()
    return subject, sorted(f for f in files if f)


def user_changes(project: Path) -> None:
    (project / "notes.txt").write_text("mine, not finished\n", encoding="utf-8", newline="\n")
    (project / "scratch.txt").write_text("private\n", encoding="utf-8", newline="\n")


def check_user_changes(project: Path) -> None:
    assert (project / "notes.txt").read_text(encoding="utf-8") == "mine, not finished\n"
    assert (project / "scratch.txt").read_text(encoding="utf-8") == "private\n"
    assert git(project, "stash", "list") == ""


# ── The MCP server ───────────────────────────────────────


def test_first_use_from_init_to_the_commit(machine: Machine, host: Host) -> None:
    """The way through the README, in a project whose path has a space and Korean in it."""
    found = {"improvements": [improvement(BREAK, "low"), improvement(FIX, "high")]}
    project = machine.project("my shop 가게", observe=[found])
    user_changes(project)

    assert "Initialized" in host.call("evonest_init", path=project)
    assert host.call("evonest_identity", project=project) == IDENTITY
    settings = {"verify": {"test": "python check.py"}}
    assert "Updated: verify" in host.call("evonest_config", project=project, settings=settings)

    assert "Analyze started" in host.call("evonest_analyze", project=project)
    assert "Analyze complete: 2 proposals saved" in finished_log(project, "analyze")
    assert git(project, "log", "--format=%s") == "start"  # no code change yet

    listed = host.call("evonest_proposals", project=project)
    first, second = re.findall(r"^ +(\S+\.md)$", listed, re.MULTILINE)
    assert "reject-empty-orders" in first and "drop-the-price-check" in second

    done = host.call("evonest_improve", project=project)
    assert "Improve complete: improve: reject empty orders" in done
    assert committed(project) == ("improve: reject empty orders", ["app.py", "orders.py"])
    check_user_changes(project)

    failed = host.call("evonest_improve", project=project, proposal_id=second)
    assert "Improve failed: tests: FAILED" in failed
    assert committed(project)[0] == "improve: reject empty orders"
    assert not (project / "left_over.py").exists()
    check_user_changes(project)
    listed = host.call("evonest_proposals", project=project)
    assert second in listed and first not in listed
    assert machine.agent_calls(project) == ["identity", "observe", "execute", "execute"]


def test_evolve_in_the_background_pauses_resumes_and_cancels(machine: Machine, host: Host) -> None:
    project = machine.project(
        "cautious",
        observe=[{"improvements": [improvement(FIX, "high")]}],
        plan=[plan(FIX, "fix(shop): reject empty orders")],
    )
    host.call("evonest_init", path=project)
    options = {"project": project, "cycles": 1, "no_meta": True, "no_scout": True}
    resume = "No paused cautious session found."
    assert host.call("evonest_evolve", project=project, resume=True) == resume

    assert "cautious mode" in host.call("evonest_evolve", cautious=True, **options)
    assert "CAUTIOUS MODE: Paused after Plan phase" in finished_log(project, "evolve")
    assert "cancelled" in host.call("evonest_evolve", project=project, resume=False)
    assert host.call("evonest_evolve", project=project, resume=True) == resume
    assert "execute" not in machine.agent_calls(project)

    host.call("evonest_evolve", cautious=True, **options)
    finished_log(project, "evolve")
    assert git(project, "log", "--format=%s") == "start"
    assert "Resumed" in host.call("evonest_evolve", project=project, resume=True)
    assert "Cautious evolve complete" in finished_log(project, "evolve")
    assert committed(project) == ("fix(shop): reject empty orders", ["app.py", "orders.py"])
    assert "Cycles: 1 (success: 1" in host.call("evonest_status", project=project)
    assert "fix(shop): reject empty orders" in host.call("evonest_history", project=project)
    assert "Success rate: 100% (1/1)" in host.call("evonest_progress", project=project)


def test_server_answers_while_improve_runs(machine: Machine, host: Host) -> None:
    project = machine.project(
        "busy", observe=[{"improvements": [improvement(FIX, "high")]}], gate="execute"
    )
    host.call("evonest_init", path=project)
    host.call("evonest_analyze", project=project)
    finished_log(project, "analyze")

    improve = host.start("evonest_improve", project=project)
    wait_for(lambda: "execute" in machine.agent_calls(project), host.errors)
    try:
        assert "Running: yes" in host.call("evonest_status", project=project)
        refused, reason = host.text(host.start("evonest_analyze", project=project))
        assert refused and "Another evonest run is active" in reason
        assert not host.answered(improve)
    finally:
        machine.open_gate(project)
    assert "Improve complete" in host.text(improve)[1]
    assert "Running: no" in host.call("evonest_status", project=project)


def test_a_second_run_started_at_once_is_refused(machine: Machine, host: Host) -> None:
    """A host can send several calls in one go. The second run emptied the log of the first."""
    project = machine.project(
        "impatient", observe=[{"improvements": [improvement(FIX, "high")]}], gate="observe"
    )
    host.call("evonest_init", path=project)
    first = host.start("evonest_analyze", project=project)
    others = [
        host.start(tool, project=project)
        for tool in ("evonest_analyze", "evonest_evolve", "evonest_improve")
    ]
    status = host.start("evonest_status", project=project)
    try:
        assert "Analyze started" in host.text(first)[1]
        for request in others:
            refused, reason = host.text(request)
            assert refused and "Another evonest run is active" in reason
        assert "Running: yes" in host.text(status)[1]
    finally:
        machine.open_gate(project)
    log = finished_log(project, "analyze")
    assert "evonest analyze started" in log and "Analyze complete: 1 proposals saved" in log


def test_hook_reports_what_is_left_after_the_improve_tool(machine: Machine, host: Host) -> None:
    names = [tool["name"] for tool in host.answer(host.send("tools/list"))["tools"]]
    config = json.loads((PACKAGE / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    (group,) = config["hooks"]["PostToolUse"]
    plugin = json.loads((PACKAGE / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    (server,) = plugin["mcpServers"]
    prefix = f"mcp__plugin_{plugin['name']}_{server}__"
    fires_for = [name for name in names if re.search(group["matcher"], prefix + name)]
    assert fires_for == ["evonest_improve"]

    found = {"improvements": [improvement(FIX, "high"), improvement(BREAK, "low")]}
    project = machine.project("hooked", observe=[found])
    host.call("evonest_init", path=project)
    host.call("evonest_analyze", project=project)
    finished_log(project, "analyze")
    arguments = {"project": str(project)}
    answer = host.call("evonest_improve", **arguments)
    event = {
        "hook_event_name": "PostToolUse",
        "tool_name": prefix + "evonest_improve",
        "tool_input": arguments,
        "tool_response": [{"type": "text", "text": answer}],
    }
    command: str | list[str] = group["hooks"][0]["command"]
    if sys.platform == "win32":  # the host runs the command in Git Bash, which has its own PATH
        command = [sys.executable, str(PACKAGE / "hooks" / "post-improve.py")]
    result = subprocess.run(
        command,
        shell=isinstance(command, str),
        input=json.dumps(event).encode("utf-8"),
        capture_output=True,
        env=machine.env | {"CLAUDE_PLUGIN_ROOT": str(PACKAGE)},
        timeout=WAIT,
    )
    assert "still 1 pending" in json.loads(result.stdout)["systemMessage"], result.stderr
