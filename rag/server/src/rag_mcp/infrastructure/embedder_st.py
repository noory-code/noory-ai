"""sentence-transformers adapter implementing :class:`EmbedderPort`."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .paths import is_network_path

_MODEL_CACHE: dict[str, object] = {}


def _is_e5(model_name: str) -> bool:
    return "multilingual-e5" in model_name or "/e5-" in model_name


def _refuse_model_from_project(model_name: str, project_root: Path | None = None) -> None:
    """A model folder can carry Python code, and the library runs it when it loads the folder.

    The name comes from ``settings.json``, which a cloned repository can bring along, and the
    library looks for a folder of that name first, from the directory the server runs in. That
    is the project on Codex, and the plugin on Claude Code.
    """
    if is_network_path(model_name):
        raise ValueError(
            f"embedding.model {model_name!r} is a path on another computer. Use a Hugging Face "
            "model name, or an absolute path to a model on this one."
        )
    path = Path(model_name).expanduser()
    roots = [root.resolve() for root in (Path.cwd(), project_root) if root is not None]
    if path.exists() and (
        not path.is_absolute() or any(path.resolve().is_relative_to(root) for root in roots)
    ):
        raise ValueError(
            f"embedding.model {model_name!r} is a path inside this project. Use a Hugging Face "
            "model name, or an absolute path to a model outside the project."
        )


def _load_model(model_name: str, project_root: Path | None = None) -> object:
    cached = _MODEL_CACHE.get(model_name)
    if cached is not None:
        return cached
    _refuse_model_from_project(model_name, project_root)
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name, trust_remote_code=False)
    _MODEL_CACHE[model_name] = model
    return model


class SentenceTransformersEmbedder:
    """Local embedding model. Lazily loads on first encode call."""

    def __init__(self, model_name: str, project_root: Path | None = None):
        self.model_name = model_name
        self.project_root = project_root
        self._model: object | None = None
        self._dim: int | None = None

    def _ensure(self) -> object:
        if self._model is None:
            model = _load_model(self.model_name, self.project_root)
            self._model = model
            getter = (
                getattr(model, "get_embedding_dimension", None)
                or getattr(model, "get_sentence_embedding_dimension", None)
            )
            self._dim = int(getter() or 0) if getter else 0
        return self._model

    @property
    def dim(self) -> int:
        if self._dim is None:
            self._ensure()
        assert self._dim is not None
        return self._dim

    def _encode(self, payload: list[str]) -> np.ndarray:
        model = self._ensure()
        arr = model.encode(  # type: ignore[attr-defined]
            payload,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return np.asarray(arr, dtype=np.float32)

    def encode_passages(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim), dtype=np.float32)
        payload = [f"passage: {t}" for t in texts] if _is_e5(self.model_name) else texts
        return self._encode(payload)

    def encode_query(self, text: str) -> np.ndarray:
        payload = [f"query: {text}"] if _is_e5(self.model_name) else [text]
        vectors: np.ndarray = self._encode(payload)
        return np.asarray(vectors[0], dtype=np.float32)
