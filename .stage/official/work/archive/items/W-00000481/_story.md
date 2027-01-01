---
id: W-00000481
title: 저장소의 AI 규칙 글을 저장소 것과 폴더 것으로 나누고 클로드·코덱스·agy 가 같은 원본을 읽게 한다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s tests -q"
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000481
promotion: not_applicable
review: not_required
scope: AGENTS.md,CLAUDE.md,README.md,.claude/,.agents/,.codex/,stage/AGENTS.md,stage/CLAUDE.md,evonest/AGENTS.md,evonest/CLAUDE.md,evonest/.claude/,rag/AGENTS.md,rag/CLAUDE.md,plainly/AGENTS.md,plainly/CLAUDE.md,ai-instructions/AGENTS.md,ai-instructions/CLAUDE.md,ai-instructions/GEMINI.md,tests/
promotes:
decision_refs:
---

# W-00000481 저장소의 AI 규칙 글을 저장소 것과 폴더 것으로 나누고 클로드·코덱스·agy 가 같은 원본을 읽게 한다

## Purpose

이 저장소에서 일하는 클로드와 코덱스와 agy 가 어느 폴더에서 일하든 그 일에 걸리는 규칙만 한 원본에서 읽는다

## Actions

- 규칙의 원본을 `AGENTS.md` 로 옮기고 `CLAUDE.md` 는 `@AGENTS.md` 한 줄만 둔다. 루트에는 저장소 전체에 걸리는 것만 남긴다.
- 플러그인 하나에만 걸리는 것은 그 폴더의 `AGENTS.md` 로 옮긴다. `rag/` 와 `plainly/` 에는 새로 만든다.
- 릴리스할 때만 쓰는 절차는 스킬 `release-plugin` 으로 옮긴다.
- 글만으로 지켜지지 않고 기계가 판단할 수 있는 규칙에는 세 도구가 함께 부르는 훅을 둔다.

## User value

- 어느 도구로 어느 폴더에서 일하든 같은 규칙을 따르고, 세션마다 읽는 글이 짧다.

## Scope

### Included

- 루트와 플러그인 폴더의 `AGENTS.md`, `CLAUDE.md`, 저장소 스킬, 이 저장소에서 일하는 도구의 훅 설정.

### Excluded

- 플러그인이 사용자에게 배포하는 스킬과 훅, 버전, 릴리스.
- 규칙의 뜻을 바꾸거나 빼는 일, 서로 어긋나는 규칙 가운데 하나를 고르는 일.

## Risks

- 코덱스와 agy 는 루트에서 연 세션에서 하위 폴더의 `AGENTS.md` 를 저절로 읽지 않는다. 루트의 첫 규칙이 그 글을 먼저 읽게 한다.
- 옛 기록은 `CLAUDE.md` 의 절 이름으로 규칙을 가리킨다. 과거 기록이라 고치지 않는다.

## Success criteria

- 세 도구를 저장소 맨 위와 플러그인 폴더에서 열고 파일 이름을 알려 주지 않고 물으면 그 자리에 걸리는 규칙을 답한다
- 저장소 맨 위에서 세션을 열 때 늘 읽히는 규칙 글이 전보다 짧다
- 전에 있던 규칙이 모두 남아 있고 규칙마다 원본이 하나다

## Next action

- 없음. 사용자가 정할 것은 `## Verification` 의 "열린 것"에 있다.

## Related truth


## Sessions


## Progress

- 2027-01-01: 규칙 글을 나누고 훅 하나를 더했다.
- 2027-01-01: 사용자가 허락해 `.claude/settings.json` 에도 그 훅을 걸었다. 하위 작업은 PR 을 열어 알리고, 메인 세션이 묻고 합치고 합친 가지와 작업 폴더를 지운다는 규칙을 더했다.

## Verification

