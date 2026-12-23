"""Tests for domain repositories."""

import os
import subprocess
import sys
import threading
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import pytest

from evonest.core import repositories
from evonest.core.config import EvonestConfig
from evonest.core.paths import EvonestPaths
from evonest.core.repositories import (
    AdviceRepository,
    BacklogRepository,
    DecisionRepository,
    EnvironmentRepository,
    HistoryRepository,
    IdentityRepository,
    MutationsRepository,
    PendingRepository,
    ProgressRepository,
    ProposalRepository,
    ScoutRepository,
    StimulusRepository,
    _slugify,
)
from evonest.core.state import ProjectState


@pytest.fixture
def paths(tmp_path: Path) -> EvonestPaths:
    project = tmp_path / "proj"
    project.mkdir()
    root = project / ".noory" / "evonest"
    root.mkdir(parents=True)
    return EvonestPaths(project, root)


# ---------------------------------------------------------------------------
# IdentityRepository
# ---------------------------------------------------------------------------


def test_identity_read_missing(paths: EvonestPaths) -> None:
    repo = IdentityRepository(paths)
    assert repo.read() == ""


def test_identity_write_read(paths: EvonestPaths) -> None:
    repo = IdentityRepository(paths)
    repo.write("hello identity")
    assert repo.read() == "hello identity"


def test_identity_write_creates_parent(paths: EvonestPaths) -> None:
    repo = IdentityRepository(paths)
    repo.write("content")
    assert paths.identity_path.exists()


# ---------------------------------------------------------------------------
# ProgressRepository
# ---------------------------------------------------------------------------


def test_progress_read_missing(paths: EvonestPaths) -> None:
    repo = ProgressRepository(paths)
    assert repo.read() == {}


def test_progress_write_read(paths: EvonestPaths) -> None:
    repo = ProgressRepository(paths)
    repo.write({"total_cycles": 5})
    assert repo.read() == {"total_cycles": 5}


def test_progress_read_corrupt(paths: EvonestPaths) -> None:
    paths.progress_path.write_text("not json", encoding="utf-8")
    repo = ProgressRepository(paths)
    assert repo.read() == {}


# ---------------------------------------------------------------------------
# BacklogRepository
# ---------------------------------------------------------------------------


def test_backlog_read_missing(paths: EvonestPaths) -> None:
    repo = BacklogRepository(paths)
    result = repo.read()
    assert result == {"version": 2, "items": []}


def test_backlog_write_read(paths: EvonestPaths) -> None:
    repo = BacklogRepository(paths)
    data = {"version": 2, "items": [{"id": "1", "title": "test"}]}
    repo.write(data)
    assert repo.read() == data


# ---------------------------------------------------------------------------
# MutationsRepository
# ---------------------------------------------------------------------------


def test_mutations_personas_missing(paths: EvonestPaths) -> None:
    repo = MutationsRepository(paths)
    assert repo.read_personas() == []


def test_mutations_personas_write_read(paths: EvonestPaths) -> None:
    repo = MutationsRepository(paths)
    repo.write_personas([{"id": "p1"}])
    assert repo.read_personas() == [{"id": "p1"}]


def test_mutations_adversarials_missing(paths: EvonestPaths) -> None:
    repo = MutationsRepository(paths)
    assert repo.read_adversarials() == []


def test_mutations_adversarials_write_read(paths: EvonestPaths) -> None:
    repo = MutationsRepository(paths)
    repo.write_adversarials([{"id": "a1"}])
    assert repo.read_adversarials() == [{"id": "a1"}]


# ---------------------------------------------------------------------------
# AdviceRepository
# ---------------------------------------------------------------------------


def test_advice_read_missing(paths: EvonestPaths) -> None:
    assert AdviceRepository(paths).read() == {}


def test_advice_write_read(paths: EvonestPaths) -> None:
    repo = AdviceRepository(paths)
    repo.write({"key": "value"})
    assert repo.read() == {"key": "value"}


# ---------------------------------------------------------------------------
# EnvironmentRepository
# ---------------------------------------------------------------------------


def test_environment_read_missing(paths: EvonestPaths) -> None:
    assert EnvironmentRepository(paths).read() == {}


def test_environment_write_read(paths: EvonestPaths) -> None:
    repo = EnvironmentRepository(paths)
    repo.write({"lang": "python"})
    assert repo.read() == {"lang": "python"}


