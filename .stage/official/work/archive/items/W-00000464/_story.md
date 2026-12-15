---
id: W-00000464
title: PM 세션에 맡긴 카드의 닫기를 명령 하나로 돌린다
kind: development
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -q"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000464
promotion: deferred
review: passed
scope: stage/scripts,stage/operations,stage/skills/stage-orchestra,stage/docs/BLUEPRINT.md,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000113
---

# W-00000464 PM 세션에 맡긴 카드의 닫기를 명령 하나로 돌린다

## Purpose

PO 세션이 PM 세션에 맡긴 카드를 닫을 때 판단이 필요 없는 단계(PM 브랜치 가져와 대조, squash 커밋, 검사 재실행, 보고 가져오기, 닫기, 보관, main 합치기, 푸시)를 명령 하나가 하게 해서, 닫기마다 드는 PO 의 도구 호출과 놓치거나 거부되는 단계를 줄인다

## Actions


## User value


## Scope

### Included

- 사용자가 2026-12-15 PO 세션의 Stage 개선 브레인스토밍에서 '빼기와 측정' 쪽을 고르고("빼기와 측정 파기"), 그 첫 카드로 이것을 정했다("닫기 명령부터 카드로").
- 근거(2026-12-12~15, W-00000460, W-00000461, W-00000463 세 카드의 닫기): PO 세션이 카드 하나를 닫는 데 도구 호출이 15번 안팎 들었다. 닫기 쪽에서 거부되거나 놓친 단계는 넷이다. `--promotion not_applicable` 거부, Codex 동반 스크립트 없음(exit 127, `STAGE_CODEX_COMPANION=stage/scripts/claude_review_companion.py` 로 다시 실행), 감사 DECISION002(카드의 `decision_refs` 에 결정이 빠짐), 감사 WORK022(결정 기록에 원칙이 빠짐).
- 지금 절차의 원본: `stage/operations/cloud-execution.md` 의 'Close a PM session's card' 와 'Merge a pull request'.
- 명령이 어디서 멈추는지는 구현 전에 PO 세션에 결정으로 묻는다. 적어도 다음을 묻는다. 끝을 푸시로 할지 PR 열기와 CI 세기·머지(`gh api`)까지로 할지, 회고처럼 판단이 드는 단계를 사이에 둔 두 단계 명령으로 할지, 클라우드에 Codex 가 없을 때 동반 스크립트를 명령이 고를지.

### Excluded

- 판단이 드는 단계: 회고 쓰기, `## Progress` 의 보고 요약과 `Follow-up candidates` 줄, 동일 모델 리뷰 메모.
- 이 컨테이너의 스크립트가 부를 수 없는 세션 도구 호출: `send_message`, `get_session`(비용 꼬리), `archive_session`, `unsubscribe_pr_activity`, 안전 트리거 지우기.
- 서사시(epic)의 스토리별 cherry-pick 닫기.


## Risks

- 지금 절차를 그대로 코드에 굳힌다. 규칙 정리(브레인스토밍의 ②)를 먼저 하지 않아서, 뺄 수 있었던 단계까지 코드가 된다.
- 같은 절차가 문서와 스크립트 두 곳에 남으면 SSOT 를 어긴다. 명령이 하는 단계는 문서에서 지운다.
- 스크립트가 500줄을 넘으면 나눈다(CLAUDE.md, SoC).


## Success criteria

- PO 세션이 PM 카드를 닫을 때 PM 브랜치를 가져오는 것부터 푸시까지의 판단 없는 단계를 새 명령으로 돌린다, 중간에 회고처럼 판단이 드는 단계가 끼면 그 앞뒤로 두 번 이하다
- stage/operations/cloud-execution.md 의 'Close a PM session's card' 에서 새 명령이 하는 단계는 그 명령을 가리키는 줄로 바뀌어 절이 지금보다 짧다
- 이 카드 자신의 닫기를 새 명령으로 하고, 그 닫기에 든 PO 의 도구 호출 수와 게이트 거부 수가 카드의 Verification 에 있다

## Next action

