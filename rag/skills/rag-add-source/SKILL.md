---
name: rag-add-source
description: Add a folder or file of documents to the rag index — registers it as a source in settings.json and indexes it right away. The files stay where they are. Utterance examples "rag add source docs/", "rag-add-source notes/", "register wiki/ in rag".
user-invocable: true
metadata:
  type: action
  version: v1.0.0
  plugin_version: "0.3.0"
---

# rag-add-source — add a source

> Before executing this workflow, read and apply `../HOST_CONTRACT.md`.

## Steps

1. **Precondition check**: call `rag_get_settings`. If absent, guide to `/rag:init-rag` and stop.

2. **Path parsing**: extract the path (or a single file) from the user's utterance.
   - Store it relative to the project root with `/` separators (`docs/api/`, not `./docs/api`, `docs\api` or an absolute path). `/rag:rag-remove-source` compares it with the indexed paths, which have that form.
   - `.` (the whole project) also walks `node_modules/`, `.git/` and other hidden folders. Suggest a narrower folder, or add `exclude` patterns such as `**/node_modules/**` and `.git/**`.
   - For a directory, `recursive: true`; for a single file, `recursive` is ignored
   - If it does not exist, say so and ask whether to create it or stop.

3. **include/exclude**: default is `["**/*.md", "**/*.mdx", "**/*.txt", "**/*.pdf", "**/*.png", "**/*.jpg", "**/*.jpeg", "**/*.gif", "**/*.webp"]`.
   Patterns are matched against the path inside the source, ignoring case. For a single file they are matched against its name, so a file such as `LICENSE` needs `include: ["LICENSE"]`; with the default it is skipped without a message.
   If the user gives a hint like "code too", "ts/js", "py", expand accordingly.
   Confirm once with the host question tool:
   - Markdown·text·PDF·image (default)
   - Include code too (`**/*.py`, `**/*.ts`, …)
   - User-specified

4. **Duplicate check**: if the same path already exists in the current settings.sources, ask whether to update that entry before proceeding.

5. **Update settings**: take the `rag_get_settings` result, add/update the new entry in the sources array → `rag_set_settings(settings)`.

6. **Partial indexing**: call `rag_diff_files(source_path=<the path exactly as stored>)`. If N is more than a handful, first tell the user that this session will read N files in full, which counts toward their usage. Process only the resulting added/changed (same method as `/rag:rag-reindex` step 4).

7. **Result summary**:
   ```
   ✅ Source added: <path>
      include: ...
      Newly indexed: N files / N chunks
   ```

## Error handling

- If the path leaves the project root, reject it before step 5 (e.g., `../etc/`, or a link in the project that points outside it). A link that leads outside is skipped with a warning and never indexed; a path such as `../etc/` makes every later `rag_diff_files` call fail. If the user wants those files, have them copy the files into `.noory/rag/raw/`.
- If a glob pattern is too broad and matches 1000+ files, warn the user and confirm whether to proceed.
