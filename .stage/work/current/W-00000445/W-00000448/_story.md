---
id: W-00000448
title: 규칙: CI 에서 통과하지 못한 작업 수가 0 인지 센 뒤에 병합한다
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

# W-00000448 규칙: CI 에서 통과하지 못한 작업 수가 0 인지 센 뒤에 병합한다

## Purpose

병합하는 세션이 CI 결과에서 통과하지 못한 작업의 수를 세어 0 인 것을 본 뒤에 병합한다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- 규칙 파일에 이 행동이 조건과 함께 적혀 있고 출처로 R-00000372 를 든다
- PO 세션이 이 규칙의 길로 PR 한 건을 병합했고(head 커밋의 CI 작업 목록 전체를 읽어 통과하지 못한 작업 수가 0 인 것을 센 뒤 병합), 그 `- Checked` 줄이 이 카드의 `## Verification` 에 있다

## Next action

PO 세션이 이 카드의 변경을 담은 PR 을 이 규칙의 길로 병합한다(둘째 성공 기준). 그 뒤 여기 `## Verification` 에 `- Checked` 줄을 적고 닫기 리뷰를 실행한다.

## Related truth


## Sessions


## Progress

- 2026-12-03 PO 세션이 이 카드가 병합 전에 밟는 단계를 `stage-orchestra` 스킬에 더하므로 "한 번 해 본 뒤에 닫는다" 규칙(`stage/operations/verification.md`)에 해당한다고 읽었고, 둘째 성공 기준을 더하자고 물었다. 사용자가 그렇게 닫으라고 했다("네, 그렇게 닫기"). 시험은 이 변경을 담은 PR 의 병합이라 코드를 먼저 병합하고 카드를 열어 둔다. This change was merged without a close review.

## Verification
