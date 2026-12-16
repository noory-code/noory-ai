---
id: W-00000465
title: PM 세션이 카드마다 읽고 지켜야 하는 규칙을 줄인다
kind: development
venue: claude
environment: cloud
milestone: M-00000006
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -q"
  - "python3 -m unittest discover -s stage/hooks/tests -q"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000465
promotion: deferred
review: passed
scope: stage/scripts,stage/hooks,stage/operations,stage/docs/BLUEPRINT.md,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000114,DE-00000115
---

# W-00000465 PM 세션이 카드마다 읽고 지켜야 하는 규칙을 줄인다

## Purpose

PM 세션이 카드를 맡을 때 읽고 지켜야 하는 규칙을 코드가 강제할 것, 판단을 위한 짧은 산문, 근거로 내릴 것으로 나눠, PM 이 자기 일이 아닌 규칙과 코드가 이미 막는 규칙을 읽지 않게 한다

## Actions


## User value


## Scope

### Included

- 사용자가 2026-12-15 PO 세션의 브레인스토밍에서 '빼기와 측정' 을 고르고("빼기와 측정 파기", "니가 일을 더 잘하기 위해서 뭘해야하는지 진짜 고민해서 해야한다."), 닫기 명령(W-00000464) 다음으로 "규칙 정리 카드로" 를 골랐다. 계획 세션 session_018VXR6QvFUgrxRdMA3hTJyx 가 읽는 사람 단위 두 장으로 쪼갰고, 사용자가 "추천 묶음으로 등록" 을 골랐다(DE-00000114).
- 나누는 셋: 코드가 강제할 수 있는 규칙은 스크립트나 감사로 옮기고 문서에서 지운다. 판단이 필요한 규칙은 짧은 산문으로 남긴다. 왜 그렇게 정했는지(R-id 인용, 사례)는 규칙 줄 끝의 R/DE id 로만 남긴다(새 근거 문서 없음). 코드로 옮긴 규칙의 거부 메시지는 근거 id 를 찍는다.
- 근거(2026-12-15, PO 세션 확인): `subsession_brief.py` 의 PM 브리프가 'Read first' 로 `stage/operations/cloud-execution.md`(551줄, 34,576B)를 통째로 준다. 그 문서의 189~548행(Close, Close a PM session's card, 다시 가져오기, 사용자 기계를 기다리는 카드의 머지, Merge a pull request)은 PO 가 하는 일이다. 인용이 몰린 곳: cloud-execution.md 에 R-id 10개, DE-id 18개.
- W-00000460, W-00000461, W-00000463 의 거부와 누락 중 PM 쪽 원인이 된 규칙.

### Excluded

- PO 의 닫기와 머지 절차의 정리(W-00000466), verify·plan·research 브리프, `close_pm_card.py` 의 단계 재검토.

## Risks

- 세 번째 성공 기준은 머지 뒤에야 관찰된다. 코드는 머지하고 카드는 PM 카드 3장을 닫을 때까지 열어 둔다.
- 지난 세 카드의 거부와 누락은 거의 PO 쪽에서 났다. 이 카드는 바이트를 줄여도 거부 수를 움직이지 못할 수 있다.
- 근거로 내린 규칙의 사고를 세션이 잊어 같은 실수가 다시 날 수 있다(DE-00000114 의 틀렸다고 볼 관찰).
- 거부의 원인이 규칙의 양이 아니라 모호함이면 줄이기보다 고치기가 맞다. 분류 목록에 원인 규칙이 어느 쪽인지 적는다.

## Success criteria

- PM 브리프가 처음에 통째로 읽으라고 주는 Stage 문서의 바이트가 지금(브리프와 stage/operations/cloud-execution.md 34,576B)보다 줄었고, 전후 바이트가 카드의 Verification 에 있다
- PM 이 읽는 규칙마다 코드로 옮김, 판단 산문, 근거로 내림 중 하나로 나눈 목록이 카드에 있다. 코드로 옮긴 규칙은 어기면 스크립트나 감사가 실패하고 그 메시지가 근거 id 를 찍는다. 산문으로 남은 규칙은 판단이 필요한 이유가 한 줄 있다. 근거로 내린 규칙은 남은 줄 끝의 R/DE id 로 닿는다
- 이 카드 뒤에 PM 세션에 맡겨 닫은 카드 3장의 PM 쪽 누락과 게이트 거부 수가 이 카드의 기록에 있다

## Next action


- 2026-12-15 session_018VXR6PVebkFeHKgfn6AkXC (pm): 구현 전에 결정 넷(D1 브리프의 대체, D2 보고 양식 검사, D3 기록 필드 편집 금지, D4 분류 목록의 자리)을 요청함. PM 쪽 원인의 거부나 누락은 지난 네 카드에서 0건이라고 확인함.
- 2026-12-15 사용자가 PO 세션의 추천 묶음을 고름("내 추천 AABB로 답하기"). DE-00000115 에 기록하고 PM 세션에 보냄.

## Related truth

## Sessions

- session_018VXR6PVebkFeHKgfn6AkXC — pm — 2026-12-15 — opened from the index: none — cost 3.91 USD at close 2026-12-15

## Progress

- 2026-12-15 session_018VXR6PVebkFeHKgfn6AkXC (pm): 2c1a2aa8 을 보고함. PM 과 epic 브리프의 Read first 에서 `stage/operations/cloud-execution.md` 를 빼고, `import_executor_report.REPORT_LABELS` 에서 만든 보고 양식과 `import_executor_report.py --check` 를 브리프에 실음(DE-00000115 D1-A, D2-A). `--check` 는 import 와 같은 검증을 하고 아무것도 쓰지 않으며 거부 메시지가 SCHEMA_V4 와 DE-00000082 를 찍음. 남은 산문 줄 끝에 결정 id. 범위 밖 없음. 측정: 처음 통째로 읽는 Stage 문서 34,576B → 0B, 인덱스 앞 브리프 본문 5,585B → 5,987B, 브리프 전체 11,411B → 11,046B. 대가: 인덱스가 10,000자 상한에서 잘려 인덱스의 결정 제목이 14개에서 8개로 줄었다(PM 이 PO 판단으로 넘김).
- 2026-12-15 PO 세션이 인덱스 상충을 받아들였다. 결정 제목이 줄어도 카드의 decision_refs 는 Read first 로 들어가고, 줄어든 제목 때문에 빠뜨린 결정이 나오면 W-00000466 이나 이 카드의 세 번째 기준 관찰에 적는다.
- 2026-12-15 PO 세션이 2c1a2aa8 을 26e83284 로 squash 하고 그 커밋에서 다시 돌렸다: `python3 -m unittest discover -s stage/scripts/tests -q`(1113 OK, skipped 2), `python3 -m unittest discover -s stage/hooks/tests -q`(506 OK, skipped 2), `python3 stage/scripts/audit_stage.py --project-root .`(errors=0, warnings=32). fad8eae3 과 26e83284 에서 이 카드의 PM 브리프를 뽑아 비교했다: Read first 에서 `stage/operations/cloud-execution.md` 줄만 빠졌고 브리프는 11,563B → 11,079B(PO 의 브리프 인자로 잰 값).
- Rule classification (PM 보고, DE-00000115 D4-B 로 PO 가 옮김; 규칙 / 코드·산문·근거 / 자리 또는 id / 이유):
  - report form, one-line fields, None, Changed paths match the commits / code / `import_executor_report.py --check` and the PO's `prepare` import; refusal names SCHEMA_V4 and DE-00000082
  - push only to your own branch / prose / DE-00000082; the platform's git proxy refuses other branches, and no Stage script sees the push target (PO reclassified at close 2026-12-16: was `code`)
  - take ids only from the reserved block / prose / DE-00000082; `stage_record_ids.py --from-card` only prints the next id and nothing refuses an id outside the block (PO reclassified at close 2026-12-16: was `code`)
  - do not ask the user; relay the user's words / prose / DE-00000103; no script sees the conversation
  - what counts as a decision; send options before building / prose / DE-00000103; judging whether a choice is a decision is the rule
  - a one-file how-detail is yours / prose / DE-00000103; judging reversibility
  - split into pieces and specialists / prose / DE-00000103; judging whether the change splits
  - do not run start/register/close/archive / prose / DE-00000094; no script can tell it runs in a PM session (`prepare` refuses a card that is no longer active, later)
  - do not edit record fields, `## Progress`, `## Next action` / prose / DE-00000103, DE-00000115 D3-B; never broken in the last four cards
  - do not open or merge a pull request / prose / DE-00000094; no hook runs in the cloud
  - name scope crossings in `Decisions made:` / prose / W-00000382; judging which paths cross the scope
  - other-OS checks are the PO's / prose / judging which checks need another OS
  - no `- Checked` or `- User verdict` line / prose / `operations/review.md`; same reasoning as D3-B
  - report items to the PO session, then wait / prose / DE-00000102, DE-00000103; message content
  - cloud-execution.md "Execute": scope is checked at close; session index comes with the brief / rationale / DE-00000082, DE-00000100; no PM action
  - cloud-execution.md Policy, Register or start, Sessions on the card, Import, Close, Close a PM session's card, re-import, waiting merge, Merge a pull request / rationale for the PM (PO's rules, W-00000466) / DE-00000082, DE-00000094, DE-00000112, DE-00000113
