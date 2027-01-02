"""Cards of a project that lists its long-term purposes, and of one that does not."""

from __future__ import annotations

import json
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

STAGE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STAGE / "hooks"))
sys.path.insert(0, str(STAGE / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from python_shell_command import python_command  # noqa: E402
import close_pm_card  # noqa: E402
import stage_context  # noqa: E402
from stage_card_context import card_context  # noqa: E402
from stage_purposes import load_purposes  # noqa: E402
from stage_work import parse_frontmatter  # noqa: E402

REGISTER = STAGE / "skills" / "stage-work" / "register_work.py"
BRIEF = STAGE / "scripts" / "subsession_brief.py"
CLOSE = STAGE / "skills" / "stage-retrospective" / "close_work.py"
ARCHIVE = STAGE / "skills" / "stage-archive" / "archive_work.py"
START = STAGE / "scripts" / "start_work.py"
AUDIT = STAGE / "scripts" / "audit_stage.py"
INIT = STAGE / "scripts" / "init_stage.py"

PURPOSES = """# Long-term purposes

What this project is for.

## Readers find an answer fast

A reader opens the page and sees the answer first.
It works on a slow connection too.

More background that a card does not need.

## Keep what works working (maintenance)

What worked yesterday works today.
"""
NAME = "Readers find an answer fast"
MAINTENANCE = "Keep what works working"
SHORT_BODY = [
    "# W-00000001 Shorten the page",
    "## Purpose",
    "## Success criteria",
    "## Next action",
]


# A call that waits for input or for a program it started fails its test.
BOUNDS = {"stdin": subprocess.DEVNULL, "timeout": 120}


def run(script: Path, root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), "--project-root", str(root), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", **BOUNDS,
    )


def headings(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.startswith("#")]


class LongTermPurposesTest(unittest.TestCase):
    def make(self, listed: str | None = PURPOSES, **settings: object) -> Path:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name).resolve()
        self.assertEqual(run(INIT, root).returncode, 0)
        for name in ("settings.json", "settings.jsonc"):
            (root / ".stage" / name).unlink(missing_ok=True)
        if listed is not None:
            (root / ".stage/purposes.md").write_text(listed, encoding="utf-8")
            settings.setdefault("purposes", ".stage/purposes.md")
        (root / ".stage/settings.json").write_text(
            json.dumps({"schema_version": 5, "language": "en", **settings}), encoding="utf-8"
        )
        return root

    def register(
        self, root: Path, *args: str, without: tuple[str, ...] = ()
    ) -> subprocess.CompletedProcess:
        base = {"--scale": "story", "--kind": "chore", "--title": "Shorten the page",
                "--scope": "src", "--purpose": "Show the answer first",
                "--success-criterion": "The answer is the first line", "--id": "W-00000001"}
        if load_purposes(root / ".stage") is not None:
            base["--next-action"] = "Move the answer up"
        for flag, value in base.items():
            if flag not in args and flag not in without:
                args = (*args, flag, value)
        return run(REGISTER, root, *args)

    def card(self, root: Path, lifecycle: str = "current") -> Path:
        return root / ".stage/work" / lifecycle / "W-00000001/_story.md"

    def cards(self, root: Path) -> list[Path]:
        return [path for path in (root / ".stage/work").rglob("*.md")
                if path.parent.name.startswith("W-")]

    def audit_errors(self, root: Path) -> list[str]:
        return [line for line in run(AUDIT, root).stdout.splitlines() if line.startswith("ERROR")]

    # Registering

    def test_a_card_names_its_long_term_purpose_and_has_three_sections(self) -> None:
        root = self.make()
        done = self.register(root, "--serves", NAME, "--next-action", "Move the answer up")
        self.assertEqual(done.returncode, 0, done.stderr)
        text = self.card(root).read_text(encoding="utf-8")
        self.assertEqual(headings(text), SHORT_BODY)
        self.assertIn("## Next action\n\nMove the answer up\n", text)
        self.assertIn("## Purpose\n\nShow the answer first\n", text)
        self.assertIn("## Success criteria\n\n- The answer is the first line\n", text)
        fields = parse_frontmatter(self.card(root))
        self.assertEqual(fields["serves"], NAME)
        self.assertNotIn("milestone", fields)
        self.assertEqual(self.audit_errors(root), [])

    def test_a_missing_empty_or_unknown_name_makes_no_card(self) -> None:
        for backlog in ((), ("--backlog",)):
            for name in ((), ("--serves", ""), ("--serves", "  "), ("--serves", "Something else")):
                with self.subTest(backlog=backlog, name=name):
                    root = self.make()
                    refused = self.register(root, *backlog, *name)
                    self.assertEqual(refused.returncode, 1)
                    self.assertEqual(self.cards(root), [])
                    self.assertIn(f"- {NAME}\n", refused.stderr)
                    self.assertIn(MAINTENANCE, refused.stderr)
                    command = refused.stderr.split("Run again:", 1)[1]
                    self.assertIn("register_work.py", command)
                    self.assertEqual(command.count("--serves"), 1)
                    self.assertIn("Shorten the page", command)
                    self.assertEqual("--backlog" in command, bool(backlog))

    def test_one_refusal_names_everything_that_is_missing(self) -> None:
        flags = ("--purpose", "--success-criterion", "--serves", "--next-action")
        for blank in ((), ("--purpose", " ", "--success-criterion=", "--next-action", "")):
            for extra, needed in (((), flags), (("--backlog",), flags[:3])):
                with self.subTest(blank=blank, extra=extra):
                    root = self.make()
                    given = blank[:3] if extra else blank
                    refused = self.register(root, *given, *extra, without=flags)
                    self.assertEqual(refused.returncode, 1)
                    self.assertEqual(self.cards(root), [])
                    self.assertIn(f"- {NAME}\n", refused.stderr)
                    first, command = refused.stderr.split("Run again:", 1)
                    again = shlex.split(command.replace('"<name>"', f'"{NAME}"'))
                    for flag in flags:
                        self.assertEqual(flag in first, flag in needed, flag)
                        self.assertEqual(again.count(flag), int(flag in needed), flag)
                    self.assertEqual(run(Path(again[1]), root, *again[4:]).returncode, 0)

    def test_an_action_hears_of_its_parent_and_acceptance_at_once(self) -> None:
        root = self.make()
        refused = self.register(
            root, "--scale", "action", "--autonomous", "--success-criterion", "Kept",
            without=("--purpose",),
        )
        again = shlex.split(refused.stderr.split("Run again:", 1)[1])
        for text in ("--purpose", "--serves", "--parent", "--acceptance", "Kept"):
            self.assertEqual(again.count(text), 1, text)

    def test_a_current_card_needs_its_next_action(self) -> None:
        root = self.make()
        refused = self.register(root, "--serves", NAME, without=("--next-action",))
        self.assertEqual(refused.returncode, 1)
        self.assertIn('--next-action "<', refused.stderr)
        self.assertNotIn("Long-term purposes:", refused.stderr)
        self.assertEqual(self.cards(root), [])
        done = self.register(root, "--maintenance", without=("--next-action",))
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_starting_a_card_needs_its_next_action(self) -> None:
        root = self.make()
        no_next = ("--next-action",)
        self.register(root, "--backlog", "--serves", NAME, without=no_next)
        action = ("--backlog", "--scale", "action", "--parent", "W-00000001", "--id")
        self.register(root, *action, "W-00000002", "--serves", NAME, without=no_next)
        self.register(root, *action, "W-00000003", "--maintenance", without=no_next)
        story = self.card(root, "planned")
        refused = run(START, root, "W-00000001", "--scope", "src")
        self.assertEqual(refused.returncode, 1)
        for name, listed in (("_story.md", True), ("W-00000002.md", True), ("W-00000003.md", False)):
            path = f".stage/work/planned/W-00000001/{name}"
            self.assertEqual(path in refused.stderr, listed, name)
        self.assertFalse(self.card(root).exists())
        for path in (story, story.parent / "W-00000002.md"):
            text = path.read_text(encoding="utf-8").rstrip()
            path.write_text(f"{text}\n\nMeasure it\n", encoding="utf-8")
        started = run(START, root, "W-00000001", "--scope", "src")
        self.assertEqual(started.returncode, 0, started.stderr)

    def test_every_refusal_says_all_and_its_command_makes_the_card(self) -> None:
        names = {"no name": (), "unknown": ("--serves", "Else"), "known": ("--serves", NAME),
                 "the marked one": ("--serves", MAINTENANCE)}
        others = {
            "nothing": ((), ()),
            "answers": ((), ("--purpose", "--success-criterion")),
            "a milestone": (("--milestone", "M-00000001"), ()),
            "an epic": (("--scale", "epic"), ("--next-action",)),
            "two sentences": (("--purpose", "One. Two."), ()),
            "a heading": (("--next-action", "# Go"), ()),
        }
        for marked in (True, False):
            root = self.make(PURPOSES if marked else PURPOSES.replace(" (maintenance)", ""))
            for maintenance in (True, False):
                for name, serves in names.items():
                    for other, (extra, without) in others.items():
                        with self.subTest(
                            marked=marked, maintenance=maintenance, name=name, other=other
                        ):
                            flags = ("--maintenance",) if maintenance else ()
                            done = self.register(root, *flags, *serves, *extra, without=without)
                            right = (
                                marked and name in ("no name", "the marked one") if maintenance
                                else name in ("known", "the marked one")
                            )
                            self.assertEqual(done.returncode == 0, right and other == "nothing")
                            self.assertEqual(bool(self.cards(root)), done.returncode == 0)
                            if done.returncode:
                                text = done.stderr
                                self.assertEqual(f"- {NAME}\n" in text, not right)
                                for flag in (*without, *extra[:1]):
                                    if flag != "--next-action" or not (maintenance and marked):
                                        self.assertIn(flag, text.split("Run again:")[0])
                                again = shlex.split(
                                    text.split("Run again:", 1)[1]
                                    .replace("<name>", NAME).replace("<story or action>", "story")
                                )
                                made = run(Path(again[1]), root, *again[4:])
                                self.assertEqual(made.returncode, 0, made.stderr)
                            for card in self.cards(root):
                                shutil.rmtree(card.parent)

    def test_a_list_with_a_problem_is_refused_with_all_that_is_missing(self) -> None:
        root = self.make("# Nothing listed\n")
        for serves, kept in ((("--serves", NAME), True), ((), False), (("--maintenance",), True)):
            with self.subTest(serves=serves):
                done = self.register(root, *serves, without=("--purpose",))
                self.assertEqual(done.returncode, 1)
                self.assertEqual(self.cards(root), [])
                said, _, again = done.stderr.partition("Run again:")
                self.assertIn("has no `## <name>` heading", said)
                self.assertIn("--purpose", said)
                self.assertNotIn("--serves", said if kept else "")
                self.assertTrue(all(part in again for part in serves))
                self.assertEqual('--serves "<name>"' in again, not kept)

    def test_starting_looks_at_every_card_that_is_not_rejected(self) -> None:
        story, one, two = "_story.md", "W-00000002.md", "W-00000003.md"
        nested = "W-00000004/_story.md", "W-00000004/W-00000005.md"
        # Each record: its status, and whether it says what to do next.
        shapes = {
            "alone": ({story: ("captured", False)}, [story]),
            "a rejected action": (
                {story: ("captured", False), one: ("rejected", False)}, [story]
            ),
            "a rejected action beside an open one": (
                {story: ("captured", True), one: ("rejected", False), two: ("captured", False)},
                [two],
            ),
            "only the rejected one is empty": (
                {story: ("captured", True), one: ("rejected", False), two: ("captured", True)}, []
            ),
            "a rejected story in an epic": (
                {"_epic.md": ("captured", True), nested[0]: ("rejected", False),
                 nested[1]: ("captured", False)}, []
            ),
            "a story in an epic": (
                {"_epic.md": ("captured", True), nested[0]: ("captured", False),
                 nested[1]: ("captured", False)}, list(nested)
            ),
        }
        for shape, (records, empty) in shapes.items():
            with self.subTest(shape=shape):
                root = self.make()
                unit = root / ".stage/work/planned/W-00000001"
                for name, (status, planned) in records.items():
                    path = unit / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    own = path.parent.name if path.name.startswith("_") else path.stem
                    path.write_text(
                        f"---\nid: {own}\ntitle: T\nkind: chore\nvenue:\nserves: {NAME}\n"
                        f"status: {status}\nscope: src\n---\n\n# {own} T\n\n## Purpose\n\nP\n\n"
                        "## Success criteria\n\n- C\n\n## Next action\n"
                        + ("\nGo\n" if planned else ""),
                        encoding="utf-8",
                    )
                done = run(START, root, "W-00000001", "--scope", "src")
                self.assertEqual(done.returncode, int(bool(empty)), done.stderr)
                for name in records:
                    path = f".stage/work/planned/W-00000001/{name}"
                    self.assertEqual(path in done.stderr, name in empty, name)
                for name, (status, _planned) in records.items() if not empty else ():
                    fields = parse_frontmatter(root / ".stage/work/current/W-00000001" / name)
                    gone = status == "rejected" or name == nested[1]
                    self.assertEqual(fields["status"], "rejected" if gone else "active", name)

    def test_milestone_and_epic_are_refused(self) -> None:
        for args in (("--milestone", "M-00000001"), ("--scale", "epic")):
            for backlog in ((), ("--backlog",)):
                with self.subTest(args=args, backlog=backlog):
                    root = self.make()
                    refused = self.register(root, "--serves", NAME, *args, *backlog)
                    self.assertEqual(refused.returncode, 1)
                    self.assertIn(args[0], refused.stderr)
                    self.assertEqual(self.cards(root), [])

    def test_an_action_names_its_long_term_purpose_too(self) -> None:
        root = self.make()
        self.register(root, "--serves", NAME)
        args = ("--scale", "action", "--parent", "W-00000001", "--id", "W-00000002")
        self.assertEqual(self.register(root, *args).returncode, 1)
        self.assertEqual(self.register(root, *args, "--serves", NAME).returncode, 0)
        self.assertEqual(self.audit_errors(root), [])

    def test_maintenance_takes_the_marked_purpose(self) -> None:
        for lifecycle, extra in (("current", ()), ("planned", ("--backlog",))):
            with self.subTest(lifecycle=lifecycle):
                root = self.make()
                done = self.register(root, "--maintenance", "--next-action", "Undo it", *extra)
                self.assertEqual(done.returncode, 0, done.stderr)
                fields = parse_frontmatter(self.card(root, lifecycle))
                self.assertEqual((fields["serves"], fields["maintenance"]), (MAINTENANCE, "true"))
                text = self.card(root, lifecycle).read_text(encoding="utf-8")
                self.assertEqual(headings(text), SHORT_BODY)
                self.assertIn("Undo it", text)

    def test_maintenance_is_refused_without_a_marked_purpose_or_under_another(self) -> None:
        root = self.make(PURPOSES.replace(" (maintenance)", ""))
        refused = self.register(root, "--maintenance")
        self.assertEqual(refused.returncode, 1)
        self.assertIn("(maintenance)", refused.stderr)
        self.assertEqual(self.cards(root), [])
        root = self.make()
        for name in (NAME, "Something else"):
            refused = self.register(root, "--maintenance", "--serves", name)
            self.assertEqual(refused.returncode, 1)
            self.assertEqual(self.cards(root), [])
            self.assertIn(f"- {NAME}\n", refused.stderr)
        again = shlex.split(refused.stderr.split("Run again:", 1)[1])
        self.assertNotIn("--serves", again)
        self.assertEqual(run(Path(again[1]), root, *again[4:]).returncode, 0)

    def test_a_file_that_gives_no_usable_names_makes_no_card(self) -> None:
        broken = {
            "missing": (None, {"purposes": ".stage/purposes.md"}),
            "no heading": ("# Only a title\n\n```\n## In code\n```\n", {}),
            "twice": ("## Same\n\n## Same\n", {}),
            "empty name": ("## A\n\n## (maintenance)\n", {}),
            "blank in quotes": ('## "  "\n', {}),
            "a list to YAML": ("## []\n", {}),
            "in brackets": ("## [Same]\n\n## Same\n", {}),
            "two maintenance": ("## A (maintenance)\n\n## B (maintenance)\n", {}),
            "not a path": (None, {"purposes": ["a"]}),
            "outside the project": (None, {"purposes": "../purposes.md"}),
        }
        for label, (text, settings) in broken.items():
            with self.subTest(label):
                root = self.make(text, **settings)
                refused = self.register(root, "--serves", "Same")
                self.assertEqual(refused.returncode, 1)
                self.assertIn("purposes", refused.stderr)
                self.assertEqual(self.cards(root), [])
                self.assertIn("PURPOSE001", run(AUDIT, root).stdout)

    # The rest of a card's life

    def test_starting_a_planned_card_keeps_its_shape_and_purpose(self) -> None:
        root = self.make()
        done = self.register(root, "--backlog", "--serves", NAME, "--next-action", "Measure it")
        self.assertEqual(done.returncode, 0, done.stderr)
        started = run(START, root, "W-00000001", "--scope", "src")
        self.assertEqual(started.returncode, 0, started.stderr)
        self.assertEqual(headings(self.card(root).read_text(encoding="utf-8")), SHORT_BODY)
        self.assertEqual(parse_frontmatter(self.card(root))["serves"], NAME)
        self.assertEqual(self.audit_errors(root), [])

    def close(self, root: Path, *extra: str) -> subprocess.CompletedProcess:
        subprocess.run(["git", "init", "-q"], cwd=root, check=True, **BOUNDS)
        subprocess.run(["git", "add", "-A"], cwd=root, check=True, **BOUNDS)
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"],
            cwd=root, check=True, **BOUNDS,
        )
        check = python_command("print(1)")
        return run(CLOSE, root, "W-00000001", "--check", check, *extra)

    def finish(self, root: Path, **fields: str) -> None:
        path = self.card(root)
        text = path.read_text(encoding="utf-8")
        for key, value in {"retrospective": "completed", "retrospective_ref": "R-00000001",
                           "promotion": "not_applicable", **fields}.items():
            old = next(line for line in text.splitlines() if line.startswith(f"{key}:"))
            text = text.replace(old, f"{key}: {value}", 1)
        path.write_text(text, encoding="utf-8")
        (root / ".stage/work/retrospectives/R-00000001.md").write_text(
            "---\nid: R-00000001\nwork_item: W-00000001\n---\n\n# R-00000001 Shorten the page\n",
            encoding="utf-8",
        )

    def reviewer(self, root: Path, verdict: str) -> dict[str, object]:
        script = root / "reviewer.py"
        script.write_text(
            "import json, os\n"
            "from pathlib import Path\n"
            "Path(os.environ['STAGE_REVIEW_VERDICT_FILE']).write_text(json.dumps({'criteria': [\n"
            f"    {{'criterion': 'c', 'verdict': {verdict!r}, 'method': 'ran', 'reason': 'r'}}],\n"
            f"    'approved': {verdict == 'PASS'}}}), encoding='utf-8')\n",
            encoding="utf-8",
        )
        command = subprocess.list2cmdline([sys.executable, str(script)])
        return {"strengths": {"standard": command}, "stages": {"implementation": "standard"}}

    def test_a_short_card_closes_and_archives_with_a_review(self) -> None:
        root = self.make()
        self.register(root, "--serves", NAME, "--review")
        self.finish(root)
        for verdict, code in (("FAIL", 1), ("PASS", 0)):
            settings = json.loads((root / ".stage/settings.json").read_text(encoding="utf-8"))
            settings["review"] = self.reviewer(root, verdict)
            (root / ".stage/settings.json").write_text(json.dumps(settings), encoding="utf-8")
            closed = self.close(root)
            self.assertEqual(closed.returncode, code, closed.stdout + closed.stderr)
            text = self.card(root).read_text(encoding="utf-8")
            self.assertEqual(headings(text), [*SHORT_BODY, "## Verification"])
        self.assertEqual(parse_frontmatter(self.card(root))["status"], "completed")
        self.assertIn("rejected", text.split("## Verification")[1].lower())
        archived = run(ARCHIVE, root, "W-00000001")
        self.assertEqual(archived.returncode, 0, archived.stdout + archived.stderr)
        self.assertEqual(self.audit_errors(root), [])

    def test_an_executor_report_opens_the_progress_section(self) -> None:
        root = self.make()
        self.register(root, "--serves", NAME)
        self.finish(root)
        log = root / ".stage/.runtime/driver/logs/W-00000001.md"
        log.parent.mkdir(parents=True)
        log.write_text(
            "### Executor report\n\nStatus: completed\nWhat changed: the page\n"
            "Why: asked\nChanged paths (JSON): []\nDecisions made: None\nWork not done: None\n",
            encoding="utf-8",
        )
        closed = self.close(root)
        self.assertEqual(closed.returncode, 0, closed.stdout + closed.stderr)
        text = self.card(root).read_text(encoding="utf-8")
        self.assertIn("## Verification", headings(text))
        self.assertIn("What changed: the page", text.split("## Progress\n", 1)[1])

    def test_a_hand_written_heading_still_gets_the_evidence(self) -> None:
        for ending in ("## Verification  \n\nHand-written.\n", "## Verification"):
            with self.subTest(ending=ending):
                root = self.make()
                self.register(root, "--serves", NAME)
                self.finish(root)
                path = self.card(root)
                path.write_text(path.read_text(encoding="utf-8") + "\n" + ending, encoding="utf-8")
                closed = self.close(root)
                self.assertEqual(closed.returncode, 0, closed.stdout + closed.stderr)
                text = path.read_text(encoding="utf-8")
                self.assertEqual(text.count("## Verification"), 1)
                self.assertIn("Load at close", text.split("## Verification")[1])

    def test_a_same_model_review_line_opens_the_verification_section(self) -> None:
        root = self.make()
        self.register(root, "--serves", NAME)
        stage_root = root / ".stage"
        path = self.card(root)
        self.assertTrue(close_pm_card.record_same_model_review(stage_root, path, "2026-01-01"))
        text = path.read_text(encoding="utf-8")
        self.assertEqual(headings(text), [*SHORT_BODY, "## Verification"])
        self.assertIn("Close review 2026-01-01", text)
        self.assertFalse(close_pm_card.record_same_model_review(stage_root, path, "2026-01-01"))

    def test_what_the_card_says_stays_one_line(self) -> None:
        root = self.make()
        done = self.register(root, "--serves", NAME, "--next-action", "Do it\n\nthen stop")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("\nDo it then stop\n", self.card(root).read_text(encoding="utf-8"))
        for flag in ("--next-action", "--purpose", "--success-criterion"):
            with self.subTest(flag=flag):
                root = self.make()
                self.register(root, "--serves", NAME, flag, "Do it\n## Progress\nend")
                self.assertEqual(headings(self.card(root).read_text(encoding="utf-8")), SHORT_BODY)
        for flag in ("--next-action", "--purpose"):
            with self.subTest(flag=flag, value="a heading"):
                root = self.make()
                refused = self.register(root, "--serves", NAME, flag, "## Progress")
                self.assertEqual(refused.returncode, 1)
                self.assertEqual(self.cards(root), [])

    # What a session reads

    def test_an_action_shows_its_own_long_term_purpose(self) -> None:
        root = self.make()
        self.register(root, "--serves", NAME)
        args = ("--scale", "action", "--parent", "W-00000001", "--id", "W-00000002")
        self.assertEqual(self.register(root, *args, "--maintenance").returncode, 0)
        text = card_context(root, "s", ["src/a.py"])
        self.assertIn(f"Long-term purpose {MAINTENANCE}: What worked yesterday", text)
        self.assertNotIn(NAME, text)

    def brief(self, root: Path, role: str, *args: str) -> str:
        done = run(BRIEF, root, "--po-session", "s", "--role", role, *args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_a_session_without_hooks_reads_the_long_term_purpose_in_its_brief(self) -> None:
        root = self.make()
        self.register(root, "--serves", NAME)
        line = f"Long-term purpose {NAME}: A reader opens the page"
        for role, args in (
            ("pm", ()),
            ("verify", ("--criterion", "The answer is the first line")),
            ("research", ("--topic", "t")),
        ):
            with self.subTest(role=role):
                text = self.brief(root, role, "W-00000001", *args)
                self.assertIn(line, text)
                self.assertNotIn("ilestone", text)
        plan = self.brief(root, "plan", "--topic", "t")
        self.assertIn("- `.stage/purposes.md`, the long-term purposes of this project", plan)
        self.assertIn("the one name in `.stage/purposes.md` that it serves", plan)
        self.assertNotIn("ilestone", plan)

    def test_without_the_setting_a_brief_names_milestones_and_no_long_term_purpose(self) -> None:
        root = self.make(None)
        self.register(root)
        text = self.brief(root, "pm", "W-00000001")
        self.assertIn("milestone's `## Completion criteria`", text)
        self.assertNotIn("ong-term purpose", text + self.brief(root, "plan", "--topic", "t"))

    def test_card_guidance_gives_the_long_term_purpose(self) -> None:
        root = self.make()
        self.register(root, "--serves", NAME)
        text = card_context(root, "s", ["src/a.py"])
        self.assertIn(
            f"Long-term purpose {NAME}: A reader opens the page and sees the answer first. "
            "It works on a slow connection too.",
            text,
        )
        self.assertNotIn("More background", text)
        self.assertIn("Story W-00000001: Show the answer first", text)

    def test_a_session_reads_no_milestones(self) -> None:
        for purposes, shown in ((PURPOSES, False), (None, True)):
            with self.subTest(shown=shown):
                root = self.make(purposes)
                start = stage_context.session_context(root)
                index = stage_context.session_index(root)
                self.assertEqual("milestones" in start, shown)
                self.assertEqual("Active milestones" in index, shown)

    # Cards from before, and projects without the setting

    def test_cards_from_before_the_setting_still_work(self) -> None:
        root = self.make(None)
        self.assertEqual(self.register(root, "--backlog").returncode, 0)
        settings = {"schema_version": 5, "purposes": ".stage/purposes.md"}
        (root / ".stage/settings.json").write_text(json.dumps(settings), encoding="utf-8")
        (root / ".stage/purposes.md").write_text(PURPOSES, encoding="utf-8")
        before = headings(self.card(root, "planned").read_text(encoding="utf-8"))
        self.assertEqual(self.audit_errors(root), [])
        started = run(START, root, "W-00000001", "--scope", "src")
        self.assertEqual(started.returncode, 0, started.stderr)
        self.assertEqual(headings(self.card(root).read_text(encoding="utf-8")), before)
        self.assertEqual(self.audit_errors(root), [])
        self.assertIn("Story W-00000001", card_context(root, "s", ["src/a.py"]))
        self.finish(root)
        closed = self.close(root)
        self.assertEqual(closed.returncode, 0, closed.stdout + closed.stderr)

    def test_without_the_setting_a_card_is_the_template_filled_in(self) -> None:
        templates = STAGE / "templates/v4/project-stage/work"
        for value in (None, "", "absent"):
            for lifecycle, extra in (("current", ()), ("planned", ("--backlog",))):
                with self.subTest(value=value, lifecycle=lifecycle):
                    root = self.make(None, **({} if value == "absent" else {"purposes": value}))
                    self.assertIsNone(load_purposes(root / ".stage"))
                    done = self.register(root, *extra)
                    self.assertEqual(done.returncode, 0, done.stderr)
                    card = self.card(root, lifecycle)
                    template = templates / lifecycle / "_story.md"
                    self.assertEqual(
                        headings(card.read_text(encoding="utf-8"))[1:],
                        headings(template.read_text(encoding="utf-8"))[1:],
                    )
                    self.assertNotIn("serves", parse_frontmatter(card))
                    self.assertIn("milestone", parse_frontmatter(card))

    def test_without_the_setting_the_new_arguments_are_refused(self) -> None:
        for args in (("--serves", NAME), ("--next-action", "Go")):
            with self.subTest(args=args):
                root = self.make(None)
                refused = self.register(root, *args)
                self.assertEqual(refused.returncode, 2)
                self.assertIn("purposes", refused.stderr)
                self.assertEqual(self.cards(root), [])

    def test_without_the_setting_a_card_with_no_verification_section_does_not_close(self) -> None:
        for serves in ("", f"serves: {NAME}\n"):  # the second from when the setting was on
            with self.subTest(serves=serves):
                root = self.make(None)
                self.register(root)
                self.finish(root)
                path = self.card(root)
                text = path.read_text(encoding="utf-8").replace("## Verification\n", "")
                path.write_text(text.replace("venue:", f"{serves}venue:", 1), encoding="utf-8")
                closed = self.close(root)
                self.assertEqual(closed.returncode, 1)
                self.assertIn("no '## Verification' section", closed.stderr)


if __name__ == "__main__":
    unittest.main()
