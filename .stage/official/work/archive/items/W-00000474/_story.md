---
id: W-00000474
title: 두 세션이 결정을 하나씩 적으면 대기 중 결정 목록에서 충돌한다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -p test_decision_index_merge.py -q"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000474
promotion: deferred
review: passed
scope: .gitattributes,stage/scripts/refresh_decision_index.py,stage/operations/cloud-execution.md,.stage/operations/parallel-sessions.md
promotes:
decision_refs: DE-00000122
---

# W-00000474 두 세션이 결정을 하나씩 적으면 대기 중 결정 목록에서 충돌한다

## Purpose

두 브랜치가 결정 기록을 하나씩 더한 뒤 합치면 .stage/decisions/index.md 에서 git 이 충돌로 멈춘다

## Actions


## Scope

### Included


### Excluded


## Success criteria

- 두 브랜치가 결정 기록을 하나씩 더하고 refresh_decision_index.py 를 실행한 뒤 절차대로 합치면, 손으로 고친 줄 없이 두 결정이 모두 목록에 있고 audit 오류가 없다

## Next action

닫기 리뷰를 받고, 사용자가 바뀐 경로와 기준별 판정을 확인한 뒤에 닫는다(DE-00000087: 이 카드는 `stage/operations/` 와 `.stage/operations/` 를 고쳤다).

## Related truth

- 2026-12-22 에 임시 복제본 둘로 해 보았다. 각자 카드를 등록하고 `CHANGELOG.md` 와 보관 목록에 한 줄씩 더한 두 브랜치는 충돌 없이 합쳐졌고, 결정 기록까지 하나씩 더한 두 브랜치는 `.stage/decisions/index.md` 에서만 충돌했다.
- 실제로는 `b144f5f3`(2026-12-20)이 같은 파일에서 충돌했다. 한 세션이 자기 브랜치를 다시 합친 머지였다.
- DE-00000091 은 이 목록도 다른 세 목록과 같은 방식으로 다룬다고 정했는데, W-00000377 은 세 목록만 옮겼다.

## Sessions

## Progress

