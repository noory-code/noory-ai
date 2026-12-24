# rag

> **Development paused.** No new features or releases are planned. The plugin still installs and
> runs. See [What "paused" means for you](#what-paused-means-for-you) before you depend on it.

rag lets Claude Code or Codex answer questions from your project's own documents (notes, PDFs,
images), by meaning rather than by exact words, and shows which file each answer came from.

You put documents in a folder and ask for them to be indexed. After that you can ask "who approves
large refunds?" and get the answer even if the document says "sign-off" and never "approve".
If you only have a few short files, you do not need this: ask your assistant to read them.

## Before you install

| | |
|---|---|
| **Systems** | Mac with Apple silicon (macOS 14+), Windows x64, Linux x64 or arm64. Intel Macs are not supported: PyTorch, which rag needs, has no build for them. |
| **Needed first** | [`uv`](https://docs.astral.sh/uv/), a Python package manager. It fetches a suitable Python (3.11–3.13) itself. |
| **Download, once** | Python packages: about 170 MB on a Mac, 240 MB on Windows, **2.2 GB on Linux** (PyTorch's Linux build includes GPU libraries). Embedding model: about 490 MB. They take more room once unpacked. |
| **Keys and accounts** | None beyond your Claude Code or Codex account. |
| **Usage** | Your assistant reads every document in full to index it, which counts toward your plan or API usage like any other reading. Start with a small folder. |

Install `uv`:

| OS | Command |
|---|---|
| macOS | `brew install uv`, or without [Homebrew](https://brew.sh/) the Linux command |
| Windows (PowerShell) | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` (or `winget install --id=astral-sh.uv -e`) |
| Linux | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |

Then open a new terminal and check that `uv --version` prints a version. Start Claude Code or Codex
from there: a terminal that was open before may not find `uv` yet.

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

### If the first start times out

The Python packages are downloaded when the server first starts, and the model at the first indexing
or search. Claude Code gives a server 30 seconds to start. Codex gives it 10, and 60 for each tool
call. So the first start, and on Codex the first indexing, can fail while the download is still
running. Do both downloads in a terminal instead, in the `server` folder of the installed plugin:

| | Folder (on Windows, `~` is your user folder, such as `C:\Users\you`) |
|---|---|
| Claude Code | `~/.claude/plugins/cache/noory-ai/rag/<version>/server` |
| Codex | `~/.codex/plugins/cache/noory-ai/rag/<version>/server` |

```text
uv run python -c "from sentence_transformers import SentenceTransformer as S; S('intfloat/multilingual-e5-small')"
```

Then restart, or in Claude Code open `/mcp` and choose Reconnect. On Claude Code you can also allow
more time in `.claude/settings.json`:

```json
{ "env": { "MCP_TIMEOUT": "600000" } }
```

#### More time on Codex

Do this only if rag still times out after the downloads, for example on a slow computer. Codex
[documents](https://developers.openai.com/codex/config-reference) no way to change the time limits
of a server that comes with a plugin, only of one you define yourself. So turn off the plugin's
server and define the same one in `~/.codex/config.toml`, with the full path of the `server` folder
from above between the single quotes:

```toml
[plugins."rag@noory-ai".mcp_servers.rag]
enabled = false

[mcp_servers.rag-local]
command = "uv"
args = ["run", "--project", '/full/path/to/rag/server', "python", "-P", "-m", "rag_mcp"]
env = { RAG_PROJECT_ROOT_FROM_CWD = "1" }
startup_timeout_sec = 600
tool_timeout_sec = 600
```

Start Codex in your project folder, because rag uses the folder it was started in. Correct the path
if you update the plugin, and delete both blocks if you remove it.

## First use

The commands below are for Claude Code. On Codex, ask in words: "set up rag", "reindex rag",
"rag search who approves large refunds".

1. In your project, run `/rag:init-rag`. It creates `.noory/rag/` and offers to add it to `.gitignore`.
2. Save this as `.noory/rag/raw/refunds.md`:

   ```markdown
   # Refunds
   Customers can return an order within 30 days.
   Refunds over $500 need sign-off from the finance lead.
   ```

3. Run `/rag:rag-reindex`. Run it again whenever documents change; it handles only the changed ones.
4. Run `/rag:rag-search "Who approves large refunds?"`. The answer should look roughly like this:

   ```text
   Refunds over $500 need sign-off from the finance lead.
   Evidence: .noory/rag/raw/refunds.md:0
   ```

   The number after the file is the passage within it, counted from 0.

To index a folder you already have, such as `docs/`, run `/rag:rag-add-source docs/`. The files stay
where they are. Markdown, text, PDF, PNG, JPG, GIF and WebP files are indexed by default. Other files,
such as Word, Excel, HTML or files without an extension, are skipped.

Use rag in one session per project at a time. The first session that searches or indexes keeps the
index open until it ends, and rag cannot open it in a second one.

To check quality, save the questions you ask most with `/rag:rag-probe-add` (rag calls them
*probes*), then run `/rag:rag-evaluate` to see which ones the index answers badly.

## Where your data goes

- **On your disk:** the index, including the full text of the indexed passages, is in `.noory/rag/`
  inside your project. Keep that folder out of git unless you mean to share it.
- **To your AI provider:** your Claude Code or Codex session reads the documents to index them, and
  reads the passages it finds to answer you. Their content goes to that provider exactly as if you
  had asked it to read the files. Do not index what you would not show it.
- **To anyone else:** nothing. Vectors are computed on your machine. The server itself contacts only
  Hugging Face, for the embedding model. `uv` contacts PyPI for the packages, and the server of its
  maker, Astral, for Python.

A file made by `/rag:rag-export` contains the document text too, so share it with the same care.

## Remove it

1. In each project, delete `.noory/rag/` and any `.noory/rag.bak-*` folder. `.noory/rag/raw/` holds
   documents you put there yourself, so move out anything you still need first.
2. Claude Code: `/plugin uninstall rag@noory-ai`. Codex: run
   `/plugins`, open rag and choose Uninstall plugin.
3. To free the disk space, delete `models--intfloat--multilingual-e5-small` in
   `~/.cache/huggingface/hub/` and run `uv cache clean`, which empties `uv`'s download cache for all
   your projects (they download again when needed).

To empty the index but keep the documents and settings, run `/rag:rag-clear` instead.

## What "paused" means for you

- What you install today keeps working, but do not expect new features, or fixes for new problems.
- One part is itself discontinued: [Kuzu](https://github.com/kuzudb/kuzu), the graph database, was
  archived by its makers. The versions rag uses are pinned, so this changes nothing today, but rag
  will not follow to Python 3.14.
- Your documents stay ordinary files. If you stop using rag you lose only the index.

## How it works

Your assistant splits each document into passages and notes the things it names (people, services,
terms) and how they are related. The server stores the passages as vectors, which finds text with a
similar meaning, and the named things as a graph, which finds what is connected to it. Using both is
called GraphRAG. Nothing runs in the background.

```mermaid
flowchart LR
  raw[Your documents] --> agent[Claude Code or Codex<br/>splits text, names entities]
  agent --> mcp[rag server<br/>on your machine]
  mcp --> vec[(Vectors<br/>sqlite-vec)]
  mcp --> graph[(Graph<br/>Kuzu)]
  query[Your question] --> mcp
  mcp --> result[Passages and related entities]
  result --> answer[Answer with sources]
```

Images are indexed by a description your assistant writes, so you search for what a picture shows,
not for similar pictures. The model, `intfloat/multilingual-e5-small`, is multilingual: a question in
one language can find a document in another.

## The 20 skills

| Skill | One line |
|---|---|
| `/rag:init-rag` | initial setup |
| `/rag:rag-reindex` | reindex the delta |
| `/rag:rag-rebalance` | tidy aliases · communities |
| `/rag:rag-search` | hybrid search |
| `/rag:rag-status` | status report |
| `/rag:rag-add-source` | add a source |
| `/rag:rag-fetch-external` | fetch and index documents via an external connector |
| `/rag:rag-feedback` | record 👍/👎 feedback on search results |
| `/rag:rag-feedback-report` | aggregate feedback · weakness report |
| `/rag:rag-remove-source` | remove a source |
| `/rag:rag-explore` | N-hop graph exploration |
| `/rag:rag-clear` | reset the index |
| `/rag:rag-export` | create a snapshot |
| `/rag:rag-import` | restore a snapshot |
| `/rag:rag-help` | usage guide |
| `/rag:rag-share-guide` | team-sharing guide |
| `/rag:rag-probe-add` | register a pre-set question for evaluation |
| `/rag:rag-probe-list` | list registered questions |
| `/rag:rag-probe-remove` | remove a question |
| `/rag:rag-evaluate` | evaluate index quality with registered questions |

## Files in `.noory/rag/`

```
.noory/rag/
├── raw/             # your documents (Markdown, text, PDF, PNG/JPG/GIF/WebP)
├── settings.json    # sources, embedding model, passage size
├── probes.json      # your saved test questions (never in an export)
├── feedback.json    # your 👍/👎 on results (never in an export)
├── manifest.json    # file hashes, to see what changed
├── vec.db           # vectors and passage text (sqlite-vec)
├── graph            # entities and relations (Kuzu)
└── cache/           # temporary
```

## Snapshot format

The header (`snapshot.json`) of the tarball produced by `/rag:rag-export`:

```json
{
  "format_version": 1,
  "created_at": "YYYY-MM-DDTHH:MM:SSZ",
  "embedding": { "model": "intfloat/multilingual-e5-small", "dim": 384 },
  "plugin_version": "0.3.2",
  "stats": { "files": N, "chunks": N, "entities": N, "relations": N, "communities": N }
}
```

On `rag-import`, it is rejected if any one of these mismatches: `format_version`, `embedding.model`, `embedding.dim`, `plugin_version` major.

## For contributors

The server is in `server/` (`domain/` models and ports, `application/` use cases, `infrastructure/`
adapters, `server.py` the MCP tools) and the workflows are in `skills/`. In `server/`, run
`uv sync --extra dev`, then `uv run pytest -m "not slow"`. `uv run python -m rag_mcp --probe` prints
the tools the server offers.

## License

MIT — see the root [LICENSE](../LICENSE).
