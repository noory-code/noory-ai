---
id: W-00000462
title: 저장소 CLAUDE.md 가 적은 릴리스 검사 명령이 pencil_m3_flutter 와 evonest 에서도 통과하게 한다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 stage/scripts/release_plugin.py pencil_m3_flutter --check-released"
  - "python3 stage/scripts/release_plugin.py evonest --check-released"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: pencil_m3_flutter/CHANGELOG.md,evonest/CHANGELOG.md
promotes:
decision_refs:
decision_refs: DE-00000117
---

# W-00000462 저장소 CLAUDE.md 가 적은 릴리스 검사 명령이 pencil_m3_flutter 와 evonest 에서도 통과하게 한다

## Purpose

저장소 CLAUDE.md 의 Plugin Changes 3번이 모든 플러그인의 릴리스 브랜치에서 실행하라고 적은 release_plugin.py --check-released 가 pencil_m3_flutter 와 evonest 에서 릴리스 뒤에 들어간 줄 때문에 exit 1 로 실패한다

## Actions


## Scope

### Included

- 다시 보이는 명령(2026-12-12, PO 세션이 전체 기록에서 실행): `python3 stage/scripts/release_plugin.py pencil_m3_flutter --check-released` 는 exit 1 이고 `## 0.8.0 (released in 0ef34a8f312a)` 아래 `+ - Revert skill names to original: ...` 를 보인다. `python3 stage/scripts/release_plugin.py evonest --check-released` 는 exit 1 이고 `## [1.1.2]` 와 `## [1.0.4]` 절의 줄을 보인다.
- W-00000460 의 후속 후보다. W-00000460 은 플러그인 CHANGELOG.md 의 `<!-- check-released-since: x.y.z -->` 줄로 기준 버전을 정하는 길을 만들었다(DE-00000110). 그 줄을 쓸지, 줄을 옮길지는 맡은 세션이 선택지로 PO 세션에 보낸다.
- 검사는 전체 기록이 있어야 돈다. 얕은 체크아웃에서는 exit 2 가 나므로 먼저 `git fetch --unshallow origin` 을 돌린다(W-00000460 에서 겪음).
- 2026-12-15 사용자가 이 카드를 다음으로 정함("W-462 진행"). W-00000465, W-00000466 의 세 번째 기준(이후 닫는 카드 3장)의 첫 표본이 된다.

### Excluded


## Success criteria

- 저장소 CLAUDE.md 가 적은 검사 명령을 main 의 전체 기록에서 pencil_m3_flutter 와 evonest 에 적힌 그대로 실행하면 각각 exit 0 이다

## Sessions

## Progress

## Verification
