# Hooks

This document owns the Stage hook rules.

## Rules

- `SessionStart` injects the rules a session needs before its first tool call, the cards of the
  current branch, and how many records are open, within 2,000 characters. The list of records is a
  command the text names (`hooks/README.md`).
- `PreToolUse` blocks likely rule violations and gives a session the context of the card it works
  under, once.
- `PostToolUse` completes two-phase intent reservations after the tool actually ran (never blocks).
- `Stop` leaves a summary the next session can pick up.
- Hooks assist the Stage core principles; they do not replace artifact promotion itself.

## What the hooks can see

A hook receives a tool call and decides on it. That is the whole surface: a `Write`, an `Edit`, a
shell command line. What a program does once it is running is not part of that surface, so a script
that opens `.stage/official/` and writes to it passes without an intent, and the `PostToolUse` step
that consumes an intent never fires. The same applies to any editor, git operation, or process
outside this session.

Inline code is the same: the guard does not read what `python -c`, `node -e`, `bash -c`, or an
interpreter heredoc does, whether or not it names `.stage`. This is a boundary, not a defect to
route around. Closing it would mean the guard interpreting arbitrary programs, which it does not
attempt.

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

## Registration gate scope

The registration gate covers nearly all workspace files by default — code, documents, configuration, and design artifacts alike. `.stage/`, `.git/`, and `.discuss/` are excluded. It asks only whether open work exists; a work item's scope is an advisory signal, not write authorization. An outside-scope target passes, and the executor reports the crossing. A target outside the project passes. A target in a checkout nested in the project, such as a linked worktree or a clone in `.worktree/`, is judged only by the cards of that checkout's own `.stage`, and passes when it has no `.stage`; a submodule is part of the project. Projects adjust governance in `.stage/settings.jsonc` (or `settings.json`) (`governance.exclude_paths`/`exclude_extensions`); every narrowing is reported by the audit. When `settings.json` exists but is unreadable, writes outside `.stage/` are denied until it is repaired (fail-closed). A shell target that starts with a variable assigned earlier in the same command, or set in the hook's environment, is expanded before the gate judges it, so `S=/tmp/x && cat > "$S/a.md"` is not refused as a workspace write; a target that starts with a variable the hook cannot read passes, because nothing says where it lands. "Shell targets" below has the details.

## Commit gate

The commit gate applies the same registration rule to every file the commit can take: the staged
files, and what each `git add` and `git commit` of the same command takes from the working tree. Git
itself reads their paths, so a folder, `.`, or a pattern stands for the changed files it covers when
the hook runs. Deleted files count. A path that names one file counts even when nothing changed in
it yet. A file that an earlier program of the same command will create is not seen under a folder or a
pattern. A commit that names paths is judged by those paths alone, unless it has `--include`. A
pattern such as `src/*` also counts the hidden files the shell would leave out. At least one work item must be open, but an
outside-scope target passes. Independently, a target owned by a completed work item remains blocked
until that item's verification, retrospective, and promotion decision are final.

Each `git commit` is judged in the checkout where it runs, by that checkout's staged files, the
`git add`s that run there, and its own cards. The hook follows `cd`, `git -C <dir>`, and
`--git-dir=<dir>/.git`, and reads each
path a `git add` or `git commit` names from the folder that command runs in. A commit
outside the project passes, and so does one in a nested checkout without `.stage`. A `cd` that may
not have run (`false && cd ../other; git commit`) or that fails leaves the earlier folder possible
too, and a folder the hook cannot read counts as the project. So a `cd` into a folder that only an
earlier `git clone` or `git worktree add` of the same command creates counts as the project; commit
there in a separate command. Any other `--git-dir` counts as the project too. `--work-tree`, and
`GIT_DIR` or `GIT_WORK_TREE` in the environment, are not read: paths written from another work tree
are looked up in the checkout.

A commit that concludes a merge passes the commit gate with no open work item, whichever command
creates it (DE-00000107).

```yaml
merge_commit:
  git_merge_continue: not judged by the commit gate
  git_commit:
    passes_when_all:
      - "`MERGE_HEAD` exists in the checkout of the commit, read before the command runs"
      - "every git subcommand up to the last commit is one of `add`, `commit`, `diff`, `log`, `mv`,
        `rm`, `show`, `status`, or a `git checkout` with `--ours` or `--theirs`"
    otherwise: the commit gate applies as to any other commit
  passing_skips: both commit gate refusals, the missing open work item and the unfinished completed item
  not_checked: a change added while resolving the conflict is committed without an open work item
```

