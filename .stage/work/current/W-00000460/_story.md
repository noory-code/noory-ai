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

## Sessions

## Progress

## Verification
