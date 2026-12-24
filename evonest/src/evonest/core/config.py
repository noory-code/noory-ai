"""EvonestConfig — 3-tier configuration resolution.

Resolution order:
1. Engine defaults (this dataclass)
2. Project config (.noory/evonest/config.json)
3. Runtime overrides (MCP tool args / CLI flags)
"""

from __future__ import annotations

import copy
import json
import logging
import re
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any

from evonest.core.repositories import _atomic_write_text, _update_lock, _when_free

logger = logging.getLogger("evonest")

# Aliases, dated names, `opus[1m]`, and the names and ARNs of Bedrock and Vertex. The name becomes
# an argument on the agent's command line.
_MODEL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@\[\]-]*")


def _strip_jsonc_comments(text: str) -> str:
    """Remove // line comments from a JSON string (JSONC support).

    A // inside a string value, as in "http://localhost", is kept.
    """
    return re.sub(r'("(?:\\.|[^"\\\n])*")|//[^\n]*', lambda m: m.group(1) or "", text)


def _coerce(key: str, current: object, value: object) -> object:
    """Convert value to the type of the setting's current value.

    Raises ValueError when it does not fit: a setting stored with the wrong type
    fails later, far from the config file, or means the opposite ("false" is true).
    """
    if isinstance(current, bool):
        if isinstance(value, (bool, int)):
            return bool(value)
        if isinstance(value, str) and value.lower() in ("true", "1", "yes"):
            return True
        if isinstance(value, str) and value.lower() in ("false", "0", "no"):
            return False
    elif isinstance(current, (int, float)):
        if isinstance(value, (int, float, str)) and not isinstance(value, bool):
            try:
                number = float(value)
            except ValueError:
                number = float("nan")
            if isinstance(current, float) and number == number:
                return number
            if number.is_integer():
                return int(number)
    elif isinstance(current, str):
        if isinstance(value, str):
            return value
    elif isinstance(current, list):
        if isinstance(value, str):
            return [part.strip() for part in value.split(",") if part.strip()]
        if isinstance(value, list) and all(isinstance(v, str) for v in value):
            return value
    raise ValueError(f"Invalid value for {key}: {value!r}")


def _coerce_command(key: str, value: object) -> str | None:
    """A verify command: a string, or null or false to skip the step."""
    if value is None or value is False:
        return None
    if isinstance(value, str) and value.lower() in ("", "null", "none"):
        return None
    if isinstance(value, str):
        return value
    raise ValueError(f"Invalid value for {key}: {value!r}")


@dataclass
class LoggingConfig:
    """Logging configuration settings."""

    level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    format: str = "text"  # "text" | "json"
    output: str = "stderr"  # "stdout" | "stderr" | file path


@dataclass
class VerifyConfig:
    build: str | None = None
    test: str | None = None


@dataclass
class MaxTurnsConfig:
    observe: int = 25
    observe_deep: int = 100
    plan: int = 15
    execute: int = 25
    meta: int = 10
    scout: int = 15


@dataclass
class LevelConfig:
    """Per-level preset: model + observe depth + max turns."""

    model: str = "sonnet"
    observe_mode: str = "auto"
    max_turns: MaxTurnsConfig = field(default_factory=MaxTurnsConfig)


def _default_levels() -> dict[str, LevelConfig]:
    return {
        "quick": LevelConfig(
            model="haiku",
            observe_mode="quick",
            max_turns=MaxTurnsConfig(
                observe=15, observe_deep=40, plan=10, execute=20, meta=8, scout=10
            ),
        ),
        "standard": LevelConfig(
            model="sonnet",
            observe_mode="auto",
            max_turns=MaxTurnsConfig(
                observe=25, observe_deep=100, plan=15, execute=25, meta=10, scout=15
            ),
        ),
        "deep": LevelConfig(
            model="opus",
            observe_mode="deep",
            max_turns=MaxTurnsConfig(
                observe=50, observe_deep=150, plan=20, execute=35, meta=15, scout=20
            ),
        ),
    }


