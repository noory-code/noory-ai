"""Tests for core/process_manager.py — error message quality."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from evonest.core.process_manager import ProcessManager


def test_command_not_found_error_includes_command_name() -> None:
    """On FileNotFoundError, the error message should include the command name."""
    manager = ProcessManager(timeout=10.0)

    with patch("evonest.core.process_manager._run_in_own_group", side_effect=FileNotFoundError()):
        result = manager.run(["nonexistent-command", "arg1"])

    assert result.success is False
    assert result.exit_code == -1
    # stderr should include the attempted command name
    assert "nonexistent-command" in result.stderr


def test_timeout_error_includes_helpful_info() -> None:
    """On timeout, the error message should clearly indicate a timeout situation."""
    manager = ProcessManager(timeout=5.0)

    with patch(
        "evonest.core.process_manager._run_in_own_group",
        side_effect=subprocess.TimeoutExpired("long-cmd", 5.0),
    ):
        result = manager.run(["long-cmd", "--slow-option"])

    assert result.success is False
    assert result.exit_code == -1
    # stderr should include timeout information
    assert "timeout" in result.stderr.lower()


def test_nonzero_exit_stderr_preserved() -> None:
    """On non-zero exit, the subprocess stderr should be preserved as-is."""
    manager = ProcessManager(timeout=10.0)

    mock_result = MagicMock()
    mock_result.returncode = 127
    mock_result.stdout = ""
    mock_result.stderr = "Error: File /path/to/config.json not found. Check the path and try again."

    with patch("evonest.core.process_manager._run_in_own_group", return_value=mock_result):
        result = manager.run(["app", "start"])

    assert result.success is False
    assert result.exit_code == 127
    # stderr should preserve the original message containing the file path and resolution steps
    assert "/path/to/config.json" in result.stderr
    assert "Check the path" in result.stderr


def test_rate_limit_retry_messages_include_context() -> None:
    """On rate limit retry, the log message should include the retry count and wait duration."""
    manager = ProcessManager(timeout=10.0, retry_on_rate_limit=True, rate_limit_wait=1.0)

    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stdout = ""
    mock_result.stderr = "Error: rate limit exceeded (429)"

    with (
        patch("evonest.core.process_manager._run_in_own_group", return_value=mock_result),
        patch("time.sleep"),  # prevent actual waiting
    ):
        result = manager.run(["api-call"])

    # Failed due to rate limit, but stderr should contain clear information
    assert "rate limit" in result.stderr.lower() or "429" in result.stderr


def _script(code: str) -> list[str]:
    return [sys.executable, "-c", code]


def test_input_text_reaches_stdin_whatever_its_length() -> None:
    """A prompt over 128 KiB does not fit in one argument on Linux."""
    text = "가" * 100_000
    result = ProcessManager(timeout=30.0).run(
        _script("import sys; print(len(sys.stdin.buffer.read()))"), input_text=text
    )
    assert result.output == str(len(text.encode("utf-8")))


def test_successful_run_is_not_repeated_for_a_429_in_its_progress_output(tmp_path: Path) -> None:
    """`codex exec` writes its progress to stderr, so any "429" it reads shows up there."""
    runs = tmp_path / "runs"
    code = (
        f"import sys; open({str(runs)!r}, 'a').write('x')\n"
        "print('read overloaded.py, line 429', file=sys.stderr); print('done')"
    )
    with patch("time.sleep"):
        result = ProcessManager(timeout=30.0).run(_script(code))
    assert result.success is True
    assert runs.read_text(encoding="utf-8") == "x"


def test_failed_run_is_repeated_only_when_its_last_lines_name_a_rate_limit(tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    head = f"import sys; open({str(runs)!r}, 'a').write('x')\n"
    early = "print('line 429\\n' + 'progress\\n' * 10, file=sys.stderr); sys.exit(1)"
    late = "print('progress\\n' * 10 + 'error: 429', file=sys.stderr); sys.exit(1)"
    with patch("time.sleep"):
        ProcessManager(timeout=30.0).run(_script(head + early))
        assert runs.read_text(encoding="utf-8") == "x"
        ProcessManager(timeout=30.0, max_retries=2).run(_script(head + late))
        assert runs.read_text(encoding="utf-8") == "x" + "xxx"


def test_command_that_cannot_start_is_a_failed_result(tmp_path: Path) -> None:
    if sys.platform == "win32":
        pytest.skip("Windows has no execute permission")
    program = tmp_path / "agent"
    program.write_text("not executable", encoding="utf-8")
    result = ProcessManager(timeout=5.0).run([str(program)])
    assert result.success is False
    assert "cannot start" in result.stderr


def test_timeout_ends_the_processes_the_command_started(tmp_path: Path) -> None:
    if sys.platform == "win32":
        pytest.skip("the probe below is POSIX only")
    pid_file = tmp_path / "pid"
    child = "import time; time.sleep(60)"
    code = (
        "import subprocess, sys, time\n"
        f"p = subprocess.Popen([sys.executable, '-c', {child!r}],"
        " stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
        f"open({str(pid_file)!r}, 'w').write(str(p.pid)); time.sleep(60)"
    )
    result = ProcessManager(timeout=2.0).run(_script(code))
    assert result.stderr == "timeout"
    assert _ends_soon(int(pid_file.read_text(encoding="utf-8")))


def _ends_soon(pid: int) -> bool:
    for _ in range(50):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        # A killed process that nobody has reaped yet still answers the probe.
        state = subprocess.run(
            ["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True, encoding="utf-8"
        ).stdout.strip()
        if state.startswith("Z"):
            return True
        time.sleep(0.1)
    os.kill(pid, 9)
    return False


def test_timed_out_run_is_not_repeated_for_a_429_in_its_progress_output(tmp_path: Path) -> None:
    """No error ended it, so what stands before the last line is progress, such as file contents."""
    starts = tmp_path / "starts"
    code = (
        "import sys, time\n"
        f"open({str(starts)!r}, 'a').write('x')\n"
        "print('retry on 429', file=sys.stderr)\n"
        "print('running the tests', file=sys.stderr, flush=True); time.sleep(60)"
    )
    result = ProcessManager(timeout=1.5, rate_limit_wait=0.01).run(_script(code))
    assert result.success is False
    assert starts.read_text(encoding="utf-8") == "x"
