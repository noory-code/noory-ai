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
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: CLAUDE.md,stage/scripts,stage/CHANGELOG.md,.github/workflows
promotes:
decision_refs:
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

- PM 세션이 고칠 방향을 고를 결정을 기다린다. 결정이 나면 PO 세션이 PM 세션에 답을 보낸다.
- Waiting on user: 릴리스 검사를 어떻게 통과시킬지 — A: 저장소 CLAUDE.md 에 stage 만 `--since 0.67.0` 을 적는다, C1: release_plugin.py 가 플러그인별 기준 버전을 상수로 가진다, C2(PM 추천): 플러그인의 CHANGELOG.md 에 기준 버전 표시 줄을 두고 `--since` 가 없을 때 스크립트가 읽는다 (B: 지난 릴리스 기록을 지우는 안은 PM 이 권하지 않음)

## Sessions

## Progress

- 2026-12-12 session_018VXR6S7hKffVnVTTC28MCC (pm): 아무것도 바꾸지 않은 채 결정을 요청함. 전체 기록에서 `python3 stage/scripts/release_plugin.py stage --check-released` 가 exit 1 이고 0.51.0, 0.49.0, 0.43.5, 0.14.0 절을 가리키며, `--since 0.67.0` 을 붙이면 exit 0, 얕은 체크아웃에서는 exit 2 임을 재현함. 같은 명령이 CLAUDE.md:86/90 과 stage/operations/cloud-execution.md:511 에 있음.
- Follow-up candidate: 저장소 CLAUDE.md 가 모든 플러그인에 실행하라고 적은 `--check-released` 가 pencil_m3_flutter(0.8.0 절)와 evonest 에서도 실패한다 — evidence: 전체 기록에서 `python3 stage/scripts/release_plugin.py pencil_m3_flutter --check-released` 가 실패한다고 PM 세션이 2026-12-12 에 보고함

## Verification
