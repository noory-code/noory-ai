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
status: review
verification: pending
retrospective: completed
retrospective_ref: R-00000479
promotion: not_applicable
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

- 감사가 `decision_refs` 를 읽는 세 자리와, 훅·시작·등록·닫기가 함께 쓰는 `resolve_decision_record`.
- `stage/AGENTS.md` 를 `evonest/AGENTS.md` 와 같은 짧은 안내로 바꾼다.

### Excluded

- 마일스톤의 `decision_refs`. 이미 예외를 잡아 `CHAIN001` 로 보고한다.
- 결정 번호가 아닌 값이 있는 카드의 시작과 닫기를 거부하는 것. 없는 결정을 적은 카드도 지금 거부하지 않고 감사가 잡는다.

## Success criteria

- decision_refs 에 결정 번호가 아닌 값이 있는 카드에 감사가 그 값과 할 일을 적은 오류를 내고, 다른 카드의 결함도 끝까지 보고한다
- 그런 카드를 시작하거나 닫을 때, 그런 값을 --decision 으로 넘길 때 명령이 예외로 멈추지 않는다는 것을 고치기 전에 실패하던 입력으로 테스트가 확인한다
- stage/AGENTS.md 는 stage/CLAUDE.md 를 가리키기만 하고 그 내용을 되풀이하지 않는다

## Sessions


## Progress

- 2026-12-24 지휘 세션이 정리 작업의 하나로 맡겼다. 근거로 붙인 사용자의 말은 "금요일 부터는 정리 작업에 들어갈거야" 와 "할 수 있는 건 다해라" 다. 목적과 성공 기준은 이 세션이 적었다.
- 새 시험 6개는 고치기 전 코드에서 6개 모두 실패했고(ValueError 로 멈춤) 고친 뒤 통과했다(ba429ec9).
- `WORK014`(파일이 없음)를 쓰지 않고 `WORK031` 을 새로 두었다. 파일을 찾을 일이 아니라 값을 바꾸거나 본문 링크로 옮길 일이라 할 일이 다르다.
- `stage/AGENTS.md` 에만 있던 내용은 없었다. 시험, 훅, 매니페스트 가운데 이 파일의 내용을 읽는 것도 없다(2e38873b).
- 닫지 않았다. `review.stages.implementation` 이 정한 리뷰 명령은 agy 를 부르는데 이 컨테이너에 agy 가 없다. 독립 리뷰가 남아 `review: pending` 이다.

## Verification

- Checked 2026-12-24 on Linux (클라우드 컨테이너) at 2e38873b: `python3 -m unittest discover -s stage/scripts/tests -p test_malformed_decision_refs.py` 6개 통과, `-p test_audit_stage.py` 139개 통과, `python3 -m unittest discover -s tests -q` 21개 통과, `python3 stage/scripts/audit_stage.py --project-root .` 오류 0건.
- 전체 시험: hooks 는 통과했다. scripts 1154개는 새 시험 하나만 실패했는데, 시험이 만든 설정에 venue 하나가 빠진 탓이라 시험을 고쳤고 그 파일만 다시 돌려 통과했다. 전체를 다시 돌리지는 않았다.
