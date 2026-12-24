"""Server-tool-level tests: response shapes, export ordering, argument
bounds, corrupt-manifest surfacing, and settings staleness.

These drive the ``tool_*`` functions directly (same pattern as
``test_evaluate``): a tmp project root via ``RAG_PROJECT_ROOT`` plus
``tool_set_settings`` with a never-loaded "fake" embedding model, so no real
sentence-transformers model is ever downloaded.
"""

from __future__ import annotations

import io
import json
import os
import sys
import tarfile
import unicodedata
from pathlib import Path
from typing import Any

import pytest

from rag_mcp import server as srv


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("RAG_PROJECT_ROOT", str(tmp_path))
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    srv._State.reset()
    yield tmp_path
    srv._State.reset()


def _settings_payload() -> dict[str, Any]:
    return {
        "sources": [{"path": ".noory/rag/raw/", "recursive": True}],
        "embedding": {"provider": "local", "model": "fake", "dim": 16},
        "chunking": {"target_tokens": 400, "max_tokens": 800, "min_tokens": 100},
        "graph": {"expand_depth": 1, "community_algo": "leiden"},
    }


def _configure(project: Path) -> None:
    r = srv.tool_set_settings(_settings_payload())
    assert r["ok"], r


def _inject_fake_embedder() -> None:
    """Swap the wired embedder/vector/indexer/searcher for FakeEmbedder(16).

    Obtained through ``_State.get()`` so the container's staleness bookkeeping
    stays intact; only the embedding-touching parts are replaced.
    """
    from _helpers.fake_embedder import FakeEmbedder

    from rag_mcp.application.indexer import Indexer
    from rag_mcp.application.searcher import Searcher
    from rag_mcp.infrastructure.vector_sqlitevec import SqliteVecIndex

    container = srv._State.get()
    fake = FakeEmbedder(dim=16)
    container.embedder = fake
    container.vector.close()
    container.vector = SqliteVecIndex(container.paths.vec_db, dim=16)
    container.indexer = Indexer(
        embedder=fake,
        vector=container.vector,
        graph=container.graph,
        manifest=container.manifest,
        sources=container.sources,
        project_root=container.paths.project_root,
    )
    container.searcher = Searcher(
        embedder=fake, vector=container.vector, graph=container.graph
    )


# ------------------------------------------------------------ MAJOR-2: export


