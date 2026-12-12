---
id: W-00000459
title: PO 세션이 PR 을 합치기 전에 PR 브랜치에 main 을 git 으로 먼저 합치게 절차를 바꾼다
kind: documentation
venue: claude
environment: local-no-codex
milestone: M-00000005
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000459
promotion: deferred
review: passed
scope: stage/operations,stage/skills,stage/CHANGELOG.md,.stage/operations,.gitattributes
promotes:
decision_refs: DE-00000109
---

# W-00000459 PO 세션이 PR 을 합치기 전에 PR 브랜치에 main 을 git 으로 먼저 합치게 절차를 바꾼다

## Purpose

두 브랜치가 CHANGELOG 나 보관 목록을 함께 고쳐도 PO 세션이 머지 버튼의 거절을 만나지 않고 PR 을 합친다

## Actions


## User value

M-00000005 의 완료 기준 다섯째 줄은 "두 세션이 동시에 카드를 등록하고 닫아도 손으로 고칠 충돌이 생기지 않는다"이다. 두 브랜치가 `CHANGELOG.md` 나 보관 목록에 각자 줄을 더하면 git 은 `merge=union` 으로 스스로 합치지만, GitHub 의 머지 버튼은 그 속성을 따르지 않아 충돌이라고 거절한다(2026-11-21 에 PR #91 이 HTTP 405 로 거절됐다). 지금 절차는 거절을 만난 뒤에 PR 브랜치에서 `git merge origin/main` 을 실행하라고 한다. 2026-11-23 에 네 번 그렇게 넘어갔고 손으로 고친 줄은 없었지만, 세션이 거절을 보고 절차를 떠올려야 하는 단계가 남아 있다. 이 카드가 닫히면 PO 세션은 늘 먼저 합치므로 머지 버튼의 거절을 만나지 않는다. 사용자가 2026-12-11 에 이 방향을 골랐고, 조사한 내용은 `.stage/research/parallel-conflicts/README.md` 에 있다.


## Scope

### Included

- PO 세션이 PR 을 합치는 절차에, 머지 버튼을 누르기 전에 PR 브랜치에 기본 브랜치를 git 으로 합치고 push 하는 단계를 늘 하는 일로 적는다.
- 같은 절차를 말하는 문서들이 서로 같은 말을 한다(`.gitattributes` 의 주석, `.stage/operations/parallel-sessions.md`, 스킬).


### Excluded

- 머지 버튼이 지금도 거절하는지 다시 일으켜 보지 않는다. 거절하든 안 하든 이 절차의 결과는 같다.
- `CHANGELOG.md` 와 보관 목록을 없애거나 조각 파일로 바꾸지 않는다.
- 클라우드 세션이 `refs/stage-ids/` 에 push 하지 못하는 문제는 다루지 않는다. PO 세션이 번호 묶음을 주는 지금 방식(DE-00000094)을 그대로 둔다.
- 합치는 일을 대신하는 스크립트를 새로 만들지는 않는다. 절차로 충분하지 않다고 PM 세션이 보면 PO 세션에 선택지로 보낸다.


## Risks

- `stage/skills/stage-orchestra/SKILL.md` 는 크기 한도까지 30바이트쯤 남았다. 그 파일의 "Close and merge" 에 글을 더하려면 먼저 덜어내거나 `sessions-guide.md` 나 `stage/operations/` 의 문서로 옮겨야 한다.
- 릴리스 브랜치는 릴리스 커밋 뒤에 기본 브랜치를 합치면 안 된다(저장소 `CLAUDE.md` 의 Plugin Changes 3번). "늘 먼저 합친다"는 말이 그 규칙과 부딪히지 않게 릴리스 PR 의 경우를 따로 적어야 한다.
- 먼저 합치고 push 하면 PR 의 head 가 바뀌어 CI 가 다시 실행된다. 절차는 CI 를 다시 읽은 뒤에 합치라고 말해야 한다.
- 릴리스 커밋과 다른 브랜치의 CHANGELOG 줄 추가가 겹칠 때 union 결과가 맞는지는 확인된 적이 없다(R-00000377 이 남긴 미확인 항목).


## Success criteria

- PO 세션이 PR 을 합치는 절차가 머지 버튼을 누르기 전에 PR 브랜치에 기본 브랜치를 git 으로 합치고 push 하라고 말하고, 충돌이 났다고 나올 때만이 아니라 늘 그렇게 하라고 말한다
- 2026-11-21 에 머지 버튼이 거절한 것과 같은 꼴의 두 브랜치(둘 다 CHANGELOG.md 와 보관 목록에 줄을 더함)를 그 절차대로 합치면 손으로 고친 줄 없이 합쳐진다

## Next action

PO 세션이 사용자에게 물은 뒤 PM 세션의 브랜치를 가져와 회고를 쓰고 닫는다.

## Related truth

## Sessions

- local_c2a35314-f0c6-450d-a8de-d6b6ba8dd42f — pm — 2026-12-12 — opened from the index: DE-00000107 (제목만 읽음)

## Progress

- 2026-12-12 PM 세션 `local_c2a35314-f0c6-450d-a8de-d6b6ba8dd42f` 이 정할 것 두 가지(릴리스 PR 을 어떻게 다루는가, 절차를 어느 문서에 두는가)를 가져왔다. 사용자가 PO 세션에서 둘 다 PM 세션이 추천한 A 를 골랐다("네, 둘 다 A로"). DE-00000109 에 적었다.
- 2026-12-12 PM 세션 `local_c2a35314-f0c6-450d-a8de-d6b6ba8dd42f` 이 커밋 `26bf50f1`(브랜치 `claude/pm-w459`)을 보고했다. 성공 기준 두 가지를 채웠다고 했다. 고친 경로는 7개이고 그중 `stage/scripts/tests/test_merge_before_button.py` 는 범위 밖이라고 했다. 둘째 기준을 리뷰어가 다시 실행할 수 있게 테스트로 두었다고 했다. macOS 에서만 실행했고 실제 GitHub 머지 버튼으로는 해 보지 않았다고 했다.
- 2026-12-12 PO 세션이 `26bf50f1` 을 확인했다. 시작 커밋 `f3d7c29a` 위의 커밋 하나이고 바뀐 파일은 7개다. PM 세션의 워크트리에서 `stage/scripts/tests` 의 `python3 -m unittest test_merge_before_button test_orchestra_skill test_changelog_union -q` 는 25개가 통과했고, 저장소 루트의 `python3 -m unittest tests.test_plugin_contracts -q` 는 11개가 통과했다. `release_plugin.py stage --check-released --since 0.67.0` 은 exit 0 이다. `cloud-execution.md` 의 새 절과 `.gitattributes` 의 주석을 읽었다. 새 절이 인용한 DE-00000107 의 제목은 인용한 뜻과 맞는다. 테스트 두 묶음 전체는 다시 실행하지 않았고 닫을 때 실행한다.
- Follow-up candidate: 저장소 `CLAUDE.md` 의 Plugin Changes 3번이 적은 명령 `release_plugin.py <plugin-directory> --check-released` 가 `stage` 에서 늘 실패한다 — evidence: `python3 stage/scripts/release_plugin.py stage --check-released` 를 실행하면 "stage/CHANGELOG.md: released sections gained lines after their release commit" 와 0.51.0 절의 줄이 나온다. CI 는 `--since 0.67.0` 을 붙여 실행한다(`.github/workflows/stage.yml:110`). PO 세션이 `26bf50f1` 에서 다시 실행해 같은 글을 보았다.

## Verification

- Checks at close 2026-12-12: 4 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 -m unittest tests.test_plugin_contracts -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-12 by claude_review_companion: approved (1 PASS read, 2 PASS ran)
- Load at close 2026-12-12: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
