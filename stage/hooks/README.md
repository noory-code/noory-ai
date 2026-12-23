# Stage Hooks

This directory owns the hooks that apply Stage principles at execution time.

## Hooks

- `SessionStart`: injects Stage's standing rules and an index derived from the records, at most 10,000 characters together. The rules are one line each (`stage_context.standing_rule_lines`): the lifecycle with where the record map and the principles are, the two write gates, the inline-interpreter refusal, and, when the project declares them, venue routing and the document language. A rule that a refusal, a skill, or an operations document already states is named there, not repeated, because the rules and the index share the limit (W-00000417). (DE-00000100; `stage_memory_index.py`, and `operations/cloud-execution.md`, "Session index", for what the index carries and the order in which it is shortened). The index never carries a record's body. It holds — every open observation (`state/observations/`) as one line carrying its title and days open, active work, review candidates, an inventory of host-project instructions (`CLAUDE.md`, `AGENTS.md`, `.claude/rules|skills`, …) with a use-and-challenge directive, the newest 3 open questions (`state/questions/`), planned records with `status: selected`, the most recent session handoff, every binding decision as its id and title (newest first), and the rule candidates marked `proposed: promote`, with one line that counts the other candidates — and prunes stale question-ack markers. Over the limit, the listed rule candidates go first, from the end of their list (the line that counts the unlisted candidates stays), then decision titles from the oldest, and each block leaves one line that says how many were left out and where to read them; what the session is doing now is never shortened. The observation list is complete by contract: any count or character cap drops its newest end, which is where the problem written down yesterday lives. Only when the lines that are never shortened exceed the whole limit by themselves is the end of the text cut, and its last line says so. Snippets still read under a character cap say how many lines they are hiding. The context also states the inline-interpreter rule (the `Inline interpreter` row under "Every gate, and what to do when one fires") in one line, so a session reads it before a call is refused rather than from the denial.
- `PreToolUse`: blocks `.stage` deletion, governed-file modification when no work is active, and official artifact modification without a promotion intent. When a call is denied it appends the selected active hierarchy's one-sentence purposes and the leaf scope; when an allowed write leaves the leaf scope it appends the scope and the crossed paths only (DE-00000120). Matches every tool (`*`): names outside the built-in and settings-registered write sets remain ungated, but still receive purpose context.
  For a Claude Code `Agent` call in a project that declares `model_tiers`
  (`docs/SCHEMA_V5.md` → `Model and effort tiers`), `stage_agent_tier.py` fills a missing `model`
  or `effort` from the current card's tier through `updatedInput` (all original keys kept) and
  denies a model costlier than that tier unless the `description` carries
  `[over-tier: <reason>]`. The current cards are the driver's `STAGE_WORK_ITEM_PATH` card or every
  open leaf with a `tier:`; the costliest of their tiers is the ceiling, and a value is filled only
  when they share one tier.
- `PostToolUse`: completes two-phase intent reservations after the tool actually ran (never blocks).
  After an `Agent` call (finished or launched in the background) it appends an `agent_requested`
  record — the subagent's id, requested model and effort, and any over-tier reason — to
  `.stage/.runtime/model-usage/<session_id>.jsonl`; an allowed over-tier call also adds an
  `over_tier_allowed` record at PreToolUse.
