---
id: W-00000478
title: Stage 0.73.0 을 릴리스한다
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
retrospective_ref: R-00000478
promotion: not_applicable
review: passed
scope: stage/CHANGELOG.md,stage/.claude-plugin,stage/.codex-plugin,stage/.antigravity-plugin
promotes:
decision_refs:
---

# W-00000478 Stage 0.73.0 을 릴리스한다

## Purpose

0.72.0 뒤에 고친 것이 플러그인을 설치해 쓰는 사람에게 닿는다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- stage/CHANGELOG.md 의 맨 위 릴리스와 매니페스트 셋(Claude, Codex, Antigravity)이 0.73.0 이고 Unreleased 는 비어 있다
- stage/CHANGELOG.md 의 0.73.0 절이 올리는 사람에게 달라지는 동작을 맨 앞에 말하고, 0.72.0 뒤에 stage/ 에 들어간 변경을 빠뜨리지 않는다
- 설정이 빈 Claude Code 에서 0.72.0 을 설치한 뒤 이 브랜치로 올리면 claude plugin list 가 0.73.0 을 보여 주고, 설치된 그 폴더의 훅이 .stage 를 지우는 명령을 거부한다

## Next action


## Related truth


## Sessions


## Progress

- 2026-12-24 지휘 세션이 다음 Stage 릴리스를 PR 로 준비하라고 했다. 근거로 붙인 사용자의 말은 "할 수 있는 일들 다 해라임마"다. 병합하면
  공개되므로 병합은 사용자의 답을 받은 뒤에 한다. 목적과 성공 기준은 이 세션이 앞 릴리스 카드 W-00000475 를 본떠 적었다.
- 올리는 자리는 minor 다. 전에는 통과하던 명령을 이제 거부한다(W-00000477 의 삭제 관문과 등록 관문, 저장소 밖으로 나가는 추적된
  `.stage` 링크). 1.0 전이라 이런 변경도 minor 로 올린다(W-00000475 와 같다).
- Unreleased 절은 카드마다 쌓인 글이라, 올리는 사람이 달라지는 동작을 먼저 보도록 릴리스 전에 다시 썼다.
- 첫 닫기 리뷰가 변경 기록에서 코드와 다른 문장 셋을 짚어 반려했다(`OUT` 이 비었을 때를 늘 막는다는 문장, 헛되이 막는 모양이 둘뿐이라는
  문장, `--host` 를 다른 주소로 두었을 때의 문장). 셋 다 훅과 서버로 다시 확인해 고쳤고, 병합 전이라 릴리스 커밋을 새로 만들었다.
- 둘째 리뷰는 `--host 0.0.0.0` 일 때 `[::1]` 로는 열리지 않는다고 짚었다(서버가 IPv4 로만 듣는다). 그 문장을 고치고 릴리스 커밋을 다시 만들었다.
- Follow-up candidates: registered 0, discarded 0


### Executor report at close — 2026-12-24

```
What changed: Rewrote the queued changelog section for a user who upgrades (commit e7c7dbcf), then titled it 0.73.0 and moved the Claude, Codex and Antigravity manifests to 0.73.0 with one run of release_plugin.py stage --bump minor (commit 107ecea4).
Why: W-00000478 purpose: the changes merged since 0.72.0 reach people who already installed the plugin.
Decisions made: Minor bump because commands that used to pass are now stopped; the changelog entry of each card was merged into sections by what the reader needs, with the behaviour changes first. No path outside the card scope was changed by these two commits.
Work not done: Not merged, because merging publishes it and that needs the user's word. The update was not tried on the user's Mac or on Windows, and the installed hook was run as a command, not inside a Claude Code session.
```

## Verification

- 닫기 리뷰는 같은 모델 리뷰다. 이 클라우드 컨테이너에는 agy 도 Codex 도 없어 이 세션이 띄운 Claude 서브에이전트가 `review.reviewers.claude` 의 지시문으로 판정했다. `settings.json` 의 리뷰 명령은 이번 닫기에 한해 바꿨고 커밋하지 않았다.
- Checked 2026-12-24 on Linux (x86_64, Claude Code 2.1.357, 클라우드 컨테이너) at 107ecea4: 설정이 빈 Claude Code 에서 0.72.0 을 설치한 뒤 이 브랜치로 올리면 claude plugin list 가 0.73.0 을 보여 주고, 설치된 그 폴더의 훅이 .stage 를 지우는 명령을 거부한다 — held; 빈 `CLAUDE_CONFIG_DIR` 에서 저장소 사본(main 을 `8129c431` 로 둠)을 마켓플레이스로 더해 `claude plugin install` 로 0.72.0 을 설치하고, main 을 `107ecea4` 로 옮긴 뒤 `claude plugin marketplace update` 와 `claude plugin update stage@noory-ai` 를 실행했다. `updated from 0.72.0 to 0.73.0` 과 `Version: 0.73.0`, `Status: √ enabled` 가 나왔다. 설치된 `plugins/cache/noory-ai/stage/0.73.0/hooks/stage_guard.py` 에 `D=.stage; rm -rf "$D"` 를 글로만 넣자 `permissionDecision: deny` 가 나왔다. 훅은 Claude Code 세션이 아니라 명령으로 직접 실행했다

- Review at close 2026-12-24 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran, 3 PASS ran)
- Reviewer traces at close 2026-12-24: ignored files written 40 (stage/scripts/__pycache__/audit_close_evidence.cpython-313.pyc, stage/scripts/__pycache__/audit_model_tier.cpython-313.pyc, stage/scripts/__pycache__/audit_stage.cpython-313.pyc, stage/scripts/__pycache__/close_pm_card.cpython-313.pyc, stage/scripts/__pycache__/close_record.cpython-313.pyc, stage/scripts/__pycache__/codex_companion.cpython-313.pyc, stage/scripts/__pycache__/drive.cpython-313.pyc, stage/scripts/__pycache__/drive_parallel.cpython-313.pyc, stage/scripts/__pycache__/driver_environment.cpython-313.pyc, stage/scripts/__pycache__/driver_git.cpython-313.pyc, +30 more)

- Review at close 2026-12-24 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran, 3 PASS ran)

- Checks at close 2026-12-24: 3 passed — `python3 stage/scripts/release_plugin.py stage --check-released`; `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s tests -q`
- Review at close 2026-12-24 by claude-subagent: approved (1 PASS ran, 2 PASS ran, 3 PASS ran)
- Load at close 2026-12-24: attempts 3, review FAIL rounds 2, repeated findings unknown, driver rounds 0, driver failures 0 (timed out 0)
