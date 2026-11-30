---
id: W-00000440
title: Add Stage Kanban and Roadmap MCP App UI
kind: development
venue: codex
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s tests -q"
  - "python3 -m unittest discover -s stage/scripts/tests -p test_stage_ui.py"
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000440
promotion: not_applicable
review: not_required
scope: stage/mcp_config.json,stage/ui/,stage/scripts/tests/test_stage_ui.py,stage/docs/BLUEPRINT.md,stage/README.md,stage/CHANGELOG.md,tests/test_plugin_contracts.py
promotes:
decision_refs:
---

# W-00000440 Add Stage Kanban and Roadmap MCP App UI

## Purpose

Provide a lightweight native Antigravity MCP App (with local --web fallback) that visualizes Stage roadmap, Kanban board with Waiting lane, 3-tier Epic/Story/Action hierarchy, drawers, archive, and audit health.

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- agy plugin validate --json ./stage exits 0 with zero errors and detects mcpServers: 1.
- MCP stdio server serves ui://stage/board.html, exposes only open_stage_board to models, hides app-only data/audit/record tools, and passes unit and plugin contract tests.

## Next action


## Related truth


## Sessions


## Progress


## Verification

- Checks at close 2026-11-30: 2 passed — `python3 -m unittest discover -s tests -q`; `python3 -m unittest discover -s stage/scripts/tests -p test_stage_ui.py`
- Load at close 2026-11-30: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
