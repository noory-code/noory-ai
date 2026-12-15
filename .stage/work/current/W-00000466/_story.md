---
id: W-00000466
title: PO 세션이 카드를 열고 닫을 때 읽고 지켜야 하는 규칙을 줄인다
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
scope: stage/skills/stage-orchestra,stage/operations,stage/scripts,stage/hooks,stage/docs/BLUEPRINT.md,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000116
---

# W-00000466 PO 세션이 카드를 열고 닫을 때 읽고 지켜야 하는 규칙을 줄인다

## Purpose

PO 세션이 stage-orchestra 스킬과 그것이 가리키는 operations 절에서 읽고 지켜야 하는 규칙을 W-00000465 와 같은 셋으로 나눠, 카드당 PO 의 도구 호출과 게이트 거부와 누락을 줄인다

## Actions


## User value


## Scope

### Included

- 사용자가 2026-12-15 PO 세션의 브레인스토밍에서 '빼기와 측정' 을 고르고("빼기와 측정 파기", "니가 일을 더 잘하기 위해서 뭘해야하는지 진짜 고민해서 해야한다."), 닫기 명령(W-00000464) 다음으로 "규칙 정리 카드로" 를 골랐다. 계획 세션 session_018VXR6QvFUgrxRdMA3hTJyx 가 읽는 사람 단위 두 장으로 쪼갰고, 사용자가 "추천 묶음으로 등록" 을 골랐다(DE-00000114).
- 나누는 셋: 코드가 강제할 수 있는 규칙은 스크립트나 감사로 옮기고 문서에서 지운다. 판단이 필요한 규칙은 짧은 산문으로 남긴다. 왜 그렇게 정했는지(R-id 인용, 사례)는 규칙 줄 끝의 R/DE id 로만 남긴다(새 근거 문서 없음). 코드로 옮긴 규칙의 거부 메시지는 근거 id 를 찍는다.
- W-00000465 가 정한 분류 방식을 따르고, W-00000465 가 PM 쪽을 빼낸 뒤의 cloud-execution.md 를 다룬다. W-00000465 의 결과를 보고 시작 여부를 정한다.
- 근거(2026-12-15): stage-orchestra/SKILL.md 24,535B, sessions-guide.md 5,915B, review.md 423줄 28,345B. W-00000460, W-00000461, W-00000463 의 닫기에서 PO 의 카드당 도구 호출 15번 안팎, 거부와 누락 7번(등록 쪽 셋, 닫기 쪽 넷). W-00000464 의 새 명령으로 닫은 카드는 10번, 거부 1번(R-00000464).
- 2026-12-15 W-00000465 를 연 채로 머지할 때(세 번째 기준이 머지 뒤 시험) `close_pm_card.py prepare` 는 보고 가져오기와 회고 예약까지 해서 이 길에 맞지 않았다. PO 세션이 fetch, 대조, squash, 검사를 손으로 했다("Merge a card that waits for the user's machine").

### Excluded

- stage-work, stage-drive 처럼 PO 와 PM 이 읽지 않는 스킬, 감사 코드 전체의 정리.

## Risks

- 세 번째 성공 기준은 머지 뒤에야 관찰된다. 코드는 머지하고 카드는 카드 3장을 닫을 때까지 열어 둔다.
- 근거로 내린 규칙의 사고를 세션이 잊어 같은 실수가 다시 날 수 있다(DE-00000114).

## Success criteria

- stage-orchestra 스킬과 그것이 가리키는 operations 절(cloud-execution.md 의 Close 와 Merge, review.md, before.md 의 해당 절)의 바이트가 줄었고, 전후 바이트가 카드의 Verification 에 있다
- PO 가 읽는 규칙마다 W-00000465 의 두 번째 성공 기준과 같은 셋으로 나눈 목록이 카드에 있다
- 이 카드 뒤에 PO 세션이 닫은 카드 3장의 카드당 PO 도구 호출 수와 게이트 거부 수가 W-00000460, W-00000461, W-00000463, W-00000464 의 값과 나란히 이 카드의 기록에 있다

## Next action

- 2026-12-15 session_018VXR6Rai1UQTZWLzXPCAZF (pm): 구현 전에 결정 넷(D1 닫기 전 손 확인 세 줄, D2 연 채 머지하는 절, D3 review.md 범위, D4 인수인계와 CI 세기)과 등록 쪽 거부가 무엇이었는지 질문을 보냄. 닫기 쪽 거부 넷은 이미 코드가 막는다고 확인함. PO 세션이 질문에 사실로 답함(목적 문장·kind 거부, `--environment` 누락, WORK015).
- 2026-12-15 사용자가 추천 묶음을 고름("추천대로 ABAA 답하기"). DE-00000116 에 기록하고 PM 세션에 보냄.

- 2026-12-15 사용자가 W-00000465 의 머지 뒤 이 카드를 시작하라고 정함("머지되면 W-466 시작해 주세요"). W-00000465 의 세 번째 기준(이후 PM 카드 3장)은 이 카드의 PM 카드부터 센다.

## Related truth

## Sessions

## Progress

## Verification
