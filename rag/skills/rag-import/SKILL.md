---
name: rag-import
description: Apply a snapshot tarball sent by a colleague to the current project's `.noory/rag/`. Auto-verifies compatibility. Example utterances "load the rag snapshot …", "rag-import ~/foo.tar.gz", "get the team index".
user-invocable: true
metadata:
  type: action
  version: v1.0.0
  plugin_version: "0.3.0"
---

# rag-import — snapshot restore

> Before executing this workflow, read and apply `../HOST_CONTRACT.md`.

## Steps

1. **Input path**: extract the tarball path from the user's utterance. If absent, the host question tool. A relative path is taken from the project root. Confirm it exists.

2. **Pre-backup notice**: if the current `.noory/rag/` is not empty, confirm "The existing index and settings.json will be backed up to `.noory/rag.bak-<ts>/` then replaced. raw/, probes and feedback stay as they are. Proceed?".

3. **Call**: `rag_import(in_path=<path>, mode="replace")`.
   - If the response is `ok=false`, show the error message (embedding model/dimension/version mismatch, etc.) to the user as-is. Coping guidance:
     - dim mismatch: set settings.embedding.dim to the snapshot dimension and import again right away (the `warning` about old vectors does not apply, because the import replaces them), or import in a new project
     - model mismatch: the snapshot was made with a different embedding model, so it is incompatible
     - plugin_version major mismatch: the plugin version gap is too large

4. **Result output**:
   ```
   ✅ rag-import complete
      from:        <in_path>
      embedding:   <model> (dim <N>)
      restored stats: files M, chunks N, entities P, ...
      backup:      .noory/rag.bak-<ts>/ (deletable if not needed)
   ```
   The response does not name the backup: show the newest `.noory/rag.bak-*` folder. If there was no index and no settings.json before the import, no backup was made, so leave that line out.

5. **gitignore**: if the project is a git repository and `.noory/rag/` is not ignored (a project where `/rag:init-rag` never ran), offer to add it to `.gitignore`. The index holds the text of the documents.

6. **Next step**: a snapshot does not contain the source files. Call `rag_diff_files()`:
   - `removed` is not empty → those files are in the imported index but not in this project. Tell the user: "Search works now. N source files are not on this machine. Do not run `/rag:rag-reindex` until you have placed them at the same paths: it deletes missing files from the index."
   - `removed` is empty and `added` or `changed` is not → suggest `/rag:rag-reindex`.

## Safeguards

- v0.1 supports only `mode="replace"`. merge is under review for v0.1.1 — if the user requests merge, guide them with a refusal message.
- Backup is automatic. Always back up unless the user explicitly says "without backup".
