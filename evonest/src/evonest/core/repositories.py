"""Domain repositories — each owns one concern in .noory/evonest/.

Every repository receives an EvonestPaths instance and handles
its own file I/O using pathlib directly (no shared I/O helpers).
"""

from __future__ import annotations

import codecs
import json
import locale
import logging
import os
import re
import threading
import time
import unicodedata
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TypeVar

from evonest.core.lock import _lock_fd
from evonest.core.model_output import as_list, as_text
from evonest.core.paths import EvonestPaths

logger = logging.getLogger("evonest")

T = TypeVar("T")


def _slugify(title: str, max_len: int = 60) -> str:
    """Convert a proposal title to a filename-safe slug.

    Example: "Shell injection risk in verify.build" → "shell-injection-risk-in-verify-build"

    Letters of any script are kept, so a Korean title stays readable.

    Path traversal prevention: removes "..", "/", and "\\" characters.
    """
    slug = unicodedata.normalize("NFC", str(title)).lower()
    # Vowel signs (Hindi, Thai, Arabic) are marks, not letters, but part of the word
    slug = "".join(c if c.isalnum() or unicodedata.category(c)[0] == "M" else "-" for c in slug)
    slug = re.sub(r"-+", "-", slug)
    slug = slug.strip("-")
    # File systems limit a name to 255 bytes, and a Hangul letter takes 3
    slug = slug[:max_len].encode("utf-8")[:120].decode("utf-8", errors="ignore").rstrip("-")
    # Remove path separators and ".." sequences
    slug = slug.replace("..", "").replace("/", "").replace("\\", "")
    return slug if slug else "untitled"


# ---------------------------------------------------------------------------
# Shared low-level helpers (module-private)
# ---------------------------------------------------------------------------


# Files that keep a .bak copy of their last good content
_CRITICAL_FILENAMES = {"config.json", "progress.json"}


def _when_free(operation: Callable[[], T]) -> T:
    """Run a file operation again while Windows denies it because the file is in use.

    Windows cannot replace, move, or delete a file another process has open, nor open one
    that is just being replaced. The other side is a reader that needs milliseconds.
    """
    for attempt in range(20):
        try:
            return operation()
        except PermissionError:
            time.sleep(0.005 * (attempt + 1))  # about one second in all
    return operation()


_UPDATE_LOCK_TIMEOUT = 10.0
_held_update_locks = threading.local()


@contextmanager
def _update_lock(root: Path) -> Iterator[None]:
    """Hold the data root for a read, change, write sequence.

    Without it, `evonest backlog add` during a background run writes back the backlog it
    read before the run added its items, and those are gone. Held for milliseconds, never
    while an agent runs; the run lock is a separate file. Reentrant in one thread. When
    the lock cannot be had (read-only or network folder), the update goes on without it.
    """
    held: set[Path] = _held_update_locks.__dict__.setdefault("roots", set())
    if root in held:
        yield
        return
    fd: int | None = None
    try:
        fd = os.open(root / ".update-lock", os.O_RDWR | os.O_CREAT, 0o644)
        deadline = time.monotonic() + _UPDATE_LOCK_TIMEOUT
        while _lock_fd(fd) is False:
            if time.monotonic() > deadline:
                logger.warning("Updating %s without the lock another process holds", root)
                break
            time.sleep(0.01)
    except OSError as e:
        logger.debug("No update lock in %s: %s", root, e)
    held.add(root)
    try:
        yield
    finally:
        held.discard(root)
        if fd is not None:
            os.close(fd)  # drops the lock; the file stays, deleting it would break the lock


def _parse_json_file(path: Path) -> dict[str, Any] | list[Any]:
    """Parse a JSON file. Raises ValueError if it is not valid UTF-8 JSON."""
    text = _when_free(lambda: path.read_text(encoding="utf-8-sig"))
    result: dict[str, Any] | list[Any] = json.loads(text)
    return result


def _backup_path(path: Path) -> Path:
    return path.with_suffix(path.suffix + ".bak")


def _read_json(path: Path) -> dict[str, Any] | list[Any]:
    if not path.exists():
        return {}
    try:
        return _parse_json_file(path)
    except ValueError as e:
        backup_path = _backup_path(path)
        if path.name in _CRITICAL_FILENAMES and backup_path.exists():
            try:
                result = _parse_json_file(backup_path)
                logger.warning("JSON parse error (file: %s, error: %s), using the backup", path, e)
                return result
            except (OSError, ValueError):
                pass
        logger.warning("JSON parse error (file: %s, error: %s), returning empty dict", path, e)
        return {}


