---
id: W-00000479
title: 결정 번호가 아닌 decision_refs 값에 감사가 멈추는 결함과 갈라진 stage/AGENTS.md 를 고친다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -p test_malformed_decision_refs.py"
  - "python3 -m unittest discover -s stage/scripts/tests -p test_audit_stage.py"
  - "python3 -m unittest discover -s tests -q"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/hooks/stage_work.py,stage/hooks/tests,stage/scripts/audit_stage.py,stage/scripts/tests,stage/skills/stage-audit/SKILL.md,stage/AGENTS.md,stage/CHANGELOG.md,.stage/
promotes:
decision_refs:
---

# W-00000479 결정 번호가 아닌 decision_refs 값에 감사가 멈추는 결함과 갈라진 stage/AGENTS.md 를 고친다

## Purpose

카드 한 장의 decision_refs 에 결정 번호가 아닌 값이 있으면 감사가 예외로 멈춰 그 저장소의 다른 결함이 하나도 보이지 않고, stage/AGENTS.md 는 stage/CLAUDE.md 의 사본인데 규칙 하나가 빠진 채 갈라져 있다

## Actions


## Scope

### Included


### Excluded


## Success criteria

- decision_refs 에 결정 번호가 아닌 값이 있는 카드에 감사가 그 값과 할 일을 적은 오류를 내고, 다른 카드의 결함도 끝까지 보고한다
- 그런 카드를 시작하거나 닫을 때, 그런 값을 --decision 으로 넘길 때 명령이 예외로 멈추지 않는다는 것을 고치기 전에 실패하던 입력으로 테스트가 확인한다
- stage/AGENTS.md 는 stage/CLAUDE.md 를 가리키기만 하고 그 내용을 되풀이하지 않는다

## Sessions


## Progress

- 2026-12-24 지휘 세션이 정리 작업의 하나로 맡겼다. 근거로 붙인 사용자의 말은 "금요일 부터는 정리 작업에 들어갈거야" 와 "할 수 있는 건 다해라" 다. 목적과 성공 기준은 이 세션이 적었다.

## Verification
