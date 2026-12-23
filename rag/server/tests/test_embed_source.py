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
