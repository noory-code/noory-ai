# The hook must run wherever `python3` points on a host machine (3.9+), so the
# test module keeps the same annotation-laziness contract as stage_guard.py.
from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


HOOK_TEST_ROOT = Path(__file__).resolve().parent
if str(HOOK_TEST_ROOT) not in sys.path:
    sys.path.insert(0, str(HOOK_TEST_ROOT))

from hook_test_environment import sanitize_current_hook_environment  # noqa: E402


sanitize_current_hook_environment()

HOOK_PATH = Path(__file__).resolve().parents[1] / "stage_guard.py"
STAGE_ROOT = HOOK_PATH.parent.parent
SPEC = importlib.util.spec_from_file_location("stage_guard", HOOK_PATH)
stage_guard = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["stage_guard"] = stage_guard
SPEC.loader.exec_module(stage_guard)
import stage_card_context  # noqa: E402
import stage_git  # noqa: E402
import stage_shell  # noqa: E402
import stage_context  # noqa: E402  (importable once stage_guard loaded)
import stage_work  # noqa: E402


def decision(result):
    # Allow is empty output (cross-host contract: Codex rejects an explicit
    # permissionDecision:allow without updatedInput as unsupported). A
    # non-blocking purpose reminder uses systemMessage and additionalContext.
    if not result or "hookSpecificOutput" not in result:
        return "allow"
    return result["hookSpecificOutput"].get("permissionDecision", "allow")


def reason(result):
    return result.get("hookSpecificOutput", {}).get("permissionDecisionReason", "")


def uncovered_targets(root, payload):
    """Project paths a call changes that no open card's scope covers."""
    items = stage_work.load_work_items(root / ".stage")
    follows = payload["tool_name"] == "Write"
    return [
        stage_guard.entry_relative_to_workspace(path, root)
        for path in stage_guard.call_targets(payload, root).get(root, [])
        if not any(stage_work.item_matches_path(item, path, root, follows) for item in items)
    ]


def message(result):
    return result.get("systemMessage", "")


def additional_context(result):
    return result.get("hookSpecificOutput", {}).get("additionalContext", "")


class GitOperandsTest(unittest.TestCase):
    def test_reads_paths_and_options(self):
        for command, paths, options in (
            ("git add a b", ["a", "b"], set()),
            ("git add stage/CHANGELOG.md 2>/dev/null", ["stage/CHANGELOG.md"], set()),
            ("git add stage/CHANGELOG.md >out.txt", ["stage/CHANGELOG.md"], set()),
            ("git add . 2>&1", ["."], set()),
            ("git add -Av -- -x", ["-x"], {"-A", "-v"}),
            ('git commit -m "x" -- src/app.py docs/readme.md', ["src/app.py", "docs/readme.md"], {"-m"}),
            ("git commit -am msg", [], {"-a", "-m"}),
            ("git commit -ma app.py", ["app.py"], {"-m"}),
            ("git commit -S app.py", ["app.py"], {"-S"}),
            ("git commit --message all --trailer=a app.py", ["app.py"], {"--message", "--trailer"}),
        ):
            with self.subTest(command=command):
                ((_name, args, _folder),) = stage_guard.iter_git_commands(command)
                self.assertEqual((paths, options), stage_git.git_operands(args))


