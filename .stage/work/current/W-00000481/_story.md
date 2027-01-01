---
id: W-00000481
title: 저장소의 AI 규칙 글을 저장소 것과 폴더 것으로 나누고 클로드·코덱스·agy 가 같은 원본을 읽게 한다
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

- 사용자가 합치라고 하면 회고를 쓰고 닫는다.

## Related truth


## Sessions


## Progress

- 2027-01-01: 규칙 글을 나누고 훅 하나를 더했다.

## Verification

- Checked 2027-01-01 on macOS arm64: 세 도구를 저장소 맨 위와 플러그인 폴더에서 열고 파일 이름을 알려 주지 않고 물으면 그 자리에 걸리는 규칙을 답한다 — held; `claude -p`, `codex exec -s read-only`, `agy -p` 에 질문 열한 개씩 물었다 — 서른세 번 모두 맞게 답했다. 그 폴더에서 열면 셋 다 저절로 읽었다. 맨 위에서 열고 폴더의 파일을 다루면 클로드는 그 파일을 읽을 때 불러오거나 스스로 열었고, 코덱스와 agy 는 루트의 첫 규칙을 따라 스스로 열었다.
- Checked 2027-01-01 on macOS arm64: 전에 있던 규칙이 모두 남아 있고 규칙마다 원본이 하나다 — held; 옛 글을 문장으로 나눠 새 글에서 찾고, 그대로 없는 문장은 옮긴 자리를 하나씩 대조했다 — 사라진 규칙이 없었다.
- Checked 2027-01-01 on macOS arm64: 커밋 뒤 알림 훅 `.agents/hooks/encoding_notice.py` — held; 임시 clone 에서 `encoding` 없는 `read_text()` 를 커밋하게 했다 — agy 는 `.agents/hooks.json` 으로, 클로드는 `--settings` 로 같은 설정을 넘겨 알림을 받았다. 코덱스는 설정의 명령을 직접 실행해 알림이 나오는 것만 봤다. 코덱스는 사용자가 `/hooks` 에서 믿는다고 해야 훅을 실행한다.
- 남은 것: `.claude/settings.json` 에 훅을 걸지 않았다. 쓰기가 거절됐고, 걸지는 사용자가 정한다. Windows 와 Linux 에서 실행하지 않았다.
- 범위 밖을 고친 것: `.github/workflows/plugin-contracts.yml`(새 테스트의 경로), `evonest/`, `rag/`, `stage/`, `plainly/` 의 `CHANGELOG.md`(릴리스 노트 규칙).
