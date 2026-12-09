---
id: W-00000453
title: 규칙: 릴리스 카드의 릴리스 커밋은 PM 세션을 열지 않고 PO 세션이 직접 만든다
kind: documentation
venue: claude
environment: local-no-codex
milestone:
autonomous: false
acceptance:
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000453
promotion: not_applicable
review: passed
scope: stage/operations,stage/skills,.stage/operations,stage/docs,stage/scripts/tests,stage/hooks/tests,stage/CHANGELOG.md,.stage/state/rule-candidates.md
promotes:
decision_refs:
---

# W-00000453 규칙: 릴리스 카드의 릴리스 커밋은 PM 세션을 열지 않고 PO 세션이 직접 만든다

## Purpose

PO 세션이 릴리스 카드의 릴리스 커밋을 PM 세션 없이 직접 만드는 것이 규칙으로 적혀 있다

## Actions


## User value

릴리스할 때마다 PO 세션이 스킬의 규칙에서 벗어났다고 회고에 적지 않는다. 릴리스 네 번(R-00000431, R-00000443, R-00000449, R-00000451)에서 PO 세션이 릴리스 커밋을 직접 만들었고, 뒤의 두 회고가 이 행동을 규칙 후보로 적었다.

## Scope

### Included

- 규칙 파일이 이 행동과 조건을 말한다.
- 후보 목록에서 규칙이 된 줄을 뺀다.

### Excluded

- 릴리스가 아닌 카드에서 PO 세션이 변경을 직접 만드는 것은 허락하지 않는다.
- 릴리스 절차(`release_plugin.py`, 저장소 `CLAUDE.md` 의 Plugin Changes)는 바꾸지 않는다.

## Risks

- 예외를 넓게 적으면 PO 세션이 다른 카드의 변경도 직접 만드는 근거로 읽힌다. 조건을 릴리스 카드와 명령 한 번, 커밋·푸시 한 번으로 좁혀 적는다.

## Success criteria

- 규칙 파일에 이 행동이 조건(릴리스 카드이고, 릴리스 명령 한 번과 커밋·푸시 한 번)과 함께 적혀 있고 출처로 R-00000449 와 R-00000451 을 든다
- `stage-orchestra` 스킬에서 PO 세션은 카드의 변경을 만들지 않는다는 규칙과 이 규칙이 서로 어긋나지 않게 읽힌다
- `.stage/state/rule-candidates.md` 에서 이 후보의 줄이 빠져 있다

## Next action

PM 세션이 이 카드를 맡는다. 두 번 본 후보라서 DE-00000104 에 따라 사용자에게 묻지 않고 규칙이 된다. 사용자가 2026-12-09 에 PO 세션에서 카드를 등록하라고 했다("네, 등록하세요").

규칙 문장 하나를 더하는 카드라서 실제로 한 번 써 본 기록은 성공 기준에 넣지 않았다(`operations/verification.md`, "Rules").

## Related truth

- DE-00000104: 두 번 본 후보는 묻지 않고 규칙이 된다.
- `.stage/state/rule-candidates.md`: 이 후보의 줄(seen 2: R-00000449, R-00000451).
- `stage/skills/stage-retrospective/rule-promotion.md`: 후보가 규칙이 되는 절차.

## Sessions

- local_2cab0805-2ee9-461c-aef3-812f178faa66 — pm — 2026-12-09 — opened from the index: R-00000449, R-00000451

## Progress

- 2026-12-09 PM 세션 `local_2cab0805-2ee9-461c-aef3-812f178faa66` 이 커밋 `2e91431c`(브랜치 `claude/pm-w453`)를 보고했다. 성공 기준 세 가지를 모두 채웠다고 했다. 규칙은 `stage-orchestra` 스킬의 "Session or sub-agent" 에 `release_commit` 으로 들어갔다. PM 세션은 세 가지를 스스로 정했다고 했다. 규칙을 스킬에 둔 것, 릴리스 카드를 kind 가 `release` 인 카드로 적은 것, 손으로 고칠 파일이 있는 릴리스(`evonest/`, `rag/`)는 PM 세션으로 가게 한 것이다. 셋째는 카드가 적은 조건(명령 한 번과 커밋·푸시 한 번)을 그대로 따른 것이다. 후속 작업 후보는 없다고 했다.
- 2026-12-09 PO 세션이 PM 세션의 브랜치를 커밋 `e930f709` 하나로 가져왔고 바뀐 줄을 모두 읽었다. 그 트리에서 macOS 로 훅 테스트 506개(1개 건너뜀)와 스크립트 테스트 1067개(2개 건너뜀)가 통과했다. 사용자가 PO 세션에서 닫아도 된다고 확인했다("네", DE-00000087).

## Verification

- Checks at close 2026-12-09: 3 passed — `python3 stage/scripts/audit_stage.py --project-root .`; `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`
- Review at close 2026-12-09 by claude_review_companion: approved (1 PASS read, 2 PASS read, 3 PASS ran)
- Load at close 2026-12-09: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
