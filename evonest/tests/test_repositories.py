"""Tests for domain repositories."""

import threading
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import pytest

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
