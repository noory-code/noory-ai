---
id: W-00000461
title: 검사 명령이 있는 카드는 닫기 리뷰어가 한 기준도 실행하지 않으면 닫히지 않는다
kind: development
venue: claude
environment: cloud
milestone: M-00000006
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -p test_close_work_ran_floor.py -q"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000461
promotion: deferred
review: passed
scope: stage/skills/stage-retrospective,stage/operations,stage/scripts,stage/CHANGELOG.md,.stage/settings.json,stage/templates,stage/docs/BLUEPRINT.md
promotes:
decision_refs: DE-00000111
---

# W-00000461 검사 명령이 있는 카드는 닫기 리뷰어가 한 기준도 실행하지 않으면 닫히지 않는다

## Purpose

M-00000006 의 완료 기준 '닫기 리뷰어가 카드의 검사를 직접 실행하지 못하면 리뷰가 통과하지 않고' 가 서게, 검사를 하나도 실행하지 않은 닫기 리뷰가 승인으로 통과하는 길을 막는다

## Actions


## User value


## Scope

### Included

- 지금의 계약: 리뷰어가 스스로 `unable` 이라 적은 기준만 FAIL 이 된다(`stage/skills/stage-retrospective/close_work.py:376`). 실행하지 않고 `read` 라 적은 기준은 통과한다.
- 바닥을 넣는 조건은 이미 정해져 있었다: `.stage/research/review-judgment/measurement.md` 의 "넣는 쪽으로 바꿀 관측: 검사 명령이 있는 카드의 닫기 리뷰 줄에 `ran` 이 하나도 없는 승인이 한 번 나옵니다."
- 그 조건이 섰다: W-00000442 는 `acceptance` 에 `python3 stage/scripts/audit_stage.py --project-root .` 가 있었고 `- Review at close 2026-12-03 by claude_review_companion: approved (1 PASS read, 2 PASS read, 3 PASS read)` 로 승인됐다(`.stage/official/work/archive/items/W-00000442/_story.md:8,88`).
- 같은 문서가 넣을 때 정할 것으로 남긴 질문: "실행이 필요한 기준이 있는 카드"를 무엇으로 가릴지. `acceptance` 로 가리면 `audit_stage.py` 하나가 검사인 설계 카드도 뜻 없는 실행을 하게 된다. 맡은 세션이 선택지와 추천을 PO 세션에 보낸다.

### Excluded


## Risks


## Success criteria

- 검사 명령이 있는 카드에서 리뷰어가 어느 기준도 ran 으로 판정하지 않은 승인은 닫기를 통과하지 못한다
- 검사 명령이 없는 카드, 그리고 카드에 기록된 확인(- Checked, - User verdict, - Observed)으로 read 통과한 기준의 지금 판정은 바뀌지 않는다

## Next action

- 닫혔다. PR 로 main 에 합친다.
## Related truth

## Sessions

- session_018VXR6P1tzkNy94xWhewwbT — pm — 2026-12-12 — opened from the index: none

## Progress
- 2026-12-12 session_018VXR6P1tzkNy94xWhewwbT (pm): 구현 전에 결정 셋(D1~D3)을 요청함. 보관 카드 25장의 `- Review at close` 줄 전수에서 ran 없이 approved 된 줄은 3건(W-00000407, W-00000418: acceptance 없음; W-00000442: acceptance 가 audit_stage.py 하나). W-00000442 의 세 기준은 review.md 규칙으로 read 가 맞는 기준이라, PM 추천안 B 로는 과거 기록에서 걸리는 승인이 0건이라고 보고함.
- 2026-12-12 사용자가 추천 묶음을 고름("추천대로 B 묶음으로 답해 주세요"). DE-00000111 에 기록하고 PM 세션에 보냄.
- 2026-12-12 session_018VXR6P1tzkNy94xWhewwbT (pm): 8b76e287 을 보고함. DE-00000111 대로 만들었고 두 성공 기준을 채웠다고 함. 새 모듈 `stage/scripts/ran_floor.py`, `close_work.py` 가 리뷰 뒤에 하한을 건다, 면제 목록이 틀리면 audit `REVIEW004` 와 `close_work.py` 가 멈춘다, `operations/review.md` 에 "The `ran` floor" 절. 범위 밖으로 `stage/docs/BLUEPRINT.md` 층 표에 새 파일을 더함(stage/CLAUDE.md 의 요구; PO 세션이 scope 에 더함). PM 이 정한 것: 하한을 scripts/ 의 모듈에 두기, `run_close_review` 반환 형태는 그대로, 하한 거절 줄에 꼬리말 없음, `--check` 는 세지 않음 — PO 세션은 DE-00000111 안의 how-detail 로 보았다. 남긴 일: 드라이버의 루프 안 리뷰(`driver_review.py`)는 하한을 걸지 않는다(자동 실행 카드도 `close_work.py` 의 리뷰에서 걸린다).
- 2026-12-12 PO 세션이 8b76e287 을 d37a5fd5 로 squash 하고 다시 확인함: 새 시험 OK, `audit_stage.py` errors=0. `ran_floor.floor_error` 를 직접 불러 기록 점검만 있는 카드는 걸리지 않고, 시험 명령이 있는 카드는 모두 read 면 걸리고, ran 하나 또는 `- Checked` 를 댄 read 면 걸리지 않음을 봄. 보관 카드에서 method 표시가 있는 승인 28줄 중 하한이 거절할 줄은 0줄(method 표시가 없는 옛 승인 14줄은 하한이 읽을 표시가 없어 세지 않음).
- Follow-up candidates: registered 0, discarded 0

