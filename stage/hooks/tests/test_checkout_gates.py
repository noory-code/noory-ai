"""The registration and commit gates judge a call by the checkout it lands in."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch


HOOK_ROOT = Path(__file__).resolve().parents[1]
if str(HOOK_ROOT) not in sys.path:
    sys.path.insert(0, str(HOOK_ROOT))

import stage_guard  # noqa: E402
import stage_shell  # noqa: E402


CARD = (
    "---\nid: W-00000001\ntitle: Open card\nstatus: active\nverification: pending\n"
    "retrospective: pending\npromotion: pending\nscope: '*'\n---\n"
)


@contextmanager
def unresolvable_names():
    """Python 3.9 on Windows raises for a name with a character that no file there can have."""

    def refusing(original):
        def resolve(path, *args, **kwargs):
            if re.search(r'[*?<>"|]', os.fspath(path)):
                raise OSError(22, "The filename, directory name is incorrect", str(path))
            return original(path, *args, **kwargs)

        return resolve

    with patch.object(Path, "resolve", refusing(Path.resolve)), \
            patch.object(os.path, "realpath", refusing(os.path.realpath)):
        yield


class CheckoutGateTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.repository("project")
        self.other = self.repository("other")
        self.stage(self.root, card=False)

    def git(self, cwd: Path, *args: str) -> None:
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
             "-c", "protocol.file.allow=always", *args],
            cwd=cwd, check=True, capture_output=True, stdin=subprocess.DEVNULL, timeout=60,
        )

    def repository(self, name: str) -> Path:
        path = self.base / name
        path.mkdir(parents=True)
        self.git(path, "init", "-q", "-b", "main")
        (path / "app.py").write_text("x\n", encoding="utf-8")
        self.git(path, "add", "-A")
        self.git(path, "commit", "-qm", "base")
        (path / "app.py").write_text("y\n", encoding="utf-8")
        self.git(path, "add", "app.py")
        return path

    def stage(self, root: Path, card: bool) -> None:
        folder = root / ".stage" / "work" / "current" / "W-00000001"
        folder.mkdir(parents=True, exist_ok=True)
        (root / ".stage" / "settings.json").write_text('{"schema_version": 5}\n', encoding="utf-8")
        if card:
            (folder / "_story.md").write_text(CARD, encoding="utf-8")

    def call(self, command: str, tool: str = "Bash", cwd: Path | None = None) -> dict:
        tool_input = (
            {"command": command} if tool == "Bash" else {"file_path": command, "content": "x"}
        )
        with patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(self.root)}):
            result = stage_guard.handle_event(
                "pre-tool-use",
                {"tool_name": tool, "cwd": str(cwd or self.root), "tool_input": tool_input},
            )
        return result.get("hookSpecificOutput", {})

    def reason(self, command: str, tool: str = "Bash", cwd: Path | None = None) -> str:
        return self.call(command, tool, cwd).get("permissionDecisionReason", "")

    def test_without_a_card_project_writes_and_commits_are_refused(self) -> None:
        for command in (
            "git commit -m x",
            "git add app.py && git commit -m x",
            f"cd {self.other} && cd {self.root} && git commit -m x",
            f"git -C {self.root} commit -m x",
            'cd "$STAGE_TEST_UNSET" && git commit -m x',
            f"cd {self.other} && git commit -m x; cd {self.root} && git commit -m x",
        ):
            with self.subTest(command=command):
                self.assertIn("commit gate", self.reason(command))
        for command in ("echo x > app.py", "cd src; echo x > $NAME/../a.py || rm app.py"):
            with self.subTest(command=command):
                self.assertIn("registration gate", self.reason(command))
        self.assertIn("registration gate", self.reason("app.py", "Write"))

    def test_a_commit_in_another_repository_is_not_judged(self) -> None:
        for command in (
            f"cd {self.other} && git add app.py && git commit -m x",
            f"git -C {self.other} commit -m x",
            f"W={self.other}; git -C $W commit -m x",
            f"(cd {self.other} && git commit -m x)",
            f'for t in a b; do git -C "{self.base}/clones/$t" commit -m x; done',
        ):
            with self.subTest(command=command):
                self.assertEqual("", self.reason(command))
        self.assertEqual("", self.reason("git commit -m x", cwd=self.other))

    def test_a_cd_that_may_not_run_leaves_the_commit_in_the_project(self) -> None:
        for command in (
            f"false && cd {self.other}; git commit -m x",
            "cd ../missing || git commit -m x",
            "cd ../missing; git commit -m x",
            f"true || cd {self.other}; git commit -m x",
        ):
            with self.subTest(command=command):
                self.assertIn("commit gate", self.reason(command))

    def test_each_checkout_is_judged_by_the_files_its_own_git_commands_name(self) -> None:
        self.git(self.root, "reset", "-q", "--hard")
        self.git(self.root, "add", ".stage/settings.json")
        for command in (
            f"git -C {self.other} add app.py && git commit -m x",
            f"git -C {self.other} commit -am x && git commit -m x",
            f"git -C {self.other} commit -m x app.py; git commit -m x",
        ):
            with self.subTest(command=command):
                self.assertEqual("", self.reason(command))
        (self.root / "app.py").write_text("z\n", encoding="utf-8")
        command = f"git -C {self.other} commit -m x && git add app.py && git commit -m x"
        self.assertIn("commit gate", self.reason(command))

    def test_git_paths_start_at_the_folder_the_command_runs_in(self) -> None:
        self.git(self.root, "commit", "-qm", "base")
        (self.root / "app.py").write_text("z\n", encoding="utf-8")
        (self.root / "src").mkdir()
        for command in (
            "git -C src add ../app.py && git commit -m x",
            "git -C src commit -m x -- ../app.py",
            "cd src && git add ../app.py && git commit -m x",
            "cd src; git add ../app.py; git commit -m x",
            "git -C src add .. && git commit -m x",
            "git -C .stage add :/app.py && git commit -m x",
            "git -C .stage add -A && git commit -m x",
            'git -C .stage add "$F" && git commit -m x',
            f"git -C .stage add {self.root}/app.py && git commit -m x",
            "git commit -m x .",
            "git stage app.py && git commit -m x",
            "git add src/new.py && git commit -m x -- src",
            "git add --pathspec-from-file=list && git commit -m x",
        ):
            with self.subTest(command=command):
                self.assertIn("commit gate", self.reason(command))
        for command in (
            "git -C .stage add settings.json && git commit -m x",
            "git -C .stage add . && git commit -m x",
            "cd .stage && git add -A . && git commit -m x",
            "git -C src add ../.stage/settings.json && git commit -m x",
        ):
            with self.subTest(command=command):
                self.assertEqual("", self.reason(command))

    def test_a_path_the_platform_cannot_resolve_is_still_judged(self) -> None:
        root, other = self.root.as_posix(), self.other.as_posix()
        calls = (
            ("rm src/*/a.py", "registration gate"),
            (f"rm {root}/src/*/a.py", "registration gate"),
            (f"rm {root}/../project/s?c/a.py", "registration gate"),
            (f"rm -rf {root}/*/../.stage", ".stage"),
            (f"git -C '{root}/a*/b'$NAME commit -m x", "commit gate"),
            (f"git -C '{root}/a*' commit -m x", "commit gate"),
            (f"git add '{root}/s?c/*.py' app.py && git commit -m x", "commit gate"),
            (f"rm {other}/*/a.py", ""),
            (f"git -C '{other}/a*/b'$NAME commit -m x", ""),
        )
        settings = self.root / ".stage/settings.json"
        for purposes in ("", "docs/*/purposes.md"):
            settings.write_text(
                json.dumps({"schema_version": 5, "purposes": purposes}), encoding="utf-8"
            )
            for windows in (os.name == "nt", True):
                with unresolvable_names(), \
                        patch.object(stage_shell, "BACKSLASH_IS_LITERAL", windows):
                    for command, expected in calls:
                        with self.subTest(command=command, purposes=purposes, windows=windows):
                            reason = self.reason(command)
                            seen = (reason, stage_shell.shell_tokens(command))
                            self.assertEqual(bool(expected), bool(reason), seen)
                            self.assertIn(expected, reason, seen)
                    self.stage_context_is_given()

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_a_link_before_an_unresolvable_name_is_followed(self) -> None:
        settings = {"schema_version": 5, "governance": {"paths": ["src"]}}
        (self.root / ".stage/settings.json").write_text(json.dumps(settings), encoding="utf-8")
        (self.root / "src").mkdir()
        (self.root / "alias").symlink_to("src")
        (self.root / "docs").mkdir()
        with unresolvable_names():
            for command, refused in (
                ("rm alias/*/a.py", True),
                (f"rm {self.root}/alias/*/a.py", True),
                ("rm docs/*/../../alias/a.py", True),
                ("rm docs/*/a.py", False),
            ):
                with self.subTest(command=command):
                    self.assertEqual("registration gate" in self.reason(command), refused)

    def test_hook_code_resolves_paths_in_one_place(self) -> None:
        allowed = {"stage_runtime_paths.py": 2}  # the check of a `.stage` link refuses on an error
        for path in HOOK_ROOT.glob("*.py"):
            text = path.read_text(encoding="utf-8").replace("Path(__file__).resolve()", "")
            self.assertEqual(text.count(".resolve()"), allowed.get(path.name, 0), path.name)

    def test_git_is_known_by_its_windows_name_and_its_git_dir(self) -> None:
        project, other = self.root.as_posix(), self.other.as_posix()
        for command, refused in (
            ("git.exe commit -m x", True),
            ("git.exe add app.py && git.exe commit -m x", True),
            (f"git.exe -C {other} commit -m x", False),
            (f"git --git-dir={other}/.git --work-tree={other} commit -m x", False),
            (f"git --git-dir {other}/.git --work-tree {other} commit -m x", False),
            (f"D={other}; git --git-dir=$D/.git commit -m x", False),
            ("git --git-dir=.git --work-tree=. commit -m x", True),
            ("git --git-dir .git commit -m x", True),
            (f"cd {other} && git --git-dir={project}/.git --work-tree={project} commit -m x", True),
            (f"cd {other} && git --git-dir=../project/.git commit -m x", True),
            (f"git --git-dir=../project/.git -C {other} commit -m x", True),
            # A folder of Git's with another name is not placed, so it counts as the project's.
            (f"cd {other} && git --git-dir=$UNKNOWN commit -m x", True),
            (f"cd {other} && git --git-dir={other}/store commit -m x", True),
            (f"cd {other} && git --work-tree=. commit -m x", False),
        ):
            with self.subTest(command=command):
                self.assertEqual("commit gate" in self.reason(command), refused)

    def stage_context_is_given(self) -> None:
        with patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(self.root)}):
            result = stage_guard.handle_event("session-start", {"cwd": str(self.root)})
        self.assertIn("Stage context", json.dumps(result))

    def test_removing_a_link_to_another_checkout_changes_the_project(self) -> None:
        link = self.root / "link"
        if os.name == "nt":  # a junction needs no privilege
            import _winapi

            _winapi.CreateJunction(str(self.other), str(link))
        else:
            link.symlink_to(self.other, target_is_directory=True)
        for command in ("rm link", "rm -rf link"):
            with self.subTest(command=command):
                self.assertIn("registration gate", self.reason(command))
        self.assertEqual("", self.reason("echo x > link/a.py"))

    def test_writes_outside_the_project_pass(self) -> None:
        for command in (
            f"echo x > {self.other}/a.py",
            f"mkdir -p {self.base}/new && cd {self.base}/new && echo x > a.py",
            f'D={self.other}; for f in a b; do echo x > "$D/$f"; done',
            'echo x > "$STAGE_TEST_UNSET/key.txt"',
        ):
            with self.subTest(command=command):
                self.assertEqual("", self.reason(command))
        self.assertEqual("", self.reason(f"{self.other}/a.py", "Write"))

    def test_a_nested_checkout_is_judged_by_its_own_cards(self) -> None:
        nested = self.root / ".worktree" / "task"
        self.git(self.root, "worktree", "add", "-q", "-b", "task", str(nested))
        (nested / "app.py").write_text("z\n", encoding="utf-8")
        self.git(nested, "add", "app.py")
        calls = (
            ("cd .worktree/task && echo x > a.py", "Bash"),
            ("cd .worktree/task && git commit -m x", "Bash"),
            (".worktree/task/a.py", "Write"),
        )
        for command, tool in calls:
            with self.subTest(state="no stage folder", command=command):
                self.assertEqual("", self.reason(command, tool))
        self.stage(nested, card=False)
        for command, tool in calls:
            with self.subTest(state="no card", command=command):
                self.assertIn("gate violation", self.reason(command, tool))
        self.stage(nested, card=True)
        for command, tool in calls:
            with self.subTest(state="open card", command=command):
                self.assertEqual("", self.reason(command, tool))
        # The nested card does not cover the project's own files, nor the project's card the nested.
        self.assertIn("registration gate", self.reason("echo x > app.py"))
        (nested / ".stage/work/current/W-00000001/_story.md").unlink()
        self.stage(self.root, card=True)
        for command, tool in calls:
            with self.subTest(state="card in the project only", command=command):
                self.assertIn("gate violation", self.reason(command, tool))

    def test_work_in_a_nested_checkout_brings_the_context_of_its_card(self) -> None:
        nested = self.root / "nested"
        self.git(self.root, "clone", "-q", str(self.other), str(nested))
        self.stage(nested, card=True)
        for command, tool in (
            ("echo x > nested/app.py", "Bash"),
            ("git -C nested commit -am x", "Bash"),
            ("nested/app.py", "Write"),
        ):
            with self.subTest(command=command):
                shutil.rmtree(nested / ".stage/.runtime", ignore_errors=True)
                (nested / "app.py").write_text("z\n", encoding="utf-8")
                context = self.call(command, tool).get("additionalContext", "")
                self.assertIn("Scope for W-00000001", context)

    def test_a_submodule_is_part_of_the_project(self) -> None:
        self.git(self.root, "submodule", "add", "-q", str(self.other), "sub")
        self.assertIn("registration gate", self.reason("echo x > sub/app.py"))

    def test_a_concluded_merge_followed_by_a_push_passes(self) -> None:
        self.git(self.root, "commit", "-qm", "main change")
        self.git(self.root, "checkout", "-qb", "side", "HEAD~1")
        (self.root / "b.py").write_text("b\n", encoding="utf-8")
        self.git(self.root, "add", "b.py")
        self.git(self.root, "commit", "-qm", "side change")
        self.git(self.root, "merge", "--no-commit", "--no-ff", "main")

        self.assertEqual("", self.reason("git add -A && git commit -m merge && git push"))
        self.assertIn("commit gate", self.reason("git reset -q && git commit -am x"))

    # No way a shell quotes hides a write, a delete, or a commit from the gates.

    # How each shell deletes a folder, deletes a file, joins commands, says "It's", and names a
    # variable. `cmd` has no single quote.
    SHELLS = {
        "bash": ("rm -rf {}", "rm {}", " && ", '"It\'s"', "$NAME"),
        "PowerShell": ("Remove-Item -Recurse {}", "Remove-Item {}", "; ", '"It\'s"', "$NAME"),
        "cmd": ("rmdir /s /q {}", "del {}", " & ", "It's", "%NAME%"),
    }

    def operands(self, shell: str, folder: str) -> dict[str, str]:
        """A file of a folder, or the folder, in each shape."""

        bare = folder.rstrip("/")
        ending = bare + "/" if shell == "bash" else bare.replace("/", "\\") + "\\"
        name = f"{folder}O'Brien.py"
        return {
            "an apostrophe in the path": name if shell == "cmd" else f'"{name}"',
            "a quote after the last separator": f'"{ending}"',
            "a space in the path": f'"{folder}a b.py"',
            "a quoted pattern": f'"{folder}*.py"',
            "a variable after a quote": f'"{bare}"/{self.SHELLS[shell][4]}.py',
        }

    def commands(self, shell: str) -> list[tuple[str, str, str]]:
        """(the words of the refusal, the shape, the command)"""

        remove_folder, remove, then, its, variable = self.SHELLS[shell]
        rows = []
        for gate, call, plain in (
            ("registration gate", remove, "src/a.py"),
            (".stage/official", remove, ".stage/official/a.py"),
            ("deleting", remove_folder, ".stage"),
            ("commit gate", "git commit -m {}", "x"),
        ):
            folder = ".stage/official/" if "official" in gate else "src/"
            for shape, operand in self.operands(shell, folder).items():
                if gate == "deleting":  # beside the folder, and the folder itself
                    own = shape == "a quote after the last separator"
                    operand = operand.replace("src", ".stage") if own else f"{operand} .stage"
                command = call.format(operand)
                if gate == "commit gate":
                    command = f"git add {operand}{then}git commit -m x"
                rows.append((gate, shape, command))
            command, say = call.format(plain), f"echo {its} done"
            rows.append((gate, "an apostrophe after it", command + then + say))
            rows.append((gate, "an apostrophe before it", say + then + command))
            rows.append((gate, "apostrophes around it", say + then + command + then + say))
        rows.append(("commit gate", "an apostrophe in the message", f"git commit -m {its}"))
        rows.append(("commit gate", "a folder", f'git -C "src"{variable} commit -m x'))
        if shell == "PowerShell":
            rows += [
                ("deleting", "two such quotes",
                 r'Remove-Item "C:\x\"; Remove-Item -Recurse ".stage\"'),
                ("commit gate", "such a quote in the message", r'git commit -m "see C:\x\"'),
            ]
        return rows

    def test_no_shape_of_a_command_passes_a_gate(self) -> None:
        (self.root / "src").mkdir()
        for name in ("a.py", "O'Brien.py", "a b.py"):
            (self.root / "src" / name).write_text("x\n", encoding="utf-8")
        # `cmd` runs these. Read with the quotes of every other shell, one word holds the command.
        unseen = {("cmd", gate, "apostrophes around it")
                  for gate in ("registration gate", ".stage/official", "deleting")}
        for windows, shells in ((False, ("bash",)), (True, tuple(self.SHELLS))):
            for shell in shells:
                for gate, shape, command in self.commands(shell):
                    self.git(self.root, *(("reset", "-q") if "git add" in command
                                          else ("add", "app.py")))
                    with self.subTest(shell=shell, windows=windows, shape=shape, command=command):
                        with patch.object(stage_shell, "BACKSLASH_IS_LITERAL", windows):
                            reason = self.reason(command).lower()
                            words = stage_shell.shell_readings(command)
                            words = [stage_shell.shell_tokens(reading) for reading in words]
                        self.assertEqual((shell, gate, shape) not in unseen, gate in reason,
                                         (reason, words))

    def test_lines_before_a_quote_that_nothing_closes_are_judged(self) -> None:
        # `bash -c` runs them before it stops at the quote.
        for command, gate in (
            ("git commit -m x\necho It's", "commit gate"),
            ("rm app.py\necho \"It is", "registration gate"),
            ("rm -rf .stage\necho It's", "deleting"),
        ):
            with self.subTest(command=command):
                self.assertIn(gate, self.reason(command).lower())


if __name__ == "__main__":
    unittest.main()
