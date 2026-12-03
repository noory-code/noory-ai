---
id: W-00000448
title: 규칙: CI 에서 통과하지 못한 작업 수가 0 인지 센 뒤에 병합한다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000448
promotion: not_applicable
review: passed
scope: stage/operations,stage/skills,.stage/operations,stage/docs,stage/scripts/tests,stage/hooks/tests,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000448 규칙: CI 에서 통과하지 못한 작업 수가 0 인지 센 뒤에 병합한다

## Purpose

병합하는 세션이 CI 결과에서 통과하지 못한 작업의 수를 세어 0 인 것을 본 뒤에 병합한다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- 규칙 파일에 이 행동이 조건과 함께 적혀 있고 출처로 R-00000372 를 든다
- PO 세션이 이 규칙의 길로 PR 한 건을 병합했고(head 커밋의 CI 작업 목록 전체를 읽어 통과하지 못한 작업 수가 0 인 것을 센 뒤 병합), 그 `- Checked` 줄이 이 카드의 `## Verification` 에 있다

## Next action

시험이 PR #155 의 병합으로 이뤄져 `## Verification` 에 적혀 있다. PO 세션이 닫기 리뷰를 실행해 이 카드를 닫는다.

## Related truth


## Sessions


## Progress

- 2026-12-03 PO 세션이 이 카드가 병합 전에 밟는 단계를 `stage-orchestra` 스킬에 더하므로 "한 번 해 본 뒤에 닫는다" 규칙(`stage/operations/verification.md`)에 해당한다고 읽었고, 둘째 성공 기준을 더하자고 물었다. 사용자가 그렇게 닫으라고 했다("네, 그렇게 닫기"). 시험은 이 변경을 담은 PR 의 병합이라 코드를 먼저 병합하고 카드를 열어 둔다. This change was merged without a close review.
- 2026-12-03 PM 세션 local_17ef41c2-5d24-4673-bd34-3d3cb2c4f835 가 커밋 `73343d41` 을 보고했고 PO 세션이 `704e482f` 로 가져왔다. 규칙은 `stage/skills/stage-orchestra/SKILL.md` 의 "Close and merge" 에 있다. PO 세션이 가져온 커밋의 끝에서 macOS 로 훅 테스트(499개 통과, 1개 건너뜀), 스크립트 테스트(1067개 통과, 2개 건너뜀), `audit_stage.py`(오류 0)를 다시 실행했다.
- 2026-12-03 PO 세션이 이 카드의 변경을 담은 PR #155 를 이 규칙의 길로 병합했다(`a058dad0`).

## Verification

- Checked 2026-12-03 on GitHub (noory-code/noory-ai PR #155, head 7f5effed), from the PO session on macOS 27.2.1 at 7f5effed: PO 세션이 이 규칙의 길로 PR 한 건을 병합했고(head 커밋의 CI 작업 목록 전체를 읽어 통과하지 못한 작업 수가 0 인 것을 센 뒤 병합), 그 `- Checked` 줄이 이 카드의 `## Verification` 에 있다 — held; PO 세션이 `gh pr checks 155 --json name,bucket,state` 로 작업 목록 전체를 읽었다. 작업은 31개고 `pass` 가 31개, `pass` 가 아닌 것이 0개였다. `gh api repos/noory-code/noory-ai/commits/7f5effed.../check-runs` 로 head 커밋의 작업을 다시 세니 31개 모두 `success` 였다. 수가 0 인 것을 본 뒤 `gh pr merge 155 --merge` 로 병합했고 병합 커밋은 `a058dad0` 다

- Checks at close 2026-12-03: 2 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-03 by claude_review_companion: approved (1 PASS read, 2 PASS read)
- Reviewer traces at close 2026-12-03: commands naming GitHub 1
- Load at close 2026-12-03: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
