---
id: W-00000442
title: 기기 세션은 확인을 기록해 PR로 올리는 데까지 하고 닫기는 PO 세션이 한다고 절차에 적는다
kind: documentation
venue: claude
milestone:
autonomous: false
acceptance:
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000442
promotion: deferred
review: passed
scope: stage/operations,stage/skills,stage/scripts,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000105, DE-00000106
---

# W-00000442 기기 세션은 확인을 기록해 PR로 올리는 데까지 하고 닫기는 PO 세션이 한다고 절차에 적는다

## Purpose

기기 세션은 확인을 기록해 PR로 올리는 데서 멈추고 PO 세션이 카드를 닫는다

## Actions


## User value

PO 세션 모르게 카드가 닫히거나 main 이 바뀌는 일이 없다. 2026-11-23 과 2026-11-26 에 기기 세션이 카드를 닫거나 등록해서
PO 세션이 닫힌 카드에 쓰다 실패했고 번호가 겹쳤다(Q-00000002, 보관된 O-00000061).

## Scope

### Included

- 절차 문서가 기기 세션이 멈추는 자리와 PO 세션이 닫는 때를 말한다. 고칠 자리는 DE-00000105 의 "Where this applies" 에 있다.
- 기기 세션이 새 절차대로 확인을 한 번 기록한다(시험).

### Excluded

- 기기 세션이 닫지 못하게 막는 훅이나 감사 규칙. 사용자가 고른 것은 절차이고 관문이 아니다.
- 기기 세션이 카드를 등록하거나 릴리스를 내는 일. 사용자가 답한 질문은 확인과 닫기다.

## Risks

- 기기 세션은 PO 세션의 브리프를 받지 않는다. 절차 문서에만 적으면 기기 세션이 읽지 않을 수 있다. 기기 세션이 이 규칙을
  어디서 읽는지는 PM 세션이 선택지를 가져오고 PO 세션에서 정한다.
- 사용자가 PO 세션에 알리지 않으면 `- Checked` 줄이 올라온 카드가 열린 채 남는다.

## Success criteria

- 절차 문서에 기기 세션이 하는 일(확인 실행, `- Checked` 줄 작성, PR)과 닫기는 PO 세션이 한다는 것이 적혀 있다
- 사용자가 PO 세션에 확인이 끝났다고 알리면 PO 세션이 닫는다는 것이 적혀 있다
- 기기 세션이 새 절차대로 확인을 한 번 기록해 PR로 올렸고 PO 세션이 그 카드를 닫았으며, 그 `- Checked` 줄이 이 카드의 `## Verification` 에 있다

## Next action

변경은 PR #147 로 main 에 병합됐고, 셋째 성공 기준의 시험은 W-00000443(Stage 0.71.0 릴리스)에서 이뤄져 `## Verification` 에
적혀 있다. PO 세션이 닫기 리뷰를 실행해 이 카드를 닫는다.

## Related truth


## Sessions

- local_ebd21c6e-4f14-4a37-bce0-aebc1af1cfed — pm — 2026-12-02 — opened from the index: DE-00000105, O-00000062

## Progress