# ---------------------------------------------------------------------------
# ScoutRepository
# ---------------------------------------------------------------------------


def test_scout_read_missing(paths: EvonestPaths) -> None:
    assert ScoutRepository(paths).read() == {}


def test_scout_write_read(paths: EvonestPaths) -> None:
    repo = ScoutRepository(paths)
    repo.write({"results": []})
    assert repo.read() == {"results": []}


# ---------------------------------------------------------------------------
# PendingRepository
# ---------------------------------------------------------------------------


def test_pending_read_missing(paths: EvonestPaths) -> None:
    assert PendingRepository(paths).read() == {}


def test_pending_write_read(paths: EvonestPaths) -> None:
    repo = PendingRepository(paths)
    repo.write({"paused": True})
    assert repo.read() == {"paused": True}


def test_pending_clear(paths: EvonestPaths) -> None:
    repo = PendingRepository(paths)
    repo.write({"paused": True})
    repo.clear()
    assert not paths.pending_path.exists()


def test_pending_clear_noop(paths: EvonestPaths) -> None:
    repo = PendingRepository(paths)
    repo.clear()  # no error if file doesn't exist


# ---------------------------------------------------------------------------
# ProposalRepository
# ---------------------------------------------------------------------------


@pytest.fixture
def proposal_repo(paths: EvonestPaths) -> ProposalRepository:
    progress = ProgressRepository(paths)
    progress.write({"total_cycles": 3})
    return ProposalRepository(paths, progress)


def test_proposal_list_empty(paths: EvonestPaths, proposal_repo: ProposalRepository) -> None:
    assert proposal_repo.list() == []


def test_proposal_add_creates_file(paths: EvonestPaths, proposal_repo: ProposalRepository) -> None:
    path_str = proposal_repo.add("# Proposal content")
    path = Path(path_str)
    assert path.exists()
    assert path.read_text(encoding="utf-8") == "# Proposal content"


def test_proposal_add_filename_pattern(
    paths: EvonestPaths, proposal_repo: ProposalRepository
) -> None:
    # No title: falls back to proposal-{HHMMSS}.md
    path_str = proposal_repo.add("content")
    name = Path(path_str).name
    assert name.startswith("proposal-")
    assert name.endswith(".md")


def test_proposal_add_filename_with_title_and_persona(
    paths: EvonestPaths, proposal_repo: ProposalRepository
) -> None:
    # With title + persona: {persona}-{title-slug}-{HHMMSS}.md
    path_str = proposal_repo.add(
        "content", title="Shell Injection Risk", persona_id="security-auditor"
    )
    name = Path(path_str).name
    assert name.startswith("security-auditor-shell-injection-risk-")
    assert name.endswith(".md")


def test_proposal_add_filename_with_title_only(
    paths: EvonestPaths, proposal_repo: ProposalRepository
) -> None:
    path_str = proposal_repo.add("content", title="My Improvement")
    name = Path(path_str).name
    assert name.startswith("my-improvement-")
    assert name.endswith(".md")


def test_proposal_list_returns_sorted(
    paths: EvonestPaths, proposal_repo: ProposalRepository
) -> None:
    proposal_repo.add("first")
    proposal_repo.add("second")
    proposal_repo.add("third")
    files = proposal_repo.list()
    assert len(files) == 3
    assert files == sorted(files)


def test_proposal_mark_done(paths: EvonestPaths, proposal_repo: ProposalRepository) -> None:
    path_str = proposal_repo.add("content")
    filename = Path(path_str).name
    dest = proposal_repo.mark_done(filename)
    assert dest.exists()
    assert not Path(path_str).exists()
    assert dest.parent == paths.proposals_done_dir


def test_proposal_mark_done_not_found(
    paths: EvonestPaths, proposal_repo: ProposalRepository
) -> None:
    with pytest.raises(FileNotFoundError):
        proposal_repo.mark_done("nonexistent.md")


def test_proposal_add_path_traversal_blocked(
    paths: EvonestPaths, proposal_repo: ProposalRepository
) -> None:
    """Verify that a safe filename is generated when a path traversal attack is attempted."""
    # Title containing a path traversal attempt
    path_str = proposal_repo.add("content", title="../../../etc/passwd")
    path = Path(path_str)
    # Verify the file was created inside the proposals directory
    assert path.exists()
    assert path.is_relative_to(paths.proposals_dir)
    # Verify the filename contains no path separators
    assert ".." not in path.name
    assert "/" not in path.name
    assert "\\" not in path.name


