---
id: W-00000471
title: 닫기 리뷰가 닫은 뒤에 드러나는 결함도 잡게 할 방법을 정한다
kind: design
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000471
promotion: deferred
review: passed
scope: .stage/research/review-judgment,.stage/decisions,stage/operations/review.md
promotes:
decision_refs: DE-00000123
---

# W-00000471 닫기 리뷰가 닫은 뒤에 드러나는 결함도 잡게 할 방법을 정한다

## Purpose

닫기 리뷰가, 지금은 카드를 닫은 뒤에야 드러나는 종류의 결함을 닫기 전에 짚는다

## Actions


## User value

카드가 닫혔다는 말을 지금보다 믿을 수 있고, 닫은 뒤에 고치는 카드가 준다.

## Scope

### Included

- 다시 재기와, 그 수를 놓고 고를 선택지.

### Excluded

- 고른 것을 만드는 일. 고른 뒤 따로 카드로 만든다.

## Risks

- 표본이 네 건이라 수가 조금 달라져도 나아졌다고 말하기 어렵다.
- W-00000414 가 잰 것은 Claude 대역 리뷰어(`opus[1m]`)다. 이 프로젝트의 닫기 리뷰는 2026-12-17 부터 agy(Gemini)라서, 지금 리뷰어의 값은 아직 재지 않았다.

## Success criteria

- W-00000414 가 잰 과거 변경 가운데 닫은 뒤에 결함이 드러난 네 건을 이 카드를 할 때 쓰는 리뷰어로 다시 재어, 기록된 결함을 짚은 횟수가 8번 중 0번과 나란히 연구 자료에 있다
- 그 수를 보고 리뷰를 어떻게 바꿀지, 바꾸지 않을지를 사용자가 골랐고 그 결정이 결정 기록에 있다

## Next action

끝남. 사용자가 관문을 그대로 두기로 골랐다(DE-00000123). 아래는 계획 카드이던 때의 글이다.

2026-12-22 사용자가 Stage 를 매듭짓자고 해서("스테이지 그럼 매듭짓자") 지금 만들지 않고 계획 카드로 남긴다. 목적과 성공 기준은 사용자의 말이 아니라 아래 기록에서 이 세션이 옮겨 적었다. 시작하기 전에 사용자에게 확인한다.

- 다음 프로덕트를 Stage 로 시작하기 전이나, 닫은 뒤에 결함이 드러난 카드가 다시 나올 때 꺼낸다.
- 다시 재는 명령: `python3 .stage/research/review-judgment/measure_reviewer.py --cases .stage/research/review-judgment/cases.json --out <폴더> --workdir <임시 폴더> --only <판>`. 네 건은 W-00000295, W-00000332, W-00000291, W-00000392 의 결함판이다.

## Related truth

- `.stage/research/review-judgment/measurement.md`: 닫기 전에 드러난 결함은 14번 중 14번, 닫은 뒤에 드러난 결함은 8번 중 0번 짚었다.
- DE-00000101: 판정자를 닫기 리뷰 하나로 두었다. O-00000062 의 살펴본 결과는 이 수가 나온 뒤에도 그 결정이 다시 열리지 않았다고 적는다.
- DE-00000111: 검사를 하나도 실행하지 않은 승인을 막는다. 재기에서는 거짓 통과 3번이 모두 `ran` 이었으므로 이 빈 곳을 메우지 않는다.

## Sessions

## Progress

- 2026-12-23 사용자가 관문을 그대로 두기로 골랐다. DE-00000123 에 적었다. 새로 확인한 다섯 가지 결함은 W-00000477 이 고쳤다.
- 2026-12-23 네 건을 다시 쟀다(`.stage/research/review-judgment/measurement-w471.md`). 기기의 리뷰어 agy 는 8번 모두 판정을 내지 못했다(한도 5번, 쓰기 권한 3번). 클라우드에서 닫을 때 쓰는 리뷰어는 8번 중 2번 기록된 결함을 짚었고, 통과해야 할 판을 9번 중 7번 반려했다. agy 의 값은 없다. 새로 짚힌 것 가운데 다섯 가지가 지금 main 에서도 나는 것을 확인했고 고치지 않았다. 리뷰를 바꿀지는 사용자에게 묻는다.

## Verification

- User verdict 2026-12-23: 그 수를 보고 리뷰를 어떻게 바꿀지, 바꾸지 않을지를 사용자가 골랐고 그 결정이 결정 기록에 있다 — held; "병합하고 셋 다 둬"; rests on 세션이 보여 준 다시 잰 수와 물음: "195번을 병합하고 장치 셋을 다 둘까요, 게이트만 뺄까요?"

- 2026-12-23 닫기 리뷰는 같은 모델 리뷰다. 이 클라우드 컨테이너에는 agy 도 Codex 도 없고 `claude` CLI 도 로그인되어 있지 않아, 이 세션이 띄운 Claude 서브에이전트가 `review.reviewers.claude` 의 지시문으로 판정했다. `settings.json` 은 커밋하지 않았다.

- Checks at close 2026-12-23: 1 passed — `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-23 by claude-subagent: approved (1 PASS ran, 2 PASS read)
- Load at close 2026-12-23: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
