---
id: W-00000457
title: 새 세션이 메모 색인 없이 다음 할 일을 말하는지, 도면 한 장으로 레이어를 말하는지 확인한다
kind: qa
venue: claude
environment: local-no-codex
milestone: M-00000005
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000457
promotion: not_applicable
review: passed
scope: .stage/research
promotes:
decision_refs:
---

# W-00000457 새 세션이 메모 색인 없이 다음 할 일을 말하는지, 도면 한 장으로 레이어를 말하는지 확인한다

## Purpose

새 세션이 개인 메모 색인 없이 다음 할 일을 말하는지와 도면 한 장만 읽고 Stage 의 레이어를 맞게 말하는지를 실제로 확인한 결과가 기록에 있다

## Actions


## User value

M-00000005 의 완료 기준 가운데 두 줄이 부분만 확인된 채로 있다. 셋째 줄 "새 세션이 Claude 의 개인 메모를 읽지 않고 세션 시작 글과 .stage 기록만으로 다음에 할 일을 말한다"는 W-00000365 가 메모의 색인 파일이 저절로 실린 세션으로만 확인했다. 넷째 줄 "AI 가 문서 한 장에서 Stage 의 목표와 레이어와 코드가 말해 주지 않는 것을 읽는다"는 W-00000366 이 도면을 만들었지만 새 세션이 그 문서만 읽고 레이어를 맞게 말하는지는 확인하지 않았다. 이 카드가 닫히면 사용자는 두 줄이 채워졌는지, 아니면 무엇을 고쳐야 하는지를 기록에서 읽는다.


## Scope

### Included

- 메모의 색인 파일이 실리지 않은 새 세션에게 다음에 할 일을 묻고 그 답을 그때의 `.stage` 기록과 맞춰 본다.
- `stage/docs/BLUEPRINT.md` 한 장만 읽은 새 세션에게 목표와 레이어와 코드가 말해 주지 않는 것을 묻고 답을 도면과 맞춰 본다.
- 두 결과를 `.stage/research` 아래 한 파일에 적는다.


### Excluded

- 답이 맞지 않을 때 세션 시작 글, `.stage` 기록, 도면을 고치는 일은 하지 않는다. 그 일은 이 카드의 결과를 근거로 새 카드가 맡는다.
- 사용자의 개인 메모 파일과 Claude Code 설정을 바꾸지 않는다.
- 완료 기준이 채워졌는지 판정하지 않는다. PO 세션이 결과를 사용자에게 보여 준다.


## Risks

- 색인이 정말 실리지 않았는지 확인하지 않으면 W-00000365 와 같은 한계가 남는다. 첫째 성공 기준이 확인한 방법을 적게 한다.
- 지금은 진행 중인 카드도 계획 카드도 이 카드뿐이다. 다음에 할 일의 답이 짧을 수 있어서, 맞는 답이 무엇인지를 세션에게 묻기 전에 `.stage` 기록에서 먼저 적어 두어야 한다.
- 새 세션이 도면 말고 다른 파일을 읽으면 둘째 확인이 무너진다. 세션이 읽은 파일을 함께 적어야 한다.
- 세션 한 번의 답은 다음 번에 달라질 수 있다. 결과 파일은 몇 번 물었는지를 적는다.


## Success criteria

- 개인 메모의 색인 파일(MEMORY.md)이 실리지 않은 새 세션에게 다음에 할 일을 물은 결과가 기록에 있다: 실행한 명령, 색인이 실리지 않았음을 확인한 방법, 세션의 답, 그 답이 그때의 .stage 기록과 맞는지
- stage/docs/BLUEPRINT.md 한 장만 읽은 새 세션에게 Stage 의 목표와 레이어와 코드가 말해 주지 않는 것을 물은 결과가 기록에 있다: 실행한 명령, 세션의 답, 답의 레이어가 도면의 표와 맞는지
- 두 결과가 .stage/research 아래 한 파일에 있고, 맞지 않은 답이 있으면 무엇이 어긋났는지 그 파일에 적혀 있다

## Next action

PO 세션이 이 카드를 닫는다. 닫은 뒤에 PO 세션이 두 결과를 사용자에게 보여 준다.

## Related truth

## Sessions

- local_1ee433e2-f47b-46d3-a274-11142c9ca305 — pm — 2026-12-11 — opened from the index: O-00000062, M-00000005, M-00000006

## Progress

- 2026-12-11 PM 세션 `local_1ee433e2-f47b-46d3-a274-11142c9ca305` 이 커밋 `2bf1d59c`(브랜치 `claude/pm-w457`)을 보고했다. 성공 기준 세 가지를 모두 채웠다고 했다. 확인 1 은 `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude -p` 로 두 번 물었고 두 답 모두 묻기 전에 적어 둔 맞는 답과 맞으며, 둘째 실행이 O-00000062 의 줄 수 하나를 18줄이 아니라 17줄로 셌다고 했다. 확인 2 는 빈 폴더에 `BLUEPRINT.md` 복사본만 두고 두 번 물었고 두 답 모두 레이어 일곱 개의 이름, 순서, 속한 파일이 도면의 표와 같다고 했다. 받아 적은 기록은 MCP 도구 이름과 사용자의 폴더 경로가 들어 있어 커밋하지 않고 PO 세션의 공유 노트 폴더 `W-00000457-pm-transcripts/` 에 두었다고 했다. 후속 작업 후보는 없다고 했다.
- 2026-12-11 PO 세션이 `2bf1d59c` 의 바뀐 파일 두 개(`.stage/research/new-session-checks/README.md`, `.stage/research/README.md` 한 줄)를 확인했고 모두 카드 범위 안이다. `claude -p` 는 다시 실행하지 않았다. 대신 공유 노트 폴더의 받아 적은 기록 네 개를 읽어 맞춰 보았다. 확인 1 의 두 실행은 도구가 `Read`, `Glob`, `Grep` 뿐이고 호출 34번과 22번의 경로가 모두 워크트리 안의 `.stage` 아래다. 기록에 `MEMORY.md` 와 `.claude/projects` 가 나오는 자리는 이 카드의 본문, 다른 기록의 본문, 세션의 답뿐이다. 확인 2 의 두 실행은 도구가 `Read` 하나이고 MCP 도구가 0개이며 호출은 그 폴더의 `BLUEPRINT.md` 를 읽은 한 번이다. `/context` 출력 두 개는 환경 변수가 없을 때만 `AutoMem` 줄이 있다. 대기 중인 결정이 19건이고 모두 `decided` 인 것은 직접 셌다. 결과 파일이 적지 않은 것이 하나 있다. 확인 1 의 두 세션은 개인 메모 폴더가 추가 작업 폴더로 걸려 있었다(기록의 `init` 이벤트). 세션이 그 폴더를 읽을 수는 있었고, 읽지 않았다. PM 세션의 브랜치는 아직 이 브랜치에 가져오지 않았다.
- 2026-12-11 사용자가 PM 세션의 브랜치를 가져와 카드를 닫으라고 했다(PO 세션의 물음 "브랜치 claude/pm-w457을 가져와 리뷰를 받고 카드 W-00000457을 닫을까요?" 에 "네, 닫으세요"). PO 세션이 PM 세션의 브랜치를 커밋 `0371a2e7` 하나로 가져왔다.

## Verification

- Checks at close 2026-12-11: 1 passed — `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-11 by claude_review_companion: approved (1 PASS ran, 2 PASS ran, 3 PASS read)
- Load at close 2026-12-11: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
