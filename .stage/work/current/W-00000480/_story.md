---
id: W-00000480
title: 작업 폴더와 임시 저장소를 저장소 안 .worktree/ 에 만드는 스킬을 둔다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s tests -q"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: .agents/skills/,.claude/skills/,AGENTS.md,CLAUDE.md,.gitignore,.stage/operations/claude-venue.md
promotes:
decision_refs:
---

# W-00000480 작업 폴더와 임시 저장소를 저장소 안 .worktree/ 에 만드는 스킬을 둔다

## Purpose

이 저장소의 작업 폴더(git worktree)와 임시 저장소가 늘 저장소 안 .worktree/<일 이름> 에 생기고 끝나면 치워져서, 저장소 옆과 임시 폴더에 흩어지지 않게 한다

## Actions

- 스킬 `work-folder` 를 `.agents/skills/` 에 쓰고, Claude Code 가 읽는 `.claude/skills/` 에는 그 파일을 가리키는 글만 둔다.
- `CLAUDE.md` 와 `AGENTS.md` 에 한 줄씩 적고 `.worktree/` 를 git 이 무시하게 한다.
- 팀원 워크트리의 자리를 `.stage/operations/claude-venue.md` 에 적는다.

## User value

- 작업 폴더가 한 자리에 모여 무엇이 남았는지 보이고 치우기 쉽다.

## Scope

### Included

- 만드는 자리와 명령, 그 안에서 세션을 여는 법, 지우는 명령.
- 스킬을 부르지 않아도 지켜지게 하는 한 줄씩.

### Excluded

- Stage 플러그인(`stage/`)의 동작. 병렬 드라이버는 저장소 밖의 폴더를 쓰고, 저장소 안의 폴더를 거절한다.
- 이미 있는 작업 폴더를 옮기거나 지우는 일.
- 지우는 스크립트. `git worktree remove` 가 커밋하지 않은 변경이 있으면 거절하므로 새로 만들지 않는다.

## Risks

- Stage 훅은 세션의 작업 폴더로 `.stage` 를 고른다. 본 체크아웃에 남은 세션은 워크트리에만 있는 카드로 일하지 못한다. 스킬에 세션을 그 안에서 여는 법을 적었다.
- 본 체크아웃에 남은 Claude Code 는 워크트리의 파일을 읽을 때 그 폴더의 `CLAUDE.md` 를 한 번 더 읽는다. `claudeMdExcludes` 를 저장소에 커밋하면 워크트리에서 연 세션이 규칙을 못 읽어서 쓰지 않는다.

## Success criteria

- 스킬에 적힌 명령 그대로 .worktree/ 아래에 작업 폴더를 만들고 지울 수 있다
- 스킬을 부르지 않은 Claude Code 와 Codex 세션도 처음 읽는 글에서 만드는 자리를 본다
- .worktree/ 에 작업 폴더가 있어도 바깥 저장소의 git status 와 tests/ 의 계약 검사 결과가 그대로다

## Next action

- 새 세션에서 검토하고, Windows 에서 만들고 지우는 명령을 확인한 뒤 닫는다.

## Related truth


## Sessions


## Progress

- 2026-12-31: 스킬과 안내를 썼다.

## Verification

- Observed 2026-12-31, macOS 27.2, 본 체크아웃: held — `git worktree add` 로 `.worktree/trial-place` 를 만들고 `git worktree remove` 로 지웠다. `git status` 는 그대로였다.
- Observed 2026-12-31, Claude Code 2.1.321 의 `InstructionsLoaded` 훅: held — 워크트리에서 연 세션은 그 폴더의 `CLAUDE.md` 만 불러온다. clone 에서 연 세션은 본 체크아웃의 것도 불러온다.
- Checked 2026-12-31, `python3 -m unittest discover -s tests -q`: held — 워크트리가 있는 본 체크아웃과 워크트리 안에서 모두 21개가 통과했다.
- Checked 2026-12-31, Stage 0.70.0 훅에 도구 호출을 흉내 내어 넣음: held — 작업 폴더가 워크트리 안이면 통과하고, 본 체크아웃이면 거절한다.
