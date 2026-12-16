---
id: W-00000468
title: Windows 에서 제한 시간을 넘긴 프로세스 트리 종료 시험이 가끔 실패하는 원인을 가린다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/hooks/tests -q"
  - "python3 -m unittest discover -s stage/scripts/tests -q"
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000468
promotion: deferred
review: passed
scope: stage/hooks/stage_process.py,stage/hooks/tests/test_stage_process.py,stage/scripts/tests/test_drive.py,stage/scripts/tests/test_close_work.py,stage/CHANGELOG.md,.stage/state/observations/O-00000063.md
promotes:
decision_refs: DE-00000119
---

# W-00000468 Windows 에서 제한 시간을 넘긴 프로세스 트리 종료 시험이 가끔 실패하는 원인을 가린다

## Purpose

Windows CI 에서 프로세스 트리 종료 시간을 재는 시험이 서로 다른 PR 에서 두 번 실패하고 재실행에서 통과했는데(O-00000063: 실행 48511572950 작업 149030893495 의 test_close_work.py direct 경우, 실행 49455008714 작업 152237697839 의 test_drive.py escalate 경우 3.235 not less than 2.0), 테스트가 시간을 빠듯하게 재는지 run_bounded 가 제한 시간 안에 트리를 끝내지 못하는지 아직 모른다.

## Actions


## Scope

### Included


### Excluded


## Success criteria

- 두 실패 각각에서 제한 시간 뒤 시간이 어디에 쓰였는지(taskkill, 출력 비우기 DRAIN_SECONDS, 인터프리터 시작 등)를 실패한 작업의 로그나 코드 근거로 밝힌다. 밝히지 못하면 무엇을 시도했고 왜 못 밝혔는지를 보고서에 적고, 그 경우 원인을 아는 척하는 수정은 넣지 않는다
- 고친 것이 테스트의 시간 기준이면 그 기준이 제품 계약(제한 시간 뒤 트리가 끝나는 시점)을 여전히 검증한다는 근거가 보고서에 있고, 고친 것이 run_bounded 면 Linux 시험이 그 동작을 고정한다. 제한 시간만 늘리고 근거가 없는 수정은 이 기준을 채우지 못한다
- PO 가 연 PR 의 Windows CI 작업이 첫 시도에 모두 통과한다. 한 번 통과는 결함이 사라졌다는 증거가 아니므로, O-00000063 은 열어 두고 Next action 에 이후 실패를 이어 적는 방법을 남긴다

## Sessions

- session_018VXR6QnfaABUPy6DM8Wv46 — pm — 2026-12-15 — opened from the index: O-00000063 — cost 3.41 USD at close 2026-12-16

## Progress

- 2026-12-15 session_018VXR6QnfaABUPy6DM8Wv46 (pm): 원인 분석을 보내고 결정을 기다림. 두 작업의 로그에는 확인문만 있고 시간 내역이 없음. 첫 번째 실패는 `elapsed < 2.0` 을 통과하고 표식만 생겨 출력 비우기가 아니라 taskkill 이 늦은 것, 두 번째(3.235초)는 (a) taskkill 약 2.2초 또는 (b) taskkill 목록 뒤에 생긴 손자가 살아남아 출력 비우기가 2초를 채운 것으로, 로그로 가를 수 없음. 시험의 2초 기준은 코드가 약속하는 것보다 빡빡함.
- 2026-12-15 사용자가 PO 세션에서 1안을 고정 기준으로 고름(DE-00000119). PM 원안은 측정한 kill 시간을 기준에 더하는 것이었음.
- 2026-12-15 session_018VXR6QnfaABUPy6DM8Wv46 (pm): fc0e3ffb 를 보고함. 새 `stage/scripts/tests/process_tree_timing.py` 가 `run_bounded` 의 `kill_process_tree` 와 `_drain` 시간을 재고, 기준(제한 + `DRAIN_SECONDS` = 3.0초), 표식 시점(기준 + 0.5초), 표식 확인 시점을 정함. `test_close_work.py` 와 `test_drive.py` 의 세 시험이 이를 쓰고, 두 확인문에 시간 내역을 붙임. O-00000063 에 분석과 (a)/(b) 를 가리는 Next action 을 적음. `stage_process.py` 는 바뀌지 않음. Linux 에서 `stage_process` 를 W-00000381 이전 동작으로 되돌리면 세 경우가 모두 실패하고(3.53초, 3.56초, 살아남은 표식), kill 에 2.2초를 넣으면 시간 내역과 함께 실패함을 봄. 범위 밖: 공용 도우미 `process_tree_timing.py` 를 새로 만듦(두 시험 파일의 SSOT).
- 2026-12-16 PO 세션이 `close_pm_card.py prepare` 로 5f8a7cfb 에 squash 하고 세 검사를 다시 돌려 통과를 봄.
- 2026-12-16 PO 세션이 본 한계: 고정 기준 3초는 두 번째 실패(3.235초)와 같은 일을 여전히 실패시킨다. 이 카드는 그 실패를 없애지 않고 다음 실패가 원인을 말하게 했다. Windows CI 는 PO 세션이 PR 에서 본다(성공 기준 3).
- Follow-up candidates: registered 0, discarded 0

