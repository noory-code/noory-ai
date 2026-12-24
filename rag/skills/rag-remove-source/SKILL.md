---
name: rag-remove-source
description: Remove an indexing source — take it out of settings and clean up the chunks/entity mentions belonging to that source. Example utterances "rag remove source docs/legacy", "rag-remove-source notes/", "drop wiki/ from rag".
user-invocable: true
metadata:
  type: action
  version: v1.0.0
  plugin_version: "0.3.2"
---

# rag-remove-source — remove a source

> Before executing this workflow, read and apply `../HOST_CONTRACT.md`.

## Steps

1. **Prerequisite check**: `rag_get_settings`.

2. **Path matching**: extract the path from the user's utterance. Check whether the same path exists in settings.sources.
   - If not, show the possible candidates, then end.
   - If several, pick the closest one, then confirm with the user.

3. **Assess the impact scope**:
   - Read `.noory/rag/manifest.json`. The keys of `hashes` are the indexed files, relative to the project root. Write the source path relative to the project root with `/` separators and no leading `./` or trailing `/`, then count the keys that equal it or start with it plus `/`. The source `.` covers every key. Do not use `rag_diff_files` for this count: it lists only files that differ from the index.
   - Confirm with the host question tool: "N files are indexed from this source. Delete them all?" On no, stop here.

4. **Update settings**: `rag_set_settings` with the settings minus that sources entry.

5. **Delete loop**: call `rag_diff_files()` without `source_path`, then `rag_delete_file(path)` for each file that is both in `removed` and counted in step 3. After step 4 a counted file that is missing from `removed` is still covered by another source: keep it.

6. **Leftover entities**: `rag_delete_file` removes a file's chunks and mentions, but the entities and relations extracted from it stay in the graph, and no tool deletes a single entity. If the user wants them gone, guide to `/rag:rag-clear` followed by `/rag:rag-reindex`.

7. **Result summary**:
   ```
   ✅ Source removed: <path>
      Files deleted: N
      Current stats: …
   ```

## Safeguards

- `.noory/rag/raw/` is the default source, so confirm once more when removing it. (If raw/ is dropped from sources, material the user placed directly is no longer indexed — check that this is the intent.)
- A bulk deletion that wipes everything at once (100+ files) requires two user confirmations.
