---
id: W-00000424
title: 두 번 이상 본 규칙 후보 여섯 줄을 규칙 파일에 넣는다
kind: documentation
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000424
promotion: not_applicable
review: passed
scope: stage/operations,stage/skills,.stage/operations,.stage/state/rule-candidates.md,stage/docs,stage/scripts/tests,stage/hooks/tests,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000424 두 번 이상 본 규칙 후보 여섯 줄을 규칙 파일에 넣는다

## Purpose

두 번 이상 되풀이된 실수 여섯 가지가 규칙 파일에 적혀서 다음 세션이 같은 실수를 하기 전에 읽는다

## Stories


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- 규칙 후보 목록의 seen 2 이상 여섯 줄이 각각 rule-promotion.md 의 Where the rule goes 가 정한 규칙 파일에 출처 회고와 함께 적혀 있다
- 규칙이 된 여섯 줄이 .stage/state/rule-candidates.md 에서 빠져 있다

## Next action

W-00000430 의 시험이 W-00000442 로 이뤄졌다. 스토리 여섯이 모두 닫히면 PO 세션이 이 에픽을 닫고 보관한다.

## Related truth

## Sessions

## Progress

- 2026-11-26 PO 세션 session_018VXR6NxmjDnZJNGb3TZWco 가 에픽과 스토리 여섯 장을 등록하고 시작했다. DE-00000104 가 두 번 이상 본 줄은 사용자에게 묻지 않고 규칙이 된다고 정했다. 여섯 줄은 W-00000423 이 가져온 `.stage/state/rule-candidates.md` 의 `seen 2` 이상인 줄이다. 목적과 성공 기준은 그 줄과 `rule-promotion.md` 에서 옮겨 적었다(사용자의 위임).
- PO 스킬은 줄마다 카드 한 장을 등록하라고 한다. PO 세션이 사용자의 위임으로 에픽 한 장에 줄마다 스토리를 두고 PM 세션 하나에 맡기기로 했다. 세션 여섯 개를 띄우지 않기 위해서다. 사용자가 보고 뒤집을 수 있다.
- 여섯째 스토리(절차를 바꾼 카드는 그 길로 한 번 해 본 뒤에 닫는다)는 닫는 절차에 닿는다. DE-00000087 에 따라 닫기 전에 사용자의 확인을 받는다.
- 새 기록 번호는 잡아 두지 않았다. 이 에픽은 새 기록을 만들지 않는다.
- 2026-11-26 PM 세션 session_018VXR6PryFiaEHvhp1FXFX4 가 만들기 전에 결정 둘을 올렸다. (1) 여섯 줄을 후보 목록에서 지우는 커밋의 자리: A 에픽 번호로 일곱 번째 커밋 하나 / B 스토리마다 자기 줄을 지운다. PO 세션이 사용자의 위임으로 A 를 골랐다. (2) W-00000430 에서 닫기 전에 해 볼 수 없는 절차: A 예외 없이 해 본 증거가 생길 때까지 카드를 열어 두고 코드는 먼저 병합할 수 있다 / B 닫고 어느 다음 카드가 시험인지 적는다. 사용자가 A 를 골랐다("A로 하죠 추천대로"). 닫는 절차를 바꾸는 선택이라 DE-00000087 에 따라 사용자에게 물었다.
- PM 세션이 규칙의 자리를 알렸다: 425, 427, 428 은 `stage/skills/stage-work/SKILL.md`, 426 은 `stage/operations/output.md`, 429 는 `stage/operations/review.md`, 430 은 `stage/operations/verification.md`. PO 세션이 그대로 두라고 했다.
- 2026-11-26 PM 세션이 W-00000425 부터 W-00000429 까지를 커밋했다고 알렸고(eab099f, 32f5821, 1520e39, 2259029, c3de287), W-00000430 을 만들기 전에 결정 다섯과 사용자 확인 둘을 올렸다.
  - PO 세션이 사용자의 위임으로 정한 다섯: 시험의 줄은 카드를 만든 PM 세션이 아닌 세션이 `- Checked` 로 적는다(review.md 의 그 줄의 정의를 넓힌다). 열어 둔 카드의 `## Next action` 은 어느 일이 시험인지를 말로 적고 `Waiting on user:` 는 쓰지 않는다. 미뤄 둔 확인을 모으는 관측에 한 줄을 올린다. 병합 뒤에만 해 볼 수 있는 시험은 카드마다 사용자에게 묻지 않고 코드를 먼저 병합한다(PM 의 추천은 카드마다 묻기였다. 사용자가 같은 날 "코드는 먼저 병합할 수 있다"를 골랐으므로 상시 허락으로 읽었다). `cloud-execution.md` 의 `before_closing` 과 PO 스킬에 한 줄씩 더한다.
  - 사용자가 정한 둘("추천대로 하죠"): 규칙 문장 한 줄만 더하는 카드는 이 규칙의 대상이 아니다. W-00000430 은 지금 닫지 않고 자기 규칙에 따라 병합하고 열어 둔다. 시험은 절차를 바꾸는 다음 카드가 이 길로 처리되는 것이다.
- 2026-11-26 PM 세션이 최종 보고를 냈다. 스토리 여섯의 커밋과 목록에서 여섯 줄을 지우는 커밋, 규칙 글에서 카드 번호를 뺀 커밋(PO 세션이 위임으로 요청했다)까지 여덟이다. PO 세션이 `2b4bca6`, `7e97cf0`, `6286875`, `9641222`, `4a09180`, `356f41f`, `a585374`, `3c404e8` 로 차례로 가져와 훅 시험, 스크립트 시험, `audit_stage.py`(오류 0)를 다시 돌렸다.
- W-00000425 부터 W-00000429 까지는 닫는다. W-00000430 은 사용자의 결정대로 열어 둔다. 그래서 이 에픽도 열려 있다.
- Follow-up candidates: registered 0, discarded 0

## Verification

- Checks at close 2026-12-03: 1 passed — `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-03 by claude_review_companion: approved (1 PASS read, 2 PASS ran)
- Load at close 2026-12-03: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
