---
id: W-00000468
title: Windows 에서 제한 시간을 넘긴 프로세스 트리 종료 시험이 가끔 실패하는 원인을 가린다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/hooks/tests -q"
  - "python3 -m unittest discover -s stage/scripts/tests -q"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/hooks/stage_process.py,stage/hooks/tests/test_stage_process.py,stage/scripts/tests/test_drive.py,stage/scripts/tests/test_close_work.py,stage/CHANGELOG.md,.stage/state/observations/O-00000063.md
promotes:
decision_refs: DE-00000119
---

# W-00000468 Windows 에서 제한 시간을 넘긴 프로세스 트리 종료 시험이 가끔 실패하는 원인을 가린다

## Purpose

Windows CI 에서 프로세스 트리 종료 시간을 재는 시험이 서로 다른 PR 에서 두 번 실패하고 재실행에서 통과했는데(O-00000063: 실행 48511572950 작업 149030893495 의 test_close_work.py direct 경우, 실행 49455008714 작업 152237697839 의 test_drive.py escalate 경우 3.235 not less than 2.0), 테스트가 시간을 빠듯하게 재는지 run_bounded 가 제한 시간 안에 트리를 끝내지 못하는지 아직 모른다.

## Actions


## Scope

### Included


### Excluded


## Success criteria

- 두 실패 각각에서 제한 시간 뒤 시간이 어디에 쓰였는지(taskkill, 출력 비우기 DRAIN_SECONDS, 인터프리터 시작 등)를 실패한 작업의 로그나 코드 근거로 밝힌다. 밝히지 못하면 무엇을 시도했고 왜 못 밝혔는지를 보고서에 적고, 그 경우 원인을 아는 척하는 수정은 넣지 않는다
- 고친 것이 테스트의 시간 기준이면 그 기준이 제품 계약(제한 시간 뒤 트리가 끝나는 시점)을 여전히 검증한다는 근거가 보고서에 있고, 고친 것이 run_bounded 면 Linux 시험이 그 동작을 고정한다. 제한 시간만 늘리고 근거가 없는 수정은 이 기준을 채우지 못한다
- PO 가 연 PR 의 Windows CI 작업이 첫 시도에 모두 통과한다. 한 번 통과는 결함이 사라졌다는 증거가 아니므로, O-00000063 은 열어 두고 Next action 에 이후 실패를 이어 적는 방법을 남긴다

## Sessions

## Progress

## Verification
