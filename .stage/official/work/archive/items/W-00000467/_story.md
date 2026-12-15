---
id: W-00000467
title: 카드를 등록하거나 시작할 때 감사가 뒤늦게 잡던 실수를 그 자리에서 막는다
kind: development
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -q"
  - "python3 -m unittest discover -s stage/hooks/tests -q"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000467
promotion: deferred
review: passed
scope: stage/skills/stage-work,stage/scripts,stage/hooks,stage/docs/BLUEPRINT.md,stage/CHANGELOG.md
promotes:
decision_refs:
decision_refs: DE-00000118
---

# W-00000467 카드를 등록하거나 시작할 때 감사가 뒤늦게 잡던 실수를 그 자리에서 막는다

## Purpose

PO 세션이 카드를 등록하거나 시작하는 명령이, 지금은 커밋과 푸시 뒤의 감사나 사람의 눈에야 드러나는 실수(결정 기록 하나를 두 카드에 거는 것, 클라우드에서 환경 없이 등록해 잘못된 venue 로 바로 시작되는 것)를 파일을 바꾸기 전에 거부하거나 알린다

## Actions


## User value


## Scope

### Included

- 사용자가 2026-12-15 PO 세션에서 이 카드를 다음으로 정함("시작 점검 카드 진행"). PO 세션이 W-00000466 보고와 W-00000462 뒤에 후보로 올렸다.
- 증거 1 (WORK015, 2026-12-15): PO 세션이 DE-00000114 를 W-00000465 와 W-00000466 두 카드의 `decision_refs` 에 걸었다. 계획 카드는 감사가 보지 않아 `start_work.py W-00000466` 뒤에야 감사가 `ERROR WORK015 ... Decision record work_item does not match the work item: W-00000465` 를 냈고, PO 세션은 오류가 있는 채로 커밋하고 푸시했다(d54205fb). 38d89f17 에서 W-00000466 의 연결을 빼서 고쳤다.
- 증거 2 (DECISION001, 같은 날): DE-00000114 의 `work_item: W-00000465` 가 계획 상태의 W-00000465 를 가리킬 때 감사가 `Decision record work_item references a missing work item` 을 냈다. 카드를 시작하자 사라졌다.
- 증거 3 (환경 누락, 2026-12-12): W-00000461 을 클라우드 세션에서 `--environment cloud` 와 `--backlog` 없이 등록해 카드가 venue codex 로 바로 active 가 됐다. 거부는 없었다. PO 세션이 디렉터리를 지우고 `--id W-00000461 --backlog` 로 다시 등록했다.
- 이 카드는 W-00000465 와 W-00000466 의 세 번째 기준(이후 닫는 카드 3장)의 두 번째 표본이 된다.

### Excluded

- 감사 코드 전체의 정리, 다른 감사 오류를 명령으로 옮기는 일.

## Risks

- 검사를 더하는 카드라 W-00000465, W-00000466 의 빼기와 방향이 반대로 보일 수 있다. 근거가 있는 실수(위 증거)만 막고, 감사가 이미 하는 검사를 명령에서 같은 코드로 부르는 쪽을 먼저 본다(SSOT).
- 클라우드 세션인지 아는 방법이 호스트마다 다르면 오탐이 난다.

## Success criteria

- 결정 기록을 이미 다른 카드에 묶인 채로 카드의 decision_refs 에 걸고 그 카드를 시작하면, 시작 명령이 카드를 옮기기 전에 거부하고 그 메시지가 어느 카드에 묶였는지와 근거 id 를 보인다
- 클라우드 세션에서 --environment 없이 카드를 바로 시작하는 등록을 하면, 등록 명령이 카드를 만들기 전에 거부하거나 무엇을 붙여야 하는지 알린다
- 2026-12-15 의 두 실수(W-00000466 의 WORK015, W-00000461 의 환경 누락)를 테스트가 재현하고, 새 검사 없이는 그 테스트가 실패한다

## Next action

- 2026-12-15 session_018VXR6RoPVwhq8MvG83teow (pm): 구현 전에 결정 넷(D1 빈 work_item, D2 검사 코드의 자리, D3 클라우드 세션 알아보기, D4 시작 명령에도 같은 검사)을 요청함. 증거 2(DECISION001)는 성공 기준 밖이라 후속 후보로 남김.
- 2026-12-15 사용자가 추천 묶음을 고름("추천대로 답하기"). DE-00000118 에 기록하고 PM 세션에 보냄.

