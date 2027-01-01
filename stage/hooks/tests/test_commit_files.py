"""The commit gate refuses exactly the commits in which Git itself takes a governed file."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch


HOOK_ROOT = Path(__file__).resolve().parents[1]
if str(HOOK_ROOT) not in sys.path:
    sys.path.insert(0, str(HOOK_ROOT))

import stage_guard  # noqa: E402

# Only `.py` is governed. A folder has no extension, so a gate that judges the folder a command
# names, in place of the files below it, lets the commit pass.
SETTINGS = '{"schema_version": 5, "governance": {"extensions": [".py"]}}\n'
IDENTITY = {
    f"GIT_{who}_{what}": value
    for who in ("AUTHOR", "COMMITTER")
    for what, value in (("NAME", "t"), ("EMAIL", "t@example.com"))
}

# Where the command runs: how `git` is called there, then `src`, the top, and the file from there.
FOLDERS = {
    "top": ("git", "src", ".", "src/a"),
    "-C": ("git -C src", "../src", "..", "a"),
    "cd": ("cd src && git", "../src", "..", "a"),
}
PATHS = {
    "file": "{file}",
    "file through ..": "{src}/../src/a{suffix}",
    "dot": ".",
    "folder": "{src}",
    "top folder": "{top}",
    "glob": '"*{suffix}"',
}
COMMANDS = {
    **{f"add {shape}": f"add {path}" for shape, path in PATHS.items()},
    **{f"commit {shape}": f"commit -m x -- {path}" for shape, path in PATHS.items()},
    # What is added and what the commit names differ.
    "add folder, commit other path": "add {src} && {git} commit -m x -- {top}/src/a.txt",
    "add folder, commit folder": "add {src} && {git} commit -m x -- {src}",
    "add other path, commit folder": "add {top}/b.py && {git} commit -m x -- {src}",
    "add folder, include other path": "add {src} && {git} commit -m x -i -- {top}/src/a.txt",
    "add -A, commit other path, commit": (
        "add -A && {git} commit -m x -- {top}/src/a.txt; git commit -m y"
    ),
    "add -A": "add -A",
    "add -A dot": "add -A .",
    "add -u": "add -u",
    "add -u dot": "add -u .",
    "add without a path": "add",
    "commit -a": "commit -am x",
    "commit without a path": "commit -m x",
}
CHANGES = (
    "untracked", "edited", "deleted", "not governed", "edited elsewhere", "both edited"
)


class CommitFilesTest(unittest.TestCase):
    def git(self, root: Path, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=root, check=True, capture_output=True,
            text=True, encoding="utf-8", errors="replace",
        ).stdout

    def project(self, base: Path, change: str) -> Path:
        """A project with no card and one change, in `src` unless it is elsewhere."""

        root = base / change.replace(" ", "-")
        (root / "src").mkdir(parents=True)
        (root / ".stage/work/current").mkdir(parents=True)
        (root / ".stage/settings.json").write_text(SETTINGS, encoding="utf-8")
        for name in ("src/a.py", "src/a.txt", "src/same.py", "b.py"):
            if (change, name) != ("untracked", "src/a.py"):
                (root / name).write_text("base\n", encoding="utf-8")
        self.git(root, "init", "-q", "-b", "main")
        self.git(root, "add", "-A")
        self.git(root, "commit", "-qm", "base")
        self.git(root, "tag", "base")
        if change == "deleted":
            (root / "src/a.py").unlink()
        else:
            name = {"not governed": "src/a.txt", "edited elsewhere": "b.py"}.get(change, "src/a.py")
            (root / name).write_text("changed\n", encoding="utf-8")
        if change == "both edited":
            (root / "src/a.txt").write_text("changed\n", encoding="utf-8")
        return root

    def committed(self, root: Path, command: str) -> list[str]:
        """The files in the commit that Git makes of the command, in a copy of the project."""

        with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
            copy = Path(tmp) / "copy"
            shutil.copytree(root, copy)
            subprocess.run(command, shell=True, cwd=copy, capture_output=True)
            return self.git(copy, "diff", "--name-only", "--no-renames", "base", "main").split()

    def refused(self, root: Path, command: str) -> bool:
        result = stage_guard.handle_event(
            "pre-tool-use",
            {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}},
        )
        reason = result.get("hookSpecificOutput", {}).get("permissionDecisionReason", "")
        return "commit gate" in reason

    def test_the_gate_agrees_with_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, IDENTITY):
            os.environ.pop("CLAUDE_PROJECT_DIR", None)
            cases = []
            for change in CHANGES:
                root = self.project(Path(tmp).resolve(), change)
                suffix = ".txt" if change == "not governed" else ".py"
                for place, (git, src, top, file) in FOLDERS.items():
                    again = git.replace("cd src && ", "")
                    for shape, template in COMMANDS.items():
                        command = f"{git} " + template.format(
                            file=file + suffix, src=src, top=top, suffix=suffix, git=again
                        )
                        if "commit" not in template:
                            command += " && git commit -m x"
                        # A program earlier in the command can still change a file it names.
                        named = suffix == ".py" and shape.endswith((" file", " .."))
                        cases.append((root, command, named, (change, place, shape)))
            with ThreadPoolExecutor() as pool:
                commits = list(pool.map(lambda case: self.committed(*case[:2]), cases))
                verdicts = list(pool.map(lambda case: self.refused(*case[:2]), cases))
            for (_root, command, named, label), taken, refused in zip(cases, commits, verdicts):
                with self.subTest(case=label):
                    governed = any(name.endswith(".py") for name in taken)
                    self.assertEqual(governed or named, refused, (command, taken))
            self.assertTrue(any(commits))


if __name__ == "__main__":
    unittest.main()
