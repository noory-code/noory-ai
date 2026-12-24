---
name: rag-clear
description: Destructive reset/wipe that clears the rag index·graph·cache. settings.json is preserved (optionally delete it if desired). Example utterances "clear rag", "reset rag", "delete rag index", "rag-clear", "start the rag index over from scratch", "wipe rag". (The non-deleting first-time setup·start is `init-rag`.)
user-invocable: true
metadata:
  type: action
  version: v1.0.0
  plugin_version: "0.3.0"
---

# rag-clear — index reset

> Before executing this workflow, read and apply `../HOST_CONTRACT.md`.

## ⚠️ Destructive action

Deletes `.noory/rag/vec.db`, `.noory/rag/graph` (and `graph.wal`), `.noory/rag/manifest.json`, `.noory/rag/cache/`. `.noory/rag/raw/` and `.noory/rag/settings.json` are preserved by default. `.noory/rag/probes.json` and `.noory/rag/feedback.json` are always preserved: old votes keep changing the order of search results. To drop them, the user deletes these files.

## Steps

1. **Show current state**: print the `rag_stats()` result in one line → the user knows what they are losing.

2. **First confirmation**: the host question tool
   - Options:
     - Delete index only (default, preserve settings/raw) — **recommended**
     - Delete index + all raw/ material
     - Delete index + settings.json (full reset; raw/, probes.json and feedback.json stay)
     - Cancel

3. **Second confirmation**: if "delete all" or "full reset" was chosen in the first, confirm once more with "Really delete? This cannot be undone."

4. **Close the databases**: call `rag_get_settings()`, then `rag_set_settings(settings=<the returned settings>)`. Writing the settings makes the MCP server close its open handles on `vec.db` and `graph`; on Windows the deletion fails while they are open. Call no other rag tool until step 5 is done, because it would open them again.

5. **Execute deletion** from the project root, with the block for the shell in use:
   ```bash
   rm -f  .noory/rag/vec.db .noory/rag/manifest.json
   rm -rf .noory/rag/graph .noory/rag/graph.wal .noory/rag/cache
   ```
   ```powershell
   "vec.db", "manifest.json", "graph", "graph.wal", "cache" | ForEach-Object { ".noory/rag/$_" } | Where-Object { Test-Path $_ } | Remove-Item -Recurse -Force
   ```
   For "delete all", add:
   ```bash
   rm -rf .noory/rag/raw && mkdir -p .noory/rag/raw && touch .noory/rag/raw/.gitkeep
   ```
   ```powershell
   Remove-Item -Recurse -Force .noory/rag/raw
   New-Item -ItemType File -Force .noory/rag/raw/.gitkeep
   ```
   For "full reset", add:
   ```bash
   rm -f .noory/rag/settings.json
   ```
   ```powershell
   Remove-Item -Force .noory/rag/settings.json
   ```

6. **Print result**, naming what this run really deleted and kept. For "Delete index only":
   ```
   ✅ rag-clear complete
      Deleted: vec.db, graph/, manifest.json, cache/
      Preserved: settings.json, raw/, probes.json, feedback.json
   Next step: `/rag:rag-reindex` (if you also emptied raw/, place the material again first; if you deleted settings.json, run `/rag:init-rag` first).
   ```

## Safety guards

- If the counts in `rag_stats()` are all 0, say "The index is already empty." Continue with step 2 only if the user asked to delete raw/ or settings.json too, otherwise exit.
- If `rag_stats()` fails (for example the database is damaged), show the error and continue with step 2: this skill is the way to recover from it.
- If the deletion fails because a file is in use, another Claude Code or Codex session has this project's index open. Ask the user to close it, then repeat steps 4 and 5.
