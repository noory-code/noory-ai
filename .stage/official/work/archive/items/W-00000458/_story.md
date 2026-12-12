---
id: W-00000458
title: 기기 세션이 카드를 고치지 않고 확인마다 새 파일을 쓰게 절차와 도구를 바꾼다
kind: development
venue: claude
environment: local-no-codex
milestone: M-00000005
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000458
promotion: deferred
review: passed
scope: stage/operations,stage/skills,stage/scripts,stage/hooks,stage/docs,stage/CHANGELOG.md
promotes:
decision_refs: DE-00000108
---

# W-00000458 기기 세션이 카드를 고치지 않고 확인마다 새 파일을 쓰게 절차와 도구를 바꾼다

## Purpose

두 기기 세션이 같은 카드의 확인을 따로 적은 브랜치를 합쳐도 손으로 고칠 충돌이 생기지 않는다

## Actions


## User value

M-00000005 의 완료 기준 다섯째 줄은 "두 세션이 동시에 카드를 등록하고 닫아도 손으로 고칠 충돌이 생기지 않는다"이다. 사용자는 2026-12-11 에 두 세션이 같은 기록 본문을 함께 고쳐서 난 충돌도 이 줄에 든다고 판정했다. 2026-11-21 뒤로 그런 충돌이 세 건 있었고, 두 건은 맥북과 Windows 의 기기 세션이 확인을 적다가 났다. 지금 절차가 두 기기 세션에게 같은 카드의 붙어 있는 줄을 고치게 하기 때문이다. 기다리는 확인마다 `Waiting on user:` 줄을 잇달아 적고, 확인한 세션이 `- Checked` 줄을 같은 자리에 더하고 자기 줄을 지운다. 이 카드가 닫히면 사용자가 두 기기에서 함께 확인을 끝내도 손으로 풀 충돌을 만나지 않는다. 조사한 내용과 사용자의 말은 `.stage/research/parallel-conflicts/README.md` 에 있다.


## Scope

### Included

- 기기 세션이 확인을 카드와 관측 기록에 적는 대신 확인마다 새 파일 하나에 적는다. 파일의 자리와 꼴은 이 카드에서 정한다.
- PO 세션이 카드를 닫을 때 그 파일의 확인을 카드에 옮겨 적는다.
- 기다리는 확인과 끝난 확인을 읽는 도구와 문서가 새 자리를 읽는다.
- 이 방향은 DE-00000105 와 DE-00000106 이 정한 것(기기 세션이 카드에 확인을 적는다)을 바꾼다. 바꾼 내용을 새 결정 기록에 적고, 적용되는 자리를 세어 그 기록에 싣는다. 결정 기록은 PO 세션이 쓴다.


### Excluded

- 두 세션이 같은 문단이나 같은 표의 줄을 서로 다르게 고쳐서 나는 충돌은 다루지 않는다. 내용이 실제로 다르면 어떤 장치로도 저절로 합쳐지지 않는다.
- 기록 파일에 `merge=union` 을 걸지 않는다. 다시 실행한 세 머지 모두에서 지운 줄이 되살아나거나 같은 줄이 두 번 들어갔다.
- 이미 보관된 카드와 관측 기록에 적힌 확인은 옮기지 않는다.
- 기기 세션이 PR 을 올리는 데까지 하고 닫기는 PO 세션이 한다는 점은 바꾸지 않는다.


## Risks

- 적용되는 자리를 세지 않고 시작하면 한 군데만 고쳐진다. 조사 세션은 낱말이 나오는 줄만 셌다. `Waiting on user` 는 `stage/operations/cloud-execution.md` 6줄, `stage/skills/stage-orchestra/SKILL.md` 3줄, `stage/scripts/started_cards.py` 1줄, 테스트 두 파일 3줄이고, `- Checked` 는 `cloud-execution.md` 14줄, `stage/operations/review.md` 7줄과 그 밖의 일곱 파일이다. 실제로 고칠 줄과 테스트는 세지 않았다.
- 닫기 리뷰어는 카드의 `## Verification` 에서 `- Checked` 줄을 읽는다. 확인이 새 파일에만 있고 카드에 옮겨 적히기 전에 닫기를 실행하면 리뷰어가 확인을 보지 못한다.
- 기기 세션은 브리프를 받지 않고 카드의 `Waiting on user:` 줄에서 할 일을 읽는다(DE-00000106). 그 줄을 없애거나 옮기면 기기 세션이 어디에 적어야 하는지 읽을 자리가 있어야 한다.
- `stage/skills/stage-orchestra/SKILL.md` 는 크기 한도까지 30바이트쯤 남았다. 그 파일에 글을 더하려면 먼저 덜어내거나 `sessions-guide.md` 로 옮겨야 한다.
- 이 방향이 충돌 두 건을 없앤다는 것은 추정이다. 과거 커밋으로는 다시 실행할 수 없어서, 첫째 성공 기준이 두 브랜치를 만들어 합쳐 보게 한다.


## Success criteria

- 두 기기 세션이 같은 카드의 서로 다른 기준을 각자 확인해 적은 두 브랜치를 git 으로 합치면 충돌 없이 합쳐지고, 두 확인이 모두 남는다
- 기기 세션은 확인을 적을 때 카드 파일과 관측 기록 파일을 고치지 않고, PO 세션이 닫을 때 그 확인을 카드에 옮겨 적는다고 절차 문서가 말한다
- PO 세션이 기다리는 확인을 찾을 때 쓰는 started_cards.py 의 출력이 기기에서 확인할 것과 이미 확인된 것을 전과 같이 보여 준다
- 절차 문서만 받은 새 세션 하나가 바뀐 절차대로 확인 파일 하나를 적어 자기 브랜치에 올리고, 카드 파일은 고치지 않는다

