---
id: W-00000457
title: 새 세션이 메모 색인 없이 다음 할 일을 말하는지, 도면 한 장으로 레이어를 말하는지 확인한다
kind: qa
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

# W-00000457 새 세션이 메모 색인 없이 다음 할 일을 말하는지, 도면 한 장으로 레이어를 말하는지 확인한다

## Purpose

새 세션이 개인 메모 색인 없이 다음 할 일을 말하는지와 도면 한 장만 읽고 Stage 의 레이어를 맞게 말하는지를 실제로 확인한 결과가 기록에 있다

## Actions


## User value

M-00000005 의 완료 기준 가운데 두 줄이 부분만 확인된 채로 있다. 셋째 줄 "새 세션이 Claude 의 개인 메모를 읽지 않고 세션 시작 글과 .stage 기록만으로 다음에 할 일을 말한다"는 W-00000365 가 메모의 색인 파일이 저절로 실린 세션으로만 확인했다. 넷째 줄 "AI 가 문서 한 장에서 Stage 의 목표와 레이어와 코드가 말해 주지 않는 것을 읽는다"는 W-00000366 이 도면을 만들었지만 새 세션이 그 문서만 읽고 레이어를 맞게 말하는지는 확인하지 않았다. 이 카드가 닫히면 사용자는 두 줄이 채워졌는지, 아니면 무엇을 고쳐야 하는지를 기록에서 읽는다.


## Scope

### Included

- 메모의 색인 파일이 실리지 않은 새 세션에게 다음에 할 일을 묻고 그 답을 그때의 `.stage` 기록과 맞춰 본다.
- `stage/docs/BLUEPRINT.md` 한 장만 읽은 새 세션에게 목표와 레이어와 코드가 말해 주지 않는 것을 묻고 답을 도면과 맞춰 본다.
- 두 결과를 `.stage/research` 아래 한 파일에 적는다.


### Excluded

- 답이 맞지 않을 때 세션 시작 글, `.stage` 기록, 도면을 고치는 일은 하지 않는다. 그 일은 이 카드의 결과를 근거로 새 카드가 맡는다.
- 사용자의 개인 메모 파일과 Claude Code 설정을 바꾸지 않는다.
- 완료 기준이 채워졌는지 판정하지 않는다. PO 세션이 결과를 사용자에게 보여 준다.


## Risks

- 색인이 정말 실리지 않았는지 확인하지 않으면 W-00000365 와 같은 한계가 남는다. 첫째 성공 기준이 확인한 방법을 적게 한다.
- 지금은 진행 중인 카드도 계획 카드도 이 카드뿐이다. 다음에 할 일의 답이 짧을 수 있어서, 맞는 답이 무엇인지를 세션에게 묻기 전에 `.stage` 기록에서 먼저 적어 두어야 한다.
- 새 세션이 도면 말고 다른 파일을 읽으면 둘째 확인이 무너진다. 세션이 읽은 파일을 함께 적어야 한다.
- 세션 한 번의 답은 다음 번에 달라질 수 있다. 결과 파일은 몇 번 물었는지를 적는다.


## Success criteria

- 개인 메모의 색인 파일(MEMORY.md)이 실리지 않은 새 세션에게 다음에 할 일을 물은 결과가 기록에 있다: 실행한 명령, 색인이 실리지 않았음을 확인한 방법, 세션의 답, 그 답이 그때의 .stage 기록과 맞는지
- stage/docs/BLUEPRINT.md 한 장만 읽은 새 세션에게 Stage 의 목표와 레이어와 코드가 말해 주지 않는 것을 물은 결과가 기록에 있다: 실행한 명령, 세션의 답, 답의 레이어가 도면의 표와 맞는지
- 두 결과가 .stage/research 아래 한 파일에 있고, 맞지 않은 답이 있으면 무엇이 어긋났는지 그 파일에 적혀 있다

## Next action

PO 세션이 이 카드를 시작해 PM 세션에 맡긴다. 카드가 닫히면 PO 세션이 두 결과를 사용자에게 보여 준다.

## Related truth

## Sessions

## Progress

## Verification
