"""Tests for core/lock.py — EvonestLock."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from evonest.core import lock as lock_module
from evonest.core.lock import EvonestLock, running_pid


def test_lock_creates_and_removes(tmp_path: Path) -> None:
    lock_path = tmp_path / "lock"
    with EvonestLock(lock_path):
        assert lock_path.exists()
        assert lock_path.read_text(encoding="utf-8").split()[0] == str(os.getpid())
    assert not lock_path.exists()


def test_lock_prevents_concurrent(tmp_path: Path) -> None:
    lock_path = tmp_path / "lock"
    with EvonestLock(lock_path):
        with pytest.raises(RuntimeError, match="Another evolution"):
            with EvonestLock(lock_path):
                pass


def test_lock_cleanup_on_exception(tmp_path: Path) -> None:
    lock_path = tmp_path / "lock"
    with pytest.raises(ValueError):
        with EvonestLock(lock_path):
            raise ValueError("test error")
    assert not lock_path.exists()


def test_lock_creates_parent_dirs(tmp_path: Path) -> None:
    lock_path = tmp_path / "subdir" / "lock"
    with EvonestLock(lock_path):
        assert lock_path.exists()
    assert not lock_path.exists()


def test_stale_lock_auto_cleanup(tmp_path: Path) -> None:
    """A lock file with a non-existent PID is automatically cleaned up."""
    lock_path = tmp_path / "lock"
    lock_path.write_text("999999", encoding="utf-8")

    with EvonestLock(lock_path):
        assert lock_path.exists()
        assert lock_path.read_text(encoding="utf-8").split()[0] == str(os.getpid())
    assert not lock_path.exists()


def test_invalid_lock_file_auto_cleanup(tmp_path: Path) -> None:
    """A lock file with an invalid format is automatically cleaned up."""
    lock_path = tmp_path / "lock"
    lock_path.write_text("not-a-number", encoding="utf-8")

    with EvonestLock(lock_path):
        assert lock_path.exists()
        assert lock_path.read_text(encoding="utf-8").split()[0] == str(os.getpid())
    assert not lock_path.exists()


def test_lock_prevents_concurrent_with_running_process(tmp_path: Path) -> None:
    """A lock file for a running process is preserved and raises an error."""
    lock_path = tmp_path / "lock"
    with EvonestLock(lock_path):
        with pytest.raises(RuntimeError, match=r"Another evolution.*PID:"):
            with EvonestLock(lock_path):
                pass


def test_lock_left_by_a_dead_run_does_not_block_when_its_pid_is_reused(tmp_path: Path) -> None:
    """After a crash, another program can get the PID in the lock file."""
    lock_path = tmp_path / "lock"
    holder = (
        "import os, sys; from pathlib import Path; from evonest.core.lock import EvonestLock\n"
        "EvonestLock(Path(sys.argv[1])).__enter__(); os._exit(1)"
    )
    subprocess.run([sys.executable, "-c", holder, str(lock_path)], timeout=30)
    left = lock_path.read_text(encoding="utf-8").split("\n", 1)
    lock_path.write_text(f"{os.getppid()}\n{left[1]}", encoding="utf-8")  # a live, unrelated PID

    assert running_pid(lock_path) is None
    with EvonestLock(lock_path):
        assert lock_path.read_text(encoding="utf-8").split()[0] == str(os.getpid())


def test_older_lock_of_another_users_process_is_respected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A probe that is denied means that the process exists."""
    if sys.platform == "win32":
        pytest.skip("os.kill is not the probe on Windows")

    def denied(pid: int, sig: int) -> None:
        raise PermissionError

    monkeypatch.setattr(lock_module.os, "kill", denied)
    lock_path = tmp_path / "lock"
    lock_path.write_text("4321", encoding="utf-8")
    with pytest.raises(RuntimeError, match="PID: 4321"):
        with EvonestLock(lock_path):
            pass
    assert lock_path.read_text(encoding="utf-8") == "4321"


def test_only_one_of_several_simultaneous_runs_gets_the_lock(tmp_path: Path) -> None:
    contender = (
        "import sys, time; from pathlib import Path; from evonest.core.lock import EvonestLock\n"
        "while time.time() < float(sys.argv[2]): pass\n"
        "try:\n"
        "    with EvonestLock(Path(sys.argv[1])): print('in'); time.sleep(2)\n"
        "except RuntimeError: print('refused')\n"
    )
    start = str(time.time() + 1.5)
    contenders = [
        subprocess.Popen(
            [sys.executable, "-c", contender, str(tmp_path / "lock"), start],
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        for _ in range(4)
    ]
    results = sorted(p.communicate(timeout=30)[0].strip() for p in contenders)
    assert results == ["in", "refused", "refused", "refused"]


def test_running_pid(tmp_path: Path) -> None:
    lock_path = tmp_path / "lock"
    assert running_pid(lock_path) is None
    with EvonestLock(lock_path):
        assert running_pid(lock_path) == os.getpid()
    assert running_pid(lock_path) is None


def test_only_one_run_gets_the_lock_where_the_system_cannot_lock_files(tmp_path: Path) -> None:
    """Some network and FUSE file systems do not support flock."""
    contender = (
        "import errno, sys, time; from pathlib import Path; from evonest.core import lock\n"
        "read = lock._read_lock\n"
        "def slow_read(path):\n"
        "    found = read(path); time.sleep(0.05); return found\n"
        "lock._lock_fd, lock._read_lock = (lambda fd: None), slow_read\n"
        "while time.time() < float(sys.argv[2]): pass\n"
        "try:\n"
        "    with lock.EvonestLock(Path(sys.argv[1])): print('in'); time.sleep(3)\n"
        "except RuntimeError: print('refused')\n"
    )
    start = str(time.time() + 1.5)
    contenders = [
        subprocess.Popen(
            [sys.executable, "-c", contender, str(tmp_path / "lock"), start],
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        for _ in range(4)
    ]
    results = sorted(p.communicate(timeout=30)[0].strip() for p in contenders)
    assert results == ["in", "refused", "refused", "refused"]