- 2026-12-23 사용자가 남은 일을 다 하라고 해서("다 해라 할 수 있는 건 다해라", "싹다 해라", "할 수 있는거 병렬로 다 처리해뿌라") 꺼냈다. 사용자는 이 카드를 지목하지 않았다. 메인 채팅이 남은 일로 이 카드를 골랐고, 목적과 성공 기준은 여전히 사용자의 말이 아니다.
- 먼저 문제가 지금도 있는지 봤다. 실제 머지 `b144f5f3` 의 두 부모를 다시 합치면 지금도 `.stage/decisions/index.md` 에서 충돌한다. 충돌 표시를 둔 채 `refresh_decision_index.py` 를 실행하면 표시가 표 아래에 남고 감사는 오류를 내지 않았다.
- 고치는 방법은 DE-00000122 로 정했다. 사용자가 고른 것이 아니라 이 세션이 골랐다. DE-00000091 의 글자(파일을 없앤다)와 다르다.
- 카드의 scope 밖을 고쳤다: `stage/scripts/init_stage.py`(다른 프로젝트의 `.gitattributes`), `stage/scripts/close_pm_card.py`(기준 브랜치를 합치고 바로 push 하는 길), `stage/skills/stage-drive/SKILL.md`, `stage/operations/artifacts.md`, `stage/CHANGELOG.md`, 시험 파일 셋.
- 문서만 받은 서브에이전트가 "Merge a pull request" 를 처음 따라 했을 때(`a016347f`) 손으로 고친 줄 없이 끝났고, 헷갈린 곳 둘을 알려 줬다: 목록 충돌 항목과 일반 충돌 항목 가운데 어느 것을 따르는지, 명령의 둘째 출력 줄이 바뀌었다고 하면 무엇을 커밋하는지. 그 둘을 고친 것이 `5a2583dd` 이고, 아래 확인은 그 커밋에서 새 서브에이전트 둘이 다시 했다.
- 두 번째 확인에서 서브에이전트가 알린 것 가운데 고치지 않은 것: "writes the table again with the conflict markers inside it" 가 표시가 남는다는 뜻으로도 읽힌다. 실제로는 표시가 0줄 남았다.
- 2026-12-23 첫 닫기 리뷰(같은 모델의 서브에이전트, `c6da02a2`)는 기준을 PASS(ran)로 판정했다. 그 판정은 닫기에 넘기지 않았다. 리뷰어가 빠진 자리를 하나 짚었기 때문이다: `stage/scripts/land_run.py` 는 실행 브랜치를 합치고 목록을 다시 만들지 않아서, 전에는 충돌로 멈추던 자리가 이제 어긋난 목록을 조용히 커밋한다. 세 번째 시도로 `land_run.py` 가 머지 안에서 목록을 다시 만들게 했고, 새 리뷰를 받는다.
- 리뷰어가 짚은 것 가운데 고치지 않고 DE-00000122 에 적은 것: union 이 표 밖의 글에도 걸린다, `close_pm_card.py prepare` 의 스쿼시는 그대로 둔다(바로 뒤의 감사가 본다).
- 2026-12-23 두 번째 닫기 리뷰(새 서브에이전트, `af24d867`)가 기준을 PASS(ran)로 판정했고 이 판정으로 닫았다. 리뷰어가 짚었고 고치지 않은 것: 손으로 하는 `git merge --squash` 와 `git cherry-pick` 은 이제 멈추지 않고 어긋난 목록을 남긴다. `cloud-execution.md` 의 "Merge a card that waits for the user's machine" 은 닫지 않고 합치므로 그 길에서는 어긋난 목록이 main 에 들어갈 수 있다(리뷰어가 문서를 읽고 판단, 끝까지 실행하지는 않음). 이 변경 전에 갈라진 브랜치는 main 을 처음 합칠 때 한 번 충돌하고 명령으로 풀린다(리뷰어가 실행).
- 이 카드 위의 글에서 틀린 수를 바로잡는다: scope 밖에서 고친 시험 파일은 셋이 아니라 넷이다(`test_land_run.py` 포함). 세 번째 시도 뒤의 시험 수는 1142 가 아니라 1143 이다. 두 `- Checked` 줄은 세 번째 시도(`land_run.py`) 전인 `5a2583dd` 에서 한 것이다.
- 닫기 리뷰 뒤에 바뀐 것은 시험 파일 하나다(`e610cd54`). Windows CI 에서 `test_decision_index_merge.py` 의 시험 4개가 실패했다. 파일을 바이트로 읽어 LF 글과 비교했는데, `refresh_index` 는 Windows 에서 CRLF 로 쓴다. 시험이 글 모드로 읽게 고쳤고 제품 코드는 리뷰가 본 그대로다. 그 뒤 CI 는 31개 중 30개 통과, macOS 3.12 한 개는 러너를 못 받아 취소되었다.
- Follow-up candidates: registered 0, discarded 1

### Executor report at close — 2026-12-23

