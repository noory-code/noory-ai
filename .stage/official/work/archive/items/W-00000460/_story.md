---
id: W-00000460
title: 저장소 CLAUDE.md 가 적은 릴리스 검사 명령이 stage 에서 통과하게 고친다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000460
promotion: deferred
review: passed
scope: CLAUDE.md,stage/scripts,stage/CHANGELOG.md,.github/workflows,.stage/operations/parallel-sessions.md
promotes:
decision_refs: DE-00000110
---

# W-00000460 저장소 CLAUDE.md 가 적은 릴리스 검사 명령이 stage 에서 통과하게 고친다

## Purpose

저장소 CLAUDE.md 의 Plugin Changes 3번이 릴리스 브랜치에서 실행하라고 적은 release_plugin.py stage --check-released 가 0.67.0 보다 앞선 릴리스 절에 뒤에 들어간 줄 때문에 exit 1 로 실패한다

## Actions


## Scope

### Included

- 다시 보이는 명령: 저장소 루트에서 `python3 stage/scripts/release_plugin.py stage --check-released` 를 실행하면 "stage/CHANGELOG.md: released sections gained lines after their release commit" 와 0.51.0, 0.49.0, 0.43.5, 0.14.0 절의 줄이 나오고 exit 1 이다. CI 는 `--since 0.67.0` 을 붙여 실행하고 그렇게 실행하면 통과한다(`.github/workflows/stage.yml:110`). W-00000459 의 PM 세션이 찾았고 PO 세션이 2026-12-12 에 다시 실행해 같은 글을 보았다.
- 문서의 명령을 CI 와 같게 고칠지, 앞선 절의 줄을 옮겨 명령이 그대로 통과하게 할지는 이 카드를 맡은 세션이 선택지로 PO 세션에 보낸다.

### Excluded


## Success criteria

- 저장소 CLAUDE.md 가 릴리스 브랜치에서 실행하라고 적은 검사 명령을 main 에서 적힌 그대로 실행하면 exit 0 이다

## Next action

- 닫혔다. PR 로 main 에 합친다.

## Sessions

- session_018VXR6S7hKffVnVTTC28MCC — pm — 2026-12-12 — opened from the index: none

## Progress

- 2026-12-12 session_018VXR6S7hKffVnVTTC28MCC (pm): 아무것도 바꾸지 않은 채 결정을 요청함. 전체 기록에서 `python3 stage/scripts/release_plugin.py stage --check-released` 가 exit 1 이고 0.51.0, 0.49.0, 0.43.5, 0.14.0 절을 가리키며, `--since 0.67.0` 을 붙이면 exit 0, 얕은 체크아웃에서는 exit 2 임을 재현함. 같은 명령이 CLAUDE.md:86/90 과 stage/operations/cloud-execution.md:511 에 있음.
- Follow-up candidate: 저장소 CLAUDE.md 가 모든 플러그인에 실행하라고 적은 `--check-released` 가 pencil_m3_flutter(0.8.0 절)와 evonest 에서도 실패한다 — evidence: 전체 기록에서 `python3 stage/scripts/release_plugin.py pencil_m3_flutter --check-released` 가 실패한다고 PM 세션이 2026-12-12 에 보고함
- 2026-12-12 사용자가 C2 를 고름("추천대로 C2로 답하고"). DE-00000110 에 기록하고 PM 세션에 보냄.
- 2026-12-12 session_018VXR6S7hKffVnVTTC28MCC (pm): 9ddd4905 를 보고함. C2 를 만들었고 첫째 성공 기준(적힌 명령이 exit 0)을 채웠다고 함. 범위 밖으로 `.stage/operations/parallel-sessions.md` 의 "CI 는 `--since 0.67.0` 을 붙인다" 문장을 고침(PO 세션이 이 경로를 scope 에 더함). PM 이 정한 것: 표시 줄은 첫 `## ` 제목 위에서만 읽고, 잘못된 줄이나 두 번째 줄은 exit 2, 출력이 기준 버전과 출처를 밝힌다 — PO 세션은 C2 안의 한 파일(release_plugin.py)에 닫힌 how-detail 로 보았다.
- 2026-12-12 PO 세션이 9ddd4905 를 ca190ef5 로 squash 하고, 전체 기록에서 `python3 stage/scripts/release_plugin.py stage --check-released` 를 다시 실행해 exit 0 과 "Not checked, older than 0.67.0 (set by the check-released-since line in stage/CHANGELOG.md)" 를 보았다. `tests.test_release_plugin tests.test_ci_workflows`: 26 tests OK.
- Follow-up candidates: registered 1, discarded 0 (W-00000462: pencil_m3_flutter, evonest)

