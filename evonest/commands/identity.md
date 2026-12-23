---
description: Draft the project description Evonest works from (identity.md) again, and show it before replacing the current one.
argument-hint: "[project path]"
---

Re-draft the project's `.noory/evonest/identity.md` using the `evonest_identity_refresh` MCP tool.

Steps:
1. Call `evonest_identity_refresh` with `project` set to the absolute path the user gave. Without one,
   use the nearest directory that holds `.noory/evonest/` (or the older `.evonest/`), from the current
   one upward. If there is none, ask whether to set up Evonest in the current project directory; if
   yes, call `evonest_init` with `path` (it drafts the file), show the draft, or pass on that it is the blank
   template when the answer says so, and stop.
2. The tool returns `{"current": "...", "draft": "..."}` — show both to the user side by side.
3. Ask the user: "Update identity.md with the new draft? [y/N]"
4. If yes: call `evonest_identity` with `project` and `content` set to the draft text.
5. If no: inform the user that no changes were made.
