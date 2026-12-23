"""The documents name tools, parameters, flags, and mutations that exist."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
SOURCE = ROOT / "src" / "evonest"
USER_DOCS = [
    ROOT / "README.md",
    *sorted((ROOT / "docs").glob("*.md")),
    *sorted((ROOT / "commands").glob("*.md")),
    *sorted((ROOT / "skills").rglob("*.md")),
]


def _tools() -> dict[str, dict[str, bool]]:
    """Return {tool: {parameter: whether it is required}}."""
    tools: dict[str, dict[str, bool]] = {}
    for path in (SOURCE / "tools").glob("*.py"):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.AsyncFunctionDef) and node.name.startswith("evonest_"):
                names = [arg.arg for arg in node.args.args]
                required = len(names) - len(node.args.defaults)
                tools[node.name] = {name: i < required for i, name in enumerate(names)}
    return tools


def test_tool_reference_matches_the_tools() -> None:
    text = (ROOT / "docs" / "mcp-tools.md").read_text(encoding="utf-8")
    documented: dict[str, dict[str, bool]] = {}
    for section in re.split(r"^#### ", text, flags=re.MULTILINE)[1:]:
        name = section.split(maxsplit=1)[0]
        rows = re.findall(r"^\| `(\w+)` \| [^|]+ \| (yes|no) \|", section, flags=re.MULTILINE)
        documented[name] = {parameter: required == "yes" for parameter, required in rows}
    actual = _tools()
    assert documented == actual
    assert f"{len(actual)} tools are registered" in text


def test_calls_in_the_documents_use_existing_tools_and_parameters() -> None:
    tools = _tools()
    wrong: list[str] = []
    for path in USER_DOCS:
        text = path.read_text(encoding="utf-8")
        for name in set(re.findall(r"`(evonest_\w+)", text)) - set(tools):
            wrong.append(f"{path.name}: {name}")
        for name, arguments in re.findall(r"(evonest_\w+)\(([^)]*)\)", text):
            used = re.findall(r"(?:^|, )(\w+)\s*(?==|,|$)", re.sub(r"[\[{].*[\]}]", "", arguments))
            wrong += [f"{path.name}: {name}({arg})" for arg in used if arg not in tools[name]]
    assert wrong == []


def test_cli_flags_in_the_documents_exist() -> None:
    cli = (SOURCE / "cli.py").read_text(encoding="utf-8")
    flags = set(re.findall(r'"(--?[a-z][a-z-]*)"', cli)) | {"--set"}
    wrong = [
        f"{path.name}: {line.strip()}"
        for path in USER_DOCS
        for line in path.read_text(encoding="utf-8").splitlines()
        if re.match(r"(uv run )?evonest (?!_)[a-z]", line.strip())
        for flag in re.findall(r"(?<=[ \[])--?[a-z][a-z-]*", line.split('"')[0])
        if flag not in flags
    ]
    assert wrong == []


def test_readme_names_the_built_in_mutations() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    personas = json.loads((SOURCE / "mutations" / "personas.json").read_text(encoding="utf-8"))
    challenges = json.loads((SOURCE / "mutations" / "adversarial.json").read_text(encoding="utf-8"))
    assert f"### Personas ({len(personas)} built-in)" in text
    for group in ("tech", "biz", "quality"):
        members = {p["id"] for p in personas if p["group"] == group}
        row = re.search(rf"^\| \*\*{group}\*\* \((\d+)\) \| (.*) \|$", text, flags=re.MULTILINE)
        assert row is not None
        assert int(row[1]) == len(members)
        assert set(row[2].split(", ")) == members
    section = text.split(f"### Adversarial Challenges ({len(challenges)} built-in)")[1]
    named = set(re.findall(r"`([a-z0-9-]+)`", section.split(", and more")[0]))
    assert named and named <= {c["id"] for c in challenges}


def test_commands_do_not_name_the_maintainers_projects() -> None:
    for path in (ROOT / "commands").glob("*.md"):
        text = path.read_text(encoding="utf-8").lower()
        assert not [
            name for name in ("distill", "novel-ai", "noory-ai", "monorepo") if name in text
        ]


def test_links_between_the_documents_resolve() -> None:
    def anchors(path: Path) -> set[str]:
        text = re.sub(r"^```.*?^```", "", path.read_text(encoding="utf-8"), flags=re.M | re.S)
        headings = re.findall(r"^#+ (.+)$", text, flags=re.MULTILINE)
        return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}

    broken: list[str] = []
    for path in [*USER_DOCS, ROOT / "PRIVACY.md", ROOT / "CONTRIBUTING.md"]:
        for link in re.findall(r"\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
            if re.match(r"\w+:", link):
                continue
            name, _, anchor = link.partition("#")
            target = (path.parent / name).resolve() if name else path
            if not target.exists() or (anchor and anchor not in anchors(target)):
                broken.append(f"{path.name}: {link}")
    assert broken == []
