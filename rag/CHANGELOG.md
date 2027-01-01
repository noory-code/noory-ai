# Changelog

All notable changes to this plugin are documented here.

## Unreleased

### Changed

- Added development rules in `AGENTS.md` (`W-00000481`). Nothing changes for users.
- Dependencies: the server no longer lists `anyio` and `networkx`, which its code never imported; other
  packages still install them. The `dev` extra drops `pytest-asyncio` and `reportlab`, and the lock file
  loses `pillow` and `charset-normalizer` with them (`W-00000479`).
- Remove three functions that nothing called: `state_exists`, `diff_after_restore` and `get_chunk`
  (`W-00000479`). No tool changes.
- Tests only: the slow search test reads its own copy of 15 Flutter guides in `server/tests/corpus/flutter`,
  because the Flutter Cask plugin left the repository.

## 0.3.2 — 2026-12-24

### Security

- Paths are checked more strictly. The server's own files in `.noory/rag/` must be regular files, though the
  folder itself may still be a link. `embedding.model` must be a model name or a folder outside the project,
  and it and the paths in `sources` must be on this computer.

## [0.3.1] — 2026-12-24

- Plugin description: it says what the plugin does and what it downloads, without the names of its parts.
- The MCP server starts with `python -P` on both hosts, so its code is loaded from the plugin only,
  whatever the open project contains.
- Plugin description: Codex users did not see that development is paused. Both hosts now show it,
  followed by what the plugin does in plain words.
- Pause development. No new features or releases are planned; the plugin stays installable and
  its code stays in the repository.
- Adopt ruff and strict mypy in the server's dev dependencies with the repository's conventions
  (`E`, `F`, `I`, `N`, `W`, `UP` rules, 100-character lines, the pydantic mypy plugin), and fix
  what they found without changing behavior: imports and `collections.abc` types, `datetime.UTC`,
  an f-string for the clamped Cypher path length, `IncompatibleSnapshotError` for the snapshot
  exception, an explicit error when SQLite reports no inserted chunk id, and a typed
  `build_fastmcp()`.
- Limit the server to Python 3.11–3.13 (`requires-python = ">=3.11,<3.14"`). kuzu 0.11.3, the
  latest kuzu release on PyPI, ships no Python 3.14 wheel for Windows or macOS, so uv on a machine
  with only Python 3.14 tried to build kuzu from source and failed; uv now selects or downloads
  Python 3.13 and installs the wheel.
- Fix removing or adding one source: `rag_diff_files(source_path=...)` listed every indexed file of
  all other sources as `removed`, so `/rag:rag-remove-source` deleted the rest of the index and left
  the source it was asked to remove. `removed` now holds only files under that source, and the skill
  counts files from the manifest and deletes only those no remaining source covers.
- Fix `/rag:rag-import` taking the user's own files away: it moved the whole `.noory/rag/` directory,
  including `raw/`, probes and feedback, into a backup described as deletable. It now replaces only
  the index files and `settings.json`, and closes the open databases first, which Windows needs to
  move them. The backup directory carries its own `.gitignore`, so its document text no longer shows
  up in `git status`.
- Fix the advice to run `/rag:rag-reindex` after an import. A snapshot has no source files, so on a
  machine without them the reindex deleted the index that was just imported. The import skill now
  says so, and the reindex skill asks before a deletion of 10 or more files or of the whole index.
- Fix `/rag:rag-clear` having no effect until a restart. The server kept the deleted databases open,
  so status and search still answered from the old index and every reindex failed with "attempt to
  write a readonly database". It now reopens a database whose file was deleted or replaced, and the
  skill closes the databases before the deletion and also deletes `graph.wal`.
- Fix files with an upper-case extension, such as `SCAN.PDF` or `IMG_1.JPG`, being skipped without a
  word. Include and exclude patterns now ignore case.
