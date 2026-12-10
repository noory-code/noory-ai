---
id: W-00000454
title: stage-orchestra 스킬 본문을 Antigravity 한도 24,000바이트 안으로 되돌린다
kind: fix
maintenance: true
venue: claude
environment: local-no-codex
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s tests -q"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/skills/stage-orchestra,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000454 stage-orchestra 스킬 본문을 Antigravity 한도 24,000바이트 안으로 되돌린다

## Purpose

stage-orchestra 스킬 본문이 release_commit 규칙을 더한 뒤 24,243바이트가 되어 Antigravity 한도 24,000바이트를 넘고 plugin-contracts 테스트가 실패한다

## Actions


## Scope

### Included

- `release_commit` 규칙 블록 아래의 이유를 적은 문단을 `sessions-guide.md` 로 옮긴다. 사용자가 2026-12-10 에 PO 세션에서 이 방법을 골랐다("네, 문단 옮기기").
- `stage/CHANGELOG.md` 의 Unreleased 항목이 규칙의 자리를 맞게 말한다.

### Excluded

- `release_commit` 규칙의 조건과 문장은 바꾸지 않는다.
- 한도까지 여유를 더 만들려고 스킬의 다른 절을 나누거나 옮기지 않는다. 그 일은 사용자가 따로 정한다.

## Success criteria

- 저장소 루트에서 `python3 -m unittest discover -s tests -q` 가 통과한다
- `release_commit` 규칙 블록이 `stage-orchestra` 의 SKILL.md 에 그대로 있고, 그 이유를 적은 문단은 `sessions-guide.md` 에 있다

## Sessions

- local_db924152-05bd-4b23-b677-752088ebf651 — pm — 2026-12-10 — opened from the index: not reported

## Progress

- 2026-12-10 PR #161 의 head 커밋 `04752c69` 에서 `plugin-contracts` 작업 5개가 실패했다. PO 세션이 저장소 루트에서 `python3 -m unittest discover -s tests -q` 를 실행해 같은 실패를 보았다. `test_antigravity_skill_bodies_fit_24kb_limit` 이 `stage-orchestra` 에서 `AssertionError: 24243 not less than or equal to 24000` 으로 실패한다. W-00000453 을 만든 PM 세션과 PO 세션은 `stage/` 아래의 테스트 두 벌만 실행했고 이 테스트는 실행하지 않았다.
- 2026-12-10 PM 세션 `local_db924152-05bd-4b23-b677-752088ebf651` 이 커밋 `ae0cb605`(브랜치 `claude/pm-w454`)를 보고했다. 성공 기준 두 가지를 모두 채웠다고 했다. 스킬 본문은 23,970바이트이고 한도까지 30바이트가 남는다고 했다. PM 세션은 `SKILL.md` 의 링크 문장에 이유가 있는 자리를 더했고(57바이트), 옮긴 문단을 `sessions-guide.md` 의 "Start a PM session" 아래에 절로 두었다. 후속 작업 후보는 적지 않았다.

## Verification
