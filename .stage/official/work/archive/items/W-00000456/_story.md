---
id: W-00000456
title: 카드 한 장에 쓰는 문서의 줄 수를 다시 재서 2026-11-20 값과 나란히 적는다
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
retrospective_ref: R-00000456
promotion: not_applicable
review: passed
scope: .stage/research
promotes:
decision_refs:
---

# W-00000456 카드 한 장에 쓰는 문서의 줄 수를 다시 재서 2026-11-20 값과 나란히 적는다

## Purpose

사용자가 카드 한 장에 쓰는 문서의 양이 알맞은지 판단할 수 있게 줄어든 뒤의 줄 수가 2026-11-20 에 잰 값과 나란히 기록에 있다

## Actions


## User value

M-00000005 의 완료 기준 첫 줄은 "카드 한 장을 등록해서 닫을 때까지 쓰는 문서가 2026-11-20 에 잰 값(카드 132~254줄, 회고 43~71줄)보다 줄었고, 사용자가 그 양이 알맞다고 확인했다" 이다. 덜어내는 카드 네 장은 닫혔지만 줄어든 뒤의 줄 수를 잰 기록이 없다. 숫자가 있어야 사용자가 양이 알맞은지 판단한다.

## Scope

### Included

- 2026-11-20 값의 출처와 재는 방법을 기록에서 찾는 일
- 그 뒤에 닫힌 카드와 회고의 줄 수를 같은 방법으로 재는 일
- 결과를 `.stage/research` 아래 한 파일에 적는 일

### Excluded

- 양이 알맞은지 판정하는 일. 사용자가 한다.
- 카드나 회고의 틀을 더 줄이는 일

## Risks

- 2026-11-20 값을 잰 방법이 기록에 없으면 같은 방법으로 쟀다고 말할 수 없다. 그때는 이번에 쓴 방법을 적고, 두 값을 곧바로 비교할 수 없다고 적는다.
- 릴리스 카드처럼 본문이 짧은 카드가 섞이면 가장 작은 값이 낮게 나온다. 카드의 종류를 표에 함께 적는다.

## Success criteria

- 2026-11-20 에 잰 값(카드 132~254줄, 회고 43~71줄)을 어느 카드와 회고에서 어떤 방법으로 쟀는지가 기록에서 찾아 적혀 있고, 찾지 못했으면 찾지 못했다고 적혀 있다
- 덜어내는 카드 네 장(W-00000368, W-00000369, W-00000370, W-00000371)이 닫힌 뒤에 등록해서 닫은 카드와 그 회고의 줄 수가 같은 방법으로 재어져, 가장 작은 값과 가장 큰 값과 잰 카드의 번호가 2026-11-20 값과 한 표에 있다
- 잰 결과가 .stage/research 아래 한 파일에 있고 그 파일이 재는 명령을 적어 다른 사람이 같은 숫자를 다시 얻는다

## Next action

PO 세션이 이 카드를 닫는다. 닫은 뒤에 PO 세션이 표를 사용자에게 보여 주고 양이 알맞은지 묻는다. 그 답이 M-00000005 의 완료 기준 첫 줄의 뒷부분이다.

## Related truth

## Sessions

- local_f9e7f2c3-5b8e-4c56-9df7-096d7d28fc00 — pm — 2026-12-11 — opened from the index: DE-00000088, DE-00000089, DE-00000093

## Progress

- 2026-12-11 PM 세션 `local_f9e7f2c3-5b8e-4c56-9df7-096d7d28fc00` 이 커밋 `7d394810`(브랜치 `claude/pm-w456`)을 보고했다. 성공 기준 세 가지를 모두 채웠다고 했다. 2026-11-20 값을 잰 방법은 저장소 기록에 없었고, 그날 마일스톤을 만든 Claude Code 세션 기록(`0c2e6057-da69-4e2d-a103-0bee0b8e3685`, 사용자의 맥북에만 있다)에서 명령을 찾았다고 했다. 잰 값은 2026-11-20 의 열 장이 카드 132~254줄과 회고 43~71줄, 네 장이 닫힌 뒤에 등록해서 닫은 75장이 카드 55~147줄과 회고 17~36줄, 같은 방법으로 고른 마지막 열 장이 카드 64~86줄과 회고 22~35줄이다. PM 세션은 스크립트를 고치다가 경로를 `$(echo .stage)` 로 가려 스크래치 스크립트를 한 번 실행했다고 스스로 알렸다. 바뀐 파일은 범위 안의 `measure.py` 뿐이라고 했다. 후속 작업 후보는 없다고 했다.
- 2026-12-11 PO 세션이 `7d394810` 의 바뀐 파일 세 개(`.stage/research/README.md` 한 줄, `.stage/research/card-document-lines/README.md`, `measure.py`)를 읽었고 모두 카드 범위 안이다. `measure.py` 를 macOS 에서 세 번 실행해 PM 세션이 보고한 값과 같은 값을 얻었다: `--rev 591b076a --first 353 --last 362` 는 10장 132~254, 43~71; `--rev d1d44138 --registered-after ee8eee7a` 는 75장 55~147, 17~36; `--rev d1d44138 --first 443 --top-level-only` 는 10장 64~86, 22~35. W-00000450~W-00000455 여섯 장은 `git show` 와 `wc -l` 로 따로 세어 스크립트의 값과 같음을 보았다. 인용한 세션 기록 파일이 이 맥북에 있고 그 명령이 들어 있는 것도 확인했다. PM 세션의 브랜치는 아직 이 브랜치에 가져오지 않았다.
- 2026-12-11 사용자가 결과 파일에 세션 기록의 번호를 그대로 두고 PM 세션의 브랜치를 가져와 카드를 닫으라고 했다(PO 세션의 물음 "세션 번호를 그대로 두고, 브랜치 claude/pm-w456을 가져와 리뷰를 받고 카드 W-00000456을 닫을까요?" 에 "네, 닫으세요"). PO 세션이 PM 세션의 브랜치를 커밋 `64da06b1` 하나로 가져왔고, 그 트리에서 `measure.py --rev 591b076a --first 353 --last 362` 를 다시 실행해 132~254, 43~71 을 얻었다.

## Verification

- Checks at close 2026-12-11: 2 passed — `python3 .stage/research/card-document-lines/measure.py --rev 591b076a --first 353 --last 362`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-11 by claude_review_companion: approved (1 PASS ran, 2 PASS ran, 3 PASS ran)
- Load at close 2026-12-11: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
