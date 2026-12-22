---
id: W-00000475
title: Stage 0.72.0 을 릴리스하고 Stage 작업을 매듭짓는다
kind: release
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 stage/scripts/release_plugin.py stage --check-released"
  - "python3 -m unittest discover -s stage/hooks/tests -q"
  - "python3 -m unittest discover -s tests -q"
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000475
promotion: not_applicable
review: passed
scope: stage/CHANGELOG.md,stage/.claude-plugin,stage/.codex-plugin,stage/.antigravity-plugin
promotes:
decision_refs:
---

# W-00000475 Stage 0.72.0 을 릴리스하고 Stage 작업을 매듭짓는다

## Purpose

0.71.3 뒤에 Unreleased 에 쌓인 변경이 설치하는 사람에게 닿고, Stage 가 여기서 매듭지어진다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- stage/CHANGELOG.md 의 맨 위 릴리스와 매니페스트 셋(Claude, Codex, Antigravity)이 0.72.0 이고 Unreleased 는 비어 있다
- 설정이 빈 Claude Code 에 이 저장소를 마켓플레이스로 더해 stage 를 설치하면 claude plugin list 가 0.72.0 을 보여 주고, 설치된 그 폴더의 SessionStart 훅이 세션 시작 글을 낸다

## Next action

닫기 리뷰를 받고 닫는다.

## Related truth


## Sessions


## Progress

- 2026-12-22 사용자가 지휘 세션의 정리(열린 PR 과 대기 카드 없음, 남은 것은 리뷰 품질·덜어내기·릴리스)를 보고 매듭짓자고 했다("스테이지 그럼 매듭짓자"). 목적과 성공 기준은 이 세션이 그 말과 앞 릴리스 카드 W-00000455 를 본떠 적었다.
- 올리는 자리는 minor 다. 새 명령(`close_pm_card.py`, `import_executor_report.py --check`)이 들어가고, 전에는 통과하던 것을 거절한다: 검사 명령이 있는 카드인데 리뷰어가 한 기준도 실행하지 않은 승인, 클라우드 세션에서 환경을 적지 않은 등록과 시작. 1.0 전이라 깨는 변경도 minor 로 올린다(W-00000431 과 같다).
- `origin/main`(`8f065029`)을 받은 뒤 `python3 stage/scripts/release_plugin.py stage --bump minor` 를 한 번 실행했고 커밋 `8129c431` 로 만들었다. `stage-orchestra` 의 `release_commit` 규칙에 따라 PM 세션을 열지 않았다.
- 클라우드 세션이라 `--environment cloud --review` 로 등록해야 했다(W-00000467). 앞의 릴리스 카드들과 달리 닫기 리뷰를 받는다. 이 컨테이너에는 agy 도 Codex 도 없고 `claude` CLI 도 로그인되어 있지 않다. 리뷰를 Claude 서브에이전트로 받을지는 W-00000470 때처럼 사용자에게 묻는다.
- 2026-12-22 사용자가 PR #186 은 검사가 모두 통과하면 병합하고, M-00000005 는 닫고, M-00000006 은 열어 두자는 추천을 골랐다("추천대로 갑시다."). 그 물음에는 닫기 리뷰를 누가 하는지가 없어서 따로 묻는다.
- PR #186 의 첫 CI 는 31개 중 25개가 통과했고 macOS 6개는 러너를 배정받지 못해 취소됐다.
- PR #186 의 마지막 커밋 `eb7788ed` 에서 CI 31개가 모두 통과한 뒤 `3ef281be` 로 병합했다. This change was merged without a close review. 닫기 리뷰는 병합 뒤에 받는다.
- 2026-12-22 사용자가 이 카드의 닫기 리뷰를 Claude 로 하라고 했다("Claude로 닫기", 두 카드의 마지막 리뷰를 Claude 에게 맡길지 물은 것에 대한 답).
- Follow-up candidates: registered 0, discarded 0
- 맥북에서 설치본을 보는 기준은 넣지 않았다. 매듭짓는 카드가 사용자의 기계를 기다리며 열려 있지 않게, 빈 설정의 Claude Code 에 설치해 보는 기준으로 바꿨다.

