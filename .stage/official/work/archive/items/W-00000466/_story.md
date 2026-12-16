---
id: W-00000466
title: PO 세션이 카드를 열고 닫을 때 읽고 지켜야 하는 규칙을 줄인다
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
retrospective_ref: R-00000466
promotion: deferred
review: passed
scope: stage/skills/stage-orchestra,stage/operations,stage/scripts,stage/hooks,stage/docs/BLUEPRINT.md,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000116
---

# W-00000466 PO 세션이 카드를 열고 닫을 때 읽고 지켜야 하는 규칙을 줄인다

## Purpose

PO 세션이 stage-orchestra 스킬과 그것이 가리키는 operations 절에서 읽고 지켜야 하는 규칙을 W-00000465 와 같은 셋으로 나눠, 카드당 PO 의 도구 호출과 게이트 거부와 누락을 줄인다

## Actions


## User value


## Scope

### Included

- 사용자가 2026-12-15 PO 세션의 브레인스토밍에서 '빼기와 측정' 을 고르고("빼기와 측정 파기", "니가 일을 더 잘하기 위해서 뭘해야하는지 진짜 고민해서 해야한다."), 닫기 명령(W-00000464) 다음으로 "규칙 정리 카드로" 를 골랐다. 계획 세션 session_018VXR6QvFUgrxRdMA3hTJyx 가 읽는 사람 단위 두 장으로 쪼갰고, 사용자가 "추천 묶음으로 등록" 을 골랐다(DE-00000114).
- 나누는 셋: 코드가 강제할 수 있는 규칙은 스크립트나 감사로 옮기고 문서에서 지운다. 판단이 필요한 규칙은 짧은 산문으로 남긴다. 왜 그렇게 정했는지(R-id 인용, 사례)는 규칙 줄 끝의 R/DE id 로만 남긴다(새 근거 문서 없음). 코드로 옮긴 규칙의 거부 메시지는 근거 id 를 찍는다.
- W-00000465 가 정한 분류 방식을 따르고, W-00000465 가 PM 쪽을 빼낸 뒤의 cloud-execution.md 를 다룬다. W-00000465 의 결과를 보고 시작 여부를 정한다.
- 근거(2026-12-15): stage-orchestra/SKILL.md 24,535B, sessions-guide.md 5,915B, review.md 423줄 28,345B. W-00000460, W-00000461, W-00000463 의 닫기에서 PO 의 카드당 도구 호출 15번 안팎, 거부와 누락 7번(등록 쪽 셋, 닫기 쪽 넷). W-00000464 의 새 명령으로 닫은 카드는 10번, 거부 1번(R-00000464).
- 2026-12-15 W-00000465 를 연 채로 머지할 때(세 번째 기준이 머지 뒤 시험) `close_pm_card.py prepare` 는 보고 가져오기와 회고 예약까지 해서 이 길에 맞지 않았다. PO 세션이 fetch, 대조, squash, 검사를 손으로 했다("Merge a card that waits for the user's machine").

### Excluded

- stage-work, stage-drive 처럼 PO 와 PM 이 읽지 않는 스킬, 감사 코드 전체의 정리.

## Risks

- 세 번째 성공 기준은 머지 뒤에야 관찰된다. 코드는 머지하고 카드는 카드 3장을 닫을 때까지 열어 둔다.
- 근거로 내린 규칙의 사고를 세션이 잊어 같은 실수가 다시 날 수 있다(DE-00000114).

## Success criteria

- stage-orchestra 스킬과 그것이 가리키는 operations 절(cloud-execution.md 의 Close 와 Merge, review.md, before.md 의 해당 절)의 바이트가 줄었고, 전후 바이트가 카드의 Verification 에 있다
- PO 가 읽는 규칙마다 W-00000465 의 두 번째 성공 기준과 같은 셋으로 나눈 목록이 카드에 있다
- 이 카드 뒤에 PO 세션이 닫은 카드 3장의 카드당 PO 도구 호출 수와 게이트 거부 수가 W-00000460, W-00000461, W-00000463, W-00000464 의 값과 나란히 이 카드의 기록에 있다

## Next action