@dataclass
class EvonestConfig:
    """Evolution engine configuration with 3-tier resolution."""

    model: str = "sonnet"
    max_cycles_per_run: int = 5
    dry_run: bool = False
    meta_cycle_interval: int = 5
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    max_dynamic_personas: int = 5
    max_dynamic_adversarials: int = 3
    dynamic_mutation_ttl_cycles: int = 15
    adversarial_probability: float = 0.2
    # "commit" (default) = direct commit; "pr" = branch + pull request
    code_output: str = "commit"
    # Scout: external search-based mutation generation
    scout_enabled: bool = True
    scout_cycle_interval: int = 10
    scout_min_relevance_score: int = 6
    # Persona group filter: empty = all groups, ["biz"] = biz only, etc.
    active_groups: list[str] = field(default_factory=list)
    # Per-ID toggle map: {persona_id: true/false}. Missing ID = enabled.
    # Forced persona_id / adversarial_id overrides these maps.
    personas: dict[str, bool] = field(default_factory=dict)
    adversarials: dict[str, bool] = field(default_factory=dict)
    # Observe mode: quick (sampled) vs deep (comprehensive)
    observe_mode: str = "auto"  # "auto" | "quick" | "deep"
    deep_cycle_interval: int = 10
    observe_turns_quick_ratio: float = 0.10
    observe_turns_deep_ratio: float = 0.50
    # Defaults must match docs/configuration.md
    observe_turns_min_quick: int = 15
    observe_turns_min_deep: int = 30
    verify: VerifyConfig = field(default_factory=VerifyConfig)
    max_turns: MaxTurnsConfig = field(default_factory=MaxTurnsConfig)
    # Language for generated files (proposals, identity, advice). e.g. "korean", "english"
    language: str = "english"

    # Analysis depth level: "quick" | "standard" | "deep"
    # Applies model + observe_mode + max_turns preset from levels dict.
    active_level: str = "standard"
    # Per-level presets (model, observe_mode, max_turns)
    levels: dict[str, LevelConfig] = field(default_factory=_default_levels)

    # Internal: path to the config file for saving
    _config_path: Path | None = field(default=None, repr=False)
    # Internal: what the config file holds, and the values it resolved to. save() writes
    # the file's own settings plus what changed, never the resolved presets and defaults.
    _project_data: dict[str, Any] = field(default_factory=dict, repr=False)
    _loaded: dict[str, Any] = field(default_factory=dict, repr=False)
    # Internal: copies of the old level's preset that must leave the file, in dot notation
    _dropped: set[str] = field(default_factory=set, repr=False)
    # Internal: settings changed with set(), in dot notation
    _explicit: set[str] = field(default_factory=set, repr=False)

    @property
    def disabled_persona_ids(self) -> list[str]:
        """Return IDs explicitly set to false in the personas toggle map."""
        return [pid for pid, enabled in self.personas.items() if not enabled]

    @property
    def disabled_adversarial_ids(self) -> list[str]:
        """Return IDs explicitly set to false in the adversarials toggle map."""
        return [aid for aid, enabled in self.adversarials.items() if not enabled]

    @classmethod
    def load(cls, project: str | Path, **overrides: object) -> EvonestConfig:
        """Load config with 3-tier resolution."""
        from evonest.core.state import ProjectState

        state = ProjectState(project)
        config = cls()
        config._config_path = state.config_path

        # Tier 2: project config (JSONC supported — // comments are stripped)
        project_data: dict[str, Any] = {}
        if state.config_path.exists():
            project_data, _ = _read_project_file(state.config_path)
            config._project_data = copy.deepcopy(project_data)
            # Apply levels dict first so _apply_level uses customized presets
            if "levels" in project_data:
                config._apply_dict({"levels": project_data["levels"]})
            # Resolve active_level from project config (before applying preset)
            if project_data.get("active_level") is not None:
                config.active_level = str(project_data["active_level"])

        # Apply active_level preset as baseline (model, observe_mode, max_turns)
        config._apply_level(config.active_level)

        # Now apply full project config — explicit values override the preset
        if project_data:
            config._apply_dict(project_data)

        # Tier 3: runtime overrides (highest priority)
        if overrides:
            config._apply_dict(dict(overrides))

        config._validate()
        config._loaded = config.to_dict()
        return config

    def _validate(self) -> None:
        """Validate config field ranges. Raises ValueError on invalid values."""
        if not 0.0 <= self.adversarial_probability <= 1.0:
            raise ValueError(
                f"adversarial_probability must be between 0.0 and 1.0, "
                f"got {self.adversarial_probability}"
            )
        if self.code_output not in ("commit", "pr"):
            raise ValueError(f"code_output must be 'commit' or 'pr', got '{self.code_output}'")
        if self.observe_mode not in ("auto", "quick", "deep"):
            raise ValueError(
                f"observe_mode must be one of 'auto', 'quick', 'deep', got '{self.observe_mode}'"
            )
        if not _MODEL_NAME.fullmatch(self.model):
            raise ValueError(f"model must be a model name such as 'sonnet', got '{self.model}'")
        if self.max_cycles_per_run < 1:
            raise ValueError(f"max_cycles_per_run must be >= 1, got {self.max_cycles_per_run}")
        valid_levels = set(self.levels.keys()) | {"quick", "standard", "deep"}
        if self.active_level not in valid_levels:
            raise ValueError(
                f"active_level must be one of {sorted(valid_levels)}, got '{self.active_level}'"
            )

    def apply_run_options(self, level: str | None = None, observe_mode: str | None = None) -> None:
        """Apply what one run asked for. Raises ValueError on an unknown value."""
        if level is not None:
            if level not in self.levels:
                raise ValueError(f"level must be one of {sorted(self.levels)}, got '{level}'")
            self.active_level = level
            self._apply_level(level)
        if observe_mode is not None:
            self.observe_mode = observe_mode
        self._validate()

    def _apply_level(self, level: str) -> None:
        """Apply a level preset (quick/standard/deep) to model/observe_mode/max_turns.

        Only applies if the level exists in self.levels. Runtime overrides
        applied after this call will take priority.
        """
        if level not in self.levels:
            return
        preset = self.levels[level]
        self.model = preset.model
        self.observe_mode = preset.observe_mode
        self.max_turns = MaxTurnsConfig(
            observe=preset.max_turns.observe,
            observe_deep=preset.max_turns.observe_deep,
            plan=preset.max_turns.plan,
            execute=preset.max_turns.execute,
            meta=preset.max_turns.meta,
            scout=preset.max_turns.scout,
        )

    def _migrate_legacy_toggles(self, data: dict[str, object]) -> None:
        """Convert legacy disabled_personas/disabled_adversarials to toggle maps.

        Mutates *data* in place: removes legacy keys and injects new format
        if the new keys are not already present.
        """
        if "disabled_personas" in data and "personas" not in data:
            old = data.pop("disabled_personas")
            if isinstance(old, list):
                merged = dict(self.personas)
                for pid in old:
                    merged[pid] = False
                data["personas"] = merged
        else:
            data.pop("disabled_personas", None)

        if "disabled_adversarials" in data and "adversarials" not in data:
            old = data.pop("disabled_adversarials")
            if isinstance(old, list):
                merged = dict(self.adversarials)
                for aid in old:
                    merged[aid] = False
                data["adversarials"] = merged
        else:
            data.pop("disabled_adversarials", None)

    def _apply_dict(self, data: dict[str, object]) -> None:
        """Apply a dictionary of settings to this config."""
        data = dict(data)  # shallow copy to avoid mutating caller's dict
        self._migrate_legacy_toggles(data)

        for key, value in data.items():
            # null means "not set" (verify commands are null inside their own section)
            if key not in _FIELD_NAMES or value is None:
                continue
            if key in _SECTIONS:
                if not isinstance(value, dict):
                    raise ValueError(f"Invalid value for {key}: {value!r}")
                for name, item in value.items():
                    self._assign(key, name, item, ignore_unknown=True)
            elif key == "levels":
                if not isinstance(value, dict):
                    raise ValueError(f"Invalid value for {key}: {value!r}")
                for name, item in value.items():
                    if isinstance(item, dict):
                        self._apply_level_data(name, item)
            else:
                setattr(self, key, _coerce(key, getattr(self, key), value))

    def _assign(
        self, section: str, name: str, value: object, *, ignore_unknown: bool = False
    ) -> None:
        """Set one entry of a nested section, e.g. ("verify", "build")."""
        key = f"{section}.{name}"
        target = getattr(self, section)
        if section in _TOGGLE_MAPS:
            # In the file, null is no setting, and a "//" or "_comment" entry is a note
            if not (ignore_unknown and (value is None or name.startswith(("_", "//")))):
                target[name] = _coerce(key, True, value)
        elif name not in {f.name for f in fields(target)}:
            if not ignore_unknown:
                raise ValueError(f"Unknown config key: {key}")
        elif section == "verify":
            setattr(target, name, _coerce_command(key, value))
        elif not (value is None and ignore_unknown):
            setattr(target, name, _coerce(key, getattr(target, name), value))

    def _apply_level_data(self, level: str, data: dict[str, object]) -> None:
        """Merge one entry of the levels section into the presets."""
        preset = copy.deepcopy(self.levels.get(level, LevelConfig()))
        for name in ("model", "observe_mode"):
            if data.get(name) is not None:
                value = _coerce(f"levels.{level}.{name}", getattr(preset, name), data[name])
                setattr(preset, name, value)
        turns = data.get("max_turns")
        if isinstance(turns, dict):
            for f in fields(preset.max_turns):
                if turns.get(f.name) is not None:
                    key = f"levels.{level}.max_turns.{f.name}"
                    current = getattr(preset.max_turns, f.name)
                    setattr(preset.max_turns, f.name, _coerce(key, current, turns[f.name]))
        self.levels[level] = preset

    def set(self, key: str, value: object) -> None:
        """Set a single config value. Supports dot notation for nested keys.

        A dict for a section (verify, max_turns, personas, …) changes the entries it
        names and leaves the others.

        Raises ValueError if the key does not exist or the value is not valid for it.
        """
        section, _, name = key.partition(".")
        if section in _SECTIONS and (name or isinstance(value, dict)):
            entries = {name: value} if name else dict(value)  # type: ignore[call-overload]
            for entry, item in entries.items():
                self._assign(section, entry, item)
                self._explicit.add(f"{section}.{entry}")
        elif key == "levels":
            self._apply_dict({key: value})
        elif key == "active_level":
            self._switch_level(str(value))
            self._explicit.add(key)
        elif key in _FIELD_NAMES:
            setattr(self, key, _coerce(key, getattr(self, key), value))
            self._explicit.add(key)
        else:
            raise ValueError(f"Unknown config key: {key}")
        self._validate()

    def _switch_level(self, level: str) -> None:
        """Change active_level and the settings that came from the old level's preset.

        A top-level value equal to the old preset is a copy of it, written by the init
        template or an earlier save. It would keep overriding the new level, so it goes.
        """
        if level not in self.levels:
            raise ValueError(f"active_level must be one of {sorted(self.levels)}, got '{level}'")
        old, new = self.levels.get(self.active_level, LevelConfig()), self.levels[level]
        self.active_level = level
        for name in ("model", "observe_mode"):
            if getattr(self, name) == getattr(old, name) and name not in self._explicit:
                setattr(self, name, getattr(new, name))
                self._loaded[name] = getattr(new, name)
                self._dropped.add(name)
        loaded_turns = self._loaded.setdefault("max_turns", {})
        for f in fields(self.max_turns):
            same = getattr(self.max_turns, f.name) == getattr(old.max_turns, f.name)
            if same and f"max_turns.{f.name}" not in self._explicit:
                turns = getattr(new.max_turns, f.name)
                setattr(self.max_turns, f.name, turns)
                loaded_turns[f.name] = turns
                self._dropped.add(f"max_turns.{f.name}")

    def save(self) -> None:
        """Write the project's settings back to .noory/evonest/config.json.

        The changes go into the file as it is now, not as it was when it was loaded:
        another process may have changed a different setting since.
        """
        if self._config_path is None:
            raise RuntimeError("Config path not set — load from a project first")
        self._config_path.parent.mkdir(parents=True, exist_ok=True)
        with _update_lock(self._config_path.parent):
            self._save(self._config_path)

    def _save(self, path: Path) -> None:
        data, raw = copy.deepcopy(self._project_data), ""
        if path.exists():
            data, raw = _read_project_file(path)
        for key in self._dropped - self._explicit:
            section, _, name = key.rpartition(".")
            holder = data.get(section) if section else data
            if isinstance(holder, dict):
                holder.pop(name, None)
                if section and not holder:
                    del data[section]
        current = self.to_dict()
        _merge_changes(data, self._loaded, current)
        for key in self._explicit:
            section, _, name = key.partition(".")
            if name:
                if not isinstance(data.get(section), dict):
                    data[section] = {}
                data[section][name] = current[section][name]
            else:
                data[section] = current[section]
        if _strip_jsonc_comments(raw) != raw:
            backup_path = path.with_suffix(".json.bak")
            _atomic_write_text(backup_path, raw)
            logger.warning("Comments are not written back; the old file is %s", backup_path)
        content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        _atomic_write_text(path, content, encoding="utf-8")
        self._project_data = data
        self._loaded = current
        self._dropped = set()

    def to_dict(self) -> dict[str, Any]:
        """Convert to a plain dict (excluding internal fields)."""
        return {k: v for k, v in asdict(self).items() if not k.startswith("_")}

    def to_json(self) -> str:
        """Return pretty-printed JSON string."""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)


_TOGGLE_MAPS = ("personas", "adversarials")
_SECTIONS = ("logging", "verify", "max_turns", *_TOGGLE_MAPS)
_FIELD_NAMES = {f.name for f in fields(EvonestConfig) if not f.name.startswith("_")}


def _read_project_file(path: Path) -> tuple[dict[str, Any], str]:
    """Return the settings in config.json and its text."""
    raw = _when_free(lambda: path.read_text(encoding="utf-8-sig"))
    try:
        data = json.loads(_strip_jsonc_comments(raw))
    except ValueError as e:
        raise ValueError(f"{path} is not valid JSON: {e}") from e
    if not isinstance(data, dict):
        raise ValueError(f"{path} must hold a JSON object")
    EvonestConfig()._migrate_legacy_toggles(data)
    return data, raw


def _merge_changes(data: dict[str, Any], before: dict[str, Any], after: dict[str, Any]) -> None:
    """Copy into data the values that differ between before and after."""
    for key, value in after.items():
        old = before.get(key)
        if value == old:
            continue
        if isinstance(value, dict) and isinstance(old, dict):
            if not isinstance(data.get(key), dict):
                data[key] = {}
            _merge_changes(data[key], old, value)
        else:
            data[key] = value
