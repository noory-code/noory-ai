---
id: W-00000482
title: 훅이 헛걸음과 반복 글을 만들던 자리를 덜어낸다
kind: development
venue: claude
environment: local-no-codex
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/hooks/tests -q"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/hooks/,stage/scripts/,stage/operations/,stage/docs/,stage/skills/,stage/README.md,stage/CHANGELOG.md,.stage/decisions/,.stage/operations/session-hooks.md
promotes:
decision_refs: DE-00000127
---

# W-00000482 훅이 헛걸음과 반복 글을 만들던 자리를 덜어낸다

## Purpose

훅의 거절과 안내가 실제로 잘못을 막을 때만 나오게 해서, 세션이 읽기만 하는 코드나 프로젝트 밖의 파일 때문에 헛걸음하지 않고 같은 글을 거듭 읽지 않게 한다

## Actions

- 잘못 막던 모양을 시험으로 다시 만들고 두 관문을 고친다
- 인라인 코드 검사를 뺀다
- 카드 안내를 세션에 한 번으로 바꾼다
- 세션 시작 글을 정한 크기로 줄이고 목록을 명령으로 옮긴다
- 설명과 변경 기록을 맞춘다

## User value

막힌 명령을 다시 쓰는 일과 세션마다 같은 글에 드는 문맥이 줄어든다

## Scope

### Included

- 인라인 코드 검사, 등록 관문, 커밋 관문, 카드 안내, 세션 시작 글

### Excluded

- 승격 관문, 보관 관문, `.stage` 삭제 관문, 닫기 리뷰, 질문 게이트, 감사, 회고, `Stop` 요약, 클라우드 브리핑의 색인

## Risks

- 인라인 코드가 `.stage` 를 고치거나 지워도 막지 못한다(DE-00000127)
- 시작 글에 결정 제목이 없어서 세션이 목록을 열지 않으면 앞선 결정을 놓칠 수 있다

## Success criteria

- 인라인 코드, 프로젝트 밖과 다른 체크아웃에 쓰는 일이 카드가 없어도 거절되지 않고, 카드 없이 프로젝트 파일을 쓰거나 커밋하면 여전히 거절된다
- 카드 안내는 한 세션에서 카드마다 한 번, 그리고 그 카드의 목적이나 범위가 바뀐 뒤에만 나온다
- 세션 시작 글은 카드가 몇 장이든 코드에 정한 상한을 넘지 않고, 지금 가지의 카드와 전체 목록을 보는 길을 알려 준다

## Next action

닫기 리뷰를 받는다

## Related truth


## Sessions


## Progress

- 훅, 시험, 설명을 고쳤다. 전체 훅 시험과 스크립트 시험을 돌렸다

## Verification
