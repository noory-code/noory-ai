---
name: rag-help
description: Full usage guide for the rag plugin — one-line concept, quick start, index of 20 skills, FAQ, troubleshooting, install. Example utterances "rag usage", "rag help", "how do I use rag?", "rag-help".
user-invocable: true
metadata:
  type: action
  version: v1.1.0
  plugin_version: "0.3.1"
---

# rag-help — rag usage

> Before executing this workflow, read and apply `../HOST_CONTRACT.md`.

Show the following body to the user as-is. If the project already has an index (`.noory/rag/` exists), call `rag_stats` first and prepend a one-line current status.

---

## What rag does

rag lets you ask questions about **this project's own documents** (notes · PDFs · images) and get an answer that names the file it came from. It searches by meaning, not exact words. It runs only when you ask for it, and needs no extra API key.

**Development is paused**: it keeps working, but expect no new features or releases.

**Where your data goes**: the index stays in `.noory/rag/` in the project. To index and to answer, the current Claude Code or Codex session reads your documents, so their content goes to that AI provider and counts toward your usage, like any file you ask it to read. Nothing else receives it.

## Install

Claude Code, then restart it:

```text
/plugin marketplace add noory-code/noory-ai
/plugin install rag@noory-ai
```

Codex, then start a new session:

```text
codex plugin marketplace add noory-code/noory-ai
codex plugin add rag@noory-ai
```

### Needed first: `uv` (Python package manager)

