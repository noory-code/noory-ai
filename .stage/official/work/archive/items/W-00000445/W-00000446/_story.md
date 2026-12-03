---
id: W-00000446
title: 규칙: PO 세션이 확인할 기계에서 실행 중이면 Waiting on user 줄을 걸지 않고 직접 확인해 적는다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000446
promotion: not_applicable
review: passed
scope: stage/operations,stage/skills,.stage/operations,stage/docs,stage/scripts/tests,stage/hooks/tests,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000446 규칙: PO 세션이 확인할 기계에서 실행 중이면 Waiting on user 줄을 걸지 않고 직접 확인해 적는다

## Purpose

PO 세션이 자기가 실행 중인 기계의 확인을 사용자에게 넘기지 않고 직접 실행해 적는다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- 규칙 파일에 이 행동이 조건과 함께 적혀 있고 출처로 R-00000443 을 든다
- PO 세션이 자기가 실행 중인 기계의 확인 한 건을 `Waiting on user:` 줄 없이 직접 실행해 `- Checked` 줄로 적었고, 그 줄이 이 카드의 `## Verification` 에 있다

## Next action

시험이 W-00000449 의 맥북 확인으로 이뤄져 `## Verification` 에 적혀 있다. PO 세션이 닫기 리뷰를 실행해 이 카드를 닫는다.

## Related truth


## Sessions


## Progress

- 2026-12-03 PO 세션이 이 카드가 `stage/operations/cloud-execution.md` 의 병합 절차에 갈래를 더하므로 "한 번 해 본 뒤에 닫는다" 규칙(`stage/operations/verification.md`)에 해당한다고 읽었고, 둘째 성공 기준을 더하자고 물었다. 사용자가 그렇게 닫으라고 했다("네, 그렇게 닫기"). 시험은 병합 뒤에만 할 수 있어서 코드를 먼저 병합하고 카드를 열어 둔다. This change was merged without a close review.
- 2026-12-03 PM 세션 local_17ef41c2-5d24-4673-bd34-3d3cb2c4f835 가 커밋 `d396a3a8` 을 보고했고 PO 세션이 `5c2e39d7` 로 가져왔다. 규칙은 `stage/operations/cloud-execution.md` 의 "Merge a card that waits for the user's machine" 에 있다. PO 세션이 가져온 커밋의 끝에서 macOS 로 훅 테스트(499개 통과, 1개 건너뜀), 스크립트 테스트(1067개 통과, 2개 건너뜀), `audit_stage.py`(오류 0)를 다시 실행했다.
- 2026-12-03 시험이 Stage 0.71.1 릴리스 카드 W-00000449 에서 이뤄졌다. PO 세션이 그 카드에 `Waiting on user:` 줄을 걸지 않고 `## Next action` 에 병합 뒤에 직접 확인한다고 적었고, PR #156 을 병합한 뒤 맥북에서 확인을 실행해 `- Checked` 줄을 적고 `0293b28d` 에서 그 카드를 닫아 보관했다.

## Verification

- Checked 2026-12-03 on macOS 27.2.1 (arm64, Claude Code 2.1.321, the MacBook the PO session runs on) at 0293b28d: PO 세션이 자기가 실행 중인 기계의 확인 한 건을 `Waiting on user:` 줄 없이 직접 실행해 `- Checked` 줄로 적었고, 그 줄이 이 카드의 `## Verification` 에 있다 — held; 그 확인은 릴리스 카드 W-00000449 의 둘째 성공 기준이다. PO 세션이 릴리스 커밋 `27bbeaa0` 의 그 카드에 `Waiting on user:` 줄 없이 `## Next action` 을 "PO 세션이 병합 뒤에 이 맥북에서 `claude plugin list` 를 직접 실행해 확인한다"로 적었고(`git show 27bbeaa0:.stage/work/current/W-00000449/_story.md`), PR #156 을 `1c3d62a8` 로 병합한 뒤 저장소에서 `claude plugin list` 를 실행했다. `stage@noory-ai` 아래에 `Version: 0.71.1`, `Read from: /Users/woogis/Workspace/repo/noory-ai/stage`, `Status: ✔ enabled` 가 출력됐다. PO 세션이 그 카드에 적은 줄: "Checked 2026-12-03 on macOS 27.2.1 (arm64, Claude Code 2.1.321, the MacBook the PO session runs on) at 1c3d62a8: macOS 27.2(arm64) 맥북의 Claude Code 2.1 에서 claude plugin list 가 Version: 0.71.1 과 저장소 폴더에서 읽는다는 줄을 보여 준다 — held", 전문은 `.stage/official/work/archive/items/W-00000449/_story.md` 의 `## Verification` 에 있다

- Checks at close 2026-12-03: 2 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-03 by claude_review_companion: approved (1 PASS read, 2 PASS read)
- Load at close 2026-12-03: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