# ---------------------------------------------------------------------------
# StimulusRepository
# ---------------------------------------------------------------------------


def test_stimulus_add(paths: EvonestPaths) -> None:
    repo = StimulusRepository(paths)
    path_str = repo.add("stimulus content")
    path = Path(path_str)
    assert path.exists()
    assert path.read_text(encoding="utf-8") == "stimulus content"


def test_stimulus_consume_empty(paths: EvonestPaths) -> None:
    repo = StimulusRepository(paths)
    assert repo.consume() == []


def test_stimulus_consume_moves_files(paths: EvonestPaths) -> None:
    repo = StimulusRepository(paths)
    repo.add("first")
    repo.add("second")
    results = repo.consume()
    assert len(results) == 2
    assert set(results) == {"first", "second"}
    # Files moved to .processed
    processed = list(paths.processed_stimuli_dir.glob("*.md"))
    assert len(processed) == 2
    # No files remaining in stimuli_dir
    remaining = list(paths.stimuli_dir.glob("*.md"))
    assert remaining == []


# ---------------------------------------------------------------------------
# DecisionRepository
# ---------------------------------------------------------------------------


def test_decision_add(paths: EvonestPaths) -> None:
    repo = DecisionRepository(paths)
    path_str = repo.add("decision content")
    path = Path(path_str)
    assert path.exists()


def test_decision_consume_empty(paths: EvonestPaths) -> None:
    repo = DecisionRepository(paths)
    assert repo.consume() == []


def test_decision_consume_archives_files(paths: EvonestPaths) -> None:
    repo = DecisionRepository(paths)
    repo.add("decide A")
    repo.add("decide B")
    results = repo.consume()
    assert len(results) == 2
    assert set(results) == {"decide A", "decide B"}
    # Gone from the inbox, but kept: the cycle that took them may fail before using them
    assert list(paths.decisions_dir.glob("*.md")) == []
    kept = [f.read_text(encoding="utf-8") for f in paths.processed_decisions_dir.glob("*.md")]
    assert sorted(kept) == ["decide A", "decide B"]


# ---------------------------------------------------------------------------
# HistoryRepository
# ---------------------------------------------------------------------------


def test_history_list_empty(paths: EvonestPaths) -> None:
    repo = HistoryRepository(paths)
    assert repo.list_files() == []


def test_history_save_cycle(paths: EvonestPaths) -> None:
    repo = HistoryRepository(paths)
    saved = repo.save_cycle(1, {"result": "ok"})
    assert saved.exists()
    assert saved.name == "cycle-0001.json"


def test_history_list_sorted(paths: EvonestPaths) -> None:
    repo = HistoryRepository(paths)
    repo.save_cycle(3, {})
    repo.save_cycle(1, {})
    repo.save_cycle(2, {})
    files = repo.list_files()
    names = [f.name for f in files]
    assert names == ["cycle-0001.json", "cycle-0002.json", "cycle-0003.json"]


# ---------------------------------------------------------------------------
# Data loss on unreadable or concurrently written files
# ---------------------------------------------------------------------------


def test_corrupt_progress_is_restored_from_backup(paths: EvonestPaths) -> None:
    """A half-written progress.json must not restart the counters at zero."""
    repo = ProgressRepository(paths)
    repo.write({"total_cycles": 29})
    repo.write({"total_cycles": 30})
    paths.progress_path.write_text('{"total_cyc', encoding="utf-8")

    assert repo.read() == {"total_cycles": 29}


def test_write_over_corrupt_json_keeps_the_old_content(paths: EvonestPaths) -> None:
    progress = ProgressRepository(paths)
    progress.write({"total_cycles": 29})
    progress.write({"total_cycles": 30})
    paths.progress_path.write_text('{"total_cyc', encoding="utf-8")
    progress.write({"total_cycles": 31})
    backup = paths.root / "progress.json.bak"
    assert '"total_cycles": 29' in backup.read_text(encoding="utf-8")

    backlog = BacklogRepository(paths)
    paths.backlog_path.write_text('{"items": [{"title": "mine"', encoding="utf-8")
    backlog.write({"items": []})
    kept = list(paths.root.glob("backlog.json.corrupt-*"))
    assert len(kept) == 1
    assert "mine" in kept[0].read_text(encoding="utf-8")


