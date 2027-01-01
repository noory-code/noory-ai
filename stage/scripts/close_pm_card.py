#!/usr/bin/env python3
"""Run the steps of closing a PM session's card that need no judgement (DE-00000113).

The PO session closes a card it handed to a cloud PM session
(`operations/cloud-execution.md`, "Close a PM session's card"). Two calls cover the steps that
need no judgement; the PO session writes the retrospective and the card's records between them.

    close_pm_card.py --project-root . prepare W-00000001 --pm-branch <branch> \
        --reported <sha> --subject "<type>(<scope>): <the card's whole change> (W-00000001)"

fetches the PM session's branch, stops unless its head is the reported commit, squashes it as
one commit whose body is the PM session's last commit body (its executor report), re-runs the
card's stored checks, imports the report, reserves the retrospective, and runs the audit so a
failure shows before the close review.

    close_pm_card.py --project-root . finish W-00000001 --promotion <final-choice> \
        [--trailer "Key: value"]... [--base main]

refuses a card that lacks a `## Sessions` cost tail, a verify session's `- Observed` line, or the
`Follow-up candidates:` line (DE-00000116), then closes the card with its review
(`close_work.py --archive`, reading the squash commit's paths),
commits the close, merges `origin/<base>`, writes the pending-decision index again when the
merge left it stale (DE-00000122), and pushes the current branch. When the review
command needs the Codex companion and none is installed, a card whose `environment` is `cloud`
is reviewed by `claude_review_companion.py` and the card says so; any other card stops.

A second squash after a rejected close review and an epic's per-story close are not handled:
`prepare` stops when the branch already holds the card's squash commit.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
STAGE_PLUGIN = SCRIPTS.parent
sys.path.insert(0, str(STAGE_PLUGIN / "hooks"))
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(STAGE_PLUGIN / "skills" / "stage-retrospective"))
import close_work  # noqa: E402
import codex_companion  # noqa: E402
import refresh_decision_index  # noqa: E402
from lifecycle_paths import v4_lifecycle_paths  # noqa: E402
from stage_paths import (  # noqa: E402
    load_review_config,
    resolve_independent_review_command,
    resolve_review_command,
)
from stage_programs import program  # noqa: E402
from stage_purposes import sections_on_demand, with_section  # noqa: E402
from stage_record_paths import record_path  # noqa: E402
from stage_work import GATE_FIELD_DEFAULTS, item_from_fields, parse_frontmatter  # noqa: E402

REPORT_MARKER = "### Executor report"
CLAUDE_COMPANION = SCRIPTS / "claude_review_companion.py"
CLAUDE_COMPANION_RELATIVE = "stage/scripts/claude_review_companion.py"
REIMPORT_SECTION = (
    '`operations/cloud-execution.md`, "Import again after a rejected close review"'
)
PUSH_RETRIES = 4
CHECK_TIMEOUT = 900


class Stop(Exception):
    """A step refused: the message says why and what the PO session does next."""


def git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [program("git"), *args],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise Stop(f"`git {' '.join(args)}` failed: {detail}")
    return result


def run_stage_script(
    root: Path, script: Path, *args: str, env: dict[str, str] | None = None
) -> int:
    """Run a Stage script with this interpreter; its output goes to this process's output."""

    return subprocess.run([sys.executable, str(script), *args], cwd=root, env=env).returncode


def card_path(root: Path, item: str) -> Path:
    path = record_path(root / ".stage" / v4_lifecycle_paths().current_cards, item)
    if not path.is_file():
        raise Stop(f"{item}: no current card at {path}")
    return path


def read_card(root: Path, item: str):  # noqa: ANN201 - stage_work.WorkItem
    path = card_path(root, item)
    fields = parse_frontmatter(path)
    work_item = item_from_fields(
        path,
        fields,
        GATE_FIELD_DEFAULTS,
        items_root=root / ".stage" / v4_lifecycle_paths().current_cards,
    )
    return path, fields, work_item


def require_clean(root: Path) -> None:
    dirty = git(root, "status", "--porcelain").stdout.strip()
    if dirty:
        raise Stop(f"uncommitted changes; commit or discard them first:\n{dirty}")


def squash_commits(root: Path, item: str) -> list[str]:
    """Commits on HEAD whose subject ends with `(<item>)` and whose body carries a report."""

    log = git(root, "log", "--format=%H%x1f%s%x1f%b%x1e", "HEAD").stdout
    found = []
    for entry in log.split("\x1e"):
        parts = entry.strip("\n").split("\x1f")
        if len(parts) != 3:
            continue
        if parts[1].rstrip().endswith(f"({item})") and REPORT_MARKER in parts[2]:
            found.append(parts[0])
    return found


