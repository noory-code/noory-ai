---
name: work-folder
description: Use before creating a Git worktree, a clone, or a temporary repository for work on this repository, and again when that work ends. Says where it goes (`.worktree/<job>`), how to open a session in it, and how to remove it.
---

# Work folders live in `.worktree/`

Create every worktree and temporary repository at `<main checkout>/.worktree/<job>`, never beside
the repository or in the system temporary folder. The main checkout is the first line of
`git worktree list`; run every command below there. The Git commands are the same on macOS, Linux,
and Windows.

## Create

Use the job's existing folder when `git worktree list` already shows one. Otherwise run one of:

```text
git fetch origin
git worktree add --no-track -b <branch> .worktree/<job> origin/main   # new branch
git worktree add .worktree/<job> <branch>                             # existing branch
git worktree add --detach .worktree/<job> <commit>                    # read only
```

## Open the session inside it

Run `cd .worktree/<job>`, then `claude` or `codex`; in an open Claude Code session, type
`/cd .worktree/<job>`. The Stage hook takes `.stage` from the session's working directory, so a
session left in the main checkout is refused when the active card exists only in the worktree.

## Remove

```yaml
worktree:
  before: push the branch; copy out any ignored file worth keeping, because Git deletes ignored
    files without asking
  run: git worktree remove .worktree/<job>
  if_git_refuses: commit or delete what it names, then run it again; never add --force
clone_or_new_repository:
  before: both commands print nothing
    - git -C .worktree/<job> status --short
    - git -C .worktree/<job> log --oneline --all --not --remotes
  where: a session whose working directory has an active Stage card, with the absolute path; the
    Stage hook refuses this deletion anywhere else
  run:
    macos_linux: rm -rf .worktree/<job>
    windows_powershell: Remove-Item -Recurse -Force .worktree/<job>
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
