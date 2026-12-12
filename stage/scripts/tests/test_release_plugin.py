from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from git_test_config import isolate_git_config  # noqa: E402

isolate_git_config()

CLI_PATH = Path(__file__).resolve().parents[1] / "release_plugin.py"


class ReleasePluginCliTest(unittest.TestCase):
    def make_repository(
        self,
        *,
        unreleased_body: str = "- Ship the queued Stage changes.\n",
        changelog_version: str = "0.54.4",
        claude_version: str = "0.54.4",
        codex_version: str = "0.54.4",
    ) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary_directory = tempfile.TemporaryDirectory()
        repository_root = Path(temporary_directory.name)
        plugin_root = repository_root / "stage"
        (plugin_root / ".claude-plugin").mkdir(parents=True)
        (plugin_root / ".codex-plugin").mkdir(parents=True)
        (plugin_root / "CHANGELOG.md").write_text(
            (
                "# Changelog\n\n"
                "## Unreleased\n\n"
                f"{unreleased_body}"
                f"\n## {changelog_version} — 2026-07-28\n\n"
                "- Previous release.\n"
            ),
            encoding="utf-8",
        )
        self.write_manifest(
            plugin_root / ".claude-plugin/plugin.json",
            claude_version,
        )
        self.write_manifest(
            plugin_root / ".codex-plugin/plugin.json",
            codex_version,
        )
        return temporary_directory, repository_root

    @staticmethod
    def write_manifest(path: Path, version: str) -> None:
        path.write_text(
            json.dumps({"name": "stage", "version": version}, indent=2) + "\n",
            encoding="utf-8",
        )

    @staticmethod
    def snapshot_plugin(repository_root: Path) -> dict[str, str]:
        plugin_root = repository_root / "stage"
        relative_paths = (
            "CHANGELOG.md",
            ".claude-plugin/plugin.json",
            ".codex-plugin/plugin.json",
        )
        return {
            relative_path: (plugin_root / relative_path).read_text(encoding="utf-8")
            for relative_path in relative_paths
        }

    def run_cli(
        self,
        repository_root: Path,
        bump: str,
    ) -> subprocess.CompletedProcess[str]:
        return self.run_mode(repository_root, "--bump", bump)

    def run_mode(
        self,
        repository_root: Path,
        *mode: str,
        stdout_encoding: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = None
        if stdout_encoding is not None:
            env = {**os.environ, "PYTHONIOENCODING": stdout_encoding}
        return subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "stage",
                *mode,
                "--repository-root",
                str(repository_root),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
            env=env,
        )

    def test_check_released_prints_utf_8_when_the_console_is_cp1252(self):
        # A Windows runner's stdout is cp1252, which writes the heading's em dash as one
        # byte that UTF-8 cannot read (W-00000393).
        temporary_directory, repository_root = self.make_released_repository()
        heading = f"## 0.54.5 — {date.today().isoformat()}"
        with temporary_directory:
            changelog_path = repository_root / "stage" / "CHANGELOG.md"
            changelog = changelog_path.read_text(encoding="utf-8")
            changelog_path.write_text(
                changelog.replace(f"{heading}\n\n", f"{heading}\n\n- Slipped in.\n", 1),
                encoding="utf-8",
            )
            self.commit_all(repository_root, "card line merged into the released section")

            result = self.run_mode(repository_root, "--check-released", stdout_encoding="cp1252")

        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn(f"{heading} (released in ", result.stdout)
        self.assertNotIn("\ufffd", result.stdout)

    def test_release_reopens_unreleased_section_and_updates_both_manifests(self):
        temporary_directory, repository_root = self.make_repository()
        with temporary_directory:
            result = self.run_cli(repository_root, "minor")

            self.assertEqual(0, result.returncode, result.stderr)
            plugin_root = repository_root / "stage"
            changelog = (plugin_root / "CHANGELOG.md").read_text(encoding="utf-8")
            claude_manifest = json.loads(
                (plugin_root / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
            )
            codex_manifest = json.loads(
                (plugin_root / ".codex-plugin/plugin.json").read_text(encoding="utf-8")
            )

        self.assertIn(f"## 0.55.0 — {date.today().isoformat()}", changelog)
        self.assertIn("## Unreleased\n\n", changelog)
        self.assertEqual("0.55.0", claude_manifest["version"])
        self.assertEqual("0.55.0", codex_manifest["version"])
        self.assertIn("Released stage 0.55.0", result.stdout)

    def test_next_queued_change_can_be_released_after_the_first_release(self):
        temporary_directory, repository_root = self.make_repository()
        with temporary_directory:
            first_result = self.run_cli(repository_root, "patch")
            changelog_path = repository_root / "stage" / "CHANGELOG.md"
            after_first = changelog_path.read_text(encoding="utf-8")
            changelog_path.write_text(
                after_first.replace(
                    "## Unreleased\n\n",
                    "## Unreleased\n\n- Ship the next queued change.\n\n",
                    1,
                ),
                encoding="utf-8",
            )

            second_result = self.run_cli(repository_root, "patch")
            after_second = changelog_path.read_text(encoding="utf-8")

        self.assertEqual(0, first_result.returncode, first_result.stderr)
        self.assertEqual(0, second_result.returncode, second_result.stderr)
        self.assertIn("## Unreleased\n\n", after_second)
        self.assertIn(
            f"## 0.54.6 — {date.today().isoformat()}",
            after_second,
        )
        self.assertIn(
            f"## 0.54.5 — {date.today().isoformat()}",
            after_second,
        )

    def test_release_preserves_manifest_formatting_except_for_version(self):
        temporary_directory, repository_root = self.make_repository()
        plugin_root = repository_root / "stage"
        claude_path = plugin_root / ".claude-plugin/plugin.json"
        codex_path = plugin_root / ".codex-plugin/plugin.json"
        claude_before = (
            "{\n"
            '    "name": "stage",\n'
            '    "version": "0.54.4",\n'
            '    "description": "Claude manifest"\n'
            "}\n"
        )
        codex_before = (
            "{\n"
            '\t"name": "stage",\n'
            '\t"version": "0.54.4",\n'
            '\t"description": "Codex manifest"\n'
            "}\n"
        )
        claude_path.write_text(claude_before, encoding="utf-8")
        codex_path.write_text(codex_before, encoding="utf-8")

        with temporary_directory:
            result = self.run_cli(repository_root, "patch")
            claude_after = claude_path.read_text(encoding="utf-8")
            codex_after = codex_path.read_text(encoding="utf-8")

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            claude_before.replace('"0.54.4"', '"0.54.5"', 1),
            claude_after,
        )
        self.assertEqual(
            codex_before.replace('"0.54.4"', '"0.54.5"', 1),
            codex_after,
        )

    def test_empty_unreleased_section_is_rejected_without_changes(self):
        temporary_directory, repository_root = self.make_repository(unreleased_body="")
        with temporary_directory:
            before = self.snapshot_plugin(repository_root)
            result = self.run_cli(repository_root, "patch")
            after = self.snapshot_plugin(repository_root)

        self.assertNotEqual(0, result.returncode)
        self.assertIn("Unreleased section is empty", result.stderr)
        self.assertEqual(before, after)

    def test_changelog_and_manifest_version_mismatch_is_rejected_without_changes(self):
        temporary_directory, repository_root = self.make_repository(
            changelog_version="0.54.3"
        )
        with temporary_directory:
            before = self.snapshot_plugin(repository_root)
            result = self.run_cli(repository_root, "patch")
            after = self.snapshot_plugin(repository_root)

        self.assertNotEqual(0, result.returncode)
        self.assertIn(
            "latest changelog version 0.54.3 does not match manifest version 0.54.4",
            result.stderr,
        )
        self.assertEqual(before, after)

    def test_a_single_host_plugin_releases_from_the_manifest_it_has(self):
        # A plugin can target one host only. Requiring both manifests would leave it unreleasable.
        temporary_directory, repository_root = self.make_repository()
        with temporary_directory:
            plugin_root = repository_root / "stage"
            (plugin_root / ".codex-plugin/plugin.json").unlink()
            (plugin_root / ".codex-plugin").rmdir()

            result = self.run_cli(repository_root, "patch")

            self.assertEqual(0, result.returncode, result.stderr)
            claude_manifest = json.loads(
                (plugin_root / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
            )
            changelog = (plugin_root / "CHANGELOG.md").read_text(encoding="utf-8")

        self.assertEqual("0.54.5", claude_manifest["version"])
        self.assertIn(f"## 0.54.5 — {date.today().isoformat()}", changelog)

    def test_release_refuses_a_directory_with_no_manifest_at_all(self):
        temporary_directory, repository_root = self.make_repository()
        with temporary_directory:
            plugin_root = repository_root / "stage"
            before = (plugin_root / "CHANGELOG.md").read_text(encoding="utf-8")
            for host in (".claude-plugin", ".codex-plugin"):
                (plugin_root / host / "plugin.json").unlink()
                (plugin_root / host).rmdir()

            result = self.run_cli(repository_root, "patch")
            after = (plugin_root / "CHANGELOG.md").read_text(encoding="utf-8")

        self.assertNotEqual(0, result.returncode)
        self.assertIn("no plugin manifest found", result.stderr)
        self.assertEqual(before, after)

    def test_bump_must_be_an_explicit_supported_argument(self):
        temporary_directory, repository_root = self.make_repository()
        with temporary_directory:
            before = self.snapshot_plugin(repository_root)
            result = self.run_cli(repository_root, "feature")
            after = self.snapshot_plugin(repository_root)

        self.assertNotEqual(0, result.returncode)
        self.assertIn("invalid choice", result.stderr)
        self.assertEqual(before, after)


    @staticmethod
    def commit_all(repository_root: Path, message: str) -> None:
        for args in (("add", "-A"), ("commit", "-q", "-m", message)):
            subprocess.run(
                ["git", *args],
                cwd=repository_root,
                check=True,
                capture_output=True,
            )

    def make_released_repository(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary_directory, repository_root = self.make_repository()
        subprocess.run(
            ["git", "init", "-q", "-b", "main"],
            cwd=repository_root,
            check=True,
            capture_output=True,
        )
        self.commit_all(repository_root, "base")
        released = self.run_cli(repository_root, "patch")
        self.assertEqual(0, released.returncode, released.stderr)
        self.commit_all(repository_root, "release stage 0.54.5")
        return temporary_directory, repository_root

    def test_check_released_fails_and_lists_a_line_added_to_a_released_section(self):
        temporary_directory, repository_root = self.make_released_repository()
        heading = f"## 0.54.5 — {date.today().isoformat()}"
        with temporary_directory:
            changelog_path = repository_root / "stage" / "CHANGELOG.md"
            changelog = changelog_path.read_text(encoding="utf-8")
            changelog_path.write_text(
                changelog.replace(
                    f"{heading}\n\n",
                    f"{heading}\n\n- Slipped in after the release.\n",
                    1,
                ),
                encoding="utf-8",
            )
            self.commit_all(repository_root, "card line merged into the released section")
            before = self.snapshot_plugin(repository_root)

            result = self.run_mode(repository_root, "--check-released")
            after = self.snapshot_plugin(repository_root)

        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn(f"{heading} (released in ", result.stdout)
        self.assertIn("+ - Slipped in after the release.", result.stdout)
        self.assertNotIn("Ship the queued Stage changes", result.stdout)
        self.assertNotIn("Previous release", result.stdout)
        self.assertEqual(before, after)

    def test_check_released_passes_when_released_sections_are_unchanged(self):
        temporary_directory, repository_root = self.make_released_repository()
        with temporary_directory:
            changelog_path = repository_root / "stage" / "CHANGELOG.md"
            changelog = changelog_path.read_text(encoding="utf-8")
            changelog_path.write_text(
                changelog.replace(
                    "## Unreleased\n\n", "## Unreleased\n\n- Queued for the next release.\n\n", 1
                ),
                encoding="utf-8",
            )
            self.commit_all(repository_root, "queue a line")

            result = self.run_mode(repository_root, "--check-released")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("no released section gained lines after its release", result.stdout)
        self.assertNotIn("Not checked", result.stdout)

    def test_check_released_refuses_a_shallow_checkout(self):
        temporary_directory, repository_root = self.make_released_repository()
        with temporary_directory:
            self.commit_all_after_touching(repository_root)
            with tempfile.TemporaryDirectory() as clone_parent:
                shallow = Path(clone_parent) / "shallow"
                subprocess.run(
                    ["git", "clone", "-q", "--depth", "1", repository_root.as_uri(), str(shallow)],
                    check=True,
                    capture_output=True,
                )

                result = self.run_mode(shallow, "--check-released")

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("the checkout is shallow", result.stderr)
        self.assertNotIn("no released section gained lines", result.stdout)

    def commit_all_after_touching(self, repository_root: Path) -> None:
        changelog_path = repository_root / "stage" / "CHANGELOG.md"
        changelog = changelog_path.read_text(encoding="utf-8")
        changelog_path.write_text(
            changelog.replace("## Unreleased\n\n", "## Unreleased\n\n- Queued.\n\n", 1),
            encoding="utf-8",
        )
        self.commit_all(repository_root, "queue a line")

    def make_twice_released_repository_with_an_old_intrusion(
        self,
    ) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary_directory, repository_root = self.make_released_repository()
        changelog_path = repository_root / "stage" / "CHANGELOG.md"
        changelog = changelog_path.read_text(encoding="utf-8")
        changelog_path.write_text(
            changelog.replace("## Unreleased\n\n", "## Unreleased\n\n- Second release.\n\n", 1),
            encoding="utf-8",
        )
        self.commit_all(repository_root, "queue the second release")
        released = self.run_cli(repository_root, "patch")
        self.assertEqual(0, released.returncode, released.stderr)
        self.commit_all(repository_root, "release stage 0.54.6")
        old_heading = f"## 0.54.5 — {date.today().isoformat()}"
        changelog = changelog_path.read_text(encoding="utf-8")
        changelog_path.write_text(
            changelog.replace(f"{old_heading}\n\n", f"{old_heading}\n\n- Old slip.\n", 1),
            encoding="utf-8",
        )
        self.commit_all(repository_root, "historical line in the older released section")
        return temporary_directory, repository_root

    def test_check_released_since_skips_sections_older_than_the_version(self):
        temporary_directory, repository_root = (
            self.make_twice_released_repository_with_an_old_intrusion()
        )
        with temporary_directory:
            unbounded = self.run_mode(repository_root, "--check-released")
            bounded = self.run_mode(repository_root, "--check-released", "--since", "0.54.6")

        self.assertEqual(1, unbounded.returncode, unbounded.stderr)
        self.assertIn("+ - Old slip.", unbounded.stdout)
        self.assertEqual(0, bounded.returncode, bounded.stdout + bounded.stderr)
        self.assertIn("no released section gained lines after its release", bounded.stdout)
        self.assertNotIn("Old slip", bounded.stdout)

    def test_check_released_since_still_checks_the_named_version(self):
        temporary_directory, repository_root = (
            self.make_twice_released_repository_with_an_old_intrusion()
        )
        with temporary_directory:
            result = self.run_mode(repository_root, "--check-released", "--since", "0.54.5")

        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn(f"## 0.54.5 — {date.today().isoformat()} (released in ", result.stdout)
        self.assertIn("+ - Old slip.", result.stdout)

    def write_since_line(self, repository_root: Path, line: str) -> None:
        changelog_path = repository_root / "stage" / "CHANGELOG.md"
        changelog = changelog_path.read_text(encoding="utf-8")
        changelog_path.write_text(
            changelog.replace("# Changelog\n\n", f"# Changelog\n\n{line}\n\n", 1),
            encoding="utf-8",
        )

    def test_check_released_reads_the_since_line_of_the_changelog(self):
        temporary_directory, repository_root = (
            self.make_twice_released_repository_with_an_old_intrusion()
        )
        with temporary_directory:
            self.write_since_line(repository_root, "<!-- check-released-since: 0.54.6 -->")
            result = self.run_mode(repository_root, "--check-released")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn(
            "Not checked, older than 0.54.6 "
            "(set by the check-released-since line in stage/CHANGELOG.md)",
            result.stdout,
        )
        self.assertNotIn("Old slip", result.stdout)

    def test_check_released_since_option_overrides_the_changelog_line(self):
        temporary_directory, repository_root = (
            self.make_twice_released_repository_with_an_old_intrusion()
        )
        with temporary_directory:
            self.write_since_line(repository_root, "<!-- check-released-since: 0.54.6 -->")
            result = self.run_mode(repository_root, "--check-released", "--since", "0.54.5")

        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn("Not checked, older than 0.54.5 (set by --since)", result.stdout)
        self.assertIn("+ - Old slip.", result.stdout)

    def test_check_released_ignores_a_since_line_inside_a_section(self):
        temporary_directory, repository_root = (
            self.make_twice_released_repository_with_an_old_intrusion()
        )
        with temporary_directory:
            changelog_path = repository_root / "stage" / "CHANGELOG.md"
            changelog = changelog_path.read_text(encoding="utf-8")
            changelog_path.write_text(
                changelog + "\n<!-- check-released-since: 0.54.6 -->\n", encoding="utf-8"
            )
            result = self.run_mode(repository_root, "--check-released")

        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn("+ - Old slip.", result.stdout)
        self.assertNotIn("Not checked, older than", result.stdout)

    def test_check_released_refuses_a_malformed_or_repeated_since_line(self):
        cases = {
            "malformed": "<!-- check-released-since: 0.54 -->",
            "repeated": (
                "<!-- check-released-since: 0.54.6 -->\n<!-- check-released-since: 0.54.5 -->"
            ),
        }
        for name, line in cases.items():
            with self.subTest(case=name):
                temporary_directory, repository_root = self.make_released_repository()
                with temporary_directory:
                    self.write_since_line(repository_root, line)
                    result = self.run_mode(repository_root, "--check-released")

                self.assertEqual(2, result.returncode, result.stdout)
                self.assertIn("check-released-since", result.stderr)

    def test_since_requires_check_released_and_a_semantic_version(self):
        temporary_directory, repository_root = self.make_repository()
        with temporary_directory:
            before = self.snapshot_plugin(repository_root)
            with_bump = self.run_mode(repository_root, "--bump", "patch", "--since", "0.54.4")
            malformed = self.run_mode(repository_root, "--check-released", "--since", "0.54")
            after = self.snapshot_plugin(repository_root)

        self.assertEqual(2, with_bump.returncode)
        self.assertIn("only allowed with --check-released", with_bump.stderr)
        self.assertEqual(2, malformed.returncode)
        self.assertIn("not semantic x.y.z", malformed.stderr)
        self.assertEqual(before, after)

    def test_check_released_and_bump_cannot_run_together(self):
        temporary_directory, repository_root = self.make_repository()
        with temporary_directory:
            before = self.snapshot_plugin(repository_root)
            result = self.run_mode(repository_root, "--check-released", "--bump", "patch")
            after = self.snapshot_plugin(repository_root)

        self.assertEqual(2, result.returncode)
        self.assertIn("not allowed with argument", result.stderr)
        self.assertEqual(before, after)

    def test_three_host_plugin_bumps_and_validates_antigravity_manifest(self):
        temporary_directory, repository_root = self.make_repository()
        with temporary_directory:
            plugin_root = repository_root / "stage"
            agy_dir = plugin_root / ".antigravity-plugin"
            agy_dir.mkdir(parents=True)
            agy_manifest_path = agy_dir / "plugin.json"
            self.write_manifest(agy_manifest_path, "0.54.3")

            drift = self.run_cli(repository_root, "patch")
            self.assertNotEqual(0, drift.returncode)
            self.assertIn("plugin manifest versions do not match", drift.stderr)

            self.write_manifest(agy_manifest_path, "0.54.4")
            ok = self.run_cli(repository_root, "patch")
            self.assertEqual(0, ok.returncode, ok.stderr)
            self.assertEqual(
                "0.54.5",
                json.loads(agy_manifest_path.read_text(encoding="utf-8"))["version"],
            )
            self.assertEqual(
                "0.54.5",
                json.loads((plugin_root / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))[
                    "version"
                ],
            )
            self.assertEqual(
                "0.54.5",
                json.loads((plugin_root / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))[
                    "version"
                ],
            )


if __name__ == "__main__":
    unittest.main()