```
What changed: Third attempt: stage/scripts/land_run.py writes the pending-decision index again inside its landing merge (before the merge commit) and stages it, and aborts the merge when the index cannot be written; stage/scripts/tests/test_land_run.py gains one test that fails without it; stage/CHANGELOG.md and stage/skills/stage-drive/SKILL.md say so. Earlier attempts: .gitattributes gives .stage/decisions/index.md merge=union and says why this one list that deletes rows may carry it. stage/scripts/refresh_decision_index.py: render_index counts git conflict marker lines between table rows as part of the table and rewrites them with it, and raises IndexFormatError when a <<<<<<< or >>>>>>> line stays outside the table. stage/scripts/init_stage.py adds the decision-index union line to a project's .gitattributes next to the archive line, and a re-run adds only the missing line. stage/scripts/close_pm_card.py finish refreshes the index after merging origin/<base>, commits it when it changed, then pushes. stage/operations/cloud-execution.md "Merge a pull request" gains the refresh step and the conflict case (second attempt: the conflict case sits under the general conflict step, and the step after the refresh reads git status instead of one output line); .stage/operations/parallel-sessions.md, stage/skills/stage-drive/SKILL.md and stage/operations/artifacts.md say the same; stage/CHANGELOG.md has the Unreleased line. New test file stage/scripts/tests/test_decision_index_merge.py (7 tests; 4 fail without the change), one new test in test_close_pm_card.py (fails without the refresh call), test_init_stage.py follows the two entries.
Why: W-00000474's criterion: two branches that each add a decision record merge by the procedure with no row edited by hand, both decisions are listed and the audit has no error.
Decisions made: Third attempt followed the first close review (approved, 1 PASS ran, not handed to the close): the reviewer read land_run.py and found that it merges a run branch without refreshing the index, so two runs that each recorded a decision would now commit a stale index where they used to stop on a conflict; fixed in land_run.py, which is outside the card's scope. Left close_pm_card.py prepare's squash unchanged, because the squash commit's paths must match the PM session's report and prepare runs the audit right after. Second attempt changed only stage/operations/cloud-execution.md, after a fresh sub-agent that followed the section alone reported two unclear points: whether the index conflict item also fires the general conflict item, and what to do when the command's second output line reports a change. Chose union plus refresh over removing the index file as DE-00000091 worded it, recorded as DE-00000122 (the session chose, not the user). Added conflict-marker handling so a checkout without the attribute resolves with the same command. Crossed the card's scope, all needed for the purpose: stage/scripts/init_stage.py (other projects need the line), stage/scripts/close_pm_card.py (its finish merges the base branch and pushes without the manual step), stage/skills/stage-drive/SKILL.md and stage/operations/artifacts.md (they describe the union files and the refresh command), stage/CHANGELOG.md (repository rule), and the test files. Renamed init_stage.py's output line "Archive index merge entry" to "Union merge entries". The official decision index keeps plain merging because its rows are written by hand.
Work not done: A union merge also keeps both sides of a prose line outside the table and the audit does not report it (the reviewer ran it; DE-00000122 Follow-up). Removing the index file was not built. CI does not run the audit, so a skipped refresh shows only when someone runs the audit or closes a card. GitHub's merge button still ignores the attribute; the existing merge-the-base-first procedure covers it. Windows and macOS are checked only by the pull request's CI.
```

## Verification

