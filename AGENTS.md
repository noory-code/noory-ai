# noory-ai

This Python monorepo contains independent plugins and servers. Develop, test, and release each
package independently, and work inside its folder. Evonest and RAG are uv projects with their own
`pyproject.toml`, `uv.lock`, and `tests/`. There is no shared root `pyproject.toml` or workspace
configuration.

**Before reading or changing any file under a folder below, read and follow that folder's
`AGENTS.md` in full, even if your tool did not load it.** Each plugin guide says where to run commands.

| Folder | Rules |
|--------|-------|
| `evonest/` | [AGENTS.md](evonest/AGENTS.md) |
| `rag/` | [AGENTS.md](rag/AGENTS.md) |
| `stage/` | [AGENTS.md](stage/AGENTS.md) |
| `plainly/` | [AGENTS.md](plainly/AGENTS.md) |
| `ai-instructions/` | [AGENTS.md](ai-instructions/AGENTS.md) points to `.instructions.md` |

Evonest, RAG, and Stage ship both `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`
and appear in both the Claude Code and Codex marketplaces.

## Worktrees

Create worktrees and temporary repositories only at `.worktree/<job>` inside this repository.
Open the session there and follow [`work-folder`](.agents/skills/work-folder/SKILL.md).

## Branches and Pull Requests

- Work on a branch and open a pull request.
- **Assigned session** — If another session gave you the work, report the pull request to it
  and stop. Do not ask the user about merging, merge, or delete the branch or its work folder.
- **Main session** — You are the main session if you assigned the work or are working alone.
  Ask the user once whether to merge into `main`. Merge only after the user agrees.
- Before merging, follow
  [Merge a pull request](stage/operations/cloud-execution.md#merge-a-pull-request).
  Run the steps in the branch's existing work folder because Git refuses to check out a branch twice.
  Merge `origin/main` into the pull request branch and push it first because GitHub's merge button
  ignores `merge=union`.
- After merging, the main session confirms that every branch commit is in `main`, then
  immediately removes the work folder in `.worktree/` and deletes the branch locally and on
  GitHub. Use the [work-folder commands](.agents/skills/work-folder/SKILL.md#remove).
  If the folder has uncommitted files or anyone is still using the folder or branch,
  delete nothing and report why. Keep unmerged branches.

## Language

- All documents, comments, commit messages, and code artifacts must be written in **English**
- Documents under `.stage/` are the exception: they are the operator's working surface, not a
  published artifact, and follow the `language` tag in `.stage/settings.json`. Machine tokens
  (ids, paths, frontmatter keys and enum values, work kinds, venue and principle names, record
  section headings) stay in English regardless of that tag.
- Conversation with the user is in **Korean**

References to Claude in these files are factual product references. For example, Evonest's
`core/claude_runner.py` invokes `claude -p`. Never mechanically rewrite them to Codex.

## Core Principles

### SSOT (Single Source of Truth)

- If information already exists elsewhere, link to it — do not duplicate
- Every piece of data must have one clear canonical location

### MECE (Mutually Exclusive, Collectively Exhaustive)

- New code/categories must not overlap with existing ones — merge if they do
- Check for missing cases before considering work complete

### SoC (Separation of Concerns)

- Each module has exactly one responsibility
- Review for splitting when a file exceeds 500 lines

### Atomic Commits

- Each commit must pass build + tests on its own
- Each commit contains exactly one purpose
- Commit message explains "what and why", not "how"
- **Commit messages must be written in English** — this is a global open-source project

### Incremental Progress

- Break work into small, verifiable steps
- Verify after each step before proceeding

### After Completing Work

- Summarize changes made
- Ask "Shall I commit?" before committing

## Plugin Changes

When you modify any file in `evonest/`, `rag/`, `stage/`, or `plainly/`, follow both rules.

1. Add the card's release note under the top `## Unreleased` section in the plugin's `CHANGELOG.md`.
   On first adoption, create that section directly after the first H1 heading line or at the start
   of the file if there is no H1.
2. Do not change any plugin manifest version during card work.

Use [`release-plugin`](.agents/skills/release-plugin/SKILL.md) before releasing or bumping a plugin
version or merging the default branch into a release branch.

## Documentation

### Diagrams

- Use **Mermaid** for all diagrams
- Never use `1.`, `2.` (number + period) in node labels — causes parser errors

### AI-First Documentation

> Write docs so AI executes user intent **deterministically**

- Use structured formats (YAML if/then/when) over prose
- Make conditions explicit (file paths, keywords, thresholds)
- Eliminate ambiguity

**Banned phrases** (these cause AI to make arbitrary judgments):

| Banned | Use Instead |
|--------|-------------|
| "as appropriate" | Specify exact threshold or condition |
| "if needed" | State the explicit trigger condition |
| "depending on the situation" | List each case with its action |
| "as you see fit" | Provide `if: condition then: action` |
| "handle accordingly" | Specify the exact handling logic |

## Cross-Platform Compatibility

All code must run on **macOS, Linux, and Windows**. Apply these rules to every change:

| Banned | Use Instead |
|--------|-------------|
| Shell scripts (`.sh`, `.bash`) | Python scripts |
| `fcntl` | `fcntl` on Unix, `msvcrt` on Windows (check `sys.platform`) |
| `/tmp/` hardcoded paths | `tempfile.gettempdir()` |
| `.venv/bin/python` | `Scripts/python.exe` on Windows, `bin/python` on Unix |
| `start_new_session=True` | `subprocess.CREATE_NEW_PROCESS_GROUP` on Windows |
| `osascript` (macOS-only) | Platform dispatch: `osascript` / `notify-send` / `powershell` |
| `find`, `grep`, `sed`, `awk` in scripts | Python stdlib (`pathlib`, `re`, etc.) |
| Text-mode `subprocess` calls, `read_text`, `write_text`, and `open` without `encoding` | Pass `encoding="utf-8"` |

Python takes its default text encoding from the Windows locale: cp949 on Korean Windows, cp1252 on the
CI runner. A call that omits `encoding` therefore passes CI and fails on a non-English machine
(R-00000354, R-00000356).

Hook commands in `hooks.json` must run a Python script, never a shell script. Each command starts with the host interpreter selector
`case "$OS" in Windows_NT) p=python;; *) p=python3;; esac; "$p" `, because a python.org install on Windows ships
`python.exe` and no `python3.exe`. `${CLAUDE_PLUGIN_ROOT}` is available in hook commands; quote it.

## Code Conventions

- Python 3.11+, pathlib.Path everywhere (never `os.path`)
- Type hints on all functions; mypy strict mode
- Line length: 100 chars (ruff)
- Commit format: `type(scope): description` — types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`
