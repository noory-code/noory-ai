---
id: W-00000445
title: 사용자가 고른 규칙 후보 세 줄을 규칙 파일에 넣는다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000445
promotion: not_applicable
review: passed
scope: stage/operations,stage/skills,.stage/operations,stage/docs,stage/scripts/tests,stage/hooks/tests,stage/CHANGELOG.md,.stage/state/rule-candidates.md
promotes:
decision_refs:
---

# W-00000445 사용자가 고른 규칙 후보 세 줄을 규칙 파일에 넣는다

## Purpose

사용자가 규칙으로 올리라고 한 실수 세 가지가 규칙 파일에 적혀서 다음 세션이 같은 실수를 하기 전에 읽는다

## Stories


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- 사용자가 고른 세 줄이 각각 rule-promotion.md 의 Where the rule goes 가 정한 규칙 파일에 출처 회고와 함께 적혀 있다
- 규칙이 된 세 줄이 .stage/state/rule-candidates.md 에서 빠져 있다

## Next action

스토리 셋이 모두 닫히면 PO 세션이 이 에픽을 닫고 보관한다.

## Related truth


## Sessions

- local_17ef41c2-5d24-4673-bd34-3d3cb2c4f835 — pm — 2026-12-03 — opened from the index: none

## Progress

- 2026-12-03 규칙 후보 목록(W-00000444)의 한 번 본 `proposed: promote` 세 줄을 PO 세션이 표로 보여 주고 판정을 물었고, 사용자가 모두 올리라고 했다("세 줄 모두 올리기"). DE-00000104 에 따라 PO 세션이 이 에픽과 스토리 셋을 등록했다. 목적과 성공 기준은 같은 일을 한 에픽 W-00000424 의 문장을 세 줄에 맞춰 옮겨 적었다.
- 에픽 한 장에 줄마다 스토리를 두는 모양은 W-00000424 를 따랐다. PO 세션이 정했다.
- 2026-12-03 사용자가 PM 세션을 이 맥북에서 실행하라고 했다("네, 맥북에서"). PO 세션이 PM 세션 local_17ef41c2-5d24-4673-bd34-3d3cb2c4f835 를 열었다.
- 2026-12-03 PM 세션이 만들기 전에 결정 넷을 추천안과 함께 올렸고, PO 세션이 표로 보여 주고 물었으며 사용자가 추천대로 하라고 했다("네, 추천대로").
  - W-00000446 의 자리: `stage/operations/cloud-execution.md` 의 "Merge a card that waits for the user's machine". `Waiting on user:` 줄을 쓰는 절차가 거기 있다.
  - W-00000446 에서 병합 뒤에만 할 수 있는 확인: 카드를 열어 둔 채 병합하고 `## Next action` 에 `Waiting on user:` 줄 대신 PO 세션이 병합 뒤에 직접 확인한다고 말로 적는다. 후보 문장에 없던 경우를 더한 것이다.
  - W-00000447 의 자리: `stage/skills/stage-work/SKILL.md` 의 "Cover included outcomes with success criteria". 등록할 때 읽는 자리다.
  - W-00000448 의 자리: `stage/skills/stage-orchestra/SKILL.md` 의 "Close and merge". 병합하는 세 가지 길을 모두 가리키는 절이다.
- PM 세션이 W-00000424 를 따라 묻지 않고 하겠다고 알린 둘: 후보 목록에서 세 줄을 빼는 일은 에픽 번호의 넷째 커밋에 두고, 스토리는 번호 순서대로 하나씩 만든다.
- 2026-12-03 PM 세션 local_17ef41c2-5d24-4673-bd34-3d3cb2c4f835 가 최종 보고를 냈다. 브랜치 `claude/w445-three-rules-f6bca8` 의 커밋 넷이다: W-00000446 `d396a3a8`, W-00000447 `7d3ea893`, W-00000448 `73343d41`, 후보 목록에서 세 줄을 뺀 `4c362440`. 세 성공 기준(스토리마다 규칙 파일에 조건과 출처가 적혀 있다)과 에픽의 두 기준을 채웠다고 한다. 고친 경로는 `stage/operations/cloud-execution.md`, `stage/skills/stage-work/SKILL.md`, `stage/skills/stage-orchestra/SKILL.md`, `stage/CHANGELOG.md`, `.stage/state/rule-candidates.md` 다.
- PM 세션이 한 파일 안의 문구로 정했다고 알린 것: W-00000447 에 "세 값 가운데 모르는 것이 있으면 등록하기 전에 사람에게 묻는다"를 더했고 버전은 기준이 버전에 달려 있을 때만 적게 했다. W-00000448 은 명령 이름을 적지 않고 "통과하지 못한"을 실패, 취소, 시간 초과, 끝나지 않음으로 풀었다. W-00000446 은 writer 초안의 "사용자에게 묻지 않고 병합한다"를 정해진 적이 없어서 뺐다.
- PM 세션이 규칙 글이 정하지 않고 남겼다고 알린 넷: (1) PO 세션의 기계에서 병합 뒤에만 할 수 있는 확인만 남았을 때 병합하기 전에 사용자에게 물을지, (2) 건너뛴 CI 작업을 통과하지 못한 것으로 셀지, (3) head 커밋에 CI 실행이 하나도 없을 때, (4) 수가 0 이 아닐 때 다음에 무엇을 할지.
- 2026-12-03 PO 세션이 네 커밋을 `5c2e39d7`, `5af6f711`, `704e482f`, `c721d6f2` 로 가져와 macOS 에서 다시 실행했다. `python3 -m unittest discover -s stage/hooks/tests -q` 는 499개 통과(1개 건너뜀), `python3 -m unittest discover -s stage/scripts/tests -q` 는 1067개 통과(2개 건너뜀), `python3 stage/scripts/audit_stage.py --project-root .` 는 오류 0, `python3 stage/scripts/release_plugin.py stage --check-released --since 0.67.0` 는 종료 코드 0 이다.
- 2026-12-03 PO 세션이 W-00000446 과 W-00000448 이 세션이 밟는 단계를 더한다고 읽어 두 장에 시험 기준을 더하자고 물었고, 사용자가 그렇게 닫으라고 했다("네, 그렇게 닫기"). 변경은 PR #155(`a058dad0`)로 병합됐다. W-00000447 은 닫기 리뷰와 함께 닫혔다.
- 2026-12-03 W-00000448 의 시험은 PR #155 의 병합이고, W-00000446 의 시험은 Stage 0.71.1 릴리스 카드 W-00000449 의 맥북 확인이다. 두 장 모두 닫기 리뷰와 함께 닫혔다.
- Follow-up candidates discarded: 1

## Verification

- Checks at close 2026-12-03: 1 passed — `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-03 by claude_review_companion: approved (1 PASS ran, 2 PASS ran)
- Load at close 2026-12-03: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