- 2026-12-15 session_018VXR6Rai1UQTZWLzXPCAZF (pm): 구현 전에 결정 넷(D1 닫기 전 손 확인 세 줄, D2 연 채 머지하는 절, D3 review.md 범위, D4 인수인계와 CI 세기)과 등록 쪽 거부가 무엇이었는지 질문을 보냄. 닫기 쪽 거부 넷은 이미 코드가 막는다고 확인함. PO 세션이 질문에 사실로 답함(목적 문장·kind 거부, `--environment` 누락, WORK015).
- 2026-12-15 사용자가 추천 묶음을 고름("추천대로 ABAA 답하기"). DE-00000116 에 기록하고 PM 세션에 보냄.

- 2026-12-15 사용자가 W-00000465 의 머지 뒤 이 카드를 시작하라고 정함("머지되면 W-466 시작해 주세요"). W-00000465 의 세 번째 기준(이후 PM 카드 3장)은 이 카드의 PM 카드부터 센다.

## Related truth

## Sessions

- session_018VXR6Rai1UQTZWLzXPCAZF — pm — 2026-12-15 — opened from the index: none — cost 5.59 USD at close 2026-12-15

## Progress

- 2026-12-15 session_018VXR6Rai1UQTZWLzXPCAZF (pm): 51451745 를 보고함(1ed71015 중간 산문 정리, 5a94b36c PO 브랜치 머지, 51451745 DE-00000116 적용). `close_pm_card.py finish` 가 `close_work.py` 전에 po 아닌 Sessions 줄의 비용 꼬리, verify 줄의 Observed 줄, Follow-up candidates 줄을 검사하고 거부 메시지에 DE-00000116 과 근거 id 를 찍음(테스트 3개). `before_closing` 은 코드가 못 보는 둘(사용자 기계 확인, 시험)만 남음. "Merge a card that waits for the user's machine" 은 자리와 제목을 두고 짧게 고쳤고, 그 길에서는 `prepare` 와 `finish` 를 둘 다 쓰지 않는다고 밝힘(코드 변경 없음). review.md 는 PO 가 읽는 두 절만 줄임. 범위 밖 없음. 후속 후보 없음: PO 가 알린 열기 쪽 누락 둘(`--environment` 누락, start 뒤에만 드러나는 WORK015)은 재현하지 않아 Work not done 에 적음.
- 2026-12-15 PO 세션이 51451745 를 934f5947 로 squash 하고 그 커밋에서 다시 돌렸다: `python3 -m unittest discover -s stage/scripts/tests -q`(OK, skipped 2), `python3 -m unittest discover -s stage/hooks/tests -q`(OK, skipped 2), `python3 stage/scripts/audit_stage.py --project-root .`(errors=0, warnings=32). 바이트 넷을 38d89f17 과 비교해 PM 의 값과 같음을 확인했다(SKILL.md, sessions-guide.md, cloud-execution.md, review.md).
- Rule classification (PM 보고, PO 가 옮김; 규칙 / 코드·산문·근거 / 자리 또는 id / 이유):
  - 비용 꼬리, verify 의 Observed 줄, Follow-up candidates 집계 줄 / code / `close_pm_card.py finish`; DE-00000116, DE-00000112, DE-00000101, DE-00000102
  - squash·검사·import·회고 예약·닫기·main 머지·푸시 / code / `close_pm_card.py`(DE-00000113)
  - promotion, Codex 동반, DECISION002, WORK022 거부 / code / close_work.py, close_pm_card.py, audit(이미 있음)
  - 리뷰어의 프로젝트 파일 변경·흔적·push/commit / code / close_work.py, claude_review_companion.py; 저장소 밖 변경은 rationale DE-00000101(막는 장치 없음)
  - 체크 파일이 카드에 안 옮겨짐 / code / close_work.py 가 멈추고 started_cards.py 가 나열
  - start 의 venue/environment 충돌, 다른 브랜치가 시작한 카드 / code / start_work.py(sessions-guide 에서 지움)
  - 원격에 예약 안 된 id / code+prose / register_work.py 의 `not reserved on the remote` 줄; 커밋·푸시 순서는 판단
  - 대화는 PO 에서만, 하위 세션 질문 중계 / prose / DE-00000103; 대화는 스크립트가 못 봄
  - 무엇이 결정인지, 위임 범위 / prose / DE-00000103; 위임이 덮는지 판단
  - 카드 등록 vs plan 세션, digest 에 사용자 말 인용 / prose / DE-00000103; 사용자 말이 기준을 다 말했는지 판단
  - 세션 vs 하위 에이전트, release_commit / prose / R-00000449, R-00000451; 변경이 한 명령인지 판단
  - PM 둘이 범위 겹치지 않게 / prose / 범위 겹침 해석
  - 인수인계의 세션 행 고르기, 대기 세션 읽기 / prose / DE-00000116 D4-A; 세션 목록은 MCP 도구라 스크립트 밖
  - PO 하나만, 이전 PO 처리 / prose / DE-00000103; 사용자 확인 필요
  - verify 세션을 언제 여는지 / prose / DE-00000101; 기준이 세션 전체로만 보이는지 판단
  - follow-up 후보 증거 판정 / prose / DE-00000102; 증거가 맞는지 판단
  - 사용자 기계·PO 기계·사후 시험 기준의 머지 경로 / prose / R-00000443, R-00000404, R-00000418, R-00000420; 기준 종류 판단
  - 기기 세션의 체크 파일 규칙 / prose / DE-00000105, DE-00000106; 브리프 없는 세션이 읽는 주소라 문서에 남음
  - PR 머지 전 base 머지, CI 잡 세기 / prose / DE-00000091, DE-00000107, R-00000372, DE-00000116 D4-A; gh 의존
  - 비용 꼬리가 스냅샷인 이유, 리뷰어 가드 표의 이유, 재-import 충돌 사례, release commit 이유, 대기 머지 도입 사례 / rationale / DE-00000112, DE-00000101, W-00000410, R-00000449, W-00000372, W-00000407