- 2026-12-15 session_018VXR6RojqPTtp9gKAJDKfK (pm): 구현 전에 결정 여섯(D1~D6)을 요청함. D1 끝 지점, D2 명령 모양, D3 Codex 없을 때, D4 이름, D5 범위, D6 promotion 검사(PM 세션이 정함).
- 2026-12-15 사용자가 추천안에 D3 조건(클라우드 카드에서만 자동 전환)을 붙여 고름("추천안 답하기 D3 조건 포함"). DE-00000113 에 기록하고 PM 세션에 보냄.

## Related truth

## Sessions

- session_018VXR6RojqPTtp9gKAJDKfK — pm — 2026-12-15 — opened from the index: none — cost 4.24 USD at close 2026-12-15

## Progress

- 2026-12-15 session_018VXR6RojqPTtp9gKAJDKfK (pm): 68b35a37 을 보고함. 새 `stage/scripts/close_pm_card.py`(362줄, `prepare`/`finish`)와 테스트 15개(`test_close_pm_card.py`), `cloud-execution.md` "Close a PM session's card" 를 75줄/5385B 에서 70줄/4787B 로 줄여 1~5단계가 두 호출을 가리키게 함. BLUEPRINT 레이어 표와 CHANGELOG 를 고침. 스크립트 스위트 1109개 OK(skipped 2), 감사 errors=0. D6 은 `close_work.py` 가 이미 리뷰 전에 promotion 을 거부하므로 새 코드 없이 그 거부를 전달함(SSOT). 실제 이 카드로 스크래치 원격에서 `prepare` 를 끝까지 돌려 봄. 범위 밖 없음, 사용자 확인 필요 없음.
- 2026-12-15 PO 세션이 PM 브랜치를 작업 트리로 꺼내 그 스크립트로 `prepare` 를 돌림(스크립트가 squash 뒤에야 PO 브랜치에 생기므로 첫 실행만). 보고 sha 대조, 3752ef66 으로 squash, acceptance 둘, 보고 가져오기, R-00000464 예약, 감사까지 exit 0, 2분 19초.
- Follow-up candidates: registered 0, discarded 1
  - discarded: `prepare` 가 감사 출력을 모두 찍어 기존 WORK029 경고 32줄이 결과를 덮는다. 지금 깨진 것은 아니고 열린 마일스톤의 완료 기준 줄도 없다.

### Executor report at close — 2026-12-15

