"""Tarball-based export/import of a `.noory/rag/` index.

A snapshot bundles ``vec.db``, ``graph/``, ``manifest.json`` and ``settings.json``
together with a ``snapshot.json`` header that records the embedding model,
dimension, and plugin version. ``import_snapshot`` verifies the header and
refuses to apply when the model/dim disagrees with the destination settings.
It replaces those four members only and moves the previous ones to a backup.
"""

from __future__ import annotations

import gzip
import itertools
import json
import shutil
import tarfile
import zlib
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Any

from ..domain.models import FileDiff

SNAPSHOT_FORMAT_VERSION = 1
HEADER_NAME = "snapshot.json"
INDEX_MEMBERS = ("vec.db", "graph", "manifest.json", "settings.json")


@dataclass(frozen=True)
class SnapshotHeader:
    format_version: int
    created_at: str
    embedding_model: str
    embedding_dim: int
    plugin_version: str
    stats: dict[str, int]

    def to_json(self) -> dict[str, Any]:
        return {
            "format_version": self.format_version,
            "created_at": self.created_at,
            "embedding": {"model": self.embedding_model, "dim": self.embedding_dim},
            "plugin_version": self.plugin_version,
            "stats": dict(self.stats),
        }


class IncompatibleSnapshotError(Exception):
    pass


def export_snapshot(
    state_dir: Path,
    out_path: Path,
    *,
    embedding_model: str,
    embedding_dim: int,
    plugin_version: str,
    stats: dict[str, int] | None = None,
) -> SnapshotHeader:
    if not state_dir.exists():
        raise FileNotFoundError(f"state dir not found: {state_dir}")

    header = SnapshotHeader(
        format_version=SNAPSHOT_FORMAT_VERSION,
        created_at=datetime.now(UTC).isoformat(timespec="seconds"),
        embedding_model=embedding_model,
        embedding_dim=embedding_dim,
        plugin_version=plugin_version,
        stats=dict(stats or {}),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out_path, "w:gz") as tar:
        header_bytes = json.dumps(header.to_json(), indent=2).encode("utf-8")
        info = tarfile.TarInfo(name=HEADER_NAME)
        info.size = len(header_bytes)
        info.mtime = int(datetime.now(UTC).timestamp())
        import io

        tar.addfile(info, io.BytesIO(header_bytes))
        for member in INDEX_MEMBERS:
            src = state_dir / member
            if src.exists():
                tar.add(src, arcname=member)
    return header


def read_header(in_path: Path) -> SnapshotHeader:
    with tarfile.open(in_path, "r:gz") as tar:
        member = tar.getmember(HEADER_NAME)
        f = tar.extractfile(member)
        if f is None:
            raise IncompatibleSnapshotError("snapshot.json unreadable")
        data = json.loads(f.read().decode("utf-8"))
    return SnapshotHeader(
        format_version=int(data.get("format_version", 0)),
        created_at=str(data.get("created_at", "")),
        embedding_model=str(data.get("embedding", {}).get("model", "")),
        embedding_dim=int(data.get("embedding", {}).get("dim", 0)),
        plugin_version=str(data.get("plugin_version", "")),
        stats=dict(data.get("stats", {})),
    )


def _index_entries(state_dir: Path) -> list[Path]:
    """The files an import replaces: snapshot members plus database side files
    (``vec.db-journal``, ``graph.wal``). Everything else in the state dir
    (``raw/``, probes, feedback) is the user's and is not part of a snapshot."""
    return [
        p
        for p in sorted(state_dir.iterdir())
        if p.name in INDEX_MEMBERS or p.name.startswith(("vec.db-", "graph."))
    ]


def _make_backup_dir(state_dir: Path) -> Path:
    """Create ``rag.bak-<time>``, or ``rag.bak-<time>-2`` and so on for further
    imports within the same second."""
    base = f"{state_dir.name}.bak-{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}"
    for n in itertools.count(1):
        backup = state_dir.with_name(base if n == 1 else f"{base}-{n}")
        try:
            backup.mkdir()
        except FileExistsError:
            continue
        # The backup sits outside the ignored state dir and holds document text.
        (backup / ".gitignore").write_text("*\n", encoding="utf-8")
        return backup
    raise AssertionError("unreachable")


def _verify_checksum(in_path: Path) -> None:
    """Read the whole archive once. ``tarfile`` stops at the last member and never
    reaches the gzip checksum, so it would unpack a damaged ``vec.db`` in silence."""
    try:
        with gzip.open(in_path) as f:
            while f.read(1 << 20):
                pass
    except (zlib.error, EOFError, OSError) as e:
        raise tarfile.ReadError(f"the file is damaged or incomplete ({e})") from e


def _is_index_member(member: tarfile.TarInfo) -> bool:
    parts = PurePosixPath(member.name).parts
    return (
        (member.isfile() or member.isdir())
        and bool(parts)
        and parts[0] in INDEX_MEMBERS
        and ".." not in parts
    )


def import_snapshot(
    in_path: Path,
    state_dir: Path,
    *,
    expected_model: str,
    expected_dim: int,
    plugin_major: str,
    mode: str = "replace",
) -> SnapshotHeader:
    if mode not in {"replace", "merge"}:
        raise ValueError(f"unsupported import mode: {mode}")

    header = read_header(in_path)
    if header.format_version != SNAPSHOT_FORMAT_VERSION:
        raise IncompatibleSnapshotError(
            f"unsupported snapshot format_version={header.format_version}"
        )
    if header.embedding_model != expected_model:
        raise IncompatibleSnapshotError(
            f"embedding.model mismatch: snapshot={header.embedding_model!r}, "
            f"expected={expected_model!r}"
        )
    if header.embedding_dim != expected_dim:
        raise IncompatibleSnapshotError(
            f"embedding.dim mismatch: snapshot={header.embedding_dim}, "
            f"expected={expected_dim}"
        )
    snapshot_major = (header.plugin_version or "0").split(".")[0]
    if snapshot_major != plugin_major:
        raise IncompatibleSnapshotError(
            f"plugin major mismatch: snapshot={snapshot_major}, expected={plugin_major}"
        )
    if mode == "merge":
        raise IncompatibleSnapshotError("merge mode not yet supported in v0.1")
    _verify_checksum(in_path)

    replaced = _index_entries(state_dir) if state_dir.exists() else []
    backup = _make_backup_dir(state_dir) if replaced else None

    state_dir.mkdir(parents=True, exist_ok=True)
    moved: list[Path] = []
    try:
        if backup is not None:
            for entry in replaced:
                shutil.move(str(entry), str(backup / entry.name))
                moved.append(entry)
        with tarfile.open(in_path, "r:gz") as tar:
            members = [m for m in tar.getmembers() if _is_index_member(m)]
            tar.extractall(path=state_dir, members=members, filter="data")
    except Exception:
        if len(moved) == len(replaced):  # extraction started: drop its partial output
            for entry in _index_entries(state_dir):
                if entry.is_dir():
                    shutil.rmtree(entry)
                else:
                    entry.unlink()
        if backup is not None:
            for entry in moved:
                shutil.move(str(backup / entry.name), str(entry))
            shutil.rmtree(backup, ignore_errors=True)
        raise
    return header


def diff_after_restore(prior: dict[str, str], restored: dict[str, str]) -> FileDiff:
    """Convenience helper to report what changed after an import."""
    added = sorted(p for p in restored if p not in prior)
    removed = sorted(p for p in prior if p not in restored)
    changed = sorted(
        p for p in restored if p in prior and prior[p] != restored[p]
    )
    return FileDiff(added=tuple(added), changed=tuple(changed), removed=tuple(removed))
