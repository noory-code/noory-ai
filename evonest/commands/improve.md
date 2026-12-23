---
description: Run evonest improve — pick a proposal and execute it (no Observe/Plan phases). Use --all to batch-process every pending proposal.
argument-hint: "[project path] [proposal filename] [--all]"
---

Run **evonest improve** on the target project using the `evonest_improve` MCP tool.

The tool is **synchronous** — it blocks until the full cycle (Execute → Verify → commit) completes before returning.

Determine the project path:
- If the user specifies a path, use that.
- If the user says "evonest" or no path given and cwd is inside the noory-ai monorepo, use the absolute path of the `evonest/` package directory.
- If the user says "distill" and a sibling checkout exists at
  `../novel-ai/plugins/distill/`, use its absolute path.
- If the user says "distill" and that sibling checkout does not exist, ask for
  the Distill project path instead of guessing another location.
- Never use the monorepo root as the project path.

Call `evonest_improve` with:
- `project`: absolute path to the target project
- `proposal_id`: bare filename of the proposal to execute (e.g. `security-auditor-shell-injection-risk-103000.md`).
  If the user did not specify one, omit it — evonest will auto-select by priority (high first) then age (oldest first).
- `all`: set to `True` if the user passed `--all` — executes every pending proposal once. One whose
  changes fail verification is reverted and stays pending; the answer lists those.

After the tool returns, summarize:
- Which proposal(s) were executed
- Which files were changed
- Whether the changes were committed or a PR was opened
- If no proposals exist, suggest running `/evonest:analyze` first