- This change was merged without a close review.
- 세 번째 성공 기준은 이 카드의 변경이 머지된 뒤에야 돌 수 있는 시험이라(`operations/verification.md`, "Rules"), 카드를 연 채로 코드를 머지했고 이 카드에 대해 사용자에게 묻지 않았다.
- 2026-12-16 세 번째 표본(W-00000468)을 적고 닫기 리뷰로 닫음.
- 2026-12-16 닫기 리뷰가 성공 기준 2 를 거부함: `code` 로 분류한 두 규칙(자기 브랜치에만 push, 예약 블록의 id 만 쓰기)은 어겨도 Stage 코드가 근거 id 를 찍으며 실패하지 않는다. PO 세션이 두 규칙을 `prose` 로 다시 분류하고 이유를 적었다. 규칙 자체와 코드는 바꾸지 않았다.
- Follow-up candidates: registered 0, discarded 0

### Executor report at close — 2026-12-16

```
What changed: The PM and epic briefs of `stage/scripts/subsession_brief.py` no longer list `stage/operations/cloud-execution.md` (34,576 B) under "Read first"; a new "## Executor report" section carries the report form built from `import_executor_report.REPORT_LABELS` (review dispositions left out of a first report) and tells the session to run `import_executor_report.py <W-id> --check --commit <rev>...` before pushing. `import_executor_report.py` gains `--check`, which validates exactly as an import does, writes nothing, and on refusal names the contract (`docs/SCHEMA_V4.md` "### Executor report") and DE-00000082. Prose rules left in the brief end with their decision id (DE-00000094 lifecycle and pull request, DE-00000103 Progress/Next action, DE-00000082 own branch). `cloud-execution.md` "Execute" says a PM session does not read it. Tests: 3 new `--check` tests and 1 new brief test; 4 existing brief assertions follow the new wording. CHANGELOG `## Unreleased` names the change. Measured on this card: Stage documents read whole at the start 34,576 B -> 0 B; brief text before the session index 5,585 B -> 5,987 B (same records, DE-00000115 included); whole brief 11,411 B -> 11,046 B.
Why: W-00000465 - a PM session read a 34,576 B document for four lines that concern it; the report form it needs was not in that document at all (DE-00000114, DE-00000115).
Decisions made: Followed DE-00000115: D1-A (no new document, the form is generated from the importer's labels), D2-A (`--check`), D3-B (record fields, `## Progress`, `## Next action` stay one prose line; `--check` does not check them), D4-B (the rule classification follows this report as a `Rule classification:` block). How-details in one file each: `checked_report()` is split out of `import_report()` so both paths share one validation; the refusal suffix is one constant; placeholders are `...` to keep the brief short. No path outside the card's scope changed.
Work not done: The third success criterion (PM-side misses and gate refusals over the next three PM cards) can only be observed after the merge. Windows and macOS runs are left to CI.
```

## Verification

- Close review 2026-12-16: a same-model review through `stage/scripts/claude_review_companion.py`, not a cross-venue one; this cloud environment has no Codex companion

- Observed 2026-12-16 by PO session (sample 3 of 3, W-00000468, PM session session_018VXR6QnfaABUPy6DM8Wv46): PM 쪽 누락 0, PM 쪽 원인의 게이트 거부 0. PM 은 구현 전에 결정을 물었고, `import_executor_report.py --check` 를 통과시켰으며, 범위 밖에 새로 만든 공용 시험 도우미 `stage/scripts/tests/process_tree_timing.py` 를 보고서의 Decisions made 에 적었다. 그 카드의 거부 하나(닫기 리뷰가 성공 기준 3 의 근거 없음으로 거부)는 PO 세션이 PR 을 열기 전에 `finish` 를 돌린 탓이다. 세 표본 합계: PM 쪽 누락 0, PM 쪽 거부 0. 이 카드 앞의 네 카드도 0 이었으므로 이 수로는 줄었는지 보이지 않는다. 보이는 것은 PM 이 Stage 문서를 처음에 통째로 읽지 않고도(34,576B → 0B) 누락이 늘지 않았다는 것이다.

- Observed 2026-12-15 by PO session (sample 2 of 3, W-00000467, PM session session_018VXR6RoPVwhq8MvG83teow): PM 쪽 누락 0, PM 쪽 원인의 게이트 거부 0. PM 은 `--check` 를 통과시켰고 결정 넷을 구현 전에 물었으며, 성공 기준 3 을 검사를 끄고 켜서 직접 확인했다. 범위 밖 변경 없음.

- Observed 2026-12-15 by PO session (sample 1 of 3, W-00000462, PM session session_018VXR6SeDNfH17YYsuEguTz): PM 쪽 누락 0, PM 쪽 원인의 게이트 거부 0. PM 은 `import_executor_report.py --check` 를 돌려 통과시켰고 결정 둘을 구현 전에 물었으며 범위 밖 변경이 없었다. 덧붙임: 그 PM 의 브리프 색인에 DE-00000110 이 없었고 카드 본문이 가리켜서 열었다(이 카드가 색인의 결정 제목을 14개에서 8개로 줄인 대가와 맞물림, 누락은 일어나지 않음).

- Review at close 2026-12-16 by claude_review_companion: rejected (1 PASS ran, 2 FAIL ran, 3 PASS read)

- Checks at close 2026-12-16: 3 passed — `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-16 by claude_review_companion: approved (1 PASS ran, 2 PASS ran, 3 PASS read)
- Load at close 2026-12-16: attempts 2, review FAIL rounds 1, repeated findings unknown, driver rounds 0, driver failures 0 (timed out 0)
