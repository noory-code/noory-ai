---
id: W-00000483
title: 장기 목적을 적어 둔 프로젝트는 카드마다 그 이름 하나를 적고 짧은 카드를 쓴다
kind: development
venue: codex
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest stage/scripts/tests/test_long_term_purposes.py"
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000483
promotion: deferred
review: passed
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

없음

## Related truth


## Sessions


## Progress

- 코드, 시험, 스킬, 설명을 고쳤다

## Verification

- Review 2027-01-01 by another vendor's model: changes requested, 7 findings, all confirmed.
  Each code fix has a test that failed before it; 6 is wording only.
  1. Accept: 제목 뒤에 빈칸이 있거나 줄바꿈 없이 끝난 `## Verification` 에는 증거가 적히지 않은 채 닫혔다. 칸을 찾고
     만들고 적는 일을 한 함수가 하고, 적을 곳이 없으면 닫지 않는다.
  2. Accept: 하위 카드의 장기 목적 대신 상위 카드의 것을 보여 주었다. 가장 가까운 카드의 것을 쓴다.
  3. Accept: 빈 이름이나 따옴표, 괄호로 된 이름이 통과했다. 그런 제목이 있으면 카드를 만들지 않고 까닭을 말한다.
  4. Accept: 설정이 꺼져 있어도 `serves` 가 남은 카드가 기록 칸 없이 닫혔다. 전과 같이 거절한다.
  5. Accept: 세션에 주는 글이 장기 목적을 말하지 않고 마일스톤을 가리켰다. 파일과 카드의 장기 목적을 적고, 계획 세션에는
     초안마다 이름 하나를 묻는다.
  6. Accept: 스킬에 `settings.jsonc` 와 유지보수 카드의 `Next action` 을 적었다.
  7. Accept: 줄바꿈이 든 인자가 다른 칸을 만들었다. 한 줄로 합치고, `#` 으로 시작하면 거절한다.
- 실제 세션에서 써 본 것과 close review 2027-01-01 by another vendor's model: changes requested, 모두 먼저 실패하는 시험으로
  확인했다. 모두 이 작업에서 생긴 것이다.
  1. Accept: 빠진 것을 하나씩만 말했고, 유지보수 카드에 다른 이름을 주면 목록과 다시 할 명령이 없었다. 거절 하나가 빠진 것,
     이름 목록, 다시 할 명령을 함께 말한다.
  2. Accept: `Next action` 이 빈 현재 카드가 만들어졌다. 만들 때와 시작할 때 묻는다. 유지보수 카드와 계획 카드는 그대로다.
  3. Accept: 대괄호로 감싼 이름이 통과했다. 설명대로 거절한다.
- Second close review 2027-01-01 by the same vendor's model: 앞의 지적은 모두 풀렸고 2 findings. 시험이 먼저 실패했다.
  1. Accept: 유지보수 표시가 없을 때의 거절에 이름 목록, 빠진 것, 다시 할 명령이 없었다(이 작업에서 생김). `--milestone`,
     `--scale epic`, 제목처럼 쓴 답, 잘못된 목적 파일의 거절도 같았다. 모든 거절을 한곳에서 만든다. 유지보수 여부, 표시, 이름,
     다른 잘못의 조합 96개를 표로 시험하고, 적어 준 명령으로 카드가 만들어지는지까지 본다.
  2. Accept: 거절된 하위 작업이 있으면 상위 스토리가 `Next action` 검사에서 빠졌다(이 작업에서 생김). 까닭이 된 코드는
     이 작업 전부터 형제 작업까지 거절로 바꾸고 있었다. 거절된 스토리만 하위 작업을 데려가게 고친다. 카드 나무의 모양
     여섯 가지를 표로 시험한다.
- Third close review 2027-01-01 by the same vendor's model: PASS, no findings.
- CI 2027-01-02 at `8a3c8ea5`: Windows(Python 3.9, 3.12), macOS, Ubuntu 의 작업 31개가 모두 통과했다.
- Checked 2027-01-01 과 2027-01-02, macOS 의 실제 Claude Code, Antigravity, Codex 세션(시험용 프로젝트): 장기 목적을 건 짧은 카드가
  만들어지고 카드 안내에 그 목적이 나왔다. Claude Code 에서는 빈 이름의 거절이 이름 목록을 보여 주었다. held.

- Checks at close 2027-01-02: 3 passed — `python3 -m unittest stage/scripts/tests/test_long_term_purposes.py`; `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 stage/scripts/audit_stage.py`
- Review at close 2027-01-02 by agy: approved (1 PASS ran, 2 PASS ran, 3 PASS ran, 4 PASS ran)
- Load at close 2027-01-02: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
