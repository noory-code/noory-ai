"""Where the embedding model may come from. Loads no model."""

from __future__ import annotations

from pathlib import Path

import pytest

from rag_mcp.infrastructure.embedder_st import _refuse_model_from_project


@pytest.mark.parametrize("name", ["./model", "model", "intfloat/multilingual-e5-small"])
def test_a_folder_of_the_project_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    (tmp_path / name).mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match="inside this project"):
        _refuse_model_from_project(name)
    with pytest.raises(ValueError, match="inside this project"):
        _refuse_model_from_project(str(tmp_path / name))


def test_model_names_and_folders_elsewhere_are_accepted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    (tmp_path / "models").mkdir()
    monkeypatch.chdir(project)
    _refuse_model_from_project("intfloat/multilingual-e5-small")
    _refuse_model_from_project(str(tmp_path / "models"))


def test_a_model_in_the_project_is_refused_wherever_the_server_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, plugin = tmp_path / "project", tmp_path / "plugin"
    (project / "model").mkdir(parents=True)
    plugin.mkdir()
    monkeypatch.chdir(plugin)
    with pytest.raises(ValueError, match="inside this project"):
        _refuse_model_from_project(str(project / "model"), project)
    _refuse_model_from_project(str(tmp_path), project)


@pytest.mark.parametrize("name", ["//host/share/model", "\\\\host\\share\\model"])
def test_a_model_on_another_computer_is_refused(
    monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    monkeypatch.setattr(Path, "exists", lambda path: pytest.fail("looked at the path"))
    with pytest.raises(ValueError, match="another computer"):
        _refuse_model_from_project(name)