def _read_user_text(path: Path) -> str:
    """Read a file a person may have written by hand, whatever its encoding."""
    raw = _when_free(path.read_bytes)
    try:
        # Windows PowerShell 5 writes UTF-16 for `echo "..." > file.md`
        utf16 = raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE))
        text = raw.decode("utf-16" if utf16 else "utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode(locale.getpreferredencoding(False), errors="replace")
    return text.replace("\r\n", "\n")


def _take(path: Path, archive_dir: Path) -> tuple[str, Path] | None:
    """Move a file a person wrote to archive_dir. Returns its text and where it is now.

    None if that fails, such as for a file still open in an editor on Windows. It stays
    for the next cycle, and the caller goes on with the others: an error here would lose
    the ones already taken.
    """
    try:
        text = _read_user_text(path)
        dest = _unused_path(archive_dir / path.name)
        _when_free(lambda: path.rename(dest))
    except OSError as e:
        logger.warning("Not taken, will be tried again in the next cycle: %s", e)
        return None
    return text, dest


def _unused_path(path: Path) -> Path:
    """Return path, or path with a -2, -3, … suffix if it already exists."""
    candidate = path
    counter = 2
    while candidate.exists():
        candidate = path.with_name(f"{path.stem}-{counter}{path.suffix}")
        counter += 1
    return candidate


def _atomic_write_text(path: Path, content: str, encoding: str = "utf-8") -> None:
    """Perform an atomic write to the file using a temp file and rename.

    Protects the original file if the write fails due to a full disk, permission error, etc.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    # Unique per write: the MCP server and a background run write the same files
    tmp_path = path.with_name(f".{uuid.uuid4().hex}.tmp")
    try:
        tmp_path.write_text(content, encoding=encoding)
        _when_free(lambda: os.replace(str(tmp_path), str(path)))
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise


def _write_json(path: Path, data: dict[str, Any] | list[Any]) -> None:
    """Write JSON data to a file.

    Critical files get a .bak copy first. A file that does not parse is kept as
    *.corrupt-<timestamp> instead, so neither it nor a good .bak is overwritten.
    """
    if path.exists():
        try:
            backup_path: Path | None = None
            try:
                _parse_json_file(path)
                if path.name in _CRITICAL_FILENAMES:
                    backup_path = _backup_path(path)
            except ValueError:
                ts = datetime.now(UTC).strftime("%Y%m%d-%H%M%S-%f")
                backup_path = path.with_name(f"{path.name}.corrupt-{ts}")
                logger.warning("Unreadable JSON kept as %s", backup_path)
            if backup_path is not None:
                backup_path.write_bytes(path.read_bytes())
                logger.debug("Backup created: %s", backup_path)
        except OSError as e:
            logger.warning("Backup failed (file: %s, error: %s)", path, e)

    content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    _atomic_write_text(path, content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Identity
# ---------------------------------------------------------------------------


class IdentityRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths

    def read(self) -> str:
        p = self._paths.identity_path
        return _read_user_text(p) if p.exists() else ""

    def write(self, content: str) -> None:
        p = self._paths.identity_path
        _atomic_write_text(p, content)


# ---------------------------------------------------------------------------
# Progress
# ---------------------------------------------------------------------------


class ProgressRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths

    def read(self) -> dict[str, Any]:
        data = _read_json(self._paths.progress_path)
        return data if isinstance(data, dict) else {}

    def write(self, data: dict[str, Any]) -> None:
        _write_json(self._paths.progress_path, data)


# ---------------------------------------------------------------------------
# Backlog
# ---------------------------------------------------------------------------


class BacklogRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths

    def read(self) -> dict[str, Any]:
        if not self._paths.backlog_path.exists():
            return {"version": 2, "items": []}
        data = _read_json(self._paths.backlog_path)
        return data if isinstance(data, dict) else {"version": 2, "items": []}

    def write(self, data: dict[str, Any]) -> None:
        _write_json(self._paths.backlog_path, data)


# ---------------------------------------------------------------------------
# Mutations (dynamic personas & adversarials)
# ---------------------------------------------------------------------------


class MutationsRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths

    def read_personas(self) -> list[Any]:
        data = _read_json(self._paths.dynamic_personas_path)
        return data if isinstance(data, list) else []

    def write_personas(self, data: list[Any]) -> None:
        _write_json(self._paths.dynamic_personas_path, data)

    def read_adversarials(self) -> list[Any]:
        data = _read_json(self._paths.dynamic_adversarials_path)
        return data if isinstance(data, list) else []

    def write_adversarials(self, data: list[Any]) -> None:
        _write_json(self._paths.dynamic_adversarials_path, data)


# ---------------------------------------------------------------------------
# Advice (from meta-observe guru)
# ---------------------------------------------------------------------------


class AdviceRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths

    def read(self) -> dict[str, Any]:
        data = _read_json(self._paths.advice_path)
        if not isinstance(data, dict):
            return {}
        # The file holds what the model wrote; the observe prompt joins these as strings
        for key in ("untapped_areas", "diminishing_returns"):
            if key in data:
                data[key] = [as_text(v) for v in as_list(data[key])]
        return data

    def write(self, data: dict[str, Any]) -> None:
        _write_json(self._paths.advice_path, data)


# ---------------------------------------------------------------------------
# Environment cache
# ---------------------------------------------------------------------------


class EnvironmentRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths

    def read(self) -> dict[str, Any]:
        data = _read_json(self._paths.environment_path)
        return data if isinstance(data, dict) else {}

    def write(self, data: dict[str, Any]) -> None:
        _write_json(self._paths.environment_path, data)


# ---------------------------------------------------------------------------
# Scout cache
# ---------------------------------------------------------------------------


class ScoutRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths

    def read(self) -> dict[str, Any]:
        data = _read_json(self._paths.scout_path)
        return data if isinstance(data, dict) else {}

    def write(self, data: dict[str, Any]) -> None:
        _write_json(self._paths.scout_path, data)


# ---------------------------------------------------------------------------
# Pending (cautious-mode pause state)
# ---------------------------------------------------------------------------


class PendingRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths

    def read(self) -> dict[str, Any]:
        data = _read_json(self._paths.pending_path)
        return data if isinstance(data, dict) else {}

    def write(self, data: dict[str, Any]) -> None:
        _write_json(self._paths.pending_path, data)

    def clear(self) -> None:
        if self._paths.pending_path.exists():
            _when_free(self._paths.pending_path.unlink)


# ---------------------------------------------------------------------------
# Proposals
# ---------------------------------------------------------------------------


class ProposalRepository:
    def __init__(self, paths: EvonestPaths, progress: ProgressRepository) -> None:
        self._paths = paths
        self._progress = progress

    def add(self, content: str, title: str | None = None, persona_id: str | None = None) -> str:
        """Save a proposal file and return its path.

        Filename format: {persona}-{title-slug}-{HHMMSS}.md
        Falls back to proposal-{HHMMSS}.md when title is absent.
        """
        self._paths.proposals_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(UTC).strftime("%H%M%S")
        if title:
            title_slug = _slugify(title)
            if persona_id:
                persona_slug = _slugify(persona_id)
                stem = f"{persona_slug}-{title_slug}-{ts}"
            else:
                stem = f"{title_slug}-{ts}"
        else:
            stem = f"proposal-{ts}"
        path = self._paths.proposals_dir / f"{stem}.md"
        # Path traversal prevention: verify the resolved path is inside proposals_dir
        try:
            resolved_path = path.resolve()
            resolved_dir = self._paths.proposals_dir.resolve()
            if not resolved_path.is_relative_to(resolved_dir):
                logger.warning("Path traversal attempt blocked: %s", path)
                path = self._paths.proposals_dir / f"proposal-{ts}.md"
        except (ValueError, OSError):
            logger.warning("Path validation failed, using safe default path: %s", path)
            path = self._paths.proposals_dir / f"proposal-{ts}.md"
        # Collision guard
        counter = 2
        while path.exists():
            path = self._paths.proposals_dir / f"{stem}-{counter}.md"
            counter += 1
        _atomic_write_text(path, content)
        return str(path)

    def list(self) -> list[Path]:
        """Return all pending proposal files sorted by name."""
        if not self._paths.proposals_dir.exists():
            return []
        return sorted(self._paths.proposals_dir.glob("*.md"))

    def mark_done(self, filename: str) -> Path:
        """Move a proposal to proposals/done/. Returns destination path.

        Args:
            filename: Bare filename or full path.

        Raises:
            FileNotFoundError: If the proposal file does not exist.
        """
        src = self._paths.proposals_dir / Path(filename).name
        if not src.exists():
            raise FileNotFoundError(f"Proposal not found: {src}")
        self._paths.proposals_done_dir.mkdir(parents=True, exist_ok=True)
        dest = _unused_path(self._paths.proposals_done_dir / src.name)
        _when_free(lambda: src.rename(dest))
        return dest


def _move_back(taken: list[tuple[Path, Path]]) -> None:
    for source, dest in taken:
        if dest.exists():
            dest.rename(_unused_path(source))
    taken.clear()


# ---------------------------------------------------------------------------
# Stimuli
# ---------------------------------------------------------------------------


class StimulusRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths
        self._taken: list[tuple[Path, Path]] = []  # (where it was, where it is now)

    def add(self, content: str) -> str:
        """Save a stimulus file and return its path."""
        self._paths.stimuli_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(UTC).strftime("%Y%m%d-%H%M%S-%f")
        path = _unused_path(self._paths.stimuli_dir / f"stimulus-{ts}.md")
        # Path traversal prevention: verify the resolved path is inside stimuli_dir
        try:
            resolved_path = path.resolve()
            resolved_dir = self._paths.stimuli_dir.resolve()
            if not resolved_path.is_relative_to(resolved_dir):
                logger.warning("Path traversal attempt blocked: %s", path)
                path = _unused_path(self._paths.stimuli_dir / f"stimulus-{ts}.md")
        except (ValueError, OSError):
            logger.warning("Path validation failed, using safe default path: %s", path)
            path = _unused_path(self._paths.stimuli_dir / f"stimulus-{ts}.md")
        _atomic_write_text(path, content)
        return str(path)

    def consume(self) -> list[str]:
        """Read all unprocessed stimuli, move to .processed/, return contents."""
        self._paths.processed_stimuli_dir.mkdir(parents=True, exist_ok=True)
        results: list[str] = []
        self._taken = []
        if not self._paths.stimuli_dir.exists():
            return results
        for f in sorted(self._paths.stimuli_dir.glob("*.md")):
            taken = _take(f, self._paths.processed_stimuli_dir)
            if taken is not None:
                results.append(taken[0])
                self._taken.append((f, taken[1]))
        return results

    def restore(self) -> None:
        """Put the files of the last consume() back: the run that took them did not use them."""
        _move_back(self._taken)


# ---------------------------------------------------------------------------
# Decisions
# ---------------------------------------------------------------------------


class DecisionRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths
        self._taken: list[tuple[Path, Path]] = []  # (where it was, where it is now)

    def add(self, content: str) -> str:
        """Save a decision file and return its path."""
        self._paths.decisions_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(UTC).strftime("%Y%m%d-%H%M%S-%f")
        path = _unused_path(self._paths.decisions_dir / f"decision-{ts}.md")
        _atomic_write_text(path, content)
        return str(path)

    def consume(self) -> list[str]:
        """Read all decision files, move to .processed/, return contents."""
        results: list[str] = []
        self._taken = []
        if not self._paths.decisions_dir.exists():
            return results
        for f in sorted(self._paths.decisions_dir.glob("*.md")):
            # Kept, not deleted: the cycle that takes a decision can still fail before using it
            self._paths.processed_decisions_dir.mkdir(parents=True, exist_ok=True)
            taken = _take(f, self._paths.processed_decisions_dir)
            if taken is not None:
                results.append(taken[0])
                self._taken.append((f, taken[1]))
        return results

    def restore(self) -> None:
        """Put the files of the last consume() back: the run that took them did not use them."""
        _move_back(self._taken)


# ---------------------------------------------------------------------------
# History
# ---------------------------------------------------------------------------


class HistoryRepository:
    def __init__(self, paths: EvonestPaths) -> None:
        self._paths = paths

    def save_cycle(self, cycle_num: int, data: dict[str, Any]) -> Path:
        """Save a cycle result to history."""
        self._paths.history_dir.mkdir(parents=True, exist_ok=True)
        path = self._paths.history_dir / f"cycle-{cycle_num:04d}.json"
        if path.exists():
            # The cycle counter restarted (progress.json lost): never overwrite old history
            numbers = [
                int(m.group(1))
                for f in self.list_files()
                if (m := re.fullmatch(r"cycle-(\d+)\.json", f.name))
            ]
            path = self._paths.history_dir / f"cycle-{max(numbers) + 1:04d}.json"
        _write_json(path, data)
        return path

    def list_files(self) -> list[Path]:
        """Return history files sorted by cycle number (oldest first)."""
        if not self._paths.history_dir.exists():
            return []
        # By length first: cycle-10000 comes after cycle-9999
        files = self._paths.history_dir.glob("cycle-*.json")
        return sorted(files, key=lambda f: (len(f.name), f.name))
