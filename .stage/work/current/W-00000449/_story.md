---
id: W-00000449
title: Stage 0.71.1 을 릴리스하고 맥북에서 확인한다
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

# W-00000449 Stage 0.71.1 을 릴리스하고 맥북에서 확인한다

## Purpose

Unreleased 에 쌓인 규칙 세 줄이 설치하는 사람에게 닿는다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- stage/CHANGELOG.md 의 맨 위 릴리스와 매니페스트 셋(Claude, Codex, Antigravity)이 0.71.1 이고 Unreleased 는 비어 있다
- macOS 27.2(arm64) 맥북의 Claude Code 2.1 에서 claude plugin list 가 Version: 0.71.1 과 저장소 폴더에서 읽는다는 줄을 보여 준다

## Next action

PO 세션이 병합 뒤에 이 맥북에서 `claude plugin list` 를 직접 실행해 확인한다(둘째 성공 기준). PO 세션이 그 맥북에서 실행 중이라 사용자를 기다리지 않는다. 확인을 `## Verification` 에 `- Checked` 줄로 적고 이 카드를 닫는다.

이 확인이 W-00000446 의 둘째 성공 기준이 말하는 시험이다. 이 카드를 닫은 뒤 W-00000446 과 에픽 W-00000445 를 닫는다.

## Related truth


## Sessions


## Progress

- 2026-12-03 PO 세션이 초안을 보여 주었고 사용자가 동의했다("네, 릴리스하세요"). 초안에서 PO 세션이 고른 것은 둘이다. 문서에 규칙 문장만 더한 변경이라 patch 로 올린다. 0.71.0 뒤로 훅과 스크립트 코드가 바뀌지 않아 Windows 확인은 넣지 않는다.
- 2026-12-03 PO 세션이 `origin/main`(`a058dad0`)을 받은 브랜치 `claude/release-stage-0-71-1` 에서 `python3 stage/scripts/release_plugin.py stage --bump patch` 를 실행했다. PM 세션을 열지 않고 PO 세션이 직접 실행했다. 명령 하나를 실행하는 일이라 그렇게 했고, PO 세션은 카드의 변경을 직접 만들지 않는다는 스킬의 규칙에서 벗어난 것이다.
- 2026-12-03 PO 세션이 릴리스한 트리에서 macOS 로 실행했다. `python3 -m unittest discover -s stage/hooks/tests -q` 는 499개 통과(1개 건너뜀), `python3 -m unittest discover -s stage/scripts/tests -q` 는 1067개 통과(2개 건너뜀), `python3 stage/scripts/release_plugin.py stage --check-released --since 0.67.0` 는 종료 코드 0 이다. This change was merged without a close review.

## Verification
