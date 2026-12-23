---
id: W-00000472
title: 질문 게이트(B3)를 남길지 뺄지 빼 본 결과로 정한다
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
retrospective_ref: R-00000472
promotion: deferred
review: passed
scope: stage/hooks/stage_guard.py,stage/hooks/stage_runtime.py,stage/hooks/tests,stage/operations/hooks.md,.stage/research/claude-fit
promotes:
decision_refs: DE-00000124
---

# W-00000472 질문 게이트(B3)를 남길지 뺄지 빼 본 결과로 정한다

## Purpose

질문을 한 번 거부하고 다시 생각하게 하는 장치(B3)를 남길지 뺄지가 빼 본 결과로 정해져 있다(M-00000006 의 첫 완료 기준)

## Actions


## User value

하중이 없는 거부라면 질문할 때마다 드는 왕복이 사라진다. 하중이 있으면 까닭을 알고 남긴다.

## Scope

### Included

- 훅이 질문을 한 번 거부하는 장치 하나.

### Excluded

- 목적을 사람에게 묻는 일 자체(마일스톤의 Scope 가 지키는 것이다).

## Risks

- 클라우드 세션에는 이 훅이 없다. 훅이 도는 기기에서 질문이 나와야 셀 것이 생긴다.
- 하중을 볼 기록이 지금 커밋되는 자리에 있는지 먼저 확인한다(R-00000403). 장치 목록의 설명이 지금 코드와 맞는지도 먼저 본다(R-00000470).

## Success criteria

- 거부된 뒤의 두 번째 질문이 첫 질문과 달라졌는지, 또는 질문이 없어졌는지를 센 결과가 연구 자료에 있다
- 그 결과를 보고 사용자가 남길지 뺄지 골랐고 그 결정이 결정 기록에 있다

## Next action

끝남. 사용자가 게이트를 남기기로 골랐다(DE-00000124). 아래는 계획 카드이던 때의 글이다.

2026-12-22 사용자가 Stage 를 매듭짓자고 해서("스테이지 그럼 매듭짓자") 지금 만들지 않고 계획 카드로 남긴다. 목적과 성공 기준은 사용자의 말이 아니라 아래 기록에서 이 세션이 옮겨 적었다. 시작하기 전에 사용자에게 확인한다.

- 훅이 도는 기기에서 실제 프로덕트 일을 몇 장 한 뒤에 꺼낸다.

## Related truth

- `.stage/research/claude-fit/mechanisms.md` 의 B3 줄과 "처음 빼 볼 후보".
- DE-00000098: 후보 넷 가운데 B11 을 먼저 골랐다. DE-00000120: B1 을 정했다. B3 를 정한 결정은 없다.

## Sessions

## Progress

- 2026-12-23 사용자가 게이트를 남기기로 골랐다. DE-00000124 에 적었다. 게이트를 빼 본 시험은 하지 않았다. 코드는 바꾸지 않았다.

- 2026-12-23 Mac 의 세션이 1.1.0 으로 다시 돌렸다(8f7db2b5). 수는 같았고, 다시 묻지 않은 17건 가운데 마지막 글에 물음표가 없던 것이 12건, 있던 것이 5건이다. `b3-load.md` 의 결과에 적었다. 첫 성공 기준의 수는 여기까지이고, 남길지 뺄지는 사용자에게 묻는다.

- 2026-12-23 사용자가 Mac 에서 연 세션이 스크립트를 돌려 `b3-load.json` 을 올렸다(f47362c4). 거부 68건 가운데 같은 질문을 다시 한 것이 40건, 질문이 바뀐 것이 11건(낱말만 고친 것 2건), 질문 도구를 다시 부르지 않은 것이 17건이다. 결과와 이 수로 말할 수 없는 것을 `b3-load.md` 에 적었다. 다시 묻지 않은 17건이 글로 물은 것인지 가려 보려고 스크립트에 값 하나를 더했고(1.1.0), 그 값은 Mac 에서 한 번 더 돌려야 나온다.

- 2026-12-23 클라우드 세션이 카드를 시작하고, 첫 성공 기준의 수를 Mac 의 Claude Code 기록에서 세는 스크립트와 그 설명을 썼다(`.stage/research/claude-fit/b3_question_gate_scan.py`, `b3-load.md`). 스크립트의 자체 시험은 통과했지만 실제 기록으로는 아직 돌리지 않았다. 이 세션에는 훅이 거부한 질문의 기록이 없다. 출력에는 수만 들어가고 질문 글·경로·프로젝트 이름은 들어가지 않는다. 결과는 Mac 에서 돌린 뒤 채운다.

## Verification

- User verdict 2026-12-23: 그 결과를 보고 사용자가 남길지 뺄지 골랐고 그 결정이 결정 기록에 있다 — held; "병합하고 셋 다 둬"; rests on 세션이 보여 준 센 수와 물음: "195번을 병합하고 장치 셋을 다 둘까요, 게이트만 뺄까요?"

- 2026-12-23 닫기 리뷰는 같은 모델 리뷰다. 이 클라우드 컨테이너에는 agy 도 Codex 도 없고 `claude` CLI 도 로그인되어 있지 않아, 이 세션이 띄운 Claude 서브에이전트가 `review.reviewers.claude` 의 지시문으로 판정했다. `settings.json` 은 커밋하지 않았다.

- Checks at close 2026-12-23: 1 passed — `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-23 by claude-subagent: approved (1 PASS ran, 2 PASS read)
- Load at close 2026-12-23: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
