---
id: W-00000474
title: 두 세션이 결정을 하나씩 적으면 대기 중 결정 목록에서 충돌한다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -p test_decision_index_merge.py -q"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: .gitattributes,stage/scripts/refresh_decision_index.py,stage/operations/cloud-execution.md,.stage/operations/parallel-sessions.md
promotes:
decision_refs: DE-00000122
---

# W-00000474 두 세션이 결정을 하나씩 적으면 대기 중 결정 목록에서 충돌한다

## Purpose

두 브랜치가 결정 기록을 하나씩 더한 뒤 합치면 .stage/decisions/index.md 에서 git 이 충돌로 멈춘다

## Actions


## Scope

### Included


### Excluded


## Success criteria

- 두 브랜치가 결정 기록을 하나씩 더하고 refresh_decision_index.py 를 실행한 뒤 절차대로 합치면, 손으로 고친 줄 없이 두 결정이 모두 목록에 있고 audit 오류가 없다

## Next action

2026-12-22 사용자가 Stage 를 매듭짓자고 해서("스테이지 그럼 매듭짓자") 지금 만들지 않고 계획 카드로 남긴다. 목적과 성공 기준은 사용자의 말이 아니라 아래 기록에서 이 세션이 옮겨 적었다. 시작하기 전에 사용자에게 확인한다.

- 두 세션이 함께 일하며 결정을 적게 되면 꺼낸다. 그 전에 부딪히면 `git checkout --ours .stage/decisions/index.md` 뒤에 `python3 stage/scripts/refresh_decision_index.py --project-root .` 를 실행하면 두 결정이 모두 실린다. 충돌 표시를 둔 채 다시 만들면 표시가 남는다.

## Related truth

- 2026-12-22 에 임시 복제본 둘로 해 보았다. 각자 카드를 등록하고 `CHANGELOG.md` 와 보관 목록에 한 줄씩 더한 두 브랜치는 충돌 없이 합쳐졌고, 결정 기록까지 하나씩 더한 두 브랜치는 `.stage/decisions/index.md` 에서만 충돌했다.
- 실제로는 `b144f5f3`(2026-12-20)이 같은 파일에서 충돌했다. 한 세션이 자기 브랜치를 다시 합친 머지였다.
- DE-00000091 은 이 목록도 다른 세 목록과 같은 방식으로 다룬다고 정했는데, W-00000377 은 세 목록만 옮겼다.

## Sessions

## Progress

## Verification