def test_read_json_that_is_not_utf8(paths: EvonestPaths) -> None:
    paths.backlog_path.write_bytes('{"items": ["한글"]}'.encode("cp949"))
    assert BacklogRepository(paths).read() == {}


def test_concurrent_writes_do_not_share_a_temp_file(paths: EvonestPaths) -> None:
    repo = ScoutRepository(paths)
    errors: list[Exception] = []

    def write(n: int) -> None:
        for _ in range(100):
            try:
                repo.write({"findings": ["x" * n * 1000]})
            except Exception as e:
                errors.append(e)

    threads = [threading.Thread(target=write, args=(n,)) for n in (1, 2, 3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Windows may refuse a replace while another thread holds the file open
    assert [e for e in errors if not isinstance(e, PermissionError)] == []
    assert repo.read()["findings"]
    assert list(paths.root.glob("*.tmp")) + list(paths.root.glob(".*.tmp")) == []


def test_history_never_overwrites_an_old_cycle(paths: EvonestPaths) -> None:
    repo = HistoryRepository(paths)
    for i in range(1, 4):
        repo.save_cycle(i, {"run": "old"})

    saved = [repo.save_cycle(i, {"run": "new"}).name for i in (1, 2)]

    assert saved == ["cycle-0004.json", "cycle-0005.json"]
    assert len(repo.list_files()) == 5
    assert "old" in (paths.history_dir / "cycle-0001.json").read_text(encoding="utf-8")


def test_stimulus_in_another_encoding_does_not_block_consumption(
    paths: EvonestPaths, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A stimulus saved by a Korean Windows editor used to stop every later cycle."""
    monkeypatch.setattr("locale.getpreferredencoding", lambda *_: "cp949")
    paths.stimuli_dir.mkdir()
    (paths.stimuli_dir / "a.md").write_text("first", encoding="utf-8")
    (paths.stimuli_dir / "b.md").write_bytes("한글".encode("cp949"))

    assert StimulusRepository(paths).consume() == ["first", "한글"]


def test_archived_files_with_the_same_name_are_all_kept(
    paths: EvonestPaths, proposal_repo: ProposalRepository
) -> None:
    paths.stimuli_dir.mkdir()
    paths.proposals_dir.mkdir()
    for text in ("one", "two"):
        (paths.stimuli_dir / "note.md").write_text(text, encoding="utf-8")
        StimulusRepository(paths).consume()
        (paths.proposals_dir / "fix-101010.md").write_text(text, encoding="utf-8")
        proposal_repo.mark_done("fix-101010.md")

    for directory in (paths.processed_stimuli_dir, paths.proposals_done_dir):
        texts = sorted(f.read_text(encoding="utf-8") for f in directory.glob("*.md"))
        assert texts == ["one", "two"]


def test_proposal_filename_keeps_a_korean_title(
    paths: EvonestPaths, proposal_repo: ProposalRepository
) -> None:
    name = Path(proposal_repo.add("x", title="파서 테스트 추가", persona_id="architect")).name
    assert name.startswith("architect-파서-테스트-추가-")

    long_name = Path(proposal_repo.add("x", title="가" * 300, persona_id="architect")).name
    assert len(long_name.encode("utf-8")) < 200


def test_two_files_of_the_same_moment_are_both_kept(tmp_project: Path) -> None:
    """The Windows clock can stand still between two calls."""
    state = ProjectState(tmp_project)
    with patch("evonest.core.repositories.datetime") as clock:
        clock.now.return_value = datetime(2026, 1, 1, tzinfo=UTC)
        for add in (state.add_decision, state.add_stimulus):
            assert add("first") != add("second")
    assert sorted(state.consume_decisions()) == ["first", "second"]
    assert sorted(state.consume_stimuli()) == ["first", "second"]


@pytest.mark.parametrize(
    ("title", "slug"),
    [
        ("सुरक्षा समीक्षा", "सुरक्षा-समीक्षा"),
        ("แก้ไขข้อผิดพลาด", "แก้ไขข้อผิดพลาด"),
        ("Re\u0301sume\u0301 parser", "résumé-parser"),
        ("Shell injection in verify.build", "shell-injection-in-verify-build"),
    ],
)
def test_slug_keeps_the_vowel_signs_of_a_word(title: str, slug: str) -> None:
    assert _slugify(title) == slug


def test_stimulus_written_by_windows_powershell(paths: EvonestPaths) -> None:
    """PowerShell 5 writes UTF-16, which arrived in the prompt as "F\\0o\\0c\\0u\\0s"."""
    paths.stimuli_dir.mkdir()
    (paths.stimuli_dir / "a.md").write_bytes("Focus on the café menu\r\n".encode("utf-16"))

    assert StimulusRepository(paths).consume() == ["Focus on the café menu\n"]


@pytest.mark.parametrize("repository", [StimulusRepository, DecisionRepository])
def test_a_file_that_cannot_be_taken_does_not_lose_the_others(
    paths: EvonestPaths, repository: type[StimulusRepository | DecisionRepository]
) -> None:
    repo = repository(paths)
    first, second, third = (Path(repo.add(text)) for text in ("one", "two", "three"))
    second.unlink()
    second.mkdir()  # reading it raises OSError, as for a file locked by an editor on Windows

    assert repo.consume() == ["one", "three"]
    assert repo.consume() == []
    second.rmdir()
    second.write_text("two", encoding="utf-8")
    assert repo.consume() == ["two"]


def test_files_in_use_on_windows_are_tried_again(
    paths: EvonestPaths, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows denies os.replace while a reader has the file open, and open() during it."""
    repo = ProgressRepository(paths)
    repo.write({"total_cycles": 1})
    denied = {"replace": 2, "read": 2}
    real_replace, real_read = os.replace, Path.read_text

    def replace(*args: str) -> None:
        if denied["replace"]:
            denied["replace"] -= 1
            raise PermissionError(13, "Access is denied")
        real_replace(*args)

    def read_text(path: Path, *args: object, **kwargs: object) -> str:
        if denied["read"]:
            denied["read"] -= 1
            raise PermissionError(13, "Permission denied")
        return real_read(path, *args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(os, "replace", replace)
    monkeypatch.setattr(Path, "read_text", read_text)

    assert repo.read() == {"total_cycles": 1}
    repo.write({"total_cycles": 2})

    assert repo.read() == {"total_cycles": 2}
    assert denied == {"replace": 0, "read": 0}


def test_history_order_after_cycle_9999(paths: EvonestPaths) -> None:
    repo = HistoryRepository(paths)
    for cycle in (9998, 9999, 10000):
        repo.save_cycle(cycle, {"cycle": cycle})

    assert repo.list_files()[-1].name == "cycle-10000.json"


_WRITER = """
import sys
from evonest.core.backlog import manage_backlog
from evonest.core.config import EvonestConfig

project, name = sys.argv[1:]
for i in range(20):
    manage_backlog(project, "add", {"title": f"{name}-{i}"})
    config = EvonestConfig.load(project)
    config.set(f"personas.{name}-{i}", False)
    config.save()
"""


def test_two_processes_do_not_undo_each_others_changes(tmp_project: Path) -> None:
    """Both read the file, both wrote it back: the change of the first one was gone."""
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    writers = [
        subprocess.Popen([sys.executable, "-c", _WRITER, str(tmp_project), name], env=env)
        for name in ("a", "b")
    ]
    assert [w.wait(timeout=60) for w in writers] == [0, 0]

    state = ProjectState(tmp_project)
    assert len(state.read_backlog()["items"]) == 40
    assert len(EvonestConfig.load(tmp_project).disabled_persona_ids) == 40


def test_update_without_a_lock_still_happens(
    paths: EvonestPaths, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """A lock another process never gives back delays an update, it does not stop it."""
    monkeypatch.setattr(repositories, "_UPDATE_LOCK_TIMEOUT", 0.05)
    done = []
    with repositories._update_lock(paths.root):
        thread = threading.Thread(target=lambda: _locked_append(paths.root, done))
        thread.start()
        thread.join(timeout=10)
    assert done == ["done"]
    assert "without the lock" in caplog.text


def _locked_append(root: Path, done: list[str]) -> None:
    with repositories._update_lock(root):
        done.append("done")
