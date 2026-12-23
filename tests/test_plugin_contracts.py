from __future__ import annotations

import json
import re
import shlex
import tomllib
import unittest
from collections.abc import Iterator
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PLUGIN_DIRECTORIES = {
    "evonest": "evonest",
    "flutter-cask": "flutter-cask",
    "pencil-m3-flutter": "pencil_m3_flutter",
    "plainly": "plainly",
    "rag": "rag",
    "stage": "stage",
}
# Plainly ships Claude Code output styles, which Codex has no equivalent for. A Codex manifest
# would list it as installable and then do nothing.
CLAUDE_ONLY_PLUGINS = {"plainly"}
CODEX_PLUGIN_DIRECTORIES = {
    name: directory
    for name, directory in PLUGIN_DIRECTORIES.items()
    if name not in CLAUDE_ONLY_PLUGINS
}
ANTIGRAVITY_PLUGIN_DIRECTORIES = {"stage": "stage"}
ANTIGRAVITY_ALLOWED_FIELDS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
HOST_MANIFEST_DIRECTORIES = (".claude-plugin", ".codex-plugin", ".antigravity-plugin")
# Every file a host reads commands from. A plugin ships the ones it needs.
COMMAND_FILES = (
    *(f"{host}/plugin.json" for host in HOST_MANIFEST_DIRECTORIES),
    ".mcp.json",
    "mcp_config.json",
    "hooks.json",
    "hooks/hooks.json",
)
# `${CLAUDE_PLUGIN_ROOT}/x` and `${PLUGIN_ROOT}/x`, or a script named from the plugin root.
PLUGIN_ROOT_PATH = re.compile(r"\$\{(?:CLAUDE_)?PLUGIN_ROOT\}/([^\"'\s]+)|(?<!\S)\./(\S+\.py)")
# (package directory, distribution name) of the uv projects, whose version has three homes.
UV_PROJECTS = {"evonest": ("evonest", "evonest"), "rag": ("rag/server", "rag-mcp")}
# Skills of flutter-cask that are not a guide to one Flutter package.
FLUTTER_CASK_META_SKILLS = {"help", "update-flutter-skills"}

PLUGIN_ROOTS = ("${CLAUDE_PLUGIN_ROOT}/", "${PLUGIN_ROOT}/")
PYTHON = re.compile(r"^(\$p|python[0-9.]*)$")
SAFE_PATH_FLAGS = {"-P", "-I"}
# This file names its adapter relative to the plugin. Antigravity's hook documentation does not state
# the directory in which hook commands start.
RELATIVE_SCRIPT_MANIFESTS = {"stage/hooks.json"}


def load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def launch_entries(node: object) -> Iterator[dict[str, object]]:
    """Yield every object that carries a command line, at any depth."""
    if isinstance(node, dict):
        if isinstance(node.get("command"), str):
            yield node
        for value in node.values():
            yield from launch_entries(value)
    elif isinstance(node, list):
        for value in node:
            yield from launch_entries(value)


def launch_problems(entry: dict[str, object], *, allow_relative_script: bool = False) -> list[str]:
    """Say how a command could load a file from the project that is open instead of the plugin's."""
    problems: list[str] = []
    environment = entry.get("env") or {}
    if "PYTHONPATH" in environment or "PYTHONHOME" in environment:
        problems.append("sets a Python search path")

    arguments = entry.get("args")
    if isinstance(arguments, list):
        words = [str(entry["command"]), *map(str, arguments)]
    else:
        words = shlex.split(str(entry["command"]))
    if any(word.startswith("PYTHONPATH=") for word in words):
        problems.append("sets a Python search path")

    if words[0] == "uv":
        locations = [
            words[index + 1]
            for index, word in enumerate(words[:-1])
            if word in {"--directory", "--project"}
        ]
        if not locations or not all(
            f"{location}/".startswith(PLUGIN_ROOTS) for location in locations
        ):
            problems.append("runs uv outside the plugin directory")

    for index, word in enumerate(words):
        if not PYTHON.match(word):
            continue
        options: list[str] = []
        for option in words[index + 1 :]:
            if option == "-m":
                if SAFE_PATH_FLAGS.isdisjoint(options):
                    problems.append("runs python -m without -P")
                break
            if not option.startswith("-"):
                if not option.startswith(PLUGIN_ROOTS) and not allow_relative_script:
                    problems.append(f"runs a script outside the plugin directory: {option}")
                break
            options.append(option)
    return problems


