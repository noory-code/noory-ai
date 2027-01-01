---
id: W-00000483
title: 장기 목적을 적어 둔 프로젝트는 카드마다 그 이름 하나를 적고 짧은 카드를 쓴다
kind: development
venue: codex
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest stage/scripts/tests/test_long_term_purposes.py"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage, .stage
promotes:
decision_refs: DE-00000128
---

# W-00000483 장기 목적을 적어 둔 프로젝트는 카드마다 그 이름 하나를 적고 짧은 카드를 쓴다

## Purpose

프로젝트가 장기 목적을 적어 두면 모든 새 카드가 그 가운데 하나를 가리키고, 카드는 목적과 끝나는 조건과 다음에 할 일만 묻는다

## Actions

- 장기 목적 파일을 읽는 한 곳을 만든다
- 등록, 시작, 닫기, 감사, 세션에 주는 글이 그것을 따른다
- 스킬과 설명을 맞춘다

## User value

카드만 보고도 그 일이 무엇을 위한 것인지 알고, 비어 있는 칸을 읽지 않는다

## Scope

### Included

- 설정 `purposes`, 장기 목적 파일, 등록과 시작과 닫기, 카드 안내와 세션 글

### Excluded

- 이 저장소에서 설정을 켜는 일, 이미 있는 카드와 마일스톤을 옮기는 일, 보드 화면

## Risks

- 장기 목적의 이름을 바꾸면 옛 이름을 적은 카드의 안내에서 그 줄이 빠진다

## Success criteria

- 설정을 켠 프로젝트에서 이름이 비었거나 목록에 없으면 카드가 생기지 않고, 있는 이름과 다시 할 명령이 나온다
- 짧은 카드가 등록, 시작, 감사, 리뷰, 닫기, 보관을 오류 없이 지난다
- 설정을 켜지 않은 프로젝트의 카드 모양과 등록, 시작, 닫기가 그대로다
- 설정을 켜기 전에 만든 카드가 감사 오류 없이 시작되고 닫힌다

## Next action

닫기 리뷰를 받는다

## Related truth


## Sessions


## Progress

- 코드, 시험, 스킬, 설명을 고쳤다

## Verification
