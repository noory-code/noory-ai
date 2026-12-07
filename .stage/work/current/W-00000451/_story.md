---
id: W-00000451
title: Stage 0.71.2 를 릴리스하고 맥북에서 확인한다
kind: release
venue: claude
milestone:
autonomous: false
acceptance: []
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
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

PO 세션이 릴리스 PR 의 CI 작업을 모두 읽어 통과하지 못한 작업이 0개이면 병합하고, 병합한 뒤에 이 맥북에서 `claude plugin list` 를 실행해 둘째 성공 기준을 확인한다.

## Related truth


## Sessions


## Progress

- 2026-12-07 PO 세션이 0.71.2 를 patch 로 릴리스하자고 했고 사용자가 동의했다("네, 릴리스하세요"). 목적과 성공 기준 두 가지는 PO 세션이 W-00000449 의 것을 본떠 적었다. patch 로 올리는 까닭은 Unreleased 에 버그를 고친 변경 하나(W-00000450)만 있고 새 기능이 없어서다. 훅 코드가 바뀌었지만 Windows 기계에서 하는 확인은 성공 기준에 넣지 않았다. PR #158 의 CI 가 Windows 에서 새 테스트를 실행해 통과했다. 사용자에게 이 점을 알린다.
- 2026-12-07 PO 세션이 `origin/main`(`b130649c`)에서 만든 브랜치 `claude/release-stage-0-71-2` 에서 `python3 stage/scripts/release_plugin.py stage --bump patch` 를 실행했다. PM 세션을 열지 않고 PO 세션이 직접 실행했다. PO 세션은 카드의 변경을 직접 만들지 않는다는 스킬의 규칙에서 벗어난 것이고, 릴리스에서는 네 번째다.
- 2026-12-07 PO 세션이 릴리스한 트리에서 macOS 로 실행했다. `python3 -m unittest discover -s stage/hooks/tests -q` 는 506개 통과(1개 건너뜀), `python3 stage/scripts/release_plugin.py stage --check-released --since 0.67.0` 는 종료 코드 0 이다.

## Verification
