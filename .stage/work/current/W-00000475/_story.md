---
id: W-00000475
title: Stage 0.72.0 을 릴리스하고 Stage 작업을 매듭짓는다
kind: release
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 stage/scripts/release_plugin.py stage --check-released"
  - "python3 -m unittest discover -s stage/hooks/tests -q"
  - "python3 -m unittest discover -s tests -q"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/CHANGELOG.md,stage/.claude-plugin,stage/.codex-plugin,stage/.antigravity-plugin
promotes:
decision_refs:
---

# W-00000475 Stage 0.72.0 을 릴리스하고 Stage 작업을 매듭짓는다

## Purpose

0.71.3 뒤에 Unreleased 에 쌓인 변경이 설치하는 사람에게 닿고, Stage 가 여기서 매듭지어진다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- stage/CHANGELOG.md 의 맨 위 릴리스와 매니페스트 셋(Claude, Codex, Antigravity)이 0.72.0 이고 Unreleased 는 비어 있다
- 설정이 빈 Claude Code 에 이 저장소를 마켓플레이스로 더해 stage 를 설치하면 claude plugin list 가 0.72.0 을 보여 주고, 설치된 그 폴더의 SessionStart 훅이 세션 시작 글을 낸다

## Next action


## Related truth


## Sessions


## Progress


## Verification
