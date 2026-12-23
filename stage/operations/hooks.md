# Hooks

This document owns the Stage hook rules.

## Rules

- `SessionStart` injects the Stage context: the standing rules and an index derived from the
  records, within 10,000 characters (`cloud-execution.md`, "Session index"). The standing rules
  carry only what a session needs before its first tool call; they share the limit with the
  index, so a rule that a refusal, a skill, or an operations document states is named, not
  repeated (`hooks/README.md`).
- `PreToolUse` blocks likely rule violations and routes purpose context when a call carries a
  signal.
- `PostToolUse` completes two-phase intent reservations after the tool actually ran (never blocks).
- `Stop` leaves a summary the next session can pick up.
- Hooks assist the Stage core principles; they do not replace artifact promotion itself.

## What the hooks can see

A hook receives a tool call and decides on it. That is the whole surface: a `Write`, an `Edit`, a
shell command line. What a program does once it is running is not part of that surface, so a script
that opens `.stage/official/` and writes to it passes without an intent, and the `PostToolUse` step
that consumes an intent never fires. The same applies to any editor, git operation, or process
outside this session.

This is a boundary, not a defect to route around. Refusing inline interpreter code (below) closes
the case where the code is invisible on the command line; closing the general case would mean the
guard interpreting arbitrary programs, which it does not attempt.

So an intent is a declaration, not a defence. It records which work item authorized a change to
official truth, and the guard enforces it on the writes it can see. An agent that reaches around
the gate has broken the rule the gate exists for — the record is silently wrong afterwards, and
nothing downstream will say so. When a bulk change needs a program, run it and then verify:
`audit_stage.py` re-derives the tree's consistency independently, and leftover intents show up as
`WORK025`.

## Blocked actions

- Deleting `.stage` entirely.
- Modifying `.stage/official/` without a pending intent in `.stage/.runtime/intents/`.
- Modifying governed files when no work item is open in `work/current/`.
- Deleting a governed source file (`rm`/`del`/`erase`/`Remove-Item`/`ri`) when no work item is open.
- OS-specific executable scripts inside `.stage`.
- A shell command that runs inline interpreter code (`python -c`, `node -e`, `bash -c`, or an
  interpreter heredoc) and mentions `.stage`, read-only code included. A named script file and a
  `-m` module invocation stay allowed. `SessionStart` states this rule in the Stage context so a
  session reads it before a call is refused.

## Registration gate scope

The registration gate covers nearly all workspace files by default — code, documents, configuration, and design artifacts alike. `.stage/`, `.git/`, and `.discuss/` are excluded. It asks only whether open work exists; a work item's scope is an advisory signal, not write authorization. An outside-scope target passes and the purpose context names the crossing so the executor reports it. Projects adjust governance in `.stage/settings.json` (`governance.exclude_paths`/`exclude_extensions`); every narrowing is reported by the audit. When `settings.json` exists but is unreadable, writes outside `.stage/` are denied until it is repaired (fail-closed). A shell target that starts with a variable assigned earlier in the same command, or set in the hook's environment, is expanded before the gate judges it, so `S=/tmp/x && cat > "$S/a.md"` is not refused as a workspace write; a variable the hook cannot expand keeps the target as written.

## Commit gate

The commit gate applies the same registration rule to staged files, same-command `git add`
targets, `git commit -a` changes, and commit pathspecs. At least one work item must be open, but an
outside-scope target passes and the purpose context names the crossing. Independently, a target
owned by a completed work item remains blocked until that item's verification, retrospective, and
promotion decision are final.

A commit that concludes a merge passes the commit gate with no open work item, whichever command
creates it (DE-00000107).

```yaml
merge_commit:
  git_merge_continue: not judged by the commit gate
  git_commit:
    passes_when_all:
      - "`MERGE_HEAD` exists in the checkout the hook runs in, read before the command runs"
      - "every git subcommand in the shell command is one of `add`, `commit`, `diff`, `log`, `mv`,
        `rm`, `show`, `status`, or a `git checkout` with `--ours` or `--theirs`"
    otherwise: the commit gate applies as to any other commit
  passing_skips: both commit gate refusals, the missing open work item and the unfinished completed item
  not_checked: a change added while resolving the conflict is committed without an open work item
```

## Hierarchy gate

Writing a work item whose `parent` does not exist, points at itself, or opens a child under a finalized parent (completed/archived/rejected) is denied at write time. The audit re-checks the full hierarchy (unknown parents, cycles, open children under finalized parents) as a safety net.

## Question gate

Before `AskUserQuestion` reaches the user, the hook reminds once per question: derive the answer from the work item's Purpose and `official/canon/principles.md` first; ask only when the decision genuinely belongs to the user. Re-asking after the reminder passes.

At `SessionStart`, the open-question view omits a question whose `## Status` section starts with the
machine state token `answered` (Markdown emphasis is allowed). This exception keeps an answered
record in `state/questions/` when durable records still cite it without presenting it as open.

## Purpose context

A `PreToolUse` result sends live purpose context when active work exists **and the call carries a
signal** — it was denied, or a recognized write or commit call left the leaf scope. An allowed call
that crosses nothing returns empty output. The context never blocks. Only a denied call carries the
hierarchy's purpose first sentences; an allowed crossing carries the leaf scope, the instruction to
report the crossing, and the crossed paths (DE-00000120). The hook selects the
driver-provided item when `STAGE_WORK_ITEM_PATH` names an active card; otherwise it renders every
active leaf and its ancestors.

