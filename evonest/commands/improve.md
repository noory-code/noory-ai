---
description: Carry out one saved proposal, run your build and tests, and commit. --all does every pending proposal.
argument-hint: "[project path] [proposal filename] [--all]"
---

Run **evonest improve** on the target project using the `evonest_improve` MCP tool.

The tool is **synchronous** — it blocks until the full cycle (Execute → Verify → commit) completes before returning.
If the call ends without an answer (cancelled, timed out), the run still goes on: do not start another
one. Its result follows `evonest improve completed:` or `evonest improve failed:` in
`.noory/evonest/logs/current.log`.

Determine the project path:
- If the user gave a path, use its absolute path.
- Otherwise use the nearest directory that holds `.noory/evonest/` (or the older `.evonest/`), from
  the current one upward.
- If there is none, use the current project directory.

Call `evonest_improve` with:
- `project`: absolute path to the target project
- `proposal_id`: bare filename of the proposal to execute (e.g. `security-auditor-shell-injection-risk-103000.md`).
  If the user did not specify one, omit it — evonest will auto-select by priority (high first) then age (oldest first).
- `all`: set to `True` if the user passed `--all` — executes every pending proposal once. One whose
  changes fail verification is reverted and stays pending; the answer lists those.

After the tool returns, summarize:
- Which proposal(s) were executed
- Which files were changed
- Whether the changes were committed or a PR was opened, or why it failed
- Every line that starts with `Note:`, unchanged: it says what is left for the user to do, such as
  where a file of theirs is that could not be put back
- If no proposals exist or the project is not initialized, suggest running `/evonest:analyze` first