- Fix one symbolic link to a file outside the project stopping all indexing ("is not in the subpath
  of"). The link is skipped and `rag_diff_files` names it in `warning`.
- Fix a failed `rag_upsert_chunks` removing the file from the index: its previous chunks were
  deleted before the new ones were written. They now stay searchable until the write succeeds.
- Fix the chunk-size tuning in `/rag:rag-evaluate` having no effect: the reindex it suggested
  answers "No changes" for unchanged files. The skill now clears the index first.
- Fix skill steps that fail as written: the `--probe` debug command needs the plugin's `server/`
  directory, no rag tool extracts PDF text, and `graph.expand_depth` above 4 makes every search fail.
- Fix `/rag:rag-import` reporting success for a damaged snapshot and installing the damaged index:
  the checksum of the archive was never read. Such a file is now refused before anything is replaced.
- Correct the documented download size. It said 500 MB with a 120 MB model; the model is about
  490 MB, and the Python packages are 170 MB on a Mac, 240 MB on Windows and 2.2 GB on Linux. Intel
  Macs, which the README called supported, cannot install the server: PyTorch has no build for them.
- Stop recommending `MCP_TOOL_TIMEOUT=120000`. Claude Code's own limit is about 28 hours, so the
  setting shortened it to two minutes, which can cut off the first model download. If you added it
  to `.claude/settings.json`, remove it. The guide now shows how to download everything up front.
- Rewrite the README and `/rag:rag-help` introduction for a first-time reader: what the plugin does,
  what it downloads, a small worked example, where document text goes (the AI provider of the session
  reads it), how to remove the plugin and what the development pause means.
- Fix `/rag:rag-add-source` and `/rag:rag-remove-source` for paths written as `.`, `./docs`, an
  absolute path or with backslashes: the removal counted no files for them. The add skill now stores
  one form, and warns about indexing a whole project, single files of other types and links that
  leave the project.
- `/rag:rag-import` offers to add `.noory/rag/` to `.gitignore` in a project that was never set up.
- Fix every indexing and search call failing on a Mac whose Python 3.11 to 3.13 came from python.org
  ("'sqlite3.Connection' object has no attribute 'enable_load_extension'"). uv preferred that Python,
  which cannot load the vector extension. The server now always uses the Python uv manages, and an
  environment made before says what to delete.
- Refuse an `embedding.model` that is a folder inside the project. Such a folder can carry Python code
  that the model library runs, and a cloned repository can bring its own `.noory/rag/settings.json`.
- Require `mcp` below 2. mcp 2.0 renamed the module the server imports, so an environment built
  without `uv.lock` got a server that stops at import. The plugin itself starts from the lock and
  was not affected.
- Fix `graph.expand_depth` above 4 being accepted and then failing every search with "out of range".
  `rag_set_settings` now refuses it and names the limit; a value saved earlier is read as 4.
- Fix a second `/rag:rag-import` within the same second failing with "File exists". Its backup folder
  now gets a numbered name (`rag.bak-<time>-2`).
- Fix a source that is a link to a folder outside the project making every `rag_diff_files` call, and
  so every reindex, fail with "source path escapes project root". It is skipped and named in `warning`.
- `rag_set_settings` now answers with a `warning` when it changes the embedding model of a project that
  has indexed files. Before, nothing said that the old vectors stay and that search results are then
  meaningless; the warning names the two commands that rebuild the index.
- Correct the Windows command that installs `uv` to the one in uv's own guide. Without
  `-ExecutionPolicy ByPass`, a Windows that blocks scripts by default can refuse the installer.
- Tell Codex users what to do about Codex's limits of 10 seconds to start a server and 60 seconds per
  tool call: where the plugin is installed, so that both downloads can be done up front, and how to
  define the server with longer limits, which Codex does not offer for a plugin's own server.
- Fix skill steps that cannot run in PowerShell, which Codex uses on Windows. `/rag:rag-clear` had only
  `rm -rf`, `/rag:rag-status` only `du`, and the sharing guide joined commands with `&&` and showed a
  rag command inside a shell block. `/rag:rag-fetch-external` now leaves out the characters Windows
  does not allow in file names.
- The skills that told every user to restart Claude Code when the project root is not found now name
  the error the server really gives and work for Codex too.
- Fix text stored under a path that does not exist: `rag_upsert_chunks` accepted any `file`, so a wrong
  path was cited in answers and no later reindex removed it. It now refuses a file that is not in the
  project, and stores another spelling of a path (`./docs/a.md`, an absolute path) in one form.
- Name the fields that `rag_upsert_chunks` and `rag_rebalance_commit` expect. The assistant could see
  them nowhere, and a wrong guess was answered with only `'text'`.
- `/rag:rag-reindex` asks before a deletion in more cases: when at least half of the index would go, or
  when an import left a backup folder. After an import, it could delete most of the imported index
  without a question.
- Fix a relative path for `/rag:rag-export` and `/rag:rag-import`. On Claude Code, `backup.tar.gz` was
  written to and looked for in the plugin's own folder. It now means a file in your project.
- `/rag:rag-search` and the other commands now name `/rag:init-rag` when rag is not set up in the
  project. They showed only the path of a missing settings file.
- `rag_set_settings` refuses a field it does not know and names it. A typing error such as `excludes`
  was dropped without a word, and the exclusion with it. An existing `settings.json` with such a field
  still loads.
- Fix a damaged `feedback.json` stopping every search and evaluation. The votes are now ignored and a
  `warning` says so; `/rag:rag-help` says how to repair it.
- Fix good votes having no effect on a file just below the results shown. The search now ranks three
  times as many passages when there are votes. Votes also get a time, which was always empty.
- `/rag:rag-evaluate` shows the distance of the first passage as "Top1 dist". After votes, it could show
  the distance of another one.
- Fix `/rag:rag-rebalance` leaving a community with contradictory labels. After a merge joined two
  communities, their members kept different labels and nothing asked for a new one.
- Fix one unreadable file stopping `rag_diff_files`, and so every reindex. The file is skipped, named in
  `warning`, and stays in the index if it was there.
- Fix the first pattern in `/rag:rag-share-guide`. After the commands, going back to your own branch took
  your documents out of the folder, and a colleague's file of the same name was replaced without a
  question. The guide now brings the documents back, lets the colleague stay on their own branch, and
  says when git replaces files.
- Correct what the skills say about git: `.noory/rag/` is ignored only if you accepted that offer in
  `/rag:init-rag`. `/rag:rag-probe-add` now checks the setup first, because it created a file that git
  picked up.
- `/rag:rag-clear` says that your saved questions and votes are kept, shows what was really deleted, and
  can still delete `raw/` or the settings when the index is already empty.
- Fix smaller skill errors: how `/rag:rag-explore` finds communities, where `/rag:rag-import` finds the
  name of the backup, the path of fetched documents, and a stray tag at the end of two skills.
- Fix long documents losing most of their text. `rag_upsert_chunks` replaces everything stored for a file,
  which nothing said, so a document sent in two calls kept only the second half. `/rag:rag-reindex` and
  the tool now say to send all passages in one call, and to name any part that was left out.
- Fix files whose names have accented or Korean letters stored as several code points, which is common
  for files from a Mac. Written back in the usual spelling, such a name was refused, or could not be
  removed from the index although the answer was `ok`.
- Fix one file with a name that is not valid UTF-8, as old archives leave them on Linux, stopping every
  reindex. It is skipped and named in `warning`.
- `rag_diff_files` names a source that does not exist. After a folder was renamed, its documents were
  reported as removed and nothing said why. `/rag:rag-reindex` now offers to change the source first.
- A second session in the same project gets a clear answer: only one session at a time can use the
  index. It got a database error about a lock, and `/rag:rag-reindex` could read all documents before it
  failed, with half of each one stored. The README and `/rag:rag-help` now say so too.
- Fix text of a document that no longer exists staying in the answers. It happened when a session ended
  in the middle of storing a document that was then renamed or deleted: no reindex removed the old text.
- Read `settings.json` and `probes.json` that a Windows editor saved with a byte order mark, and name the
  file when it is saved as UTF-16. A `manifest.json` in another encoding no longer stops the reindex.
- `manifest.json` shows names in other scripts as they are. As `\ud658` codes, `/rag:rag-remove-source`
  could count no files for a folder with such a name.
- `/rag:rag-reindex` says what to do with text that is not in UTF-8, with empty files, which were reported
  as new every time, and with files of a type that is not indexed, for which it answered only "No
  changes. Index is up to date."
- `/rag:rag-search` on an empty index says so and names the next step.
- README and `/rag:rag-help`: how to install `uv` without Homebrew, that a new terminal is needed after it,
  the exact folder for the downloads, which files are skipped, and where Python comes from. The server
  definition for longer time limits on Codex now has `-P`, like the plugin's own.
- The descriptions of the skills say that they are about rag. Sentences such as "this isn't it", "refresh
  the index" or "start over from scratch" could start a rag skill in a conversation about something else.
- If the rag tools are missing from a session, every skill now leads to the installation help.

## [0.3.0] — 2026-07-12

- Added complete Codex marketplace and installation support.
- Replaced the nonexistent `CODEX_PROJECT_DIR` assumption with an explicit Codex workspace-cwd
  contract. `uv run --project` preserves cwd while selecting the bundled Python project.
- Added a shared Claude Code/Codex host contract to every RAG skill and made question/tool
  capability names host-neutral.
- Updated troubleshooting and usage documentation for both hosts.
- Updated the Flutter Cask integration fixture from legacy `guide-lib-*` paths to the current
  `flutter-*` skill layout.

## [0.2.1]

Review fixes (no schema or wire changes).

- Fixed: `relate()` no longer silently drops relations whose endpoint
  entities are not yet upserted — missing endpoints are merged as stub
  Entity nodes and enriched by a later real upsert.
- Fixed: `rag_export` computes stats before closing DB handles, so the
  snapshot tarball is read from fully-flushed files.
- Fixed: `expand_depth=0` is honored as "no graph expansion" instead of
  being silently clamped to 1; `k`/`expand_depth`/`depth` are validated
  against their advertised schema bounds at the tool entry points.
- Fixed: a corrupt `manifest.json` still degrades to a full reindex but the
  `rag_diff_files` / `rag_upsert_chunks` responses now carry a warning.
- Fixed: `rag_import` wraps corrupt/unreadable tarball errors and
  `rag_search` wraps missing-settings errors into the structured
  `{ok: false, error}` shape.
- Fixed: external edits to `settings.json` are picked up by the next tool
  call (mtime-based container rebuild) instead of being served stale.
- Removed: dead `Indexer.commit_manifest` production path (manifest is
  written incrementally per file by the tool layer) and the unused
  `RAG_PLUGIN_ROOT` env from `.mcp.json` and docs.

## [0.2.0]

First public release.
