---
id: W-00000484
title: 테스트의 임시 저장소에서 git 자동 정비 끄기
kind: fix
maintenance: true
venue: codex
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s tests -q"
  - "python3 -m unittest discover -s stage/hooks/tests -p test_commit_files.py -q"
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000484
promotion: not_applicable
review: not_required
scope: tests/test_encoding_notice.py,stage/hooks/tests/test_commit_files.py,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000484 테스트의 임시 저장소에서 git 자동 정비 끄기

## Purpose

임시 저장소의 commit 이 띄운 git maintenance 가 남아 있어 plugin-contracts 가 macOS 에서 실패한다.

## Actions


## Scope

### Included


### Excluded


## Success criteria

- 임시 저장소의 commit 이 git maintenance 를 띄우지 않고 tests/test_encoding_notice.py 가 반복해서 통과한다.

## Sessions


## Progress

- CI 실행 53234864156(1차), 53236601075(1·2차)이 macOS 에서 실패했다. 앞 사본에만 `.git/objects/maintenance.lock` 이 있었다.
- `tests/test_encoding_notice.py` 와 `stage/hooks/tests/test_commit_files.py`(commit 한 저장소를 복사한다)의 임시 저장소 설정에 `maintenance.auto=false`, `gc.auto=0` 을 넣었다.
- GIT_TRACE 의 `git maintenance run` 호출: encoding 시험 하나 2 -> 0, commit 표 시험 하나 64 -> 0.


## Verification

- Review 2027-01-02 by another vendor's model (GPT-6.3 Astra, `5aa5cb06`): 막는 지적 0, 권하는 것 2.
  1. Accept: 변경 기록이 커밋 표 시험도 실제로 실패한 것처럼 읽혔다. 미리 막은 것이라고 고쳤다.
  2. Accept: 카드의 확인 명령이 `test_commit_files.py` 를 돌리지 않았다. 명령을 더했다.
- 알려진 한계: CI 의 실패를 로컬에서 똑같이 일으키지는 못했다. 자동 정비가 시작되지 않는 것만 GIT_TRACE 로 확인했다.

- Checks at close 2027-01-02: 3 passed — `python3 -m unittest discover -s tests -q`; `python3 -m unittest discover -s stage/hooks/tests -p test_commit_files.py -q`; `python3 stage/scripts/audit_stage.py`
- Load at close 2027-01-02: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
