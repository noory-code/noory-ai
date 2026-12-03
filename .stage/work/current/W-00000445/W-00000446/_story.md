---
id: W-00000446
title: 규칙: PO 세션이 확인할 기계에서 실행 중이면 Waiting on user 줄을 걸지 않고 직접 확인해 적는다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance: []
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/operations,stage/skills,.stage/operations,stage/docs,stage/scripts/tests,stage/hooks/tests,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000446 규칙: PO 세션이 확인할 기계에서 실행 중이면 Waiting on user 줄을 걸지 않고 직접 확인해 적는다

## Purpose

PO 세션이 자기가 실행 중인 기계의 확인을 사용자에게 넘기지 않고 직접 실행해 적는다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- 규칙 파일에 이 행동이 조건과 함께 적혀 있고 출처로 R-00000443 을 든다
- PO 세션이 자기가 실행 중인 기계의 확인 한 건을 `Waiting on user:` 줄 없이 직접 실행해 `- Checked` 줄로 적었고, 그 줄이 이 카드의 `## Verification` 에 있다

## Next action

PO 세션이 병합 뒤에 이 규칙의 길을 한 번 밟는다(둘째 성공 기준). 다음 Stage 릴리스 카드에서 맥북의 확인을 `Waiting on user:` 줄 없이 PO 세션이 직접 실행해 적는다. 그 뒤 여기 `## Verification` 에 `- Checked` 줄을 적고 닫기 리뷰를 실행한다.

## Related truth


## Sessions


## Progress

- 2026-12-03 PO 세션이 이 카드가 `stage/operations/cloud-execution.md` 의 병합 절차에 갈래를 더하므로 "한 번 해 본 뒤에 닫는다" 규칙(`stage/operations/verification.md`)에 해당한다고 읽었고, 둘째 성공 기준을 더하자고 물었다. 사용자가 그렇게 닫으라고 했다("네, 그렇게 닫기"). 시험은 병합 뒤에만 할 수 있어서 코드를 먼저 병합하고 카드를 열어 둔다. This change was merged without a close review.

## Verification