def fetch_reported(root: Path, branch: str, reported: str) -> str:
    git(root, "fetch", "origin", branch)
    head = git(root, "rev-parse", "FETCH_HEAD").stdout.strip()
    wanted = git(root, "rev-parse", "--verify", "--quiet", f"{reported}^{{commit}}", check=False)
    if wanted.returncode != 0 or wanted.stdout.strip() != head:
        raise Stop(
            f"origin/{branch} is at {head}, not the reported commit {reported}: the PM session "
            "pushed after its report. Ask it which commit to review, then run prepare again "
            "with that commit."
        )
    return head


def squash(root: Path, head: str, subject: str) -> str:
    body = git(root, "log", "-1", "--format=%b", head).stdout.strip()
    if REPORT_MARKER not in body:
        raise Stop(f"the PM session's commit {head} carries no `{REPORT_MARKER}` in its body")
    merged = git(root, "merge", "--squash", head, check=False)
    if merged.returncode != 0:
        git(root, "reset", "--merge", check=False)
        raise Stop(f"`git merge --squash {head}` did not apply cleanly; nothing was committed:\n"
                   f"{merged.stdout.strip()}\n{merged.stderr.strip()}")
    if not git(root, "diff", "--cached", "--name-only").stdout.strip():
        raise Stop(f"{head} changes nothing on this branch; nothing to squash")
    with tempfile.TemporaryDirectory() as folder:
        message = Path(folder) / "message.txt"
        message.write_text(f"{subject}\n\n{body}\n", encoding="utf-8")
        git(root, "commit", "-q", "-F", str(message))
    return git(root, "rev-parse", "HEAD").stdout.strip()


def run_checks(root: Path, commands: tuple[str, ...]) -> None:
    for command in commands:
        print(f"check: {command}", flush=True)
        try:
            result = subprocess.run(command, shell=True, cwd=root, timeout=CHECK_TIMEOUT)
        except subprocess.TimeoutExpired:
            raise Stop(f"check timed out after {CHECK_TIMEOUT}s: {command}") from None
        if result.returncode != 0:
            raise Stop(f"check failed (exit {result.returncode}): {command}")