- `SubagentStop`: when any subagent stops, foreground or background, appends an `agent_finished`
  record with the model and effort it actually ran with (effort from the event's `effort.level`,
  model from the subagent's own transcript) to the same file. It never blocks, and does nothing
  without `model_tiers` and a tiered current card.
- `Stop`: writes `.stage/.runtime/sessions/<session_id>.md`.

## Every gate, and what to do when one fires

Fifteen checks can deny a call. You learn one exists by hitting it, so here they all are. Each row
names what it protects and the move that clears it — the message itself carries the same move, and
a row whose message does not is a defect in the message, not in this table.

| Gate | Protects | Fires when | Clears by |
|---|---|---|---|
| Registration | work having a purpose | a governed file is written with no open work item | registering one — `stage-work`, or `skills/stage-work/register_work.py` |
| Commit | the same, at commit time | governed paths are committed with no open item, or an item's own verification, retrospective, or promotion is unfinished | the same, or finishing the named item |
| Promotion intent | official truth changing unwitnessed | `.stage/official/` is written without a matching pending intent | `stage-retrospective`, then `scripts/promote_intent.py` |
| Closure revalidation | a milestone closure's frozen card list | a closure record is promoted while a card in its basis drifted | restoring the card, or a reopen decision |
| Re-attribution | the same list, at write time | a frozen card's `milestone:` changes | a decided reopen decision that supersedes the closure |
| Hierarchy | the parent/child tree | the parent is unknown, is the item itself, or is already finalized | naming an existing open parent, or registering at top level |
| Enum validity | status fields meaning one thing | a work field carries a value outside its set | using one of the values the message lists |
| Schema version | the project and plugin agreeing | the project is behind the enforced schema | `stage-migrate` |
| Migration marker | one migration at a time | a migration is mid-flight | letting its owner finish, or the `stage-migrate` abort path |
| Settings integrity | knowing what is governed at all | `.stage/settings.json` is unreadable or malformed | repairing that file first |
| `.stage` deletion | the whole record | a recursive delete would take `.stage` or an ancestor | deleting only the specific files |
| Retired roots | one location per record | a write targets a schema-v3 root | the v4 path the message names |
| Script suffix | running on every host | an OS-specific executable lands inside `.stage` | Python or Markdown instead |
| Inline interpreter | the gates being able to see the write | inline code (`python -c`, a heredoc) names `.stage` | Write/Edit, or a named script file |
| Model tier | subagents running at the card's cost | an `Agent` call names a model costlier than the current card tier, or lacks model or effort while open cards differ in tier | a model at or below the tier, `[over-tier: <reason>]` in the description, or explicit model and effort |

Two of these are one check reached two ways: registration and re-attribution each run once for
write tools and once for shell commands. They are listed once because the fix is the same.

One more check denies without being a write gate. Asking the human (`AskUserQuestion`,
`request_user_input`) is denied **once per question**, with a reminder to derive the answer from
the work's purpose and the canon principles first. Asking again passes — it exists to make you
re-read, not to stop you.

## Blocking criteria

- Deleting `.stage` entirely is forbidden — recursive `rm`/`rmdir`/`Remove-Item` and `find .stage -delete`/`-exec rm` are all blocked, including behind find's pre-path traversal options (`find -L .stage -delete`) and the `--` end-of-options separator. A recursive delete rooted at an ancestor of `.stage` (`rm -rf .`, `find . -delete`) is denied even when a find filter is present — the hook does not evaluate find expressions, so scope destructive sweeps below `.stage`'s branch (e.g. `find src -name '*.pyc' -delete`). Write targets are resolved through existing symlinks and `..` first, so an aliased path cannot dodge classification.
- `.stage/official/` modification is allowed only when a pending intent in `.stage/.runtime/intents/<work-item>.json` points at the target paths and a completed work item, and the target paths are declared in that item's `promotes` (or, for archive intents, match the item's own ID and `retrospective_ref`).
- Governed-file modification is denied only when no open work item exists in `work/current/`. A target outside the selected leaf's scope passes and is reported in the purpose context; scope is a signal, not an authorization boundary. Governance is broad by default — nearly all workspace files except `.stage/`, `.git/`, and `.discuss/` — and is adjusted per project via `.stage/settings.json` exclusions.
- Work item hierarchy is enforced at write time: unknown parents, self-parents, and opening a child under a finalized parent are denied.
- The question tool (`AskUserQuestion` on Claude, `request_user_input` on Codex) gets a once-per-question reminder to derive the answer from the work purpose and canon principles first; re-asking passes.
- A call that carries a signal gets non-blocking context when active work exists; a clean allowed call gets none. An allowed call that leaves the leaf scope gets the scope, the instruction to report the crossing, and the crossed paths, without purpose sentences (DE-00000120). A denied call keeps its original reason and appends the scope lines followed by the live theme, milestone, epic, story, and action purpose first sentences in hierarchy order, leaving the current action purpose last.
- Intermediate commits are allowed. For staged files, same-command `git add` targets, `git commit
  -a` changes, and commit pathspecs, the commit gate requires at least one open work item and still
  blocks a target owned by a completed item whose verification, retrospective, or promotion is
  unfinished. An open item's scope is not commit authorization: an outside-scope target passes and
  is reported in the purpose context.
- A commit that concludes a merge passes the commit gate with no open work item: a `git commit` run
  while `MERGE_HEAD` exists, in a shell command whose other git subcommands leave the merge in
  progress, and `git merge --continue`. The conditions are in `operations/hooks.md`, "Commit gate".
