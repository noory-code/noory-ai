---
id: W-00000430
title: 규칙: 절차를 바꾸거나 다른 세션이 따를 새 길을 적은 카드는 그 길로 실제 일을 한 번 해 본 뒤에 닫는다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000430
promotion: not_applicable
review: passed
scope: stage/operations,stage/skills,.stage/operations,stage/docs,stage/scripts/tests,stage/hooks/tests,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000430 규칙: 절차를 바꾸거나 다른 세션이 따를 새 길을 적은 카드는 그 길로 실제 일을 한 번 해 본 뒤에 닫는다

## Purpose

절차를 바꾼 카드가 그 절차로 실제 일을 한 번 해 본 뒤에 닫힌다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- 규칙 파일에 이 행동이 조건과 함께 적혀 있고 출처로 R-00000404, R-00000418, R-00000420 을 든다
- 절차를 바꾸는 다음 카드 한 장이 이 규칙의 길(시험을 성공 기준으로 적고, 코드를 먼저 병합하고 카드를 열어 두고, 그 시험을 `- Checked` 나 `- Observed` 줄로 적은 뒤 닫는다)로 처리됐고, 그 줄이 그 카드의 `## Verification` 에 있다

## Next action

절차를 바꾸는 다음 카드 W-00000442 가 이 규칙의 길로 처리돼 닫혔고, 그 확인이 `## Verification` 에 적혀 있다. PO 세션이 닫기 리뷰를 실행해 이 카드를 닫고, 그 다음 에픽 W-00000424 를 닫는다.

## Related truth

## Sessions

## Progress

- 2026-11-26 PM 세션 session_018VXR6PryFiaEHvhp1FXFX4 가 커밋 둘(1386a78, 8a74c32)을 보고했고, PO 세션이 `356f41f`, `3c404e8` 로 가져왔다. 규칙은 `stage/operations/verification.md` 의 "Rules" 에 있고, `cloud-execution.md`, `review.md`, PO 스킬이 따라간다. 결정은 에픽 W-00000424 의 `## Progress` 에 있다.
- 2026-11-26 사용자가 이 카드를 지금 닫지 않고 자기 규칙에 따라 병합하고 열어 두라고 했다("추천대로 하죠"). PO 세션이 위의 성공 기준 한 줄을 더했다.
- 2026-11-26 PO 세션이 가져온 커밋의 끝에서 훅 시험과 스크립트 시험, `audit_stage.py`(오류 0)를 다시 돌렸다. This change was merged without a close review. 코드는 시험 규칙에 따라 카드를 열어 둔 채 병합하고, 이 카드에 대해 사용자에게 따로 묻지 않았다.
- 2026-11-26 PO 세션이 이 카드의 `review` 를 `not_required` 에서 `pending` 으로 바꿨다. 에픽을 리뷰와 함께 시작했는데 스토리에는 그 표시가 닿지 않았던 것을 W-00000432 가 고쳤고, 이미 시작된 스토리는 소급해서 바뀌지 않기 때문이다. 이 카드는 닫힐 때 닫기 리뷰를 받는다.
- 2026-12-03 절차를 바꾸는 다음 카드 W-00000442 가 이 규칙의 길로 처리됐다. PO 세션이 `62d70ae4` 에서 그 카드를 닫아 보관했다.

## Verification

- Checked 2026-12-03 on macOS 27.2.1 (PO session) at 62d70ae4: 절차를 바꾸는 다음 카드 한 장이 이 규칙의 길(시험을 성공 기준으로 적고, 코드를 먼저 병합하고 카드를 열어 두고, 그 시험을 `- Checked` 나 `- Observed` 줄로 적은 뒤 닫는다)로 처리됐고, 그 줄이 그 카드의 `## Verification` 에 있다 — held; 그 카드는 W-00000442 다. PO 세션이 `.stage/official/work/archive/items/W-00000442/_story.md` 를 읽었다. 셋째 성공 기준이 시험이고("기기 세션이 새 절차대로 확인을 한 번 기록해 PR로 올렸고 PO 세션이 그 카드를 닫았으며"), 코드는 2026-12-02 에 PR #147(`37d85157`)로 병합됐고 `## Progress` 에 "This change was merged without a close review" 가 있으며, 카드는 `status: active` 로 2026-12-03 까지 열려 있었다. 시험은 W-00000443 에서 Windows 세션의 PR #151 로 이뤄졌고, `## Verification` 에 `- Checked 2026-12-03 on Korean Windows 11 Home` 으로 시작하는 줄이 있다. 그 뒤 `close_work.py W-00000442 --archive` 가 닫기 리뷰(세 기준 PASS)와 함께 닫았다(`62d70ae4`)
- Checks at close 2026-12-03: 2 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`
- Review at close 2026-12-03 by claude_review_companion: approved (1 PASS read, 2 PASS read)
- Load at close 2026-12-03: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