### Executor report at close — 2026-12-22

```
What changed: Titled the queued changelog entries as 0.72.0 and moved the Claude, Codex and Antigravity manifests to 0.72.0 with one run of release_plugin.py stage --bump minor (commit 8129c431).
Why: W-00000475 purpose: the changes queued since 0.71.3 reach people who install the plugin, and Stage work stops here for now.
Decisions made: Minor bump because new commands were added and closes and registrations that used to pass are now refused; replaced the usual MacBook install criterion with an install into an empty Claude Code config so the card does not wait for the user's machine; merged only after all 31 CI jobs passed, re-running macOS jobs GitHub had cancelled for lack of a runner; merged with the card open. No path outside the card scope was changed by the release commit.
Work not done: The installed plugin was not looked at on the user's Mac or on Windows; the installed hook was run as a command, not inside a Claude Code session.
```

## Verification

- 닫기 리뷰는 같은 모델 리뷰다. 이 클라우드 컨테이너에는 agy 도 Codex 도 없고 `claude` CLI 도 로그인되어 있지 않다. 이 세션이 띄운 Claude 서브에이전트가 `review.reviewers.claude` 의 지시문으로 판정했고, `close_work.py` 에는 그 판정 파일을 넘기는 명령만 이번 닫기에 한해 줬다. `settings.json` 은 커밋하지 않았다.
- Checked 2026-12-22 on Linux (x86_64, Claude Code 2.1.355, 클라우드 컨테이너) at 8129c431: 설정이 빈 Claude Code 에 이 저장소를 마켓플레이스로 더해 stage 를 설치하면 claude plugin list 가 0.72.0 을 보여 주고, 설치된 그 폴더의 SessionStart 훅이 세션 시작 글을 낸다 — held; 빈 `CLAUDE_CONFIG_DIR` 에서 `claude plugin marketplace add`, `claude plugin install stage@noory-ai`, `claude plugin list` 를 실행했고 `Version: 0.72.0`, `Status: √ enabled` 가 나왔다. 설치된 `plugins/cache/noory-ai/stage/0.72.0` 의 `init_stage.py` 로 만든 새 프로젝트에서 그 폴더의 `stage_guard.py SessionStart` 가 `## Stage context` 로 시작하는 글을 냈고 `audit_stage.py --strict` 는 오류 0, 경고 0 이었다. 훅은 Claude Code 세션이 아니라 명령으로 직접 실행했다
- 닫기 리뷰어가 짚은 것: 로컬 경로로 더한 설치본은 저장소 폴더에서 읽힌다(`Read from: /home/claude/noory-ai/stage`). 위 `- Checked` 줄이 손으로 실행한 `plugins/cache` 의 훅은 그 설정의 실제 세션이 쓰는 폴더가 아니다. 리뷰어가 GitHub 의 `noory-code/noory-ai` 에서 따로 설치해 `claude -p` 를 띄웠고, 그 세션은 `cache/noory-ai/stage/0.72.0` 의 훅을 읽어 `SessionStart` 가 상태 0 으로 끝났다.
- 2026-12-22 릴리스 커밋 전 트리(`8f065029`, 릴리스는 버전 줄과 제목만 바꾼다)에서 `stage/hooks/tests` 506개, `stage/scripts/tests` 1133개, `tests` 11개, `plainly/tests` 22개가 통과했다. 맥과 Windows 는 PR 의 CI 가 본다.


- Checks at close 2026-12-22: 3 passed — `python3 stage/scripts/release_plugin.py stage --check-released`; `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s tests -q`
- Review at close 2026-12-22 by claude-subagent: approved (1 PASS ran, 2 PASS ran)
- Load at close 2026-12-22: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