def strings_in(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings_in(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings_in(item)


def skill_names(skills_directory: Path) -> set[str]:
    return {path.parent.name for path in skills_directory.glob("*/SKILL.md")}


class PluginContractTest(unittest.TestCase):
    def test_launch_commands_load_code_from_the_plugin_only(self) -> None:
        checked = 0
        for directory in PLUGIN_DIRECTORIES.values():
            for name in COMMAND_FILES:
                path = REPOSITORY_ROOT / directory / name
                if not path.is_file():
                    continue
                relative = f"{directory}/{name}"
                for entry in launch_entries(load_json(path)):
                    checked += 1
                    with self.subTest(manifest=relative, command=entry["command"]):
                        self.assertEqual(
                            launch_problems(
                                entry,
                                allow_relative_script=relative in RELATIVE_SCRIPT_MANIFESTS,
                            ),
                            [],
                        )
        self.assertGreater(checked, 0)

    def test_the_launch_check_finds_each_problem(self) -> None:
        root = "${PLUGIN_ROOT}/server"
        rejected: list[dict[str, object]] = [
            {"command": "python", "args": ["-m", "package"]},
            {"command": "uv", "args": ["run", "--project", root, "python", "-m", "package"]},
            {"command": "uv", "args": ["run", "package"]},
            {"command": "uv", "args": ["run", "--project", ".", "package"]},
            {"command": "python3", "args": ["server.py"]},
            {"command": 'python3 "hooks/hook.py"'},
            {"command": "python3", "args": [f"{root}/a.py"], "env": {"PYTHONPATH": "."}},
        ]
        for entry in rejected:
            with self.subTest(entry=entry):
                self.assertNotEqual(launch_problems(entry), [])
        accepted: list[dict[str, object]] = [
            {"command": "uv", "args": ["run", "--project", root, "python", "-P", "-m", "package"]},
            {"command": "python3", "args": [f"{root}/a.py"]},
            {"command": 'p=python3; "$p" "${CLAUDE_PLUGIN_ROOT}/hooks/hook.py" stop'},
        ]
        for entry in accepted:
            with self.subTest(entry=entry):
                self.assertEqual(launch_problems(entry), [])

    def test_every_plugin_declares_a_claude_manifest(self) -> None:
        for plugin_name, directory in PLUGIN_DIRECTORIES.items():
            with self.subTest(plugin=plugin_name):
                claude = load_json(
                    REPOSITORY_ROOT / directory / ".claude-plugin" / "plugin.json"
                )
                self.assertEqual(claude["name"], plugin_name)
                self.assertRegex(str(claude["version"]), SEMVER)

    def test_dual_host_plugins_keep_their_manifests_in_step(self) -> None:
        for plugin_name, directory in CODEX_PLUGIN_DIRECTORIES.items():
            with self.subTest(plugin=plugin_name):
                plugin_root = REPOSITORY_ROOT / directory
                claude = load_json(plugin_root / ".claude-plugin" / "plugin.json")
                codex = load_json(plugin_root / ".codex-plugin" / "plugin.json")
                self.assertEqual(codex["name"], plugin_name)
                self.assertEqual(claude["version"], codex["version"])
                self.assertRegex(str(codex["version"]), SEMVER)

    def test_a_claude_only_plugin_ships_no_codex_manifest(self) -> None:
        for plugin_name in CLAUDE_ONLY_PLUGINS:
            with self.subTest(plugin=plugin_name):
                directory = PLUGIN_DIRECTORIES[plugin_name]
                self.assertFalse(
                    (REPOSITORY_ROOT / directory / ".codex-plugin").exists()
                )

    def test_each_host_marketplace_registers_the_plugins_that_host_can_run(self) -> None:
        claude = load_json(REPOSITORY_ROOT / ".claude-plugin" / "marketplace.json")
        codex = load_json(REPOSITORY_ROOT / ".agents" / "plugins" / "marketplace.json")
        self.assertEqual(
            {entry["name"] for entry in claude["plugins"]}, set(PLUGIN_DIRECTORIES)
        )
        self.assertEqual(
            {entry["name"] for entry in codex["plugins"]}, set(CODEX_PLUGIN_DIRECTORIES)
        )

    def test_every_plugin_on_disk_is_registered(self) -> None:
        # The sets above compare the marketplaces with the table in this file, so a plugin that
        # is in neither would go unseen.
        on_disk = {
            manifest.parents[1].name
            for host in HOST_MANIFEST_DIRECTORIES
            for manifest in REPOSITORY_ROOT.glob(f"*/{host}/plugin.json")
        }
        self.assertEqual(on_disk, set(PLUGIN_DIRECTORIES.values()))

    def test_marketplace_entries_point_at_their_own_plugin_once(self) -> None:
        claude = load_json(REPOSITORY_ROOT / ".claude-plugin" / "marketplace.json")
        codex = load_json(REPOSITORY_ROOT / ".agents" / "plugins" / "marketplace.json")
        claude_sources = [(entry["name"], entry["source"]) for entry in claude["plugins"]]
        codex_sources = [(entry["name"], entry["source"]["path"]) for entry in codex["plugins"]]
        self.assertCountEqual(
            claude_sources, [(name, f"./{path}") for name, path in PLUGIN_DIRECTORIES.items()]
        )
        self.assertCountEqual(
            codex_sources, [(name, f"./{path}") for name, path in CODEX_PLUGIN_DIRECTORIES.items()]
        )

    def test_component_paths_in_manifests_exist(self) -> None:
        for directory in PLUGIN_DIRECTORIES.values():
            for host in HOST_MANIFEST_DIRECTORIES:
                manifest_path = REPOSITORY_ROOT / directory / host / "plugin.json"
                if not manifest_path.is_file():
                    continue
                manifest = load_json(manifest_path)
                for component in ("skills", "commands", "hooks"):
                    declared = manifest.get(component)
                    if not isinstance(declared, str):
                        continue
                    with self.subTest(plugin=directory, host=host, component=component):
                        self.assertTrue(declared.startswith("./"))
                        self.assertTrue((REPOSITORY_ROOT / directory / declared).exists())

    def test_every_skill_directory_holds_a_skill(self) -> None:
        for directory in PLUGIN_DIRECTORIES.values():
            skills = REPOSITORY_ROOT / directory / "skills"
            if not skills.is_dir():
                continue
            with self.subTest(plugin=directory):
                directories = {
                    path.name
                    for path in skills.iterdir()
                    if path.is_dir() and not path.name.startswith(("_", "."))
                }
                self.assertTrue(directories)
                self.assertEqual(directories, skill_names(skills))

    def test_commands_name_files_the_plugin_ships(self) -> None:
        for directory in PLUGIN_DIRECTORIES.values():
            plugin_root = REPOSITORY_ROOT / directory
            for name in COMMAND_FILES:
                path = plugin_root / name
                if not path.is_file():
                    continue
                for text in strings_in(load_json(path)):
                    for match in PLUGIN_ROOT_PATH.finditer(text):
                        shipped = match.group(1) or match.group(2)
                        with self.subTest(plugin=directory, file=name, path=shipped):
                            self.assertTrue((plugin_root / shipped).exists())

    def test_both_hosts_start_the_same_mcp_servers(self) -> None:
        # Codex reads the servers from its manifest. Claude Code also reads `.mcp.json`.
        for plugin_name, directory in CODEX_PLUGIN_DIRECTORIES.items():
            with self.subTest(plugin=plugin_name):
                plugin_root = REPOSITORY_ROOT / directory
                claude = load_json(plugin_root / ".claude-plugin" / "plugin.json")
                codex = load_json(plugin_root / ".codex-plugin" / "plugin.json")
                servers = set(claude.get("mcpServers", {}))
                if (plugin_root / ".mcp.json").is_file():
                    servers |= set(load_json(plugin_root / ".mcp.json")["mcpServers"])
                self.assertEqual(servers, set(codex.get("mcpServers", {})))

    def test_codex_marketplace_entries_resolve_and_include_policy(self) -> None:
        marketplace = load_json(
            REPOSITORY_ROOT / ".agents" / "plugins" / "marketplace.json"
        )
        for entry in marketplace["plugins"]:
            with self.subTest(plugin=entry["name"]):
                source = entry["source"]
                self.assertEqual(source["source"], "local")
                path = source["path"]
                self.assertTrue(path.startswith("./"))
                self.assertTrue((REPOSITORY_ROOT / path).is_dir())
                self.assertIn(
                    entry["policy"]["installation"],
                    {"AVAILABLE", "INSTALLED_BY_DEFAULT", "NOT_AVAILABLE"},
                )
                self.assertIn(
                    entry["policy"]["authentication"], {"ON_INSTALL", "ON_USE"}
                )
                self.assertIsInstance(entry["category"], str)

    def test_codex_manifests_do_not_depend_on_fictitious_project_env(self) -> None:
        for plugin_name, directory in CODEX_PLUGIN_DIRECTORIES.items():
            with self.subTest(plugin=plugin_name):
                manifest = (
                    REPOSITORY_ROOT / directory / ".codex-plugin" / "plugin.json"
                ).read_text(encoding="utf-8")
                self.assertNotIn("CODEX_PROJECT_DIR", manifest)

    def test_uv_project_versions_match_the_lock_and_both_manifests(self) -> None:
        for plugin_name, (project, distribution) in UV_PROJECTS.items():
            with self.subTest(plugin=plugin_name):
                project_root = REPOSITORY_ROOT / project
                pyproject = tomllib.loads(
                    (project_root / "pyproject.toml").read_text(encoding="utf-8")
                )
                lock = tomllib.loads((project_root / "uv.lock").read_text(encoding="utf-8"))
                self.assertEqual(pyproject["project"]["name"], distribution)
                version = pyproject["project"]["version"]
                locked = [
                    package["version"]
                    for package in lock["package"]
                    if package["name"] == distribution
                ]
                self.assertEqual(locked, [version])
                for host in (".claude-plugin", ".codex-plugin"):
                    manifest = load_json(
                        REPOSITORY_ROOT / PLUGIN_DIRECTORIES[plugin_name] / host / "plugin.json"
                    )
                    self.assertEqual(manifest["version"], version)

    def test_readme_lists_the_plugins_each_marketplace_offers(self) -> None:
        readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertCountEqual(
            re.findall(r"^### \[[^\]]+\]\(([^)]+)/\)", readme, re.MULTILINE),
            PLUGIN_DIRECTORIES.values(),
        )
        self.assertCountEqual(
            re.findall(r"`/plugin install ([\w-]+)@noory-ai`", readme), PLUGIN_DIRECTORIES
        )
        self.assertCountEqual(
            re.findall(r"`codex plugin add ([\w-]+)@noory-ai`", readme), CODEX_PLUGIN_DIRECTORIES
        )

    def test_descriptions_count_what_the_plugin_ships(self) -> None:
        guides = skill_names(REPOSITORY_ROOT / "flutter-cask" / "skills")
        self.assertTrue(FLUTTER_CASK_META_SKILLS <= guides)
        personas = json.loads(
            (
                REPOSITORY_ROOT / "evonest" / "src" / "evonest" / "mutations" / "personas.json"
            ).read_text(encoding="utf-8")
        )
        counts = {
            "flutter-cask": str(len(guides - FLUTTER_CASK_META_SKILLS)),
            "evonest": str(len(personas)),
        }
        marketplace = load_json(REPOSITORY_ROOT / ".claude-plugin" / "marketplace.json")
        listed = {entry["name"]: entry["description"] for entry in marketplace["plugins"]}
        readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
        for plugin_name, count in counts.items():
            directory = PLUGIN_DIRECTORIES[plugin_name]
            section = readme.split(f"]({directory}/)", 1)[1].split("\n### ", 1)[0]
            stated = {
                "marketplace": listed[plugin_name],
                "README": " ".join(
                    re.findall(r"\d+ (?:specialist personas|package guide skills)", section)
                ),
            }
            for host in (".claude-plugin", ".codex-plugin"):
                manifest = load_json(REPOSITORY_ROOT / directory / host / "plugin.json")
                stated[host] = str(manifest["description"])
            self.assertTrue(stated["README"])
            for place, text in stated.items():
                with self.subTest(plugin=plugin_name, place=place):
                    self.assertLessEqual(set(re.findall(r"\d+", text)), {count})

    def test_antigravity_plugins_keep_their_manifest_in_step(self) -> None:
        for plugin_name, directory in ANTIGRAVITY_PLUGIN_DIRECTORIES.items():
            with self.subTest(plugin=plugin_name):
                plugin_root = REPOSITORY_ROOT / directory
                claude = load_json(plugin_root / ".claude-plugin" / "plugin.json")
                agy = load_json(plugin_root / ".antigravity-plugin" / "plugin.json")
                self.assertEqual(agy["name"], plugin_name)
                self.assertEqual(claude["version"], agy["version"])
                self.assertRegex(str(agy["version"]), SEMVER)
                self.assertTrue(set(agy) <= ANTIGRAVITY_ALLOWED_FIELDS)

    def test_antigravity_plugins_place_hooks_at_plugin_root(self) -> None:
        for plugin_name, directory in ANTIGRAVITY_PLUGIN_DIRECTORIES.items():
            with self.subTest(plugin=plugin_name):
                hooks = load_json(REPOSITORY_ROOT / directory / "hooks.json")
                self.assertIn("stage-guard", hooks)
                guard = hooks["stage-guard"]
                self.assertIsInstance(guard, dict)
                for event in ("SessionStart", "PreInvocation", "PreToolUse", "PostToolUse", "Stop"):
                    self.assertIn(event, guard)

    def test_antigravity_mcp_app_contracts(self) -> None:
        for plugin_name, directory in ANTIGRAVITY_PLUGIN_DIRECTORIES.items():
            with self.subTest(plugin=plugin_name):
                plugin_root = REPOSITORY_ROOT / directory
                mcp_config = load_json(plugin_root / "mcp_config.json")
                servers = mcp_config.get("mcpServers")
                self.assertIsInstance(servers, dict)
                self.assertIn("stage-ui", servers)
                self.assertEqual(
                    servers["stage-ui"].get("args"),
                    ["${PLUGIN_ROOT}/ui/server.py"],
                )
                board_html = plugin_root / "ui" / "board.html"
                self.assertTrue(board_html.is_file())
                html = board_html.read_text(encoding="utf-8")
                self.assertLess(len(html.encode("utf-8")), 10 * 1024 * 1024)
                self.assertNotRegex(html, r'<script[^>]+src=["\']https?://')
                self.assertNotRegex(html, r'<link[^>]+href=["\']https?://')

    def test_antigravity_skill_bodies_fit_24kb_limit(self) -> None:
        max_body_bytes = 24000
        for plugin_name, directory in ANTIGRAVITY_PLUGIN_DIRECTORIES.items():
            skills_dir = REPOSITORY_ROOT / directory / "skills"
            for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
                with self.subTest(plugin=plugin_name, skill=skill_md.parent.name):
                    text = skill_md.read_text(encoding="utf-8")
                    body = text.split("\n---\n", 1)[1] if text.startswith("---\n") else text
                    self.assertLessEqual(len(body.encode("utf-8")), max_body_bytes)


if __name__ == "__main__":
    unittest.main()
