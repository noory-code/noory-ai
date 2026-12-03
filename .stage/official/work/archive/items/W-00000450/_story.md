---
id: W-00000450
title: 충돌을 푼 머지 커밋을 열린 카드 없이 git commit 으로 만들 수 있게 관문을 고친다
kind: fix
venue: claude
environment: local-no-codex
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/hooks/tests -p test_stage_guard.py -q"
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000450
promotion: deferred
review: passed
scope: stage/hooks/stage_guard.py,stage/hooks/stage_git.py,stage/hooks/stage_work.py,stage/hooks/tests/test_stage_guard.py,stage/operations/hooks.md,stage/hooks/README.md,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000107
---

# W-00000450 충돌을 푼 머지 커밋을 열린 카드 없이 git commit 으로 만들 수 있게 관문을 고친다

## Purpose

열린 카드가 없어도 충돌을 푼 머지 커밋을 `git commit` 과 `git merge --continue` 어느 쪽으로든 만들 수 있다

## Actions


## User value

카드를 닫고 보관한 뒤 PR 이 main 과 충돌해도, 충돌을 풀려고 카드를 한 장 더 등록하지 않는다. 2026-11-20 에 W-00000358 을 닫은 뒤 그 일로 W-00000360 을 등록했다(O-00000060).

## Scope

### Included

- `MERGE_HEAD` 가 있는 저장소에서 만드는 커밋을 커밋 관문이 통과시킨다(DE-00000107).
- 커밋 관문을 설명하는 두 문서가 머지 커밋을 말한다.

### Excluded

- `stage_guard.py` 가 `command_has_git_commit` 을 부르는 다른 두 자리(목적 알림의 대상 목록, 스키마와 유지보수 표시 검사)는 그대로 둔다.
- `git merge --continue` 를 막는 쪽으로 바꾸지 않는다.

## Risks

- 충돌을 풀면서 끼워 넣은 새 변경은 관문이 잡지 못한다. `git merge --continue` 에서는 지금도 그렇다. 사용자가 이 약점을 알고 골랐다(DE-00000107).
- `MERGE_HEAD` 를 작업 폴더가 아닌 곳에서 읽으면 worktree 에서 판정이 틀린다. worktree 의 git 폴더는 `.git` 파일이 가리킨다.

## Success criteria

- 열린 카드가 없고 `MERGE_HEAD` 가 있는 저장소에서 관리 대상 파일을 스테이징한 뒤 `git commit --no-edit` 을 `stage_guard.py pre-tool-use` 에 넣으면 관문이 막지 않는다
- 같은 상태에서 `git merge --continue` 를 넣어도 관문이 지금처럼 막지 않는다
- `MERGE_HEAD` 가 없는 저장소에서는 열린 카드 없이 관리 대상 파일을 커밋하는 `git commit` 을 관문이 지금처럼 막는다
- `stage/operations/hooks.md` 와 `stage/hooks/README.md` 의 커밋 관문 설명이 머지 커밋을 어떻게 다루는지 말한다

## Next action

PO 세션이 닫기 리뷰를 실행하고, 사용자가 확인하면 닫는다.

DE-00000087 에 따라, 관문을 바꾸는 이 카드는 사용자가 확인한 뒤에 닫는다.

## Related truth

- DE-00000107: 고른 방향과 관문이 적용되는 자리.
- O-00000060: 2026-12-03 에 다시 일으킨 기록과 관문의 답.

## Sessions

- local_e17e083c-ee47-4525-9e9b-2396550773bf — pm — 2026-12-03 — opened from the index: not reported

## Progress

- 2026-12-03 PM 세션 `local_e17e083c-ee47-4525-9e9b-2396550773bf` 이 커밋 `b2e4cde4`(브랜치 `claude/pm-w450-ee9230`)를 보고했다. 성공 기준 네 가지를 모두 채웠다고 했다. 카드에 없던 조건을 하나 넣었다고도 했다. 같은 셸 명령의 git 하위 명령이 모두 머지를 끝내지 않는 것일 때만 통과시킨다는 조건이다.
- 2026-12-04 사용자가 PO 세션에서 그 조건을 그대로 두기로 정했다("네, 그대로 가져오기"). DE-00000107 에 적었다.
- 2026-12-04 PO 세션이 PM 세션의 worktree 에서 macOS 로 다시 실행했다. `python3 -m unittest discover -s stage/hooks/tests -q` 는 506개 통과(1개 건너뜀), `python3 -m unittest discover -s stage/scripts/tests -q` 는 1067개 통과(2개 건너뜀)다. PM 세션이 복제본에서 한 실행은 PO 세션이 다시 하지 않았다. Windows 와 Linux 에서는 실행하지 않았다.
- 2026-12-04 PO 세션이 PM 세션의 브랜치를 커밋 `86db84b0` 하나로 가져왔다. 그 트리에서 macOS 로 훅 테스트 506개(1개 건너뜀)와 스크립트 테스트 1067개(2개 건너뜀)가 통과했다. `c45f5493` 에 `86db84b0` 만 얹은 복제본에서 열린 카드 없이 `stage/README.md` 의 충돌을 풀어 스테이징한 뒤 `stage_guard.py pre-tool-use` 에 명령을 넣었다. `git commit --no-edit` 과 `git merge --continue` 는 아무것도 출력하지 않고 통과했다. `git merge --abort && git commit -m x` 와 `git fetch && git commit --no-edit` 는 `commit gate violation` 으로 막혔다. `git merge --abort` 를 실행한 뒤의 `git commit -m x` 도 막혔다.

## Verification

- Checks at close 2026-12-04: 4 passed — `python3 -m unittest discover -s stage/hooks/tests -p test_stage_guard.py -q`; `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-04 by claude_review_companion: approved (1 PASS ran, 2 PASS ran, 3 PASS ran, 4 PASS read)
- Load at close 2026-12-04: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
