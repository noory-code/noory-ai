---
id: W-00000465
title: PM 세션이 카드마다 읽고 지켜야 하는 규칙을 줄인다
kind: development
venue: claude
environment: cloud
milestone: M-00000006
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -q"
  - "python3 -m unittest discover -s stage/hooks/tests -q"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/scripts,stage/hooks,stage/operations,stage/docs/BLUEPRINT.md,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000114,DE-00000115
---

# W-00000465 PM 세션이 카드마다 읽고 지켜야 하는 규칙을 줄인다

## Purpose

PM 세션이 카드를 맡을 때 읽고 지켜야 하는 규칙을 코드가 강제할 것, 판단을 위한 짧은 산문, 근거로 내릴 것으로 나눠, PM 이 자기 일이 아닌 규칙과 코드가 이미 막는 규칙을 읽지 않게 한다

## Actions


## User value


## Scope

### Included

- 사용자가 2026-12-15 PO 세션의 브레인스토밍에서 '빼기와 측정' 을 고르고("빼기와 측정 파기", "니가 일을 더 잘하기 위해서 뭘해야하는지 진짜 고민해서 해야한다."), 닫기 명령(W-00000464) 다음으로 "규칙 정리 카드로" 를 골랐다. 계획 세션 session_018VXR6QvFUgrxRdMA3hTJyx 가 읽는 사람 단위 두 장으로 쪼갰고, 사용자가 "추천 묶음으로 등록" 을 골랐다(DE-00000114).
- 나누는 셋: 코드가 강제할 수 있는 규칙은 스크립트나 감사로 옮기고 문서에서 지운다. 판단이 필요한 규칙은 짧은 산문으로 남긴다. 왜 그렇게 정했는지(R-id 인용, 사례)는 규칙 줄 끝의 R/DE id 로만 남긴다(새 근거 문서 없음). 코드로 옮긴 규칙의 거부 메시지는 근거 id 를 찍는다.
- 근거(2026-12-15, PO 세션 확인): `subsession_brief.py` 의 PM 브리프가 'Read first' 로 `stage/operations/cloud-execution.md`(551줄, 34,576B)를 통째로 준다. 그 문서의 189~548행(Close, Close a PM session's card, 다시 가져오기, 사용자 기계를 기다리는 카드의 머지, Merge a pull request)은 PO 가 하는 일이다. 인용이 몰린 곳: cloud-execution.md 에 R-id 10개, DE-id 18개.
- W-00000460, W-00000461, W-00000463 의 거부와 누락 중 PM 쪽 원인이 된 규칙.

### Excluded

- PO 의 닫기와 머지 절차의 정리(W-00000466), verify·plan·research 브리프, `close_pm_card.py` 의 단계 재검토.

## Risks

- 세 번째 성공 기준은 머지 뒤에야 관찰된다. 코드는 머지하고 카드는 PM 카드 3장을 닫을 때까지 열어 둔다.
- 지난 세 카드의 거부와 누락은 거의 PO 쪽에서 났다. 이 카드는 바이트를 줄여도 거부 수를 움직이지 못할 수 있다.
- 근거로 내린 규칙의 사고를 세션이 잊어 같은 실수가 다시 날 수 있다(DE-00000114 의 틀렸다고 볼 관찰).
- 거부의 원인이 규칙의 양이 아니라 모호함이면 줄이기보다 고치기가 맞다. 분류 목록에 원인 규칙이 어느 쪽인지 적는다.

## Success criteria

- PM 브리프가 처음에 통째로 읽으라고 주는 Stage 문서의 바이트가 지금(브리프와 stage/operations/cloud-execution.md 34,576B)보다 줄었고, 전후 바이트가 카드의 Verification 에 있다
- PM 이 읽는 규칙마다 코드로 옮김, 판단 산문, 근거로 내림 중 하나로 나눈 목록이 카드에 있다. 코드로 옮긴 규칙은 어기면 스크립트나 감사가 실패하고 그 메시지가 근거 id 를 찍는다. 산문으로 남은 규칙은 판단이 필요한 이유가 한 줄 있다. 근거로 내린 규칙은 남은 줄 끝의 R/DE id 로 닿는다
- 이 카드 뒤에 PM 세션에 맡겨 닫은 카드 3장의 PM 쪽 누락과 게이트 거부 수가 이 카드의 기록에 있다

## Next action

- 2026-12-15 session_018VXR6PVebkFeHKgfn6AkXC (pm): 구현 전에 결정 넷(D1 브리프의 대체, D2 보고 양식 검사, D3 기록 필드 편집 금지, D4 분류 목록의 자리)을 요청함. PM 쪽 원인의 거부나 누락은 지난 네 카드에서 0건이라고 확인함.
- 2026-12-15 사용자가 PO 세션의 추천 묶음을 고름("내 추천 AABB로 답하기"). DE-00000115 에 기록하고 PM 세션에 보냄.

## Related truth

## Sessions

## Progress

## Verification
