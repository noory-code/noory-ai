"""Unit tests for :mod:`rag_mcp.infrastructure.snapshot`."""

from __future__ import annotations

import random
import tarfile
from datetime import datetime

import pytest

from rag_mcp.infrastructure import snapshot as snap


def test_export_then_import_replace_roundtrip(tmp_path, tmp_state) -> None:
    # Seed the state with some content.
    (tmp_state.state_dir / "vec.db").write_bytes(b"vec-bytes")
    (tmp_state.graph_dir).mkdir(exist_ok=True)
    (tmp_state.graph_dir / "kuzu.kz").write_bytes(b"graph-bytes")
    (tmp_state.manifest_file).write_text('{"hashes": {"a.md": "h"}}')
    (tmp_state.settings_file).write_text("{}")

    out = tmp_path / "snap.tar.gz"
    header = snap.export_snapshot(
        tmp_state.state_dir,
        out,
        embedding_model="m",
        embedding_dim=384,
        plugin_version="0.1.0",
        stats={"chunks": 3},
    )
    assert out.exists()
    assert header.embedding_dim == 384

    # Wipe and re-import.
    import shutil

    shutil.rmtree(tmp_state.state_dir)
    snap.import_snapshot(
        out,
        tmp_state.state_dir,
        expected_model="m",
        expected_dim=384,
        plugin_major="0",
        mode="replace",
    )
    assert (tmp_state.state_dir / "vec.db").read_bytes() == b"vec-bytes"
    assert (tmp_state.graph_dir / "kuzu.kz").read_bytes() == b"graph-bytes"


def test_import_rejects_dim_mismatch(tmp_path, tmp_state) -> None:
    (tmp_state.state_dir / "vec.db").write_bytes(b"x")
    out = tmp_path / "snap.tar.gz"
    snap.export_snapshot(
        tmp_state.state_dir,
        out,
        embedding_model="m",
        embedding_dim=384,
        plugin_version="0.1.0",
    )
    with pytest.raises(snap.IncompatibleSnapshotError):
        snap.import_snapshot(
            out,
            tmp_state.state_dir,
            expected_model="m",
            expected_dim=768,
            plugin_major="0",
        )


def test_import_rejects_model_mismatch(tmp_path, tmp_state) -> None:
    out = tmp_path / "snap.tar.gz"
    snap.export_snapshot(
        tmp_state.state_dir,
        out,
        embedding_model="a",
        embedding_dim=384,
        plugin_version="0.1.0",
    )
    with pytest.raises(snap.IncompatibleSnapshotError):
        snap.import_snapshot(
            out,
            tmp_state.state_dir,
            expected_model="b",
            expected_dim=384,
            plugin_major="0",
        )


def test_import_rejects_major_mismatch(tmp_path, tmp_state) -> None:
    out = tmp_path / "snap.tar.gz"
    snap.export_snapshot(
        tmp_state.state_dir,
        out,
        embedding_model="m",
        embedding_dim=384,
        plugin_version="0.1.0",
    )
    with pytest.raises(snap.IncompatibleSnapshotError):
        snap.import_snapshot(
            out,
            tmp_state.state_dir,
            expected_model="m",
            expected_dim=384,
            plugin_major="1",
        )


def _snapshot(tmp_path, names=("vec.db", "manifest.json", "settings.json")):
    src = tmp_path / "sender"
    src.mkdir()
    for name in names:
        (src / name).write_text(f"new {name}", encoding="utf-8")
    out = tmp_path / "snap.tar.gz"
    snap.export_snapshot(
        src, out, embedding_model="m", embedding_dim=384, plugin_version="0.1.0"
    )
    return out


def _import(out, state_dir):
    return snap.import_snapshot(
        out, state_dir, expected_model="m", expected_dim=384, plugin_major="0"
    )


