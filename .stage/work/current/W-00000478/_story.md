---
id: W-00000478
title: Stage 0.73.0 을 릴리스한다
kind: release
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 stage/scripts/release_plugin.py stage --check-released"
  - "python3 -m unittest discover -s stage/hooks/tests -q"
  - "python3 -m unittest discover -s tests -q"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/CHANGELOG.md,stage/.claude-plugin,stage/.codex-plugin,stage/.antigravity-plugin
promotes:
decision_refs:
---

# W-00000478 Stage 0.73.0 을 릴리스한다

## Purpose

0.72.0 뒤에 고친 것이 플러그인을 설치해 쓰는 사람에게 닿는다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- stage/CHANGELOG.md 의 맨 위 릴리스와 매니페스트 셋(Claude, Codex, Antigravity)이 0.73.0 이고 Unreleased 는 비어 있다
- stage/CHANGELOG.md 의 0.73.0 절이 올리는 사람에게 달라지는 동작을 맨 앞에 말하고, 0.72.0 뒤에 stage/ 에 들어간 변경을 빠뜨리지 않는다
- 설정이 빈 Claude Code 에서 0.72.0 을 설치한 뒤 이 브랜치로 올리면 claude plugin list 가 0.73.0 을 보여 주고, 설치된 그 폴더의 훅이 .stage 를 지우는 명령을 거부한다

## Next action


## Related truth


## Sessions


## Progress

- 2026-12-24 지휘 세션이 다음 Stage 릴리스를 PR 로 준비하라고 했다. 근거로 붙인 사용자의 말은 "할 수 있는 일들 다 해라임마"다. 병합하면
  공개되므로 병합은 사용자의 답을 받은 뒤에 한다. 목적과 성공 기준은 이 세션이 앞 릴리스 카드 W-00000475 를 본떠 적었다.
- 올리는 자리는 minor 다. 전에는 통과하던 명령을 이제 거부한다(W-00000477 의 삭제 관문과 등록 관문, 저장소 밖으로 나가는 추적된
  `.stage` 링크). 1.0 전이라 이런 변경도 minor 로 올린다(W-00000475 와 같다).
- Unreleased 절은 카드마다 쌓인 글이라, 올리는 사람이 달라지는 동작을 먼저 보도록 릴리스 전에 다시 썼다.
- Follow-up candidates: registered 0, discarded 0


## Verification