def prepare(root: Path, item: str, pm_branch: str, reported: str, subject: str) -> int:
    if not subject.rstrip().endswith(f"({item})"):
        raise Stop(f"--subject must end with `({item})`, so finish can find the squash commit")
    path, fields, work_item = read_card(root, item)
    if work_item.status not in close_work.OPEN_TO_CLOSE:
        raise Stop(f"{item}: status `{work_item.status}` is not active/review")
    require_clean(root)
    existing = squash_commits(root, item)
    if existing:
        raise Stop(f"this branch already holds {item}'s squash commit {existing[0][:12]}; a second "
                   f"import after a rejected close review follows {REIMPORT_SECTION}")
    head = fetch_reported(root, pm_branch, reported)
    squashed = squash(root, head, subject)
    print(f"squashed {head[:12]} as {squashed[:12]}", flush=True)
    run_checks(root, work_item.acceptance)
    if run_stage_script(root, SCRIPTS / "import_executor_report.py", "--project-root", ".",
                        item, "--commit", squashed) != 0:
        raise Stop(f"{item}: the executor report did not import; see the output above")
    retro = str(fields.get("retrospective_ref") or "").strip()
    if not retro:
        allocated = subprocess.run(
            [sys.executable, str(Path(close_work.__file__)), "--project-root", ".", item,
             "--allocate-retrospective"],
            cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if allocated.returncode != 0:
            raise Stop(f"{item}: cannot reserve a retrospective: {allocated.stderr.strip()}")
        retro = allocated.stdout.strip()
        print(f"reserved retrospective {retro}", flush=True)
    audit = run_stage_script(root, SCRIPTS / "audit_stage.py", "--project-root", ".")
    print(
        "\nprepare done. Before finish, write and commit:\n"
        f"- the retrospective {retro}, and `retrospective: completed`, "
        f"`retrospective_ref: {retro}` on {path.relative_to(root).as_posix()}\n"
        "- the PM session's `## Sessions` line with its cost tail, the report's `## Progress` "
        "lines, and `Follow-up candidates: registered <n>, discarded <m>`\n"
        f"Then: close_pm_card.py --project-root . finish {item} --promotion <final-choice>"
    )
    if audit != 0:
        print(f"\nthe audit failed (exit {audit}); fix what it names before finish, or the close "
              "fails at its stored audit check", file=sys.stderr)
        return 1
    return 0


def card_section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}[ \t]*$(.*?)(?=^## |\Z)", text,
                      re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def records_before_close_errors(text: str) -> list[str]:
    """The card lines the PO session writes before the close (DE-00000116, D1).

    Each refusal names the decision the line comes from; `operations/cloud-execution.md`,
    "Close a PM session's card", owns the lines.
    """

    errors: list[str] = []
    verification = card_section(text, "Verification")
    for line in card_section(text, "Sessions").splitlines():
        parts = [part.strip() for part in line.lstrip("- ").split(" — ")]
        if not line.startswith("- ") or len(parts) < 2 or parts[1] == "po":
            continue
        session = parts[0]
        if not any(part.startswith("cost ") for part in parts[2:]):
            errors.append(f"`## Sessions` line of {session} ({parts[1]}) has no cost tail: append "
                          "`— cost <usd> USD at close <date>` or `— cost not available: <reason>` "
                          "from `get_session` (DE-00000112)")
        if parts[1] == "verify" and not re.search(
                rf"^- Observed .* by (verify|verification) session {re.escape(session)}\b",
                verification, re.MULTILINE):
            errors.append(f"`## Verification` has no `- Observed ... by verify session {session}` "
                          "line; write it from that session's observation (DE-00000101)")
    if not re.search(r"^- Follow-up candidates: registered \d+, discarded \d+",
                     card_section(text, "Progress"), re.MULTILINE):
        errors.append("`## Progress` has no `- Follow-up candidates: registered <n>, discarded <m>` "
                      "line, also when both are 0 (DE-00000102)")
    return errors


def review_command_for(root: Path, fields: dict, work_item) -> str | None:  # noqa: ANN001
    """The review command close_work.py will run for this card, or None when it runs none."""

    config = load_review_config(root / ".stage")
    if work_item.autonomous:
        command, _ = resolve_independent_review_command(config, work_item.venue)
        return command
    if str(fields.get("review") or "not_required") == "pending":
        command, _ = resolve_review_command(config, "implementation")
        return command
    return None


def reviewer_choice(command: str | None, environ: dict[str, str], home: Path,
                    environment: str) -> str:
    """`as_configured`, `claude` (same-model stand-in), or `stop` (DE-00000113, D3).

    The stand-in replaces a missing Codex companion only on a card whose `environment` is
    `cloud`: elsewhere a missing companion is a broken install, not a venue without Codex.
    """

    if not command or "codex_companion.py" not in command:
        return "as_configured"
    if environ.get(codex_companion.OVERRIDE_ENV, "").strip():
        return "as_configured"
    script = codex_companion.resolve_companion(environ, home)
    if script is not None and script.is_file():
        return "as_configured"
    return "claude" if environment == "cloud" else "stop"


def same_model_line(day: str) -> str:
    return (f"- Close review {day}: a same-model review through `{CLAUDE_COMPANION_RELATIVE}`, "
            "not a cross-venue one; this cloud environment has no Codex companion")


def record_same_model_review(stage_root: Path, path: Path, day: str) -> bool:
    text = path.read_text(encoding="utf-8")
    line = same_model_line(day)
    if line in text:
        return False
    if sections_on_demand(stage_root, parse_frontmatter(path)):
        text = with_section(text, "Verification")
    updated = close_work.append_to_section(text, "Verification", line)
    if updated == text:
        raise Stop(f"{path.name} has no `## Verification` section to record the review in")
    path.write_text(updated, encoding="utf-8")
    return True


def commit(root: Path, subject: str, trailers: list[str], *paths: str) -> None:
    args = ["commit", "-q", "-m", subject]
    for trailer in trailers:
        args += ["--trailer", trailer]
    git(root, *args, "--", *paths)


def push(root: Path) -> None:
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    for attempt in range(PUSH_RETRIES + 1):
        result = git(root, "push", "-u", "origin", branch, check=False)
        if result.returncode == 0:
            print(f"pushed {branch}", flush=True)
            return
        if attempt == PUSH_RETRIES:
            raise Stop(f"push of {branch} failed: {result.stderr.strip()}")
        time.sleep(2 ** (attempt + 1))


def refresh_pending_index(root: Path, base: str, trailers: list[str]) -> None:
    """Write the pending-decision index again after the merge of `origin/<base>`, and commit it.

    The index merges with `merge=union`, so a merge that brought in another branch's decision
    leaves both sides' rows, a changed row twice (DE-00000122).
    """
    index = Path(".stage") / refresh_decision_index.INDEX_RELATIVE
    if not (root / index).is_file():
        return
    try:
        changed = refresh_decision_index.refresh_index(root)
    except (OSError, refresh_decision_index.IndexFormatError) as error:
        raise Stop(f"origin/{base} is merged, but the pending-decision index cannot be written "
                   f"again: {error}. Fix {index.as_posix()}, run `python3 "
                   "stage/scripts/refresh_decision_index.py --project-root .`, commit, then "
                   "push") from error
    if changed:
        commit(root, f"docs(stage): refresh the pending-decision index after merging {base}",
               trailers, index.as_posix())
        print(f"refreshed {index.as_posix()} after the merge and committed it", flush=True)


def finish(root: Path, item: str, promotion: str, trailers: list[str], base: str,
           environ: dict[str, str], home: Path) -> int:
    path, fields, work_item = read_card(root, item)
    require_clean(root)
    found = squash_commits(root, item)
    if not found:
        raise Stop(f"no commit here ends with `({item})` and carries a report; run prepare")
    if len(found) > 1:
        raise Stop(f"{len(found)} squash commits of {item} on this branch; {REIMPORT_SECTION}")
    missing = records_before_close_errors(path.read_text(encoding="utf-8"))
    if missing:
        raise Stop(f"{item}: write and commit these card lines before finish (DE-00000116):\n- "
                   + "\n- ".join(missing))
    env = dict(environ)
    choice = reviewer_choice(review_command_for(root, fields, work_item), environ, home,
                             str(fields.get("environment") or ""))
    if choice == "stop":
        raise Stop(f"{item}: the review command needs the Codex companion and none is installed; "
                   f"the card's environment is `{fields.get('environment') or 'unset'}`, not "
                   "`cloud`, so it is not replaced by a same-model review. Install Codex or fix "
                   f"its install, or set {codex_companion.OVERRIDE_ENV} yourself.")
    added = False
    if choice == "claude":
        env[codex_companion.OVERRIDE_ENV] = str(CLAUDE_COMPANION)
        added = record_same_model_review(root / ".stage", path, date.today().isoformat())
        print(f"no Codex companion in this cloud environment: the close review runs through "
              f"{CLAUDE_COMPANION_RELATIVE} (a same-model review); the card says so", flush=True)
    card = path.relative_to(root).as_posix()
    closed = run_stage_script(
        root, Path(close_work.__file__), "--project-root", ".", item, "--promotion", promotion,
        "--archive", "--review-commit", found[0], env=env,
    )
    if closed != 0:
        rejected = "rejected" in git(root, "diff", "HEAD", "--", card).stdout
        if rejected:
            commit(root, f"docs(stage): record {item}'s rejected close review", trailers, card)
            print(f"\ncommitted {item}'s rejected review line; send the failed criteria to the PM "
                  f"session and import again by {REIMPORT_SECTION}", file=sys.stderr)
        elif added:
            git(root, "checkout", "HEAD", "--", card)
        return 1
    git(root, "add", "-A", "--", ".stage")
    commit(root, f"docs(stage): close and archive {item}", trailers, ".stage")
    require_clean(root)
    git(root, "fetch", "origin", base)
    merged = git(root, "merge", "--no-edit", f"origin/{base}", check=False)
    if merged.returncode != 0:
        raise Stop(f"`git merge origin/{base}` stopped on a conflict; resolve it and commit the "
                   "merge (`operations/cloud-execution.md`, \"Merge a pull request\"), then push:\n"
                   f"{merged.stdout.strip()}")
    refresh_pending_index(root, base, trailers)
    push(root)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project-root", default=".")
    commands = parser.add_subparsers(dest="command", required=True)
    first = commands.add_parser("prepare", help="Squash, check, import, reserve, audit.")
    first.add_argument("item")
    first.add_argument("--pm-branch", required=True)
    first.add_argument("--reported", required=True, help="The commit the PM session reported.")
    first.add_argument("--subject", required=True, help="Squash commit subject, ending `(<W-id>)`.")
    second = commands.add_parser("finish", help="Close with review, commit, merge base, push.")
    second.add_argument("item")
    second.add_argument("--promotion", required=True)
    second.add_argument("--trailer", action="append", default=[], help="Commit trailer.")
    second.add_argument("--base", default="main", help="Base branch merged before the push.")
    args = parser.parse_args(argv)
    root = Path(args.project_root).expanduser().resolve()
    try:
        if args.command == "prepare":
            return prepare(root, args.item, args.pm_branch, args.reported, args.subject)
        return finish(root, args.item, args.promotion, args.trailer, args.base,
                      dict(os.environ), Path.home())
    except Stop as stop:
        print(f"close_pm_card: {stop}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
