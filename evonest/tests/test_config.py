"""Tests for core/config.py — EvonestConfig."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from evonest.core.config import EvonestConfig


def test_defaults() -> None:
    config = EvonestConfig()
    assert config.model == "sonnet"
    assert config.max_cycles_per_run == 5
    assert config.dry_run is False
    assert config.adversarial_probability == 0.2
    assert config.verify.build is None
    assert config.max_turns.observe == 25


def test_load_from_project(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    assert config.model == "sonnet"
    assert config._config_path == tmp_project / ".noory" / "evonest" / "config.json"


def test_load_with_overrides(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project, model="opus", dry_run=True)
    assert config.model == "opus"
    assert config.dry_run is True


def test_load_project_config(tmp_project: Path) -> None:
    cfg_path = tmp_project / ".noory" / "evonest" / "config.json"
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    data["model"] = "haiku"
    data["verify"] = {"build": "make build", "test": "make test"}
    cfg_path.write_text(json.dumps(data), encoding="utf-8")

    config = EvonestConfig.load(tmp_project)
    assert config.model == "haiku"
    assert config.verify.build == "make build"
    assert config.verify.test == "make test"


def test_override_beats_project_config(tmp_project: Path) -> None:
    cfg_path = tmp_project / ".noory" / "evonest" / "config.json"
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    data["model"] = "haiku"
    cfg_path.write_text(json.dumps(data), encoding="utf-8")

    config = EvonestConfig.load(tmp_project, model="opus")
    assert config.model == "opus"


def test_set_simple(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    config.set("model", "opus")
    assert config.model == "opus"


def test_set_coerce_types(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    config.set("max_cycles_per_run", "10")
    assert config.max_cycles_per_run == 10

    config.set("dry_run", "true")
    assert config.dry_run is True

    config.set("adversarial_probability", "0.5")
    assert config.adversarial_probability == 0.5


def test_set_dotted(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    config.set("verify.build", "npm run build")
    assert config.verify.build == "npm run build"

    config.set("max_turns.observe", "30")
    assert config.max_turns.observe == 30


def test_save_and_reload(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    config.set("model", "opus")
    config.set("verify.test", "pytest")
    config.save()

    reloaded = EvonestConfig.load(tmp_project)
    assert reloaded.model == "opus"
    assert reloaded.verify.test == "pytest"


def test_to_dict(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    d = config.to_dict()
    assert "_config_path" not in d
    assert "model" in d
    assert "verify" in d
    assert isinstance(d["verify"], dict)


def test_to_json(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    j = config.to_json()
    data = json.loads(j)
    assert data["model"] == "sonnet"


# ── observe_mode / deep_cycle_interval round-trip ────────


def test_observe_mode_defaults() -> None:
    config = EvonestConfig()
    assert config.observe_mode == "auto"
    assert config.deep_cycle_interval == 10
    assert config.observe_turns_quick_ratio == 0.10
    assert config.observe_turns_deep_ratio == 0.50
    assert config.observe_turns_min_quick == 15
    assert config.observe_turns_min_deep == 30
    assert config.max_turns.observe_deep == 100


def test_observe_mode_roundtrip(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    config.set("observe_mode", "deep")
    config.set("deep_cycle_interval", "20")
    config.set("observe_turns_quick_ratio", "0.2")
    config.set("max_turns.observe_deep", "150")
    config.save()

    reloaded = EvonestConfig.load(tmp_project)
    assert reloaded.observe_mode == "deep"
    assert reloaded.deep_cycle_interval == 20
    assert reloaded.observe_turns_quick_ratio == 0.2
    assert reloaded.max_turns.observe_deep == 150


def test_observe_mode_in_to_dict(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    d = config.to_dict()
    assert "observe_mode" in d
    assert "deep_cycle_interval" in d
    assert "observe_turns_quick_ratio" in d
    assert "max_turns" in d
    assert "observe_deep" in d["max_turns"]


def test_validate_adversarial_probability_range() -> None:
    config = EvonestConfig()
    config.adversarial_probability = 1.5
    with pytest.raises(ValueError, match="adversarial_probability"):
        config._validate()

    config.adversarial_probability = -0.1
    with pytest.raises(ValueError, match="adversarial_probability"):
        config._validate()

    config.adversarial_probability = 0.0
    config._validate()  # boundary: OK

    config.adversarial_probability = 1.0
    config._validate()  # boundary: OK


def test_validate_max_cycles_per_run() -> None:
    config = EvonestConfig()
    config.max_cycles_per_run = 0
    with pytest.raises(ValueError, match="max_cycles_per_run"):
        config._validate()

    config.max_cycles_per_run = 1
    config._validate()  # OK


def test_validate_active_level_invalid() -> None:
    config = EvonestConfig()
    config.active_level = "ultra"
    with pytest.raises(ValueError, match="active_level"):
        config._validate()


def test_validate_active_level_custom(tmp_project: Path) -> None:
    """A custom level defined in levels dict should be valid."""
    cfg_path = tmp_project / ".noory" / "evonest" / "config.json"
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    data["levels"]["ultra"] = {"model": "opus", "observe_mode": "deep"}
    data["active_level"] = "ultra"
    cfg_path.write_text(json.dumps(data), encoding="utf-8")

    config = EvonestConfig.load(tmp_project)
    assert config.active_level == "ultra"  # no ValidationError


# ── personas / adversarials toggle map ────────


def test_personas_default_empty_dict() -> None:
    config = EvonestConfig()
    assert config.personas == {}
    assert config.adversarials == {}
    assert config.disabled_persona_ids == []
    assert config.disabled_adversarial_ids == []


def test_disabled_persona_ids_property() -> None:
    config = EvonestConfig()
    config.personas = {"a": True, "b": False, "c": True}
    assert config.disabled_persona_ids == ["b"]


def test_disabled_adversarial_ids_property() -> None:
    config = EvonestConfig()
    config.adversarials = {"x": False, "y": True}
    assert config.disabled_adversarial_ids == ["x"]


def test_personas_roundtrip(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    config.personas["chaos-engineer"] = False
    config.adversarials["break-interfaces"] = False
    config.save()

    reloaded = EvonestConfig.load(tmp_project)
    assert reloaded.personas["chaos-engineer"] is False
    assert reloaded.adversarials["break-interfaces"] is False
    assert reloaded.personas.get("security-auditor") is True  # from template


def test_set_dotted_personas(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    config.set("personas.chaos-engineer", "false")
    assert config.personas["chaos-engineer"] is False
    config.set("personas.chaos-engineer", "true")
    assert config.personas["chaos-engineer"] is True


def test_set_dotted_adversarials(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    config.set("adversarials.break-interfaces", "false")
    assert config.adversarials["break-interfaces"] is False


def test_legacy_disabled_personas_migration(tmp_project: Path) -> None:
    """Old config with disabled_personas is automatically migrated."""
    cfg_path = tmp_project / ".noory" / "evonest" / "config.json"
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    # Write old format
    data.pop("personas", None)
    data.pop("adversarials", None)
    data["disabled_personas"] = ["chaos-engineer"]
    data["disabled_adversarials"] = ["break-interfaces"]
    cfg_path.write_text(json.dumps(data), encoding="utf-8")

    config = EvonestConfig.load(tmp_project)
    assert config.personas.get("chaos-engineer") is False
    assert config.adversarials.get("break-interfaces") is False
    assert config.disabled_persona_ids == ["chaos-engineer"]
    assert config.disabled_adversarial_ids == ["break-interfaces"]


def test_legacy_migration_save_removes_old_keys(tmp_project: Path) -> None:
    """After migration and save, old keys are gone."""
    cfg_path = tmp_project / ".noory" / "evonest" / "config.json"
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    data.pop("personas", None)
    data.pop("adversarials", None)
    data["disabled_personas"] = ["chaos-engineer"]
    data["disabled_adversarials"] = []
    cfg_path.write_text(json.dumps(data), encoding="utf-8")

    config = EvonestConfig.load(tmp_project)
    config.save()

    saved = json.loads(cfg_path.read_text(encoding="utf-8"))
    assert "disabled_personas" not in saved
    assert "disabled_adversarials" not in saved
    assert "personas" in saved
    assert "adversarials" in saved
    assert saved["personas"]["chaos-engineer"] is False


# ── adversarial input tests ────────


@pytest.mark.parametrize(
    "key,value,should_fail",
    [
        ("", "value", True),
        ("model", "x" * 10000, False),
        ("verify.build", "../../../etc/passwd", False),
        ("model", "test\x00value", False),
    ],
)
def test_set_adversarial_inputs(tmp_project: Path, key: str, value: str, should_fail: bool) -> None:
    """Adversarial input test for config key/value."""
    config = EvonestConfig.load(tmp_project)

    if should_fail:
        with pytest.raises((ValueError, KeyError)):
            config.set(key, value)
    else:
        config.set(key, value)
        if key:
            parts = key.split(".")
            obj = config
            for part in parts[:-1]:
                obj = getattr(obj, part)
            result = getattr(obj, parts[-1])
            assert result == value


def test_load_with_path_traversal(tmp_path: Path) -> None:
    """Test path traversal attempt in the project path."""
    malicious_path = tmp_path / ".." / ".." / ".." / "etc" / "passwd"
    with pytest.raises(FileNotFoundError):
        EvonestConfig.load(malicious_path)


# ── what a saved or hand-edited file resolves to ────────


def _config_path(project: Path) -> Path:
    return project / ".noory" / "evonest" / "config.json"


def _edit(project: Path, **settings: object) -> None:
    path = _config_path(project)
    data = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**data, **settings}), encoding="utf-8")


def test_set_active_level_takes_effect(tmp_project: Path) -> None:
    """The documented `config --set active_level deep` used to keep running sonnet."""
    config = EvonestConfig.load(tmp_project)
    config.set("active_level", "deep")
    assert config.model == "opus"
    config.save()

    reloaded = EvonestConfig.load(tmp_project)
    assert (reloaded.model, reloaded.observe_mode) == ("opus", "deep")
    assert reloaded.max_turns.plan == 20


def test_set_active_level_replaces_presets_an_earlier_save_wrote(tmp_project: Path) -> None:
    """Earlier versions wrote every resolved value, which then overrode the new level."""
    _config_path(tmp_project).write_text(EvonestConfig().to_json(), encoding="utf-8")
    config = EvonestConfig.load(tmp_project)
    config.set("active_level", "deep")
    config.save()
    assert EvonestConfig.load(tmp_project).model == "opus"
    assert EvonestConfig.load(tmp_project).max_turns.execute == 35


@pytest.mark.parametrize("order", [("model", "active_level"), ("active_level", "model")])
def test_set_level_keeps_an_explicit_model(tmp_project: Path, order: tuple[str, str]) -> None:
    values = {"model": "sonnet", "active_level": "deep"}
    config = EvonestConfig.load(tmp_project)
    for key in order:
        config.set(key, values[key])
    config.save()

    reloaded = EvonestConfig.load(tmp_project)
    assert (reloaded.model, reloaded.observe_mode) == ("sonnet", "deep")


def test_level_preset_applies_its_max_turns(tmp_project: Path) -> None:
    """The template's copy of the standard turns used to override every other level."""
    _edit(tmp_project, active_level="deep")
    assert EvonestConfig.load(tmp_project).max_turns.plan == 20