### Executor report at close — 2026-12-16

```
What changed: Added stage/scripts/tests/process_tree_timing.py, which wraps run_bounded's kill_process_tree and _drain with timers (mock.patch.dict on run_bounded.__globals__) and derives the bound (limit + DRAIN_SECONDS read from stage_process, 3.0s), the marker delay (bound + 0.5s) and the marker check time (limit + delay + 0.5s). test_close_work.py's run_check tree test and test_drive.py's assert_timeout_ends_the_process_tree (close and escalate) use them, replacing the literal 2.0s bound and 1.5s/2s marker delays, and both assertions carry the breakdown "limit, elapsed, bound; kill_process_tree time; drain time of DRAIN_SECONDS, timed out yes/no". O-00000063 gains the analysis as evidence and a Next action that maps the next failure's breakdown to (a) slow taskkill or (b) an escaped descendant (then a Job Object card). CHANGELOG Unreleased entry added. stage_process.py behaviour unchanged.
Why: Failure 1 (job 149030893495, test_close_work direct) passed elapsed < 2.0 and failed only on the marker; a surviving descendant holding the pipes would have made _drain wait DRAIN_SECONDS and elapsed exceed 3.0, so the kill landed more than ~0.5s after the 1s limit (taskkill start and tree walk), after the 1.5s marker. Failure 2 (job 152237697839, test_drive escalate, 3.235s) is 1s + 2.235s: either (a) taskkill took ~2.2s or (b) a grandchild spawned after taskkill's snapshot survived and _drain waited its full 2.0s; the log cannot tell them apart. Both tests asserted a bound tighter than run_bounded allows (limit + taskkill + DRAIN_SECONDS). The fixed bound still catches W-00000381's defect: a call that waits for its descendant returns at or after the descendant's marker delay (3.5s) > bound 3.0s; checked on Linux by reverting stage_process to kill only the direct child and drain without a limit, which failed all three cases (3.53s, 3.56s, and a surviving marker), and by a 2.2s sleep in kill_process_tree, which failed with "kill_process_tree 4.200s; drain 0.001s, timed out: no".
Decisions made: DE-00000119 (PO session, user's choice 2026-12-15): test-side fix with a fixed bound from DRAIN_SECONDS, timing breakdown only in the message, marker delay raised (~+2.5s per test). Outside the card's scope: added stage/scripts/tests/process_tree_timing.py so the bound, marker timing and breakdown have one source for both test files (SSOT) instead of duplicated helpers.
Work not done: The Windows CI jobs (test (windows-latest, ...) shards running test_close_work.py and test_drive.py) cannot run here; the PO session reads them on the PR. With the fixed bound a recurrence of failure 2 under cause (a) still fails (by design), now with the breakdown that settles (a) vs (b).
```

## Verification

- Observed 2026-12-16 for success criterion 3 (PO 가 연 PR 의 Windows CI 작업이 첫 시도에 모두 통과한다): held. Where: PR noory-code/noory-ai#182, head fc708c78, stage workflow run 49680024028 attempt 1. Action: PO session read the check runs on the head with `gh api repos/noory-code/noory-ai/commits/fc708c78d9c01e780f8645f72157682ffe97da72/check-runs?per_page=100` and the job logs. Showed: all 12 `test (windows-latest, ...)` jobs (3.9 shards 1-6, 3.12 shards 1-6) plus `windows-latest, 3.11` and `3.12` concluded success on attempt 1; scripts shards 2/6, 3/6, 4/6, 6/6 on 3.12 logged `Ran 188-189 tests ... OK`. One first-try pass is not evidence the flake is gone; O-00000063 stays open with its Next action.

- Close review 2026-12-16: a same-model review through `stage/scripts/claude_review_companion.py`, not a cross-venue one; this cloud environment has no Codex companion

- Review at close 2026-12-16 by claude_review_companion: rejected (1 PASS read, 2 PASS ran, 3 FAIL unable)

- Checks at close 2026-12-16: 2 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`
- Review at close 2026-12-16 by claude_review_companion: approved (1 PASS read, 2 PASS ran, 3 PASS read)
- Reviewer traces at close 2026-12-16: commands naming GitHub 1
- Load at close 2026-12-16: attempts 2, review FAIL rounds 1, repeated findings unknown, driver rounds 0, driver failures 0 (timed out 0)
