---
id: W-00000461
title: 검사 명령이 있는 카드는 닫기 리뷰어가 한 기준도 실행하지 않으면 닫히지 않는다
kind: development
venue: claude
environment: cloud
milestone: M-00000006
autonomous: false
acceptance: []
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/skills/stage-retrospective,stage/operations,stage/scripts,stage/CHANGELOG.md,.stage/settings.json,stage/templates
promotes:
decision_refs:
---

# W-00000461 검사 명령이 있는 카드는 닫기 리뷰어가 한 기준도 실행하지 않으면 닫히지 않는다

## Purpose

M-00000006 의 완료 기준 '닫기 리뷰어가 카드의 검사를 직접 실행하지 못하면 리뷰가 통과하지 않고' 가 서게, 검사를 하나도 실행하지 않은 닫기 리뷰가 승인으로 통과하는 길을 막는다

## Actions


## User value


## Scope

### Included

- 지금의 계약: 리뷰어가 스스로 `unable` 이라 적은 기준만 FAIL 이 된다(`stage/skills/stage-retrospective/close_work.py:376`). 실행하지 않고 `read` 라 적은 기준은 통과한다.
- 바닥을 넣는 조건은 이미 정해져 있었다: `.stage/research/review-judgment/measurement.md` 의 "넣는 쪽으로 바꿀 관측: 검사 명령이 있는 카드의 닫기 리뷰 줄에 `ran` 이 하나도 없는 승인이 한 번 나옵니다."
- 그 조건이 섰다: W-00000442 는 `acceptance` 에 `python3 stage/scripts/audit_stage.py --project-root .` 가 있었고 `- Review at close 2026-12-03 by claude_review_companion: approved (1 PASS read, 2 PASS read, 3 PASS read)` 로 승인됐다(`.stage/official/work/archive/items/W-00000442/_story.md:8,88`).
- 같은 문서가 넣을 때 정할 것으로 남긴 질문: "실행이 필요한 기준이 있는 카드"를 무엇으로 가릴지. `acceptance` 로 가리면 `audit_stage.py` 하나가 검사인 설계 카드도 뜻 없는 실행을 하게 된다. 맡은 세션이 선택지와 추천을 PO 세션에 보낸다.

### Excluded


## Risks


## Success criteria

- 검사 명령이 있는 카드에서 리뷰어가 어느 기준도 ran 으로 판정하지 않은 승인은 닫기를 통과하지 못한다
- 검사 명령이 없는 카드, 그리고 카드에 기록된 확인(- Checked, - User verdict, - Observed)으로 read 통과한 기준의 지금 판정은 바뀌지 않는다

## Next action

## Related truth

## Sessions

## Progress

## Verification