For an allowed scope crossing, `systemMessage` contains only `Scope boundary crossed: <paths>.` and
is shown to the user. Targets come from the tool input only, never from the hook envelope (such as
`transcript_path`). A relative shell target is read from the folder the shell starts in — the
hook's `cwd` when it names an existing folder, else the workspace root — so a command run from a
folder outside the workspace writes there, for the report and the registration gate alike. The
same targets follow each `cd`: a `cd`, `pushd`, or `mkdir` operand that starts with a variable is
expanded the way a target is (below), and a `cd` joined to the commands around it only by `&&` is
read as taken for the rest of that chain, since a later `&&` command runs only if the `cd` did.
When the chain ends at `;` or a newline, or meets `||`, `|`, or `&`, the folder from before the
`cd` counts again. The `.stage` delete gate keeps every possible folder. A shell target that
starts with a variable is judged under every value the variable may hold where the command uses it,
and is left out only when all of them land outside the workspace:

- In a command that runs once from start to end, that is the last assignment before that point (a
  command of its own, or after `export`), or else the hook's environment. An assignment after `&&`,
  `||`, or `|` may not have run, so the earlier value counts too, except in the rest of its own
  `&&` chain.
- With a loop, a condition, a function, a group, a substitution, or a job in the background, the
  order of the text is not the order things run in, so every value the command assigns anywhere
  counts. A loop variable takes the listed words, and for a pattern in an absolute folder also the
  paths it matches now, since one may be a link to the project.
- A variable that only a branch, a loop, a function, a subshell, or the far side of `&&` sets may be
  empty after it, so `${P}lib/a.py` may be `lib/a.py`. `${P:=lib}` sets it. Right behind `then`,
  `do`, or `{` it is taken so inside that block too. A `cd` to an empty value leaves the shell
  where it was.
- A part of the path that the hook cannot read, such as `*`, `{a,b}`, or a second variable, may
  stand for any name, over several folders where it can hold a slash: `../*/a.md` counts as a
  project path, and `/tmp/x/*` does not.
- A command with a comment is read twice, with the comment's words and without them, and the
  targets of both readings count. The `.stage` delete gate judges both readings too.
- `NAME=value command` sets the variable for that command's environment alone and does not count.
- A value the hook cannot read keeps the target in the report as written, from whatever folder the
  command writes: one that names a variable or a substitution, an array, `NAME+=`, and
  `NAME[i]=`. So does a name that nothing defines.
- What `read`, or a loop over a substitution, puts in a variable is read as a name in the folder
  the shell is in, and so is `NAME=$(pwd)` when no `cd` follows it. `$PWD` is that folder, and
  `$(date …)` or `$(basename …)` is a name. After a second `cd` the hook may not know that
  folder, so both stay in the report as written.
- A `cd` to `$OLDPWD`, to `~-`, or to a variable that took `$PWD` or `$(pwd)` before the first `cd`
  may lead back, so the folder it names counts beside the one the shell was in.
- A command with a subshell is taken apart: `a; (b; c) > d` is judged as `a; : > d` and as
  `a; b; c`, so a `cd` or an assignment in a subshell counts there alone. The `.stage` gates judge
  the same texts. A command that also holds a heredoc, `((…))`, `case`, or a function is judged
  whole.
- `NAME=$(mktemp)` is a path in the temporary folder, unless the command sets `TMPDIR`. A `cd` there
  may fail, so the folder before it counts too.
- A `cp`, `mv`, `tee`, `sed -i`, or `rm` inside a quoted `$(…)` is not a target; a redirect is.
- `eval`, `trap`, a sourced file, and a variable in the middle of an operand are not followed.

The report leaves out every target that lands outside the workspace — devices (`/dev/…`, `NUL` on
Windows), temporary files, notes, paths that start with `~`, and other folders — because scope plans project files and the
registration gate does not govern those paths either. Commit targets are left out the same way when
every `git` in the command runs outside the workspace, following each `cd` as taken and `git -C
<dir>`; a `cd -` or a directory named through an unknown variable counts as inside. These
exclusions apply to the report only, except that the registration gate expands the same variables;
the `.stage` gates see every target. If another check already supplied a `systemMessage`, the boundary line follows
it. The full context is returned as `hookSpecificOutput.additionalContext`, with
`hookEventName: PreToolUse`, so the agent receives the scopes, report instruction, crossed paths,
and purpose chain. A denied call keeps the full context in `permissionDecisionReason` after the
original denial reason.

Each branch contributes its leaf scope, an explicit report instruction, and the crossed path. Those
signals come first in the agent context. The live theme, milestone, epic, story, and action purpose
first sentences follow in hierarchy order, one line per level, so the current action purpose is the
final agent-context line returned for the tool call.

Silence on a clean call is the point. A context printed on every allowed call stacks up on the
screen, and the reader stops seeing the one call that actually crossed something.

## Promotion intent

Official artifact modification uses no body markers. Each pending intent lives in `.stage/.runtime/intents/<work-item>--<basename>-<digest>.json` — one file per (work item, path), created with `scripts/promote_intent.py` (never hand-write the filename), so concurrent sessions do not clobber each other and consumption is an atomic reservation.

```json
{
  "type": "promotion",
  "work_item": "W-00000001",
  "paths": [".stage/official/canon/principles.md"]
}
```

A regular promotion may only modify paths declared in the linked work item's `promotes`.

Archiving is not promotion. Use an archive intent when moving into `official/work/archive/`.

```json
{
  "type": "archive",
  "work_item": "W-00000001",
  "paths": [
    ".stage/official/work/archive/items/W-00000001.md",
    ".stage/official/work/archive/retrospectives/R-00000001.md"
  ]
}
```

An archive intent is valid only when each `items/` target filename matches the `work_item` ID, and each `retrospectives/` target filename matches the work item's `retrospective_ref`.