```
What changed: New `stage/scripts/close_pm_card.py` (362 lines). `prepare <W-id> --pm-branch --reported --subject` refuses a subject without `(<W-id>)`, a card not active/review, a dirty tree, or a branch that already holds the card's squash commit (pointing at "Import again after a rejected close review"); fetches the PM branch and stops unless FETCH_HEAD is the reported commit; squashes it with the PM commit's body (must carry `### Executor report`) under the given subject; re-runs the card's stored `acceptance`; runs `import_executor_report.py --commit <squash>`; reserves the retrospective through `close_work.py --allocate-retrospective` when `retrospective_ref` is empty; runs `audit_stage.py` and returns 1 when it fails; prints what the PO session writes next and the `finish` line. `finish <W-id> --promotion [--trailer]... [--base main]` requires a clean tree and exactly one squash commit (subject ends `(<W-id>)`, body carries the report); resolves the review command close_work.py would run; when it calls `codex_companion.py`, no `STAGE_CODEX_COMPANION` is set, and no companion is installed, a card with `environment: cloud` gets `STAGE_CODEX_COMPANION=<abs>/claude_review_companion.py` and a `- Close review <date>: a same-model review through ...` line on `## Verification`, and any other card stops before close_work runs; runs `close_work.py --promotion --archive --review-commit <squash>`; on success commits `.stage` as `docs(stage): close and archive <W-id>` with the trailers, merges `origin/<base>` (stops on a conflict, leaving it to resolve), and pushes the current branch with four retries; on failure commits the card alone when its diff carries a `rejected` line, else restores the card it changed. New `stage/scripts/tests/test_close_pm_card.py` (15 tests, real git repositories with a bare origin, Stage scripts replaced): the D3 branch for cloud, device, local and empty environments, override, and installed companion; squash subject/body/content, reported-sha mismatch, second squash, subject without id, audit failure; finish's non-cloud stop before close, cloud stand-in with merge of a moved main and push, rejected review committed and not pushed, early close failure leaving the card clean, configured companion untouched. `stage/operations/cloud-execution.md` "Close a PM session's card": steps 1-5 now point at the two calls (section 75 lines / 5385 bytes before, 70 / 4787 after); `before_closing` kept unchanged; the epic paragraph and "Import again after a rejected close review" lose their references to the old step numbers and spell out the by-hand squash and close. `stage/docs/BLUEPRINT.md` lists the script in the 절차 layer. `stage/CHANGELOG.md` `## Unreleased` names the change.
Why: W-00000464's success criteria: the judgement-free steps of a PM-card close run as at most two calls around the judgement step, and the procedure section points at them and is shorter.
Decisions made: Followed DE-00000113 (D1-a push after merging origin/main, D2-a prepare/finish, D3-a only when the card's `environment` is `cloud`, D4 path and blueprint, D5-a stop and point at the re-import section). D6 needed no new code: close_work.py already refuses a non-final or audit-failing promotion and `not_applicable` with a governing decision before it runs any check or the review, so finish relays its refusal instead of repeating the check (SSOT). How-details in the new file: finish finds the squash commit by subject suffix `(<W-id>)` plus report marker, so prepare requires that suffix; prepare's acceptance run duplicates the one close_work runs in finish, kept because DE-00000113 lists it and it fails before the retrospective is written; the same-model Verification line is written by finish before close_work so the reviewer reads it; on a failed close without a rejected line the card is restored so finish can be run again on a clean tree. Two existing pins in `stage/scripts/tests/test_orchestra_skill.py` matched old wording; the doc was worded to keep both pins instead of changing the test. No path outside the card's scope changed.
Work not done: finish was not run against this repository: it closes, merges and pushes, so its first real run is this card's own close by the PO session (success criterion 3). The Claude stand-in review itself was not exercised (tests replace close_work.py). The re-import after a rejected review and the epic's per-story close stay by hand (D5-a). Windows and macOS runs, including `shell=True` acceptance checks and `git commit --trailer` (git 2.32+), are left to CI.
```

## Verification

- Observed 2026-12-15 by PO session (this cloud container, branch claude/compassionate-brown-akt8im): criterion 3 (이 카드 자신의 닫기를 새 명령으로 하고 도구 호출 수와 게이트 거부 수를 남긴다) held. Action: 이 카드를 `close_pm_card.py prepare` 와 `close_pm_card.py finish` 로 닫았고, PO 세션 자신의 도구 호출을 대화 기록에서 셌다. Showed: PM 세션에 리뷰 시작을 알린 `send_message` 부터 이 줄을 읽는 두 번째 `finish` 까지 PO 의 도구 호출은 10번이다(리뷰 시작 알림, `prepare`, 결과 확인 셋, 비용 `get_session`, 기록 쓰기와 커밋, 첫 `finish`, 이 줄 고치기와 커밋, 두 번째 `finish`). 그중 명령 호출은 `prepare` 한 번과 `finish` 두 번이다. 게이트 거부는 1번이다: 첫 `finish` 의 닫기 리뷰가 이 기준을 FAIL 로 봤다(그때 이 줄에 held 와 확인 자리가 없었고 거부 수를 `prepare` 까지만 셌다). 명령 자체의 단계가 거부된 일은 0번이다. 두 번째 `finish` 의 결과는 이 줄을 읽는 리뷰 자체라 이 줄에 들 수 없다. 이 수에 PR 열기, CI 세기, 머지, 세션 보관은 들지 않는다. 비교: W-00000460, W-00000461, W-00000463 의 닫기는 카드마다 15번 안팎이었고 닫기 쪽 거부가 넷이었다(카드 Scope).

- Close review 2026-12-15: a same-model review through `stage/scripts/claude_review_companion.py`, not a cross-venue one; this cloud environment has no Codex companion

- Review at close 2026-12-15 by claude_review_companion: rejected (1 PASS ran, 2 PASS ran, 3 FAIL read)

- Checks at close 2026-12-15: 2 passed — `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-15 by claude_review_companion: approved (1 PASS ran, 2 PASS ran, 3 PASS read)
- Load at close 2026-12-15: attempts 2, review FAIL rounds 1, repeated findings unknown, driver rounds 0, driver failures 0 (timed out 0)
