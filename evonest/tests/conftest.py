"""Shared test fixtures."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from evonest.core import process_manager

_run_in_own_group = process_manager._run_in_own_group


@pytest.fixture(autouse=True)
def no_real_agent(monkeypatch: pytest.MonkeyPatch) -> None:
    """Act as if no agent CLI is installed. A test that starts a real one costs money."""

    def run(cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        if cmd[0] in ("claude", "codex"):
            raise FileNotFoundError(cmd[0])
        return _run_in_own_group(cmd, **kwargs)

    monkeypatch.setattr(process_manager, "_run_in_own_group", run)


@pytest.fixture
def tmp_project(tmp_path: Path) -> Path:
    """Create a minimal .noory/evonest/ project for testing."""
    evonest_dir = tmp_path / ".noory" / "evonest"
    evonest_dir.mkdir(parents=True)

    # Copy templates
    templates = Path(__file__).parent.parent / "src" / "evonest" / "templates"
    for f in templates.iterdir():
        (evonest_dir / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")

    # Create subdirectories
    (evonest_dir / "history").mkdir()
    (evonest_dir / "logs").mkdir()
    (evonest_dir / "stimuli").mkdir()
    (evonest_dir / "stimuli" / ".processed").mkdir()
    (evonest_dir / "decisions").mkdir()
    (evonest_dir / "proposals").mkdir()

    # Create empty dynamic mutation files
    for name in ("dynamic-personas.json", "dynamic-adversarials.json"):
        (evonest_dir / name).write_text(json.dumps([]), encoding="utf-8")

    # Create empty advisor + environment + scout cache files
    for name in ("advice.json", "environment.json", "scout.json"):
        (evonest_dir / name).write_text(json.dumps({}), encoding="utf-8")

    return tmp_path


def git(cwd: Path, *args: str) -> str:
    """Run git in a test repository and return what it printed."""
    result = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=False
    )
    assert result.returncode == 0, f"git {args}: {result.stderr}"
    return result.stdout.strip()


def init_repository(root: Path) -> None:
    git(root, "init", "-q", "-b", "main")
    for key, value in {
        "user.name": "Tester",
        "user.email": "tester@example.com",
        "commit.gpgsign": "false",
        "core.autocrlf": "false",
        "core.quotepath": "true",
    }.items():
        git(root, "config", key, value)


@pytest.fixture
def git_project(tmp_project: Path) -> Path:
    """`tmp_project` as a Git repository with one commit, Evonest's data ignored."""
    init_repository(tmp_project)
    (tmp_project / ".gitignore").write_text(".noory/evonest/\n", encoding="utf-8")
    (tmp_project / "app.py").write_text("one\ntwo\nthree\n", encoding="utf-8", newline="\n")
    (tmp_project / "other.py").write_text("a\nb\nc\n", encoding="utf-8", newline="\n")
    git(tmp_project, "add", ".")
    git(tmp_project, "commit", "-q", "-m", "start")
    return tmp_project