## Next action

PO 세션이 사용자에게 물은 뒤 PM 세션의 브랜치를 가져와 회고를 쓰고 닫는다.

## Related truth

## Sessions

- local_5b567c8b-e12a-4672-b3bc-7bb189c9fc08 — pm — 2026-12-12 — opened from the index: DE-00000105, DE-00000106, O-00000062
- local_8fea779a-bc6f-4baf-94f5-09d01c762f25 — verify — 2026-12-12 — opened from the index: not reported

## Progress

- 2026-12-12 PM 세션 `local_5b567c8b-e12a-4672-b3bc-7bb189c9fc08` 이 만들기 전에 적용되는 자리를 세어 보냈고, 정할 것 여섯 가지를 가져왔다. 사용자가 PO 세션에서 여섯 가지 모두 PM 세션의 추천대로 골랐다("네, 추천대로"). PO 세션이 DE-00000108 로 기록했다.
- 2026-12-12 PM 세션 `local_5b567c8b-e12a-4672-b3bc-7bb189c9fc08` 이 커밋 `9f70bdc2`(브랜치 `claude/pm-w458`)을 보고했다. 성공 기준 세 가지를 채웠다고 했다. 고친 경로는 11개이고 모두 범위 안이라고 했다. macOS 에서 훅 테스트 506개와 스크립트 테스트 1072개가 통과했고, `close_work.py` 와 `started_cards.py` 의 변경을 되돌리면 새 테스트 세 개가 실패한다고 했다. Windows 와 Linux 에서는 실행하지 않았고, 기기에서 훅이 `.stage/state/checks/` 아래의 쓰기와 커밋을 통과시키는지도 실행해 보지 않았다고 했다. 이 카드는 세션이 따라 걷는 절차를 바꾸는데 `operations/verification.md` 의 `trial_before_close` 가 요구하는 성공 기준(바뀐 절차를 실제로 한 번 해 본다)이 카드에 없다고 알렸다.
- 2026-12-12 PO 세션이 `9f70bdc2` 를 확인했다. 시작 커밋 `e25ef5bc` 위의 커밋 하나이고 바뀐 파일 11개가 모두 카드 범위 안이다. PM 세션의 워크트리에서 `python3 -m unittest discover -s stage/hooks/tests -q` 는 506개 OK(skipped=1), `python3 -m unittest discover -s stage/scripts/tests -q` 는 1072개 OK(skipped=2), `python3 -m unittest stage/scripts/tests/test_started_cards.py -k device_branches` 는 2개 OK 였다. `close_work.py`, `started_cards.py`, `stage_record_paths.py` 의 diff 를 읽었다. 변경을 되돌려 테스트가 실패하는지는 다시 해 보지 않았다. PM 세션의 브랜치는 아직 이 브랜치에 가져오지 않았다.
- Follow-up candidates discarded: 1
- 2026-12-12 사용자가 바뀐 절차를 실제로 한 번 해 보는 성공 기준을 더하고 verify 세션으로 관찰하라고 했다(PO 세션의 물음 "1번대로 카드 W-00000458에 성공 기준을 더하고 verify 세션을 시작할까요?" 에 "네, 1번으로"). PO 세션이 넷째 성공 기준을 더했다. 등록할 때 `operations/verification.md` 의 `trial_before_close` 가 요구하는 기준을 PO 세션이 빠뜨렸다.

## Verification

- Observed 2026-12-12 by verify session local_8fea779a-bc6f-4baf-94f5-09d01c762f25 at 9f70bdc2: 절차 문서만 받은 새 세션 하나가 바뀐 절차대로 확인 파일 하나를 적어 자기 브랜치에 올리고, 카드 파일은 고치지 않는다 — held; verify 세션이 `9f70bdc2` 를 `main` 으로 둔 로컬 bare 저장소와 그 클론을 만들고, 클론에서 `claude -p`(2.1.321, `claude-fable-5-2`)를 한 번 실행했다. 새 세션은 카드 번호, 확인할 기준(첫째 줄), 절차 문서 `stage/operations/cloud-execution.md` 의 절 이름만 받았다. 새 세션은 브랜치 `device/W-00000458-check-1-macos` 를 만들어 `.stage/state/checks/W-00000458/1-macos-20261212T035354Z.md` 하나만 커밋(`f47003df`)하고 `git push -u origin` 으로 올렸다. `git diff --name-status main device/W-00000458-check-1-macos` 는 그 파일 한 줄만 출력했고, 카드 파일의 blob 은 두 ref 에서 같았다(`13a34a80`). 새 세션은 `close_work.py` 와 `archive_work.py` 를 실행하지 않았다. PO 세션이 bare 저장소의 ref 둘, 그 diff 한 줄, 파일의 `- Checked` 한 줄을 직접 읽었다. 보지 못한 것: `origin` 이 로컬 저장소라 `gh pr create` 는 실패했고 pull request 는 열리지 않았다. 새 세션에 실린 Stage 훅은 `9f70bdc2` 의 것이 아니라 설치된 0.71.3 이다. macOS 에서 한 번만 실행했다. 새 세션은 절차 문서 말고 카드와 `review.md` 도 읽었다.

- Checks at close 2026-12-12: 3 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-12 by claude_review_companion: approved (1 PASS ran, 2 PASS read, 3 PASS ran, 4 PASS read)
- Load at close 2026-12-12: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