def test_export_computes_stats_before_close_before_tarball(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """rag_export must compute stats on the live handles, then close (flush),
    then read the tarball — otherwise stats reopens the connections the close
    was supposed to flush."""
    _configure(project)
    container = srv._State.get()
    events: list[str] = []

    orig_close = container.close
    orig_vstats = container.vector.stats
    orig_export = srv.snap.export_snapshot

    def close_spy() -> None:
        events.append("close")
        orig_close()

    def vstats_spy() -> dict[str, int]:
        events.append("stats")
        return orig_vstats()

    def export_spy(*args: Any, **kwargs: Any) -> Any:
        events.append("export")
        return orig_export(*args, **kwargs)

    monkeypatch.setattr(container, "close", close_spy)
    monkeypatch.setattr(container.vector, "stats", vstats_spy)
    monkeypatch.setattr(srv.snap, "export_snapshot", export_spy)

    out = project / "snap.tar.gz"
    r = srv.tool_export(str(out))
    assert r["ok"], r
    assert out.exists()
    assert {"stats", "close", "export"} <= set(events)
    assert events.index("stats") < events.index("close") < events.index("export")


# ----------------------------------------------------- MINOR-1: schema bounds


def test_search_rejects_out_of_bounds_k(project: Path) -> None:
    _configure(project)
    for bad in (0, 65):
        r = srv.tool_search("anything", k=bad)
        assert r["ok"] is False, r
        assert "out of range" in r["error"] and "k" in r["error"]


def test_search_rejects_out_of_bounds_expand_depth(project: Path) -> None:
    _configure(project)
    for bad in (-1, 5):
        r = srv.tool_search("anything", expand_depth=bad)
        assert r["ok"] is False, r
        assert "out of range" in r["error"] and "expand_depth" in r["error"]


def test_search_graph_rejects_out_of_bounds_depth(project: Path) -> None:
    _configure(project)
    for bad in (0, 5):
        r = srv.tool_search_graph("Whatever", depth=bad)
        assert r["ok"] is False, r
        assert "out of range" in r["error"] and "depth" in r["error"]


def test_evaluate_rejects_out_of_bounds_k(project: Path) -> None:
    _configure(project)
    r0 = srv.tool_set_probes([{"id": "p1", "query": "q"}])
    assert r0["ok"], r0
    for bad in (0, 33):
        r = srv.tool_evaluate(k=bad)
        assert r["ok"] is False, r
        assert "out of range" in r["error"] and "k" in r["error"]


def test_evaluate_rejects_out_of_bounds_expand_depth(project: Path) -> None:
    _configure(project)
    r0 = srv.tool_set_probes([{"id": "p1", "query": "q"}])
    assert r0["ok"], r0
    r = srv.tool_evaluate(expand_depth=5)
    assert r["ok"] is False, r
    assert "out of range" in r["error"] and "expand_depth" in r["error"]


# ------------------------------------------- MINOR-2: corrupt manifest warning


def test_diff_files_surfaces_corrupt_manifest_warning(project: Path) -> None:
    _configure(project)
    raw = project / ".noory" / "rag" / "raw"
    (raw / "a.md").write_text("# A", encoding="utf-8")
    manifest = project / ".noory" / "rag" / "manifest.json"
    manifest.write_text("{definitely not json", encoding="utf-8")

    r = srv.tool_diff_files()
    assert r["ok"] is True, r
    assert ".noory/rag/raw/a.md" in r["added"]
    assert "corrupt" in r.get("warning", "")


def test_diff_files_no_warning_when_manifest_healthy(project: Path) -> None:
    _configure(project)
    raw = project / ".noory" / "rag" / "raw"
    (raw / "a.md").write_text("# A", encoding="utf-8")

    r = srv.tool_diff_files()
    assert r["ok"] is True, r
    assert "warning" not in r


def test_upsert_chunks_surfaces_corrupt_manifest_warning(project: Path) -> None:
    _configure(project)
    _inject_fake_embedder()
    raw = project / ".noory" / "rag" / "raw"
    (raw / "a.md").write_text("# A", encoding="utf-8")
    manifest = project / ".noory" / "rag" / "manifest.json"
    manifest.write_text("{definitely not json", encoding="utf-8")

    r = srv.tool_upsert_chunks(
        file=".noory/rag/raw/a.md", chunks=[{"text": "alpha"}]
    )
    assert r["ok"] is True, r
    assert "corrupt" in r.get("warning", "")
    # The manifest is usable again after the incremental save.
    hashes = json.loads(manifest.read_text(encoding="utf-8"))["hashes"]
    assert ".noory/rag/raw/a.md" in hashes


# ------------------------------------------------ MINOR-3: structured errors


def test_import_corrupt_tarball_returns_structured_error(project: Path) -> None:
    bad = project / "corrupt.tar.gz"
    bad.write_bytes(b"this is not a tarball at all")
    r = srv.tool_import(str(bad))
    assert r["ok"] is False, r
    assert "snapshot" in r["error"]


def test_import_tarball_missing_header_returns_structured_error(project: Path) -> None:
    _configure(project)
    weird = project / "weird.tar.gz"
    with tarfile.open(weird, "w:gz") as tar:
        payload = b"x"
        info = tarfile.TarInfo("random.txt")
        info.size = len(payload)
        tar.addfile(info, io.BytesIO(payload))
    r = srv.tool_import(str(weird))
    assert r["ok"] is False, r
    assert "snapshot" in r["error"]


def test_import_unsupported_mode_returns_structured_error(project: Path) -> None:
    _configure(project)
    r = srv.tool_import(str(project / "whatever.tar.gz"), mode="sideways")
    assert r["ok"] is False, r
    assert "mode" in r["error"]


def test_search_unconfigured_project_returns_structured_error(project: Path) -> None:
    # No settings.json written: the error must be the structured shape, not
    # a raised SettingsError.
    r = srv.tool_search("anything")
    assert r["ok"] is False, r
    assert "settings" in r["error"]


# --------------------------------------------- MINOR-5: settings staleness


def test_external_settings_edit_is_seen_by_next_tool_call(project: Path) -> None:
    _configure(project)
    r1 = srv.tool_stats()
    assert r1["ok"], r1
    assert r1["embedding_model"] == "fake"

    settings_file = project / ".noory" / "rag" / "settings.json"
    data = json.loads(settings_file.read_text(encoding="utf-8"))
    data["embedding"]["model"] = "fake-v2"
    settings_file.write_text(json.dumps(data), encoding="utf-8")
    # Force an observable mtime bump even on coarse-timestamp filesystems.
    st = settings_file.stat()
    os.utime(settings_file, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))

    r2 = srv.tool_stats()
    assert r2["ok"], r2
    assert r2["embedding_model"] == "fake-v2"