- This change was merged without a close review.
- 세 번째 성공 기준은 이 카드의 변경이 머지된 뒤에야 돌 수 있는 시험이라(`operations/verification.md`, "Rules"), 카드를 연 채로 코드를 머지했고 이 카드에 대해 사용자에게 묻지 않았다.
- 2026-12-16 세 번째 표본(W-00000468)을 적고 닫기 리뷰로 닫음.
- Follow-up candidates: registered 0, discarded 0

### Executor report at close — 2026-12-16

```
What changed: `stage/scripts/close_pm_card.py finish` now refuses before close_work.py runs while a `## Sessions` line other than `po` has no cost tail (DE-00000112), a `verify` line has no `- Observed ... by verify session <id>` line (DE-00000101), or `## Progress` lacks `- Follow-up candidates: registered <n>, discarded <m>` (DE-00000102); the refusal names DE-00000116 and each line's decision (new `records_before_close_errors`, 3 new tests in test_close_pm_card.py, the existing card fixture gains the lines). `stage/operations/cloud-execution.md`: "Close a PM session's card" step 3 states what finish checks and `before_closing` keeps only the user-machine and trial cases; "Merge a card that waits for the user's machine" keeps its place and title, states its three criterion kinds in one table, and says the path squashes and re-runs checks by hand and runs neither `prepare` nor `finish` (prepare imports and reserves the retrospective); "Merge a pull request", "Sessions on the card", "Close", "Import again" shortened with reasons left as R/DE ids. `stage/operations/review.md`: only "A check recorded on the card" and "What close writes on the card" shortened. `stage/skills/stage-orchestra/SKILL.md` and `sessions-guide.md` keep every rule in fewer words; take-over and CI counting stay prose (D4-A). Two wording pins in test_orchestra_skill.py follow the new text. CHANGELOG Unreleased entry. Bytes (38d89f1 -> this commit): SKILL.md 24,535 -> 16,699; sessions-guide.md 5,915 -> 4,597; cloud-execution.md 34,757 -> 26,058 (Sessions on the card 2,673 -> 1,553, Close 3,867 -> 2,846, Close a PM session's card 4,846 -> 3,439, Import again 2,241 -> 1,802, Merge a card that waits 10,704 -> 7,574, Merge a pull request 3,194 -> 1,612, Import the report 871 unchanged); review.md 28,345 -> 26,119 (A check recorded 5,337 -> 4,405, What close writes 4,646 -> 3,352); before.md 2,839 unchanged; total 96,391 -> 76,312.
Why: W-00000466 purpose: fewer rules for the PO session to read and fewer hand checks when it opens and closes a card (DE-00000114, DE-00000116).
Decisions made: Followed DE-00000116 D1-A, D2-B, D3-A, D4-A. How-details settled in one file each: the check lives in close_pm_card.py as `records_before_close_errors` and runs before the same-model Verification line is written; an older `verification session` Observed line also counts; before.md left unchanged because its "Follow-up candidates" section is the owner the other documents point at. No path outside the card's scope changed.
Work not done: The open-side misses the PO session named (W-00000461 registered without `--environment cloud` and started on venue codex; WORK015 surfacing only after start_work for a decision on two cards' decision_refs) are not changed: registration is outside this card's decided scope and each would need a decision. Success criterion 3 is observable only after the merge. Windows and macOS runs are left to CI.
```

## Verification

- Close review 2026-12-16: a same-model review through `stage/scripts/claude_review_companion.py`, not a cross-venue one; this cloud environment has no Codex companion

- Observed 2026-12-16 by PO session (sample 3 of 3, W-00000468): `prepare` 부터 두 번째 `finish` 까지 PO 도구 호출 16번을 묶지 않고 셈, 게이트 거부 1. 거부는 닫기 리뷰가 성공 기준 3(PR 의 Windows CI)의 근거 없음으로 낸 것이고, PO 세션이 PR 을 열기 전에 `finish` 를 돌린 순서 실수다. 16번의 내역: `prepare` 1, 비용 `get_session` 1, 카드와 W-00000467 기록을 본보기로 읽기 2(맥락 요약 뒤), squash 읽기 1, 회고·기록 쓰기 1, `finish` 의 거부 조건 읽기 1, `finish` 2, PR CI 읽기 4, `- Observed` 쓰기 1, 리뷰어가 어느 것이었는지 확인 2. 같은 일을 한 호출로 묶으면 약 10번이다. 리뷰 시작 알림은 이번에 보내지 않았다. 카드 시작 때 감사 오류(STATE001) 하나를 커밋해 푸시하고 다음 커밋에서 고쳤다(닫기 밖). 나란히: W-00000460, W-00000461, W-00000463 카드당 15번 안팎과 닫기 쪽 거부 넷, W-00000464 10번과 거부 1, 표본 1(W-00000462) 5번과 0, 표본 2(W-00000467) 묶어서 4번과 0, 표본 3(W-00000468) 16번과 1. 표본 1·2 의 작은 수에는 묶어 센 몫이 있고, 표본 3 은 PR 뒤에만 볼 수 있는 성공 기준을 가진 카드였다. 이 세 표본으로는 규칙을 줄인 것이 호출 수를 줄였다고 말할 수 없다.

- Observed 2026-12-15 by PO session (sample 2 of 3, W-00000467): 리뷰 시작 알림부터 `finish` 까지 PO 도구 호출 4번(리뷰 시작 알림과 `prepare` 와 비용 `get_session` 을 한 번에 냄, 기록·회고 쓰기와 `finish` 를 한 호출로 냄), 게이트 거부 0, 닫기 리뷰 첫 회 통과. 이 카드는 코드 10개 경로를 바꾼 카드로 W-00000462(CHANGELOG 둘, 5번)보다 무겁다.

- Observed 2026-12-15 by PO session (sample 1 of 3, W-00000462): PM 세션에 리뷰 시작 알림부터 `finish` 까지 PO 도구 호출 5번(리뷰 시작 알림, `prepare`, 비용 `get_session`, 기록·회고 쓰기와 커밋, `finish`), 게이트 거부 0, 닫기 리뷰 첫 회 통과. 비교: W-00000460, W-00000461, W-00000463 은 카드당 15번 안팎과 닫기 쪽 거부 넷, W-00000464 는 10번과 거부 1. PR 열기, CI 세기, 머지, 세션 보관은 들지 않는다.

- Measured 2026-12-15 by PO session (38d89f17 → 934f5947, `wc -c`; 절 값은 PM 보고): stage-orchestra/SKILL.md 24,535 → 16,699; sessions-guide.md 5,915 → 4,597; cloud-execution.md 34,757 → 26,058 (Sessions on the card 2,673→1,553, Import the report 871→871, Close 3,867→2,846, Close a PM session's card 4,846→3,439, Import again 2,241→1,802, Merge a card that waits 10,704→7,574, Merge a pull request 3,194→1,612); review.md 28,345 → 26,119 (A check recorded on the card 5,337→4,405, What close writes on the card 4,646→3,352); before.md 2,839 → 2,839. 합계 96,391 → 76,312 (−20.8%).

- Checks at close 2026-12-16: 3 passed — `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-16 by claude_review_companion: approved (1 PASS ran, 2 PASS read, 3 PASS read)
- Load at close 2026-12-16: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
