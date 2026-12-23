"""Lock file context manager for concurrent execution prevention."""

from __future__ import annotations

import errno
import os
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from types import TracebackType

# Second line of a lock file whose holder also holds the operating system lock on it. The system
# drops that lock when the process ends, so such a file never outlives its run, whatever process
# has its PID now. A file without this line was written by an older version.
_OS_LOCK_MARK = "os-lock"

# Windows locks a byte range and blocks reads of it. A byte far past the end keeps the PID readable.
_WINDOWS_LOCK_OFFSET = 1 << 30

_HELD_ERRNOS = {errno.EAGAIN, errno.EACCES, errno.EDEADLK}

# Locks that this process holds until it ends, see `process_lock`.
_process_locks: set[Path] = set()


class LockHeldError(RuntimeError):
    """Another run holds the lock."""


class EvonestLock:
    """File-based lock to prevent concurrent evolution runs on the same project."""

    def __init__(self, lock_path: Path) -> None:
        self.lock_path = lock_path
        self._fd: int | None = None

    def __enter__(self) -> EvonestLock:
        if self.lock_path in _process_locks:
            return self
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        # A probe (`running_pid`) or a run that is just ending can hold the lock for a moment.
        for attempt in range(5):
            if self._try_acquire():
                return self
            time.sleep(0.05 * (attempt + 1))
        raise LockHeldError(
            f"Another evolution is running (lock file: {self.lock_path}, "
            f"PID: {_read_lock(self.lock_path)[0] or 'unknown'})"
        )

    def _try_acquire(self) -> bool:
        try:
            fd = os.open(self.lock_path, os.O_RDWR | os.O_CREAT, 0o644)
        except PermissionError:
            if sys.platform == "win32":
                return False  # the previous holder is deleting the file
            raise
        locked = _lock_fd(fd)
        if locked is False or not _is_current(fd, self.lock_path):
            os.close(fd)
            return False
        pid, os_locked = _read_lock(self.lock_path)
        if pid is not None and not (os_locked and locked) and _is_process_running(pid):
            os.close(fd)
            return False
        content = f"{os.getpid()}\n{_OS_LOCK_MARK}\n" if locked else f"{os.getpid()}\n"
        os.ftruncate(fd, 0)
        os.lseek(fd, 0, os.SEEK_SET)
        os.write(fd, content.encode("utf-8"))
        if not locked:
            # Without a system lock, two runs can both have read "no holder". The last one to write
            # its PID is the holder; the pause lets the other's write arrive.
            time.sleep(0.1)
            if _read_lock(self.lock_path)[0] != os.getpid():
                os.close(fd)
                return False
        self._fd = fd
        return True

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if self._fd is None:
            return
        fd, self._fd = self._fd, None
        if sys.platform == "win32":
            # Windows cannot delete an open file. Failing to delete it here is harmless: either
            # the next run already took it, or it stays behind without an operating system lock.
            os.close(fd)
            try:
                self.lock_path.unlink(missing_ok=True)
            except PermissionError:
                pass
        else:
            self.lock_path.unlink(missing_ok=True)
            os.close(fd)


@contextmanager
def process_lock(lock_path: Path) -> Iterator[None]:
    """Take the lock for a process that is one run from start to end.

    The engine takes the same lock later, once it has gathered its context. Inside this block that
    is a no-op.
    """
    with EvonestLock(lock_path):
        _process_locks.add(lock_path)
        try:
            yield
        finally:
            _process_locks.discard(lock_path)


def running_pid(lock_path: Path) -> int | None:
    """Return the PID of the run that holds the lock, or None when no run does."""
    pid, os_locked = _read_lock(lock_path)
    if pid is None:
        return None
    if os_locked:
        try:
            fd = os.open(lock_path, os.O_RDWR)
        except OSError:
            return None
        try:
            return None if _lock_fd(fd) else pid
        finally:
            os.close(fd)
    return pid if _is_process_running(pid) else None


def _read_lock(lock_path: Path) -> tuple[int | None, bool]:
    """Return (PID, whether the writer held the operating system lock) from a lock file."""
    try:
        lines = lock_path.read_text(encoding="utf-8").split()
        return int(lines[0]), _OS_LOCK_MARK in lines[1:]
    except (ValueError, IndexError, OSError):
        return None, False


def _lock_fd(fd: int) -> bool | None:
    """Lock the open file. True: locked, False: another run has it, None: unsupported here."""
    try:
        if sys.platform == "win32":
            import msvcrt

            os.lseek(fd, _WINDOWS_LOCK_OFFSET, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        return False if exc.errno in _HELD_ERRNOS else None
    return True


def _is_current(fd: int, lock_path: Path) -> bool:
    """False when a holder deleted the file between our open and our lock."""
    try:
        return os.path.samestat(os.fstat(fd), os.stat(lock_path))
    except FileNotFoundError:
        return False


def _is_process_running(pid: int) -> bool:
    """Check whether the given process is running."""
    if pid <= 0:
        return False
    if sys.platform == "win32":
        # os.kill(pid, 0) is not a probe on Windows: signal 0 is CTRL_C_EVENT.
        import ctypes

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = kernel32.OpenProcess(0x100000, False, pid)  # SYNCHRONIZE
        if not handle:
            return bool(ctypes.get_last_error() == 5)  # ERROR_ACCESS_DENIED: it exists
        # A process that ended can still be opened while anyone, its parent say, holds a handle.
        running = kernel32.WaitForSingleObject(handle, 0) == 0x102  # WAIT_TIMEOUT: not ended
        kernel32.CloseHandle(handle)
        return bool(running)
    try:
        os.kill(pid, 0)
    except PermissionError:
        return True  # it exists and belongs to another user
    except (OSError, OverflowError):
        return False
    return True
