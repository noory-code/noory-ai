"""started_cards.py lists the cards in progress across fetched branches for a take-over."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

STAGE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from git_test_config import isolate_git_config  # noqa: E402

isolate_git_config()

SCRIPT = STAGE / "scripts" / "started_cards.py"
TEMPLATE_ROOT = STAGE / "templates" / "v4" / "project-stage"
CURRENT = ".stage/work/current"
ARCHIVE = ".stage/official/work/archive/items"
CHECKS = ".stage/state/checks"


def git(root: Path, *args: str, when: int = 0) -> str:
    env = dict(os.environ)
    if when:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = f"{when} +0000"
    proc = subprocess.run(
        ["git", *args],
        cwd=str(root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    if proc.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {proc.stderr}")
    return proc.stdout


class StartedCardsTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        stage = self.root / ".stage"
        shutil.copytree(TEMPLATE_ROOT, stage)
        (stage / "settings.jsonc").unlink()
        (stage / "settings.json").write_text(json.dumps({"schema_version": 5}), encoding="utf-8")
        git(self.root, "init", "-q", "-b", "main")
        self.clock = 1_700_000_000
        self.commit("init")

    def commit(self, message: str) -> None:
        self.clock += 60
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", message, when=self.clock)

    def card(self, item: str, status: str = "active", next_action: str = "", root: str = CURRENT) -> None:
        path = self.root / root / item / "_story.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"---\nid: {item}\ntitle: 카드 {item}\nstatus: {status}\nverification: pending\n"
            f"review: pending\nscope: src/\n---\n\n# {item}\n\n## Next action\n\n{next_action}\n\n"
            "## Progress\n",
            encoding="utf-8",
        )

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--project-root", str(self.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def branch(self, name: str) -> None:
        git(self.root, "checkout", "-q", "-b", name, "main")

    def test_a_card_started_on_an_unmerged_branch_is_listed_from_a_detached_head(self) -> None:
        self.branch("work")
        self.card("W-00000001")
        self.commit("start")
        git(self.root, "checkout", "-q", "--detach", "main")

        proc = self.run_script()

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("Base: main", proc.stdout)
        self.assertIn("## Cards in progress: 1", proc.stdout)
        self.assertIn("- W-00000001 카드 W-00000001", proc.stdout)
        self.assertIn("status: active, verification: pending, review: pending", proc.stdout)
        self.assertIn(f"read: `{CURRENT}/W-00000001/_story.md` on `work`", proc.stdout)
        self.assertIn("next action: (empty)", proc.stdout)
        self.assertIn(f"Project tag: stage-project:{self.root.name}", proc.stdout)

    def test_the_output_names_the_role_tags_and_the_earlier_ones(self) -> None:
        """DE-00000103: a new PO session also finds sessions tagged before that decision."""
        lines = self.run_script().stdout.splitlines()

        self.assertEqual(
            "Role tags: stage-role:po on the PO session; stage-role:<plan|pm|verify|research> and "
            "stage-po:<PO session id> on each session it creates",
            lines[2],
        )
        self.assertEqual(
            "Earlier tags: stage-orchestrator (a PO session), stage-main-session:<id> (a session "
            "under the PO session <id>)",
            lines[3],
        )

    def test_the_project_tag_is_the_owner_and_name_of_the_remote(self) -> None:
        for url in (
            "https://github.com/acme/widgets.git",
            "https://github.com/acme/widgets",
            "git@github.com:acme/widgets.git",
        ):
            with self.subTest(url=url):
                if "origin" in git(self.root, "remote"):
                    git(self.root, "remote", "remove", "origin")
                git(self.root, "remote", "add", "origin", url)

                self.assertIn("Project tag: stage-project:acme/widgets\n", self.run_script().stdout)

    def test_a_card_the_base_branch_archived_is_dropped_from_a_stale_branch(self) -> None:
        self.branch("stale")
        self.card("W-00000001")
        self.commit("start")
        git(self.root, "checkout", "-q", "main")
        self.card("W-00000001", status="archived", root=ARCHIVE)
        self.commit("squash-merged and archived")

        proc = self.run_script()

        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("## Cards in progress: 0", proc.stdout)
        self.assertNotIn("W-00000001", proc.stdout)

    def test_the_copy_edited_last_is_the_one_to_read(self) -> None:
        self.branch("work")
        self.card("W-00000001")
        self.commit("start")
        git(self.root, "checkout", "-q", "-b", "zz-po", "work")
        self.card("W-00000001", next_action="- Waiting on user: pick A or B\n- Close after the answer")
        self.commit("record the report")
        git(self.root, "checkout", "-q", "work")
        (self.root / "code.txt").write_text("later code\n", encoding="utf-8")
        self.commit("code only")
        git(self.root, "checkout", "-q", "--detach", "main")

        out = self.run_script().stdout

        self.assertIn("on `zz-po`", out)
        self.assertIn("other copies: `work`", out)
        self.assertIn("## Waiting in the records: 1", out)
        self.assertIn("- W-00000001: Waiting on user: pick A or B", out)
        self.assertEqual(1, out.count("pick A or B"))
        self.assertIn("next action: - Close after the answer", out)

    def check_file(self, item: str, name: str, line: str) -> None:
        path = self.root / CHECKS / item / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(line + "\n", encoding="utf-8")

    def test_check_files_on_fetched_branches_are_listed_beside_the_waiting_lines(self) -> None:
        """W-00000458: a device session writes a check file and leaves the card alone."""
        self.card("W-00000001", next_action="- Waiting on user: run it on Windows (criterion 2)")
        self.commit("merge with the card open")
        self.branch("device-windows")
        self.check_file(
            "W-00000001", "2-windows-20261212T031500Z.md",
            "- Checked 2026-12-12 on Windows 11 at abc1234: 2 — held; run — 3 passed",
        )
        self.commit("windows check")
        self.branch("device-mac")
        self.check_file(
            "W-00000001", "1-macos-20261212T040000Z.md",
            "- Checked 2026-12-12 on macOS 27 at abc1234: 1 — held; run — 3 passed",
        )
        self.commit("mac check")
        git(self.root, "checkout", "-q", "main")

        out = self.run_script().stdout

        # The waiting line is printed as before.
        self.assertIn("## Waiting in the records: 1", out)
        self.assertIn("- W-00000001: Waiting on user: run it on Windows (criterion 2)", out)
        self.assertIn("## Checks recorded, not on the card yet: 2", out)
        self.assertIn(
            "- W-00000001: - Checked 2026-12-12 on macOS 27 at abc1234: 1 — held; run — 3 passed "
            f"(`{CHECKS}/W-00000001/1-macos-20261212T040000Z.md` on `device-mac`)",
            out,
        )
        self.assertIn(
            "- W-00000001: - Checked 2026-12-12 on Windows 11 at abc1234: 2 — held; run — 3 passed "
            f"(`{CHECKS}/W-00000001/2-windows-20261212T031500Z.md` on `device-windows`)",
            out,
        )

    def test_a_check_file_on_several_refs_is_listed_once_and_none_is_a_zero(self) -> None:
        self.assertIn("## Checks recorded, not on the card yet: 0\n", self.run_script().stdout)

        self.card("W-00000001")
        self.check_file("W-00000001", "1-macos-20261212T040000Z.md", "- Checked 2026-12-12 on macOS: 1 — held")
        self.commit("the device session's pull request was merged")
        self.branch("later")
        (self.root / "code.txt").write_text("code\n", encoding="utf-8")
        self.commit("code")

        out = self.run_script().stdout

        self.assertIn("## Checks recorded, not on the card yet: 1", out)
        self.assertEqual(1, out.count("1-macos-20261212T040000Z.md"))

    def test_blocked_cards_open_decisions_and_questions_are_waiting(self) -> None:
        self.card("W-00000001", status="blocked", next_action="Ask which venue")
        stage = self.root / ".stage"
        (stage / "decisions/pending/DE-00000001.md").write_text(
            "---\nid: DE-00000001\nstatus: open\n---\n", encoding="utf-8"
        )
        (stage / "decisions/pending/DE-00000002.md").write_text(
            "---\nid: DE-00000002\nstatus: decided\n---\n", encoding="utf-8"
        )
        (stage / "state/questions").mkdir(parents=True, exist_ok=True)
        (stage / "state/questions/Q-00000001.md").write_text(
            "---\nid: Q-00000001\ntitle: Which host\n---\n", encoding="utf-8"
        )
        self.commit("records")

        out = self.run_script().stdout

        self.assertIn("- W-00000001 is `blocked`: Ask which venue", out)
        self.assertIn("- decision DE-00000001 (open): .stage/decisions/pending/DE-00000001.md", out)
        self.assertNotIn("DE-00000002", out)
        self.assertIn("- question Q-00000001 Which host: .stage/state/questions/Q-00000001.md", out)
        self.assertIn("## Waiting in the records: 3", out)

    def test_open_observations_are_listed_apart_from_what_waits(self) -> None:
        folder = self.root / ".stage/state/observations"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "O-00000001.md").write_text(
            "---\nid: O-00000001\ntitle: 후속 후보가 남아 있다\n---\n", encoding="utf-8"
        )
        self.commit("observe")

        out = self.run_script().stdout

        self.assertIn("## Open observations: 1", out)
        self.assertIn(
            "- O-00000001 후속 후보가 남아 있다: .stage/state/observations/O-00000001.md", out
        )
        self.assertIn("## Waiting in the records: 0", out)

    def test_sessions_that_committed_card_records_are_listed_newest_first(self) -> None:
        self.card("W-00000001", status="ready", root=".stage/work/planned")
        self.commit("register W-00000001\n\nClaude-Session: https://claude.ai/code/session_0000000000earlier")
        self.branch("conduct")
        self.card("W-00000002")
        self.commit("start W-00000002\n\nClaude-Session: https://claude.ai/code/session_00000000000later")
        (self.root / "code.txt").write_text("code\n", encoding="utf-8")
        self.commit("code only\n\nClaude-Session: https://claude.ai/code/session_000000000000work")
        git(self.root, "checkout", "-q", "--detach", "main")

        out = self.run_script().stdout

        self.assertIn("## Sessions that committed card records: 2", out)
        later = out.index("- session_00000000000later: ")
        earlier = out.index("- session_0000000000earlier: ")
        self.assertLess(later, earlier)
        self.assertIn("start W-00000002", out[later:earlier])
        self.assertNotIn("session_000000000000work", out)

    def test_no_session_is_listed_when_no_commit_names_one(self) -> None:
        self.card("W-00000001")
        self.commit("start")

        self.assertIn("## Sessions that committed card records: 0", self.run_script().stdout)

    def test_a_planned_card_is_not_in_progress(self) -> None:
        self.card("W-00000001", status="ready", root=".stage/work/planned")
        self.commit("plan")

        self.assertIn("## Cards in progress: 0", self.run_script().stdout)

    def test_a_missing_base_ref_is_an_error(self) -> None:
        proc = self.run_script("--base", "origin/nowhere")

        self.assertEqual(2, proc.returncode)
        self.assertIn("pass --base <ref>", proc.stderr)

    def merge(self, branch: str) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ, GIT_AUTHOR_DATE="1700009000 +0000", GIT_COMMITTER_DATE="1700009000 +0000")
        return subprocess.run(
            ["git", "merge", "--no-edit", "-q", branch],
            cwd=str(self.root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )

    def test_two_device_branches_that_each_wrote_a_check_file_merge_without_a_conflict(self) -> None:
        """W-00000458: two device sessions record different criteria of one card."""
        self.card("W-00000001", next_action="- Waiting on user: Windows (2)\n- Waiting on user: Mac (1)")
        self.commit("merge with the card open")
        windows = "- Checked 2026-12-12 on Windows 11 at abc1234: 2 — held; run — 3 passed"
        mac = "- Checked 2026-12-12 on macOS 27 at abc1234: 1 — held; run — 3 passed"
        self.branch("device-windows")
        self.check_file("W-00000001", "2-windows-20261212T031500Z.md", windows)
        self.commit("windows check")
        self.branch("device-mac")
        self.check_file("W-00000001", "1-macos-20261212T040000Z.md", mac)
        self.commit("mac check")
        git(self.root, "checkout", "-q", "main")
        card_before = (self.root / CURRENT / "W-00000001/_story.md").read_bytes()

        first = self.merge("device-windows")
        second = self.merge("device-mac")

        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        self.assertEqual(0, second.returncode, second.stdout + second.stderr)
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        folder = self.root / CHECKS / "W-00000001"
        self.assertEqual(
            {"1-macos-20261212T040000Z.md": mac + "\n", "2-windows-20261212T031500Z.md": windows + "\n"},
            {path.name: path.read_text(encoding="utf-8") for path in folder.iterdir()},
        )
        self.assertEqual(card_before, (self.root / CURRENT / "W-00000001/_story.md").read_bytes())

    def test_two_device_branches_that_each_wrote_on_the_card_conflict(self) -> None:
        """The earlier procedure, kept as the contrast the test above is measured against."""
        self.card("W-00000001")
        self.commit("merge with the card open")
        card = self.root / CURRENT / "W-00000001/_story.md"
        base = card.read_text(encoding="utf-8")
        for branch, line in (("device-windows", "- Checked on Windows: 2"), ("device-mac", "- Checked on macOS: 1")):
            self.branch(branch)
            card.write_text(base + line + "\n", encoding="utf-8")
            self.commit(branch)
        git(self.root, "checkout", "-q", "main")

        self.assertEqual(0, self.merge("device-windows").returncode)
        second = self.merge("device-mac")

        self.assertNotEqual(0, second.returncode)
        self.assertIn("CONFLICT", second.stdout + second.stderr)


if __name__ == "__main__":
    unittest.main()
