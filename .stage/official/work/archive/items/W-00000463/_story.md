---
id: W-00000463
title: 서브세션에 맡겨 닫은 카드에 맡긴 세션의 비용을 남긴다
kind: development
venue: claude
environment: cloud
milestone: M-00000006
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000463
promotion: deferred
review: passed
scope: stage/skills/stage-orchestra,stage/operations,stage/scripts,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000112
---

# W-00000463 서브세션에 맡겨 닫은 카드에 맡긴 세션의 비용을 남긴다

## Purpose

M-00000006 의 완료 기준 '그 기준대로 맡긴 카드의 비용과 결과가 기록에 있다' 가 서게, PO 세션이 서브세션에 맡겨 닫는 카드마다 그 세션의 비용을 카드 기록에 남긴다

## Actions


## User value


## Scope

### Included

- 빈칸의 근거: M-00000006 점검(2026-12-12)에서 보관 카드를 'token/토큰/비용' 으로 찾으면 맡긴 카드의 비용을 적은 카드가 없다. W-00000402 의 결정 전 일화, W-00000400, W-00000414 만 나온다. 결과는 `- Load at close` 줄(W-00000405)이 이미 남긴다.
- 값이 있는 자리: PO 세션이 PM 세션을 보관할 때 `archive_session`/`get_session` 의 결과가 `external_metadata.usage.cost_usd` 를 준다. 2026-12-12 에 W-00000460 의 PM 세션은 2.33 달러, W-00000461 의 PM 세션은 4.29 달러였다. 이 값에는 PO 세션 자신의 비용이 들지 않는다.
- 사용자가 2026-12-12 에 PO 세션에서 이 카드부터 진행하라고 정했다("추천대로 비용 기록 카드부터 진행해 주세요").

### Excluded


## Risks

- `stage/skills/stage-orchestra/SKILL.md` 본문은 2026-12-12 에 24535바이트다. 한도(W-00000454)를 넘지 않게 절차의 자리를 고른다.

## Success criteria

- PO 세션이 서브세션에 맡겨 닫은 카드의 기록에 그 서브세션의 비용이 있다, 비용을 얻지 못한 세션은 얻지 못했다는 것이 있다

## Next action

- 닫혔다. PR 로 main 에 합친다.
- 2026-12-15 session_018VXR6SLvJzNujdbbCXgtLU (pm): 구현 전에 결정 셋(D1~D3)을 요청함. 보관된 세션도 `get_session` 의 `external_metadata.usage.cost_usd` 를 준다(W-00000461 의 PM 세션 4.28970752). 첫 턴이 진행 중인 세션에는 `usage` 키가 없다. 세션 보관은 카드가 머지된 뒤라 최종값을 쓰려면 커밋이 하나 더 필요하다고 보고함.
- 2026-12-15 사용자가 추천 묶음을 고름("추천 A A A로 답하기"). DE-00000112 에 기록하고 PM 세션에 보냄.
- 2026-12-15 session_018VXR6SLvJzNujdbbCXgtLU (pm): a60a1716 을 보고함. DE-00000112 대로 `stage/operations/cloud-execution.md` 의 "Sessions on the card" 에 비용 꼬리 형식과 "Close a PM session's card" 의 `before_closing` 첫 항목을 더하고 CHANGELOG 줄을 씀. `## Sessions` 를 말하는 다른 자리(SKILL.md, subsession_brief.py, start_work.py, 카드 템플릿, SCHEMA_V5.md, BLUEPRINT.md)는 그 절을 가리키기만 해서 결정의 표가 정확하다고 셈. 성공 기준을 채웠다고 함. 범위 밖 없음.
- 2026-12-15 PO 세션이 a60a1716 을 01e533ac 로 squash 하고, 새 절차의 첫 적용으로 `get_session(session_018VXR6SLvJzNujdbbCXgtLU)` 의 `external_metadata.usage.cost_usd` 1.78574086 을 읽어 `## Sessions` 줄에 `— cost 1.79 USD at close 2026-12-15` 를 붙였다.
- Follow-up candidates: registered 0, discarded 0

## Verification` 의 `- Cost at close` 줄), 강제 수준(D3: A 절차 문서만(PM 추천) / B close_work.py 나 audit 가 검사)
## Related truth

## Sessions

- session_018VXR6SLvJzNujdbbCXgtLU — pm — 2026-12-15 — opened from the index: none — cost 1.79 USD at close 2026-12-15

## Progress

### Executor report at close — 2026-12-15

```
What changed: `stage/operations/cloud-execution.md` "Sessions on the card" gains a cost tail on every non-`po` session line the PO session handed the card to: `— cost <usd> USD at close <date>` from `get_session`'s `external_metadata.usage.cost_usd` rounded to two decimals, or `— cost not available: <reason>` when the result has no usage or the call fails; the example block shows both forms, and a paragraph states the value is a snapshot that leaves out later turns and the PO session's own cost, and that sub-agent cost inside `usage` is unconfirmed. "Close a PM session's card" `before_closing` gains a first `always:` item: append the tail for each non-`po` line without one and commit it before `close_work.py`. `stage/CHANGELOG.md` `## Unreleased` names the change.
Why: W-00000463's success criterion that a card the PO session closed after delegating carries each subsession's cost, or that it could not be read.
Decisions made: Followed DE-00000112 (D1-A read right before close, D2-A tail on the `## Sessions` line, D3-A documents only). Sites counted: every other mention of `## Sessions` (`stage-orchestra` SKILL.md "Keep the records current", `subsession_brief.py`, `start_work.py`, the three v4 card templates, `SCHEMA_V5.md`, `BLUEPRINT.md`) links to "Sessions on the card" or only names the section, so only `cloud-execution.md` and `CHANGELOG.md` changed; `stage-orchestra` SKILL.md stays at 24535 bytes. How-details in the one file: a session working alone on the device writes no tail; the tail is checked by no script. No path outside the card's scope changed.
Work not done: No code check (D3-A). The first trial is this card's own close, where the PO session writes this PM session's cost. Whether sub-agent cost is inside a session's `usage` was not checked. Windows and macOS runs are left to CI.
```

## Verification

- Checks at close 2026-12-15: 3 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-15 by claude_review_companion: approved (1 PASS ran)
- Load at close 2026-12-15: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
- The close review was a same-model review (Claude stand-in `claude_review_companion.py` through `STAGE_CODEX_COMPANION`, because the routed Codex companion is not installed in this cloud session), not a cross-venue one.
