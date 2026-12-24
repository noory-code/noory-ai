---
id: W-00000473
title: 영향 자리를 세는 표(A4, B7)를 남길지 뺄지 빼 본 결과로 정한다
kind: development
venue: claude
environment: cloud
milestone: M-00000006
autonomous: false
acceptance:
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000473
promotion: deferred
review: passed
scope: stage/skills/stage-work/SKILL.md,stage/skills/stage-decision/SKILL.md,.stage/research/claude-fit
promotes:
decision_refs: DE-00000125
---

# W-00000473 영향 자리를 세는 표(A4, B7)를 남길지 뺄지 빼 본 결과로 정한다

## Purpose

카드와 결정을 쓰기 전에 영향받는 자리를 세게 하는 표(A4, B7)를 남길지 뺄지가 빼 본 결과로 정해져 있다(M-00000006 의 첫 완료 기준)

## Actions


## User value

하중이 없는 표라면 카드와 결정을 쓸 때 채우는 일이 준다. 하중이 있으면 까닭을 알고 남긴다.

## Scope

### Included

- `stage-work` 의 "Count affected places before drafting"(A4)과 `stage-decision` 의 Coverage Gate(B7). 가정이 같아서 한 묶음이다.

### Excluded

- 기록의 자리를 옮길 때 읽는 쪽을 먼저 세는 규칙. 회고에서 온 규칙이라 따로 본다.

## Risks

- 표가 막아 온 일은 기록에 남지 않는다. 리뷰가 대신 잡았는지를 함께 본다.
- W-00000414 에서 닫은 뒤에 드러난 결함에는 빠뜨린 자리가 들어 있다. 리뷰가 그런 결함을 못 잡는 동안(W-00000471) 표를 빼면 받아 줄 자리가 약하다.

## Success criteria

- 닫기 리뷰의 FAIL 가운데 '빠뜨린 자리' 가 까닭인 것의 비율을 표가 있을 때와 없을 때로 나눠 센 결과가 연구 자료에 있다
- 그 결과를 보고 사용자가 남길지 뺄지 골랐고 그 결정이 결정 기록에 있다

## Next action

끝남. 사용자가 두 표를 남기기로 골랐다(DE-00000125). 아래는 계획 카드이던 때의 글이다.

2026-12-22 사용자가 Stage 를 매듭짓자고 해서("스테이지 그럼 매듭짓자") 지금 만들지 않고 계획 카드로 남긴다. 목적과 성공 기준은 사용자의 말이 아니라 아래 기록에서 이 세션이 옮겨 적었다. 시작하기 전에 사용자에게 확인한다.

- W-00000471 의 결과를 본 뒤에 꺼낸다.

## Related truth

- `.stage/research/claude-fit/mechanisms.md` 의 A4, B7 줄과 "처음 빼 볼 후보".
- DE-00000098, DE-00000120. A4 와 B7 을 정한 결정은 없다.

## Sessions

## Progress

- 2026-12-23 닫기 리뷰가 첫 셈에서 판정을 잘못 적은 줄을 두 번에 걸쳐 일곱 찾았다. 안 적힘 줄을 모두 다시 읽고 고쳤다: 까닭이 남은 47건 가운데 '빠뜨린 자리'는 A4 가 없던 때 20건 중 11건, 있던 때 26건 중 5건이다. 아래 첫 셈의 수는 고치기 전 값이다. 사용자가 고른 것은 고치기 전이고, 방향은 같다.

- 2026-12-23 사용자가 두 표를 남기기로 골랐다. DE-00000125 에 적었다. 표를 빼 본 시험은 하지 않았다. 스킬 문서는 바꾸지 않았다.

- 2026-12-23 클라우드 세션이 카드를 시작하고, 저장소에 커밋된 기록만으로 첫 성공 기준의 수를 셌다(`.stage/research/claude-fit/a4-b7-load.md`). 까닭이 남은 반려 51건 가운데 '빠뜨린 자리'는 A4 가 없던 때 23건 중 11건, 있던 때 27건 중 4건이다. 두 묶음은 표 말고도 시기·리뷰어·일의 종류가 달라서 이 차이를 표의 효과로 읽을 수 없고, 표를 일부러 빼 본 시험은 하지 않았다. 분류는 세션 하나가 한 번 했다. 남길지 뺄지는 사용자가 고른다(두 번째 성공 기준).

## Verification

- User verdict 2026-12-23: 그 결과를 보고 사용자가 남길지 뺄지 골랐고 그 결정이 결정 기록에 있다 — held; "병합하고 셋 다 둬"; rests on 세션이 센 수(고치기 전 값)와 물음: "195번을 병합하고 장치 셋을 다 둘까요, 게이트만 뺄까요?"

- 2026-12-23 닫기 리뷰는 같은 모델 리뷰다. 이 클라우드 컨테이너에는 agy 도 Codex 도 없고 `claude` CLI 도 로그인되어 있지 않아, 이 세션이 띄운 Claude 서브에이전트가 `review.reviewers.claude` 의 지시문으로 판정했다. `settings.json` 은 커밋하지 않았다.

- Review at close 2026-12-23 by claude-subagent: rejected (1 FAIL ran, 2 PASS read)

- Review at close 2026-12-23 by claude-subagent: rejected (1 FAIL ran, 2 PASS read)

- Review at close 2026-12-23 by claude-subagent: rejected (1 FAIL ran, 2 PASS read)

- 2026-12-23 세 번의 반려를 모두 받아들여 고쳤다. 첫째는 판정이 적힌 다섯 줄을 안 적힘으로 센 것, 둘째는 W-00000155 의 반려가 다른 기록에 있던 것, 셋째는 W-00000078 이 통과였다는 기록이 없다고 잘못 적은 것이다. 한 가지는 미뤘다: W-00000166 의 처음 두 회차에 지적이 있었는데 판정이 적혀 있지 않아 안 적힘 줄로 더 셀 수도 있다. 넣어도 방향은 바뀌지 않고, 자료는 빠진 건이 있을 수 있다고 이미 적는다.

- Checks at close 2026-12-23: 1 passed — `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-23 by claude-subagent: approved (1 PASS ran, 2 PASS read)
- Load at close 2026-12-23: attempts 4, review FAIL rounds 3, repeated findings unknown, driver rounds 0, driver failures 0 (timed out 0)