## Related truth

## Sessions

- session_018VXR6RoPVwhq8MvG83teow — pm — 2026-12-15 — opened from the index: none — cost 4.92 USD at close 2026-12-15

## Progress

- 2026-12-15 session_018VXR6RoPVwhq8MvG83teow (pm): 8dbe63c0 을 보고함. `stage/hooks/stage_work.py` 의 `decision_backlink_error` 를 감사의 WORK015 와 `start_work.py` 가 함께 부르고, `start_work.py` 는 다른 카드에 묶인 결정을 카드를 옮기기 전에 거부함(빈 work_item 은 안내 한 줄). `cloud_environment_error` 가 `CLAUDE_CODE_REMOTE=true` 이고 environment_venues 에 cloud 가 있을 때 `register_work.py`(id 예약 전)와 `start_work.py` 에서 환경 없는 즉시 시작을 거부함. Codex 클라우드 한계는 docstring, stage-work SKILL.md, CHANGELOG 에 적음. 새 테스트 14개, 두 검사를 끄면 5개가 실패함(두 사고의 재현 포함). 스크립트 1130 OK, 훅 506 OK, 감사 errors=0. 한 파일 how-detail: 시작 때는 최상위 카드의 decision_refs 만 검사(에픽 자식은 감사가 계속 봄), 기존 `test_epic_story_review.py` 의 도우미가 `CLAUDE_CODE_REMOTE` 를 지움. 범위 밖 없음.
- 2026-12-15 PM 이 사용자 확인 거리로 올린 것: 클라우드 세션에서 story 아래 `--scale action` 등록도 `--environment cloud` 없이 거부된다(action 은 부모의 환경을 물려받지 않음). PO 세션이 DE-00000118 D3 를 문자 그대로 따른 결과이고 메시지가 붙일 것을 알려 준다고 보아 지금 동작을 유지했다. 사용자에게는 닫은 뒤 알린다.
- 2026-12-15 PO 세션이 `close_pm_card.py prepare` 로 953c5abe 에 squash 하고 세 검사를 다시 돌려 통과를 봄.
- Follow-up candidates: registered 0, discarded 1
  - discarded: DECISION001 이 계획 카드를 가리키는 결정의 work_item 을 '없는 카드' 로 본다(Scope 의 증거 2). 카드를 시작하면 사라지고 손해가 없었으며, 오늘 명령으로 다시 재현하지 않았고 열린 마일스톤의 완료 기준 줄도 없다(DE-00000102).

### Executor report at close — 2026-12-15

```
What changed: start_work.py refuses, before moving the card, a linked decision record whose work_item names another card (message names that card and WORK015); an empty work_item prints a reminder. The audit's WORK015 and start_work share decision_backlink_error in hooks/stage_work.py (re-exported by stage_guard; audit valid_venue_exception uses it too). cloud_environment_error in hooks/stage_work.py makes register_work.py (direct, after epic inheritance, before any id) and start_work.py refuse a card without an environment when CLAUDE_CODE_REMOTE=true and environment_venues declares cloud. SKILL.md documents it and the Codex-cloud limitation; CHANGELOG note under Unreleased.
Why: card W-00000467 success criteria 1-3; evidence WORK015 on W-00000466 (2026-12-15) and the environment-less registration of W-00000461 (2026-12-12).
Decisions made: DE-00000118 (D1-D4, made by the PO with the user). Settled here: only the top-level card's decision_refs are checked at start, because epic children get --decision appended and the audit still reports them. test_epic_story_review.py's run() helper strips CLAUDE_CODE_REMOTE so the suite is deterministic in a cloud container. No path outside the card's scope changed.
Work not done: DECISION001 on a decision pointing at a planned card (evidence 2) is left as a follow-up candidate per the PO. An --scale action registered under a cloud story is refused without --environment cloud (actions do not inherit the story's environment); kept literal to D3, sent to the PO for confirmation. Windows CI not run here.
```

## Verification

- Close review 2026-12-15: a same-model review through `stage/scripts/claude_review_companion.py`, not a cross-venue one; this cloud environment has no Codex companion

- Checks at close 2026-12-15: 3 passed — `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-15 by claude_review_companion: approved (1 PASS ran, 2 PASS ran, 3 PASS ran, 4 PASS read)
- Load at close 2026-12-15: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
