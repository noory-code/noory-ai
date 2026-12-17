"""Active schema-v4 template tree contract."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[2]
PROJECT_SETTINGS = PLUGIN_ROOT.parent / ".stage" / "settings.json"
V3_ROOT = PLUGIN_ROOT / "templates" / "project-stage"
V4_ROOT = PLUGIN_ROOT / "templates" / "v4" / "project-stage"
V4_LOCALE_ROOT = PLUGIN_ROOT / "templates" / "v4" / "locales" / "ko"

EXTRA_V4_FILES = {
    Path("decisions/index.md"),
    Path("official/decisions/archive/README.md"),
    Path("official/decisions/archive/index.md"),
    Path("official/proposals/archive/README.md"),
    Path("official/proposals/archive/index.md"),
    Path("official/state/archive/README.md"),
    Path("official/state/archive/index.md"),
    Path("official/work/archive/items/_epic.md"),
    Path("official/work/archive/items/_story.md"),
    Path("roadmap/milestones/index.md"),
    Path("roadmap/themes/index.md"),
    Path("work/current/_epic.md"),
    Path("work/current/_story.md"),
    Path("work/planned/_epic.md"),
    Path("work/planned/_story.md"),
}

_INIT_SPEC = importlib.util.spec_from_file_location(
    "template_v4_init_stage", PLUGIN_ROOT / "scripts" / "init_stage.py"
)
assert _INIT_SPEC is not None and _INIT_SPEC.loader is not None
init_stage = importlib.util.module_from_spec(_INIT_SPEC)
_INIT_SPEC.loader.exec_module(init_stage)


def v4_path(relative: Path) -> Path:
    """Map one schema-v3 template path to its schema-v4 destination."""
    value = relative.as_posix()
    if value == "settings.json":
        return Path("settings.jsonc")
    relocations = (
        ("past/canon", "official/canon"),
        ("past/model", "official/model"),
        ("past/decisions", "official/decisions"),
        ("past/work/archive", "official/work/archive"),
        ("present/work/items", "work/current"),
        ("present/work/decisions", "decisions/pending"),
        ("present/work/retrospectives", "work/retrospectives"),
        ("present/work/active.md", "work/active.md"),
        ("present/work/review.md", "work/review.md"),
        ("present/state", "state"),
        ("future/backlog/items", "work/planned"),
        ("future/backlog/index.md", "work/planned/index.md"),
        ("future/backlog/views", "work/views"),
        ("future/proposals", "proposals"),
        ("future/roadmap", "roadmap"),
    )
    for source, destination in relocations:
        if value == source or value.startswith(f"{source}/"):
            return Path(f"{destination}{value[len(source):]}")
    return relative


def frontmatter_keys(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        return []
    keys = []
    for line in lines[1:]:
        if line == "---":
            break
        keys.append(line.split(":", 1)[0])
    return keys


class TemplateV4Test(unittest.TestCase):
    def files_under(self, root: Path) -> set[Path]:
        return {path.relative_to(root) for path in root.rglob("*") if path.is_file()}

    def test_v4_tree_mirrors_v3_file_set_under_renamed_roots(self):
        # The v3 work lists have no v4 template: their views are derived from card
        # status (DE-00000091).
        retired = {
            Path("present/work/active.md"),
            Path("present/work/review.md"),
            Path("future/backlog/index.md"),
        }
        expected = {
            v4_path(path) for path in self.files_under(V3_ROOT) if path not in retired
        } | EXTRA_V4_FILES
        self.assertEqual(expected, self.files_under(V4_ROOT))

    def test_v4_tree_is_active_and_v3_operations_are_verbatim(self):
        self.assertEqual(V4_ROOT, init_stage.TEMPLATE_ROOT)
        self.assertNotEqual(V3_ROOT, init_stage.TEMPLATE_ROOT)
        self.assertEqual(
            (V3_ROOT / "operations/verification.md").read_bytes(),
            (V4_ROOT / "operations/verification.md").read_bytes(),
        )

    def test_v4_settings_marker_is_bundled_and_init_is_cut_over(self):
        settings_text = (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8")
        self.assertIn('"schema_version": 5', settings_text)
        self.assertIn("//", settings_text)
        v3_settings = json.loads((V3_ROOT / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(3, v3_settings["schema_version"])
        self.assertEqual(V4_ROOT, init_stage.TEMPLATE_ROOT)

    def test_v4_settings_documents_hierarchy_executor_and_subtree_limit_contracts(self):
        settings_text = (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8")

        self.assertIn("STAGE_WORK_ITEM_ANCESTOR_PATHS", settings_text)
        self.assertIn('"preflights"', settings_text)
        self.assertIn("null", settings_text)
        self.assertIn('"max_attempts_per_item"', settings_text)
        self.assertIn('"max_iterations"', settings_text)
        self.assertIn('"max_wall_clock_seconds"', settings_text)

    def test_project_declares_preflight_policy_for_every_executor_venue(self):
        settings = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))

        self.assertEqual(set(settings["executors"]), set(settings["preflights"]))

    def test_project_pins_the_current_model_in_all_eight_driver_commands(self):
        settings = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))
        commands = {
            "executor.claude": settings["executors"]["claude"],
            "executor.codex": settings["executors"]["codex"],
            "reviewer.claude": settings["review"]["reviewers"]["claude"],
            "reviewer.codex": settings["review"]["reviewers"]["codex"],
            **{
                f"strength.{name}": command
                for name, command in settings["review"]["strengths"].items()
                if command is not None
            },
        }

        self.assertEqual(8, len(commands))
        for name, command in commands.items():
            with self.subTest(name=name):
                if name == "executor.claude":
                    self.assertIn("--model 'opus[1m]'", command)
                elif name == "reviewer.claude":
                    # The guarded companion builds the claude command from this pin.
                    self.assertIn('--env "STAGE_CLAUDE_REVIEW_MODEL=opus[1m]" -- python3 ', command)
                elif name.startswith("strength."):
                    # The close review runs on agy; its companion builds the command from this pin.
                    self.assertIn(
                        '--label agy --env "STAGE_AGY_REVIEW_MODEL=gemini-4-carbon-medium" '
                        '--env "STAGE_AGY_REVIEW_COMMANDS=git log,git show,git diff,git status,ls,cat,grep,head,tail,wc,python3 -m unittest" -- python3 ',
                        command,
                    )
                else:
                    self.assertIn("--model gpt-6-astra --effort high", command)
                    self.assertNotIn("--model gpt-6-sol", command)

    def test_project_review_commands_use_no_shell_specific_syntax(self):
        # One settings file serves macOS, Linux, and Windows, so a review command has
        # to run in both a POSIX shell and cmd.exe. run_review.py does what the shell
        # syntax used to do.
        review = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))["review"]
        commands = {**review["reviewers"], **review["strengths"]}
        for name, command in commands.items():
            if command is None:
                continue
            with self.subTest(name=name):
                self.assertTrue(command.startswith("python3 stage/scripts/run_review.py "))
                for token in ("$(", "$?", "2>&1", ">>", "||", "&&", "'", "%", "`", "^"):
                    self.assertNotIn(token, command)

    def test_project_claude_reviewer_may_write_only_its_verdict_file(self):
        command = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))["review"]["reviewers"][
            "claude"
        ]
        # Not every Windows host has a `python3` executable; the settings file may name one.
        command = command.replace("python3 ", f'"{sys.executable}" ', 1)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            fake_code = (
                "import json, os, sys\n"
                "open(os.environ['FAKE_ARGV'], 'w').write(json.dumps(sys.argv[1:]))\n"
            )
            if sys.platform == "win32":
                # Windows has no shebang; `claude` is a .cmd shim there, as npm installs it.
                (bin_dir / "claude_fake.py").write_text(fake_code, encoding="utf-8")
                (bin_dir / "claude.cmd").write_text(
                    f'@"{sys.executable}" "%~dp0claude_fake.py" %*\r\n', encoding="utf-8"
                )
            else:
                fake = bin_dir / "claude"
                fake.write_text(f"#!{sys.executable}\n{fake_code}", encoding="utf-8")
                fake.chmod(0o755)
            review_tmp = root / "review-tmp"
            review_tmp.mkdir()
            verdict = root / "verdicts" / "W-1.json"
            env = {
                **os.environ,
                "PATH": f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}",
                "FAKE_ARGV": str(root / "argv.json"),
                "STAGE_CHANGED_PATHS_FILE": str(review_tmp / "changed-paths.json"),
                "STAGE_REVIEW_VERDICT_FILE": str(verdict),
                "STAGE_WORK_LOG_PATH": str(root / "log.md"),
                "STAGE_WORK_ITEM_PATH": str(root / "card.md"),
            }

            # Drivers and close_work run review commands from the project root.
            subprocess.run(
                command,
                shell=True,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=PROJECT_SETTINGS.parent.parent,
            )
            argv = json.loads((root / "argv.json").read_text(encoding="utf-8"))
            rule_path = verdict.resolve().as_posix()
            if sys.platform == "win32":
                # C:/dir/file is matched as /c/dir/file.
                rule_path = "/" + rule_path[0].lower() + rule_path[2:]
            # Claude Code offers a PowerShell tool beside Bash on Windows.
            shell_tools = ["Bash", "PowerShell"] if sys.platform == "win32" else ["Bash"]
            denied = [
                rule
                for tool in shell_tools
                for command in ("git push", "git commit")
                for rule in (f"{tool}({command})", f"{tool}({command}:*)")
            ]

        self.assertEqual(
            [
                "-p",
                # The stand-in reads every tool call from this stream (W-00000416).
                "--output-format",
                "stream-json",
                "--verbose",
                "--add-dir",
                str(review_tmp),
                "--model",
                "opus[1m]",
                "--allowedTools",
                f"Edit(/{rule_path})",
                *shell_tools,
                "--disallowedTools",
                *denied,
                "--",
            ],
            argv[:-1],
        )
        self.assertTrue(argv[-1].startswith("You are an independent code reviewer."))
        self.assertNotIn("acceptEdits", command)
        self.assertNotIn("Write(", command)

    def test_reviewers_judge_by_running_and_name_how_they_judged(self):
        rules = (
            # The judgment method of every criterion (DE-00000101, 2-가).
            "method says how you judged that criterion: ran when you ran a command or observed "
            "the behavior yourself, read when you read files or records, unable when you could "
            "not gather the evidence the criterion needs.",
            # The skeptical default.
            "A criterion whose evidence you did not see yourself is FAIL: the executor report, "
            "the work log, and comments in the code are claims, not evidence.",
            "A criterion that asks for a command result or observed behavior needs method ran, "
            "and a criterion with method unable is always FAIL.",
            # A check only the user's machine or the user can show is judged from its line on
            # the card, and stays unable without one (W-00000418).
            "The exception is a criterion that only a whole session, a machine of the user, or the "
            "user can show: judge it with method read from a line under ## Verification of the "
            "card that starts with - Observed, - Checked, or - User verdict and names that "
            "criterion.",
            "Pass it only when that line says held and gives its date, where it was checked, the "
            "command or action, and what it showed; a - User verdict line gives its date, the "
            "words of the user, and what the verdict rests on.",
            "Say in its reason which line you read and that you did not run the check yourself.",
            "When the card has no such line for the criterion, its method is unable.",
            # The reviewer's own probe instead of a repeat of close's checks (2-다).
            "close_work.py runs the stored acceptance checks of the card itself, so repeating one is "
            "not your evidence: for each criterion that needs method ran, run at least one "
            "command you chose yourself that could show the criterion false, and say in its "
            "reason which command you ran and what it showed.",
            # The widened shell permission is bounded by the prompt and the write comparison.
            "Change no file other than $STAGE_REVIEW_VERDICT_FILE, keep scratch files in the "
            "system temp folder, and never commit or push: a review that changes the "
            "repository fails.",
        )
        review = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))["review"]
        commands = {
            "reviewer.claude": review["reviewers"]["claude"],
            "reviewer.codex": review["reviewers"]["codex"],
            **{
                f"strength.{name}": command
                for name, command in review["strengths"].items()
                if command is not None
            },
        }
        template = " ".join(
            line.strip().removeprefix("//").strip()
            for line in (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8").splitlines()
        )

        self.assertEqual(6, len(commands))
        for rule in rules:
            for name, command in commands.items():
                with self.subTest(name=name, rule=rule):
                    self.assertIn(rule, command)
            with self.subTest(name="template", rule=rule):
                self.assertIn(rule, template)

    def test_project_review_strengths_can_write_verdict_files(self):
        settings = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))
        strengths = settings["review"]["strengths"]

        self.assertEqual({"off", "light", "standard", "deep", "red-team"}, set(strengths))
        self.assertIsNone(strengths["off"])
        for name in ("light", "standard", "deep", "red-team"):
            with self.subTest(name=name):
                # The companion runs agy in accept-edits mode and adds the verdict file's folder.
                self.assertIn("python3 stage/scripts/agy_review_companion.py ", strengths[name])

    def test_project_driver_commands_do_not_run_backtick_command_substitution(self):
        settings = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))
        commands = {
            **{
                f"executor.{name}": command
                for name, command in settings["executors"].items()
            },
            **{
                f"reviewer.{name}": command
                for name, command in settings["review"]["reviewers"].items()
            },
            **{
                f"strength.{name}": command
                for name, command in settings["review"]["strengths"].items()
                if command is not None
            },
        }

        self.assertEqual(8, len(commands))
        for name, command in commands.items():
            with self.subTest(name=name):
                self.assertNotIn("`", command)

    def test_v4_settings_template_does_not_suggest_backtick_command_substitution(self):
        settings_text = (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8")

        self.assertNotIn("`", settings_text)

    def test_v4_settings_template_exposes_all_eight_model_pinning_positions(self):
        settings_text = (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8")
        settings = json.loads(
            "\n".join(
                line
                for line in settings_text.splitlines()
                if not line.lstrip().startswith("//")
            )
        )
        commands = list(settings["executors"].values())
        commands += list(settings["review"]["reviewers"].values())
        commands += [
            command
            for command in settings["review"]["strengths"].values()
            if command is not None
        ]

        self.assertEqual(8, len(commands))
        self.assertIn("--model", settings_text)

    def test_executor_prompts_share_ancestor_and_cumulative_reporting_instructions(self):
        ancestor_instruction = (
            "Read the selected card at $STAGE_WORK_ITEM_PATH and every ancestor card "
            "listed in $STAGE_WORK_ITEM_ANCESTOR_PATHS before acting; together they "
            "are the whole instruction."
        )
        reporting_instruction = (
            "Changed paths (JSON) must contain every repository-relative path changed "
            "for this card across all attempts."
        )
        template_settings = (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8")

        self.assertIn(ancestor_instruction, template_settings)
        self.assertIn(reporting_instruction, template_settings)

    def test_executor_prompts_share_autonomy_and_reporting_contract(self):
        settings = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))
        template_settings = (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8")
        required_fragments = (
            "Do work needed for the card's purpose, including work outside its declared scope.",
            "Report every decision you make and every scope boundary crossing.",
            "Skip work the purpose does not need without reporting it.",
            "Decisions made:",
            "Work not done:",
            "Use None when there is nothing to report for a field.",
            "Decisions made: in every attempt restates each earlier decision still in effect,",
            "because close copies only the latest report onto the card.",
            "Do not edit the card's status, verification, review, retrospective, or retrospective_ref",
            "restores an attempt that changes them.",
        )

        self.assertEqual({"claude", "codex"}, set(settings["executors"]))
        for command in (*settings["executors"].values(), template_settings):
            with self.subTest(command=command):
                for fragment in required_fragments:
                    self.assertIn(fragment, command)

    def test_review_prompts_require_reading_executor_judgment_fields(self):
        settings = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))
        review = settings["review"]
        commands = list(review["reviewers"].values()) + [
            command
            for command in review["strengths"].values()
            if command is not None
        ]
        instruction = (
            "Read the non-empty Decisions made: and Work not done: fields in the latest "
            "executor report and judge whether the purpose and scope-boundary reporting "
            "contract was followed."
        )
        template_settings = (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8")

        self.assertEqual(6, len(commands))
        for command in (*commands, template_settings):
            with self.subTest(command=command):
                self.assertIn(instruction, command)

    def test_v4_settings_template_documents_review_verdict_file_contract(self):
        template_settings = (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8")

        self.assertIn("STAGE_REVIEW_VERDICT_FILE", template_settings)
        self.assertIn("STAGE_REVIEW_MODE", template_settings)
        self.assertIn("STAGE_PREVIOUS_REVIEW_VERDICT_FILE", template_settings)
        self.assertIn("STAGE_REVIEW_FAILED_CRITERIA_FILE", template_settings)
        self.assertIn("reviewed_in_round", template_settings)
        self.assertIn('"criteria"', template_settings)
        self.assertIn('"criterion"', template_settings)
        self.assertIn('"verdict"', template_settings)
        self.assertIn('"method":"ran|read|unable"', template_settings)
        self.assertIn('"reason"', template_settings)
        self.assertIn('"approved"', template_settings)

    def test_project_review_prompts_share_every_verdict_validation_condition(self):
        settings = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))
        review = settings["review"]
        commands = list(review["reviewers"].values()) + [
            command
            for command in review["strengths"].values()
            if command is not None
        ]
        required_fragments = (
            "$STAGE_REVIEW_VERDICT_FILE",
            "exactly the keys criteria and approved",
            "objects with exactly the keys criterion, verdict, method, and reason",
            "criterion and reason are non-empty one-line strings",
            "criterion values are unique",
            "method is ran, read, or unable",
            "approved is true exactly when every criterion passes",
            "$STAGE_PREVIOUS_REVIEW_VERDICT_FILE",
            "$STAGE_REVIEW_FAILED_CRITERIA_FILE",
            "judge only those failed criteria plus any previously passing criterion "
            "affected by the paths in $STAGE_CHANGED_PATHS_FILE",
            "write only criteria judged in this round because the driver merges them",
            "Otherwise, judge every ## Success criteria item",
        )

        self.assertEqual(6, len(commands))
        for command in commands:
            with self.subTest(command=command):
                for fragment in required_fragments:
                    self.assertIn(fragment, command)

    def test_project_executor_prompts_limit_empty_claim_to_all_reasoned_rejections(self):
        settings = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))
        executors = settings["executors"]
        instruction = (
            "Only when every failed criterion is declined or deferred with a reason "
            "may Changed paths (JSON) be empty."
        )

        self.assertEqual({"claude", "codex"}, set(executors))
        for command in executors.values():
            with self.subTest(command=command):
                self.assertIn(instruction, command)
                self.assertNotIn(
                    "A reasoned decline or defer may claim an empty Changed paths array.",
                    command,
                )

    def test_executor_prompts_require_a_final_promotion_choice(self):
        project_instruction = (
            "Before exiting, set the selected card's frontmatter 'promotion' to the actual "
            "final choice."
        )
        project_promoted_instruction = (
            "After every declared promotion path has been written, use 'promoted' so the audit "
            "can distinguish choosing promotion from completing it."
        )
        project_settings = json.loads(PROJECT_SETTINGS.read_text(encoding="utf-8"))
        project_commands = project_settings["executors"].values()
        template_settings = (V4_ROOT / "settings.jsonc").read_text(encoding="utf-8")

        for command in project_commands:
            with self.subTest(command=command):
                self.assertIn(project_instruction, command)
                self.assertIn(project_promoted_instruction, command)
        self.assertIn(project_instruction, template_settings)
        self.assertIn(project_promoted_instruction, template_settings)

    def test_close_work_comments_do_not_describe_removed_block_scanning(self):
        source = (
            PLUGIN_ROOT / "skills" / "stage-retrospective" / "close_work.py"
        ).read_text(encoding="utf-8")

        self.assertNotIn("verdict scan", source)
        self.assertNotIn("`BLOCK:` verdict line", source)

    def test_driver_source_has_no_dead_base_repository_paths_field(self):
        source = (PLUGIN_ROOT / "scripts/drive.py").read_text(encoding="utf-8")

        self.assertNotIn("base_repository_paths", source)

    def test_roadmap_templates_have_computed_status_contract(self):
        theme = V4_ROOT / "roadmap/themes/_template.md"
        milestone = V4_ROOT / "roadmap/milestones/_template.md"
        self.assertEqual(["id", "decision_refs"], frontmatter_keys(theme))
        self.assertEqual(["id", "theme", "decision_refs"], frontmatter_keys(milestone))
        self.assertIn("id: TH-00000000", theme.read_text(encoding="utf-8"))
        self.assertIn("id: M-00000000", milestone.read_text(encoding="utf-8"))
        for template in (theme, milestone):
            text = template.read_text(encoding="utf-8")
            self.assertNotIn("status:", text.lower())
            self.assertNotIn("## Status", text)

    def test_roadmap_families_and_pending_decisions_have_indexes(self):
        for relative in {
            Path("decisions/index.md"),
            Path("roadmap/milestones/index.md"),
            Path("roadmap/themes/index.md"),
        }:
            with self.subTest(file=str(relative)):
                self.assertTrue((V4_ROOT / relative).is_file())
                self.assertTrue((V4_LOCALE_ROOT / relative).is_file())

    def test_work_hierarchy_templates_have_no_parent_field(self):
        work_templates = (
            Path("work/planned/_epic.md"),
            Path("work/planned/_story.md"),
            Path("work/planned/_template.md"),
            Path("work/current/_epic.md"),
            Path("work/current/_story.md"),
            Path("work/current/_template.md"),
            Path("official/work/archive/items/_epic.md"),
            Path("official/work/archive/items/_story.md"),
            Path("official/work/archive/items/_template.md"),
        )
        for relative in work_templates:
            with self.subTest(file=str(relative)):
                self.assertNotIn("parent", frontmatter_keys(V4_ROOT / relative))
        locale_invariant = work_templates[:2] + work_templates[3:5]
        for relative in locale_invariant:
            with self.subTest(locale="ko", file=str(relative)):
                self.assertFalse((V4_LOCALE_ROOT / relative).exists())
        for relative in work_templates[6:8]:
            with self.subTest(locale="ko", file=str(relative)):
                self.assertTrue((V4_LOCALE_ROOT / relative).is_file())

    def test_work_hierarchy_templates_ask_scale_specific_questions(self):
        scale_sections = {
            "_epic.md": (
                "## Purpose",
                "## Stories",
                "## User value",
                "## Scope",
                "### Included",
                "### Excluded",
                "## Risks",
                "## Success criteria",
                "## Next action",
            ),
            "_story.md": (
                "## Purpose",
                "## Actions",
                "## User value",
                "## Scope",
                "### Included",
                "### Excluded",
                "## Risks",
                "## Success criteria",
                "## Next action",
            ),
            "_template.md": (
                "## Purpose",
                "## Source",
                "## User value",
                "## Scope",
                "### Included",
                "### Excluded",
                "## Dependencies",
                "## Risks",
                "## Success criteria",
                "## Next action",
            ),
        }
        lifecycle_only = (
            "## Related truth",
            "## Sessions",
            "## Progress",
            "## Verification",
        )

        for lifecycle in ("planned", "current"):
            for filename, sections in scale_sections.items():
                path = V4_ROOT / "work" / lifecycle / filename
                headings = tuple(
                    line
                    for line in path.read_text(encoding="utf-8").splitlines()
                    if line.startswith("## ") or line.startswith("### ")
                )
                expected = sections + (lifecycle_only if lifecycle == "current" else ())
                with self.subTest(lifecycle=lifecycle, template=filename):
                    self.assertEqual(expected, headings)
                    if lifecycle == "current":
                        self.assertNotIn("source", frontmatter_keys(path))


if __name__ == "__main__":
    unittest.main()
