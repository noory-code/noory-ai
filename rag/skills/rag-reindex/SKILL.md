---
name: rag-reindex
description: Re-chunk and re-extract entities from only the changed files, then load them into the vector/graph. Example utterances "rag reindex", "rag update", "rag-reindex", "reflect the changed documents", "refresh the index".
user-invocable: true
metadata:
  type: action
  version: v1.0.0
  plugin_version: "0.3.1"
---

# rag-reindex — reindex the changes

> Before executing this workflow, read and apply `../HOST_CONTRACT.md`.

## What

After walking `sources` in `.noory/rag/settings.json`, it processes only the files changed against the manifest (added / changed / removed). **Chunking and entity/relation extraction are performed directly by the active AI session**, and the results are passed to the MCP tool `rag_upsert_chunks`.

## Steps

1. **Precondition check**: call `rag_get_settings`. On an error ("settings not found"), guide the user to `/rag:init-rag`, then stop.

2. **Diff lookup**: call `rag_diff_files()` → `{ added, changed, removed }`.
   - If the response has a `warning`, show it to the user as is.
   - If all three are empty, print "No changes. Index is up to date." and exit.

3. **Handle deletions**: call `rag_delete_file(path)` for each item in `removed`.
   - Confirm first with the host question tool, "N indexed files are not in this project. Delete them from the index?", if one of these is true:
     - `removed` has 10 or more files
     - `removed` has at least half as many files as `files` in `rag_stats()`
     - a `.noory/rag.bak-*` folder exists: `/rag:rag-import` made it, and a snapshot does not contain the source files, so missing files are normal there
     - the user said no to this question before
   - On no, skip this step.

4. **Handle additions/changes**: iterate the `added + changed` list. For each file:

   a. Read the file content with the Read tool, PDFs included. No rag tool extracts PDF text; if the host cannot open PDFs, use the `pypdf` package in the plugin's server environment (`uv run --project <plugin root>/server python`). If it's too large, process it partially.
      - If it's an **image file** (png/jpg/jpeg/gif/webp): open the image with Read and **generate descriptive text of what it contains** — the composition/relations of a diagram, the items/figures of a chart, the UI/text of a screenshot, the characters of a scanned document, etc. — writing out the **searchable content** as prose. Treat this description as that file's "body" and apply b·c·d below to it just like text. Mark the generated chunks with `meta.source_type = "image"` to indicate their image origin (used by the search output). (rag has zero external keys — description generation is done directly by the current session.)

   b. **Chunking (the active AI session)**: split by semantic units. Guidelines:
      - Markdown: prefer H2/H3 heading boundaries; keep code blocks and tables whole
      - Plain text/PDF: paragraph boundaries, topic-shift points
      - Target 400 tokens per chunk, 800 tokens max, 100 tokens min
      - If there is a heading, preserve it in `meta.section`

   c. **Entity extraction (the active AI session)**: identify the following from the chunk text
      - libraries · services · tools · systems (type: `library`)
      - core concepts · patterns · terms (type: `concept`)
      - people · teams · organizations (type: `actor`)
      - files/modules/endpoints (type: `module`)
      Each entity: `id` (kebab-case stable identifier), `name` (original notation), `type`, `chunk_indices` (array of the chunk indices where it appeared).

   d. **Relation extraction (the active AI session)**: for entity pairs that co-occur in the same chunk or are explicitly connected in the body, make `{src_id, dst_id, type, weight}`. `type` examples: `USES`, `DEPENDS_ON`, `EXTENDS`, `RELATED_TO`. `weight` is the occurrence count or confidence.

   d2. **Contradiction handling (conflict = user's judgment)**: if you find **contradicting facts** (conflicting values / definitions / states) across chunks for the same entity, **do not automatically pick one**. Present both bits of evidence to the user and ask "which is the truth", and reflect only the confirmed fact in the index (exclude the rest or mark it as 'dissent'). This is a point where human judgment intervenes — do not silently overwrite.

   e. **Store**: `rag_upsert_chunks(file=<path as in the diff>, chunks=[{text, meta}], entities=[{id, name, type, chunk_indices}], relations=[{src_id, dst_id, type, weight}])`.

5. **Progress log**: report progress in one line every 5–10 files ("12/45 indexed, …").

6. **Summary output**:
   ```
   ✅ reindex complete
      added:   N1
      changed: N2
      removed: N3
      total chunks: …, entities: …  (result of the rag_stats call)
   ```

## When there's too much at once

If it exceeds 100 files, confirm with the user "Split into batches (recommended)? Or process all at once?" If batches are chosen, process 50 at a time with intermediate reporting.

## Error handling

- If one file fails during processing, continue with the rest. Report the failure list at the end.
- If `rag_upsert_chunks` answers `missing field …` → correct the field names as in step 4e and call it again. On any other error, show it and skip that file.