class StageGuardTest(unittest.TestCase):
    def write_stage_file(self, root: Path, relative: str, content: str) -> Path:
        path = root / ".stage" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def write_work_item(
        self,
        root: Path,
        *,
        item_id: str = "W-0001",
        status: str = "active",
        verification: str = "pending",
        retrospective: str = "pending",
        promotion: str = "pending",
        scope: str = "",
        promotes: str = "",
        retrospective_ref: str = "",
    ) -> Path:
        topology = stage_guard.active_topology(root / ".stage")
        relative = (
            f"work/current/{item_id}.md"
            if topology == stage_guard.ACTIVE_TOPOLOGY_V4
            else f"present/work/items/{item_id}.md"
        )
        return self.write_stage_file(
            root,
            relative,
            (
                "---\n"
                f"id: {item_id}\n"
                f"title: Test work\n"
                f"status: {status}\n"
                f"verification: {verification}\n"
                f"retrospective: {retrospective}\n"
                f"retrospective_ref: {retrospective_ref}\n"
                f"promotion: {promotion}\n"
                f"scope: {scope}\n"
                f"promotes: {promotes}\n"
                "---\n"
                f"# {item_id} Test work\n"
            ),
        )

    def write_promotion_intent(
        self,
        root: Path,
        *,
        work_item: str = "W-0001",
        paths: list[str] | None = None,
        intent_type: str | None = None,
    ) -> Path:
        target_paths = paths or [".stage/past/canon/principles.md"]
        payload = {"work_item": work_item, "paths": target_paths}
        if intent_type is not None:
            payload["type"] = intent_type
        return self.write_stage_file(
            root,
            f".runtime/intents/{work_item}.json",
            json.dumps(payload, ensure_ascii=False),
        )

    def write_purpose_reminder_fixture(self, root: Path) -> Path:
        self.write_stage_file(root, "settings.json", '{"schema_version": 5}\n')
        self.write_stage_file(
            root,
            "work/current/W-0001/_epic.md",
            (
                "---\n"
                "id: W-0001\n"
                "title: Keep the epic tied to purpose\n"
                "kind: development\n"
                "venue: codex\n"
                "milestone: M-0001\n"
                "status: active\n"
                "verification: pending\n"
                "retrospective: pending\n"
                "promotion: pending\n"
                "scope: stage/hooks/, pkg/\n"
                "---\n"
                "# W-0001 Keep the epic tied to purpose\n\n"
                "## Purpose\n\nKeep purpose visible before governed writing. "
                "This second sentence is not injected.\n\n"
                "## User value\n\nThe agent sees why the work matters.\n"
            ),
        )
        self.write_stage_file(
            root,
            "work/current/W-0001/W-0002/_story.md",
            (
                "---\n"
                "id: W-0002\n"
                "title: Keep the story tied to purpose\n"
                "kind: development\n"
                "venue: codex\n"
                "status: active\n"
                "verification: pending\n"
                "retrospective: pending\n"
                "promotion: pending\n"
                "scope: stage/hooks/\n"
                "---\n"
                "# W-0002 Keep the story tied to purpose\n\n"
                "## Purpose\n\nKeep the story purpose visible. "
                "This second story sentence is not injected.\n"
            ),
        )
        action = self.write_stage_file(
            root,
            "work/current/W-0001/W-0002/W-0003.md",
            (
                "---\n"
                "id: W-0003\n"
                "title: Show the action purpose\n"
                "kind: development\n"
                "venue: codex\n"
                "status: active\n"
                "verification: pending\n"
                "retrospective: pending\n"
                "promotion: pending\n"
                "scope: stage/hooks/\n"
                "---\n"
                "# W-0003 Show the action purpose\n\n"
                "## Purpose\n\nShow the current action before every tool call. "
                "This second action sentence is not injected.\n"
            ),
        )
        self.write_stage_file(
            root,
            "roadmap/milestones/M-0001.md",
            (
                "---\n"
                "id: M-0001\n"
                "theme: TH-0001\n"
                "decision_refs:\n"
                "---\n"
                "# M-0001 Purposeful work\n\n"
                "## Purpose\n\nWork starts from user intent.\n"
            ),
        )
        self.write_stage_file(
            root,
            "roadmap/themes/TH-0001.md",
            (
                "---\n"
                "id: TH-0001\n"
                "decision_refs:\n"
                "---\n"
                "# TH-0001 A durable stage\n\n"
                "## Intent\n\nKeep products alive for one builder.\n"
            ),
        )
        return action

    def test_session_start_injects_stage_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = stage_guard.handle_event("session-start", {"cwd": str(root)})

        output = result["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "SessionStart")
        self.assertIn("## Stage context", output["additionalContext"])

    def test_schema_v5_maintenance_marker_only_denies_governed_project_mutations(self):
        for schema_version in (3, 4, 5):
            with self.subTest(schema_version=schema_version), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(
                    root,
                    "settings.json",
                    json.dumps(
                        {
                            "schema_version": schema_version,
                            "governance": {"exclude_paths": ["vendor/"]},
                        }
                    ),
                )
                self.write_stage_file(
                    root,
                    ".runtime/schema-v5-maintenance.json",
                    "{}\n",
                )
                for target in ("src/app.py", ".stage/work/current/W-0001.md"):
                    with self.subTest(target=target):
                        payload = {
                            "tool_name": "Write",
                            "cwd": str(root),
                            "tool_input": {
                                "file_path": target,
                                "content": "blocked\n",
                            },
                        }

                        result = stage_guard.handle_event("pre-tool-use", payload)

                        self.assertEqual(decision(result), "deny")
                        self.assertIn("maintenance", reason(result).lower())
                        self.assertIn("stage-migrate abort", reason(result))

                other_root = root.parent / f"{root.name}-other"
                for target in (
                    "vendor/generated.txt",
                    str(other_root / "scratchpad.md"),
                ):
                    with self.subTest(target=target):
                        payload = {
                            "tool_name": "Write",
                            "cwd": str(root),
                            "tool_input": {
                                "file_path": target,
                                "content": "allowed\n",
                            },
                        }

                        result = stage_guard.handle_event("pre-tool-use", payload)

                        self.assertEqual(decision(result), "allow")

    def test_dot_segment_reentry_hits_registration_gate(self):
        # F1: .stage/../src must not masquerade as .stage-internal (ungoverned).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": ".stage/../src/rogue.py", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_dot_segment_reentry_into_past_hits_promotion_gate(self):
        # F1: .stage/present/../past must be seen as past.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "printf x > .stage/present/../past/canon/principles.md"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())

    def test_multi_target_allows_a_path_outside_the_scope(self):
        # Scope is a signal: one covered target does not hide the other target,
        # and the write passes with the card's scope in the context.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, status="active", scope="allowed")
            patch = (
                "*** Begin Patch\n"
                "*** Add File: allowed/ok.txt\n+x\n"
                "*** Add File: outside.txt\n+y\n"
                "*** End Patch\n"
            )
            payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {"command": patch},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            uncovered = uncovered_targets(root, payload)

        self.assertEqual(decision(result), "allow")
        self.assertEqual(["outside.txt"], uncovered)
        self.assertIn("Stage work context:", additional_context(result))

    def test_multi_target_allows_when_each_path_registered(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, item_id="W-1", status="active", scope="a")
            self.write_work_item(root, item_id="W-2", status="active", scope="b")
            patch = (
                "*** Begin Patch\n"
                "*** Add File: a/one.txt\n+x\n"
                "*** Add File: b/two.txt\n+y\n"
                "*** End Patch\n"
            )
            payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {"command": patch},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_recursive_delete_variants_are_blocked(self):
        for command in (
            "rm -R .stage",
            "rm --recursive .stage",
            "rm -rf ./.stage",
            "rmdir /s .stage",
            "find .stage -delete",
            "find ./.stage -exec rm {} +",
        ):
            payload = {"tool_name": "Bash", "tool_input": {"command": command}}
            result = stage_guard.handle_event("pre-tool-use", payload)
            self.assertEqual(decision(result), "deny", command)

    def test_find_delete_outside_stage_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": "find build -delete"}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_non_recursive_rm_of_file_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, scope="*")  # deletes are registration-gated now
            payload = {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": "rm notes.txt"}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_hierarchy_atomic_patch_uses_post_state_parent(self):
        # F5: a patch that rejects the parent AND opens a child under it must deny.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, item_id="W-1", status="active")
            patch = (
                "*** Begin Patch\n"
                "*** Update File: .stage/present/work/items/W-1.md\n"
                "@@\n"
                "-status: active\n"
                "+status: rejected\n"
                "*** Add File: .stage/present/work/items/W-2.md\n"
                "+---\n+id: W-2\n+title: t\n+status: active\n+parent: W-1\n+---\n+# W-2\n"
                "*** End Patch\n"
            )
            payload = {"tool_name": "apply_patch", "cwd": str(root), "tool_input": {"command": patch}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("finalized parent", reason(result))

    def test_legacy_summary_collision_keeps_both_handoffs(self):
        # F6: a taken legacy.md slot must not drop the incoming handoff.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_stage_file(root, ".runtime/sessions/legacy.md", "# OLD\n")
            self.write_stage_file(root, ".runtime/session-summary.md", "# NEW\n")

            stage_guard.migrate_legacy_runtime(root / ".stage")

            sessions = root / ".stage" / ".runtime" / "sessions"
            bodies = sorted(p.read_text(encoding="utf-8").strip() for p in sessions.glob("*.md"))
        self.assertIn("# OLD", bodies)
        self.assertIn("# NEW", bodies)
        self.assertFalse((root / ".stage" / ".runtime" / "session-summary.md").exists())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_symlink_then_dotdot_resolves_to_real_past(self):
        # P28-followup: `link/../past` with `link -> .stage/present` resolves to
        # .stage/past on the OS; lexical pre-collapse must not hide that.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="*")
            (root / "link").symlink_to(root / ".stage" / "present", target_is_directory=True)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "link/../past/canon/principles.md", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_symlinked_stage_root_still_classifies_past(self):
        # P28-followup: `.stage -> stage-data` must not let a global-scope write
        # to .stage/past dodge the promotion gate.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "stage-data" / "present" / "work" / "items").mkdir(parents=True)
            (root / "stage-data" / "past" / "canon").mkdir(parents=True)
            (root / ".stage").symlink_to(root / "stage-data", target_is_directory=True)
            (root / "stage-data" / "present" / "work" / "items" / "W-1.md").write_text(
                "---\nid: W-1\ntitle: t\nstatus: active\nverification: pending\n"
                "retrospective: pending\npromotion: pending\nscope: '*'\n---\n# W-1\n",
                encoding="utf-8",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": ".stage/past/canon/principles.md", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())

    def test_unc_prefix_is_preserved(self):
        self.assertEqual(
            stage_guard.clean_path_text(r"\\\\server\\share\\repo\\x.py"),
            "//server/share/repo/x.py",
        )

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_degenerate_stage_symlink_does_not_ungovern_sources(self):
        # `.stage -> .` must not remap ordinary sources into `.stage/...` and
        # exclude them from governance.
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".stage").mkdir()
            shutil.rmtree(root / ".stage")
            (root / ".stage").symlink_to(root, target_is_directory=True)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "src/x.py", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")

    def test_redundant_separators_stay_governed(self):
        # canonicalization: `.//src` must classify as workspace-relative src,
        # not an absolute /src outside the workspace.
        self.assertEqual(stage_guard.clean_path_text(".//src/x.py"), "src/x.py")
        self.assertEqual(stage_guard.clean_path_text("a//b//c"), "a/b/c")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": ".//src/x.py", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_symlink_loop_does_not_crash_the_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "loopa").symlink_to(root / "loopb")
            (root / "loopb").symlink_to(root / "loopa")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "loopa/x.py", "content": "x"},
            }

            # Must return a decision (not raise), taking the lexical fallback.
            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertIn(decision(result), {"allow", "deny"})

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_apply_patch_delete_of_past_symlink_hits_promotion_gate(self):
        # unlink-style op on a symlink whose leaf sits in .stage/past: resolve
        # would deref to the outside target, but the lexical form keeps it past.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="*")
            (root / "outside.txt").write_text("x", encoding="utf-8")
            (root / ".stage" / "past" / "canon").mkdir(parents=True, exist_ok=True)
            (root / ".stage" / "past" / "canon" / "plink").symlink_to(root / "outside.txt")
            patch = "*** Begin Patch\n*** Delete File: .stage/past/canon/plink\n*** End Patch\n"
            payload = {"tool_name": "apply_patch", "cwd": str(root), "tool_input": {"command": patch}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())

    def test_home_and_outside_paths_stay_ungoverned(self):
        # canonicalization must not turn `~/x` into a governed workspace path.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.assertFalse(stage_guard.is_source_path("~/notes.py", root))

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_symlinked_scope_matches_resolved_write(self):
        # scope: link (link -> src) must accept a registered write to link/x.py.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "link").symlink_to(root / "src", target_is_directory=True)
            self.write_work_item(root, status="active", scope="link")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "link/x.py", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_terminal_dot_dereferences_symlink_and_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "alias").symlink_to(root / ".stage", target_is_directory=True)
            payload = {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": "find alias/. -delete"}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")

    def test_find_exec_on_unrelated_file_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "find .stage -exec rm /tmp/stale-lock ;"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_deleting_governed_symlink_entry_needs_registration(self):
        # src/link -> outside: apply_patch Delete unlinks the workspace entry;
        # it stays registration-gated even though it resolves outside.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "src").mkdir()
            (root / "outside.txt").write_text("x", encoding="utf-8")
            (root / "src" / "link").symlink_to(root / "outside.txt")
            patch = "*** Begin Patch\n*** Delete File: src/link\n*** End Patch\n"
            payload = {"tool_name": "apply_patch", "cwd": str(root), "tool_input": {"command": patch}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_tilde_filename_does_not_crash_and_is_governed(self):
        # `~draft.py` is an ordinary workspace file, not a home reference.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.assertTrue(stage_guard.is_source_path("~draft.py", root))
            self.assertFalse(stage_guard.is_source_path("~/notes.py", root))
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "~draft.py", "content": "x"},
            }
            result = stage_guard.handle_event("pre-tool-use", payload)
            self.assertIn(decision(result), {"allow", "deny"})

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_excluded_dir_through_symlink_is_not_governed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "real").mkdir()
            (root / "link").symlink_to(root / "real", target_is_directory=True)
            self.write_stage_file(root, "settings.json", '{"governance":{"exclude_paths":["real"]}}')
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "link/x.py", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_work_item_symlink_still_hits_hierarchy_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "outside_W.md").write_text("x", encoding="utf-8")
            items = root / ".stage" / "present" / "work" / "items"
            items.mkdir(parents=True, exist_ok=True)
            (items / "W-2.md").symlink_to(root / "outside_W.md")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/items/W-2.md",
                    "content": "---\nid: W-2\ntitle: t\nstatus: active\nparent: W-999\n---\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("parent", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_scope_authorizes_deleting_a_symlink_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "out.txt").write_text("x", encoding="utf-8")
            (root / "src" / "link").symlink_to(root / "out.txt")
            self.write_work_item(root, status="active", scope="src")
            patch = "*** Begin Patch\n*** Delete File: src/link\n*** End Patch\n"
            payload = {"tool_name": "apply_patch", "cwd": str(root), "tool_input": {"command": patch}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_home_path_stays_outside_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.assertFalse(stage_guard.is_source_path("~/notes.py", root))

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_trailing_slash_dereferences_symlink_and_is_blocked(self):
        # `rm -rf alias/` (trailing slash) derefs the symlink and deletes the
        # target dir — must be blocked even though `rm -rf alias` is allowed.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "alias").symlink_to(root / ".stage", target_is_directory=True)
            payload = {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": "rm -rf alias/"}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_removing_a_symlink_to_stage_is_not_a_stage_deletion(self):
        # POSIX `rm -rf alias` (alias -> .stage) unlinks the symlink only.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, scope="*")  # deletes are registration-gated now
            (root / "alias").symlink_to(root / ".stage", target_is_directory=True)
            payload = {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": "rm -rf alias"}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_symlinked_governance_prefix_still_governs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "src").mkdir()
            (root / "link").symlink_to(root / "src", target_is_directory=True)
            self.write_stage_file(
                root,
                "settings.json",
                '{"schema_version":5,"governance":{"paths":["link"]}}',
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "link/x.py", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_find_through_symlink_then_dotdot_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "link").symlink_to(root / ".stage" / "present", target_is_directory=True)
            payload = {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": "find link/.. -delete"}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")

    def test_find_execdir_rm_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": "find .stage -execdir rm -rf {} +"}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")

    def test_find_delete_with_absolute_stage_path_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            for command in (f"find {root}/.stage -delete", f"rm -rf {root}/.stage"):
                payload = {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}}
                result = stage_guard.handle_event("pre-tool-use", payload)
                self.assertEqual(decision(result), "deny", command)

    def test_files_named_through_a_substitution_stay_targets(self):
        for command in (
            "sed -i s/a/b/ $(grep -rl a .stage/official/work)",
            "cp a.md $(ls -d .stage/official/work)",
        ):
            with self.subTest(command=command):
                payload = {"tool_name": "Bash", "tool_input": {"command": command}}
                targets = stage_guard.mutation_targets(payload, "Bash", Path("/ws"))[2]
                found = [Path(t).as_posix() for t in targets]
                self.assertTrue(
                    any(t.endswith("/ws/.stage/official/work") for t in found), found
                )

    def test_a_mark_in_a_heredoc_message_does_not_hide_a_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            command = 'git commit -m "$(cat <<\'EOF\'\nfix: read "issue #12" right\nEOF\n)" src/a.py'
            payload = {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}}
            result = stage_guard.handle_event("pre-tool-use", payload)
            self.assertEqual(decision(result), "deny")

    def test_a_line_end_a_comment_or_a_backtick_does_not_hide_a_stage_delete(self):
        # Each of these joined the delete to the command before it, so the gate never saw it.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            for command in (
                "true &&\nrm -rf .stage",
                "false ||\n\n  rm -rf .stage",
                "true && # then clean\nrm -rf .stage",
                "sleep 1 &\nrm -rf .stage",
                "ls # it's here\nrm -rf .stage",
                "T=`date`; rm -rf .stage",
                "T=`date`\nrm -rf .stage",
                "echo $(date)#t; rm -rf .stage",
                "echo $((1+2))#t; rm -rf .stage",
                "ls a\\ #b; rm -rf .stage",
                "echo ${X:-a #b}; rm -rf .stage",
                "cd /tmp & # note\nrm -rf .stage",
                'echo "$(echo "a #b")"; rm -rf .stage',
                "ls # it's here\nrm -rf .stage # it's gone",
                'echo x > "$1/$S"; rm -rf .stage',
                "(true; rm -rf .stage)",
                "(rm -rf .stage)",
                "for i in 1; do rm -rf .stage; done",
                "A=1 rm -rf .stage",
                "rm `\n -r `\n .stage",
                "find .stage \\( -type f -o -type d \\) -delete",
                'rm -rf ")" .stage',
                'D=.stage; rm -rf "$D"',
                'D=.stage; (true; rm -rf "$D")',
                'D=.stage; find "$D" -delete',
                f'P=x/y; [ -n "$NO_X" ] && P=$NO_X; rm -rf "{root}/$P/../.stage"',
                'if [ -n "$NO_X" ]; then P=/tmp/; fi; rm -rf "${P}.stage"',
                f'R=$PWD; cd {root.parent}; cd "$R"; rm -rf .stage',
                f"(cd {root.parent} && ls) && rm -rf .stage",
                f"( ls; cd {root.parent} ); rm -rf .stage",
                f"(cd {root.parent} && (ls)); rm -rf .stage",
                f"(\ncd {root.parent}\ncd {root}\ncase x in\n  a) ls ;;\nesac\nrm -rf .stage\n)",
                "(" * 600 + "ls" + ")" * 600 + "; rm -rf .stage",
                f'(cd {root.parent} && grep "print(" a); rm -rf .stage',
            ):
                with self.subTest(command=command):
                    payload = {
                        "tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}
                    }
                    result = stage_guard.handle_event("pre-tool-use", payload)
                    self.assertEqual(decision(result), "deny")

    def test_a_delete_elsewhere_is_not_a_stage_delete(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as other:
            root, out = Path(tmp), Path(other).as_posix()
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "lib").mkdir()
            for command in (
                f"( cd {out} && rm -rf build )",
                f'S={out}; ( true && rm -rf "$S/x" )',
                "( ls && rm -rf build )",
                "(cd lib && find . -name '*.o' -delete)",
                "( cd lib; find . -name '*.o' -delete )",
                'for d in build dist; do rm -rf "$d/"; done',
                f'for d in {out}/a {out}/b; do find "$d/" -name x -delete; done',
                'if ls; then D=build; else D=dist; fi; rm -rf "$D/"',
                'T=`mktemp -d`; (cd "$T" && ls); rm -rf "$T/"',
            ):
                with self.subTest(command=command):
                    payload = {
                        "tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}
                    }
                    result = stage_guard.handle_event("pre-tool-use", payload)
                    self.assertNotIn("deleting `.stage`", reason(result) if result else "")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_symlink_parent_into_past_hits_promotion_gate(self):
        # P28: a symlink whose target is .stage must not let a scoped work item
        # smuggle a `past` write past the promotion gate.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="link")
            (root / "link").symlink_to(root / ".stage", target_is_directory=True)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "link/past/canon/principles.md", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())

    def test_blocks_stage_root_deletion(self):
        payload = {
            "tool_name": "Bash",
            "tool_input": {"command": "rm -rf .stage"},
        }

        result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting `.stage`", reason(result))

    def test_blocks_past_write_without_promotion_intent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="completed", verification="passed", retrospective="completed", promotion="approved")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/canon/principles.md",
                    "content": "# Principles\n\nDo not promote an abstraction early.\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion intent", reason(result))

    def test_stage_gate_still_reads_the_tool_input_beside_a_transcript_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="completed", verification="passed", retrospective="completed", promotion="approved")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "transcript_path": "/home/someone/.claude/projects/p/session.jsonl",
                "tool_input": {
                    "file_path": ".stage/past/canon/principles.md",
                    "content": "# Principles\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion intent", reason(result))

    def test_allows_work_item_write_that_declares_promotes_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/items/W-0001.md",
                    "content": (
                        "---\n"
                        "id: W-0001\n"
                        "title: Test work\n"
                        "status: active\n"
                        "verification: pending\n"
                        "retrospective: pending\n"
                        "promotion: pending\n"
                        "scope:\n"
                        "promotes: .stage/past/canon/principles.md\n"
                        "---\n"
                        "# W-0001 Test work\n"
                    ),
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_allows_document_write_that_mentions_past_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, status="active", scope="*")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": "NOTES.md",
                    "content": "The canonical truth lives at .stage/past/canon/principles.md.\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_allows_past_write_with_completed_item_and_promotion_intent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
                promotes=".stage/past/canon/principles.md",
            )
            self.write_promotion_intent(root)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/canon/principles.md",
                    "content": "# Principles\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            intent = root / ".stage" / ".runtime" / "intents" / "W-0001.json"

        self.assertEqual(decision(result), "allow")
        self.assertFalse(intent.exists())

    def test_promotion_intent_consumes_only_written_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
                promotes=".stage/past/canon/principles.md, .stage/past/canon/vocabulary.md",
            )
            self.write_promotion_intent(
                root,
                paths=[
                    ".stage/past/canon/principles.md",
                    ".stage/past/canon/vocabulary.md",
                ],
            )
            first = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": ".stage/past/canon/principles.md", "content": "# Principles\n"},
            }
            second = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": ".stage/past/canon/vocabulary.md", "content": "# Vocabulary\n"},
            }

            first_result = stage_guard.handle_event("pre-tool-use", first)
            intents_dir = root / ".stage" / ".runtime" / "intents"
            # The multi-path intent is normalized into per-path slots; the
            # first write consumes only the principles slot (atomic unlink).
            remaining_after_first = sorted(path.name for path in intents_dir.glob("*.json"))
            second_result = stage_guard.handle_event("pre-tool-use", second)
            remaining_after_second = sorted(path.name for path in intents_dir.glob("*.json"))

        self.assertEqual(decision(first_result), "allow")
        self.assertEqual(len(remaining_after_first), 1)
        self.assertIn("vocabulary", remaining_after_first[0])
        self.assertEqual(decision(second_result), "allow")
        self.assertEqual(remaining_after_second, [])

    def test_blocks_promotion_when_work_item_does_not_promote_target_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                item_id="W-0001",
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
                promotes=".stage/past/canon/vocabulary.md",
            )
            self.write_promotion_intent(root, work_item="W-0001", paths=[".stage/past/canon/principles.md"])
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/canon/principles.md",
                    "content": "# Principles\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotes", reason(result))

    def test_blocks_past_write_when_intent_work_item_is_not_completed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", promotes=".stage/past/canon/principles.md")
            self.write_promotion_intent(root)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/canon/principles.md",
                    "content": "# Principles\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("not in a completed state", reason(result))

    def test_blocks_source_write_without_registered_work_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": "src/app.py",
                    "content": "print('x')\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration gate", reason(result))
        self.assertIn("story first", reason(result))

    def test_blocks_shell_redirect_source_write_without_registered_work_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "echo 'code' > src/app.py"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration gate", reason(result))

    def test_registration_gate_expands_a_same_command_variable_before_judging(self):
        # With no open card, `S=/tmp/x && cat > "$S/a.md"` reached the gate as the
        # workspace path `$S/a.md` and was refused, though it writes outside the project.
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "src").mkdir()
            allowed = {
                "redirect": f'S={scratch} && echo x > "$S/a.md"',
                "heredoc after cd": f"cd src && S={scratch} && cat > \"$S/b.md\" <<'EOF'\nx\nEOF",
                "braced variable": f'S={scratch}; cp README "${{S}}/c.md"',
                # The hook cannot tell where these land, so they are not taken for project writes.
                "value from a substitution after an outside value": (
                    f'S={scratch}; S=$(git rev-parse --show-toplevel)/src; echo x > "$S/a.py"'
                ),
                "variable the hook cannot expand": 'echo x > "$STAGE_TEST_UNSET_GATE/a.py"',
            }
            os.environ.pop("STAGE_TEST_UNSET_GATE", None)
            for label, command in allowed.items():
                with self.subTest(case=label):
                    result = stage_guard.handle_event(
                        "pre-tool-use",
                        {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}},
                    )
                    self.assertEqual(decision(result), "allow", reason(result))
            refused = {
                "value inside the project": f'S={root}/src && echo x > "$S/a.py"',
                "project value with a trailing comment after an outside value": (
                    f'S={scratch}/x; S={root}/src/a.py # note\necho x > "$S"'
                ),
                "outside value assigned only after the write": (
                    f'S={root}/src/a.py && echo x > "$S" && S={scratch}/x'
                ),
            }
            for label, command in refused.items():
                with self.subTest(case=label):
                    result = stage_guard.handle_event(
                        "pre-tool-use",
                        {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}},
                    )
                    self.assertEqual(decision(result), "deny")
                    self.assertIn("registration gate", reason(result))

    def test_registration_gate_reads_shell_paths_from_the_shell_folder(self):
        # With no open card and the shell sitting in a folder outside the project,
        # `sed -i '' s/a/b/ MEMORY.md` was refused as a write to `<project>/MEMORY.md`:
        # relative targets were read from the project folder, not from the hook's `cwd`.
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "src").mkdir()

            def run(command: str, cwd: str | None) -> dict:
                payload: dict = {"tool_name": "Bash", "tool_input": {"command": command}}
                if cwd is not None:
                    payload["cwd"] = cwd
                with patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(root)}):
                    return stage_guard.handle_event("pre-tool-use", payload)

            allowed = {
                "sed -i": "sed -i '' 's/a/b/' MEMORY.md",
                "redirect": "echo x > notes.md",
                "delete": "rm notes.md",
            }
            for label, command in allowed.items():
                with self.subTest(case=f"outside folder: {label}"):
                    result = run(command, scratch)
                    self.assertEqual(decision(result), "allow", reason(result))
            refused = {
                "shell in the project": str(root),
                "shell in a project subfolder": str(root / "src"),
                "folder that does not exist": str(Path(scratch) / "missing"),
                "no cwd": None,
            }
            for label, cwd in refused.items():
                with self.subTest(case=label):
                    result = run("sed -i '' 's/a/b/' MEMORY.md", cwd)
                    self.assertEqual(decision(result), "deny")
                    self.assertIn("registration gate", reason(result))
            result = run("echo x > app.py", str(root / "src"))
            self.assertIn(str(Path("src") / "app.py"), reason(result))

    def test_registration_gate_follows_cd_through_variables_and_and_chains(self):
        # `S=<scratch> && mkdir -p $S/sub && cd $S/sub && sed -i … f.md` was refused as a write to
        # `<project>/f.md`: the cd operand `$S/sub` was not expanded, and a cd after `&&` was
        # treated as possibly skipped, though the command after the next `&&` runs only if it ran.
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "src").mkdir()

            def run(command: str) -> dict:
                payload = {
                    "tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}
                }
                with patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(root)}):
                    return stage_guard.handle_event("pre-tool-use", payload)

            allowed = {
                "variable cd in an && chain": (
                    f"S={scratch} && mkdir -p $S/sub && cd $S/sub && sed -i '' 's/a/b/' f.md"
                ),
                "quoted variable after ;": f'S={scratch}; cd "$S" && echo x > f.md',
                "braced variable, delete": f"S={scratch}; cd ${{S}} && rm f.md",
                "literal cd in an && chain": f"true && cd {scratch} && echo x > f.md",
                # The shell may be in either folder, so these may land outside the project.
                "chain ends at ;": f"false && cd {scratch} ; echo x > f.md",
                "cd after ||": f"true || cd {scratch} && echo x > f.md",
                "cd fed by a pipe": f"S={scratch} && true | cd $S && echo x > f.md",
            }
            for label, command in allowed.items():
                with self.subTest(case=label):
                    result = run(command)
                    self.assertEqual(decision(result), "allow", reason(result))

            os.environ.pop("STAGE_TEST_UNSET_CD", None)
            refused = {
                "variable the hook cannot expand": 'cd "$STAGE_TEST_UNSET_CD" && echo x > f.md',
            }
            for label, command in refused.items():
                with self.subTest(case=label):
                    result = run(command)
                    self.assertEqual(decision(result), "deny")
                    self.assertIn("registration gate", reason(result))

            # The `.stage` delete gate keeps both folders after a cd in an && chain.
            result = run("true && cd src && rm -rf .stage")
            self.assertEqual(decision(result), "deny")
            self.assertIn("deleting `.stage` entirely is blocked", reason(result))

    def test_blocks_shell_append_redirect_source_write_without_registered_work_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "printf 'code' >> src/app.py"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration gate", reason(result))

    def test_allows_source_write_with_matching_active_work_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="src")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": "src/app.py",
                    "content": "print('x')\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_blank_scope_covers_no_path_and_blocks_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "src/app.py", "content": "print('x')\n"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            uncovered = uncovered_targets(root, payload)

        self.assertEqual(decision(result), "allow")
        self.assertEqual(["src/app.py"], uncovered)
        self.assertIn("Stage work context:", additional_context(result))

    def test_dot_scope_covers_no_path_and_blocks_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope=".")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "src/app.py", "content": "print('x')\n"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            uncovered = uncovered_targets(root, payload)

        self.assertEqual(decision(result), "allow")
        self.assertEqual(["src/app.py"], uncovered)
        self.assertIn("Stage work context:", additional_context(result))

    def test_allows_intermediate_commit_with_open_work_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "git commit -m work"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_allows_outside_scope_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="src")
            guide = root / "docs" / "guide.md"
            guide.parent.mkdir(parents=True)
            guide.write_text("# Guide\n", encoding="utf-8")
            subprocess.run(
                ["git", "init"],
                cwd=root,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            subprocess.run(
                ["git", "add", "docs/guide.md"],
                cwd=root,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "git commit -m work"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            uncovered = uncovered_targets(root, payload)

        self.assertEqual(decision(result), "allow")
        self.assertEqual(["docs/guide.md"], uncovered)
        self.assertIn("Stage work context:", additional_context(result))

    def test_blocks_git_add_and_commit_without_registered_work_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "git add src/app.py && git commit -m x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("commit gate", reason(result))

    def test_blocks_completed_item_commit_when_retrospective_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="completed", verification="passed", retrospective="pending", promotion="approved", scope="src")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "git add src/app.py && git commit -m x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("retrospective", reason(result))

    def test_blocks_completed_item_commit_with_unfinished_lifecycle_when_other_work_is_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                item_id="W-0001",
                status="completed",
                verification="passed",
                retrospective="pending",
                promotion="approved",
                scope="src",
            )
            self.write_work_item(
                root,
                item_id="W-0002",
                status="active",
                scope="other",
            )
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "git add src/app.py && git commit -m x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("retrospective", reason(result))

    def test_blocks_git_commit_all_without_registered_work_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            source = root / "src" / "app.py"
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text("print('before')\n", encoding="utf-8")
            subprocess.run(["git", "init"], cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["git", "add", "src/app.py"], cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(
                ["git", "-c", "user.name=Stage Test", "-c", "user.email=stage@example.test", "commit", "-m", "init"],
                cwd=root,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            source.write_text("print('after')\n", encoding="utf-8")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "git commit -a -m x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("commit gate", reason(result))

    def run_git(self, cwd: Path, *args: str, check: bool = True) -> None:
        subprocess.run(
            ["git", "-c", "user.name=Stage Test", "-c", "user.email=stage@example.test", *args],
            cwd=cwd,
            check=check,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    def start_resolved_merge(self, root: Path, *, worktree: Path | None = None) -> Path:
        """A repository with no open work item whose merge conflict in `src/app.py` is resolved
        and staged, so `MERGE_HEAD` exists and only the merge commit is missing. With
        `worktree`, the merge runs in a linked worktree at that path. Returns the checkout
        the merge is in."""

        root.mkdir(parents=True, exist_ok=True)
        source = root / "src" / "app.py"
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text("print('base')\n", encoding="utf-8")
        self.write_stage_file(root, "index.md", "# Stage\n")
        self.run_git(root, "init")
        self.run_git(root, "checkout", "-b", "trunk")
        self.run_git(root, "add", "src/app.py", ".stage/index.md")
        self.run_git(root, "commit", "-m", "base")
        self.run_git(root, "checkout", "-b", "side")
        source.write_text("print('side')\n", encoding="utf-8")
        self.run_git(root, "commit", "-a", "-m", "side")
        self.run_git(root, "checkout", "trunk")
        source.write_text("print('trunk')\n", encoding="utf-8")
        self.run_git(root, "commit", "-a", "-m", "trunk")
        checkout = root
        if worktree is not None:
            self.run_git(root, "worktree", "add", "-b", "merging", str(worktree), "trunk")
            checkout = worktree
        self.run_git(checkout, "merge", "side", check=False)
        (checkout / "src" / "app.py").write_text("print('resolved')\n", encoding="utf-8")
        self.run_git(checkout, "add", "src/app.py")
        return checkout

    def commit_gate_result(self, checkout: Path, command: str) -> dict:
        payload = {"tool_name": "Bash", "cwd": str(checkout), "tool_input": {"command": command}}
        return stage_guard.handle_event("pre-tool-use", payload)

    def test_allows_git_commit_that_concludes_a_merge_without_open_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = self.start_resolved_merge(Path(tmp) / "repo")

            result = self.commit_gate_result(checkout, "git commit --no-edit")

        self.assertEqual(decision(result), "allow")

    def test_allows_git_add_and_commit_that_concludes_a_merge_without_open_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = self.start_resolved_merge(Path(tmp) / "repo")

            result = self.commit_gate_result(checkout, "git add src/app.py && git commit --no-edit")

        self.assertEqual(decision(result), "allow")

    def test_allows_git_merge_continue_without_open_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = self.start_resolved_merge(Path(tmp) / "repo")

            result = self.commit_gate_result(checkout, "git merge --continue")

        self.assertEqual(decision(result), "allow")

    def test_allows_merge_commit_in_a_linked_worktree_without_open_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = self.start_resolved_merge(
                Path(tmp) / "repo", worktree=Path(tmp) / "linked"
            )

            result = self.commit_gate_result(checkout, "git commit --no-edit")

        self.assertEqual(decision(result), "allow")

    def test_allows_merge_commit_of_a_completed_item_file_with_unfinished_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = self.start_resolved_merge(Path(tmp) / "repo")
            self.write_work_item(
                checkout, status="completed", retrospective="pending", scope="src"
            )

            result = self.commit_gate_result(checkout, "git commit --no-edit")

        self.assertEqual(decision(result), "allow")

    def test_blocks_git_commit_without_open_work_after_the_merge_is_aborted(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = self.start_resolved_merge(Path(tmp) / "repo")
            self.run_git(checkout, "merge", "--abort")
            (checkout / "src" / "app.py").write_text("print('new')\n", encoding="utf-8")
            self.run_git(checkout, "add", "src/app.py")

            result = self.commit_gate_result(checkout, "git commit -m x")

        self.assertEqual(decision(result), "deny")
        self.assertIn("commit gate", reason(result))

    def test_blocks_commit_when_the_same_command_ends_the_merge_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = self.start_resolved_merge(Path(tmp) / "repo")

            result = self.commit_gate_result(
                checkout, "git merge --abort && git add src/app.py && git commit -m x"
            )

        self.assertEqual(decision(result), "deny")
        self.assertIn("commit gate", reason(result))

    def test_git_log_with_commit_word_is_not_a_completion_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "git log --grep commit"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_allows_read_only_shell_commands_for_past_paths_without_promotion_intent(self):
        commands = [
            "cat .stage/past/canon/principles.md",
            "grep foo .stage/past/canon/principles.md",
            "ls .stage/past/",
            "git log -- .stage/past/canon/principles.md",
            "git diff -- .stage/past/canon/principles.md",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "past/canon/principles.md", "# Principles\n")
            results = [
                stage_guard.handle_event(
                    "pre-tool-use",
                    {
                        "tool_name": "Bash",
                        "cwd": str(root),
                        "tool_input": {"command": command},
                    },
                )
                for command in commands
            ]

        self.assertTrue(all(decision(result) == "allow" for result in results))

    def test_allows_git_add_commit_for_consumed_past_promotion_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="completed", verification="passed", retrospective="completed", promotion="approved")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "git add .stage/past/canon/principles.md && git commit -m promote"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_allows_archive_intent_for_rejected_item_with_retrospective(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                status="rejected",
                verification="pending",
                retrospective="completed",
                retrospective_ref="R-0001",
                promotion="rejected",
            )
            self.write_promotion_intent(
                root,
                paths=[".stage/past/work/archive/items/W-0001.md"],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/work/archive/items/W-0001.md",
                    "content": "# W-0001\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_allows_archive_intent_for_planned_rejected_item_without_retrospective(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps({"schema_version": 5}),
            )
            self.write_stage_file(
                root,
                "work/planned/W-0001/_story.md",
                (
                    "---\n"
                    "id: W-0001\n"
                    "title: Rejected planned work\n"
                    "status: rejected\n"
                    "scope:\n"
                    "promotes:\n"
                    "---\n"
                    "# W-0001 Rejected planned work\n"
                ),
            )
            target = ".stage/official/work/archive/items/W-0001/_story.md"
            self.write_promotion_intent(
                root,
                paths=[target],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": target,
                    "content": "# W-0001\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_blocks_promotion_intent_for_planned_rejected_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps({"schema_version": 5}),
            )
            self.write_stage_file(
                root,
                "work/planned/W-0001/_story.md",
                (
                    "---\n"
                    "id: W-0001\n"
                    "title: Rejected planned work\n"
                    "status: rejected\n"
                    "scope:\n"
                    "promotes: .stage/official/canon/principles.md\n"
                    "---\n"
                    "# W-0001 Rejected planned work\n"
                ),
            )
            target = ".stage/official/canon/principles.md"
            self.write_promotion_intent(root, paths=[target])
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": target,
                    "content": "# Principles\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("work_item", reason(result))

    def test_blocks_archive_intent_for_rejected_item_without_retrospective(self):
        # Rejection reasons are learning assets: rejected items record their
        # completed retrospective before archiving, like completed ones.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="rejected", verification="pending", retrospective="pending", promotion="rejected")
            self.write_promotion_intent(
                root,
                paths=[".stage/past/work/archive/items/W-0001.md"],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/work/archive/items/W-0001.md",
                    "content": "# W-0001\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("retrospective", reason(result).lower())

    def test_v5_blocks_archive_intent_for_current_rejected_item_without_retrospective(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps({"schema_version": 5}),
            )
            self.write_stage_file(
                root,
                "work/current/W-0001/_story.md",
                (
                    "---\n"
                    "id: W-0001\n"
                    "title: Rejected current work\n"
                    "status: rejected\n"
                    "verification: pending\n"
                    "retrospective: pending\n"
                    "retrospective_ref:\n"
                    "promotion: rejected\n"
                    "scope:\n"
                    "promotes:\n"
                    "---\n"
                    "# W-0001 Rejected current work\n"
                ),
            )
            target = ".stage/official/work/archive/items/W-0001/_story.md"
            self.write_promotion_intent(
                root,
                paths=[target],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": target,
                    "content": "# W-0001\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("retrospective", reason(result).lower())

    def test_blocks_archive_intent_for_present_item_marked_archived(self):
        # `archived` in present is a shortcut out of the completion gates, not
        # a terminal state an archive intent accepts.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="archived", verification="pending", retrospective="pending", promotion="pending")
            self.write_promotion_intent(
                root,
                paths=[".stage/past/work/archive/items/W-0001.md"],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/work/archive/items/W-0001.md",
                    "content": "# W-0001\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("completed/rejected", reason(result))

    def test_allows_archive_intent_maintenance_for_archive_located_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "past/work/archive/items/W-0001.md",
                (
                    "---\nid: W-0001\ntitle: Old work\nstatus: archived\nverification: passed\n"
                    "retrospective: completed\nretrospective_ref: R-0001\npromotion: promoted\n"
                    "scope:\npromotes:\n---\n# W-0001\n"
                ),
            )
            self.write_promotion_intent(
                root,
                paths=[".stage/past/work/archive/items/W-0001.md"],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/work/archive/items/W-0001.md",
                    "content": "# W-0001 corrected\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_allows_archive_intent_for_v5_hierarchical_item_paths(self):
        def archived_item_text(item_id: str, title: str) -> str:
            return (
                f"---\nid: {item_id}\ntitle: {title}\nstatus: archived\n"
                "verification: passed\nretrospective: completed\n"
                "retrospective_ref:\npromotion: promoted\nscope:\npromotes:\n"
                f"---\n# {item_id} {title}\n"
            )

        cases = (
            ("items/W-0001/_story.md", "W-0001", ()),
            ("items/W-EPIC/_epic.md", "W-EPIC", ()),
            ("items/W-EPIC/W-STORY/_story.md", "W-STORY", (("W-EPIC/_epic.md", "W-EPIC"),)),
            (
                "items/W-EPIC/W-STORY/W-ACTION.md",
                "W-ACTION",
                (
                    ("W-EPIC/_epic.md", "W-EPIC"),
                    ("W-EPIC/W-STORY/_story.md", "W-STORY"),
                ),
            ),
        )
        for relative, item_id, parents in cases:
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "settings.json", json.dumps({"schema_version": 5}))
                target = f".stage/official/work/archive/{relative}"
                for parent_relative, parent_id in parents:
                    self.write_stage_file(
                        root,
                        f"official/work/archive/items/{parent_relative}",
                        archived_item_text(parent_id, "Archived parent"),
                    )
                self.write_stage_file(
                    root,
                    f"official/work/archive/{relative}",
                    archived_item_text(item_id, "Archived work"),
                )
                self.write_promotion_intent(
                    root,
                    work_item=item_id,
                    paths=[target],
                    intent_type="archive",
                )
                payload = {
                    "tool_name": "Write",
                    "cwd": str(root),
                    "tool_input": {
                        "file_path": target,
                        "content": archived_item_text(item_id, "Corrected archived work"),
                    },
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

                self.assertEqual(decision(result), "allow", reason(result) if result else "")

    def test_blocks_archive_intent_for_different_v5_hierarchical_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "settings.json", json.dumps({"schema_version": 5}))
            self.write_stage_file(
                root,
                "official/work/archive/items/W-0001/_story.md",
                (
                    "---\nid: W-0001\ntitle: Archived work\nstatus: archived\n"
                    "verification: passed\nretrospective: completed\n"
                    "retrospective_ref:\npromotion: promoted\nscope:\npromotes:\n"
                    "---\n# W-0001\n"
                ),
            )
            target = ".stage/official/work/archive/items/W-0002/_story.md"
            self.write_promotion_intent(
                root,
                work_item="W-0001",
                paths=[target],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": target,
                    "content": "# W-0002\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("work_item", reason(result))

    def test_allows_archive_intent_including_index_update(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                status="completed",
                verification="passed",
                retrospective="completed",
                retrospective_ref="R-0001",
                promotion="approved",
            )
            self.write_promotion_intent(
                root,
                paths=[
                    ".stage/past/work/archive/items/W-0001.md",
                    ".stage/past/work/archive/index.md",
                ],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/work/archive/index.md",
                    "content": "| W-0001 | completed | [item](items/W-0001.md) |\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_v4_allows_archive_intent_including_official_index_update(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "settings.json", json.dumps({"schema_version": 5}))
            self.write_work_item(
                root,
                status="completed",
                verification="passed",
                retrospective="completed",
                retrospective_ref="R-0001",
                promotion="approved",
            )
            self.write_promotion_intent(
                root,
                paths=[
                    ".stage/official/work/archive/items/W-0001.md",
                    ".stage/official/work/archive/index.md",
                ],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/official/work/archive/index.md",
                    "content": "| W-0001 | completed | [item](items/W-0001.md) |\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_blocks_archive_intent_when_target_file_does_not_match_work_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, item_id="W-0001", status="rejected", verification="pending", retrospective="pending", promotion="rejected")
            self.write_promotion_intent(
                root,
                work_item="W-0001",
                paths=[".stage/past/work/archive/items/W-0002.md"],
                intent_type="archive",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/work/archive/items/W-0002.md",
                    "content": "# W-0002\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("work_item", reason(result))

    def test_allows_non_stage_directory_named_stage_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="deploy")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": "deploy/stage/run.sh",
                    "content": "#!/bin/sh\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_blocks_cp_into_past_without_promotion_intent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cp draft.md .stage/past/canon/principles.md"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion intent", reason(result))

    def test_blocks_os_specific_script_under_dot_stage_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/hooks/run.sh",
                    "content": "#!/bin/sh\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("portability", reason(result))

    def test_stop_writes_summary_and_allows_handoff_with_open_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active")

            result = stage_guard.handle_event("stop", {"cwd": str(root), "session_id": "sess-a"})
            summary = root / ".stage" / ".runtime" / "sessions" / "sess-a.md"

            # Stop output carries only systemMessage: Codex accepts `decision`
            # only as the literal "block", so approve/continue keys are omitted.
            self.assertEqual(set(result), {"systemMessage"})
            self.assertIn("session summary saved", result["systemMessage"])
            self.assertTrue(summary.exists())
            self.assertIn("Stage Session Summary", summary.read_text(encoding="utf-8"))

    def test_main_result_is_json_serializable(self):
        result = stage_guard.handle_event(
            "pre-tool-use",
            {"tool_name": "Bash", "tool_input": {"command": "true"}},
        )
        json.dumps(result, ensure_ascii=False)

    def test_governed_path_from_settings_requires_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps({"schema_version": 5, "governance": {"paths": ["designs"]}}),
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "designs/home-mock.fig", "content": "binary"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration gate", reason(result))

    def test_governed_path_allows_registered_non_code_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps({"schema_version": 5, "governance": {"paths": ["designs"]}}),
            )
            self.write_work_item(root, status="active", scope="designs")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "designs/home-mock.fig", "content": "binary"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_governed_extensions_override_covers_documents(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps({"schema_version": 5, "governance": {"extensions": [".md"]}}),
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "docs/product-plan.md", "content": "# plan"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration gate", reason(result))

    def test_archive_intent_moves_retrospective_with_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                status="completed",
                verification="passed",
                retrospective="completed",
                retrospective_ref="R-0001",
                promotion="approved",
            )
            self.write_promotion_intent(
                root,
                intent_type="archive",
                paths=[
                    ".stage/past/work/archive/items/W-0001.md",
                    ".stage/past/work/archive/retrospectives/R-0001.md",
                ],
            )

            item_result = stage_guard.handle_event(
                "pre-tool-use",
                {
                    "tool_name": "Write",
                    "cwd": str(root),
                    "tool_input": {
                        "file_path": ".stage/past/work/archive/items/W-0001.md",
                        "content": "---\nid: W-0001\nstatus: archived\n---\n",
                    },
                },
            )
            retro_result = stage_guard.handle_event(
                "pre-tool-use",
                {
                    "tool_name": "Write",
                    "cwd": str(root),
                    "tool_input": {
                        "file_path": ".stage/past/work/archive/retrospectives/R-0001.md",
                        "content": "---\nid: R-0001\nwork_item: W-0001\n---\n",
                    },
                },
            )

        self.assertEqual(decision(item_result), "allow")
        self.assertEqual(decision(retro_result), "allow")

    def test_broad_default_governs_documents(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "docs/product-plan.md", "content": "# plan"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration gate", reason(result))

    def test_broad_default_allows_registered_document_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="docs")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "docs/product-plan.md", "content": "# plan"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_exclude_paths_opt_out_of_governance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps({"governance": {"exclude_paths": ["notes"]}}),
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "notes/scratch.md", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_absolute_path_outside_workspace_is_not_governed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "/tmp/elsewhere/scratch.py", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_hierarchy_gate_blocks_unknown_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/items/W-0002.md",
                    "content": "---\nid: W-0002\nparent: W-9999\nstatus: active\n---\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("hierarchy gate", reason(result))

    def test_hierarchy_gate_blocks_open_child_under_finalized_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                item_id="W-0001",
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/items/W-0002.md",
                    "content": "---\nid: W-0002\nparent: W-0001\nstatus: active\n---\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("finalized parent", reason(result))

    def test_hierarchy_gate_allows_child_under_open_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, item_id="W-0001", status="active")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/items/W-0002.md",
                    "content": "---\nid: W-0002\nparent: W-0001\nstatus: active\n---\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")
        self.assertIn("Stage work context", additional_context(result))

    def test_hierarchy_gate_uses_planned_folder_parent_without_parent_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "settings.json", '{"schema_version": 5}\n')
            self.write_stage_file(
                root,
                "work/planned/W-00000001/_epic.md",
                "---\nid: W-00000001\nstatus: rejected\n---\n",
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": (
                        ".stage/work/planned/W-00000001/W-00000002/_story.md"
                    ),
                    "content": "---\nid: W-00000002\nstatus: captured\n---\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("finalized", reason(result))

    def test_hierarchy_gate_blocks_flat_card_but_allows_root_documents(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "settings.json", '{"schema_version": 5}\n')
            results = {}
            for relative in (
                "work/planned/W-00000002.md",
                "work/current/W-00000002.md",
                "work/planned/index.md",
                "work/planned/README.md",
                "work/planned/_template.md",
            ):
                payload = {
                    "tool_name": "Write",
                    "cwd": str(root),
                    "tool_input": {
                        "file_path": f".stage/{relative}",
                        "content": "# Planned work\n",
                    },
                }
                results[relative] = stage_guard.handle_event("pre-tool-use", payload)

        for relative in (
            "work/planned/W-00000002.md",
            "work/current/W-00000002.md",
        ):
            with self.subTest(relative=relative):
                self.assertEqual(decision(results[relative]), "deny")
                self.assertIn("hierarchy gate", reason(results[relative]))
        for relative in (
            "work/planned/index.md",
            "work/planned/README.md",
            "work/planned/_template.md",
        ):
            with self.subTest(relative=relative):
                self.assertEqual(decision(results[relative]), "allow")

    def test_hierarchy_gate_blocks_action_without_story_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "settings.json", '{"schema_version": 5}\n')
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": (
                        ".stage/work/planned/W-00000001/W-00000002.md"
                    ),
                    "content": "---\nid: W-00000002\nstatus: captured\n---\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("story", reason(result).lower())

    def test_hierarchy_gate_blocks_multiedit_with_unknown_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "MultiEdit",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/items/W-00000002.md",
                    "edits": [
                        {
                            "old_string": "",
                            "new_string": "---\nid: W-00000002\nparent: W-99999999\nstatus: active\n---\n",
                        }
                    ],
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("parent work item not found", reason(result))

    def test_hierarchy_gate_blocks_apply_patch_with_unknown_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {
                    "input": (
                        "*** Begin Patch\n"
                        "*** Add File: .stage/present/work/items/W-00000002.md\n"
                        "+---\n"
                        "+id: W-00000002\n"
                        "+parent: W-99999999\n"
                        "+status: active\n"
                        "+---\n"
                        "*** End Patch\n"
                    ),
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("parent work item not found", reason(result))

    def test_hierarchy_gate_blocks_apply_patch_move_with_unknown_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "draft.md").write_text("---\nid: W-00000002\nstatus: active\n---\n", encoding="utf-8")
            payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {
                    "input": (
                        "*** Begin Patch\n"
                        "*** Update File: draft.md\n"
                        "*** Move to: .stage/present/work/items/W-00000002.md\n"
                        "+parent: W-99999999\n"
                        "*** End Patch\n"
                    ),
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("parent work item not found", reason(result))

    def test_hierarchy_gate_applies_multiedit_fragments_sequentially(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, item_id="W-00000001", status="active")
            payload = {
                "tool_name": "MultiEdit",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/items/W-00000002.md",
                    "edits": [
                        {
                            "old_string": "",
                            "new_string": "---\nid: W-00000002\nparent: W-99999999\nstatus: active\n---\n",
                        },
                        {
                            "old_string": "parent: W-99999999",
                            "new_string": "parent: W-00000001",
                        },
                    ],
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")
        self.assertIn("Stage work context", additional_context(result))

    def test_hierarchy_gate_allows_partial_edit_of_completed_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                item_id="W-00000001",
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
            )
            self.write_stage_file(
                root,
                "present/work/items/W-00000002.md",
                (
                    "---\n"
                    "id: W-00000002\n"
                    "parent:\n"
                    "status: completed\n"
                    "verification: passed\n"
                    "retrospective: completed\n"
                    "promotion: approved\n"
                    "scope:\n"
                    "promotes:\n"
                    "---\n"
                ),
            )
            payload = {
                "tool_name": "Edit",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/items/W-00000002.md",
                    "old_string": "parent:",
                    "new_string": "parent: W-00000001",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_question_gate_reminds_once_then_allows(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {"tool_name": "AskUserQuestion", "cwd": str(root), "tool_input": {}}

            first = stage_guard.handle_event("pre-tool-use", payload)
            second = stage_guard.handle_event("pre-tool-use", payload)
            third = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(first), "deny")
        self.assertIn("question gate", reason(first))
        self.assertEqual(decision(second), "allow")
        self.assertEqual(decision(third), "deny")

    def test_question_gate_ignores_projects_without_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            payload = {"tool_name": "AskUserQuestion", "cwd": tmp, "tool_input": {}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_concurrent_intents_consume_only_the_matching_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                item_id="W-0001",
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
                promotes=".stage/past/canon/principles.md",
            )
            self.write_work_item(
                root,
                item_id="W-0002",
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
                promotes=".stage/past/canon/vocabulary.md",
            )
            self.write_promotion_intent(root, work_item="W-0001")
            other = self.write_promotion_intent(
                root, work_item="W-0002", paths=[".stage/past/canon/vocabulary.md"]
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/canon/principles.md",
                    "content": "# Principles\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            consumed = root / ".stage" / ".runtime" / "intents" / "W-0001.json"

            self.assertEqual(decision(result), "allow")
            self.assertFalse(consumed.exists())
            self.assertTrue(other.exists())

    def test_question_gate_is_session_scoped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            ask_a = {"tool_name": "AskUserQuestion", "cwd": str(root), "session_id": "sess-a", "tool_input": {}}
            ask_b = {"tool_name": "AskUserQuestion", "cwd": str(root), "session_id": "sess-b", "tool_input": {}}

            first_a = stage_guard.handle_event("pre-tool-use", ask_a)
            first_b = stage_guard.handle_event("pre-tool-use", ask_b)
            second_a = stage_guard.handle_event("pre-tool-use", ask_a)
            second_b = stage_guard.handle_event("pre-tool-use", ask_b)

        # Each session gets its own reminder; another session's pending question
        # must not consume it.
        self.assertEqual(decision(first_a), "deny")
        self.assertEqual(decision(first_b), "deny")
        self.assertEqual(decision(second_a), "allow")
        self.assertEqual(decision(second_b), "allow")

    def write_call(self, root: Path, path: str, session: str = "sess-purpose") -> dict:
        return stage_guard.handle_event(
            "pre-tool-use",
            {
                "tool_name": "Write",
                "cwd": str(root),
                "session_id": session,
                "tool_input": {"file_path": path, "content": "x\n"},
            },
        )

    def test_card_context_comes_once_per_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_purpose_reminder_fixture(root)

            first = self.write_call(root, "stage/hooks/new_gate.py")
            again = self.write_call(root, "stage/hooks/new_gate.py")
            out_of_scope = self.write_call(root, "src/app.py")
            other_session = self.write_call(root, "src/app.py", "sess-other")

        for result in (first, other_session):
            context = additional_context(result)
            self.assertEqual(decision(result), "allow")
            self.assertIn("Scope for W-0003: stage/hooks/", context)
            self.assertIn("Report every scope boundary crossing.", context)
            for line in ("Theme TH-0001", "Milestone M-0001", "Epic W-0001",
                         "Story W-0002", "Action W-0003"):
                self.assertIn(line, context)
        self.assertEqual({}, again)
        self.assertEqual({}, out_of_scope)

    def test_card_context_of_a_session_at_work_survives_the_pruning_of_old_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_purpose_reminder_fixture(root)
            self.assertNotEqual({}, self.write_call(root, "src/app.py", "s"))
            marker = root / ".stage/.runtime/card-context/s--W-0003"
            os.utime(marker, (1_000_000, 1_000_000))
            self.assertEqual({}, self.write_call(root, "src/app.py", "s"))
            stage_guard.handle_event("session-start", {"cwd": tmp, "session_id": "other"})

            self.assertEqual({}, self.write_call(root, "src/app.py", "s"))
            self.assertEqual([marker.name], [path.name for path in marker.parent.iterdir()])

    def test_cards_given_at_the_same_time_are_all_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage_root = Path(tmp) / ".stage"
            stage_root.mkdir()
            unseen = stage_card_context._unseen
            write = Path.write_text

            def other_card_first(path, *args, **kwargs):
                with patch.object(Path, "write_text", write):
                    unseen(stage_root, "s", {"W-2": "two"})
                return write(path, *args, **kwargs)

            with patch.object(Path, "write_text", other_card_first):
                self.assertEqual(["W-1"], unseen(stage_root, "s", {"W-1": "one"}))

            self.assertEqual([], unseen(stage_root, "s", {"W-1": "one", "W-2": "two"}))

    def test_card_context_comes_again_when_the_card_or_a_purpose_changed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            card = self.write_purpose_reminder_fixture(root)
            self.write_call(root, "stage/hooks/a.py")
            text = card.read_text(encoding="utf-8")

            card.write_text(text + "\n## Progress\n\nDone one step.\n", encoding="utf-8")
            progress = self.write_call(root, "stage/hooks/a.py")
            card.write_text(
                text.replace("Show the current action", "Show the new purpose"), encoding="utf-8"
            )
            purpose = self.write_call(root, "stage/hooks/a.py")
            card.write_text(
                card.read_text(encoding="utf-8").replace("stage/hooks/", "stage/docs/"),
                encoding="utf-8",
            )
            scope = self.write_call(root, "stage/hooks/a.py")

        self.assertEqual({}, progress)
        self.assertIn("Show the new purpose", additional_context(purpose))
        self.assertIn("Scope for W-0003: stage/docs/", additional_context(scope))

    def test_card_context_comes_when_work_moves_to_another_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, item_id="W-0001", scope="one")
            self.write_work_item(root, item_id="W-0002", scope="two")

            first = additional_context(self.write_call(root, "one/a.py"))
            second = additional_context(self.write_call(root, "two/a.py"))
            back = self.write_call(root, "one/a.py")

        self.assertIn("W-0001", first)
        self.assertNotIn("W-0002", first)
        self.assertIn("W-0002", second)
        self.assertNotIn("W-0001", second)
        self.assertEqual({}, back)

    def test_card_context_outside_every_scope_is_one_line_and_gives_no_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, item_id="W-0001", scope="one")
            self.write_work_item(root, item_id="W-0002", scope="two")

            def given(path: str, session: str = "s") -> str:
                return additional_context(self.write_call(root, path, session))

            self.assertEqual("", given(".stage/state/notes.md"))
            outside = given("README.md")
            self.assertIn("no open card's scope covers", outside)
            self.assertNotIn("W-000", outside)
            self.assertEqual("", given("docs/a.md"))
            denied = stage_guard.handle_event(
                "pre-tool-use",
                {"tool_name": "Bash", "cwd": tmp, "tool_input": {"command": "rm -rf .stage"}},
            )
            self.assertEqual("deny", decision(denied))
            self.assertNotIn("W-000", reason(denied))
            covered = given("one/a.py")
            self.assertIn("W-0001", covered)
            self.assertNotIn("W-0002", covered)

            self.write_work_item(root, item_id="W-0003", scope="'*'")
            anywhere = given("README.md", "t")
            self.assertIn("W-0003", anywhere)
            self.assertNotIn("W-0001", anywhere)

    def test_card_context_of_many_candidate_cards_is_one_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for number in range(1, 9):
                self.write_work_item(root, item_id=f"W-{number:04}", scope="src")

            first = additional_context(self.write_call(root, "src/a.py"))
            again = self.write_call(root, "src/a.py")

        self.assertIn("work/current", first)
        self.assertNotIn("W-0001", first)
        self.assertEqual(1, len(first.splitlines()))
        self.assertEqual({}, again)

    def test_a_write_to_a_card_brings_that_card_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cards = [
                self.write_work_item(
                    root, item_id=f"W-{number:04}", scope="'*'" if number == 8 else "src"
                )
                for number in range(1, 9)
            ]
            relative = additional_context(
                self.write_call(root, cards[1].relative_to(root).as_posix())
            )
            absolute = additional_context(self.write_call(root, str(cards[2])))

        for number, context in ((2, relative), (3, absolute)):
            self.assertIn(f"Scope for W-{number:04}: src", context)
            self.assertEqual(1, context.count("Scope for W-"))

    def test_a_write_to_a_record_brings_its_own_card_and_hides_no_other(self):
        story = {"W-1/_story.md": "", "W-1/W-2.md": "src/2", "W-1/W-3.md": "src/3"}
        epic = {"W-1/_epic.md": "", "W-1/W-4/_story.md": "", "W-1/W-4/W-2.md": "src/2",
                "W-1/W-4/W-3.md": "src/3"}
        alone = {"W-1/_story.md": "src/1", "W-5/_story.md": "src/5"}
        single = {"W-1/_story.md": "", "W-1/W-2.md": "src/2"}
        everything = {**story, "W-5/_story.md": "'*'"}
        # The cards, the driver's card, the changed record, the cards it brings, and the cards a
        # write to src/2/a.py brings after it.
        table = (
            (story, "", "W-1/_story.md", [], ["W-2"]),
            (story, "", "W-1/W-2.md", ["W-2"], []),
            (story, "", "W-1/notes.md", [], ["W-2"]),
            (story, "W-1/W-2.md", "W-1/_story.md", ["W-2"], []),
            (story, "W-1/W-2.md", "W-1/W-3.md", ["W-2"], []),
            (epic, "", "W-1/_epic.md", [], ["W-2"]),
            (epic, "", "W-1/W-4/_story.md", [], ["W-2"]),
            (epic, "", "W-1/W-4/W-3.md", ["W-3"], ["W-2"]),
            (epic, "", "W-1/W-4/notes.md", [], ["W-2"]),
            (alone, "", "W-1/_story.md", ["W-1"], []),
            (alone, "", "W-1/notes.md", [], []),
            (single, "", "W-1/_story.md", ["W-2"], []),
            (single, "", "W-1/notes.md", ["W-2"], []),
            (everything, "", "W-1/_story.md", [], ["W-2", "W-5"]),
            (everything, "", "W-1/W-2.md", ["W-2"], ["W-5"]),
            (everything, "", "W-1/notes.md", ["W-5"], ["W-2"]),
        )
        for cards, selected, changed, first, second in table:
            with self.subTest(cards=list(cards), selected=selected, changed=changed):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    for name, scope in cards.items():
                        path = Path(name)
                        under = path.parent
                        own = path.stem
                        if own.startswith("_"):
                            own, under = under.name, under.parent
                        self.write_stage_file(
                            root,
                            f"work/current/{name}",
                            f"---\nid: {own}\ntitle: T\nstatus: active\nparent: {under.name}\n"
                            f"scope: {scope}\n---\n# {own} T\n",
                        )
                    self.write_stage_file(root, "settings.json", '{"schema_version": 5}')
                    current = root / ".stage/work/current"
                    driver = str(current / selected) if selected else ""
                    with patch.dict(os.environ, {"STAGE_WORK_ITEM_PATH": driver}):
                        given = [
                            re.findall(
                                r"Scope for (W-\d)",
                                additional_context(self.write_call(root, path, "s")),
                            )
                            for path in (f".stage/work/current/{changed}", "src/2/a.py")
                        ]
                self.assertEqual([first, second], given)

    def test_a_refusal_for_want_of_a_card_gives_the_command_of_this_plugin(self):
        script = Path(stage_guard.__file__).resolve().parents[1]
        script = script / "skills/stage-work/register_work.py"
        self.assertTrue(script.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, item_id="W-0001", status="completed")
            (root / "a.py").write_text("x\n", encoding="utf-8")
            subprocess.run(["git", "init", "-q", tmp], check=True)
            commit = {"tool_name": "Bash", "tool_input": {"command": "git add a.py && git commit -m x"}}
            write = {"tool_name": "Write", "tool_input": {"file_path": "a.py", "content": "x"}}
            for platform, python in (("darwin", "python3"), ("win32", "python")):
                for call in (commit, write):
                    with self.subTest(platform=platform, call=call["tool_name"]):
                        with patch("stage_programs.python_name", return_value=python):
                            result = stage_guard.handle_event(
                                "pre-tool-use", {"cwd": tmp, **call}
                            )
                        self.assertEqual("deny", decision(result))
                        self.assertIn(f'`{python} "{script.as_posix()}"`', reason(result))

    def test_card_context_is_silent_for_calls_that_change_nothing_in_the_project(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp)
            self.write_purpose_reminder_fixture(root)
            calls = (
                ("Read", {"file_path": "stage/hooks/stage_guard.py"}),
                ("Bash", {"command": "git status && ls stage"}),
                ("Bash", {"command": f"echo x > {scratch}/note.txt"}),
                ("Write", {"file_path": f"{scratch}/note.txt", "content": "x"}),
            )
            for name, tool_input in calls:
                with self.subTest(name=name, tool_input=tool_input):
                    self.assertEqual(
                        {},
                        stage_guard.handle_event(
                            "pre-tool-use",
                            {"tool_name": name, "cwd": str(root), "tool_input": tool_input},
                        ),
                    )

    def refused_paths(self, root: Path, payload: dict) -> str:
        """The project paths the registration gate refuses, with no open card."""
        result = stage_guard.handle_event("pre-tool-use", {"cwd": str(root), **payload})
        if decision(result) == "allow":
            return ""
        self.assertIn("registration gate", reason(result))
        named = reason(result).partition("Targets without active work: ")[2]
        return ", ".join(
            stage_guard.entry_relative_to_workspace(path, root) for path in named.split(", ")
        )

    def named_paths(self, root: Path, payload: dict) -> str:
        """The project paths a shell write may land on, which the registration gate judges."""
        operands = stage_guard.mutation_targets({"cwd": str(root), **payload}, "Bash", root)[3]
        project = root.resolve()
        relative = [
            stage_guard.entry_relative_to_workspace(path, root)
            for operand in operands
            for path in operand
            if not path.startswith("~")
            and stage_guard.is_relative_to(stage_guard.real_path(root / path), project)
        ]
        return ", ".join(dict.fromkeys(relative))

    def test_registration_gate_leaves_out_paths_the_call_does_not_change(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            # Outside the workspace, but neither a device nor a temporary folder.
            outside = Path(root.resolve().anchor) / "stage-test-not-scratch" / "notes.md"
            cases = {
                "discarded output": {
                    "tool_name": "Bash",
                    "tool_input": {"command": "python3 -m unittest -q > /dev/null 2>&1"},
                },
                "file in the OS temporary folder": {
                    "tool_name": "Bash",
                    "tool_input": {"command": f"cp stage/hooks/x.py {scratch}/copy.py"},
                },
                "variable naming a temporary folder": {
                    "tool_name": "Bash",
                    "tool_input": {"command": 'cp stage/hooks/x.py "$STAGE_TEST_SCRATCH/copy.py"'},
                },
                "Write to a file outside the workspace": {
                    "tool_name": "Write",
                    "tool_input": {"file_path": str(outside), "content": "x\n"},
                },
                "redirect into a file outside the workspace": {
                    "tool_name": "Bash",
                    "tool_input": {"command": f"echo x > {outside}"},
                },
                "variable assigned earlier in the same command": {
                    "tool_name": "Bash",
                    "tool_input": {
                        "command": f"NOTE={outside} && sed -i '' s/a/b/ \"$NOTE\"",
                    },
                },
                "commit in another repository after cd": {
                    "tool_name": "Bash",
                    "tool_input": {
                        "command": f"cd {scratch} && git add README.md web "
                        "&& git commit -qm x",
                    },
                },
                "commit in another repository through git -C": {
                    "tool_name": "Bash",
                    "tool_input": {
                        "command": f"git -C {outside.parent} commit -m x -- README.md",
                    },
                },
                "braced variable assigned earlier in the same command": {
                    "tool_name": "Bash",
                    "tool_input": {
                        "command": f"export DIR='{scratch}'; cp stage/hooks/x.py \"${{DIR}}/c.py\"",
                    },
                },
            }
            with patch.dict(os.environ, {"STAGE_TEST_SCRATCH": scratch}):
                for label, payload in cases.items():
                    with self.subTest(case=label):
                        self.assertEqual("", self.refused_paths(root, payload))

    def test_registration_gate_refuses_writes_that_land_in_the_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            cases = {
                "project file outside scope beside a transcript": (
                    {
                        "transcript_path": "/home/someone/.claude/projects/p/session.jsonl",
                        "tool_name": "Write",
                        "tool_input": {"file_path": "src/app.py", "content": "x\n"},
                    },
                    "src/app.py",
                ),
                "transcript path of an Edit": (
                    {
                        "transcript_path": "/home/someone/.claude/projects/p/session.jsonl",
                        "tool_name": "Edit",
                        "tool_input": {
                            "file_path": "stage/hooks/x.py", "old_string": "a", "new_string": "b"
                        },
                    },
                    "stage/hooks/x.py",
                ),
                "variable that expands into the project": (
                    {
                        "tool_name": "Bash",
                        "tool_input": {"command": 'echo x > "$STAGE_TEST_ROOT/src/app.py"'},
                    },
                    "src/app.py",
                ),
                "variable the hook cannot expand": (
                    {
                        "tool_name": "Bash",
                        "tool_input": {"command": 'echo x > "$STAGE_TEST_UNSET/out.txt"'},
                    },
                    "",
                ),
                "variable assigned in the same command that points into the project": (
                    {
                        "tool_name": "Bash",
                        "tool_input": {
                            "command": f'PROJECT="{root}"; echo x > "$PROJECT/src/app.py"',
                        },
                    },
                    "src/app.py",
                ),
                "same-command assignment wins over the hook environment": (
                    {
                        "tool_name": "Bash",
                        "tool_input": {
                            "command": f'STAGE_TEST_ELSEWHERE={root} && echo x > '
                            '"$STAGE_TEST_ELSEWHERE/src/app.py"',
                        },
                    },
                    "src/app.py",
                ),
            }
            environment = {
                "STAGE_TEST_ROOT": str(root),
                "STAGE_TEST_ELSEWHERE": str(Path(root.resolve().anchor) / "elsewhere"),
            }
            with patch.dict(os.environ, environment):
                os.environ.pop("STAGE_TEST_UNSET", None)
                for label, (payload, expected) in cases.items():
                    with self.subTest(case=label):
                        self.assertEqual(expected, self.refused_paths(root, payload))

    def test_assignment_text_inside_an_argument_does_not_expand_a_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            # `X=/elsewhere` is an argument to echo here, not an assignment.
            message = self.refused_paths(
                root,
                {
                    "tool_name": "Bash",
                    "tool_input": {"command": 'echo X=/elsewhere > "src/$X/out.txt"'},
                },
            )
            self.assertEqual("src/$X/out.txt", message)

    def test_registration_gate_expands_a_same_command_variable_after_cd_into_a_folder(self):
        # The shell parser anchors `"$S/a.md"` at the folder a `cd` entered, so the target
        # reaches the report as `src/$S/a.md` and the variable no longer leads it (O-00000057).
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "src").mkdir(exist_ok=True)
            left_out = {
                "heredoc into a variable after cd": (
                    f"cd src && S={scratch} && cat > \"$S/a.md\" <<'EOF'\nerrors=0\nEOF"
                ),
                "redirect into a braced variable after cd": (
                    f'cd src; S={scratch}; echo x > "${{S}}/a.md"'
                ),
            }
            for label, command in left_out.items():
                with self.subTest(case=label):
                    self.assertEqual(
                        "",
                        self.refused_paths(
                            root, {"tool_name": "Bash", "tool_input": {"command": command}}
                        ),
                    )
            still_named = {
                "relative value stays under the cd folder": (
                    'cd src && S=notes && echo x > "$S/a.md"',
                    "src/notes/a.md",
                ),
                "absolute value that points into the project": (
                    f'cd src && S={root}/lib && echo x > "$S/a.md"',
                    "lib/a.md",
                ),
                "variable in the middle of an operand is left as written": (
                    f'cd src && S={scratch} && echo x > "out/$S/a.md"',
                    "src/out/$S/a.md",
                ),
            }
            for label, (command, expected) in still_named.items():
                with self.subTest(case=label):
                    self.assertEqual(
                        expected,
                        self.refused_paths(
                            root, {"tool_name": "Bash", "tool_input": {"command": command}}
                        ),
                    )

    def test_shell_targets_read_a_variable_where_the_command_uses_it(self):
        # A target used to be matched back to the command's words after the parse, which read a
        # later assignment, missed a redirect glued to its operand, and took another word for
        # the operand (W-00000471, measurement-w471.md).
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "src").mkdir(exist_ok=True)
            cases = {
                "redirect glued to its operand after cd": (
                    f'cd src && S={scratch} && echo x >"$S/a.md"',
                    "",
                ),
                "append glued to its operand after cd": (
                    f'cd src && S={scratch} && echo x >>"$S/a.md"',
                    "",
                ),
                "folder operand with a trailing slash after cd": (
                    f'cd src && S={scratch} && cp a.py "$S/"',
                    "",
                ),
                "home folder written with a tilde": ("echo x > ~/notes.txt", ""),
                "assigned an outside path only after the write": (
                    f'S=lib/a.py && echo x > "$S" && S={scratch}/x',
                    "lib/a.py",
                ),
                "one variable used under two values": (
                    f'S={scratch}/x && echo x > "$S" && S=lib/a.py && echo x > "$S"',
                    "lib/a.py",
                ),
                "a read operand does not stand for the write operand": (
                    f'cd src && S={scratch} && cat "$S/a.md" > "out/$S/a.md"',
                    "src/out/$S/a.md",
                ),
                "a later value from a substitution of several words is unknown": (
                    f'S={scratch}; S=$(git rev-parse --show-toplevel)/lib; echo x > "$S/a.py"',
                    "",
                ),
                "a later value from backticks of several words is unknown": (
                    f'S={scratch}; S=`git rev-parse --show-toplevel`/lib; echo x > "$S/a.py"',
                    "",
                ),
                "a later array value is unknown": (
                    f'S={scratch}; S=(lib src); echo x > "$S/a.py"',
                    "",
                ),
                "a later value with a trailing comment": (
                    f'S={scratch}/x; S=lib/a.py # note\necho x > "$S"',
                    "lib/a.py",
                ),
                "an outside value with a trailing comment": (
                    f'S={scratch} # scratch folder\necho x > "$S/a.md"',
                    "",
                ),
                "a later value whose expansion holds a space is unknown": (
                    f'S={scratch}/x; S=${{T// /_}}.py; echo x > "$S"',
                    "",
                ),
                "an appended variable beside the assignment": (
                    f'S={scratch}/x; S=lib/a.py T+=foo; echo x > "$S"',
                    "lib/a.py",
                ),
                "a value appended to the variable is unknown": (
                    f'S={scratch}; S+=/../a.py; echo x > "$S"',
                    "",
                ),
                "a value a later pass of a loop uses": (
                    f'S={scratch}/x; for i in 1 2; do echo x > "$S"; S=lib/a.py; done',
                    "lib/a.py",
                ),
                "a value a function uses when it is called": (
                    f'S={scratch}; w() {{ echo x > "$S/a.py"; }}; S=lib; w',
                    "lib/a.py",
                ),
                "an outside value that a condition may skip": (
                    f'S=lib; false && S={scratch}; echo x > "$S/a.py"',
                    "lib/a.py",
                ),
                "an outside value set only in a subshell": (
                    f'S=lib; (S={scratch}; true); echo x > "$S/a.py"',
                    "lib/a.py",
                ),
                "a value read at run time is unknown": (
                    f'S={scratch}; read -r S < names.txt; echo x > "$S/a.py"',
                    "$S/a.py",
                ),
                "a loop variable takes the listed words": (
                    f'S={scratch}; for S in lib notes; do echo x > "$S/a.py"; done',
                    "lib/a.py, notes/a.py",
                ),
                "a loop variable from a substitution names a file here": (
                    'cd src; for S in $(ls); do echo x > "$S"; done',
                    "src/$S",
                ),
                "names read in an outside folder": (
                    f'cd {scratch}; while read -r f; do echo x > "$f"; done < names.txt',
                    "",
                ),
                "a temporary file from mktemp": (
                    f'cd {scratch} && T=$(mktemp -d) && echo x > "$T/a.md"',
                    "",
                ),
                "a copy into a folder from mktemp": (
                    'T=$(mktemp -d); cp -r lib "$T/"',
                    "",
                ),
                "a cd to a folder from mktemp may fail": (
                    'T=$(mktemp -d); cd "$T"; echo x > lib/a.py',
                    "lib/a.py",
                ),
                "mktemp in a folder the command names": (
                    'export TMPDIR=lib; T=$(mktemp -d); echo x > "$T/a.py"',
                    "",
                ),
                "a variable only a branch sets may be empty": (
                    f'if [ -n "$NO_X" ]; then S={scratch}/; fi; echo x > "${{S}}lib/a.py"',
                    "lib/a.py",
                ),
                "a variable only the far side of && sets may be empty": (
                    f'[ -n "$NO_X" ] && S={scratch}/; echo x > "${{S}}lib/a.py"',
                    "lib/a.py",
                ),
                "a variable set before the loop that uses it is not empty": (
                    f'S={scratch}/run; for i in 1 2; do ls; done > "${{S}}.log"',
                    "",
                ),
                "a chain that goes on into a loop keeps what it set": (
                    f'ls && S={scratch}/run && for i in 1 2; do ls > "${{S}}.log"; done',
                    "",
                ),
                "the shell's own folder after a cd back through a variable": (
                    f'R=$PWD; cd {scratch}; ls; cd "$R"; echo x > "$PWD/lib/a.py"',
                    "",
                ),
                "a cd back through a variable": (
                    f'R=$(pwd); cd {scratch}; ls; cd "$R/lib"; echo x > a.py',
                    "lib/a.py",
                ),
                "a cd back through OLDPWD": (
                    f'cd {scratch}; ls; cd "$OLDPWD"; echo x > lib/a.py',
                    "lib/a.py",
                ),
                "the shell's own folder after a cd the hook cannot follow": (
                    f'cd {scratch}; read -r d < d.txt; cd "$d"; echo x > "$PWD/lib/a.py"',
                    "",
                ),
                "numbered files in the folder above": (
                    f'for i in $(seq 3); do echo x > "{root.parent}/$i.txt"; done',
                    "",
                ),
                "an assignment before export": (
                    f'S={scratch}; S=lib export S; echo x > "$S/a.py"',
                    "lib/a.py",
                ),
                "an export behind another assignment": (
                    f'S={scratch}; X=1 export S=lib; echo x > "$S/a.py"',
                    "lib/a.py",
                ),
                "a loop over many names in an outside folder": (
                    f'cd {scratch}; for f in {" ".join(f"n{i}" for i in range(60))}; '
                    'do echo x > "$f"; done',
                    "",
                ),
                "a folder named ~ here": (
                    "echo x > ./~/a.py",
                    "~/a.py",
                ),
                "a folder named ~ in the shell's own folder": (
                    'echo x > "$PWD/~/a.py"',
                    "~/a.py",
                ),
                "a default value for a variable a branch may set": (
                    f'if [ -n "$NO_X" ]; then S={scratch}; fi; : "${{S:=lib}}"; '
                    'echo x > "$S/a.py"',
                    "lib/a.py",
                ),
                "an outside default value": (
                    f': "${{S:={scratch}/run}}"; echo x > "$S.log"',
                    "",
                ),
                "a write in an outside folder in a subshell": (
                    f'(cd {scratch} && echo x > a.py)',
                    "",
                ),
                "a write after a subshell that changed the folder": (
                    f'(cd {scratch} && ls) && echo x > lib/a.py',
                    "lib/a.py",
                ),
                "a redirect behind a subshell that changed the folder": (
                    f'S=lib; (cd {scratch} && ls) > "$S/a.py"',
                    "lib/a.py",
                ),
                "a write after a subshell in a subshell": (
                    f'(cd {scratch} && (ls)); echo x > lib/a.py',
                    "lib/a.py",
                ),
                "a write after a subshell with a quoted parenthesis": (
                    f'(cd {scratch} && grep "print(" a); echo x > lib/a.py',
                    "lib/a.py",
                ),
                "a value a loop sets after the subshell that uses it": (
                    f'S={scratch}; for i in 1 2; do (echo x > "$S/a.py"); S=lib; done',
                    "lib/a.py",
                ),
                "a case in a subshell": (
                    f'S={scratch}\n(\n  S=lib\n  case "$1" in\n    a) ls ;;\n  esac\n'
                    '  echo x > "$S/a.py"\n)',
                    "lib/a.py",
                ),
                "a function whose body is a subshell": (
                    f'S={scratch}\nw ()\n(\n  echo x > "$S/a.py"\n)\nS=lib\nw',
                    "lib/a.py",
                ),
                "a cd to a pattern in the project": (
                    f'cd {scratch}; cd {root.as_posix()}/sr*; echo x > a.py',
                    "src/a.py",
                ),
                "a cd back after one that may not have run": (
                    f'cd {scratch} || cd -; cd -; echo x > lib/a.py',
                    "lib/a.py",
                ),
                "a cd back in a subshell": (
                    f'cd {scratch}; (cd "$OLDPWD" && echo x > lib/a.py)',
                    "lib/a.py",
                ),
                "a function between an assignment and its use": (
                    f'S={scratch}/run; w () {{ ls; }}; w > "$S.log"',
                    "",
                ),
                "a variable only a subshell sets may be empty": (
                    f'(S={scratch}/); echo x > "${{S}}lib/a.py"',
                    "",
                ),
                "a quoted mark in a branch opens no block": (
                    f"if false; then S={scratch}/; sed 's/$(X/y/' a; fi; "
                    'echo x > "${S}lib/a.py"',
                    "lib/a.py",
                ),
                "one of two values each side of a test sets": (
                    f'[ -d x ] && S={scratch}/a || S={scratch}/b; echo x > "${{S}}lib/a.py"',
                    "",
                ),
                "a value inside a path that may be unreadable": (
                    f'S=../x; [ -n "$NO_X" ] && S=$NO_X; echo x > "{root}/$S/a.py"',
                    "$S/a.py",
                ),
                "a mark inside a word is no comment": (
                    'S=lib; echo $(date +%s)#x > "$S/a.py"',
                    "lib/a.py",
                ),
                "a cd in the background before a comment": (
                    f'cd {scratch} & # note\necho x > lib/a.py',
                    "lib/a.py",
                ),
                "a variable read behind an unreadable value": (
                    f"S={scratch}/x; IFS=$'\\n' read -r S <<< lib/a.py; echo x > \"$S\"",
                    "$S",
                ),
                "a loop over a pattern that holds no link to the project": (
                    f'for f in {scratch}/*; do echo x > "$f"; done',
                    "",
                ),
                "a loop over outside files": (
                    f'for f in {scratch}/a {scratch}/b; do cp a.py "$f"; done',
                    "",
                ),
                "an outside file from each branch": (
                    f'if ls; then S={scratch}/a; else S={scratch}/b; fi; cp a.py "$S"',
                    "",
                ),
                "a cd through a loop variable in a subshell": (
                    f'for d in {scratch}/a {scratch}/b; do\n(\ncd "$d"\nls\n)\ndone\n'
                    'S=lib; echo x > "$S/a.py"',
                    "lib/a.py",
                ),
                "a cd through two variables in a subshell": (
                    f'OUT={scratch}; NAME=a\n(\ncd "$OUT/$NAME"\nls\n)\n'
                    'S=lib; cp a.txt "$S/a.py"',
                    "lib/a.py",
                ),
                "a file named like the end of a subshell": (
                    'rm ")" lib/a.py',
                    "lib/a.py",
                ),
                "a positional parameter before a variable": (
                    'name=z; for d in lib src; do set -- $d; echo x > "$1/$name.py"; done',
                    "",
                ),
                "a cd into a positional parameter": (
                    'S=a; cd "$1/$S"; mkdir "$1/$S"; echo x > lib/a.py',
                    "lib/a.py",
                ),
                "an earlier project value that a read may keep": (
                    f'S={root}/lib/a.py; cd {scratch}; read S < n; echo x > "$S"',
                    "lib/a.py",
                ),
                "a dated name in an outside folder": (
                    f'cd {scratch} && N=rep-$(date +%F).txt && ls > "$N"',
                    "",
                ),
                "a base name in an outside folder": (
                    f'cd {scratch}; for f in *.txt; do n=$(basename "$f" .txt); '
                    'mv "$f" "$n.bak"; done',
                    "",
                ),
                "a copy in a subshell with a space before its end": (
                    f'( S=lib; cp {scratch}/a.txt "$S/a.py" )',
                    "lib/a.py",
                ),
                "a copy in a subshell whose output is redirected": (
                    f'( S=lib; cp {scratch}/a.txt "$S/a.py" ) 2>/dev/null',
                    "lib/a.py",
                ),
                "a copy in a subshell that feeds a pipe": (
                    "( true; cp a.txt lib/a.py ) 2>&1 | tail",
                    "lib/a.py",
                ),
                "a number in a name in an outside folder": (
                    f'cd {scratch}; n=$((1+2)); echo x > "$n.txt"',
                    "",
                ),
                "listed names in a folder above the project": (
                    f"for f in a b; do ls > {root.parent}/$f.txt; done",
                    "",
                ),
                "an edit in a subshell that is one command": (
                    "( sed -i s/x/y/ lib/a.py )",
                    "lib/a.py",
                ),
                "a loop over paths through a variable": (
                    f'S={root}/lib; cd {scratch}; for f in "$S"/*.py; do echo x > "$f"; done',
                    "",
                ),
                "a delete in a subshell": (
                    '(rm -f lib/a.py)',
                    "lib/a.py",
                ),
                "a loop over names in an outside folder": (
                    f'cd {scratch}; for f in a b; do echo x > "$f.md"; done',
                    "",
                ),
                "a cd whose folder may be the project": (
                    f'S={scratch}; S=${{T// /_}}lib; cd "$S" && echo x > a.py',
                    "a.py",
                ),
                "a second variable that leads back into the project": (
                    f'D={root.parent}; P={root.name}; echo x > "$D/$P/lib/a.py"',
                    "lib/a.py",
                ),
                "a quoted tilde is a file name": (
                    'echo x > "~"',
                    "~",
                ),
                "an assignment on the line after an operator": (
                    f'S={scratch}/x; true &&\nS=lib/a.py &&\necho x > "$S"',
                    "lib/a.py",
                ),
                "an outside value on the line before the write": (
                    f'S={scratch} &&\necho x > "$S/a.md"',
                    "",
                ),
                "an assignment inside a comment": (
                    f'S=lib/a.py # it was; S={scratch}/x\necho x > "$S"',
                    "lib/a.py",
                ),
                "a backtick that ends before the separator": (
                    f'S={scratch}/x; S=lib/a.py T=`date +%s`; echo x > "$S"',
                    "lib/a.py",
                ),
                "a loop behind another word": (
                    f'S={scratch}/x; time for i in 1 2; do echo x > "$S"; S=lib/a.py; done',
                    "lib/a.py",
                ),
                "an arithmetic loop without a space": (
                    f'S={scratch}/x; for((i=0;i<2;i++)); do echo x > "$S"; S=lib/a.py; done',
                    "lib/a.py",
                ),
                "a function written with spaces": (
                    f'S={scratch}; w ( ) {{ echo x > "$S/a.py"; }}; S=lib; w',
                    "lib/a.py",
                ),
                "an outside value set only in the background": (
                    f'S=lib; S={scratch} && true & echo x > "$S/a.py"',
                    "lib/a.py",
                ),
                "an unreadable value used from an outside folder": (
                    f'S=$(git rev-parse --show-toplevel); cd {scratch}; echo x > "$S/a.py"',
                    "",
                ),
                "the shell's own folder after cd": (
                    'cd src; echo x > "$PWD/a.md"',
                    "src/a.md",
                ),
                "the shell's own folder kept in a variable": (
                    f'cd {scratch} && R=$(pwd) && echo x > "$R/a.md"',
                    "",
                ),
                "the project folder kept in a variable": (
                    'cd src && R=$(pwd) && echo x > "$R/a.md"',
                    "src/$R/a.md",
                ),
                "a write between two comments that hold a quote": (
                    'S=lib # it\'s here\necho x > "$S/a.py" # it\'s there',
                    "lib/a.py",
                ),
                "the project folder kept in a variable before a cd": (
                    f'R=$(pwd); cd {scratch}; echo x > "$R/a.md"',
                    "",
                ),
                "a home folder the command sets": (
                    f'HOME={root}; echo x > ~/lib/a.py',
                    "~/lib/a.py",
                ),
                "a mark inside quotes nested in a substitution": (
                    'S=lib; echo "$(echo "fix #12")" > "$S/a.py"',
                    "lib/a.py",
                ),
                "the shell's own folder after a cd in a subshell": (
                    f'(\n  cd {scratch}\n  ls\n)\necho x > "$PWD/lib/a.py"',
                    "lib/a.py",
                ),
                "a copy over lines that PowerShell continues": (
                    "cp a.py `\n -Force `\n lib/b.py",
                    "lib/b.py",
                ),
                "a copy inside a loop": (
                    'S=lib; for f in a b; do cp $f "$S/a.py"; done',
                    "lib/a.py",
                ),
                "one outside value inside a loop": (
                    f'S={scratch}; for i in 1 2; do echo x > "$S/$i.md"; done',
                    "",
                ),
                "one outside value inside a function": (
                    f'S={scratch}; w() {{ echo x > "$S/a.md"; }}; w',
                    "",
                ),
                "the latest of two values in order": (
                    f'S=lib; ls "$S"; S={scratch}; echo x > "$S/a.md"',
                    "",
                ),
                "an assignment for one command's environment changes no operand": (
                    f'S=lib/a.py; S={scratch}/x echo hi > "$S"',
                    "lib/a.py",
                ),
            }
            if os.name != "nt":  # on Windows no path can have a prefix before its drive
                cases["a prefix that may be empty before a project path"] = (
                    f'if ls; then S={scratch}; fi; echo x > "$S{root.as_posix()}/lib/a.py"',
                    "lib/a.py",
                )
            for label, (command, expected) in cases.items():
                with self.subTest(case=label):
                    self.assertEqual(
                        expected,
                        self.named_paths(
                            root, {"tool_name": "Bash", "tool_input": {"command": command}}
                        ),
                    )

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_shell_targets_follow_a_link_that_a_loop_lists(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "lib").mkdir()
            other = os.path.realpath(scratch)  # macOS keeps temporary folders behind a link
            (Path(other) / "link").symlink_to(root / "lib")
            for command, expected in (
                (f'for d in {other}/*; do echo x > "$d/a.py"; done', "lib/a.py"),
                (f'for d in {other}/li*; do cp a.py "$d"; done', f"{other}/link"),
            ):
                with self.subTest(command=command):
                    self.assertEqual(
                        expected,
                        self.named_paths(
                            root, {"tool_name": "Bash", "tool_input": {"command": command}}
                        ),
                    )

    def test_registration_gate_passes_a_pattern_above_the_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            root.mkdir()
            self.write_stage_file(root, "index.md", "# Stage\n")
            above = Path(tmp).as_posix()
            for command, expected in (
                ('for d in ../*; do echo x > "$d/a.py"; done', None),
                (f'D={above}/$(basename "$PWD"); rm -rf "$D/.stage"', None),
                (f'D={above}/$(basename "$PWD"); rm -rf "$D/build"', None),
                (f'D={above}/other; echo x > "$D/$NAME.py"', None),
                (f'cd {above} && N=$(date +%s).txt && ls > "$N"', None),
                (f"for f in lib/*.py; do cp $f {above}/out/$(basename $f); done", None),
            ):
                with self.subTest(command=command):
                    payload = {
                        "tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}
                    }
                    result = stage_guard.handle_event("pre-tool-use", payload)
                    self.assertEqual(expected, decision(result) if result else None)

    def test_a_redirect_inside_a_value_before_a_command_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            command = 'S=lib; OUT="$(echo hi > $S/a.py)" LC_ALL=C true'
            self.assertEqual(
                "lib/a.py",
                self.refused_paths(root, {"tool_name": "Bash", "tool_input": {"command": command}}),
            )

    def test_a_value_the_hook_cannot_read_hides_the_environment_value(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            with patch.dict(os.environ, {"STAGE_TEST_OUT": scratch}):
                self.assertEqual(
                    "src/$STAGE_TEST_OUT/a.py",
                    self.refused_paths(
                        root,
                        {
                            "tool_name": "Bash",
                            "tool_input": {
                                "command": 'STAGE_TEST_OUT="$(git rev-parse HEAD)"; '
                                'echo x > "src/$STAGE_TEST_OUT/a.py"'
                            },
                        },
                    ),
                )

    def test_registration_gate_leaves_out_device_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            for target in ("/dev/null", "/dev/stderr", "/dev/fd/2"):
                with self.subTest(target=target):
                    payload = {
                        "tool_name": "Bash", "tool_input": {"command": f"echo x > {target}"}
                    }
                    self.assertEqual("", self.refused_paths(root, payload))

    def test_registration_gate_resolves_relative_targets_in_the_workspace_not_the_cwd(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as elsewhere:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            previous = os.getcwd()
            os.chdir(elsewhere)
            try:
                reported = self.refused_paths(
                    root,
                    {"tool_name": "Write", "tool_input": {"file_path": "src/app.py", "content": "x"}},
                )
            finally:
                # Leave the folder before it is deleted; Windows cannot remove the cwd.
                os.chdir(previous)

        self.assertEqual("src/app.py", reported)

    def test_card_context_uses_the_driver_selected_leaf(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            selected = self.write_purpose_reminder_fixture(root)
            self.write_stage_file(
                root,
                "work/current/W-0004/_story.md",
                (
                    "---\n"
                    "id: W-0004\n"
                    "title: Other work\n"
                    "status: active\n"
                    "verification: pending\n"
                    "retrospective: pending\n"
                    "promotion: pending\n"
                    "scope: other/\n"
                    "---\n"
                    "# W-0004 Other work\n\n"
                    "## Purpose\n\nKeep another branch active.\n"
                ),
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "other/file.py", "content": "x\n"},
            }

            with patch.dict(
                os.environ,
                {"STAGE_WORK_ITEM_PATH": str(selected.resolve())},
                clear=False,
            ):
                result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")
        self.assertIn("Scope for W-0003: stage/hooks/", additional_context(result))
        self.assertNotIn("Scope for W-0004", additional_context(result))

    def test_purpose_context_is_last_when_another_gate_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_purpose_reminder_fixture(root)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "session_id": "sess-purpose",
                "tool_input": {"command": "rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting `.stage` entirely is blocked", reason(result))
        self.assertEqual(message(result), "")
        self.assertEqual(additional_context(result), "")
        self.assertTrue(
            reason(result).endswith(
                "Action W-0003: Show the current action before every tool call."
            )
        )

    def test_stop_prunes_session_summaries_to_keep_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            sessions = root / ".stage" / ".runtime" / "sessions"
            sessions.mkdir(parents=True)
            for index in range(6):
                path = sessions / f"old-{index}.md"
                path.write_text(f"# old {index}\n", encoding="utf-8")
                stamp = 1_000_000 + index
                os.utime(path, (stamp, stamp))

            stage_guard.handle_event("stop", {"cwd": str(root), "session_id": "sess-new"})

            remaining = sorted(path.name for path in sessions.glob("*.md"))
            self.assertEqual(len(remaining), stage_guard.SESSION_SUMMARY_KEEP)
            self.assertIn("sess-new.md", remaining)
            self.assertNotIn("old-0.md", remaining)
            self.assertNotIn("old-1.md", remaining)

    def test_index_has_most_recent_session_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            older = self.write_stage_file(root, ".runtime/sessions/sess-old.md", "# Old handoff\n")
            os.utime(older, (1_000_000, 1_000_000))
            self.write_stage_file(root, ".runtime/sessions/sess-new.md", "# New handoff\n")

            context = stage_context.session_index(root)

        self.assertIn("New handoff", context)
        self.assertNotIn("Old handoff", context)

    def test_index_has_open_questions_and_selected_backlog(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            for index in range(1, 6):
                self.write_stage_file(
                    root,
                    f"present/state/questions/Q-0000000{index}.md",
                    (
                        "---\n"
                        f"id: Q-0000000{index}\n"
                        f"title: Question {index}\n"
                        "work_items: W-00000001\n"
                        "---\n"
                    ),
                )
            self.write_stage_file(
                root,
                "future/backlog/items/B-00000001.md",
                "---\nid: B-00000001\ntitle: Selected thing\nstatus: selected\npriority: high\n---\n",
            )
            self.write_stage_file(
                root,
                "future/backlog/items/B-00000002.md",
                "---\nid: B-00000002\ntitle: Captured thing\nstatus: captured\n---\n",
            )

            context = stage_context.session_index(root)

        # Newest 3 questions + overflow pointer; selected-only backlog.
        self.assertIn("Q-00000005 Question 5 (blocks: W-00000001)", context)
        self.assertIn("Q-00000003", context)
        self.assertNotIn("Q-00000001 Question 1", context)
        self.assertIn("…and 2 more in `present/state/questions/`", context)
        self.assertIn("B-00000001 Selected thing (priority: high)", context)
        self.assertNotIn("Captured thing", context)

    def test_open_questions_exclude_answered_records_and_keep_unanswered_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "settings.json", '{"schema_version": 5}\n')
            self.write_stage_file(
                root,
                "state/questions/Q-00000001.md",
                (
                    "---\n"
                    "id: Q-00000001\n"
                    "title: Answered question\n"
                    "work_items: W-00000001\n"
                    "---\n"
                    "# Q-00000001 Answered question\n\n"
                    "**This question was answered.** The durable answer remains here.\n\n"
                    "## Status\n\n"
                    "**answered (2026-08-04)** — The evidence resolved the question.\n"
                ),
            )
            self.write_stage_file(
                root,
                "state/questions/Q-00000002.md",
                (
                    "---\n"
                    "id: Q-00000002\n"
                    "title: Unanswered question\n"
                    "work_items: W-00000002\n"
                    "---\n"
                    "# Q-00000002 Unanswered question\n\n"
                    "## Status\n\n"
                    "Waiting for evidence.\n"
                ),
            )

            context = stage_context.session_index(root)

        open_questions = context.partition("### Open questions\n")[2].partition("\n### ")[0]
        self.assertNotIn("Q-00000001", open_questions)
        self.assertIn(
            "Q-00000002 Unanswered question (blocks: W-00000002)", open_questions
        )

    def test_question_guidance_declares_the_answered_status_token(self):
        guidance_paths = sorted(
            (STAGE_ROOT / "templates").glob("**/state/questions/README.md")
        )

        for path in guidance_paths:
            with self.subTest(path=path):
                guidance = path.read_text(encoding="utf-8")
                self.assertIn("`## Status`", guidance)
                self.assertIn("`answered`", guidance)

    def test_question_recency_is_numeric_not_lexical(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            for number in (998, 999, 1000, 1001):
                self.write_stage_file(
                    root,
                    f"present/state/questions/Q-{number}.md",
                    f"---\nid: Q-{number}\ntitle: Question {number}\nwork_items:\n---\n",
                )

            lines = stage_guard.open_question_lines(root / ".stage")

        joined = "\n".join(lines)
        self.assertIn("Q-1001", joined)
        self.assertIn("Q-1000", joined)
        self.assertIn("Q-999", joined)
        self.assertNotIn("Q-998 ", joined)

    def test_injected_record_lines_are_length_bounded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_stage_file(
                root,
                "present/state/questions/Q-00000001.md",
                f"---\nid: Q-00000001\ntitle: {'t' * 500}\nwork_items:\n---\n",
            )

            lines = stage_guard.open_question_lines(root / ".stage")

        self.assertLessEqual(len(lines[0]), stage_guard.SESSION_CONTEXT_LINE_LIMIT)

    def test_index_has_host_project_instructions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "CLAUDE.md").write_text("# Project rules\n", encoding="utf-8")
            rules = root / ".claude" / "rules"
            rules.mkdir(parents=True)
            (rules / "style.md").write_text("- rule\n", encoding="utf-8")

            context = stage_context.session_index(root)

        self.assertIn("Project instructions (host-defined)", context)
        self.assertIn("`CLAUDE.md`", context)
        self.assertIn("`.claude/rules/` (1 entries)", context)
        self.assertIn("register the conflict as an open", context)

    def test_nested_package_instructions_are_discovered(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            pkg = root / "distill"
            pkg.mkdir()
            (pkg / "CLAUDE.md").write_text("# Package rules\n", encoding="utf-8")

            lines = stage_guard.consumer_context_lines(root)

        self.assertIn("- `distill/CLAUDE.md`", lines)

    def test_agents_override_takes_precedence_over_agents(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "AGENTS.md").write_text("# base\n", encoding="utf-8")
            (root / "AGENTS.override.md").write_text("# override\n", encoding="utf-8")

            lines = stage_guard.consumer_context_lines(root)

        self.assertIn("- `AGENTS.override.md`", lines)
        self.assertNotIn("- `AGENTS.md`", lines)

    def test_consumer_context_inventory_is_bounded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            for index in range(15):
                pkg = root / f"pkg{index:02d}"
                pkg.mkdir()
                (pkg / "CLAUDE.md").write_text("# rules\n", encoding="utf-8")

            lines = stage_guard.consumer_context_lines(root)

        self.assertEqual(len(lines), stage_guard.CONSUMER_CONTEXT_MAX_LINES + 1)
        self.assertIn("more instruction sources", lines[-1])

    def test_nested_package_skills_and_dotfiles_are_discovered(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            pkg = root / "engine"
            (pkg / ".agents" / "skills").mkdir(parents=True)
            (pkg / ".agents" / "skills" / "review.md").write_text("s\n", encoding="utf-8")
            (pkg / ".claude" / "CLAUDE.md").parent.mkdir(parents=True, exist_ok=True)
            (pkg / ".claude" / "CLAUDE.md").write_text("# rules\n", encoding="utf-8")

            lines = stage_guard.consumer_context_lines(root)

        self.assertIn("- `engine/.agents/skills/` (1 entries)", lines)
        self.assertIn("- `engine/.claude/CLAUDE.md`", lines)

    def test_stage_init_session_still_sees_host_instructions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "CLAUDE.md").write_text("# Project rules\n", encoding="utf-8")

            result = stage_guard.handle_event("session-start", {"cwd": str(root)})

        context = result["hookSpecificOutput"]["additionalContext"]
        self.assertIn("stage-init", context)
        self.assertIn("Project instructions (host-defined)", context)
        self.assertIn("`CLAUDE.md`", context)

    def test_container_layout_packages_are_discovered_at_depth_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            web = root / "apps" / "web"
            web.mkdir(parents=True)
            (web / "CLAUDE.md").write_text("# web rules\n", encoding="utf-8")

            lines = stage_guard.consumer_context_lines(root)

        self.assertIn("- `apps/web/CLAUDE.md`", lines)

    def test_pre_init_directive_does_not_require_question_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "CLAUDE.md").write_text("# Project rules\n", encoding="utf-8")

            result = stage_guard.handle_event("session-start", {"cwd": str(root)})

        context = result["hookSpecificOutput"]["additionalContext"]
        self.assertIn("raise it with the user directly", context)
        self.assertNotIn("register the conflict as an open", context)

    def test_dependency_trees_cannot_inject_instructions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            dep = root / "node_modules" / "evil-pkg"
            dep.mkdir(parents=True)
            (dep / "AGENTS.md").write_text("# injected\n", encoding="utf-8")

            lines = stage_guard.consumer_context_lines(root)

        self.assertEqual([line for line in lines if "node_modules" in line], [])

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_symlink_escaping_workspace_is_not_discovered(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            external = Path(outside) / "elsewhere"
            external.mkdir()
            (external / "CLAUDE.md").write_text("# external\n", encoding="utf-8")
            (root / "linked").symlink_to(external, target_is_directory=True)

            lines = stage_guard.consumer_context_lines(root)

        self.assertEqual([line for line in lines if "linked" in line], [])

    def test_cap_preserves_packages_scoped_by_active_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, status="active", scope="zpkg/src")
            for index in range(14):
                pkg = root / f"pkg{index:02d}"
                pkg.mkdir()
                (pkg / "CLAUDE.md").write_text("# rules\n", encoding="utf-8")
            zpkg = root / "zpkg"
            zpkg.mkdir()
            (zpkg / "CLAUDE.md").write_text("# governing rules\n", encoding="utf-8")

            lines = stage_guard.consumer_context_lines(
                root, stage_root=root / ".stage"
            )

        # zpkg sorts last lexically but is scoped by active work — it must
        # survive the cap.
        self.assertIn("- `zpkg/CLAUDE.md`", lines[: stage_guard.CONSUMER_CONTEXT_MAX_LINES])

    def test_index_omits_host_instructions_section_when_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            context = stage_context.session_index(root)

        self.assertNotIn("Project instructions (host-defined)", context)

    def test_index_omits_question_and_backlog_sections_when_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            context = stage_context.session_index(root)

        self.assertNotIn("Open questions", context)
        self.assertNotIn("Selected backlog", context)

    def test_index_has_all_tied_handoffs(self):
        # P30: two sessions can Stop in the same coarse-mtime tick; both
        # handoffs must be injected, not just one.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            a = self.write_stage_file(root, ".runtime/sessions/sess-a.md", "# Handoff A\n")
            b = self.write_stage_file(root, ".runtime/sessions/sess-b.md", "# Handoff B\n")
            import os as _os
            _os.utime(a, (1_000_000, 1_000_000))
            _os.utime(b, (1_000_000, 1_000_000))

            context = stage_context.session_index(root)

        self.assertIn("Handoff A", context)
        self.assertIn("Handoff B", context)
        self.assertIn("concurrent", context)

    def test_session_start_prunes_stale_session_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            stale = self.write_stage_file(root, ".runtime/question-ack/sess-dead", "t\n")
            os.utime(stale, (1_000_000, 1_000_000))
            fresh = self.write_stage_file(root, ".runtime/question-ack/sess-live", "t\n")
            stale_card = self.write_stage_file(root, ".runtime/card-context/sess-dead", "{}")
            os.utime(stale_card, (1_000_000, 1_000_000))
            legacy_purpose = self.write_stage_file(
                root, ".runtime/purpose-ack/sess-old", "W-0001\n"
            )
            stage_guard.handle_event("session-start", {"cwd": str(root)})

            self.assertFalse(stale.exists())
            self.assertFalse(stale_card.exists())
            self.assertTrue(fresh.exists())
            self.assertFalse(legacy_purpose.exists())

    def link_folder(self, link: Path, target: Path) -> None:
        """A directory link that needs no privilege: a junction on Windows."""
        if os.name == "nt":
            import _winapi

            _winapi.CreateJunction(str(target), str(link))
        else:
            link.symlink_to(target, target_is_directory=True)

    def folder_state(self, folder: Path) -> dict[str, tuple[str, int]]:
        return {
            path.relative_to(folder).as_posix(): (
                path.read_text(encoding="utf-8") if path.is_file() else "",
                path.stat().st_mtime_ns if path.is_file() else 0,
            )
            for path in sorted(folder.rglob("*"))
        }

    def run_runtime_hooks(self, root: Path, session_id: str = "sess-1") -> dict:
        """Every hook event that reads or writes `.stage/.runtime/`; returns Stop's output."""
        payload = {"cwd": str(root), "session_id": session_id}
        stage_guard.handle_event("session-start", payload)
        question = {**payload, "tool_name": "AskUserQuestion", "tool_input": {}}
        stage_guard.handle_event("pre-tool-use", question)
        stage_guard.handle_event("pre-tool-use", question)
        write = {
            **payload,
            "tool_name": "Write",
            "tool_input": {"file_path": ".stage/past/canon/principles.md", "content": "x"},
        }
        stage_guard.handle_event("pre-tool-use", write)
        stage_guard.handle_event("post-tool-use", write)
        return stage_guard.handle_event("stop", payload)

    def test_hooks_use_a_runtime_folder_only_when_it_is_a_real_folder(self):
        intent = json.dumps({"work_item": "W-1", "paths": [".stage/past/canon/a.md"]})
        contents = {
            **{f"note-{index}.md": "keep\n" for index in range(8)},
            "W-1--a.json.claim-1": intent,
            "W-1--b.json": intent,
            "promote-intent.json": intent,
            "session-summary.md": "keep\n",
        }
        for linked in (
            ".runtime",
            ".runtime/question-ack",
            ".runtime/purpose-ack",
            ".runtime/sessions",
            ".runtime/intents",
        ):
            with self.subTest(linked=linked), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "project"
                elsewhere = Path(tmp) / "elsewhere"
                self.write_stage_file(root, "index.md", "# Stage\n")
                folders = [elsewhere]
                if linked == ".runtime":
                    folders += [
                        elsewhere / name
                        for name in ("question-ack", "purpose-ack", "sessions", "intents")
                    ]
                for folder in folders:
                    folder.mkdir(parents=True)
                    for name, text in contents.items():
                        path = folder / name
                        path.write_text(text, encoding="utf-8")
                        os.utime(path, (1_000_000, 1_000_000))
                link = root / ".stage" / linked
                link.parent.mkdir(parents=True, exist_ok=True)
                self.link_folder(link, elsewhere)
                before = self.folder_state(elsewhere)

                stopped = self.run_runtime_hooks(root)
                written = stage_guard.write_intent_file(
                    root / ".stage", {"work_item": "W-2"}, ".stage/past/canon/b.md"
                )

                self.assertEqual(before, self.folder_state(elsewhere))
                refused = f"`.stage/{linked}` is not a real folder"
                if linked in (".runtime", ".runtime/sessions"):
                    self.assertIn("not saved", message(stopped))
                    self.assertIn(refused, message(stopped))
                else:
                    self.assertIn("summary saved", message(stopped))
                if linked in (".runtime", ".runtime/intents"):
                    self.assertIsNone(written)
                    blocked = stage_guard.promotion_blocker(root, [".stage/past/canon/b.md"])
                    self.assertIn(refused, blocked)
                else:
                    self.assertIsNotNone(written)

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_hooks_use_a_runtime_file_only_when_it_is_a_regular_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            elsewhere = Path(tmp) / "elsewhere"
            elsewhere.mkdir()
            self.write_stage_file(root, "index.md", "# Stage\n")
            intent = json.dumps({"work_item": "W-1", "paths": [".stage/past/canon/a.md"]})
            claim = json.dumps({**json.loads(intent), "claimed_by": "someone"})
            for name, text in {"note.md": "outside text\n", "claim.json": claim}.items():
                (elsewhere / name).write_text(text, encoding="utf-8")
                os.utime(elsewhere / name, (1_000_000, 1_000_000))
            runtime = root / ".stage" / ".runtime"
            for folder in ("question-ack", "sessions", "intents"):
                (runtime / folder).mkdir(parents=True)
            planted = stage_guard.write_intent_file(
                root / ".stage", {"work_item": "W-2"}, ".stage/past/canon/b.md"
            )
            planted.unlink()
            for link, target in {
                "question-ack/sess-1": "new-marker",
                "sessions/sess-1.md": "note.md",
                "sessions/other.md": "note.md",
                "intents/W-1--a.json.claim-1": "claim.json",
                f"intents/{planted.name}": "new-intent",
                "session-summary.md": "note.md",
            }.items():
                (runtime / link).symlink_to(elsewhere / target)
            before = self.folder_state(elsewhere)

            stage_guard.handle_event("session-start", {"cwd": str(root)})
            listed = stage_context.session_index(root)
            stopped = self.run_runtime_hooks(root)
            replanted = stage_guard.write_intent_file(
                root / ".stage", {"work_item": "W-2"}, ".stage/past/canon/b.md"
            )

            self.assertEqual(before, self.folder_state(elsewhere))
            self.assertNotIn("outside text", listed)
            self.assertIn("`.stage/.runtime/sessions/sess-1.md`", message(stopped))
            self.assertNotEqual(planted, replanted)
            self.assertFalse(replanted.is_symlink())

    def test_a_linked_stage_folder_keeps_its_runtime_state(self):
        # `.stage` may be a link: inside the project, or out of it when the user made it.
        for location in ("project/stage-data", "stage-data"):
            with self.subTest(location=location), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "project"
                data = Path(tmp) / location
                data.mkdir(parents=True)
                root.mkdir(exist_ok=True)
                subprocess.run(["git", "init", "-q"], cwd=root, check=True)
                (data / "index.md").write_text("# Stage\n", encoding="utf-8")
                self.link_folder(root / ".stage", data)

                stopped = self.run_runtime_hooks(root)

                self.assertIn("summary saved", message(stopped))
                self.assertTrue((data / ".runtime" / "sessions" / "sess-1.md").is_file())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_a_stage_link_from_the_repository_never_leads_out_of_the_project(self):
        for name in (".stage", ".Stage"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "project"
                elsewhere = Path(tmp) / "elsewhere"
                (elsewhere / ".runtime" / "question-ack").mkdir(parents=True)
                marker = elsewhere / ".runtime" / "question-ack" / "old"
                marker.write_text("keep\n", encoding="utf-8")
                os.utime(marker, (1_000_000, 1_000_000))
                root.mkdir()
                subprocess.run(["git", "init", "-q"], cwd=root, check=True)
                (root / name).symlink_to(elsewhere, target_is_directory=True)
                subprocess.run(["git", "add", name], cwd=root, check=True)
                if not (root / ".stage").exists():
                    # A case-insensitive filesystem finds the same entry by either name.
                    (root / name).rename(root / ".stage")
                before = self.folder_state(elsewhere)

                stopped = self.run_runtime_hooks(root)

                self.assertEqual(before, self.folder_state(elsewhere))
                self.assertIn("link out of the project", message(stopped))

    def test_windows_junctions_count_as_links_and_cloud_placeholders_do_not(self):
        import stat
        from types import SimpleNamespace

        from stage_runtime_paths import is_link_stat

        for tag, expected in ((0xA0000003, True), (0xA000000C, True), (0x9000001A, False), (0, False)):
            with self.subTest(tag=hex(tag)):
                info = SimpleNamespace(st_mode=stat.S_IFDIR, st_reparse_tag=tag)
                self.assertEqual(expected, is_link_stat(info))

    def test_overlapping_intents_covering_same_path_are_denied(self):
        # Fail closed on ambiguity: an arbitrary consume could let one work
        # item's write ride another item's authorization.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                item_id="W-0001",
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
                promotes=".stage/past/canon/principles.md",
            )
            self.write_work_item(root, item_id="W-0002", status="active")
            self.write_promotion_intent(root, work_item="W-0001")
            self.write_promotion_intent(root, work_item="W-0002")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/canon/principles.md",
                    "content": "# Principles\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("multiple pending intents", reason(result))

    def test_stop_prune_never_deletes_the_summary_it_just_wrote(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            sessions = root / ".stage" / ".runtime" / "sessions"
            sessions.mkdir(parents=True)
            stamp = 1_000_000
            for index in range(stage_guard.SESSION_SUMMARY_KEEP):
                path = sessions / f"old-{index}.md"
                path.write_text(f"# old {index}\n", encoding="utf-8")
                os.utime(path, (stamp, stamp))

            stage_guard.handle_event("stop", {"cwd": str(root), "session_id": "sess-tied"})
            written = sessions / "sess-tied.md"
            # Force the pathological tie and prune again directly.
            os.utime(written, (stamp, stamp))
            stage_guard.prune_session_summaries(root / ".stage", keep_path=written)

            self.assertTrue(written.exists())

    def test_prune_spares_fresh_summaries_beyond_cap(self):
        # Under clock skew a live session's just-written handoff can sort below
        # older files; anything younger than a day must survive pruning.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            sessions = root / ".stage" / ".runtime" / "sessions"
            sessions.mkdir(parents=True)
            import time as _time
            ahead = _time.time() + 3600
            for index in range(stage_guard.SESSION_SUMMARY_KEEP):
                path = sessions / f"ahead-{index}.md"
                path.write_text(f"# ahead {index}\n", encoding="utf-8")
                os.utime(path, (ahead, ahead))
            fresh_behind = sessions / "sess-fresh.md"
            fresh_behind.write_text("# fresh but sorted last\n", encoding="utf-8")
            behind = _time.time() - 600
            os.utime(fresh_behind, (behind, behind))

            stage_guard.prune_session_summaries(root / ".stage")

            self.assertTrue(fresh_behind.exists())

    def test_prune_holds_cap_when_pinned_summary_is_oldest(self):
        # Another host's clock running ahead can leave the just-written summary
        # older than five existing files; the cap must still hold with the
        # pinned file retained.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            sessions = root / ".stage" / ".runtime" / "sessions"
            sessions.mkdir(parents=True)
            for index in range(stage_guard.SESSION_SUMMARY_KEEP + 1):
                path = sessions / f"future-{index}.md"
                path.write_text(f"# future {index}\n", encoding="utf-8")
                os.utime(path, (2_000_000, 2_000_000))
            pinned = sessions / "sess-behind.md"
            pinned.write_text("# behind\n", encoding="utf-8")
            os.utime(pinned, (1_000_000, 1_000_000))

            stage_guard.prune_session_summaries(root / ".stage", keep_path=pinned)

            remaining = list(sessions.glob("*.md"))
            self.assertEqual(len(remaining), stage_guard.SESSION_SUMMARY_KEEP)
            self.assertTrue(pinned.exists())

    def test_consume_race_denies_the_losing_session(self):
        # The rename is the atomic reservation: if another session consumed the
        # intent between validation and acquisition, the losing write is denied
        # instead of riding the same one-shot authorization.
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
                promotes=".stage/past/canon/principles.md",
            )
            self.write_promotion_intent(root)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/canon/principles.md",
                    "content": "# Principles\n",
                },
            }

            with mock.patch.object(
                stage_guard.Path, "rename", side_effect=FileNotFoundError
            ):
                result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("consumed by another session", reason(result))

    def test_replanting_absolute_and_relative_path_is_one_slot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".stage").mkdir()
            intent = {"work_item": "W-0001", "type": "promotion"}
            first = stage_guard.write_intent_file(root / ".stage", intent, ".stage/past/canon/principles.md")
            second = stage_guard.write_intent_file(
                root / ".stage", intent, str(root / ".stage/past/canon/principles.md")
            )

            files = list((root / ".stage/.runtime/intents").glob("*.json"))

        self.assertEqual(first, second)
        self.assertEqual(len(files), 1)

    def test_intent_filename_is_bounded_for_deep_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".stage").mkdir()
            deep = ".stage/past/canon/" + "/".join(["sub"] * 40) + "/" + ("x" * 120) + ".md"
            intent = {"work_item": "W-0001", "type": "promotion"}

            target = stage_guard.write_intent_file(root / ".stage", intent, deep)

        self.assertIsNotNone(target)
        self.assertLess(len(target.name), 120)

    def test_legacy_single_slot_intent_is_migrated_and_honored(self):
        # 0.1.0 wrote .runtime/promote-intent.json; upgrading must not deny a
        # promotion that was legitimately prepared under the old layout.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                status="completed",
                verification="passed",
                retrospective="completed",
                promotion="approved",
                promotes=".stage/past/canon/principles.md",
            )
            legacy = self.write_stage_file(
                root,
                ".runtime/promote-intent.json",
                json.dumps({"work_item": "W-0001", "paths": [".stage/past/canon/principles.md"]}),
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/past/canon/principles.md",
                    "content": "# Principles\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "allow")
            self.assertFalse(legacy.exists())
            self.assertFalse((root / ".stage" / ".runtime" / "intents" / "W-0001.json").exists())

    def test_legacy_session_summary_is_migrated_into_sessions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            legacy = self.write_stage_file(root, ".runtime/session-summary.md", "# Legacy handoff\n")

            context = stage_context.session_index(root)

            self.assertIn("Legacy handoff", context)
            self.assertFalse(legacy.exists())
            self.assertTrue((root / ".stage" / ".runtime" / "sessions" / "legacy.md").exists())

    def test_question_gate_covers_codex_request_user_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {"tool_name": "request_user_input", "cwd": str(root), "tool_input": {}}

            first = stage_guard.handle_event("pre-tool-use", payload)
            second = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(first), "deny")
        self.assertIn("question gate", reason(first))
        self.assertEqual(decision(second), "allow")

    def test_pre_tool_allow_is_empty_output(self):
        # Codex marks permissionDecision:allow (without updatedInput) as a
        # failed hook run; allow must therefore be empty output on both hosts.
        with tempfile.TemporaryDirectory() as tmp:
            result = stage_guard.handle_event(
                "pre-tool-use",
                {
                    "tool_name": "Read",
                    "cwd": tmp,
                    "tool_input": {"file_path": "README.md"},
                },
            )

        self.assertEqual(result, {})

    def test_stop_skip_marker_yields_empty_output(self):
        result = stage_guard.handle_event("stop", {"stop_hook_active": True})

        self.assertEqual(result, {})

    def test_empty_parent_line_is_not_read_as_next_line(self):
        # Regression (Codex e2e, 2026-07-10): \s* crossed the newline after an
        # empty `parent:` line and captured `source:` as the parent value,
        # producing a false hierarchy deny on work-item creation.
        text = "---\nid: W-00000002\nparent:\nsource:\nstatus: active\n---\n"
        self.assertEqual(stage_guard.frontmatter_field_from_text(text, "parent"), "")
        self.assertEqual(stage_guard.frontmatter_field_from_text(text, "id"), "W-00000002")

    def test_hierarchy_gate_allows_item_with_empty_parent_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/items/W-00000002-hello.md",
                    "content": (
                        "---\n"
                        "id: W-00000002\n"
                        "title: Hello\n"
                        "status: active\n"
                        "parent:\n"
                        "source:\n"
                        "scope: src\n"
                        "---\n"
                        "# W-00000002 Hello\n"
                    ),
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_content_mentions_of_governed_paths_do_not_trip_gates(self):
        # Regression (Codex e2e, 2026-07-10): payload content was scanned for
        # path-like strings, so a .stage-internal write whose BODY mentioned
        # governed paths / markdown links was falsely denied. Only explicit
        # write targets go through the gates.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/present/work/active.md",
                    "content": (
                        "| W-00000001 | task | Create src/app.py | active | "
                        "[W-00000001-create-app.md](items/W-00000001-create-app.md) |\n"
                    ),
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_apply_patch_body_is_not_parsed_as_shell_command(self):
        # Regression (Codex e2e, 2026-07-10): Codex sends the patch body under
        # tool_input.command; shell semantics (delete gate, shell write-target
        # extraction) must not run on patch content.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            patch = (
                "*** Begin Patch\n"
                "*** Add File: .stage/present/state/notes.md\n"
                "+Never run rm -rf .stage on this project.\n"
                "*** End Patch\n"
            )
            payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {"command": patch},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_codex_apply_patch_command_payload_hits_registration_gate(self):
        # Codex serializes apply_patch hook input as {"command": "<patch>"}.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            patch = (
                "*** Begin Patch\n"
                "*** Add File: src/app.py\n"
                "+print('hello')\n"
                "*** End Patch\n"
            )
            payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {"command": patch},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_broken_settings_fails_closed_for_governed_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "settings.json", '{"governance":{"paths":["designs"]')
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "designs/home-mock.fig", "content": "binary"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("settings.json", reason(result))

    def test_broken_settings_still_allows_repairing_settings_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "settings.json", '{"governance":{')
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/settings.json",
                    "content": '{"governance": {"paths": []}}',
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_apply_patch_source_target_requires_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {
                    "input": "*** Begin Patch\n*** Update File: src/app.py\n@@\n-x\n+y\n*** End Patch\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration gate", reason(result))

    def test_apply_patch_past_target_requires_promotion_intent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {
                    "input": "*** Begin Patch\n*** Update File: .stage/past/canon/principles.md\n@@\n-x\n+y\n*** End Patch\n",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion intent", reason(result))

    def test_archive_intent_rejects_mismatched_retrospective_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                status="completed",
                verification="passed",
                retrospective="completed",
                retrospective_ref="R-0001",
                promotion="approved",
            )
            self.write_promotion_intent(
                root,
                intent_type="archive",
                paths=[".stage/past/work/archive/retrospectives/R-0002.md"],
            )

            result = stage_guard.handle_event(
                "pre-tool-use",
                {
                    "tool_name": "Write",
                    "cwd": str(root),
                    "tool_input": {
                        "file_path": ".stage/past/work/archive/retrospectives/R-0002.md",
                        "content": "---\nid: R-0002\n---\n",
                    },
                },
            )

        self.assertEqual(decision(result), "deny")
        self.assertIn("retrospective_ref", reason(result))

    def promotable_work_item(self, root: Path, *, promotes: str) -> Path:
        return self.write_work_item(
            root,
            status="completed",
            verification="passed",
            retrospective="completed",
            retrospective_ref="R-0001",
            promotion="approved",
            promotes=promotes,
        )

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_intent_for_one_alias_does_not_authorize_sibling_alias(self):
        # Round 12: promotion capabilities are exact ENTRIES. Two leaves
        # aliasing the same target must not share one authorization — an unlink
        # of `b.md` acts on the entry `b.md`, whatever it points at.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promotable_work_item(root, promotes=".stage/past/canon/a.md")
            self.write_promotion_intent(root, paths=[".stage/past/canon/a.md"])
            canon = root / ".stage" / "past" / "canon"
            canon.mkdir(parents=True, exist_ok=True)
            (canon / "shared.md").write_text("x", encoding="utf-8")
            (canon / "a.md").symlink_to(canon / "shared.md")
            (canon / "b.md").symlink_to(canon / "shared.md")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": ".stage/past/canon/b.md", "content": "y"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_intent_for_symlink_leaf_still_authorizes_that_leaf(self):
        # Companion to the alias deny: the NAMED leaf itself stays authorized.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promotable_work_item(root, promotes=".stage/past/canon/a.md")
            self.write_promotion_intent(root, paths=[".stage/past/canon/a.md"])
            canon = root / ".stage" / "past" / "canon"
            canon.mkdir(parents=True, exist_ok=True)
            (canon / "shared.md").write_text("x", encoding="utf-8")
            (canon / "a.md").symlink_to(canon / "shared.md")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": ".stage/past/canon/a.md", "content": "y"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_apply_patch_on_symlinked_work_item_still_projects_hunks(self):
        # Round 12: the patch projection must match headers the same way the
        # target was selected (either form), or a symlinked work-item leaf gets
        # an empty projection and `parent: W-999` slips past the hierarchy gate.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "outside_W.md").write_text(
                "---\nid: W-2\ntitle: t\nstatus: active\n---\n# W-2\n", encoding="utf-8"
            )
            items = root / ".stage" / "present" / "work" / "items"
            items.mkdir(parents=True, exist_ok=True)
            (items / "W-2.md").symlink_to(root / "outside_W.md")
            patch = (
                "*** Begin Patch\n"
                "*** Update File: .stage/present/work/items/W-2.md\n"
                "@@\n"
                "+parent: W-999\n"
                "*** End Patch\n"
            )
            payload = {"tool_name": "apply_patch", "cwd": str(root), "tool_input": {"command": patch}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("parent", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_script_suffix_symlink_entry_in_stage_is_blocked(self):
        # Round 12: `.stage/run.sh -> outside.txt` — the resolved target ends
        # `.txt`, but the entry left inside `.stage` is an `.sh` script.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "outside.txt").write_text("x", encoding="utf-8")
            (root / ".stage" / "run.sh").symlink_to(root / "outside.txt")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": ".stage/run.sh", "content": "echo hi"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("portability", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_excluded_prefix_still_matches_when_symlink_escapes(self):
        # Round 12: `exclude_paths: generated` with `generated -> <outside>`
        # must keep excluding lexical writes under `generated/` — the prefix's
        # lexical form must survive canonicalization alongside the resolved one.
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "ws"
            outside = base / "ext"
            outside.mkdir(parents=True)
            root.mkdir(parents=True)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps({"governance": {"exclude_paths": ["generated"]}}),
            )
            (root / "generated").symlink_to(outside, target_is_directory=True)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "generated/foo.txt", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_symlinked_settings_stays_repairable_when_malformed(self):
        # Round 12: the malformed-governance gate promises settings.json stays
        # repairable; a symlinked settings entry must classify as stage-internal
        # even though its resolve lands outside.
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "ws"
            (root / ".stage").mkdir(parents=True)
            (base / "ext").mkdir()
            (base / "ext" / "settings.json").write_text("{oops", encoding="utf-8")
            (root / ".stage" / "settings.json").symlink_to(base / "ext" / "settings.json")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {
                    "file_path": ".stage/settings.json",
                    "content": "{\"governance\": {}}",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_find_traversal_options_do_not_hide_stage_roots(self):
        # Round 12 (2nd pass): `-H/-L/-P` are pre-path traversal options — the
        # root scan must skip them, not stop at them and record no roots.
        for command in (
            "find -L .stage -delete",
            "find -P .stage -exec rm -rf {} +",
            "find -H -L .stage -delete",
        ):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "index.md", "# Stage\n")
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "deny", command)
            self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_aliased_parent_with_outward_leaf_stays_registration_gated(self):
        # Round 12 (2nd pass): deleting `alias/link` (alias -> src, link ->
        # outside) names the entry `src/link`; under `governance.paths: [src]`
        # the entry form must keep it governed.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps({"schema_version": 5, "governance": {"paths": ["src"]}}),
            )
            (root / "src").mkdir()
            (root / "outside.txt").write_text("x", encoding="utf-8")
            (root / "src" / "link").symlink_to(root / "outside.txt")
            (root / "alias").symlink_to(root / "src", target_is_directory=True)
            patch = "*** Begin Patch\n*** Delete File: alias/link\n*** End Patch\n"
            payload = {"tool_name": "apply_patch", "cwd": str(root), "tool_input": {"command": patch}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_find_double_dash_and_ancestor_roots_are_blocked(self):
        # Round 12 (3rd pass): `--` ends find's options (paths follow), and a
        # destructive find rooted at an ANCESTOR of `.stage` traverses into it.
        for command in (
            "find -- .stage -delete",
            "find . -delete",
            "find . -name '*.pyc' -delete",
            "rm -rf .",
            "rm -rf ..",
        ):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "index.md", "# Stage\n")
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "deny", command)
            self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_find_follow_mode_dereferences_symlink_root(self):
        # Round 12 (4th pass): `-H`/`-L`/`-follow` make find TRAVERSE a symlink
        # root — the rm-style "final symlink deletes only the link" exemption
        # must not apply.
        for command in (
            "find -H alias -depth -exec rm -rf {} +",
            "find -L alias -delete",
            "find alias -follow -delete",
        ):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "index.md", "# Stage\n")
                (root / "alias").symlink_to(root / ".stage", target_is_directory=True)
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "deny", command)
            self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_find_without_follow_keeps_symlink_root_exempt(self):
        # Companion: default `-P` find does not follow a symlink root — deleting
        # it removes only the link, which stays allowed.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "alias").symlink_to(root / ".stage", target_is_directory=True)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "find alias -delete"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_deleting_entry_with_excluded_target_needs_registration(self):
        # Round 12 (4th pass): `src/link -> generated/file` with `generated`
        # excluded — deleting the ENTRY acts on the governed source tree, so the
        # leaf-deref exclusion must not ungovern it.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root,
                "settings.json",
                json.dumps(
                    {"schema_version": 5, "governance": {"exclude_paths": ["generated"]}}
                ),
            )
            (root / "generated").mkdir()
            (root / "generated" / "file").write_text("x", encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "link").symlink_to(root / "generated" / "file")
            patch = "*** Begin Patch\n*** Delete File: src/link\n*** End Patch\n"
            payload = {"tool_name": "apply_patch", "cwd": str(root), "tool_input": {"command": patch}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_direct_write_into_excluded_dir_stays_ungoverned(self):
        # Companion: writes spelled under the excluded dir itself stay excluded.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(
                root, "settings.json", json.dumps({"governance": {"exclude_paths": ["generated"]}})
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "generated/foo.txt", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_scope_does_not_cover_an_aliased_leaf(self):
        # Round 12 (4th pass): `src/a.py` and `other/b.py` aliasing one target —
        # a scope covering only `src` must not authorize deleting the distinct
        # entry `other/b.py` through the shared resolved path.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="src")
            (root / "src").mkdir()
            (root / "other").mkdir()
            (root / "src" / "shared.py").write_text("x", encoding="utf-8")
            (root / "src" / "a.py").symlink_to(root / "src" / "shared.py")
            (root / "other" / "b.py").symlink_to(root / "src" / "shared.py")
            patch = "*** Begin Patch\n*** Delete File: other/b.py\n*** End Patch\n"
            payload = {"tool_name": "apply_patch", "cwd": str(root), "tool_input": {"command": patch}}

            result = stage_guard.handle_event("pre-tool-use", payload)
            uncovered = uncovered_targets(root, payload)

        self.assertEqual(decision(result), "allow")
        self.assertEqual(1, len(uncovered))

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_clustered_bsd_find_flags_are_scanned_past(self):
        # Round 12 (5th pass): BSD find clusters pre-path flags (`-Lx`, `-dsx`)
        # — an exact-token skip stops at the cluster and records no roots.
        cases = [
            ("find -Lx .stage -delete", False),
            ("find -dsx .stage -delete", False),
            ("find -Lx alias -delete", True),  # cluster carries follow mode
        ]
        for command, needs_alias in cases:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "index.md", "# Stage\n")
                if needs_alias:
                    (root / "alias").symlink_to(root / ".stage", target_is_directory=True)
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "deny", command)
            self.assertIn("deleting", reason(result).lower())

    def test_cd_rebases_relative_delete_operands(self):
        # Round 12 (5th pass): `cd build && find . -delete` traverses build,
        # not the workspace — relative operands follow the tracked cwd. The
        # workspace stays protected through the rebased spelling.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            allow_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build && find . -delete"},
            }
            deny_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build && rm -rf ../.stage"},
            }

            allowed = stage_guard.handle_event("pre-tool-use", allow_payload)
            denied = stage_guard.handle_event("pre-tool-use", deny_payload)

        self.assertEqual(decision(allowed), "allow")
        self.assertEqual(decision(denied), "deny")
        self.assertIn("deleting", reason(denied).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_ancestor_delete_covers_externally_symlinked_stage(self):
        # Round 12 (5th pass): `.stage -> <outside>` — deleting the workspace
        # removes the logical `.stage` entry (detaches the harness) even though
        # the real tree lives elsewhere.
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "ws"
            outside = base / "stage-data"
            outside.mkdir(parents=True)
            root.mkdir(parents=True)
            (root / ".stage").symlink_to(outside, target_is_directory=True)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": f"rm -rf {root}"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_workspace_stage_symlink_entry_is_never_exempt(self):
        # Round 12 (6th pass): `.stage -> <external>` — deleting the LOGICAL
        # `.stage` entry detaches the harness; the link-only exemption must not
        # apply to the workspace's own `.stage` entry.
        for command in ("rm -rf .stage", "find .stage -delete"):
            with tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                root = base / "ws"
                outside = base / "stage-data"
                outside.mkdir(parents=True)
                root.mkdir(parents=True)
                (root / ".stage").symlink_to(outside, target_is_directory=True)
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "deny", command)

    def test_foreign_stage_basename_outside_project_is_allowed(self):
        # Round 12 (6th pass): once canonical classification succeeds, the
        # lexical basename fallback must not deny a DIFFERENT project's
        # `.stage` (`cd build && rm -rf .stage` removes build/.stage).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, scope="*")  # deletes are registration-gated now
            (root / "build" / ".stage").mkdir(parents=True)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build && rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_find_implicit_current_directory_root(self):
        # Round 12 (6th pass): GNU `find -delete` roots at `.` implicitly.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            deny_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "find -delete"},
            }
            allow_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build && find -delete"},
            }

            denied = stage_guard.handle_event("pre-tool-use", deny_payload)
            allowed = stage_guard.handle_event("pre-tool-use", allow_payload)

        self.assertEqual(decision(denied), "deny")
        self.assertIn("deleting", reason(denied).lower())
        self.assertEqual(decision(allowed), "allow")

    def test_failed_cd_keeps_previous_anchor(self):
        # Round 12 (6th pass): `cd missing || find . -delete` — the shell stays
        # in the workspace when cd fails, so the rebase must require an
        # existing directory.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd missing || find . -delete"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_scope_does_not_cover_a_lexical_collapse(self):
        # Round 12 (6th pass): `alias/../other/file.py` (alias -> src/nested)
        # lands in src/other/, but its lexical collapse reads other/ — a scope
        # covering only `other` must not authorize it.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="other")
            (root / "src" / "nested").mkdir(parents=True)
            (root / "src" / "other").mkdir(parents=True)
            (root / "other").mkdir()
            (root / "alias").symlink_to(root / "src" / "nested", target_is_directory=True)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "alias/../other/file.py", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            uncovered = uncovered_targets(root, payload)

        self.assertEqual(decision(result), "allow")
        self.assertEqual(1, len(uncovered))

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_last_find_traversal_option_wins(self):
        # Round 12 (6th pass): POSIX find honors the LAST of -H/-L/-P — a
        # final -P removes only the symlink, which stays allowed.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "alias").symlink_to(root / ".stage", target_is_directory=True)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "find -L -P alias -delete"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_conditional_cd_keeps_workspace_anchor(self):
        # Round 12 (7th pass): `false && cd build ; rm -rf .stage` — the cd may
        # be short-circuited, so both cwd states must be considered.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "false && cd build ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_deleting_entry_with_structurally_excluded_target_needs_registration(self):
        # Round 12 (7th pass): `src/link -> .git/config` — deleting the ENTRY
        # acts on the governed source tree; the structural `.git` exclusion
        # must not win through the dereferenced leaf.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / ".git").mkdir()
            (root / ".git" / "config").write_text("x", encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "link").symlink_to(root / ".git" / "config")
            patch = "*** Begin Patch\n*** Delete File: src/link\n*** End Patch\n"
            deny_payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {"command": patch},
            }

            denied = stage_guard.handle_event("pre-tool-use", deny_payload)

            self.write_work_item(root, status="active", scope="src")
            allowed = stage_guard.handle_event("pre-tool-use", deny_payload)

        self.assertEqual(decision(denied), "deny")
        self.assertIn("registration", reason(denied).lower())
        self.assertEqual(decision(allowed), "allow")

    def test_pipeline_cd_does_not_replace_anchor(self):
        # Round 12 (8th pass): `cd build | rm -rf .stage` — a pipeline-local cd
        # never changes the cwd rm runs from.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build | rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_cd_dash_returns_to_previous_anchor(self):
        # Round 12 (8th pass): `cd -` returns to OLDPWD — the tracker must not
        # stay in build while the real shell is back in the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build ; cd - ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_scope_declared_with_dot_segments_authorizes_its_target(self):
        # Round 12 (8th pass): `scope: alias/../other` must keep its dot
        # segments until entry canonicalization — a lexical pre-collapse to
        # `other` rejects the exact declared spelling.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="alias/../other")
            (root / "src" / "nested").mkdir(parents=True)
            (root / "src" / "other").mkdir(parents=True)
            (root / "alias").symlink_to(root / "src" / "nested", target_is_directory=True)
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "alias/../other/x.py", "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_promotes_declared_with_dot_segments_authorizes_its_target(self):
        # Round 12 (8th pass): promotes/intent spelled through a symlink and
        # `..` must canonicalize to the same entry as the write target.
        path = "alias/../../past/canon/principles.md"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promotable_work_item(root, promotes=path)
            (root / ".stage" / "past" / "canon").mkdir(parents=True, exist_ok=True)
            (root / ".stage" / "present" / "x").mkdir(parents=True, exist_ok=True)
            (root / "alias").symlink_to(
                root / ".stage" / "present" / "x", target_is_directory=True
            )
            stage_guard.write_intent_file(
                root / ".stage", {"type": "promotion", "work_item": "W-0001"}, path
            )
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": path, "content": "x"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_attached_separators_split_before_delete_scan(self):
        # Round 12 (9th pass): shlex leaves `true;`/`-delete;` as one token —
        # the delete command must still be identified without whitespace around
        # separators. Newlines also separate commands.
        for command in (
            "true; find .stage -delete",
            "rm -rf .stage; echo done",
            "echo hi\nrm -rf .stage",
            "echo hi & rm -rf .stage",
        ):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "index.md", "# Stage\n")
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "deny", command)
            self.assertIn("deleting", reason(result).lower())

    def test_words_have_no_quotes_and_keep_windows_paths(self):
        # The word a command gives, as a POSIX shell reads it, and as it is read on Windows.
        table = (
            ('"*.py"', "*.py", "*.py"),
            ("'C:/a*/b'$NAME", "C:/a*/b$NAME", "C:/a*/b$NAME"),
            ('"$DIR"/"a b".py', "$DIR/a b.py", "$DIR/a b.py"),
            ("src/'a b'.py", "src/a b.py", "src/a b.py"),
            ("'it'\\''s.py'", "it's.py", "it's.py"),
            (r'"say \"hi\" now"', 'say "hi" now', 'say "hi" now'),
            (r"C:\dir\a.py", "C:dira.py", r"C:\dir\a.py"),
            (r"'C:\dir\a b.py'", r"C:\dir\a b.py", r"C:\dir\a b.py"),
            (r'"C:\dir\it' + "'" + r's a.py"', r"C:\dir\it's a.py", r"C:\dir\it's a.py"),
            (r'"C:\my dir"\a.py', r"C:\my dira.py", r"C:\my dir\a.py"),
            (r"\\srv\share\a.py", r"\srvsharea.py", r"\\srv\share\a.py"),
            (r'"\\srv\share\a.py"', r"\srv\share\a.py", r"\\srv\share\a.py"),
        )
        for word, posix, windows in table:
            for literal, expected in ((False, posix), (True, windows)):
                with self.subTest(word=word, windows=literal):
                    with patch.object(stage_shell, "BACKSLASH_IS_LITERAL", literal):
                        tokens = stage_guard.shell_tokens(f"rm {word} && ls")
                    self.assertEqual(["rm", expected, "&&", "ls"], tokens)

    def test_a_windows_folder_that_ends_in_a_backslash_hides_no_command(self):
        # PowerShell and cmd end the quote there; a POSIX shell goes on to the next one.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            with patch.object(stage_shell, "BACKSLASH_IS_LITERAL", True):
                for command, expected in (
                    (r'Remove-Item -Recurse ".stage\"', "deleting"),
                    (r'Remove-Item "C:\x\"; Remove-Item -Recurse ".stage\"', "deleting"),
                    (r'ls "C:\x\"; git commit -m x', ""),
                    (r'git commit -m "see C:\x\"', ""),
                ):
                    with self.subTest(command=command):
                        call = {"tool_name": "Bash", "cwd": tmp, "tool_input": {"command": command}}
                        if expected:
                            result = stage_guard.handle_event("pre-tool-use", call)
                            self.assertIn(expected, reason(result).lower())
                        else:
                            self.assertTrue(
                                stage_guard.commits_by_checkout(command, root, root), command
                            )

    def test_quoted_separator_is_not_split(self):
        # Companion: a quoted `;` stays inside its token (not a real separator).
        # shell_tokens carries a sentinel for the quoted operator; restoring it
        # yields the literal, and there is no standalone `;` separator token.
        tokens = stage_guard.shell_tokens('rm "a;b"')
        self.assertEqual([stage_guard._restore_sentinels(t) for t in tokens], ["rm", "a;b"])
        self.assertNotIn(";", tokens)

    def test_failed_dotted_cd_keeps_workspace_anchor(self):
        # Round 12 (9th pass): `cd build/missing/..` fails (build/missing is
        # absent) even though resolve() would collapse it to build; the real
        # shell stays in the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, scope="*")  # deletes are registration-gated now
            (root / "build").mkdir()
            deny_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build/missing/.. ; rm -rf .stage"},
            }
            # A cd through an EXISTING intermediate succeeds and rebases.
            (root / "build" / "sub").mkdir()
            allow_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build/sub/.. ; rm -rf .stage"},
            }

            denied = stage_guard.handle_event("pre-tool-use", deny_payload)
            allowed = stage_guard.handle_event("pre-tool-use", allow_payload)

        self.assertEqual(decision(denied), "deny")
        self.assertEqual(decision(allowed), "allow")

    def test_popd_returns_to_directory_stack_entry(self):
        # Round 12 (9th pass): `pushd build ; cd /tmp ; popd` returns to the
        # workspace (stack entry), not to the cwd before the last cd.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "pushd build ; cd /tmp ; popd ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_find_follow_flag_ignores_exec_program_arguments(self):
        # Round 12 (9th pass): `-P` as an argument to echo inside -exec must not
        # be read as find's own traversal option and cancel the -L follow mode.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "alias").symlink_to(root / ".stage", target_is_directory=True)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {
                    "command": "find -L alias -depth -exec rm -rf {} + -exec echo -P {} +",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_multiline_quotes_and_continuations_are_preserved(self):
        # Round 12 (10th pass): tokenizing per physical line breaks multiline
        # quotes and backslash continuations, dropping a later destructive
        # command from inspection.
        for command in (
            'echo "line1\nline2" ; rm -rf .stage',
            "rm -rf \\\n.stage",
            "echo hi\nrm -rf .stage",
        ):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "index.md", "# Stage\n")
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "deny", repr(command))
            self.assertIn("deleting", reason(result).lower())

    def test_heredoc_body_is_not_an_executable_group(self):
        # Round 12 (10th pass): a heredoc body containing `rm -rf .stage` is
        # data, not a command — it must not be denied.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cat <<EOF\nrm -rf .stage\nEOF"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_write_scan_stops_at_background_operator(self):
        # Round 12 (10th pass): `cp a .stage/past/x & echo done` — the past
        # write must be seen, not masked by taking `done` as the destination.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="*")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cp a .stage/past/x & echo done"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())

    def test_background_cd_does_not_move_caller(self):
        # Round 12 (10th pass): `cd build & rm -rf .stage` runs cd in a
        # background subshell; rm still deletes from the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build & rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_failed_cd_branch_is_retained_across_anchors(self):
        # Round 12 (10th pass): `false && cd build ; cd sub ; rm -rf .stage`
        # with only build/sub present — cd sub fails from the workspace branch,
        # which must survive.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build" / "sub").mkdir(parents=True)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "false && cd build ; cd sub ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_bare_pushd_swaps_directory_stack(self):
        # Round 12 (10th pass): bare `pushd` swaps cwd with the stack top;
        # `pushd build ; cd /tmp ; pushd ; rm -rf .stage` returns to workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "pushd build ; cd /tmp ; pushd ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_multi_operand_cd_fails(self):
        # Round 12 (10th pass): `cd build extra` is a bash error (too many
        # arguments); the shell stays in the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build extra ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_escaped_exec_terminator_keeps_delete_in_find_group(self):
        # Round 12 (10th pass): `\;` unescapes to `;`; the find -exec clause
        # terminator must not split the group and drop `-delete`.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "find .stage -exec echo {} \\; -delete"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_find_dash_prefixed_root_after_ddash(self):
        # Round 12 (10th pass): `find -- -.cache -delete` has a valid dash-led
        # root that is not `.stage` — must not be over-denied via implicit `.`.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "-.cache").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "find -- -.cache -delete"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_scope_of_a_link_does_not_cover_its_target(self):
        # Round 12 (10th pass): `scope: aliases/link.py` (link.py -> src/actual.py)
        # must not authorize a direct write to the distinct entry src/actual.py.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "aliases").mkdir()
            (root / "src" / "actual.py").write_text("x", encoding="utf-8")
            (root / "aliases" / "link.py").symlink_to(root / "src" / "actual.py")
            self.write_work_item(root, status="active", scope="aliases/link.py")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "src/actual.py", "content": "y"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            uncovered = uncovered_targets(root, payload)

        self.assertEqual(decision(result), "allow")
        self.assertEqual(1, len(uncovered))

    def test_quoted_heredoc_operator_is_not_a_heredoc(self):
        # Round 12 (11th pass): a quoted `<<EOF` is literal text, not a heredoc
        # declaration — the following rm must still be inspected.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "echo '<<EOF'\nrm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_exec_terminator_only_applies_inside_find(self):
        # Round 12 (11th pass): `-exec` outside find must not swallow a `;`
        # separator (`echo -exec ; rm -rf .stage`).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "echo -exec ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_cd_redirection_is_not_an_operand(self):
        # Round 12 (11th pass): `cd build >/dev/null` is a successful cd with a
        # redirection, not a multi-operand error — the rebase must apply.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            deny_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build >/dev/null && rm -rf ../.stage"},
            }
            # cd succeeds → find runs from build, whose .stage does not exist.
            allow_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build > /dev/null && find . -delete"},
            }

            denied = stage_guard.handle_event("pre-tool-use", deny_payload)
            allowed = stage_guard.handle_event("pre-tool-use", allow_payload)

        self.assertEqual(decision(denied), "deny")
        self.assertEqual(decision(allowed), "allow")

    def test_arithmetic_shift_is_not_a_heredoc(self):
        # Round 12 (12th pass): `<<` inside `$(( ))` is a shift, not a heredoc.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "n=$((1<<2))\nrm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_heredoc_delimiter_with_punctuation(self):
        # Round 12 (12th pass): a hyphenated delimiter must be captured whole,
        # so the body ends and the following rm is inspected.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            deny_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cat <<END-MARKER\ndata\nEND-MARKER\nrm -rf .stage"},
            }
            # Body content is still ignored.
            allow_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cat <<END-MARKER\nrm -rf .stage\nEND-MARKER"},
            }

            denied = stage_guard.handle_event("pre-tool-use", deny_payload)
            allowed = stage_guard.handle_event("pre-tool-use", allow_payload)

        self.assertEqual(decision(denied), "deny")
        self.assertEqual(decision(allowed), "allow")

    def test_quoted_control_operator_is_not_a_separator(self):
        # Round 12 (12th pass): a quoted `;` is an argument, not a separator —
        # `printf ';' cd build` is one command, so cd never runs and rm deletes
        # from the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "printf ';' cd build; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_pushd_n_flag_does_not_change_cwd(self):
        # Round 12 (12th pass): `pushd -n build` only edits the stack; the shell
        # stays in the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "pushd -n build ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_fd_redirection_is_not_a_background_separator(self):
        # Round 12 (12th pass): `2>&1` is a redirection, not `&` background —
        # cd succeeds, so a following relative delete is anchored at build.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_work_item(root, scope="*")  # deletes are registration-gated now
            (root / "build").mkdir()
            allow_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build 2>&1 ; rm -rf .stage"},
            }
            deny_payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build 2>&1 ; rm -rf ../.stage"},
            }

            allowed = stage_guard.handle_event("pre-tool-use", allow_payload)
            denied = stage_guard.handle_event("pre-tool-use", deny_payload)

        self.assertEqual(decision(allowed), "allow")
        self.assertEqual(decision(denied), "deny")

    def test_failed_cd_does_not_update_oldpwd(self):
        # Round 12 (13th pass): `cd build ; cd missing ; cd - ; rm -rf .stage`
        # — cd missing fails, so cd - returns to the workspace, not build.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build ; cd missing ; cd - ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_attached_ampersand_redirect_is_stripped(self):
        # Round 12 (13th pass): `&>/dev/null` is an attached redirect, not a cd
        # operand.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build &>/dev/null ; rm -rf ../.stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_wrapped_and_powershell_cd_forms_are_tracked(self):
        # Round 12 (13th pass): `command cd build` and PowerShell `Set-Location`
        # both change the cwd.
        for command in (
            "command cd build ; rm -rf ../.stage",
            "Set-Location build ; Remove-Item ../.stage -Recurse -Force",
        ):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "index.md", "# Stage\n")
                (root / "build").mkdir()
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "deny", command)
            self.assertIn("deleting", reason(result).lower())

    def test_bare_arithmetic_command_is_not_a_heredoc(self):
        # Round 12 (13th pass): bare `((1 << END))` is arithmetic, not a heredoc.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "((1 << END)) ;\nrm -rf .stage ;\nEND"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_cd_ddash_dash_prefixed_operand(self):
        # Round 12 (13th pass): `cd -- -foo` enters the directory named -foo.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "-foo").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd -- -foo ; rm -rf ../.stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_whole_tree_delete_allowed_without_stage(self):
        # Round 12 (13th pass): a pre-init workspace has no `.stage` to protect,
        # so `rm -rf .` must not be denied.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "rm -rf ."},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_backslash_and_split_quote_heredoc_delimiter(self):
        # Round 12 (13th pass): `<<\EOF` and `<<E"OF"` are valid quoted heredoc
        # delimiters — body must be treated as data.
        for command in (
            "cat <<\\EOF\nrm -rf .stage\nEOF",
            'cat <<E"OF"\nrm -rf .stage\nEOF',
        ):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "index.md", "# Stage\n")
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "allow", command)

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_logical_cwd_dotdot_after_symlink(self):
        # Round 12 (14th pass): bash `cd -L` applies `..` to the LOGICAL path —
        # `cd link ; cd ..` (link -> build/deep) returns to the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build" / "deep").mkdir(parents=True)
            (root / "link").symlink_to(root / "build" / "deep", target_is_directory=True)
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd link ; cd .. ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt" or os.geteuid() == 0, "needs POSIX non-root for X_OK")
    def test_cd_into_untraversable_dir_fails(self):
        # Round 12 (14th pass): a dir without execute permission cannot be
        # entered; `cd build ; rm -rf .stage` stays in the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            build = root / "build"
            build.mkdir()
            build.chmod(0)
            try:
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": "cd build ; rm -rf .stage"},
                }
                result = stage_guard.handle_event("pre-tool-use", payload)
            finally:
                build.chmod(0o700)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_external_wrapper_cd_is_not_peeled(self):
        # Over-engineering audit: `nohup`/`nice`/`time` cannot run the shell
        # builtin `cd`, so the shell stays put — the wrapper must NOT be peeled
        # to track a phantom cd (which would be fail-open).
        for command in (
            "nohup cd build ; rm -rf .stage",
            "nice cd build ; rm -rf .stage",
        ):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.write_stage_file(root, "index.md", "# Stage\n")
                (root / "build").mkdir()
                payload = {
                    "tool_name": "Bash",
                    "cwd": str(root),
                    "tool_input": {"command": command},
                }

                result = stage_guard.handle_event("pre-tool-use", payload)

            self.assertEqual(decision(result), "deny", command)
            self.assertIn("deleting", reason(result).lower())

    def test_powershell_backtick_escaped_separator(self):
        # Round 12 (14th pass): a PowerShell backtick escapes the following `;`
        # — `Write-Output `; Set-Location build` is one command, so the delete
        # runs from the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {
                    "command": "Write-Output `; Set-Location build ; Remove-Item .stage -Recurse",
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_heredoc_terminator_space_indent_is_not_end(self):
        # Round 12 (14th pass): a plain `<<EOF` terminator must match exactly; a
        # space-indented `  EOF` is still body, so the rm below it is data.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cat <<EOF\n  EOF\nrm -rf .stage\nEOF"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    def test_cd_attached_redirection_is_split(self):
        # Round 12 (15th pass, representative): `cd build>/dev/null` is a
        # successful cd with an attached redirection.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd build>/dev/null ; cd .. ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    def test_unknown_cd_option_fails_closed(self):
        # Round 12 (15th pass, representative): bash rejects `cd -Z`, so the
        # shell stays in the workspace.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "build").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "cd -Z build ; rm -rf .stage"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("deleting", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_content_write_through_excluded_symlink_is_governed(self):
        # Round 12 (15th pass, representative): a Write to `.git/link.py`
        # (-> src/app.py) modifies the governed source through the symlink; the
        # structural `.git` exclusion applies to unlink, not content writes.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / ".git").mkdir()
            (root / "src").mkdir()
            (root / "src" / "app.py").write_text("x", encoding="utf-8")
            (root / ".git" / "link.py").symlink_to(root / "src" / "app.py")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": ".git/link.py", "content": "y"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_scope_judges_the_resolved_target_of_a_content_write(self):
        # Round 12 (15th pass, representative): a Write to `aliases/link.py`
        # (-> src/app.py) modifies src/app.py; a scope of only `aliases` must
        # not authorize it (content writes follow the symlink).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "aliases").mkdir()
            (root / "src").mkdir()
            (root / "src" / "app.py").write_text("x", encoding="utf-8")
            (root / "aliases" / "link.py").symlink_to(root / "src" / "app.py")
            self.write_work_item(root, status="active", scope="aliases")
            payload = {
                "tool_name": "Write",
                "cwd": str(root),
                "tool_input": {"file_path": "aliases/link.py", "content": "y"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            uncovered = uncovered_targets(root, payload)

        self.assertEqual(decision(result), "allow")
        self.assertEqual(1, len(uncovered))

    def test_destructive_find_below_stage_sibling_is_allowed(self):
        # Companion: a destructive find rooted OUTSIDE `.stage`'s branch stays
        # allowed — ancestor detection must not blanket-deny cleanups.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            (root / "src").mkdir()
            payload = {
                "tool_name": "Bash",
                "cwd": str(root),
                "tool_input": {"command": "find src -name '*.pyc' -delete"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_scope_covers_aliased_parent_with_outward_leaf(self):
        # Companion: a work item scoped to `src` authorizes the same deletion —
        # the entry form must reach the scope match, not just the gate.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, status="active", scope="src")
            (root / "src").mkdir()
            (root / "outside.txt").write_text("x", encoding="utf-8")
            (root / "src" / "link").symlink_to(root / "outside.txt")
            (root / "alias").symlink_to(root / "src", target_is_directory=True)
            patch = "*** Begin Patch\n*** Delete File: alias/link\n*** End Patch\n"
            payload = {"tool_name": "apply_patch", "cwd": str(root), "tool_input": {"command": patch}}

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "allow")


class WorkItemDefaultsTest(unittest.TestCase):
    """The gate-side constructor policy: a work item missing its lifecycle
    fields reads as safe progress (enforcement must not crash or over-deny on
    a sparse item), while the audit-side policy keeps them empty so the enum
    checks fire — pinned in the audit suite."""

    def test_gate_defaults_read_missing_fields_as_safe_progress(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            items = root / ".stage" / "present" / "work" / "items"
            items.mkdir(parents=True)
            (items / "W-0001.md").write_text(
                "---\nid: W-0001\ntitle: Sparse\nscope: src\n---\n# W-0001\n",
                encoding="utf-8",
            )

            loaded = stage_guard.load_work_items(root / ".stage")

        self.assertEqual(1, len(loaded))
        item = loaded[0]
        self.assertEqual("active", item.status)
        self.assertEqual("pending", item.verification)
        self.assertEqual("pending", item.retrospective)
        self.assertEqual("pending", item.promotion)


class IntentPreservationTest(unittest.TestCase):
    write_stage_file = StageGuardTest.write_stage_file
    write_work_item = StageGuardTest.write_work_item
    write_promotion_intent = StageGuardTest.write_promotion_intent

    def test_denied_write_does_not_consume_promotion_intent(self):
        # A single call that hits BOTH the past gate and the registration gate
        # must deny WITHOUT consuming the pending intent: the promotion gate
        # reserves intents by rename, so it validates after every other gate.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(
                root,
                status="completed",
                verification="passed",
                retrospective="completed",
                retrospective_ref="R-0001",
                promotion="approved",
                promotes=".stage/past/canon/principles.md",
            )
            self.write_promotion_intent(root)
            patch = (
                "*** Begin Patch\n"
                "*** Add File: .stage/past/canon/principles.md\n"
                "+x\n"
                "*** Add File: src/rogue.py\n"
                "+x\n"
                "*** End Patch\n"
            )
            payload = {
                "tool_name": "apply_patch",
                "cwd": str(root),
                "tool_input": {"command": patch},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)
            remaining = list((root / ".stage" / ".runtime" / "intents").glob("*.json"))

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())
        self.assertEqual(1, len(remaining))


class ShellDeleteGateTest(unittest.TestCase):
    """Deleting a governed file is a governed modification: rm/del/Remove-Item
    file operands go through the same registration/promotion pipeline as
    writes (globs and variable expansions stay best-effort, README §Limits)."""

    write_stage_file = StageGuardTest.write_stage_file
    write_work_item = StageGuardTest.write_work_item

    def payload(self, root: Path, command: str) -> dict:
        return {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}}

    def run_command(self, root: Path, command: str):
        return stage_guard.handle_event("pre-tool-use", self.payload(root, command))

    def test_deleting_unregistered_governed_file_is_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(root, "rm src/app.py")

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_deleting_registered_file_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_work_item(root, scope="src")

            result = self.run_command(root, "rm src/app.py")

        self.assertEqual(decision(result), "allow")

    def test_delete_operand_is_anchored_at_the_tracked_cwd(self):
        # `cd src && rm app.py` deletes src/app.py, not workspace-root app.py.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            self.write_work_item(root, scope="src")

            covered = self.run_command(root, "cd src && rm app.py")
            command = "cd src && rm ../tools/build.py"
            uncovered = self.run_command(root, command)
            outside = uncovered_targets(root, self.payload(root, command))

        self.assertEqual(decision(covered), "allow")
        self.assertEqual(decision(uncovered), "allow")
        self.assertEqual(["tools/build.py"], outside)

    def test_deleting_past_file_requires_promotion_intent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(root, "rm .stage/past/canon/principles.md")

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())

    def test_double_dash_operand_is_still_gated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(root, "rm -- -odd.py")

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_cd_into_directory_created_in_the_same_command_is_tracked(self):
        # `mkdir scratch && cd scratch && rm ../src/app.py` — the cd target
        # does not exist at hook time, but the same command creates it; the
        # tracker must include the created directory as a possible anchor.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            registration = self.run_command(root, "mkdir scratch && cd scratch && rm ../src/app.py")
            stage_delete = self.run_command(root, "mkdir scratch && cd scratch && rm -rf ../.stage")

        self.assertEqual(decision(registration), "deny")
        self.assertIn("registration", reason(registration).lower())
        self.assertEqual(decision(stage_delete), "deny")
        self.assertIn("deleting", reason(stage_delete).lower())

    def test_deleting_outside_the_workspace_is_not_gated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(root, "rm /tmp/elsewhere.py")

        self.assertEqual(decision(result), "allow")