- Checked 2027-01-01 on macOS arm64: 세 도구를 저장소 맨 위와 플러그인 폴더에서 열고 파일 이름을 알려 주지 않고 물으면 그 자리에 걸리는 규칙을 답한다 — held; `claude -p`, `codex exec -s read-only`, `agy -p` 에 질문 열한 개씩 물었다 — 서른세 번 모두 맞게 답했다. 그 폴더에서 열면 셋 다 저절로 읽었다. 맨 위에서 열고 폴더의 파일을 다루면 클로드는 그 파일을 읽을 때 불러오거나 스스로 열었고, 코덱스와 agy 는 루트의 첫 규칙을 따라 스스로 열었다.
- Checked 2027-01-01 on macOS arm64: 전에 있던 규칙이 모두 남아 있고 규칙마다 원본이 하나다 — held; 옛 글을 문장으로 나눠 새 글에서 찾고, 그대로 없는 문장은 옮긴 자리를 하나씩 대조했다 — 사라진 규칙이 없었다.
- Checked 2027-01-01 on macOS arm64: 커밋 뒤 알림 훅 `.agents/hooks/encoding_notice.py` — held; 임시 clone 에서 `encoding` 없는 `read_text()` 를 커밋하게 했다 — agy 는 `.agents/hooks.json` 으로, 클로드는 저장소의 `.claude/settings.json` 만으로 알림을 받았다. 코덱스는 설정의 명령을 직접 실행해 알림이 나오는 것만 봤다. 코덱스는 사용자가 `/hooks` 에서 믿는다고 해야 훅을 실행한다.
- Checked 2027-01-01 on macOS arm64: CI 가 이 변경에서 돌리는 검사 — held; 루트 36개, stage 훅 530개와 스크립트 1161개, evonest 784개, rag 173개(slow 제외), plainly 28개(3.9, 3.12), ruff, mypy, `release_plugin.py stage --check-released`, init 뒤 audit — 모두 통과했다. Windows 와 Linux 에서는 실행하지 않았다.
- Checked 2027-01-01 on macOS arm64: 합친 뒤 지우는 명령 — held; 임시 저장소에서 차례대로 돌렸다 — 작업 폴더와 두 곳의 가지가 지워졌고, 합치지 않은 가지는 첫 검사에서 걸렸다.
- 리뷰(쓰지 않은 AI, 새 세션, 읽기만): 훅 시험의 빈 곳 셋, 메인 세션의 뜻, 지우는 차례와 명령의 지적은 받아들여 고쳤다. `cloud-execution.md` 에 묻기와 지우기를 적으라는 지적은 받지 않았다. 배포하는 글이고, 이 저장소의 규칙은 `AGENTS.md` 가 정한다.
- 열린 것(사용자가 정한다. 고치지 않았다):
  - `release_plugin.py rag --check-released` 가 실패한다. 이미 릴리스한 0.3.1 절에 나중에 줄이 더해졌다. CI 는 이 검사를 stage 에만 돌린다.
  - `evonest/` 의 개발 명령 글은 고친 뒤 커밋하라고 하고, 다른 규칙은 커밋하기 전에 물으라고 한다.
  - 커밋 종류 `ci` 를 쓰지만 형식 목록에 없고, `ai-instructions/` 는 자기 커밋 형식을 따로 둔다.
  - 루트 규칙의 예외(stage 와 plainly 의 Python 3.9 와 mypy, 한국어로 쓰는 문서)를 루트에 적을지.
  - evonest 의 CHANGELOG 제목에 대괄호가 있는 것과 없는 것이 섞여 있다.
  - "커밋하기 전에 물으라"는 규칙이, 일을 받아 PR 까지 여는 세션에도 걸리는지 적혀 있지 않다.
- 범위 밖을 고친 것: `.github/workflows/plugin-contracts.yml`(새 테스트의 경로), `evonest/`, `rag/`, `stage/`, `plainly/` 의 `CHANGELOG.md`(릴리스 노트 규칙).

- Checks at close 2027-01-01: 1 passed — `python3 -m unittest discover -s tests -q`
- Load at close 2027-01-01: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