### Executor report at close — 2026-12-12

```
What changed: Added `stage/scripts/ran_floor.py`, which computes the `ran` floor of DE-00000111: an approving verdict fails when the card's `acceptance` stores a command outside `review.ran_floor_exempt_checks` (matched after collapsing whitespace) and no criterion has method `ran`, unless every criterion is `read` and each reason names a recorded-check line kind (`- Checked`, `- User verdict`, `- Observed`). `close_work.py` validates the exempt list before the checks run (fails closed), applies the floor after a review that otherwise passes on both the autonomous and the `review: pending` path, and records a floor rejection as `rejected` with the verdict's own marks. The audit reports a malformed list as `REVIEW004` (error). `.stage/settings.json` exempts `python3 stage/scripts/audit_stage.py --project-root .`; both settings templates ship `[]`. `operations/review.md` gains "The `ran` floor" and its pass rule names the floor. CHANGELOG `## Unreleased` and the BLUEPRINT layer table name the change. New tests: `stage/scripts/tests/test_close_work_ran_floor.py` (16).
Why: W-00000461's success criteria and M-00000006's completion criterion that a close review which could not run the card's checks does not pass.
Decisions made: Followed DE-00000111 (D1-B, D2 exact match `review.ran_floor_exempt_checks`, D3 reason names the line kind). How-details settled in one file each: the floor lives in `stage/scripts/ran_floor.py` (not in `close_work.py`) so the audit can share the list validation; the floor runs in `close_work.py` `main` after either review path, leaving `run_close_review`'s return shape unchanged; a floor rejection is written as `rejected (<marks>)` with no suffix because `work_load.py` requires the line to end at `)`; only stored `acceptance` counts, not `--check`. Crossing outside scope: `stage/docs/BLUEPRINT.md` gains `scripts/ran_floor.py` in the 검증 row, because `stage/CLAUDE.md` requires a new code file under `scripts/` to be added to the layer table in the same change. `stage/skills/stage-audit/SKILL.md` was not changed: its code table does not list REVIEW001/REVIEW002 either.
Work not done: The driver's in-loop review acceptance (`stage/scripts/driver_review.py`) does not apply the floor; an autonomous card that the driver's reviewer approves without `ran` fails at `close_work.py`'s own review instead. The review command prompts in settings were not changed to mention the floor. Windows and macOS runs of the new tests are left to CI. No real close review was run against the floor.
```

## Verification

- Checks at close 2026-12-12: 4 passed — `python3 -m unittest discover -s stage/scripts/tests -p test_close_work_ran_floor.py -q`; `python3 stage/scripts/audit_stage.py --project-root .`; `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`
- Review at close 2026-12-12 by claude_review_companion: approved (1 PASS ran, 2 PASS ran)
- Load at close 2026-12-12: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
- The close review was a same-model review (Claude stand-in `claude_review_companion.py` through `STAGE_CODEX_COMPANION`, because the routed Codex companion is not installed in this cloud session), not a cross-venue one. It was the first close under the `ran` floor this card adds: the card stores a check outside `review.ran_floor_exempt_checks`, and the reviewer judged both criteria with method `ran`.