def test_save_writes_only_the_projects_own_settings(tmp_project: Path) -> None:
    _edit(tmp_project, my_note="keep me")
    before = json.loads(_config_path(tmp_project).read_text(encoding="utf-8"))
    config = EvonestConfig.load(tmp_project, max_cycles_per_run=9)
    config.set("language", "korean")
    config.save()

    after = json.loads(_config_path(tmp_project).read_text(encoding="utf-8"))
    assert after == {**before, "language": "korean"}


def test_save_keeps_a_copy_of_the_comments(tmp_project: Path) -> None:
    path = _config_path(tmp_project)
    path.write_text('{\n  // why deep\n  "active_level": "deep"\n}\n', encoding="utf-8")
    config = EvonestConfig.load(tmp_project)
    config.set("language", "korean")
    config.save()

    backup = path.with_name("config.json.bak")
    assert "// why deep" in backup.read_text(encoding="utf-8")
    # A later save has no comments to lose and leaves the copy alone
    config.save()
    assert "// why deep" in backup.read_text(encoding="utf-8")


def test_double_slash_inside_a_string_is_not_a_comment(tmp_project: Path) -> None:
    path = _config_path(tmp_project)
    text = '{"verify": {"test": "curl \\"http://localhost/a\\""} // check\n}'
    path.write_text(text, encoding="utf-8")
    assert EvonestConfig.load(tmp_project).verify.test == 'curl "http://localhost/a"'


