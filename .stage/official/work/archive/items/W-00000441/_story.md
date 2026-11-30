---
id: W-00000441
title: Add open-board skill for launching Stage Board UI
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
retrospective_ref: R-00000441
promotion: not_applicable
review: not_required
scope: stage/skills/open-board/,stage/skills/README.md,stage/README.md,stage/CHANGELOG.md,stage/scripts/tests/test_stage_ui.py
promotes:
decision_refs:
---

# W-00000441 Add open-board skill for launching Stage Board UI

## Purpose

Give Antigravity, Claude Code, and Codex sessions a dedicated open-board skill to launch the Stage Kanban and Roadmap UI via MCP App or local --web server.

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- stage/skills/open-board/SKILL.md passes agy plugin validate (skills: 14, 0 errors, 0 skill-size warnings) and documents both open_stage_board MCP App and ui/server.py --web flows.
- Contract and unit tests verify the open-board skill and Stage audit passes with 0 errors.

## Next action


## Related truth


## Sessions


## Progress


## Verification

- Checks at close 2026-12-01: 2 passed — `python3 -m unittest discover -s tests -q`; `python3 -m unittest discover -s stage/scripts/tests -p test_stage_ui.py`
- Load at close 2026-12-01: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
