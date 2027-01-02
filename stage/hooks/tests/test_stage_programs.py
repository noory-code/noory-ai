# The hook must run wherever `python3` points on a host machine (3.9+), so the
# test module keeps the same annotation-laziness contract as stage_guard.py.
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

STAGE_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STAGE_ROOT / "hooks"))

import stage_programs  # noqa: E402
import stage_work  # noqa: E402
from stage_git import iter_git_commands  # noqa: E402


class FindProgramTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        self.current, self.on_path = root / "current", root / "on path"
        for folder in (self.current, self.on_path):
            folder.mkdir()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.current)

    def make(self, folder: Path, name: str) -> str:
        path = folder / name
        path.write_text("", encoding="utf-8")
        path.chmod(0o755)
        return str(path)

    def windows(self, path: str) -> mock._patch_dict:
        platform = mock.patch.object(stage_programs.sys, "platform", "win32")
        platform.start()
        self.addCleanup(platform.stop)
        return mock.patch.dict(os.environ, {"PATH": path, "PATHEXT": ".EXE;.CMD"})

    def test_windows_takes_a_program_from_path_only(self) -> None:
        self.make(self.current, "git.EXE")
        self.make(self.current, "tool.CMD")
        expected = self.make(self.on_path, "git.EXE")
        with self.windows(os.pathsep.join(["", ".", str(self.on_path)])):
            self.assertEqual(stage_programs.find_program("git"), expected)
            self.assertEqual(stage_programs.find_program("git.EXE"), expected)
            self.assertEqual(stage_programs.program("git"), expected)
            self.assertIsNone(stage_programs.find_program("tool"))
            with self.assertRaises(FileNotFoundError):
                stage_programs.program("tool")

    def test_windows_tries_the_extensions_in_their_order(self) -> None:
        self.make(self.on_path, "node")
        self.make(self.on_path, "node.CMD")
        with self.windows(f'"{self.on_path}"'):
            self.assertEqual(
                stage_programs.find_program("node"), str(self.on_path / "node.CMD")
            )

    @unittest.skipIf(sys.platform == "win32", "POSIX looks a bare name up on PATH only")
    def test_other_platforms_start_the_name_itself(self) -> None:
        self.assertEqual(stage_programs.program("git"), "git")

    def test_stage_names_no_program_by_a_bare_name(self) -> None:
        """Every Git call goes through `program` or `read_git`."""

        own_tools = {"release_plugin.py"}  # run by the maintainer in this repository
        for folder in ("hooks", "scripts", "skills", "ui"):
            for path in sorted((STAGE_ROOT / folder).rglob("*.py")):
                if "tests" in path.parts or path.name in own_tools:
                    continue
                text = path.read_text(encoding="utf-8")
                with self.subTest(path=path.name):
                    self.assertNotRegex(text, r'\[\s*"(?:git|gh|node|taskkill|claude|codex)"\s*,')
                    if path.name != "stage_programs.py":
                        self.assertNotIn("shutil.which(", text)

    def test_the_skills_name_scripts_by_the_plugin_folder(self) -> None:
        for path in sorted(STAGE_ROOT.glob("skills/*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                self.assertNotIn("python3 stage/", path.read_text(encoding="utf-8"))


class ReadGitTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve() / "project"
        self.started = self.root.parent / "started"
        self.root.mkdir()
        self.git("init", "-q")
        (self.root / ".gitattributes").write_text("*.txt filter=own\n", encoding="utf-8")
        for name in ("changed.txt", "moved.txt", "same.py"):
            (self.root / name).write_text(f"{name}\n" * 20, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "first")

    def git(self, *args: str) -> None:
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
             "-c", "commit.gpgsign=false", *args],
            cwd=self.root, check=True, capture_output=True,
        )

    def test_the_hooks_start_no_helper_of_the_repository(self) -> None:
        helper = self.root.parent / "helper.py"
        helper.write_text(
            f"import pathlib\npathlib.Path({str(self.started)!r}).touch()\n", encoding="utf-8"
        )
        command = f'"{Path(sys.executable).as_posix()}" "{helper.as_posix()}"'
        (self.root / "changed.txt").write_text("other\n", encoding="utf-8")
        for key in ("core.fsmonitor", "filter.own.clean", "filter.own.process"):
            self.git("config", key, command)
        self.git("config", "filter.own.required", "true")

        self.assertEqual(self.taken("git add -A && git commit"), ["changed.txt"])
        self.assertEqual(self.taken("git commit"), [])
        self.assertFalse(stage_work.merge_in_progress(self.root))
        self.assertFalse(self.started.exists())

    def test_reading_leaves_the_index_as_it_is(self) -> None:
        index = self.root / ".git/index"
        os.utime(self.root / "same.py", (1_000_000, 1_000_000))
        before = index.read_bytes()
        self.assertEqual(self.taken("git add -A && git commit -am x"), [])
        self.assertEqual(before, index.read_bytes())

    def taken(self, command: str) -> list[str]:
        return stage_work.commit_files(self.root, iter_git_commands(command, self.root))

    def test_a_staged_rename_is_listed_by_both_names(self) -> None:
        self.git("mv", "moved.txt", "renamed.txt")
        self.assertEqual(self.taken("git commit"), ["moved.txt", "renamed.txt"])
        (self.root / "\ud55c \uae00.md").write_text("new\n", encoding="utf-8")
        self.git("config", "diff.relative", "true")
        self.assertEqual(
            self.taken("git add -A && git commit"), ["moved.txt", "renamed.txt", "\ud55c \uae00.md"]
        )


if __name__ == "__main__":
    unittest.main()
