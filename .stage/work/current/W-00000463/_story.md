---
id: W-00000463
title: 서브세션에 맡겨 닫은 카드에 맡긴 세션의 비용을 남긴다
kind: development
venue: claude
environment: cloud
milestone: M-00000006
autonomous: false
acceptance: []
status: active
verification: pending
retrospective: completed
retrospective_ref: R-00000463
promotion: pending
review: pending
scope: stage/skills/stage-orchestra,stage/operations,stage/scripts,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000112
---

# W-00000463 서브세션에 맡겨 닫은 카드에 맡긴 세션의 비용을 남긴다

## Purpose

M-00000006 의 완료 기준 '그 기준대로 맡긴 카드의 비용과 결과가 기록에 있다' 가 서게, PO 세션이 서브세션에 맡겨 닫는 카드마다 그 세션의 비용을 카드 기록에 남긴다

## Actions


## User value


## Scope

### Included

- 빈칸의 근거: M-00000006 점검(2026-12-12)에서 보관 카드를 'token/토큰/비용' 으로 찾으면 맡긴 카드의 비용을 적은 카드가 없다. W-00000402 의 결정 전 일화, W-00000400, W-00000414 만 나온다. 결과는 `- Load at close` 줄(W-00000405)이 이미 남긴다.
- 값이 있는 자리: PO 세션이 PM 세션을 보관할 때 `archive_session`/`get_session` 의 결과가 `external_metadata.usage.cost_usd` 를 준다. 2026-12-12 에 W-00000460 의 PM 세션은 2.33 달러, W-00000461 의 PM 세션은 4.29 달러였다. 이 값에는 PO 세션 자신의 비용이 들지 않는다.
- 사용자가 2026-12-12 에 PO 세션에서 이 카드부터 진행하라고 정했다("추천대로 비용 기록 카드부터 진행해 주세요").

### Excluded


## Risks

- `stage/skills/stage-orchestra/SKILL.md` 본문은 2026-12-12 에 24535바이트다. 한도(W-00000454)를 넘지 않게 절차의 자리를 고른다.

## Success criteria

- PO 세션이 서브세션에 맡겨 닫은 카드의 기록에 그 서브세션의 비용이 있다, 비용을 얻지 못한 세션은 얻지 못했다는 것이 있다

## Next action

- PO 세션이 01e533ac 에서 닫기 리뷰를 돌린다.
- 2026-12-15 session_018VXR6SLvJzNujdbbCXgtLU (pm): 구현 전에 결정 셋(D1~D3)을 요청함. 보관된 세션도 `get_session` 의 `external_metadata.usage.cost_usd` 를 준다(W-00000461 의 PM 세션 4.28970752). 첫 턴이 진행 중인 세션에는 `usage` 키가 없다. 세션 보관은 카드가 머지된 뒤라 최종값을 쓰려면 커밋이 하나 더 필요하다고 보고함.
- 2026-12-15 사용자가 추천 묶음을 고름("추천 A A A로 답하기"). DE-00000112 에 기록하고 PM 세션에 보냄.
- 2026-12-15 session_018VXR6SLvJzNujdbbCXgtLU (pm): a60a1716 을 보고함. DE-00000112 대로 `stage/operations/cloud-execution.md` 의 "Sessions on the card" 에 비용 꼬리 형식과 "Close a PM session's card" 의 `before_closing` 첫 항목을 더하고 CHANGELOG 줄을 씀. `## Sessions` 를 말하는 다른 자리(SKILL.md, subsession_brief.py, start_work.py, 카드 템플릿, SCHEMA_V5.md, BLUEPRINT.md)는 그 절을 가리키기만 해서 결정의 표가 정확하다고 셈. 성공 기준을 채웠다고 함. 범위 밖 없음.
- 2026-12-15 PO 세션이 a60a1716 을 01e533ac 로 squash 하고, 새 절차의 첫 적용으로 `get_session(session_018VXR6SLvJzNujdbbCXgtLU)` 의 `external_metadata.usage.cost_usd` 1.78574086 을 읽어 `## Sessions` 줄에 `— cost 1.79 USD at close 2026-12-15` 를 붙였다.
- Follow-up candidates: registered 0, discarded 0

## Verification` 의 `- Cost at close` 줄), 강제 수준(D3: A 절차 문서만(PM 추천) / B close_work.py 나 audit 가 검사)
## Related truth

## Sessions

- session_018VXR6SLvJzNujdbbCXgtLU — pm — 2026-12-15 — opened from the index: none — cost 1.79 USD at close 2026-12-15

## Progress

## Verification
