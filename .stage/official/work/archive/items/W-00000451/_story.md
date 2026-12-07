---
id: W-00000451
title: Stage 0.71.2 를 릴리스하고 맥북에서 확인한다
kind: release
venue: claude
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000451
promotion: not_applicable
review: not_required
scope: stage/CHANGELOG.md,stage/.claude-plugin,stage/.codex-plugin,stage/.antigravity-plugin
promotes:
decision_refs:
---

# W-00000451 Stage 0.71.2 를 릴리스하고 맥북에서 확인한다

## Purpose

Unreleased 에 있는 머지 커밋 관문 수정이 설치하는 사람에게 닿는다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- stage/CHANGELOG.md 의 맨 위 릴리스와 매니페스트 셋(Claude, Codex, Antigravity)이 0.71.2 이고 Unreleased 는 비어 있다
- macOS 27.2(arm64) 맥북의 Claude Code 2.1 에서 claude plugin list 가 Version: 0.71.2 와 저장소 폴더에서 읽는다는 줄을 보여 준다

## Next action

두 성공 기준의 확인이 `## Progress` 와 `## Verification` 에 있다. PO 세션이 이 카드를 닫는다.

## Related truth


## Sessions


## Progress

- 2026-12-07 PO 세션이 0.71.2 를 patch 로 릴리스하자고 했고 사용자가 동의했다("네, 릴리스하세요"). 목적과 성공 기준 두 가지는 PO 세션이 W-00000449 의 것을 본떠 적었다. patch 로 올리는 까닭은 Unreleased 에 버그를 고친 변경 하나(W-00000450)만 있고 새 기능이 없어서다. 훅 코드가 바뀌었지만 Windows 기계에서 하는 확인은 성공 기준에 넣지 않았다. PR #158 의 CI 가 Windows 에서 새 테스트를 실행해 통과했다. 사용자에게 이 점을 알린다.
- 2026-12-07 PO 세션이 `origin/main`(`b130649c`)에서 만든 브랜치 `claude/release-stage-0-71-2` 에서 `python3 stage/scripts/release_plugin.py stage --bump patch` 를 실행했다. PM 세션을 열지 않고 PO 세션이 직접 실행했다. PO 세션은 카드의 변경을 직접 만들지 않는다는 스킬의 규칙에서 벗어난 것이고, 릴리스에서는 네 번째다.
- 2026-12-07 PO 세션이 릴리스한 트리에서 macOS 로 실행했다. `python3 -m unittest discover -s stage/hooks/tests -q` 는 506개 통과(1개 건너뜀), `python3 stage/scripts/release_plugin.py stage --check-released --since 0.67.0` 는 종료 코드 0 이다.
- 2026-12-07 PO 세션이 PR #159 의 head 커밋 `99d17470` 에서 CI 작업 31개를 모두 읽어 통과하지 못한 작업이 0개인 것을 센 뒤 `14f26ccd` 로 병합했다. 사용자가 CI 가 통과하면 묻지 않고 병합하라고 했다("네, 바로 머지"). 병합한 뒤에 이 맥북에서 `claude plugin list` 를 직접 실행했다.

## Verification

- Checked 2026-12-07 on macOS 27.2.1 (arm64, Claude Code 2.1.321, the MacBook the PO session runs on) at 14f26ccd: macOS 27.2(arm64) 맥북의 Claude Code 2.1 에서 claude plugin list 가 Version: 0.71.2 와 저장소 폴더에서 읽는다는 줄을 보여 준다 — held; PO 세션이 병합 뒤에 저장소에서 `claude plugin list` 를 직접 실행했고 `stage@noory-ai` 아래에 `Version: 0.71.2`, `Read from: /Users/woogis/Workspace/repo/noory-ai/stage`, `Status: ✔ enabled` 가 출력됐다. 실행할 때 저장소는 릴리스 브랜치 `claude/release-stage-0-71-2` 에 있었고, 그 트리의 `stage/` 는 병합한 `main` 과 같다

- Checks at close 2026-12-07: 3 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 stage/scripts/release_plugin.py stage --check-released --since 0.67.0`; `python3 stage/scripts/audit_stage.py --project-root .`
- Load at close 2026-12-07: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
