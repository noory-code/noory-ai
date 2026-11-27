---
id: W-00000438
title: stage-orchestrate 스킬의 이름을 stage-orchestra 로 바꾼다
kind: chore
venue: codex
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000438
promotion: not_applicable
review: not_required
scope: stage/skills,stage/scripts/tests,stage/operations,stage/docs/BLUEPRINT.md,stage/README.md,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000438 stage-orchestrate 스킬의 이름을 stage-orchestra 로 바꾼다

## Purpose

PO 역할을 주는 스킬을 stage-orchestrate 대신 stage-orchestra 라는 이름으로 부른다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- stage-orchestra 라는 이름으로 스킬이 불리고 stage-orchestrate 라는 이름의 스킬은 없다
- 이미 낸 버전의 CHANGELOG 항목과 .stage 기록 밖에는 stage-orchestrate 라는 글자가 남지 않는다

## Next action


## Related truth


## Sessions


## Progress


## Verification

- Checks at close 2026-11-28: 2 passed — `python3 -m unittest discover -s stage/scripts/tests -p test_orchestra_skill.py -q`; `python3 -m unittest discover -s stage/hooks/tests -q`
- Load at close 2026-11-28: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
