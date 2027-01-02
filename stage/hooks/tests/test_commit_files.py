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
from stage_process import run_bounded  # noqa: E402
from stage_programs import program, read_git  # noqa: E402
from stage_shell import shell_tokens  # noqa: E402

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
RUN_SECONDS = 60


def posix_shell() -> str:
    """The shell the commands are written for. On Windows it is the bash that comes with Git.

    `cmd.exe` reads quotes, `;`, and patterns in its own way, and a `bash` on `PATH` can be WSL's.
    """

    if sys.platform != "win32":
        return "sh"
    listed = run_bounded([program("git"), "--exec-path"], timeout=RUN_SECONDS).stdout.strip()
    shells = (folder / "bin" / "bash.exe" for folder in Path(listed).parents)
    return next((str(shell) for shell in shells if shell.is_file()), "")


class CommitFilesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.shell = posix_shell()
        if not cls.shell:
            raise unittest.SkipTest("the commands need a POSIX shell, and Git here brings none")

    def git(self, root: Path, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=root, check=True, capture_output=True,
            text=True, encoding="utf-8", errors="replace",
            stdin=subprocess.DEVNULL, timeout=RUN_SECONDS,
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
        self.git(root, "init", "-q", "-b", "main", "--template=")
        # A commit otherwise leaves `git maintenance` running, and `.git` changes under the copy.
        self.git(root, "config", "maintenance.auto", "false")
        self.git(root, "config", "gc.auto", "0")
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
            # A command that waits for input or for an editor ends, and its test fails.
            script = f"exec </dev/null\n{command}"
            run_bounded([self.shell, "-c", script], cwd=copy, timeout=RUN_SECONDS)
            return self.git(copy, "diff", "--name-only", "--no-renames", "base", "main").split()

    def refused(self, root: Path, command: str) -> bool:
        result = stage_guard.handle_event(
            "pre-tool-use",
            {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}},
        )
        reason = result.get("hookSpecificOutput", {}).get("permissionDecisionReason", "")
        return "commit gate" in reason

    def disagreement(self, root: Path, command: str, taken: list[str], refused: bool) -> str:
        """All that tells why, since a run on another platform cannot be repeated by hand."""

        commits = stage_guard.commits_by_checkout(command, root, root)
        judged = [stage_guard.commit_files(checkout, calls) for checkout, calls in commits]
        return (
            f"{command!r}: git committed {taken}, the gate {'refused' if refused else 'passed'} it"
            f"\nshell: {self.shell}\ngit: {program('git')}, {self.git(root, '--version').strip()}"
            f"\nwords: {shell_tokens(command)}\ngit commands: {commits}\nfiles judged: {judged}"
        )

    def test_git_reads_a_pattern_the_hook_gives_it(self) -> None:
        """No C runtime expands `*` before Git reads it; else a file below the folder is missed."""

        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, IDENTITY):
            root = self.project(Path(tmp).resolve(), "both edited")
            listed = read_git(
                root, "ls-files", "--", "*.py", capture_output=True, text=True, encoding="utf-8",
                errors="replace",
            )
            self.assertEqual(
                ["b.py", "src/a.py", "src/same.py"], listed.stdout.split(),
                (listed, program("git"), self.git(root, "--version")),
            )

    # One test for each change, so that CI spreads them over its jobs.

    def test_the_gate_agrees_with_git_on_an_untracked_file(self) -> None:
        self.check_against_git("untracked")

    def test_the_gate_agrees_with_git_on_an_edited_file(self) -> None:
        self.check_against_git("edited")

    def test_the_gate_agrees_with_git_on_a_deleted_file(self) -> None:
        self.check_against_git("deleted")

    def test_the_gate_agrees_with_git_on_a_file_that_is_not_governed(self) -> None:
        self.check_against_git("not governed")

    def test_the_gate_agrees_with_git_on_a_file_edited_elsewhere(self) -> None:
        self.check_against_git("edited elsewhere")

    def test_the_gate_agrees_with_git_on_two_edited_files(self) -> None:
        self.check_against_git("both edited")

    def check_against_git(self, change: str) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, IDENTITY):
            os.environ.pop("CLAUDE_PROJECT_DIR", None)
            cases = []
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
                    cases.append((root, command, named, (place, shape)))
            with ThreadPoolExecutor() as pool:
                commits = list(pool.map(lambda case: self.committed(*case[:2]), cases))
                verdicts = list(pool.map(lambda case: self.refused(*case[:2]), cases))
            for (_root, command, named, label), taken, refused in zip(cases, commits, verdicts):
                with self.subTest(case=label):
                    governed = any(name.endswith(".py") for name in taken)
                    if (governed or named) != refused:
                        self.fail(self.disagreement(root, command, taken, refused))
            self.assertTrue(any(commits))


if __name__ == "__main__":
    unittest.main()