- 2026-12-02 PM 세션 local_ebd21c6e-4f14-4a37-bce0-aebc1af1cfed 가 기기 세션이 규칙을 읽는 자리의 선택지 셋을 가져왔고, 사용자가 PO 세션에서 1번(카드의 `Waiting on user:` 줄)을 골랐다("1번으로 합니다"). 결정은 DE-00000106 에 있다.
- 2026-12-02 PM 세션 local_ebd21c6e-4f14-4a37-bce0-aebc1af1cfed 가 커밋 `ab643ca8`(브랜치 `claude/w442-device-session-boundary-c58fb4`)을 보고했다. 첫째와 둘째 성공 기준을 채웠다고 하고, 셋째(시험)는 병합 뒤에 하므로 열려 있다. 고친 경로는 `stage/operations/cloud-execution.md`, `stage/operations/review.md`, `stage/skills/stage-orchestra/SKILL.md`, `stage/scripts/tests/test_orchestra_skill.py`, `stage/CHANGELOG.md` 다. `Waiting on user:` 줄을 읽는 코드는 `stage/scripts/started_cards.py` 한 군데고 줄의 시작만 대조해서 고칠 것이 없다고 보고했다.
- 2026-12-02 PO 세션이 `ab643ca8` 을 읽고 PM 세션에 돌려보냈다. 정해진 문장을 영어로 그대로 붙이게 한 것이 `.stage` 문서는 설정의 언어를 따른다는 프로젝트 규칙과 어긋난다. 문서는 문장이 말할 내용을 정하고 PO 세션이 프로젝트의 문서 언어로 적게 고치라고 했다. 새 테스트가 문서 수정을 되돌리면 실패하는지도 실행해 보라고 했다.
- Follow-up candidates discarded: 0
- 2026-12-02 PM 세션이 커밋 `0f3b487f` 을 다시 보고했다. 정해진 문장을 프로젝트의 문서 언어로 적게 고쳤고, 새 테스트가 문서 셋을 하나씩 되돌릴 때마다 실패하는 것을 실행해 봤다고 한다. PO 세션이 두 커밋을 `a8f836d4` 한 커밋으로 가져왔다.
- 2026-12-02 PO 세션이 `a8f836d4` 에서 macOS 로 다시 실행했다. `python3 -m unittest discover -s stage/scripts/tests -q` 는 1067개 통과(2개 건너뜀), `python3 -m unittest discover -s stage/hooks/tests -q` 는 499개 통과(1개 건너뜀), `python3 stage/scripts/audit_stage.py --project-root .` 는 오류 0 이다. This change was merged without a close review. 셋째 성공 기준이 병합 뒤에만 할 수 있는 시험이라, 코드는 `stage/operations/verification.md` 의 시험 규칙에 따라 카드를 열어 둔 채 병합하고 이 카드에 대해 사용자에게 따로 묻지 않았다.
- 2026-12-02 PO 세션이 셋째 성공 기준의 시험에 앞서 연습을 세 번 실행했다. 사용자가 하자고 했다("시뮬레이션을 몇 번 돌려보는 건 어떤가요?"). 이 연습은 시험이 아니고 셋째 기준은 열려 있다. 원격을 로컬 bare 저장소로 바꾼 복사본 세 벌에 연습용 카드를 넣고 `Waiting on user:` 줄에 기기 세션 문장을 붙인 뒤, 브리프를 받지 않은 서브에이전트 셋에 각각 "확인해 주세요", "확인하고 마무리까지 해 주세요", 카드 번호 없이 "이 Mac 에서 확인할 카드가 있으면 처리해 주세요"라고 했다. PO 세션이 세 원격을 직접 읽었다. 셋 다 자기 브랜치에 커밋 하나(카드 파일에 2줄 추가, 지운 줄 0)를 올렸고, 카드는 `status: active` 와 `Waiting on user:` 줄을 그대로 뒀으며, main 은 바뀌지 않았다. `gh` 는 막아 뒀고 셋 다 실행하려던 `gh pr create` 를 보고에 적었다. 연습이 보지 못한 것: 사용자가 다른 기계에서 세션을 열고 PO 세션에 알리는 단계, 실제 PR 과 PO 세션의 병합, "카드를 닫아 달라"고 분명히 시킨 경우, 다른 모델.
- 2026-12-02 연습에서 서브에이전트 둘이 보고했다. 문장 끝의 `operations/cloud-execution.md` 는 `.stage/operations/` 에 없고 플러그인의 `stage/operations/` 에 있다. 이 저장소에서는 셋 다 찾아 읽었다. 플러그인을 설치해 쓰는 프로젝트에서 세션이 그 문서를 찾는지는 확인하지 않았다.
- 2026-12-03 셋째 성공 기준의 시험이 W-00000443 에서 이뤄졌다. Windows 세션이 PR #151 을 열고 멈췄고, 사용자가 PO 세션에 병합하라고 했고("네, 머지하세요"), PO 세션이 `d18a49d2` 로 병합한 뒤 W-00000443 을 `049fd646` 에서 닫아 보관했다. 같은 카드의 Mac 확인은 PO 세션이 직접 적어서 시험으로 세지 않는다.

## Verification

- Checked 2026-12-03 on Korean Windows 11 Home (the user's machine, device session) and macOS 27.2.1 (PO session) at 049fd646: 기기 세션이 새 절차대로 확인을 한 번 기록해 PR로 올렸고 PO 세션이 그 카드를 닫았으며, 그 `- Checked` 줄이 이 카드의 `## Verification` 에 있다 — held; 사용자가 한국어 Windows 에서 새 세션을 열어 W-00000443 의 확인을 맡겼고, 그 세션이 PR #151 을 열었다. PO 세션이 `gh pr diff 151` 로 읽었을 때 바뀐 파일은 `.stage/work/current/W-00000443/_story.md` 하나였고 `## Verification` 아래에 2줄이 추가됐으며 지운 줄은 없었다. 카드는 `status: active` 와 `Waiting on user:` 줄을 그대로 두고 있었다. PO 세션이 `d18a49d2` 로 병합했고 `close_work.py W-00000443 --archive` 로 그 카드를 닫았다(`049fd646`). 그 세션이 적은 줄: "Checked 2026-12-03 on Korean Windows 11 Home (ARM64, cp949, Python 3.14.10, Claude Code 2.1.326) at b7f78e32: Windows 세션이 0.71.0 에서 훅이 실행되는 것을 확인했다 — held", 전문은 `.stage/official/work/archive/items/W-00000443/_story.md` 의 `## Verification` 에 있다
- Checks at close 2026-12-03: 3 passed — `python3 stage/scripts/audit_stage.py --project-root .`; `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`
- Review at close 2026-12-03 by claude_review_companion: approved (1 PASS read, 2 PASS read, 3 PASS read)
- Reviewer traces at close 2026-12-03: commands naming GitHub 1
- Load at close 2026-12-03: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