def test_untouched_settings_keep_container_cached(project: Path) -> None:
    _configure(project)
    c1 = srv._State.get()
    c2 = srv._State.get()
    assert c1 is c2


# ------------------------------------------------ partial diff of one source


def test_diff_of_one_source_does_not_report_other_sources_as_removed(project: Path) -> None:
    payload = _settings_payload()
    payload["sources"] = [{"path": "docs/"}, {"path": "docs/api/"}, {"path": "notes/"}]
    r = srv.tool_set_settings(payload)
    assert r["ok"], r
    for rel in ("docs/api/a.md", "notes/b.md"):
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text("text", encoding="utf-8")
    manifest = project / ".noory" / "rag" / "manifest.json"
    indexed = ("docs/api/a.md", "docs/gone.md", "docs-old/c.md", "notes/b.md")
    manifest.write_text(json.dumps({"hashes": {p: "h" for p in indexed}}), encoding="utf-8")

    r = srv.tool_diff_files(source_path="docs/")
    assert r["ok"] is True, r
    assert r["changed"] == ["docs/api/a.md"]
    assert r["removed"] == ["docs/gone.md"]


# ------------------------------------------------ import closes open handles


def test_import_closes_the_container_before_replacing_files(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _configure(project)
    container = srv._State.get()
    events: list[str] = []
    monkeypatch.setattr(container, "close", lambda: events.append("close"))

    def import_spy(*args: Any, **kwargs: Any) -> Any:
        events.append("import")
        raise srv.snap.IncompatibleSnapshotError("stop here")

    monkeypatch.setattr(srv.snap, "import_snapshot", import_spy)
    r = srv.tool_import(str(project / "snap.tar.gz"))
    assert r["ok"] is False
    assert events == ["close", "import"]


# ----------------------------------- databases deleted while the server runs


def test_index_deleted_on_disk_is_rebuilt_without_a_restart(project: Path) -> None:
    """What /rag:rag-clear does: the files go away under a running server."""
    _configure(project)
    _inject_fake_embedder()
    rel = ".noory/rag/raw/a.md"
    (project / rel).write_text("# A", encoding="utf-8")
    payload: dict[str, Any] = {
        "file": rel,
        "chunks": [{"text": "alpha"}],
        "entities": [{"id": "a", "name": "A", "chunk_indices": [0]}],
    }
    assert srv.tool_upsert_chunks(**payload)["ok"]
    state = project / ".noory" / "rag"
    container = srv._State.get()
    container.close()  # Windows cannot delete open files
    if os.name != "nt":
        assert srv.tool_stats()["chunks"] == 1  # reopened, as in a live session
    for name in ("vec.db", "graph", "graph.wal", "manifest.json"):
        (state / name).unlink(missing_ok=True)

    stats = srv.tool_stats()
    assert (stats["chunks"], stats["entities"]) == (0, 0)
    assert srv.tool_upsert_chunks(**payload)["ok"]
    srv._State.reset()
    stats = srv.tool_stats()
    assert (stats["chunks"], stats["entities"]) == (1, 1)


# ------------------------------------------------ links that leave the project


def test_link_to_a_file_outside_the_project_does_not_stop_indexing(
    project: Path, tmp_path_factory: pytest.TempPathFactory
) -> None:
    _configure(project)
    raw = project / ".noory" / "rag" / "raw"
    (raw / "a.md").write_text("# A", encoding="utf-8")
    outside = tmp_path_factory.mktemp("elsewhere") / "shared.md"
    outside.write_text("shared", encoding="utf-8")
    try:
        (raw / "link.md").symlink_to(outside)
    except OSError:
        pytest.skip("this system does not allow creating symbolic links")

    r = srv.tool_diff_files()
    assert r["added"] == [".noory/rag/raw/a.md"]
    assert ".noory/rag/raw/link.md" in r["warning"]


def test_source_that_is_a_link_outside_the_project_does_not_stop_indexing(
    project: Path, tmp_path_factory: pytest.TempPathFactory
) -> None:
    payload = _settings_payload()
    payload["sources"] = [{"path": ".noory/rag/raw/"}, {"path": "shared/"}]
    assert srv.tool_set_settings(payload)["ok"]
    (project / ".noory" / "rag" / "raw" / "a.md").write_text("# A", encoding="utf-8")
    outside = tmp_path_factory.mktemp("elsewhere")
    (outside / "b.md").write_text("shared", encoding="utf-8")
    try:
        (project / "shared").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("this system does not allow creating symbolic links")
    manifest = project / ".noory" / "rag" / "manifest.json"
    manifest.write_text(json.dumps({"hashes": {"notes/gone.md": "h"}}), encoding="utf-8")

    r = srv.tool_diff_files()
    assert r["added"] == [".noory/rag/raw/a.md"]
    assert "shared" in r["warning"]

    r = srv.tool_diff_files(source_path="shared/")
    assert (r["added"], r["changed"], r["removed"]) == ([], [], [])
    assert "shared" in r["warning"]


# ------------------------------------------- embedding change over an index


def test_set_settings_warns_when_the_embedding_changes_under_an_index(project: Path) -> None:
    _configure(project)
    other = _settings_payload()
    other["embedding"] = {**other["embedding"], "model": "another-model"}

    assert "warning" not in srv.tool_set_settings(other)  # nothing is indexed yet
    manifest = project / ".noory" / "rag" / "manifest.json"
    manifest.write_text(json.dumps({"hashes": {"a.md": "h"}}), encoding="utf-8")
    assert "warning" not in srv.tool_set_settings(other)  # same embedding

    r = srv.tool_set_settings(_settings_payload())
    assert r["ok"] is True, r
    assert "another-model" in r["warning"]
    assert "rag-clear" in r["warning"]
    assert srv.tool_get_settings()["settings"]["embedding"]["model"] == "fake"


def test_set_settings_still_repairs_a_settings_file_it_cannot_read(project: Path) -> None:
    _configure(project)
    (project / ".noory" / "rag" / "settings.json").write_bytes(b"\xb0\xa1")
    assert srv.tool_set_settings(_settings_payload()) == {"ok": True}


# ---------------------------------------- relative snapshot paths


def test_relative_snapshot_paths_are_taken_from_the_project(
    project: Path, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Claude Code starts the server in the plugin's own folder."""
    _configure(project)
    elsewhere = tmp_path_factory.mktemp("plugin")
    monkeypatch.chdir(elsewhere)

    r = srv.tool_export("backup.tar.gz")
    assert r["ok"], r
    assert (project / "backup.tar.gz").is_file()
    assert list(elsewhere.iterdir()) == []

    assert srv.tool_import("backup.tar.gz")["ok"]


# --------------------------------------------- paths given to rag_upsert_chunks


def test_upsert_refuses_a_file_that_is_not_in_the_project(project: Path) -> None:
    _configure(project)
    _inject_fake_embedder()
    (project / ".noory" / "rag" / "raw" / "a.md").write_text("# A", encoding="utf-8")

    for bad in ("a.md", "../a.md"):
        r = srv.tool_upsert_chunks(file=bad, chunks=[{"text": "alpha"}])
        assert r["ok"] is False, r
        assert bad in r["error"] and "rag_diff_files" in r["error"]
    assert srv.tool_stats()["chunks"] == 0


def test_upsert_stores_other_spellings_of_a_path_as_the_diff_reports_it(project: Path) -> None:
    _configure(project)
    _inject_fake_embedder()
    rel = ".noory/rag/raw/a.md"
    (project / rel).write_text("# A", encoding="utf-8")

    for spelling in (rel, f"./{rel}", str(project / rel)):
        assert srv.tool_upsert_chunks(file=spelling, chunks=[{"text": "alpha"}])["ok"]
    stats = srv.tool_stats()
    assert (stats["files"], stats["chunks"]) == (1, 1)
    r = srv.tool_diff_files()
    assert (r["added"], r["changed"], r["removed"]) == ([], [], [])


def test_missing_fields_are_named_together_with_the_expected_ones(project: Path) -> None:
    _configure(project)
    _inject_fake_embedder()
    rel = ".noory/rag/raw/a.md"
    (project / rel).write_text("# A", encoding="utf-8")

    r = srv.tool_upsert_chunks(file=rel, chunks=[{"content": "alpha"}])
    assert r["ok"] is False
    assert "missing field 'text'" in r["error"] and "chunk_indices" in r["error"]
    r = srv.tool_rebalance_commit(merges=[{"keep": "a", "drop_id": "b"}])
    assert r["ok"] is False
    assert "missing field 'keep_id'" in r["error"]


# ------------------------------------------------------ search before the setup


def test_search_before_the_setup_names_the_next_step(project: Path) -> None:
    assert "/rag:init-rag" in srv.tool_search("anything")["error"]


# --------------------------------------------------------- damaged feedback file


@pytest.mark.parametrize("content", [b"{bad", b"\xb0\xa1", b'{"feedback": [{}]}'])
def test_damaged_feedback_file_does_not_stop_search(project: Path, content: bytes) -> None:
    _configure(project)
    rank = srv._State.get().searcher.feedback_boosts
    _inject_fake_embedder()
    srv._State.get().searcher.feedback_boosts = rank
    rel = ".noory/rag/raw/a.md"
    (project / rel).write_text("# A", encoding="utf-8")
    assert srv.tool_upsert_chunks(file=rel, chunks=[{"text": "alpha"}])["ok"]
    assert srv.tool_set_probes([{"id": "p", "query": "alpha"}])["ok"]
    assert "warning" not in srv.tool_search("alpha")
    assert "warning" not in srv.tool_evaluate()

    feedback = project / ".noory" / "rag" / "feedback.json"
    feedback.write_bytes(content)
    for r in (srv.tool_search("alpha"), srv.tool_evaluate()):
        assert r["ok"] is True, r
        assert "feedback.json" in r["warning"]
    assert srv.tool_search("alpha")["chunks"][0]["rel_path"] == rel
    # A new vote must not replace the old ones the user may still repair.
    assert srv.tool_record_feedback("alpha", rel, "good")["ok"] is False
    assert feedback.read_bytes() == content


# ------------------------------------------------------- files that cannot be read


def test_unreadable_file_is_skipped_and_stays_in_the_index(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _configure(project)
    raw = project / ".noory" / "rag" / "raw"
    for name in ("a.md", "locked-new.md", "locked-old.md"):
        (raw / name).write_text(name, encoding="utf-8")
    manifest = project / ".noory" / "rag" / "manifest.json"
    manifest.write_text(
        json.dumps({"hashes": {".noory/rag/raw/locked-old.md": "h"}}), encoding="utf-8"
    )
    sources = srv._State.get().sources
    real_hash = sources.hash_file

    def hash_file(path: Path) -> str:
        if path.name.startswith("locked"):
            raise PermissionError(13, "Permission denied", str(path))
        return real_hash(path)

    monkeypatch.setattr(sources, "hash_file", hash_file)
    for r in (srv.tool_diff_files(), srv.tool_diff_files(source_path=".noory/rag/raw/")):
        assert r["added"] == [".noory/rag/raw/a.md"]
        assert (r["changed"], r["removed"]) == ([], [])
        assert "locked-new.md" in r["warning"] and "locked-old.md" in r["warning"]

    monkeypatch.setattr(sources, "hash_file", real_hash)
    assert "warning" not in srv.tool_diff_files()


# ------------------------------------------- file names, encodings, two sessions


def test_a_name_stored_in_several_code_points_is_found_by_its_usual_spelling(
    project: Path,
) -> None:
    _configure(project)
    _inject_fake_embedder()
    stored = unicodedata.normalize("NFD", ".noory/rag/raw/환불 정책 é.md")
    usual = unicodedata.normalize("NFC", stored)
    assert stored != usual
    (project / stored).write_text("x", encoding="utf-8")

    assert srv.tool_upsert_chunks(usual, [{"text": "x"}])["ok"]
    diff = srv.tool_diff_files()
    assert (diff["added"], diff["removed"]) == ([], [])

    (project / stored).unlink()
    assert len(srv.tool_diff_files()["removed"]) == 1
    srv.tool_delete_file(usual)
    assert srv.tool_diff_files()["removed"] == []
    assert srv.tool_stats()["files"] == 0


@pytest.mark.skipif(sys.platform != "linux", reason="other systems refuse such a name")
def test_a_name_that_is_not_utf8_is_skipped_with_a_warning(project: Path) -> None:
    _configure(project)
    raw = project / ".noory/rag/raw"
    (raw / "ok.md").write_text("x", encoding="utf-8")
    with open(os.fsencode(raw) + b"/\xb9\xae.md", "wb") as f:
        f.write(b"x")

    diff = srv.tool_diff_files()

    assert diff["added"] == [".noory/rag/raw/ok.md"]
    assert "not valid UTF-8" in diff["warning"]
    json.dumps(diff, ensure_ascii=False).encode("utf-8")  # the answer can be sent


def test_a_source_that_was_renamed_is_named_in_the_warning(project: Path) -> None:
    _configure(project)
    payload = _settings_payload()
    payload["sources"].append({"path": "docs/"})
    assert srv.tool_set_settings(payload)["ok"]

    assert "do not exist: docs/." in srv.tool_diff_files()["warning"]
    (project / "docs").mkdir()
    assert "warning" not in srv.tool_diff_files()


@pytest.mark.parametrize("encoding", ["utf-8-sig", "utf-16"])
def test_files_saved_by_a_windows_editor(project: Path, encoding: str) -> None:
    _configure(project)
    state = project / ".noory/rag"
    probes = {"probes": [{"id": "a", "query": "환불?"}]}
    settings = (state / "settings.json").read_text(encoding="utf-8")
    (state / "probes.json").write_text(json.dumps(probes), encoding=encoding)
    (state / "settings.json").write_text(settings, encoding=encoding)

    if encoding == "utf-8-sig":
        assert srv.tool_get_settings()["ok"]
        assert srv.tool_get_probes()["probes"][0]["query"] == "환불?"
    else:  # refused with the name of the file
        assert "probes.json" in srv.tool_get_probes()["error"]
        assert "settings.json" in srv.tool_search("x")["error"]


def test_a_second_session_is_told_so_before_anything_is_written(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import kuzu

    _configure(project)
    _inject_fake_embedder()
    (project / ".noory/rag/raw/a.md").write_text("x", encoding="utf-8")

    def locked(path: str) -> None:
        raise RuntimeError(f"IO exception: Could not set lock on file : {path}")

    monkeypatch.setattr(kuzu, "Database", locked)
    with pytest.raises(RuntimeError, match="another Claude Code or Codex session"):
        srv.tool_upsert_chunks(".noory/rag/raw/a.md", [{"text": "x"}])
    assert srv._State.get().vector.stats()["chunks"] == 0
    assert srv.tool_diff_files()["added"] == [".noory/rag/raw/a.md"]


def test_an_interrupted_upsert_leaves_no_text_behind_after_a_rename(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _configure(project)
    _inject_fake_embedder()
    file = project / ".noory/rag/raw/old.md"
    file.write_text("x", encoding="utf-8")
    container = srv._State.get()

    def killed(*_: Any) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(container.graph, "upsert_chunk", killed)
    with pytest.raises(KeyboardInterrupt):
        srv.tool_upsert_chunks(".noory/rag/raw/old.md", [{"text": "x"}])
    assert container.vector.stats()["files"] == 1
    file.rename(file.with_name("new.md"))

    diff = srv.tool_diff_files()
    assert (diff["added"], diff["removed"]) == (
        [".noory/rag/raw/new.md"],
        [".noory/rag/raw/old.md"],
    )
