from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CLI = Path(__file__).resolve().parents[1] / "init_stage.py"
RUNTIME_IGNORE_ENTRY = ".stage/.runtime/"
UNION_MERGE_ENTRY = ".stage/official/**/archive/index.md merge=union"
DECISION_INDEX_MERGE_ENTRY = ".stage/decisions/index.md merge=union"
BOTH_ENTRIES = f"{UNION_MERGE_ENTRY}\n{DECISION_INDEX_MERGE_ENTRY}\n".encode()


def run(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), "--project-root", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


class InitStageGitignoreTest(unittest.TestCase):
    def make(self, git_kind: str = "directory") -> tuple[tempfile.TemporaryDirectory, Path]:
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name)
        if git_kind == "directory":
            (root / ".git").mkdir()
        elif git_kind == "file":
            (root / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
        return tmp, root

    def test_creates_gitignore_in_git_repository(self):
        tmp, root = self.make()
        with tmp:
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitignore").read_bytes()

        self.assertEqual(f"{RUNTIME_IGNORE_ENTRY}\n".encode(), content)
        self.assertIn("created .gitignore", result.stdout)

    def test_appends_entry_and_preserves_existing_content(self):
        tmp, root = self.make()
        with tmp:
            original = b"build/\r\n*.log\r\n"
            (root / ".gitignore").write_bytes(original)
            result = run(root, "--force")
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitignore").read_bytes()

        self.assertEqual(original + f"{RUNTIME_IGNORE_ENTRY}\n".encode(), content)
        self.assertIn("appended", result.stdout)

    def test_existing_entry_without_trailing_slash_is_unchanged(self):
        tmp, root = self.make()
        with tmp:
            original = b"build/\n  .stage/.runtime  \n"
            (root / ".gitignore").write_bytes(original)
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitignore").read_bytes()

        self.assertEqual(original, content)
        self.assertEqual(1, content.count(b".stage/.runtime"))
        self.assertIn("preserved existing", result.stdout)

    def test_appends_cleanly_after_line_without_trailing_newline(self):
        tmp, root = self.make()
        with tmp:
            original = b"build/"
            (root / ".gitignore").write_bytes(original)
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitignore").read_bytes()

        self.assertEqual(original + f"\n{RUNTIME_IGNORE_ENTRY}\n".encode(), content)

    def test_git_file_is_treated_as_git_repository(self):
        tmp, root = self.make(git_kind="file")
        with tmp:
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitignore").read_text(encoding="utf-8")

        self.assertEqual(f"{RUNTIME_IGNORE_ENTRY}\n", content)

    def test_non_git_directory_does_not_get_gitignore(self):
        tmp, root = self.make(git_kind="none")
        with tmp:
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            gitignore_exists = (root / ".gitignore").exists()

        self.assertFalse(gitignore_exists)
        self.assertIn("skipped (not a git repository)", result.stdout)

    def test_commented_entry_does_not_count_as_present(self):
        tmp, root = self.make()
        with tmp:
            original = b"# .stage/.runtime/\n"
            (root / ".gitignore").write_bytes(original)
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitignore").read_bytes()

        self.assertEqual(original + f"{RUNTIME_IGNORE_ENTRY}\n".encode(), content)

    def test_new_project_gets_commented_jsonc_settings(self):
        tmp, root = self.make()
        with tmp:
            result = run(root, "--language", "ko")
            self.assertEqual(0, result.returncode, result.stderr)
            settings_path = root / ".stage" / "settings.jsonc"
            settings_text = settings_path.read_text(encoding="utf-8")
            self.assertTrue(settings_path.is_file())
            self.assertFalse((root / ".stage" / "settings.json").exists())

        self.assertTrue(settings_path.name.endswith(".jsonc"))
        self.assertIn("//", settings_text)
        self.assertIn('"language": "ko"', settings_text)

    def test_new_project_gets_closed_record_archives_and_routes(self):
        tmp, root = self.make()
        with tmp:
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            stage_root = root / ".stage"
            archive_roots = (
                stage_root / "official" / "decisions" / "archive",
                stage_root / "official" / "proposals" / "archive",
                stage_root / "official" / "state" / "archive",
            )
            for archive_root in archive_roots:
                with self.subTest(archive_root=archive_root):
                    self.assertTrue((archive_root / "README.md").is_file())
                    self.assertTrue((archive_root / "index.md").is_file())

            index = (stage_root / "index.md").read_text(encoding="utf-8")

        for route in (
            "`official/decisions/archive/`",
            "`official/proposals/archive/`",
            "`official/state/archive/`",
        ):
            with self.subTest(route=route):
                self.assertIn(route, index)


    def test_new_project_gets_no_work_list_files(self):
        tmp, root = self.make()
        with tmp:
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            present = [
                relative
                for relative in ("work/active.md", "work/review.md", "work/planned/index.md")
                if (root / ".stage" / relative).exists()
            ]

        self.assertEqual([], present)


class InitStageGitattributesTest(unittest.TestCase):
    def make(self) -> tuple[tempfile.TemporaryDirectory, Path]:
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name)
        (root / ".git").mkdir()
        return tmp, root

    def test_creates_gitattributes_with_both_union_entries(self):
        tmp, root = self.make()
        with tmp:
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitattributes").read_bytes()

        self.assertEqual(BOTH_ENTRIES, content)
        self.assertIn("created .gitattributes", result.stdout)

    def test_appends_entry_and_preserves_existing_content(self):
        tmp, root = self.make()
        with tmp:
            original = b"*.png binary"
            (root / ".gitattributes").write_bytes(original)
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitattributes").read_bytes()

        self.assertEqual(original + b"\n" + BOTH_ENTRIES, content)

    def test_a_project_initialized_before_the_decision_entry_gains_only_that_entry(self):
        tmp, root = self.make()
        with tmp:
            original = f"{UNION_MERGE_ENTRY}\n".encode()
            (root / ".gitattributes").write_bytes(original)
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitattributes").read_bytes()

        self.assertEqual(BOTH_ENTRIES, content)
        self.assertIn("preserved existing .stage/official/**/archive/index.md entry", result.stdout)
        self.assertIn(f"appended {DECISION_INDEX_MERGE_ENTRY} to .gitattributes", result.stdout)

    def test_rerun_keeps_one_entry(self):
        tmp, root = self.make()
        with tmp:
            run(root)
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            content = (root / ".gitattributes").read_bytes()

        self.assertEqual(BOTH_ENTRIES, content)
        self.assertIn("preserved existing", result.stdout)
        self.assertNotIn("appended", result.stdout)

    def test_non_git_directory_does_not_get_gitattributes(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            exists = (root / ".gitattributes").exists()

        self.assertFalse(exists)

    def test_git_applies_union_to_the_archive_indexes_and_the_pending_decision_index(self):
        tmp, root = self.make()
        with tmp:
            shutil.rmtree(root / ".git")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            result = run(root)
            self.assertEqual(0, result.returncode, result.stderr)
            checked = subprocess.run(
                [
                    "git",
                    "check-attr",
                    "merge",
                    "--",
                    ".stage/official/work/archive/index.md",
                    ".stage/official/decisions/archive/index.md",
                    ".stage/decisions/index.md",
                    ".stage/official/decisions/index.md",
                ],
                cwd=root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=True,
            ).stdout

        self.assertIn(".stage/official/work/archive/index.md: merge: union", checked)
        self.assertIn(".stage/official/decisions/archive/index.md: merge: union", checked)
        self.assertIn(".stage/decisions/index.md: merge: union", checked)
        # The official decision index keeps hand-written rows that promotion changes.
        self.assertIn(".stage/official/decisions/index.md: merge: unspecified", checked)


if __name__ == "__main__":
    unittest.main()