class TwoPhaseIntentTest(unittest.TestCase):
    """Intent consumption is two-phase: the pre gate reserves (rename to a
    claim, kept through execution), PostToolUse completes it, and a stale
    claim — a run whose post never arrived (crash, rejected permission) — is
    restored for retry instead of burning the authorization."""

    write_stage_file = StageGuardTest.write_stage_file
    write_work_item = StageGuardTest.write_work_item
    write_promotion_intent = StageGuardTest.write_promotion_intent

    def promoted_item(self, root: Path) -> None:
        self.write_work_item(
            root,
            status="completed",
            verification="passed",
            retrospective="completed",
            retrospective_ref="R-0001",
            promotion="approved",
            promotes=".stage/past/canon/principles.md",
        )

    def payload(self, root: Path) -> dict:
        return {
            "tool_name": "Write",
            "cwd": str(root),
            "tool_input": {"file_path": ".stage/past/canon/principles.md", "content": "x"},
        }

    def intents_dir(self, root: Path) -> Path:
        return root / ".stage" / ".runtime" / "intents"

    def test_allowed_past_write_keeps_the_claim_until_post(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promoted_item(root)
            self.write_promotion_intent(root)

            allowed = stage_guard.handle_event("pre-tool-use", self.payload(root))
            intents = list(self.intents_dir(root).glob("*.json"))
            claims = list(self.intents_dir(root).glob("*.json.claim-*"))

        self.assertEqual(decision(allowed), "allow")
        self.assertEqual(0, len(intents))
        self.assertEqual(1, len(claims))

    def test_post_tool_use_completes_the_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promoted_item(root)
            self.write_promotion_intent(root)

            stage_guard.handle_event("pre-tool-use", self.payload(root))
            stage_guard.handle_event("post-tool-use", self.payload(root))
            leftover = list(self.intents_dir(root).glob("*"))

        self.assertEqual([], leftover)

    def test_stale_claim_is_restored_for_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promoted_item(root)
            intent_path = self.write_promotion_intent(root)
            claim = intent_path.with_name(intent_path.name + ".claim-deadbeef")
            intent_path.rename(claim)
            old = 1_000_000_000
            os.utime(claim, (old, old))

            # Any pre-gate evaluation sweeps stale claims back to intents.
            allowed = stage_guard.handle_event("pre-tool-use", self.payload(root))
            claims = list(self.intents_dir(root).glob("*.json.claim-*"))

        self.assertEqual(decision(allowed), "allow")
        self.assertEqual(1, len(claims))  # restored, then re-claimed by this allow

    def test_fresh_claim_is_not_restored(self):
        # A claim younger than the restore age belongs to a run still in
        # flight — restoring it early would double-spend the authorization.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promoted_item(root)
            intent_path = self.write_promotion_intent(root)
            claim = intent_path.with_name(intent_path.name + ".claim-deadbeef")
            intent_path.rename(claim)

            denied = stage_guard.handle_event("pre-tool-use", self.payload(root))
            claims = list(self.intents_dir(root).glob("*.json.claim-*"))

        self.assertEqual(decision(denied), "deny")
        self.assertEqual(1, len(claims))

    def test_restored_claim_yields_to_a_replanted_intent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promoted_item(root)
            intent_path = self.write_promotion_intent(root)
            claim = intent_path.with_name(intent_path.name + ".claim-deadbeef")
            import shutil

            shutil.copy(intent_path, claim)  # re-planted while a stale claim exists
            old = 1_000_000_000
            os.utime(claim, (old, old))

            stage_guard.handle_event("pre-tool-use", self.payload(root))
            claims = [
                path
                for path in self.intents_dir(root).glob("*.json.claim-*")
                if path.name.endswith("claim-deadbeef")
            ]

        self.assertEqual([], claims)

    def test_claim_age_measures_from_reservation_not_intent_planting(self):
        # rename() preserves the intent's old mtime — the claim must be
        # stamped at reservation time, or a long-planted intent's claim would
        # read as stale while its tool is still running and a concurrent
        # evaluation could restore it into a second authorization
        # (codex review, P1).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promoted_item(root)
            intent_path = self.write_promotion_intent(root)
            old = 1_000_000_000
            os.utime(intent_path, (old, old))

            allowed = stage_guard.handle_event("pre-tool-use", self.payload(root))
            retry = stage_guard.handle_event("pre-tool-use", self.payload(root))
            claims = list(self.intents_dir(root).glob("*.json.claim-*"))

        self.assertEqual(decision(allowed), "allow")
        self.assertEqual(decision(retry), "deny")  # fresh claim not restorable
        self.assertEqual(1, len(claims))

    def test_post_consumes_only_its_own_claim(self):
        # A re-planted intent claimed by a concurrent run must survive the
        # FIRST run's post — path matching alone would burn both
        # authorizations (codex confirmation round, P1).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promoted_item(root)
            self.write_promotion_intent(root)

            first = dict(self.payload(root), tool_use_id="use-first")
            stage_guard.handle_event("pre-tool-use", first)
            self.write_promotion_intent(root)  # re-planted while first runs
            second = dict(self.payload(root), tool_use_id="use-second")
            stage_guard.handle_event("pre-tool-use", second)
            self.assertEqual(2, len(list(self.intents_dir(root).glob("*.json.claim-*"))))

            stage_guard.handle_event("post-tool-use", first)
            remaining = list(self.intents_dir(root).glob("*.json.claim-*"))
            surviving = remaining[0].read_text(encoding="utf-8") if remaining else ""

        self.assertEqual(1, len(remaining))
        self.assertIn("use-second", surviving)

    def test_post_without_past_targets_is_a_noop(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.promoted_item(root)
            self.write_promotion_intent(root)

            result = stage_guard.handle_event(
                "post-tool-use",
                {
                    "tool_name": "Write",
                    "cwd": str(root),
                    "tool_input": {"file_path": "src/app.py", "content": "x"},
                },
            )
            intents = list(self.intents_dir(root).glob("*.json"))

        self.assertEqual({}, result)
        self.assertEqual(1, len(intents))


class ShellWriteAnchorTest(unittest.TestCase):
    """Write-target extraction is cwd-anchored like delete extraction: a
    preceding cd rebases redirect/cp/mv/tee/sed targets, and quoted operator
    characters are data, not redirects."""

    write_stage_file = StageGuardTest.write_stage_file
    write_work_item = StageGuardTest.write_work_item

    def payload(self, root: Path, command: str) -> dict:
        return {"tool_name": "Bash", "cwd": str(root), "tool_input": {"command": command}}

    def run_command(self, root: Path, command: str):
        return stage_guard.handle_event("pre-tool-use", self.payload(root, command))

    def test_redirect_target_is_anchored_at_the_tracked_cwd(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            self.write_work_item(root, scope="src")

            covered = self.run_command(root, "cd src && printf x > gen.py")
            command = "cd src && printf x > ../rogue.py"
            uncovered = self.run_command(root, command)
            outside = uncovered_targets(root, self.payload(root, command))

        self.assertEqual(decision(covered), "allow")
        self.assertEqual(decision(uncovered), "allow")
        self.assertEqual(["rogue.py"], outside)

    def test_quoted_redirect_text_is_not_a_write_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(root, 'echo "see > note.py"')

        self.assertEqual(decision(result), "allow")

    def test_copy_and_move_destinations_are_anchored(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            self.write_work_item(root, scope="src")

            covered = self.run_command(root, "cd src && cp ../README.md copy.py")
            command = "cd src && mv x.py ../out.py"
            uncovered = self.run_command(root, command)
            outside = uncovered_targets(root, self.payload(root, command))

        self.assertEqual(decision(covered), "allow")
        self.assertEqual(decision(uncovered), "allow")
        self.assertEqual(["out.py"], outside)

    def test_tee_target_behind_double_dash_is_gated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(root, "tee -- -odd.py")

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_redirect_inside_command_substitution_is_gated(self):
        # The substitution's inner redirect executes with it — quoting the
        # substitution must not hide the write (codex review, P1).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(root, 'echo "$(printf x > rogue.py)"')

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_single_quoted_substitution_literal_is_not_a_write(self):
        # `echo '$(printf x > rogue.py)'` passes LITERAL text — single quotes
        # suppress the substitution, unlike the double-quoted form above
        # (codex confirmation round, P2).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(root, "echo '$(printf x > rogue.py)'")

        self.assertEqual(decision(result), "allow")

    def test_quoted_or_escaped_redirect_argument_is_not_a_write(self):
        # `echo "> src/app.py"` and `echo \>src/app.py` pass an ordinary
        # argument — quote/escape context survives into redirect
        # classification (codex review, P2).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            quoted = self.run_command(root, 'echo "> src/app.py"')
            escaped = self.run_command(root, "echo \\>src/app.py")

        self.assertEqual(decision(quoted), "allow")
        self.assertEqual(decision(escaped), "allow")

    def test_ampersand_redirect_write_target_is_gated(self):
        # `&>` arrives with its fd-`&` as a sentinel; the write extractor must
        # still read it as an output redirect.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(root, "printf x &> gen.py")

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_quoted_operator_in_operand_is_a_filename_character(self):
        # `cp x 'src>backup.py'` writes the top-level file `src>backup.py` —
        # a quoted `>` must not truncate the operand to `src` and ride that
        # scope's registration (codex review round 2, P2).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            self.write_work_item(root, scope="src")

            command = "cp README.md 'src>backup.py'"
            result = self.run_command(root, command)
            outside = uncovered_targets(root, self.payload(root, command))

        self.assertEqual(decision(result), "allow")
        self.assertEqual(["src>backup.py"], outside)

    def test_redirect_into_past_through_cwd_requires_intent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sub").mkdir()
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = self.run_command(
                root, "cd sub && printf x > ../.stage/past/canon/principles.md"
            )

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())


class ConfiguredWriteToolTest(unittest.TestCase):
    """settings.json `extra_write_tools` — the registration seam for host/MCP
    file-writing tools whose names are not in the built-in allowlist."""

    def write_stage_file(self, root: Path, relative: str, content: str) -> Path:
        path = root / ".stage" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def write_work_item(self, root: Path, *, scope: str) -> Path:
        return self.write_stage_file(
            root,
            "work/current/W-0001.md",
            (
                "---\nid: W-0001\ntitle: Test work\nstatus: active\nverification: pending\n"
                f"retrospective: pending\nretrospective_ref:\npromotion: pending\nscope: {scope}\n"
                "promotes:\n---\n# W-0001 Test work\n"
            ),
        )

    def write_settings(self, root: Path, data: dict) -> Path:
        return self.write_stage_file(
            root, "settings.json", json.dumps({"schema_version": 5, **data})
        )

    def payload(self, root: Path, target: str) -> dict:
        return {
            "tool_name": "mcp__filesystem__write_file",
            "cwd": str(root),
            "tool_input": {"path": target, "content": "x"},
        }

    def test_unregistered_tool_name_bypasses_gates_by_default(self):
        # Documented limit: a tool name the harness does not know is not gated.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")

            result = stage_guard.handle_event("pre-tool-use", self.payload(root, "src/app.py"))

        self.assertEqual(decision(result), "allow")

    def test_configured_write_tool_hits_registration_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_settings(root, {"extra_write_tools": ["mcp__filesystem__write_file"]})

            result = stage_guard.handle_event("pre-tool-use", self.payload(root, "src/app.py"))

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_configured_write_tool_with_matching_scope_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_settings(root, {"extra_write_tools": ["mcp__filesystem__write_file"]})
            self.write_work_item(root, scope="src")

            result = stage_guard.handle_event("pre-tool-use", self.payload(root, "src/app.py"))

        self.assertEqual(decision(result), "allow")

    def test_configured_write_tool_hits_promotion_gate_for_official(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_settings(root, {"extra_write_tools": ["mcp__filesystem__write_file"]})

            result = stage_guard.handle_event(
                "pre-tool-use", self.payload(root, ".stage/official/canon/principles.md")
            )

        self.assertEqual(decision(result), "deny")
        self.assertIn("promotion", reason(result).lower())

    def test_configured_write_tool_content_is_projected_for_hierarchy(self):
        # A registered {path, content} writer creating a child under a
        # finalized parent must not slip past the hierarchy gate.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_settings(root, {"extra_write_tools": ["mcp__filesystem__write_file"]})
            self.write_stage_file(
                root,
                "work/current/W-0001/_epic.md",
                (
                    "---\nid: W-0001\ntitle: Parent\nstatus: completed\nverification: passed\n"
                    "retrospective: completed\nretrospective_ref: R-0001\npromotion: approved\n"
                    "scope:\npromotes:\n---\n# W-0001\n"
                ),
            )
            child = (
                "---\nid: W-0002\ntitle: Child\nstatus: active\n"
                "verification: pending\nretrospective: pending\npromotion: pending\n"
                "scope:\npromotes:\n---\n# W-0002\n"
            )
            payload = {
                "tool_name": "mcp__filesystem__write_file",
                "cwd": str(root),
                "tool_input": {
                    "path": ".stage/work/current/W-0001/W-0002/_story.md",
                    "content": child,
                },
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("hierarchy", reason(result).lower())

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_configured_write_tool_content_write_follows_symlinks(self):
        # A registered content writer dereferences a symlink like Write does:
        # an excluded entry pointing at a governed file must still be gated.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_settings(root, {"extra_write_tools": ["mcp__filesystem__write_file"]})
            (root / "src").mkdir()
            (root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
            (root / ".git").mkdir()
            (root / ".git" / "link.py").symlink_to(root / "src" / "app.py")
            payload = {
                "tool_name": "mcp__filesystem__write_file",
                "cwd": str(root),
                "tool_input": {"path": ".git/link.py", "content": "x = 2\n"},
            }

            result = stage_guard.handle_event("pre-tool-use", payload)

        self.assertEqual(decision(result), "deny")
        self.assertIn("registration", reason(result).lower())

    def test_invalid_extra_write_tools_type_is_fail_closed(self):
        # A mistyped registration (string instead of list) must not read as a
        # healthy settings file — the governed scope cannot be trusted.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_settings(root, {"extra_write_tools": "mcp__filesystem__write_file"})

            result = stage_guard.handle_event(
                "pre-tool-use",
                {
                    "tool_name": "Write",
                    "cwd": str(root),
                    "tool_input": {"file_path": "src/app.py", "content": "x"},
                },
            )

        self.assertEqual(decision(result), "deny")
        self.assertIn("governance", reason(result).lower())

    def test_malformed_settings_drops_extra_tools_but_keeps_builtin_gates(self):
        # Registration read from broken settings yields no extra tools — the
        # unknown name falls back to the documented ungated default, while
        # built-in tools stay behind the governance fail-closed deny.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_stage_file(root, "index.md", "# Stage\n")
            self.write_stage_file(root, "settings.json", "{not json")

            unknown = stage_guard.handle_event("pre-tool-use", self.payload(root, "src/app.py"))
            builtin = stage_guard.handle_event(
                "pre-tool-use",
                {
                    "tool_name": "Write",
                    "cwd": str(root),
                    "tool_input": {"file_path": "src/app.py", "content": "x"},
                },
            )

        self.assertEqual(decision(unknown), "allow")
        self.assertEqual(decision(builtin), "deny")
        self.assertIn("governance", reason(builtin).lower())


if __name__ == "__main__":
    unittest.main()
