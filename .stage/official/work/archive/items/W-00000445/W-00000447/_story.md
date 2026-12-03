---
id: W-00000447
title: 규칙: 성공 기준이 특정 기계에서만 보이면 등록할 때 그 기계의 OS, 아키텍처, 런타임을 기준에 적는다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000447
promotion: not_applicable
review: passed
scope: stage/operations,stage/skills,.stage/operations,stage/docs,stage/scripts/tests,stage/hooks/tests,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000447 규칙: 성공 기준이 특정 기계에서만 보이면 등록할 때 그 기계의 OS, 아키텍처, 런타임을 기준에 적는다

## Purpose

특정 기계에서만 볼 수 있는 성공 기준이 그 기계의 OS, 아키텍처, 깔린 런타임을 함께 말한다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- 규칙 파일에 이 행동이 조건과 함께 적혀 있고 출처로 R-00000407 을 든다

## Next action

PO 세션이 닫기 리뷰를 실행해 이 카드를 닫는다. 에픽 W-00000445 는 W-00000446 과 W-00000448 의 시험이 끝난 뒤에 닫힌다.

## Related truth


## Sessions


## Progress

- 2026-12-03 PM 세션 local_17ef41c2-5d24-4673-bd34-3d3cb2c4f835 가 커밋 `7d3ea893` 을 보고했고 PO 세션이 `5af6f711` 로 가져왔다. 규칙은 `stage/skills/stage-work/SKILL.md` 의 "A criterion only one machine can show names that machine" 에 있다. 자리와 PM 세션이 정한 문구는 에픽 W-00000445 의 `## Progress` 에 있다.
- 2026-12-03 PO 세션이 가져온 커밋의 끝에서 macOS 로 훅 테스트(499개 통과, 1개 건너뜀), 스크립트 테스트(1067개 통과, 2개 건너뜀), `audit_stage.py`(오류 0)를 다시 실행했다.
- 이 카드는 등록할 때 지키는 규칙을 더하고 세션이 밟는 단계를 더하지 않아서 시험 없이 닫는다. 사용자가 그렇게 닫으라고 했다("네, 그렇게 닫기").

## Verification

- Checks at close 2026-12-03: 2 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-03 by claude_review_companion: approved (1 PASS read)
- Load at close 2026-12-03: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
