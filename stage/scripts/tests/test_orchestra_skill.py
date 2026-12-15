"""The stage-orchestra skill gives the PO role and owns the cloud session procedure.

DE-00000103 names the layers: the PO session, the plan, PM, verify, and research sessions under
it, and the specialist sub-agents under a PM session. stage-handoff points to this skill.
"""

from __future__ import annotations

import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2] / "skills"


def read(skill: str) -> str:
    skill_dir = SKILLS / skill
    parts = [(skill_dir / "SKILL.md").read_text(encoding="utf-8")]
    for path in sorted(skill_dir.glob("*.md")):
        if path.name != "SKILL.md":
            parts.append(path.read_text(encoding="utf-8"))
    return "\n".join(parts)


class OrchestraSkillTest(unittest.TestCase):
    def test_the_skill_names_itself_and_both_generated_briefs(self) -> None:
        text = read("stage-orchestra")

        self.assertTrue(text.startswith("---\nname: stage-orchestra\ndescription: "))
        self.assertIn("subsession_brief.py --project-root . [<W-id>]", text)
        self.assertIn("--role verify", text)
        self.assertIn("## Take over from the records", text)
        self.assertIn("`list_sessions`", text)
        self.assertIn("scripts/started_cards.py --project-root .", text)
        self.assertIn("waiting_sessions:", text)
        self.assertIn("`limit: 100`", text)
        self.assertIn("`<project-tag>`", text)
        self.assertNotIn("<repository>", text)
        self.assertIn("SESSION_STATUS_ARCHIVED", text)
        self.assertIn("## One PO session at a time", text)
        self.assertIn("Follow-up candidate: <text> — evidence: ", text)
        self.assertIn("Waiting on user: <question>", text)

    def test_the_skill_covers_what_the_first_conducting_run_filled_by_hand(self) -> None:
        text = read("stage-orchestra")
        cloud = (SKILLS.parent / "operations" / "cloud-execution.md").read_text(encoding="utf-8")

        self.assertIn("## Open observations", text)
        self.assertIn("## Sessions that committed card records", text)
        self.assertIn("No PM session has to be open for this rule.", text)
        self.assertIn("`parent_session_id`", text)
        self.assertIn("in this session's own conversation", text)
        self.assertIn("`not reserved on the remote`", text)
        self.assertIn("Order: <before or after which card>", text)
        self.assertIn("pushes nothing more until you", text)
        self.assertIn("it pushes no commit until the PO session answers", cloud)
        self.assertIn("`retrospective: completed` and `retrospective_ref: <R-id>`", cloud)
        self.assertIn("`<type>(<scope>): <the card's whole change> (<W-id>)`", cloud)
        self.assertNotIn("git commit -C FETCH_HEAD", cloud)
        self.assertIn("runs and is recorded once", cloud)

    def test_a_follow_up_candidate_needs_evidence_to_become_a_card(self) -> None:
        """DE-00000102: the brief, the skill, and both gates state the same two conditions."""
        operations = SKILLS.parent / "operations"
        before = (operations / "before.md").read_text(encoding="utf-8")
        after = (operations / "after.md").read_text(encoding="utf-8")
        cloud = (operations / "cloud-execution.md").read_text(encoding="utf-8")
        skill = read("stage-orchestra")
        brief = (SKILLS.parent / "scripts" / "subsession_brief.py").read_text(encoding="utf-8")

        for name, text in (("before", before), ("after", after), ("skill", skill), ("brief", brief)):
            flat = " ".join(text.replace('"', " ").split())
            with self.subTest(document=name):
                self.assertIn("broken now", flat)
                self.assertIn("reproduces", flat)
                self.assertRegex(flat, r"open milestone's `?(## )?[Cc]ompletion criteria")
        for name, text in (("after", after), ("skill", skill), ("cloud", cloud)):
            with self.subTest(document=name):
                self.assertIn('`operations/before.md`, "Follow-up candidates"', " ".join(text.split()))
                self.assertIn("Follow-up candidates: registered <n>, discarded <m>", text)
        self.assertIn("## Follow-up candidates", before)
        self.assertIn("discard it and record it nowhere", before)
        self.assertIn("Follow-up candidates: registered <n>, discarded <m>", before)
        self.assertIn("do not write the candidate anywhere", skill)
        self.assertIn("Follow-up candidates discarded: <n>", skill)
        self.assertNotIn("follow-up candidates that are not cards yet live there", skill)
        self.assertNotIn("Route follow-up plans", after)

    def test_a_verify_session_is_not_the_gate_on_closing(self) -> None:
        text = read("stage-orchestra")
        cloud = (SKILLS.parent / "operations" / "cloud-execution.md").read_text(encoding="utf-8")
        review = (SKILLS.parent / "operations" / "review.md").read_text(encoding="utf-8")

        self.assertIn("A verify session is not the gate on closing a card (DE-00000101).", text)
        self.assertIn("can be observed only by\n      a whole session doing the thing", text)
        self.assertIn("then: start none; close the card, for an epic too", text)
        self.assertIn("Copy each `--criterion` from\nthe card", text)
        self.assertIn("add to the card's `## Verification`, on your branch", text)
        self.assertNotIn("The verify session's verdict decides whether you close", text)
        self.assertIn("The close review\n   is the only gate", cloud)
        self.assertIn(
            "The verify session and the session on the user's machine do not decide the close",
            review,
        )

    def test_the_skill_has_a_session_print_its_own_brief_for_every_role(self) -> None:
        text = read("stage-orchestra")

        self.assertIn("## Give a session its brief", text)
        self.assertIn("--first-message", text)
        self.assertIn("the session runs it in its own checkout and reads its brief", text)
        self.assertNotIn("send it as the session's first message, unedited", text)
        self.assertNotIn("a first message you write", text)
        for role in ("pm", "verify", "plan", "research"):
            self.assertIn(f"| `{role}` |", text)
        for gone in ("work", "discussion", "planning", "consolidation"):
            self.assertNotIn(f"| `{gone}` |", text)
            self.assertNotIn(f"--role {gone}", text)
        self.assertIn("--po-session <this-session-id>", text)
        self.assertNotIn("--main-session", text)
        # A session's rules live in its brief, not in the skill.
        self.assertNotIn("first_message_must_say", text)

    def test_the_user_talks_with_the_po_session_only(self) -> None:
        """DE-00000103: the talk stays in one session; plan drafts, the PO registers."""
        text = read("stage-orchestra")
        flat = " ".join(text.split())

        self.assertIn("The user talks with one session, the PO session", text)
        self.assertIn("in this session's conversation and nowhere else", flat)
        self.assertIn("- send the user to another session to answer or to talk", text)
        self.assertIn("- a session that exists to talk with the user", text)
        self.assertNotIn("start a discussion session", text)
        # The digest carries the user's words; the plan session drafts; the PO registers.
        self.assertIn("## Start a plan session", text)
        self.assertIn("with the user's words quoted exactly", flat)
        self.assertIn("then send the digest as one message to that session", flat)
        self.assertIn("Register each card draft yourself (`stage-work`)", flat)
        self.assertIn("the plan session registers nothing", flat)
        self.assertIn("register from this session only; no other session of this project registers", flat)
        # Research returns options and never chooses.
        self.assertIn("## Start a research session", text)
        self.assertIn("The user chooses; the research session does not.", flat)

    def test_every_decision_is_made_at_the_po_session(self) -> None:
        text = read("stage-orchestra")
        section = text.split("## Decide here\n", 1)[1].split("\n## ", 1)[0]
        flat = " ".join(section.split())
        brief = (SKILLS.parent / "scripts" / "subsession_brief.py").read_text(encoding="utf-8")

        self.assertIn("Every decision is made at the PO session (DE-00000103).", section)
        self.assertIn("it sends you the options and the one it recommends, and waits", flat)
        self.assertIn("`subsession_brief.py` owns that list", flat)
        self.assertIn("record the decision as made by you on that delegation", flat)
        self.assertIn("ask the user to choose", flat)
        self.assertIn("a session's recommendation is not a decision", flat)
        self.assertIn("- make every decision: the user decides, or you decide on a delegation", text)
        self.assertIn("DECISION_RULE = (", brief)

    def test_sessions_tags_and_sub_agents_follow_the_naming_rule(self) -> None:
        """DE-00000103, "네이밍 룰": titles, tags, and the specialists' names."""
        text = read("stage-orchestra")
        flat = " ".join(text.split())

        for title in (
            'po: "PO <project>"',
            'plan: "Plan <topic>"',
            'pm: "PM <W-id> <short title>"',
            'verify: "Verify <W-id> <short title>"',
            'research: "Research <question>"',
        ):
            self.assertIn(title, text)
        for title in (
            "`PM <W-id> <short title>`", "`Verify <W-id> <short title>`", "`Plan <topic>`",
            "`Research <question>`",
        ):
            self.assertIn(f"| {title} |", text)
        self.assertIn("`<project-tag>`, `stage-role:<role>`, and `stage-po:<this-session-id>`", flat)
        self.assertIn("tag this session `<project-tag>` and `stage-role:po`", flat)
        self.assertIn("title it `PO <project>`", flat)
        self.assertIn("name: one profession noun (`developer`, `designer`, `planner`, `writer`, `tester`)", text)
        self.assertIn('run_description: "<profession> <W-id> <piece>"', text)
        self.assertIn("no number in a name", text)

    def test_a_new_po_finds_sessions_that_carry_the_earlier_tags(self) -> None:
        text = read("stage-orchestra")
        take_over = text.split("## Take over from the records\n", 1)[1].split("\n## ", 1)[0]
        flat = " ".join(take_over.split())

        self.assertIn("a kept row's `stage-po:<id>` tag, or of its earlier `stage-main-session:<id>` tag", flat)
        self.assertIn("tagged `stage-role:po` or, from before DE-00000103, `stage-orchestrator`", flat)
        one_po = text.split("## One PO session at a time\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("on a session of before DE-00000103 `stage-orchestrator`", one_po)

    def test_gathering_rule_candidates_is_a_research_task(self) -> None:
        text = read("stage-orchestra")
        operations = SKILLS.parent / "operations"
        retrospective = (operations / "retrospective.md").read_text(encoding="utf-8")
        promotion = (SKILLS / "stage-retrospective" / "rule-promotion.md").read_text(encoding="utf-8")

        self.assertIn("### The rule-candidates task\n", text)
        self.assertIn("`--role research --task rule-candidates --branch <its own branch>`", text)
        self.assertIn("the only file a research session ever writes", text)
        self.assertIn("`Rule candidates are due`", text)
        for name, document in (
            ("skill", text), ("retrospective", retrospective), ("promotion", promotion),
            ("closing skill", read("stage-retrospective")),
        ):
            with self.subTest(document=name):
                self.assertNotIn("consolidation session", document)
        for document in (retrospective, promotion):
            self.assertIn('("The rule-candidates task")', document)

    def test_the_promotion_threshold_is_the_one_de_104_decided(self) -> None:
        text = read("stage-orchestra")
        closing = " ".join(read("stage-retrospective").split())
        promotion = (SKILLS / "stage-retrospective" / "rule-promotion.md").read_text(encoding="utf-8")
        flat = " ".join(promotion.split())

        self.assertIn(
            "**It was seen once, and a person caught it or it surfaced after merge or release.**", flat
        )
        self.assertIn("What the close reviewer or CI caught does not count", flat)
        self.assertIn("itself states that this is its second occurrence counts as seen twice", flat)
        self.assertIn("if: its retrospective says the close reviewer or CI caught it", promotion)
        self.assertIn("if: its retrospective does not say who caught it", promotion)
        self.assertIn("if_who_caught_it_is_not_stated: a candidate seen once is held", promotion)
        self.assertIn("then: it becomes a rule without the user's verdict", promotion)
        self.assertIn("carries the count of the other candidates", flat)
        self.assertIn("a wrong merge of two different behaviors makes a one-time occurrence", flat)
        self.assertIn("user declined 2026-11-26) — proposed: hold", promotion)
        self.assertNotIn("Something outside the harness had to catch it", promotion)
        self.assertNotIn("it proposes; the PO session shows the proposal", promotion)

        self.assertIn("what the close reviewer or CI caught does not count", closing)
        self.assertNotIn("it only proposes", closing)

        task = text.split("### The rule-candidates task\n", 1)[1].split("\n## ", 1)[0]
        report = " ".join(task.split("on_its_report:\n", 1)[1].split())
        self.assertIn(
            "- if: its `seen` count is 2 or more then: register a card that amends the rule file; "
            "do not ask the user",
            report,
        )
        self.assertIn("- if: its `seen` count is 1 then: put it in the table", report)
        self.assertIn("- one table of the `proposed: promote` lines seen once", report)
        self.assertIn("- one tally line", report)
        self.assertIn("- nothing else from the list", report)
        self.assertIn("write `user declined <date>` inside its parentheses", report)
        self.assertNotIn("the user chooses which become rules", report)

    def test_the_close_procedure_covers_the_paths_made_up_by_hand(self) -> None:
        text = read("stage-orchestra")
        cloud = (SKILLS.parent / "operations" / "cloud-execution.md").read_text(encoding="utf-8")

        for section in (
            "Import again after a rejected close review",
            "Merge a card that waits for the user's machine",
        ):
            self.assertIn(f"### {section}\n", cloud)
            self.assertIn(f'("{section}")', text)
        self.assertIn("do not reset, revert, amend, or rebase it", cloud)
        self.assertIn("`git checkout FETCH_HEAD -- <path>`", cloud)
        self.assertIn("`git diff FETCH_HEAD -- <the card's scope paths", cloud)
        self.assertIn("--commit <first-squash> --commit HEAD", cloud)
        self.assertIn("no close review runs", cloud)
        self.assertIn("`This change was merged without a close review.`", cloud)
        self.assertIn("that close review is the card's\n    first", cloud)
        self.assertIn("a `- Observed` line from each\n   `verify` session", cloud)
        self.assertIn("Run neither `prepare` nor `finish`", cloud)

    def test_the_procedures_state_the_judgment_contract_and_the_stand_in_permission(self) -> None:
        cloud = (SKILLS.parent / "operations" / "cloud-execution.md").read_text(encoding="utf-8")
        review = (SKILLS.parent / "operations" / "review.md").read_text(encoding="utf-8")

        self.assertIn("## How the reviewer judges", review)
        for method in ("| `ran` |", "| `read` |", "| `unable` |"):
            self.assertIn(method, review)
        self.assertIn("(1 PASS ran, 2 FAIL read, ...)", review)
        self.assertIn("lets it run any shell command", cloud)
        self.assertIn("the stand-in denies `git push` and `git commit`", cloud)
        self.assertIn("the reviewer changes something outside the repository", cloud)
        self.assertNotIn("and run `python3 -m unittest`; it may not edit project", cloud)

    def test_a_check_recorded_on_the_card_closes_a_machine_only_criterion(self) -> None:
        text = read("stage-orchestra")
        cloud = (SKILLS.parent / "operations" / "cloud-execution.md").read_text(encoding="utf-8")
        review = (SKILLS.parent / "operations" / "review.md").read_text(encoding="utf-8")
        section = review.split("## A check recorded on the card\n", 1)[1].split("\n## ", 1)[0]

        # The two lines a machine-only criterion is judged from, with every part named.
        self.assertIn(
            "`- Checked <date> on <machine> at <commit>: <criterion> — <held\\|did not hold>; "
            "<the command or action> — <what it showed>`",
            section,
        )
        self.assertIn('`- User verdict <date>: <criterion> — <held\\|did not hold>; "<the user\'s words>"', section)
        # Allowed with method read; without a record it stays a FAIL.
        self.assertIn(
            "  - if: the newest line for the criterion says `held` and has every part\n"
            "    then: method is read and the verdict is PASS\n",
            section,
        )
        self.assertIn(
            "  - if: the card has no line for the criterion\n"
            "    then: method is unable and the verdict is FAIL, as before\n",
            section,
        )
        self.assertIn("never_written_by: the PM session that built the card", section)
        self.assertIn("a statement in the executor report, the work log", section)
        # The procedures that write the lines point at the section that owns their form.
        for document in (cloud, text):
            self.assertIn('(`operations/review.md`, "A check recorded on the card"', document)
        self.assertIn("as one `- Checked` line per criterion", cloud)
        # A device session's line is in a check file until the PO session copies it (W-00000458).
        self.assertIn(
            "  - a `- Checked` line still in a device session's check file "
            "(`.stage/state/checks/<W-id>/`):",
            section,
        )
        self.assertIn("copied unchanged from a device session's check file", section)
        self.assertNotIn("first, and it judges every criterion\n", cloud)

    def test_a_device_session_stops_at_the_pull_request_and_the_po_session_closes(self) -> None:
        text = read("stage-orchestra")
        cloud = (SKILLS.parent / "operations" / "cloud-execution.md").read_text(encoding="utf-8")
        review = (SKILLS.parent / "operations" / "review.md").read_text(encoding="utf-8")
        section = cloud.split("### Merge a card that waits for the user's machine\n", 1)[1]
        section = section.split("\n## ", 1)[0]

        # What the device session does, and where it stops (DE-00000105).
        self.assertIn("when_the_check_runs_on_the_users_machine:\n", section)
        self.assertIn(
            "  device_session: a session on the user's machine that is not the PO session.", section
        )
        self.assertIn("    - runs the check on a tree that holds the card's change\n", section)
        self.assertIn("pushes the branch, and opens a pull\n      request", section)
        self.assertIn(
            "    - stops there (DE-00000105). It does not run `close_work.py` or `archive_work.py`",
            section,
        )
        # The user tells the PO session, and only then the PO session closes.
        self.assertIn("    - tells the PO session that the check is done", section)
        self.assertIn("    - closes the card when the user has said so", section)
        self.assertIn("  - if: a device session recorded the check\n", section)
        # The card's own waiting line carries the rule to the session that gets no brief
        # (DE-00000106).
        self.assertIn("(<which criterion>). <the device-session sentence>` |\n", section)
        self.assertIn(
            "written in the project's\n    document language (`.stage/settings.json`, `language`)",
            section,
        )
        self.assertIn(
            "that runs this check writes its `- Checked` line in a new file under\n"
            "    `.stage/state/checks/<this card's id>/`, it does not edit this card, it opens a "
            "pull\n    request, and it does not close the card.",
            section,
        )
        # The device session writes a file per check and leaves the card alone (W-00000458).
        self.assertIn(
            "    - writes one new file per criterion, `.stage/state/checks/<W-id>/<name>.md`", section
        )
        self.assertIn("The file holds one `- Checked` line and nothing else", section)
        self.assertIn(
            "    - names the file `<criterion number>-<os>-<UTC time as YYYYMMDDTHHMMSSZ>.md`", section
        )
        self.assertIn("    - commits its check files alone on a branch of its own", section)
        self.assertIn("change the card (its frontmatter or any section)", section)
        self.assertNotIn("writes it on the card's `## Verification` as one `- Checked` line", section)
        # The PO session merges a pull request that only adds check files, then copies and deletes.
        self.assertIn(
            "When it only adds files under `.stage/state/checks/<that card's id>/`, merge it", section
        )
        self.assertIn(
            "copy each check file's\n      `- Checked` line onto the card's `## Verification` "
            "unchanged and delete the file",
            section,
        )
        self.assertIn("writes its check in a new file, not on the card", text)
        self.assertIn(
            "``(`operations/cloud-execution.md`, \"Merge a card that waits for the user's "
            "machine\")``",
            section,
        )
        self.assertIn("The\n    whole line stays one line", section)
        # The other documents name the same boundary and point at the section that owns it.
        for document in (review, text):
            self.assertIn("DE-00000105", document)
        self.assertIn("stops there (`operations/cloud-execution.md`", review)
        self.assertIn("closes nothing", text)

    def test_handoff_keeps_no_copy_of_the_sub_session_procedure(self) -> None:
        text = read("stage-handoff")

        self.assertIn("see `stage-orchestra`", text)
        for moved in ("subsession_brief.py", "--reserve-for", "split_when", "start_work.py <W-id>"):
            self.assertNotIn(moved, text)

    def test_the_driver_skill_states_its_boundary_with_the_po_session(self) -> None:
        self.assertIn("PO session (`stage-orchestra`)", read("stage-drive"))

    def test_the_operations_name_the_sessions_as_the_decision_does(self) -> None:
        operations = SKILLS.parent / "operations"
        cloud = (operations / "cloud-execution.md").read_text(encoding="utf-8")
        review = (operations / "review.md").read_text(encoding="utf-8")

        self.assertIn("## Close a PM session's card\n", cloud)
        self.assertIn("its role: `po`, `plan`, `pm`, `verify`, or `research`", cloud)
        self.assertIn("`- Observed <date> by verify session <session-id> ...`", review)
        for name, document in (("cloud", cloud), ("review", review)):
            flat = " ".join(document.split()).lower()
            with self.subTest(document=name):
                for gone in ("main session", "sub-session", "work session", "orchestrator, from"):
                    self.assertNotIn(gone, flat)


if __name__ == "__main__":
    unittest.main()
