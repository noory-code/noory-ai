---
id: W-00000459
title: PO 세션이 PR 을 합치기 전에 PR 브랜치에 main 을 git 으로 먼저 합치게 절차를 바꾼다
kind: documentation
venue: claude
environment: local-no-codex
milestone: M-00000005
autonomous: false
acceptance: []
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/operations,stage/skills,stage/CHANGELOG.md,.stage/operations,.gitattributes
promotes:
decision_refs:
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

PM 세션 `local_c2a35314-f0c6-450d-a8de-d6b6ba8dd42f` 이 정할 것 두 가지의 답을 기다린다. PO 세션이 사용자에게 물어 답을 보낸다.

Waiting on user: 릴리스 PR 도 늘 먼저 main 을 합치게 할지(합쳐졌으면 push 전에 `--check-released` 를 실행), 릴리스 PR 은 빼고 머지 버튼이 거절할 때만 예외 절차를 따르게 할지
Waiting on user: PR 을 합치는 절차를 `stage/operations/cloud-execution.md` 의 새 절에 둘지, `stage/skills/stage-orchestra/sessions-guide.md` 에 둘지

## Related truth

## Sessions

## Progress

## Verification
