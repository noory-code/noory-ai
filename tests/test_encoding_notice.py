"""The repository hook that reports a new commit adding a text call without `encoding`."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Optional
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path(".agents/hooks/encoding_notice.py")
CONFIGS = (".claude/settings.json", ".codex/hooks.json", ".agents/hooks.json")
BAD = "open('a')\n"


def payload(command: str, cwd: Path) -> dict[str, object]:
    return {"tool_input": {"command": command}, "cwd": str(cwd)}


class RepoCase(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tmp = Path(temporary.name).resolve()
        self.repo = self.make_repo("repo")

    def make_repo(self, name: str) -> Path:
        repo = self.tmp / name
        repo.mkdir()
        self.git("init", "-q", cwd=repo)
        for key, value in (
            ("user.name", "test"),
            ("user.email", "test@example.invalid"),
            ("commit.gpgsign", "false"),
            ("core.autocrlf", "false"),
            ("core.hooksPath", ".git/hooks"),
            # A commit otherwise leaves `git maintenance` running, which changes `.git` later.
            ("maintenance.auto", "false"),
            ("gc.auto", "0"),
        ):
            self.git("config", key, value, cwd=repo)
        for relative in (SCRIPT.as_posix(), *CONFIGS):
            (repo / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, repo / relative)
        self.git("add", "-A", cwd=repo)
        self.git("commit", "-qm", "base", cwd=repo)
        return repo

    def git(self, *args: str, cwd: Optional[Path] = None, date: str = "") -> str:
        env = {**os.environ, "GIT_COMMITTER_DATE": date} if date else None
        done = subprocess.run(
            ["git", *args],
            cwd=cwd or self.repo,
            env=env,
            check=True,
            capture_output=True,
            encoding="utf-8",
        )
        return done.stdout

    def commit(self, name: str, text: str, repo: Optional[Path] = None, date: str = "") -> None:
        path = (repo or self.repo) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.git("add", name, cwd=repo)
        self.git("commit", "-qm", "change", cwd=repo, date=date)

    def hook(self, stdin: bytes, host: str = "claude", env: Optional[dict[str, str]] = None) -> str:
        done = subprocess.run(
            [sys.executable, str(self.repo / SCRIPT), "--host", host],
            input=stdin,
            env=env,
            capture_output=True,
            cwd=self.tmp,
        )
        self.assertEqual((0, b""), (done.returncode, done.stderr))
        return done.stdout.decode("utf-8").strip()

    def message(self, command: str = "git commit -m x", cwd: Optional[Path] = None) -> str:
        out = self.hook(json.dumps(payload(command, cwd or self.repo)).encode("utf-8"))
        return str(json.loads(out)["hookSpecificOutput"]["additionalContext"]) if out else ""


class HostTest(RepoCase):
    def test_claude_and_codex_message(self) -> None:
        self.commit("a.py", BAD)
        stdin = json.dumps(payload("git commit -m 한글", self.repo)).encode("utf-8")
        short = self.git("rev-parse", "--short", "HEAD").strip()
        for host in ("claude", "codex"):
            result = json.loads(self.hook(stdin, host))["hookSpecificOutput"]
            self.assertEqual("PostToolUse", result["hookEventName"])
            message = result["additionalContext"]
            for part in (short, "a.py:1", 'encoding="utf-8"', "Cross-Platform", "amend", "pushed"):
                self.assertIn(part, message)
            self.assertNotIn("\n", message)
            self.assertNotIn("한글", message)

    def test_agy_keeps_the_result_and_chooses_the_directory(self) -> None:
        self.commit("a.py", BAD)
        for args, cwd in (({"Cwd": str(self.repo)}, self.tmp), ({}, self.repo)):
            data = {
                "toolCall": {"args": {"CommandLine": "git commit", **args}},
                "cwd": str(cwd),
                "result": "출력",
            }
            out = json.loads(self.hook(json.dumps(data).encode("utf-8"), "agy"))
            self.assertEqual(["overwriteResult"], list(out))
            self.assertTrue(out["overwriteResult"].startswith("출력\n\nCommit "))
            self.assertIn("a.py:1", out["overwriteResult"])

    def test_nothing_to_say_and_bad_input(self) -> None:
        self.commit("a.py", "open('a', encoding='utf-8')\n")
        quiet = json.dumps(payload("git commit", self.repo)).encode("utf-8")
        for stdin in (quiet, b"not json", b"\xff", b"[]", b""):
            with self.subTest(stdin=stdin):
                self.assertEqual("", self.hook(stdin, "claude"))
                self.assertEqual("", self.hook(stdin, "codex"))
                self.assertEqual("{}", self.hook(stdin, "agy"))

    def test_other_commands_start_no_process(self) -> None:
        spec = importlib.util.spec_from_file_location("encoding_notice", ROOT / SCRIPT)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        with mock.patch.object(sys, "dont_write_bytecode", True):
            spec.loader.exec_module(module)
        with mock.patch.object(subprocess, "run") as run:
            for command in ("ls", "git status", "commit git", "digit commit", "git commits"):
                self.assertEqual("", module.notice(command, self.repo))
        run.assert_not_called()


class CommitTest(RepoCase):
    def test_only_added_lines_count(self) -> None:
        self.commit("a.py", BAD + "x = 1\ny = 2\n")
        self.git("config", "diff.interHunkContext", "1")
        self.commit("a.py", BAD + "x = 3\ny = 2\n")
        self.assertEqual("", self.message())
        self.commit("b.py", "x = 1\nopen('b')\ny = 2\n")
        self.commit("b.py", "x = 3\nopen('b')\ny = 4\n")
        self.assertEqual("", self.message())
        self.commit("c.py", "open(\n    'a',\n)\n")
        self.commit("c.py", "open(\n    'b',\n)\n")
        self.assertIn("c.py:1", self.message())

    def test_first_commit_and_amend(self) -> None:
        self.git("checkout", "-q", "--orphan", "first")
        self.commit("a.py", BAD)
        self.assertIn("a.py:1", self.message())
        (self.repo / "a.py").write_text("x = 1\n", encoding="utf-8")
        self.git("commit", "-qam", "fixed", "--amend")
        self.assertEqual("", self.message("git commit --amend"))
        (self.repo / "a.py").write_text(BAD, encoding="utf-8")
        self.git("commit", "-qam", "broken", "--amend")
        self.assertIn("a.py:1", self.message("git commit --amend"))

    def test_merge_and_old_commit_are_silent(self) -> None:
        main = self.git("branch", "--show-current").strip()
        self.git("checkout", "-qb", "side")
        self.commit("a.py", BAD)
        self.git("checkout", "-q", main)
        self.commit("b.py", "x = 1\n")
        self.git("merge", "-q", "--no-ff", "--no-edit", "side")
        self.assertEqual("", self.message())
        self.commit("c.py", BAD, date="2000-01-01T00:00:00+00:00")
        self.assertEqual("", self.message())

    def test_linked_worktree_through_cd_and_dash_c(self) -> None:
        linked = self.tmp / "linked tree"
        self.git("worktree", "add", "-q", "-b", "linked", str(linked))
        self.commit("linked.py", BAD, linked)
        self.assertEqual("", self.message())
        for command in (
            'cd "../linked tree" && git commit',
            "cd '../linked tree'; git commit",
            f'git -C "{linked.as_posix()}" commit',
        ):
            with self.subTest(command=command):
                self.assertIn("linked.py:1", self.message(command))
        found = self.message("git commit", linked)
        self.assertEqual(found, self.message('cd "../linked tree" && git commit', linked))
        self.assertEqual("", self.message("cd missing && git commit"))

    def test_another_repository_and_git_dir(self) -> None:
        other = self.make_repo("other")
        self.commit("other.py", BAD, other)
        self.assertEqual("", self.message("git commit", other))
        self.assertEqual("", self.message("git -C ../other commit"))
        self.commit("own.py", BAD)
        env = {**os.environ, "GIT_DIR": str(other / ".git")}
        out = self.hook(json.dumps(payload("git commit", self.repo)).encode("utf-8"), env=env)
        self.assertIn("own.py:1", out)
        self.assertNotIn("other.py", out)

    def test_non_ascii_name_and_five_places(self) -> None:
        self.commit("한글 이름.py", BAD * 7)
        message = self.message()
        self.assertIn("한글 이름.py:5 and 2 more", message)
        self.assertNotIn("한글 이름.py:6", message)

    def test_unparsable_file_does_not_hide_others(self) -> None:
        (self.repo / "broken.py").write_text("open(\n", encoding="utf-8")
        self.git("add", "broken.py")
        self.commit("z.py", BAD)
        self.assertIn("z.py:1", self.message())

    def test_repository_files_are_unchanged(self) -> None:
        self.commit("a.py", BAD)

        def snapshot() -> dict[Path, tuple[int, bytes]]:
            files = (path for path in (self.repo / ".git").rglob("*") if path.is_file())
            return {path: (path.stat().st_mtime_ns, path.read_bytes()) for path in files}

        before = snapshot()
        self.assertIn("a.py:1", self.message())
        self.assertEqual(before, snapshot())


class CallTest(RepoCase):
    def test_which_calls_are_reported(self) -> None:
        bad = (
            "p.read_text()",
            "p.write_text(a)",
            "open(a)",
            "io.open(a, 'w')",
            "open(a, mode='r')",
            "subprocess.run(x, text=True)",
            "subprocess.Popen(x, universal_newlines=True)",
            "subprocess.check_output(x, errors='replace')",
            "from subprocess import check_call as c\nc(x, text=True)",
            "subprocess.call(x, text=True)",
            "open('# decodes with the locale on purpose')",
        )
        good = (
            "p.read_text('utf-8')",
            "p.write_text(a, 'utf-8')",
            "p.read_text(encoding='utf-8')",
            "open(a, 'rb')",
            "open(a, mode)",
            "open(a, 'r', -1, 'utf-8')",
            "open(*a)",
            "open(a, **k)",
            "p.open()",
            "from gzip import open\nopen(a)",
            "def open(a): pass\nopen(a)",
            "subprocess.run(x)",
            "subprocess.run(x, errors=None)",
            "subprocess.run(x, text=flag)",
            "run(x, text=True)",
            "x = 'open(a)'",
            "open(a)  # decodes with the locale on purpose",
            "open(\n    a,  # decodes with the locale on purpose\n)",
        )
        for number, source in enumerate(bad + good):
            with self.subTest(source=source):
                self.commit(f"case{number}.py", source + "\n")
                self.assertEqual(number < len(bad), bool(self.message()))


class ConfigTest(RepoCase):
    def test_configurations_run_this_script(self) -> None:
        self.commit("a.py", BAD)
        (self.repo / "sub").mkdir()
        agy_input = {
            "toolCall": {"args": {"CommandLine": "git commit"}},
            "cwd": str(self.repo),
            "result": "done",
        }
        cases = (
            (".claude/settings.json", "Bash|PowerShell", payload("git commit", self.repo), "sub"),
            (".codex/hooks.json", "^Bash$", payload("git commit", self.repo), "sub"),
            (".agents/hooks.json", "run_command", agy_input, ".agents"),
        )
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        for name, matcher, data, cwd in cases:
            with self.subTest(config=name):
                config = json.loads((self.repo / name).read_text(encoding="utf-8"))
                table = config.get("encoding-notice") or config["hooks"]
                group = table["PostToolUse"][0]
                hook = group["hooks"][0]
                self.assertEqual((matcher, 20), (group["matcher"], hook["timeout"]))
                command = hook["command"]
                claude = name.startswith(".claude")
                if claude and os.name == "nt":
                    continue  # Claude Code runs this command in a POSIX shell, not cmd.exe
                if os.name == "nt":
                    command = hook.get("commandWindows", command)
                done = subprocess.run(
                    command,
                    shell=True,
                    cwd=self.repo / cwd,
                    env={**env, "CLAUDE_PROJECT_DIR": str(self.repo)} if claude else env,
                    input=json.dumps(data).encode("utf-8"),
                    capture_output=True,
                )
                self.assertEqual(0, done.returncode)
                self.assertIn(b"a.py:1", done.stdout)

    @unittest.skipIf(os.name == "nt", "Claude Code runs this command in a POSIX shell")
    def test_claude_command_on_windows_and_without_the_script(self) -> None:
        self.commit("a.py", BAD)
        config = json.loads((self.repo / CONFIGS[0]).read_text(encoding="utf-8"))
        command = config["hooks"]["PostToolUse"][0]["hooks"][0]["command"]
        bin_dir = self.repo / "bin"
        bin_dir.mkdir()
        (bin_dir / "python").symlink_to(sys.executable)
        (bin_dir / "python3").symlink_to("/usr/bin/false")  # Windows has no usable python3
        env = {**os.environ, "OS": "Windows_NT", "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
        for project, notice in ((self.repo, True), (self.repo / "missing", False)):
            with self.subTest(project=project.name):
                done = subprocess.run(
                    command,
                    shell=True,
                    cwd=self.repo,
                    env={**env, "CLAUDE_PROJECT_DIR": str(project)},
                    input=json.dumps(payload("git commit", self.repo)).encode("utf-8"),
                    capture_output=True,
                )
                self.assertEqual((0, notice), (done.returncode, b"a.py:1" in done.stdout))


if __name__ == "__main__":
    unittest.main()