def test_import_keeps_the_users_own_files_and_backs_up_the_index(tmp_path, tmp_state) -> None:
    state = tmp_state.state_dir
    (tmp_state.raw_dir / "mine.md").write_text("mine", encoding="utf-8")
    tmp_state.probes_file.write_text("probes", encoding="utf-8")
    tmp_state.feedback_file.write_text("feedback", encoding="utf-8")
    tmp_state.vec_db.write_text("old", encoding="utf-8")
    (state / "graph.wal").write_text("old", encoding="utf-8")

    _import(_snapshot(tmp_path), state)

    assert (tmp_state.raw_dir / "mine.md").read_text(encoding="utf-8") == "mine"
    assert tmp_state.probes_file.read_text(encoding="utf-8") == "probes"
    assert tmp_state.feedback_file.read_text(encoding="utf-8") == "feedback"
    assert tmp_state.vec_db.read_text(encoding="utf-8") == "new vec.db"
    assert not (state / "graph.wal").exists()
    (backup,) = state.parent.glob("rag.bak-*")
    assert sorted(p.name for p in backup.iterdir()) == [".gitignore", "graph.wal", "vec.db"]
    assert (backup / ".gitignore").read_text(encoding="utf-8") == "*\n"


def test_failed_import_restores_the_previous_index(tmp_path, tmp_state, monkeypatch) -> None:
    state = tmp_state.state_dir
    (tmp_state.raw_dir / "mine.md").write_text("mine", encoding="utf-8")
    tmp_state.vec_db.write_text("old", encoding="utf-8")
    out = _snapshot(tmp_path)

    def broken(self, path, **kwargs):
        (state / "vec.db").write_text("half", encoding="utf-8")
        (state / "manifest.json").write_text("half", encoding="utf-8")
        raise OSError("disk full")

    monkeypatch.setattr(snap.tarfile.TarFile, "extractall", broken)
    with pytest.raises(OSError, match="disk full"):
        _import(out, state)

    assert tmp_state.vec_db.read_text(encoding="utf-8") == "old"
    assert not tmp_state.manifest_file.exists()
    assert (tmp_state.raw_dir / "mine.md").exists()
    assert not list(state.parent.glob("rag.bak-*"))


def test_import_restores_when_an_index_file_cannot_be_moved(
    tmp_path, tmp_state, monkeypatch
) -> None:
    tmp_state.graph_dir.write_text("old graph", encoding="utf-8")
    tmp_state.vec_db.write_text("old vec", encoding="utf-8")
    out = _snapshot(tmp_path)
    real_move = snap.shutil.move

    def locked(src, dst):
        if src.endswith("vec.db"):
            raise PermissionError("in use")
        return real_move(src, dst)

    monkeypatch.setattr(snap.shutil, "move", locked)
    with pytest.raises(PermissionError):
        _import(out, tmp_state.state_dir)
    assert tmp_state.graph_dir.read_text(encoding="utf-8") == "old graph"
    assert tmp_state.vec_db.read_text(encoding="utf-8") == "old vec"


def test_two_imports_within_one_second_both_work(tmp_path, tmp_state, monkeypatch) -> None:
    class FrozenClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 1, 2, 3, 4, 5, tzinfo=tz)

    tmp_state.vec_db.write_text("old", encoding="utf-8")
    out = _snapshot(tmp_path)
    monkeypatch.setattr(snap, "datetime", FrozenClock)

    _import(out, tmp_state.state_dir)
    _import(out, tmp_state.state_dir)

    first, second = sorted(tmp_state.state_dir.parent.glob("rag.bak-*"))
    assert (first / "vec.db").read_text(encoding="utf-8") == "old"
    assert (second / "vec.db").read_text(encoding="utf-8") == "new vec.db"


def test_import_refuses_a_damaged_snapshot(tmp_path, tmp_state) -> None:
    tmp_state.vec_db.write_text("old", encoding="utf-8")
    src = tmp_path / "sender"
    src.mkdir()
    (src / "vec.db").write_bytes(random.Random(1).randbytes(100_000))
    out = tmp_path / "snap.tar.gz"
    snap.export_snapshot(
        src, out, embedding_model="m", embedding_dim=384, plugin_version="0.1.0"
    )
    data = bytearray(out.read_bytes())
    data[len(data) // 2] ^= 0xFF
    out.write_bytes(bytes(data))

    with pytest.raises(tarfile.ReadError, match="damaged"):
        _import(out, tmp_state.state_dir)
    assert tmp_state.vec_db.read_text(encoding="utf-8") == "old"
    assert not list(tmp_state.state_dir.parent.glob("rag.bak-*"))
