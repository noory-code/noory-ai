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
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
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
- 독립 검토와 닫기는 메인 세션의 몫이다.


## Verification