def test_load_file_with_bom(tmp_project: Path) -> None:
    """Notepad and PowerShell 5 write a byte order mark."""
    path = _config_path(tmp_project)
    path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
    assert EvonestConfig.load(tmp_project).model == "sonnet"


def test_section_dict_changes_only_the_entries_it_names(tmp_project: Path) -> None:
    """evonest_config(settings={"verify": {"build": …}}) used to erase verify.test."""
    config = EvonestConfig.load(tmp_project)
    config.set("verify.test", "pytest")
    config.set("personas.architect", False)
    config.set("verify", {"build": "make"})
    config.set("personas", {"contrarian": False})
    config.save()

    reloaded = EvonestConfig.load(tmp_project)
    assert (reloaded.verify.build, reloaded.verify.test) == ("make", "pytest")
    assert sorted(reloaded.disabled_persona_ids) == ["architect", "contrarian"]


def test_verify_command_can_be_unset(tmp_project: Path) -> None:
    config = EvonestConfig.load(tmp_project)
    config.set("verify.test", "pytest")
    config.set("verify.test", "null")
    assert config.verify.test is None


@pytest.mark.parametrize(
    "key,value",
    [
        ("active_level", "depe"),
        ("code_output", "PR"),
        ("observe_mode", "fast"),
        ("max_cycles_per_run", "0"),
        ("max_cycles_per_run", "many"),
        ("scout_enabled", "maybe"),
        ("verify", "pytest"),
        ("verify.lint", "ruff"),
        ("save", "x"),
        ("disabled_persona_ids", "x"),
    ],
)
def test_set_rejects_what_would_break_the_next_load(
    tmp_project: Path, key: str, value: str
) -> None:
    with pytest.raises(ValueError):
        EvonestConfig.load(tmp_project).set(key, value)


