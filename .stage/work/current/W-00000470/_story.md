---
id: W-00000470
title: 범위를 넘을 때 붙는 목적 줄을 훅에서 뺀다 (B1)
kind: fix
venue: claude
environment: cloud
milestone: M-00000006
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/hooks/tests -q"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/hooks/stage_guard.py,stage/hooks/tests/test_stage_guard.py,stage/hooks/README.md,stage/operations/hooks.md,stage/CHANGELOG.md,.stage/research/claude-fit,.stage/decisions/pending/DE-00000120.md
promotes:
decision_refs: DE-00000120
---

# W-00000470 범위를 넘을 때 붙는 목적 줄을 훅에서 뺀다 (B1)

## Purpose

범위를 넘은 허용 호출에는 범위와 넘은 경로만 남기고 목적 줄은 붙이지 않는다(사용자가 2026-12-21 에 고름: "목적 줄만 빼기")

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- 범위를 넘은 허용 호출의 문맥에 테마·마일스톤·카드 목적 줄이 없고, 범위 줄과 넘은 경로와 보고하라는 줄은 남는다
- 거부된 호출은 지금처럼 목적 줄을 붙인다

## Next action


## Related truth


## Sessions


## Progress

- 2026-12-21 클라우드 세션이 카드를 등록하고 DE-00000120 을 적었다. 번호 W-00000470 과 DE-00000120 은 원격 예약 push 가 거부되어(`not reserved on the remote`) 받아 온 브랜치만 보고 골랐다. 훅이 허용된 범위 넘음에는 목적 줄을 만들지 않게 고쳤다. 고치기 전에 바꾼 시험 4개가 실패했고 고친 뒤 hooks 506개, scripts 1133개가 통과했다. `.stage/decisions/index.md` 는 `refresh_decision_index.py` 가 다시 만들어서 범위 밖이지만 바뀌었다. 닫기 리뷰와 회고는 아직이다.


## Verification
