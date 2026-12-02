---
id: W-00000442
title: 기기 세션은 확인을 기록해 PR로 올리는 데까지 하고 닫기는 PO 세션이 한다고 절차에 적는다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance:
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/operations,stage/skills,stage/scripts,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000105
---

# W-00000442 기기 세션은 확인을 기록해 PR로 올리는 데까지 하고 닫기는 PO 세션이 한다고 절차에 적는다

## Purpose

기기 세션은 확인을 기록해 PR로 올리는 데서 멈추고 PO 세션이 카드를 닫는다

## Actions


## User value

PO 세션 모르게 카드가 닫히거나 main 이 바뀌는 일이 없다. 2026-11-23 과 2026-11-26 에 기기 세션이 카드를 닫거나 등록해서
PO 세션이 닫힌 카드에 쓰다 실패했고 번호가 겹쳤다(Q-00000002, 보관된 O-00000061).

## Scope

### Included

- 절차 문서가 기기 세션이 멈추는 자리와 PO 세션이 닫는 때를 말한다. 고칠 자리는 DE-00000105 의 "Where this applies" 에 있다.
- 기기 세션이 새 절차대로 확인을 한 번 기록한다(시험).

### Excluded

- 기기 세션이 닫지 못하게 막는 훅이나 감사 규칙. 사용자가 고른 것은 절차이고 관문이 아니다.
- 기기 세션이 카드를 등록하거나 릴리스를 내는 일. 사용자가 답한 질문은 확인과 닫기다.

## Risks

- 기기 세션은 PO 세션의 브리프를 받지 않는다. 절차 문서에만 적으면 기기 세션이 읽지 않을 수 있다. 기기 세션이 이 규칙을
  어디서 읽는지는 PM 세션이 선택지를 가져오고 PO 세션에서 정한다.
- 사용자가 PO 세션에 알리지 않으면 `- Checked` 줄이 올라온 카드가 열린 채 남는다.

## Success criteria

- 절차 문서에 기기 세션이 하는 일(확인 실행, `- Checked` 줄 작성, PR)과 닫기는 PO 세션이 한다는 것이 적혀 있다
- 사용자가 PO 세션에 확인이 끝났다고 알리면 PO 세션이 닫는다는 것이 적혀 있다
- 기기 세션이 새 절차대로 확인을 한 번 기록해 PR로 올렸고 PO 세션이 그 카드를 닫았으며, 그 `- Checked` 줄이 이 카드의 `## Verification` 에 있다

## Next action

PO 세션이 PM 세션을 시작한다. PM 세션이 첫째와 둘째 성공 기준의 문서를 고쳐 보고하면, PO 세션이 시험 규칙
(`stage/operations/verification.md`, "Rules")에 따라 카드를 열어 둔 채 병합한다. 그 뒤 기기 세션이 O-00000062 에 모인 확인
가운데 하나를 새 절차대로 기록하면 셋째 기준의 시험이 된다.

Waiting on user: 기기 세션이 이 규칙을 어디서 읽는가. PM 세션 local_ebd21c6e-4f14-4a37-bce0-aebc1af1cfed 가 2026-12-02 에 세 가지를 가져왔다. (1) 카드의 `Waiting on user:` 줄 끝에 정해진 한 문장을 붙인다(PM 세션의 추천) (2) SessionStart 훅의 고정 규칙에 한 줄을 넣는다 (3) 기기 세션용 브리프를 만든다

## Related truth


## Sessions


## Progress


## Verification
