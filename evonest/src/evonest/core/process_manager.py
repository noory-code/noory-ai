"""ProcessManager — abstraction layer for subprocess communication.

Encapsulates subprocess complexity (retry, timeout, stderr handling)
to improve testability and reliability.
"""

from __future__ import annotations

import logging
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from types import FrameType

logger = logging.getLogger("evonest")


@dataclass
class ProcessResult:
    """Result of a process execution."""

    output: str
    exit_code: int
    success: bool
    stderr: str = ""
    elapsed_seconds: float = 0.0


_RATE_LIMIT_SIGNALS = ("rate limit", "429", "too many requests", "overloaded")


# The error that ended a process is at the end of its stderr. `codex exec` writes its whole progress
# there, file contents and command output included, and any of that can contain "429".
_RATE_LIMIT_TAIL_LINES = 5


def _is_rate_limit(text: str, tail_lines: int = _RATE_LIMIT_TAIL_LINES) -> bool:
    """Check whether the last lines of the text contain a rate limit signal."""
    tail = "\n".join(text.strip().splitlines()[-tail_lines:]).lower()
    return any(sig in tail for sig in _RATE_LIMIT_SIGNALS)


def _run_in_own_group(
    cmd: list[str], *, cwd: str | None, input_text: str | None, timeout: float
) -> subprocess.CompletedProcess[str]:
    """`subprocess.run` that ends the whole process tree when the run is cut short.

    An agent starts processes of its own (a shell, a test run, a dev server). Killing the agent
    alone leaves those working on the project after Evonest has moved on.
    """
    if sys.platform == "win32":
        # CreateProcess finds only .exe files, and npm installs `claude` and `codex` as .cmd files.
        cmd = [shutil.which(cmd[0]) or cmd[0], *cmd[1:]]
        flags, new_session = subprocess.CREATE_NEW_PROCESS_GROUP, False
    else:
        flags, new_session = 0, True
    process = subprocess.Popen(
        cmd,
        stdin=subprocess.DEVNULL if input_text is None else subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=cwd,
        creationflags=flags,
        start_new_session=new_session,
    )
    try:
        stdout, stderr = process.communicate(input=input_text, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        _kill_tree(process)
        try:
            # Bounded: a process that left the group can still hold the pipe open.
            exc.stderr = process.communicate(timeout=5)[1].encode("utf-8")
        except subprocess.TimeoutExpired:
            pass
        raise
    except BaseException:  # Ctrl+C, or the background run was told to stop
        _kill_tree(process)
        process.wait()
        raise
    return subprocess.CompletedProcess(cmd, process.returncode, stdout, stderr)


def stop_on_signals() -> None:
    """Make Ctrl+C, a stop request, and a closed terminal raise, so that the agent is ended too.

    The agent runs in a process group of its own, so the terminal's signals reach only Evonest.
    `asyncio.run` answers the first Ctrl+C by cancelling its task, which does nothing while a phase
    blocks, unless a handler is already installed. An ignored signal (`nohup`) stays ignored.
    """
    if signal.getsignal(signal.SIGINT) is signal.default_int_handler:
        signal.signal(signal.SIGINT, _raise_interrupt)
    for name in ("SIGTERM", "SIGHUP"):  # Windows has no SIGHUP
        signum = getattr(signal, name, None)
        if signum is not None and signal.getsignal(signum) is signal.SIG_DFL:
            signal.signal(signum, _raise_exit)


@contextmanager
def hold_signals() -> Iterator[None]:
    """Let a Ctrl+C or a stop request wait until this block has ended."""
    if threading.current_thread() is not threading.main_thread():
        yield  # only the main thread gets them, and only it may set handlers
        return
    held: list[int] = []
    names = ("SIGINT", "SIGTERM", "SIGHUP")  # Windows has no SIGHUP
    handlers = {
        signum: handler
        for signum in (getattr(signal, name, None) for name in names)
        # None: set by something other than Python, which cannot be put back.
        if signum is not None
        and (handler := signal.getsignal(signum)) is not None
        and handler != signal.SIG_IGN
    }
    try:
        for signum in handlers:
            signal.signal(signum, lambda number, frame: held.append(number))
        yield
    finally:
        for signum, handler in handlers.items():
            signal.signal(signum, handler)
        for signum in held[:1]:
            signal.raise_signal(signum)


def _raise_interrupt(signum: int, frame: FrameType | None) -> None:
    raise KeyboardInterrupt


def _raise_exit(signum: int, frame: FrameType | None) -> None:
    raise SystemExit(128 + signum)


def _kill_tree(process: subprocess.Popen[str]) -> None:
    if sys.platform == "win32":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(process.pid)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
        )
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    process.kill()


