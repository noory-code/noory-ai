---
id: W-00000456
title: 카드 한 장에 쓰는 문서의 줄 수를 다시 재서 2026-11-20 값과 나란히 적는다
kind: documentation
venue: claude
environment: local-no-codex
milestone: M-00000005
autonomous: false
acceptance: []
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: .stage/research
promotes:
decision_refs:
---

# W-00000456 카드 한 장에 쓰는 문서의 줄 수를 다시 재서 2026-11-20 값과 나란히 적는다

## Purpose

사용자가 카드 한 장에 쓰는 문서의 양이 알맞은지 판단할 수 있게 줄어든 뒤의 줄 수가 2026-11-20 에 잰 값과 나란히 기록에 있다

## Actions


## User value

M-00000005 의 완료 기준 첫 줄은 "카드 한 장을 등록해서 닫을 때까지 쓰는 문서가 2026-11-20 에 잰 값(카드 132~254줄, 회고 43~71줄)보다 줄었고, 사용자가 그 양이 알맞다고 확인했다" 이다. 덜어내는 카드 네 장은 닫혔지만 줄어든 뒤의 줄 수를 잰 기록이 없다. 숫자가 있어야 사용자가 양이 알맞은지 판단한다.

## Scope

### Included

- 2026-11-20 값의 출처와 재는 방법을 기록에서 찾는 일
- 그 뒤에 닫힌 카드와 회고의 줄 수를 같은 방법으로 재는 일
- 결과를 `.stage/research` 아래 한 파일에 적는 일

### Excluded

- 양이 알맞은지 판정하는 일. 사용자가 한다.
- 카드나 회고의 틀을 더 줄이는 일

## Risks

- 2026-11-20 값을 잰 방법이 기록에 없으면 같은 방법으로 쟀다고 말할 수 없다. 그때는 이번에 쓴 방법을 적고, 두 값을 곧바로 비교할 수 없다고 적는다.
- 릴리스 카드처럼 본문이 짧은 카드가 섞이면 가장 작은 값이 낮게 나온다. 카드의 종류를 표에 함께 적는다.

## Success criteria

- 2026-11-20 에 잰 값(카드 132~254줄, 회고 43~71줄)을 어느 카드와 회고에서 어떤 방법으로 쟀는지가 기록에서 찾아 적혀 있고, 찾지 못했으면 찾지 못했다고 적혀 있다
- 덜어내는 카드 네 장(W-00000368, W-00000369, W-00000370, W-00000371)이 닫힌 뒤에 등록해서 닫은 카드와 그 회고의 줄 수가 같은 방법으로 재어져, 가장 작은 값과 가장 큰 값과 잰 카드의 번호가 2026-11-20 값과 한 표에 있다
- 잰 결과가 .stage/research 아래 한 파일에 있고 그 파일이 재는 명령을 적어 다른 사람이 같은 숫자를 다시 얻는다

## Next action

PO 세션이 이 카드를 시작해 PM 세션에 맡긴다. 카드가 닫히면 PO 세션이 표를 사용자에게 보여 주고 양이 알맞은지 묻는다. 그 답이 M-00000005 의 완료 기준 첫 줄의 뒷부분이다.

## Related truth

## Sessions

## Progress

## Verification
