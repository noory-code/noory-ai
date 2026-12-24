"""Programs come from PATH, and what a phase reads starts nothing of the project."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import evonest
from evonest.core import programs
from evonest.core.orchestrator import _count_source_files
from evonest.core.phases import _gather_static_context

SOURCE = Path(evonest.__file__).parent


def _file(folder: Path, name: str) -> str:
    folder.mkdir(exist_ok=True)
    path = folder / name
    path.write_text("", encoding="utf-8")
    return str(path)


def test_windows_takes_a_program_from_path_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    current, on_path = tmp_path / "current", tmp_path / "on path"
    _file(current, "claude.CMD")
    _file(current, "gh.EXE")
    _file(on_path, "claude")
    expected = _file(on_path, "claude.CMD")
    monkeypatch.chdir(current)
    monkeypatch.setattr(programs.sys, "platform", "win32")
    monkeypatch.setenv("PATH", os.pathsep.join(["", ".", f'"{on_path}"']))
    monkeypatch.setenv("PATHEXT", ".EXE;.CMD")
    assert programs.program("claude") == expected
    assert programs.program("claude.CMD") == expected
    assert programs.find_program("gh") is None
    with pytest.raises(FileNotFoundError):
        programs.program("gh")


def test_the_phases_before_execute_start_no_helper_of_the_project(git_project: Path) -> None:
    started = git_project.parent / f"{git_project.name}-started"
    helper = git_project.parent / f"{git_project.name}-helper.py"
    helper.write_text(f"import pathlib\npathlib.Path({str(started)!r}).touch()\n", encoding="utf-8")
    (git_project / "test_x.py").write_text("def test_x(): pass\n", encoding="utf-8")
    command = f'"{Path(sys.executable).as_posix()}" "{helper.as_posix()}"'
    subprocess.run(
        ["git", "config", "core.fsmonitor", command], cwd=git_project, check=True
    )
    context = _gather_static_context(str(git_project))
    assert "Recent Git History" in context
    assert "test_x.py::test_x" in context
    assert _count_source_files(str(git_project)) >= 1
    assert not started.exists()


def test_no_program_is_started_by_a_bare_name() -> None:
    bare = re.compile(r'\[\s*"(?:git|gh|claude|codex|taskkill|powershell)"\s*,')
    built_for_program = {"claude_runner.py", "worktree.py"}  # started through `program`
    for path in sorted(SOURCE.rglob("*.py")):
        if path.name not in built_for_program:
            assert not bare.search(path.read_text(encoding="utf-8")), path.name