class ProcessManager:
    """Abstraction layer for running and communicating with subprocesses."""

    def __init__(
        self,
        *,
        timeout: float = 600.0,
        retry_on_rate_limit: bool = True,
        rate_limit_wait: float = 30.0,
        max_retries: int = 3,
    ) -> None:
        """Initialize ProcessManager.

        Args:
            timeout: Process execution timeout in seconds.
            retry_on_rate_limit: Whether to retry on rate limit errors.
            rate_limit_wait: Initial wait time in seconds before retrying
                after a rate limit. Exponential backoff is applied.
            max_retries: Maximum number of retries on rate limit.
        """
        self.timeout = timeout
        self.retry_on_rate_limit = retry_on_rate_limit
        self.rate_limit_wait = rate_limit_wait
        self.max_retries = max_retries

    def run(
        self,
        cmd: list[str],
        *,
        cwd: str | None = None,
        input_text: str | None = None,
        _retry_attempt: int = 0,
        _retry_chain_id: str | None = None,
    ) -> ProcessResult:
        """Run a command as a subprocess and return the result.

        Args:
            cmd: Command list to execute.
            cwd: Working directory.
            input_text: Text written to the process's stdin. Without it, stdin is empty.
            _retry_attempt: Internal use — current retry count (starts at 0).
            _retry_chain_id: Internal use — unique ID linking retries in the same chain.

        Returns:
            ProcessResult with output, exit_code, success.
        """
        # Generate a new chain ID if this is the first attempt in the retry chain
        if _retry_chain_id is None:
            _retry_chain_id = str(uuid.uuid4())[:8]

        log_msg = f"subprocess starting: {' '.join(cmd)} (cwd={cwd})"
        if _retry_attempt > 0:
            attempt_info = f"{_retry_attempt + 1}/{self.max_retries + 1}"
            log_msg += f" [retry_chain={_retry_chain_id}, attempt={attempt_info}]"
        else:
            log_msg += f" [retry_chain={_retry_chain_id}]"
        logger.info(log_msg)

        started_at = datetime.now()

        try:
            result = _run_in_own_group(cmd, cwd=cwd, input_text=input_text, timeout=self.timeout)
            elapsed = (datetime.now() - started_at).total_seconds()
            output = result.stdout.strip()
            stderr = result.stderr.strip()

            self._log_result(result.returncode, elapsed, output, stderr)

            # Detect rate limit and retry
            # Exponential backoff strategy: 30s → 60s → 120s (up to 3 retries)
            should_retry = (
                self.retry_on_rate_limit
                and result.returncode != 0
                and _retry_attempt < self.max_retries
                and _is_rate_limit(stderr)
            )
            if should_retry:
                return self._retry_after_rate_limit(
                    cmd, cwd, input_text, elapsed, _retry_attempt, _retry_chain_id
                )

            return ProcessResult(
                output=output,
                exit_code=result.returncode,
                success=result.returncode == 0 and len(output) > 0,
                stderr=stderr,
                elapsed_seconds=elapsed,
            )

        except subprocess.TimeoutExpired as exc:
            elapsed = (datetime.now() - started_at).total_seconds()
            stderr_text = self._decode_stderr(exc.stderr)

            # Retry on rate limit even when a timeout occurs. No error ended this process, so the
            # lines before the last one are progress.
            should_retry_timeout = (
                self.retry_on_rate_limit
                and _retry_attempt < self.max_retries
                and _is_rate_limit(stderr_text, tail_lines=1)
            )
            if should_retry_timeout:
                return self._retry_after_rate_limit(
                    cmd, cwd, input_text, elapsed, _retry_attempt, _retry_chain_id
                )

            logger.error("subprocess timed out after %.1fs (limit=%.0fs)", elapsed, self.timeout)
            return ProcessResult(
                output="",
                exit_code=-1,
                success=False,
                stderr=stderr_text or "timeout",
                elapsed_seconds=elapsed,
            )

        except FileNotFoundError:
            logger.error("command not found: %s", cmd[0])
            return ProcessResult(
                output="",
                exit_code=-1,
                success=False,
                stderr=f"command not found: {cmd[0]}",
                elapsed_seconds=0.0,
            )

        except OSError as exc:
            logger.error("cannot start %s: %s", cmd[0], exc)
            return ProcessResult(
                output="",
                exit_code=-1,
                success=False,
                stderr=f"cannot start {cmd[0]}: {exc}",
                elapsed_seconds=0.0,
            )

    def _log_result(self, exit_code: int, elapsed: float, output: str, stderr: str) -> None:
        """Log the execution result."""
        if exit_code != 0:
            logger.warning(
                "subprocess exited with code %d after %.1fs. stderr: %s",
                exit_code,
                elapsed,
                stderr[:500] if stderr else "(none)",
            )
        elif not output:
            logger.warning(
                "subprocess exited 0 but produced no output after %.1fs. stderr: %s",
                elapsed,
                stderr[:500] if stderr else "(none)",
            )
        else:
            logger.info(
                "subprocess completed in %.1fs (output=%d chars)",
                elapsed,
                len(output),
            )

    def _retry_after_rate_limit(
        self,
        cmd: list[str],
        cwd: str | None,
        input_text: str | None,
        elapsed: float,
        attempt: int,
        retry_chain_id: str,
    ) -> ProcessResult:
        """Retry with exponential backoff after a rate limit error.

        Retry schedule:
        - Attempt 1: wait 30s
        - Attempt 2: wait 60s
        - Attempt 3: wait 120s
        """
        next_attempt = attempt + 1
        # Exponential backoff: base_wait * 2^attempt
        delay = self.rate_limit_wait * (2**attempt)

        logger.warning(
            "Rate limited (429). Retry %d/%d after %.0fs (elapsed: %.1fs) [retry_chain=%s]",
            next_attempt,
            self.max_retries,
            delay,
            elapsed,
            retry_chain_id,
        )
        time.sleep(delay)

        logger.info(
            "Resuming after rate limit backoff [retry_chain=%s, next_attempt=%d]",
            retry_chain_id,
            next_attempt + 1,
        )
        return self.run(
            cmd,
            cwd=cwd,
            input_text=input_text,
            _retry_attempt=next_attempt,
            _retry_chain_id=retry_chain_id,
        )

    @staticmethod
    def _decode_stderr(stderr: bytes | str | None) -> str:
        """Decode stderr to a string."""
        if stderr is None:
            return ""
        if isinstance(stderr, bytes):
            return stderr.decode(errors="replace")
        return stderr