## Hierarchy gate

Writing a work item whose `parent` does not exist, points at itself, or opens a child under a finalized parent (completed/archived/rejected) is denied at write time. The audit re-checks the full hierarchy (unknown parents, cycles, open children under finalized parents) as a safety net.

## Question gate

Before `AskUserQuestion` reaches the user, the hook reminds once per question: derive the answer from the work item's Purpose and `official/canon/principles.md` first; ask only when the decision genuinely belongs to the user. Re-asking after the reminder passes.

The count at `SessionStart` and the session index omit a question whose `## Status` section starts with the
machine state token `answered` (Markdown emphasis is allowed). This exception keeps an answered
record in `state/questions/` when durable records still cite it without presenting it as open.

## Card context

A session gets the context of a card once: the leaf's scope, the instruction to report every scope
boundary crossing, and the first sentence of each purpose from the theme down to the card, the
card's own last. In a project with long-term purposes (`docs/SCHEMA_V5.md`), the one the card serves
stands in place of the theme and the milestone. It comes with the first call that changes the project (a write tool, a shell write,
or a `git commit`), or with a denial, after the reason. The same card comes again only when that text
changed, which is when its scope or a purpose above it changed; a new `## Progress` line does not
count. Work that moves to another card brings that card's text.

Work in a checkout nested in the project brings the context of that checkout's cards. Two calls at
once may both bring the same card's text.

The card is the one `STAGE_WORK_ITEM_PATH` names, or the only active leaf, whatever the call
changes. With several active leaves it is each one a target of the call falls under: a card's own
file is that card's alone (the file of a story with open actions brings no card), and any other file
is judged by the scopes, where `*` holds every file. More than three such cards give one line that
names the folder. When a governed file is in no scope, no card comes, only one line that says so,
once per session. This rule is the same on every host. Reading, and writing outside the project,
bring nothing. On Antigravity it comes before a model turn (`PreInvocation`), because an allowed
call carries no text there: the files the calls of one turn may change decide the cards that come
before the next. A session that changed nothing yet gets none, as on the other hosts; the
session-start text already names the cards of the branch.

The hook does not name a crossing. The executor has the scope and reports one.

## Shell targets

The registration gate reads its targets from the tool input only, never from the hook envelope (such
as `transcript_path`). A relative shell target is read from the folder the shell starts in, which is
the hook's `cwd` when it names an existing folder and the workspace root otherwise. The targets
follow each `cd`: a `cd`, `pushd`, or `mkdir` operand that starts with a variable is expanded the way
a target is (below), and a `cd` joined to the commands around it only by `&&` is read as taken for
the rest of that chain, since a later `&&` command runs only if the `cd` did. When the chain ends at
`;` or a newline, or meets `||`, `|`, or `&`, the folder from before the `cd` counts again. The
`.stage` delete gate keeps every possible folder and denies when one of them reaches `.stage`. The
registration gate does the reverse: it reads an operand under every folder and every value it may
have, and denies only when all of them need a card. So a write that lands in the project in one
reading and outside it in another passes; the commit gate still sees the file. The readings are:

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
- A part of the path that the hook cannot read, such as `*`, `{a,b}`, or a second variable, stays as
  written: `src/$name.py` is a project path, and `../*/a.md` is not one.
- A command with a comment is read twice, with the comment's words and without them, and the
  targets of both readings count. The `.stage` delete gate judges both readings too.
- `NAME=value command` sets the variable for that command's environment alone and does not count.
- An operand that starts with a value the hook cannot read is left out: one that names a variable or
  a substitution, an array, `NAME+=`, and `NAME[i]=`. So is a name that nothing defines.
- What `read`, or a loop over a substitution, puts in a variable is read as a name in the folder
  the shell is in, and so is `NAME=$(pwd)` when no `cd` follows it. `$PWD` is that folder, and
  `$(date …)` or `$(basename …)` is a name. After a second `cd` the hook may not know that
  folder, so both are left out.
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

Devices (`/dev/…`), temporary files, paths that start with `~`, and other folders are outside the
project. These readings are for the registration gate only; the `.stage` gates see every target as
written.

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