| OS | Install command |
|---|---|
| **macOS** | `brew install uv`, or without Homebrew the Linux command |
| **Windows (PowerShell)** | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` (or `winget install --id=astral-sh.uv -e`) |
| **Linux** | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |

Then open a new terminal and check with `uv --version`: a terminal that was open before, and Claude Code or Codex started in it, may not find `uv` yet.

uv fetches a suitable Python (3.11–3.13) itself. One-time downloads: Python packages, about 170 MB on a Mac, 240 MB on Windows and 2.2 GB on Linux, plus a 490 MB embedding model. Intel Macs are not supported, because PyTorch has no build for them.

### If the first start times out

Claude Code gives a server 30 seconds to start. Codex gives it 10, and 60 for each tool call. That can be too short for the first download. Run both downloads in a terminal, in the installed plugin's `server` folder: `~/.claude/plugins/cache/noory-ai/rag/<version>/server` for Claude Code, `~/.codex/plugins/cache/noory-ai/rag/<version>/server` for Codex (on Windows, `~` is your user folder):

```text
uv run python -c "from sentence_transformers import SentenceTransformer as S; S('intfloat/multilingual-e5-small')"
```

Then restart, or in Claude Code open `/mcp` and choose Reconnect. On Claude Code you can also allow more time with `"env": { "MCP_TIMEOUT": "600000" }` in the project's `.claude/settings.json`. If Codex still times out after the downloads, see ["More time on Codex"](https://github.com/noory-code/noory-ai/blob/main/rag/README.md#more-time-on-codex) in the README.

## Quick start

1. `/rag:init-rag` creates `.noory/rag/` and offers to add it to `.gitignore`.
2. Put documents in `.noory/rag/raw/` (subfolders are fine), or add a folder you already have with `/rag:rag-add-source docs/`.
3. `/rag:rag-reindex` indexes them. Run it again after documents change.
4. `/rag:rag-search "Who approves large refunds?"` answers and names the source files.

Optional, to measure quality:

5. `/rag:rag-probe-add` saves 3–5 questions you ask often (rag calls them probes).
6. `/rag:rag-evaluate` runs them all and explains which ones the index answers badly, and why.

On Codex, ask in words instead: "set up rag", "reindex rag", "rag search …".

## 20 skills

### Index lifecycle
| Skill | One line |
|---|---|
| `/rag:init-rag` | initial setup — create `.noory/rag/`, settings.json, gitignore |
| `/rag:rag-reindex` | reindex the changed portion |
| `/rag:rag-rebalance` | alias merge · community re-detection · summary generation |
| `/rag:rag-clear` | reset the index (confirmation prompt) |

### Search · exploration
| Skill | One line |
|---|---|
| `/rag:rag-search "…"` | hybrid search + answer synthesis |
| `/rag:rag-explore <entity>` | N-hop graph exploration around an entity |
| `/rag:rag-status` | index state · statistics |

### Feedback
| Skill | One line |
|---|---|
| `/rag:rag-feedback` | record 👍/👎 feedback on the latest search results |
| `/rag:rag-feedback-report` | aggregate feedback — top queries, well-matching sources, weak spots |

### Source management
| Skill | One line |
|---|---|
| `/rag:rag-add-source <path>` | add a source |
| `/rag:rag-fetch-external` | fetch documents via an installed official connector (Confluence · Drive · Notion) and index them |
| `/rag:rag-remove-source <path>` | remove a source |

### Evaluation · tuning (probes)
| Skill | One line |
|---|---|
| `/rag:rag-probe-add` | register an evaluation question in advance (personal material, not shared) |
| `/rag:rag-probe-list` | list the registered questions |
| `/rag:rag-probe-remove <id>` | remove a question |
| `/rag:rag-evaluate` | batch-run the registered questions + your assistant's diagnosis · tuning suggestions |

### Backup · sharing
| Skill | One line |
|---|---|
| `/rag:rag-export <out>` | create a snapshot tarball |
| `/rag:rag-import <in>` | apply a snapshot (auto compatibility check) |
| `/rag:rag-share-guide` | how to share with the team (personal probes are never included) |

### Help
| Skill | One line |
|---|---|
| `/rag:rag-help` | this help |

## FAQ

**Q. It says `uv` is missing.**
A. Install it with the per-OS command in the "Needed first" table above, then restart Claude Code or start a new Codex session, from a new terminal. The MCP server installs its Python packages on its first start.

**Q. Why does the first indexing or search take so long?**
A. It downloads the embedding model once, about 490 MB (`intfloat/multilingual-e5-small`), into `~/.cache/huggingface`. Later runs use that copy.

**Q. Does it work for documents that are not in English?**
A. Yes. The model is multilingual, and a question in one language can find a document in another. Quality varies by language; check yours with `/rag:rag-evaluate`.

**Q. How do I remove rag?**
A. Move anything you still need out of `.noory/rag/raw/`, then delete `.noory/rag/` and any `.noory/rag.bak-*` folder in the project. Uninstall with `/plugin uninstall rag@noory-ai` on Claude Code, or on Codex through `/plugins`. To free disk space, delete `models--intfloat--multilingual-e5-small` in `~/.cache/huggingface/hub/`.

**Q. What are probes and why are they managed separately?**
A. Probes are the questions you get asked most often (e.g. the go-to questions in new-hire onboarding). They **do not affect indexing · search**; they are used only by `/rag:rag-evaluate`, which batch-runs them to measure "can the current index answer these questions". They are kept in their own file, `.noory/rag/probes.json`, which an export leaves out.

**Q. I want to share the index with a teammate.**
A. See `/rag:rag-share-guide`. Three patterns (personal branch / selective `git add -f` / `rag-export` snapshot). Personal probes are not shared in any of them.

**Q. Does `.noory/rag/` get committed to git?**
A. Not if you let `init-rag` add it to the project `.gitignore`, which it offers during setup.

**Q. How does PDF indexing work?**
A. The active AI session reads the PDF itself, then its text is chunked · embedded the same as ordinary markdown/text. If the host cannot open PDFs, it uses the bundled `pypdf`, which cannot read scans (image-based PDFs that need OCR).

**Q. Which files are indexed?**
A. Markdown, text, PDF, PNG, JPG, GIF and WebP. Others, such as Word, Excel, HTML, HEIC photos or files without an extension, are skipped. Save them as PDF or text, or add a pattern such as `**/*.html` with `/rag:rag-add-source`.

**Q. Can I use rag in two sessions at once?**
A. Not in the same project. The first session that searches or indexes keeps the index open until it ends, and rag answers in the other that another session has it open. Different projects do not affect each other.

**Q. Does it work well on Windows?**
A. Yes, on Windows x64. The test suite runs on Windows, macOS and Linux.

## Troubleshooting

- **Index is empty?** → check with `/rag:rag-status` → if 0, `/rag:rag-reindex`.
- **Search results are inaccurate?** → measure which probe is weak with `/rag:rag-evaluate` → add material or adjust chunking → reindex.
- **"another … session has the index of this project open"?** → close the other Claude Code or Codex session in this project, then try again.
- **Search says "feedback was ignored"?** → `.noory/rag/feedback.json` is damaged. Rename it: search then works without the old votes.
- **DB corrupted?** → `/rag:rag-clear` then `/rag:rag-reindex` (the raw/ material is preserved as-is).
- **The MCP server doesn't come up?** → run `uv run python -m rag_mcp --probe` directly in the plugin's `server/` directory → check stderr.
- **The project root cannot be resolved?** → restart the active host and reinstall `rag@noory-ai` with the host-specific command above if the error persists.
- **The server times out on the first start?** → see "If the first start times out" above.
- **A tool call is cut off after 2 minutes?** → remove `MCP_TOOL_TIMEOUT` from `env` in `.claude/settings.json`. An earlier version of this guide recommended `120000`, which is far below Claude Code's own limit and can stop the model download.

## References

- Plugin README: [rag/README.md](../../README.md)
- Changelog: [rag/CHANGELOG.md](../../CHANGELOG.md)