- 환경은 `cloud` 다. 닫기 리뷰는 같은 모델 리뷰이고 교차 venue 리뷰가 아니다. 이 컨테이너에는 agy 도 Codex 도 없고 `claude` CLI 도 로그인되어 있지 않다(2026-12-23 에 실행해 확인). 이 세션이 띄운 Claude 서브에이전트가 `review.reviewers.claude` 의 지시문으로 판정하고, `close_work.py` 에는 그 판정 파일을 넘기는 명령만 이번 닫기에 한해 준다. `settings.json` 은 커밋하지 않는다.
- 2026-12-23 이 컨테이너에서 `5a2583dd` 로 실행: `python3 -m unittest discover -s stage/hooks/tests -q` 506 tests OK, `python3 -m unittest discover -s stage/scripts/tests -q` 는 `a016347f` 에서 1142 tests OK(그 뒤 바뀐 것은 `stage/operations/cloud-execution.md` 한 파일이고 그 문서를 읽는 `test_orchestra_skill.py` 는 다시 통과), `python3 stage/scripts/audit_stage.py --project-root .` errors=0.
- 새 시험이 고치기 전에는 실패하는지 봤다: `.gitattributes` 와 `refresh_decision_index.py` 를 되돌리면 `test_decision_index_merge.py` 7개 중 4개가 실패하고, `close_pm_card.py` 의 다시 만들기 호출을 빼면 `test_close_pm_card.py` 의 새 시험이 실패한다.
- Checked 2026-12-23 on 클라우드 세션 컨테이너(Linux, git 2.43, Python 3.13, 이 저장소를 복제한 임시 저장소 `/tmp/w474-proc2`) at 5a2583dd: 1 — held; 세션 a 와 b 가 실제 `register_work.py` 와 `stage_record_ids.py` 로 카드와 결정 기록(DE-00000123, DE-00000124)을 하나씩 더하고 `refresh_decision_index.py` 를 실행해 올린 뒤, a 를 머지 버튼처럼(text 병합) main 에 합치고, 문서 `stage/operations/cloud-execution.md` 의 "Merge a pull request" 만 받은 서브에이전트가 b 에서 `git fetch origin`, `git merge origin/main`, `python3 stage/scripts/refresh_decision_index.py --project-root .`, `git status --short`, 커밋, `git push origin b` 를 실행 — 머지는 멈추지 않았고, union 이 남긴 순서(124, 123)를 명령이 고쳐 커밋 하나(`0cf3152f`)가 생겼고, 손으로 고친 줄은 없고, 목록에 두 결정이 모두 있고, `audit_stage.py` 가 errors=0 이고, 그 뒤 text 병합으로 b 를 main 에 합치는 것도 멈추지 않았다
- Checked 2026-12-23 on 클라우드 세션 컨테이너(Linux, git 2.43, Python 3.13, 같은 임시 저장소에서 `.git/info/attributes` 로 목록의 union 을 끈 체크아웃 c) at 5a2583dd: 1 — held; 세션 c 가 결정 기록 DE-00000125 를 더한 뒤, 같은 문서 절만 받은 다른 서브에이전트가 c 에서 `git merge origin/main`(목록에서 충돌로 멈춤), `python3 stage/scripts/refresh_decision_index.py --project-root .`, `git add .stage/decisions/index.md`, `git commit --no-edit`, `git push origin c` 를 실행 — 명령 뒤 충돌 표시가 0줄이고, 손으로 고친 줄은 없고, 목록에 두 결정(123, 125)이 모두 있고, `audit_stage.py` 가 errors=0 이다

- 사용자 확인 — 2026-12-23 (DE-00000087, 메인 채팅이 전달): 사용자가 "193번 병합해 줘" 라고 했다. 메인 채팅의 질문 "PR 193번의 카드를 닫고 병합할까요?" 에 대한 답이다. 사용자가 본 것: 무엇을 고쳤는지 한 줄, 목록 파일을 없애지 않고 양쪽 줄을 남긴 뒤 다시 만드는 방식이라 DE-00000091 의 글자와 다르다는 것, 합친 뒤 명령을 빠뜨리면 감사를 돌릴 때에야 드러난다는 것, 시험과 감사 통과, CI 31개 중 30개 통과와 Windows 줄바꿈 실패를 고쳤다는 것, macOS CI 하나가 대기 중이라는 것. 이 스레드의 보고에는 바뀐 스크립트 넷과 문서, 같은 모델 서브에이전트 리뷰의 판정(기준 1개 PASS, ran, 읽기로만 판정한 기준 없음), 리뷰어가 짚고 고치지 않은 스쿼시·체리픽 길이 있었다. 경로를 하나씩 나열한 목록은 보여 주지 않았다.
- Checks at close 2026-12-23: 3 passed — `python3 -m unittest discover -s stage/scripts/tests -p test_decision_index_merge.py -q`; `python3 stage/scripts/audit_stage.py --project-root .`; `python3 -m unittest discover -s stage/hooks/tests -q`
- Review at close 2026-12-23 by claude-subagent: approved (1 PASS ran)
- Load at close 2026-12-23: attempts 3, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