- OS-specific executable scripts are not allowed inside `.stage`.

## Runtime concurrency

`.stage/.runtime/` is multi-session by construction — several Claude/Codex sessions can share one `.stage` without clobbering each other:

- `intents/<work-item>--<basename>-<digest>.json` — one pending intent per (work item, entry-canonical workspace-relative path), so consuming an authorization is an atomic **rename reservation** (`intent.json` → `intent.json.claim-<id>`): the session that wins the rename proceeds, a concurrent session whose rename fails is denied rather than riding the same one-shot authorization (the claim is HELD through tool execution: PostToolUse completes it, and a claim whose post never arrives — crash, rejected permission — is restored to a pending intent after ten minutes rather than burning the authorization). No shared-file rewrite, hence no lost-update race. The filename embeds the target basename plus a 10-hex digest of the full path (bounded length, deterministic replant). The promotion gate requires every targeted path to be covered by exactly one pending intent — zero coverage or more than one candidate per path denies (fail closed on ambiguity) — and validates all involved intents before reserving any. Legacy single-slot and multi-path intent files are split into this layout on first read (originals kept unless every replacement persisted); `session-summary.md` migrates to `sessions/legacy.md` (or a numbered slot if that is taken, never dropping a handoff).
- `sessions/<session_id>.md` — one Stop handoff per session; SessionStart injects the most recent handoff, plus any others sharing its mtime (two sessions can Stop in the same coarse-resolution tick), and Stop prunes to the newest 5. The just-written summary is pinned, and files younger than a day are never pruned (under cross-host clock skew the cap is soft for at most a day rather than losing a live session's handoff).
- `question-ack/<session_id>` — the question-gate reminder marker is per session; SessionStart removes markers older than a day (abandoned sessions).

Hooks reach these folders only through `stage_runtime_paths.py`. A folder is used when `.stage/.runtime/` and the folder itself are real folders, and a file when it is a regular file; a link (a symlink, or a junction on Windows) is refused, so a hook never reads, writes, or deletes behind one. A refused path turns off that one feature and nothing else: Stop says which path kept the summary from being saved, the promotion gate names the path in its denial, and the question reminder and the model-usage record are skipped. `.stage` itself may be a link. One that stays inside the project is followed; one that leaves the project is followed when git does not track it, and refused when git tracks it or cannot answer. Outside a git checkout, a `.stage` link out of the project is followed.

The session dimension comes from the `session_id` field both hosts send in hook stdin; a payload without it falls back to a shared `default` slot.

## Limits

Shell write detection is best-effort. The default detection targets are output redirects, `cp`/`mv` destinations, `tee` targets, and `sed -i` files, plus file-delete operands of `rm`/`del`/`erase`/`Remove-Item`/`ri` — deleting a governed file is a governed modification. Both write and delete operands are anchored at the tracked effective cwd, which starts at the payload `cwd` when it names an existing folder and at the workspace root otherwise (a preceding `cd` rebases them; any possible anchor may deny, fail closed), redirect targets are extracted from the token stream (a quoted `>` inside a word is data, not a redirect; fd duplications like `2>&1` are not file writes), and `--` ends option parsing. Unexpanded globs and variables pass through as literals, and `rmdir` (empty directories only) is not extracted — best-effort. File writes inside inline interpreters are outside the detection range.

The delete gate tokenizes the whole command with shell control operators (`;`, `&`, `&&`, `|`, `||`, unquoted newlines) as their own tokens — quoting is honored, line continuations are spliced, heredoc bodies are dropped, and a find `-exec … \;` terminator stays inside its find group. It tracks the effective cwd across `cd`/`pushd`/`popd`/`cd -` (with a directory stack and OLDPWD) as a SET of possible directories — a conditionally executed, backgrounded, or pipeline-fed cd unions its state with the prior one, a failed cd (missing directory, multi-operand error, unknown option) keeps the caller's cwd, and the gate denies if ANY possible cwd would remove the Stage tree (fail closed). The write and delete target lists (registration gate and scope report, not this delete gate) refine the same tracking in two ways: a leading `$NAME`/`${NAME}` in a `cd`/`pushd`/`mkdir` operand is expanded from a same-command assignment or the hook's environment, and a cd joined only by `&&` counts as taken for the rest of its chain, with the pre-cd directories added back when the chain ends or meets `||`/`|`/`&`. This models an honest actor's shell, not an adversary: cwd changes inside `eval`, command substitution, `env -C`, or an explicit subshell `(cd x; …)` are not evaluated, and a governance root the operator deliberately sabotages is out of scope (see the closing paragraph).

Coverage is deliberately scoped to what an honest actor would plausibly type. Detection resolves the common shell forms above; a set of rarely-hand-typed constructs is left as documented best-effort rather than chased into a full shell-parser reimplementation: `cd -P` physical mode (only logical `cd -L` is modelled), indexed directory-stack ops with a non-zero index (`pushd +N`/`popd +N`), and find whose traversal mode or destructive action is spelled through another predicate's operand (`find … -name -P …`, a file literally named `-delete`). These do not arise from an accidental or shortcut `.stage` deletion, which is the harness's protection target. (External-process wrappers that cannot run the `cd` builtin — `nohup`, `nice`, `time` — are not peeled, so their apparent `cd` is a no-op and a following relative delete stays anchored at the caller, which is the correct fail-closed behavior.)

Write-target extraction reads `path`/`file`-keyed input fields plus `apply_patch` file headers. A hypothetical host alias that carries its write target under a different key (e.g. `target`, `uri`) would pass the gates unexamined — no documented Claude/Codex tool does this.

Gating is keyed on tool NAMES: a file-writing tool whose name is outside the built-in allowlist — typically an MCP server tool such as `mcp__filesystem__write_file` — bypasses every gate, silently. Projects that use such tools register the exact names in `.stage/settings.json` `extra_write_tools`; registered names are classified as write tools before the unknown-name early allow, so the registration, promotion, hierarchy, and governance gates apply (targets are matched entry-canonically, like `apply_patch`). Shape-based auto-detection (any payload with path+content) was considered and rejected: it would deny non-file tools that happen to carry those fields. When `settings.json` is unreadable, the registered names cannot be read back — those tools fall back to this ungated default until the file is repaired, while built-in tools stay behind the governance fail-closed deny.

A pending intent is a path-scoped capability: once planted, any session may perform the matching `official` write, and the hook cannot attribute the write to a specific work item (hook stdin carries no work-item context). This is unchanged from the single-slot design; the binding (completed item + declared `promotes`/archive filename) plus the ambiguity deny above are the enforced surface.

An archive intent may authorize the shared `official/work/archive/index.md` alongside the item and retrospective moves. Like every intent-authorized official write, the authorization is path-scoped, not content-scoped — a write that damages other rows is not prevented at the gate; the audit detects it afterwards (every archived item without its index row is an ARCHIVE001 error).

Intent consumption is two-phase. The promotion gate validates last (a call denied by the registration, hierarchy, governance, or commit gate never burns the authorization) and reserves by renaming the intent to a claim; the claim is held through tool execution, and PostToolUse — measured as delivered on both hosts, with the tool's response attached — completes it. A claim whose post never arrives (tool crash, rejected permission prompt, a host or an unregistered extra tool that fires no post) is restored to a pending intent after ten minutes by any later hook evaluation, so a failed run recovers on retry without re-planting; re-issuing early is still one command — `scripts/promote_intent.py --work-item <id> --path <path>`. Restore never duplicates an authorization: a re-planted intent under the original name wins and the stale claim is dropped.

Write targets are classified by the union of three forms — resolved-canonical (symlink parents + `..`, leaf included), entry-canonical (parents resolved, leaf kept as named), and lexical — so a symlink or `..` cannot re-enter `.stage` unseen, a symlink whose leaf sits in `.stage/official` still hits the promotion gate, and a governed symlink *entry* (`src/link`) whose target is outside stays registration-gated when it is unlinked or replaced. The resolved (leaf-dereferenced) form participates only in fail-closed directions — detection and governance INCLUSION — never in authorization or exemption: exact-entry authorizations (a work item's `promotes`, pending intents, archive filenames) and scope matching compare the entry-canonical form, so a grant or scope for one leaf never covers a sibling symlink aliasing the same target, and configured governance exclusions win on the entry/lexical forms only (structural `.stage`/`.git`/`.discuss` exclusions win on any form). find's `-H`/`-L`/`-follow` modes drop the link-only exemption for symlink roots (the tool traverses the link); a destructive find whose TRAVERSAL escapes through a symlink deeper inside a non-`.stage` root remains undetectable without walking the filesystem — same best-effort boundary as shell write detection. The remaining seam is a workspace that adversarially symlinks its own `.stage` root at a degenerate location (`.stage -> .`); the harness protects an honest actor from accidental/shortcut bypass, not a governance root the operator has deliberately sabotaged.

Governance settings are fail-closed: when `.stage/settings.json` exists but is unreadable or malformed, writes outside `.stage/` are denied until the file is repaired (repairing `.stage/settings.json` itself stays allowed).

`apply_patch` payloads are parsed for `*** Add/Update/Delete File:` and `*** Move to:` targets, so patch-body paths pass through the registration and promotion gates like any other write.

## Host contract

Claude Code and Codex consume `hooks/hooks.json` (Claude hook schema) and send Claude-compatible JSON on stdin (`tool_name`, `tool_input`, `cwd`, `hook_event_name`). Antigravity loads plugin-root `hooks.json` and routes through `hooks/agy_adapter.py` into the same `stage_guard.py` core. Host differences the hook absorbs:

| Concern | Claude | Codex | Antigravity (`agy_adapter.py`) |
|---|---|---|---|
| Hook config | `hooks/hooks.json` | same (auto-discovered) | plugin-root `hooks.json` (`"stage-guard"` group) |
| File edits | `Write`/`Edit`/`MultiEdit` with `file_path` | `apply_patch` with `tool_input.command` = patch body | `write_to_file`/`write_file` → `Write`, `edit_file`/`replace_file_content`/`multi_replace_file_content`/`sed_file` → `Edit`, `notebook_edit` → `NotebookEdit` (`TargetFile`/`Path`/`NotebookPath` → `file_path`) |
| Other write tools (MCP, host-specific) | registered per project via `settings.json` `extra_write_tools` (§Limits) | same | same (forwarded with `Path`/`TargetFile` copied to `file_path`) |
| Shell | `Bash` with `command` | `Bash` (canonical name) with `command` | `run_command` (`CommandLine` → `Bash` `command`) |
| Question tool | `AskUserQuestion` | `request_user_input` | `ask_question` → `AskUserQuestion` |
| Purpose context | `PreToolUse` `additionalContext` on boundary/deny | same | `PreInvocation` `injectSteps` (`systemMessage`) + `PreToolUse` `deny.reason` |
| PostToolUse | delivered after the tool ran (completes two-phase intent claims) | same — measured on 0.144.0 (`tool_response`, `tool_use_id` included) | same (`toolCall.id` → `tool_use_id`), returns `{}` |
| SubagentStop | records actual subagent model/effort | same | unsupported in Antigravity (no-op) |
| Workspace root | `CLAUDE_PROJECT_DIR` env | no env var — hook cwd and payload `cwd` are the workspace | `payload.cwd` or `workspacePaths[0]` |
| Session slot | `session_id` | same | `conversationId` → `session_id` |
| Allow output | exit 0 with empty stdout = no opinion; an allowed scope crossing sends a one-line `systemMessage` to the user and `hookSpecificOutput.additionalContext` to Claude, without a permission decision (an explicit `allow` would bypass permission prompts entirely) | same; `systemMessage` is a UI warning and `additionalContext` is added to the model context (an explicit `permissionDecision: "allow"` without `updatedInput` is rejected as unsupported output) | `{"decision": "allow"}` (Antigravity denies when `PreToolUse` returns `{}`) |
| Deny output | `hookSpecificOutput.permissionDecision: "deny"` + reason | same | `{"decision": "deny", "reason": ...}` |
| Stop output | `systemMessage` only | same (`decision` is accepted only as the literal `"block"`) | `{}` after saving `.stage/.runtime/sessions/<conversationId>.md` |

### Codex hook trust

Codex executes plugin hooks only after they are trusted once in the interactive TUI (`/hooks`); trust persists as `[hooks.state.*] trusted_hash` entries in `~/.codex/config.toml`. Until then hooks are discovered but silently excluded — including in `codex exec` — so Stage enforcement on Codex requires the one-time trust approval after `codex plugin add stage`.

## Portability

The hook body uses only the Python standard library. Each `hooks.json` command selects the interpreter by host — `python` when `OS` is `Windows_NT`, `python3` everywhere else — so the hook and its tests must run on whatever Python that name resolves to — annotations stay lazy via `from __future__ import annotations` (verified on system Python 3.9.6). The selector is POSIX shell: Claude Code runs it in Git Bash on Windows, and a Windows host that runs hooks in PowerShell cannot start it.
