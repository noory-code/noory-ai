---
name: work-folder
description: Use before creating a Git worktree, a clone, or a temporary repository for work on this repository, and again when that work ends. Says where it goes (`.worktree/<job>`), how to open a session in it, and how to remove it.
---

# Work folders live in `.worktree/`

Create every worktree and temporary repository at `<main checkout>/.worktree/<job>`, never beside
the repository or in the system temporary folder. The main checkout is the first line of
`git worktree list`; run the commands below there unless a step names another place. The Git commands are the same on macOS, Linux,
and Windows.

## Create

Use the job's existing folder when `git worktree list` already shows one. Otherwise run one of:

```text
git fetch origin
git worktree add --no-track -b <branch> .worktree/<job> origin/main   # new branch
git worktree add .worktree/<job> <branch>                             # existing branch
git worktree add --detach .worktree/<job> <commit>                    # read only
git clone <url> .worktree/<job>                                       # only when a worktree cannot do the job
git init .worktree/<job>                                              # new temporary repository
```

## Open the session inside it

Run `cd .worktree/<job>`, then `claude` or `codex`; in an open Claude Code session, type
`/cd .worktree/<job>`. The Stage hook takes `.stage` from the session's working directory, so a
session left in the main checkout is refused when the active card exists only in the worktree.

When Claude enters the folder itself with `EnterWorktree`, the session stops until the user allows
it. Do not call it while the user may be away; leave the work to a session opened in the folder.

## Remove

### After a merge into `main`

Only the main session (the one that assigned the work or worked alone) cleans up immediately,
even if another session made the worktree. If anyone still uses the folder or branch, delete
nothing and report why. Keep unmerged branches.

Your own session being open in the folder does not count as use. Every command below must still run
with the main checkout as its working directory (in Claude Code, `/cd` there first).

If the main checkout has the merged branch checked out, run `git status --short` there. If it prints
nothing, run `git switch main`; otherwise delete nothing and report why.

Run each command in the main checkout. Stop and report any failure. Never use `--force`.
If the branch has no folder in `.worktree/`, skip both commands that name `.worktree/<job>`.
If `ls-remote` succeeds with no output, GitHub already deleted the branch. Skip the
`origin/<branch>` ancestry check and the final push.

```text
git fetch origin
git ls-remote --heads origin refs/heads/<branch>
git merge-base --is-ancestor <branch> origin/main
git merge-base --is-ancestor origin/<branch> origin/main
git -C .worktree/<job> status --short
```

Each ancestry check must exit with code 0. A squash merge usually fails this check.
If any check fails or status prints anything, delete nothing and report why.
Copy out any ignored files worth keeping. Git deletes them without asking.

Run these in order. With this upstream, `git branch -d` checks that the branch is merged into `origin/main`.
If it refuses, stop and report it. Never use `-D`.

```text
git branch --set-upstream-to=origin/main <branch>
git worktree remove .worktree/<job>
git branch -d <branch>
git push origin --delete <branch>
```

### All other cases

```yaml
assigned_session_opened_a_pull_request: leave the folder and branch to the main session
worktree:
  before: push the branch; copy out any ignored file worth keeping, because Git deletes ignored
    files without asking
  run: git worktree remove .worktree/<job>
  if_git_refuses: commit or delete what it names, then run it again; never add --force
clone_or_new_repository:
  where: a session whose working directory has an active Stage card; the Stage hook refuses the
    deletion in any other session. <main> is the absolute path of the main checkout, so the
    commands work from the main checkout and from a worktree.
  before: both commands print nothing, or only files and commits that nobody needs
    - git -C "<main>/.worktree/<job>" status --short
    - git -C "<main>/.worktree/<job>" log --oneline --all --not --remotes
  run:
    macos_linux: rm -rf "<main>/.worktree/<job>"
    windows_powershell: Remove-Item -Recurse -Force "<main>/.worktree/<job>"
another_session_made_it: leave it and tell the user
```

## Use a worktree, not a clone

Claude Code opened in a clone also loads the main checkout's `CLAUDE.md`; opened in a worktree it
does not. When a clone is required, write this to the clone's `.claude/settings.local.json` before
opening Claude Code there:

```json
{"claudeMdExcludes": ["<absolute path of the main checkout>/CLAUDE.md"]}
```

## Exceptions

- Repositories that a test creates and deletes in the system temporary folder.
- Worktrees that the Stage drivers create: the plugin chooses their folder.