### Executor report at close — 2026-12-12

```
What changed: stage/scripts/release_plugin.py: `--check-released` without `--since` reads the version from a `<!-- check-released-since: x.y.z -->` line above the changelog's first `## ` heading and skips older release sections; an explicit `--since` overrides the line; a malformed line or a second line exits 2; a line inside a section is not read; the output starts with "Not checked, older than <version> (set by <--since | the check-released-since line in <plugin>/CHANGELOG.md>)". stage/CHANGELOG.md: the line `<!-- check-released-since: 0.67.0 -->` plus a comment saying why, and this card's entry under `## Unreleased`. .github/workflows/stage.yml: the changelog job runs `release_plugin.py stage --check-released` without `--since`; its comment points to the changelog line. stage/scripts/tests/test_ci_workflows.py: expects that exact command. stage/scripts/tests/test_release_plugin.py: four tests (line read, `--since` overrides, line inside a section ignored, malformed or repeated line exits 2). .stage/operations/parallel-sessions.md: the release-check sentence gives the command without `--since` and says the changelog line sets the start version.
Why: The card's success criterion: the check command the repository CLAUDE.md tells a release branch to run exits 0 when run as written on main.
Decisions made: (1) Decided by the user at the PO session on 2026-12-12 ("추천대로 C2로 답하고"), recorded as DE-00000110, from options the PM session sent: option C2, the start version as a marker line in the plugin's CHANGELOG.md, read when `--since` is absent; CI drops `--since`; CLAUDE.md unchanged. (2) Settled by the PM session: the marker is read only above the first `## ` heading, so it never sits in a section the check compares; a malformed or repeated marker is an error (exit 2), not ignored; the output names the start version and its source, answering DE-00000110's falsifier about someone not knowing the exemption exists. (3) Path outside the card's scope: .stage/operations/parallel-sessions.md, because it said CI runs `--since 0.67.0` and that the command without it always fails, both false after this change. (4) The branch was fast-forwarded to the PO session's ff048b0e to carry DE-00000110. (5) No specialist sub-agent ran: one script change with its tests and the two places that name the command make one piece. No record was created.
Work not done: Nothing was run on Windows or macOS; the Windows CI jobs are the PO session's to read. `--check-released` still fails on pencil_m3_flutter (0.8.0) and evonest; that is the follow-up candidate on the card, not fixed here. `python3 stage/scripts/audit_stage.py --project-root .` reports errors=1, DECISION002: DE-00000110 is not listed in W-00000460's `decision_refs`; that field and that record are the PO session's, so it was left as is. Checks run on Linux (container, after `git fetch --unshallow`): python3 stage/scripts/release_plugin.py stage --check-released (exit 0, prints "Not checked, older than 0.67.0 (set by the check-released-since line in stage/CHANGELOG.md)"); the same with `--since 0.67.0` (exit 0); before the change the first command exited 1 naming 0.51.0, 0.49.0, 0.43.5, 0.14.0; python3 -m unittest discover -s stage/scripts/tests -q (Ran 1078 tests, OK, skipped=2); python3 -m unittest discover -s stage/hooks/tests -q (Ran 506 tests, OK, skipped=2); git diff --check (no output).
```

## Verification

- Checks at close 2026-12-12: 4 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 stage/scripts/release_plugin.py stage --check-released`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-12 by claude_review_companion: approved (1 PASS ran)
- Load at close 2026-12-12: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
- The close review was a same-model review (Claude stand-in `claude_review_companion.py` through `STAGE_CODEX_COMPANION`, because the routed Codex companion is not installed in this cloud session), not a cross-venue one.