def test_strings_for_booleans_in_the_file(tmp_project: Path) -> None:
    """ "false" is a non-empty string, which used to mean enabled."""
    _edit(tmp_project, scout_enabled="false", personas={"architect": "false"})
    config = EvonestConfig.load(tmp_project)
    assert config.scout_enabled is False
    assert config.disabled_persona_ids == ["architect"]


def test_null_in_the_file_means_the_default(tmp_project: Path) -> None:
    _edit(tmp_project, verify=None, max_turns=None, language=None, model=None, active_level=None)
    config = EvonestConfig.load(tmp_project)
    assert config.verify.test is None
    assert (config.language, config.model, config.max_turns.plan) == ("english", "sonnet", 15)


@pytest.mark.parametrize(
    "data",
    [
        {"verify": {"build": False, "test": False}},
        {"personas": {"architect": None}},
        {"personas": {"_comment": "business personas are off", "//": "see the docs"}},
    ],
)
def test_file_that_1_2_1_loaded_still_loads(tmp_project: Path, data: dict[str, object]) -> None:
    _edit(tmp_project, **data)

    cfg = EvonestConfig.load(tmp_project)

    assert (cfg.verify.build, cfg.verify.test) == (None, None)
    assert cfg.disabled_persona_ids == []


@pytest.mark.parametrize("text", ["{", "[]"])
def test_unreadable_config_names_the_file(tmp_project: Path, text: str) -> None:
    _config_path(tmp_project).write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="config.json"):
        EvonestConfig.load(tmp_project)


def test_code_output_other_than_commit_or_pr_is_an_error(tmp_project: Path) -> None:
    """ "PR" used to be taken as "commit" and wrote to the current branch."""
    _edit(tmp_project, code_output="PR")
    with pytest.raises(ValueError, match="code_output"):
        EvonestConfig.load(tmp_project)


def test_save_keeps_a_change_made_since_the_load(tmp_project: Path) -> None:
    """Someone edits verify.test while `evonest config --set` or the MCP server has the file."""
    config = EvonestConfig.load(tmp_project)
    _edit(tmp_project, verify={"build": None, "test": "go test ./..."})
    config.set("active_level", "deep")
    config.save()

    saved = EvonestConfig.load(tmp_project)
    assert saved.verify.test == "go test ./..."
    assert (saved.active_level, saved.model) == ("deep", "opus")
