"""Pin what merging the base branch into a pull request's branch does to the union files.

`operations/cloud-execution.md`, "Merge a pull request", has the PO session run
`git merge origin/<base branch>` on the pull request's branch before every merge (W-00000459).
Two pull requests that each add a `CHANGELOG.md` line and an archive index row are the shape
GitHub's merge button refused: the button ignores `merge=union`, so the second pull request
conflicts in both files. Git merges the same two branches without stopping, and the pull
request's branch then holds the base branch, so nothing is left to merge by content.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from git_test_config import isolate_git_config  # noqa: E402

isolate_git_config()

# The two rules the repository root's `.gitattributes` carries.
UNION_RULES = "CHANGELOG.md merge=union\n.stage/official/**/archive/index.md merge=union\n"
# What the merge button does with the same files: a plain three-way text merge.
BUTTON_RULES = "CHANGELOG.md merge=text\n.stage/official/**/archive/index.md merge=text\n"
CHANGELOG = Path("stage") / "CHANGELOG.md"
INDEX = Path(".stage") / "official" / "work" / "archive" / "index.md"
BASE_CHANGELOG = "# Changelog\n\n## Unreleased\n\n- Queued.\n\n## 0.1.0\n\n- Previous release.\n"
BASE_INDEX = "# Archive\n\n| Work | Title |\n|---|---|\n| W-00000001 | first |\n"


def git(repository: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=repository,
        check=check,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


class MergeBeforeButtonTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.repository = Path(temporary_directory.name) / "repository"
        self.repository.mkdir()
        git(self.repository, "init", "-q", "-b", "main")
        # Merges in this test must not depend on the platform's line-ending conversion.
        git(self.repository, "config", "core.autocrlf", "false")
        (self.repository / ".gitattributes").write_text(UNION_RULES, encoding="utf-8")
        self.write(CHANGELOG, BASE_CHANGELOG)
        self.write(INDEX, BASE_INDEX)
        git(self.repository, "add", "-A")
        git(self.repository, "commit", "-q", "-m", "base")
        for name in ("first", "second"):
            self.add_card(name)
        # The first pull request is merged; the second is the one the button refused.
        git(self.repository, "checkout", "-q", "main")
        git(self.repository, "merge", "-q", "--no-ff", "--no-edit", "first")

    def write(self, path: Path, text: str) -> None:
        target = self.repository / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))

    def read(self, path: Path) -> str:
        return (self.repository / path).read_bytes().decode("utf-8")

    def add_card(self, name: str) -> None:
        """A card branch: one line first under `## Unreleased`, one row at the index's end."""

        git(self.repository, "checkout", "-q", "-b", name, "main")
        self.write(
            CHANGELOG,
            BASE_CHANGELOG.replace("## Unreleased\n\n", f"## Unreleased\n\n- Card {name}.\n", 1),
        )
        self.write(INDEX, f"{BASE_INDEX}| W-{name} | card {name} |\n")
        git(self.repository, "commit", "-q", "-am", f"card {name}")

    def button_merge(self) -> subprocess.CompletedProcess[str]:
        """Merge `second` into a copy of `main` the way the button does, and leave no trace."""

        attributes = self.repository / ".git" / "info" / "attributes"
        attributes.parent.mkdir(parents=True, exist_ok=True)
        attributes.write_text(BUTTON_RULES, encoding="utf-8")
        try:
            git(self.repository, "checkout", "-q", "-B", "button", "main")
            merge = git(self.repository, "merge", "--no-ff", "--no-edit", "second", check=False)
            if merge.returncode != 0:
                git(self.repository, "merge", "--abort")
            return merge
        finally:
            attributes.unlink()

    def test_the_button_refuses_the_second_pull_request_as_it_stands(self) -> None:
        merge = self.button_merge()

        self.assertNotEqual(0, merge.returncode)
        self.assertIn(f"Merge conflict in {CHANGELOG.as_posix()}", merge.stdout)
        self.assertIn(f"Merge conflict in {INDEX.as_posix()}", merge.stdout)

    def test_merging_the_base_branch_first_needs_no_line_edited(self) -> None:
        git(self.repository, "checkout", "-q", "second")
        merge = git(self.repository, "merge", "--no-edit", "main", check=False)

        self.assertEqual(0, merge.returncode, merge.stdout + merge.stderr)
        self.assertEqual("", git(self.repository, "status", "--porcelain").stdout)
        self.assertEqual(
            "# Changelog\n\n## Unreleased\n\n- Card second.\n- Card first.\n- Queued.\n\n"
            "## 0.1.0\n\n- Previous release.\n",
            self.read(CHANGELOG),
        )
        self.assertEqual(
            f"{BASE_INDEX}| W-second | card second |\n| W-first | card first |\n",
            self.read(INDEX),
        )

        # The pull request's branch now holds the base branch, so the button merges it.
        ancestor = git(self.repository, "merge-base", "--is-ancestor", "main", "second", check=False)
        self.assertEqual(0, ancestor.returncode)
        button = self.button_merge()
        self.assertEqual(0, button.returncode, button.stdout + button.stderr)
        self.assertEqual("", git(self.repository, "diff", "second", "button").stdout)


if __name__ == "__main__":
    unittest.main()
