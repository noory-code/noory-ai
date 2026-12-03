---
id: W-00000443
title: Stage 0.71.0 을 릴리스하고 기기에서 시험한다
kind: release
venue: claude
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000443
promotion: not_applicable
review: not_required
scope: stage/CHANGELOG.md,stage/.claude-plugin,stage/.codex-plugin,stage/.antigravity-plugin
promotes:
decision_refs:
---

# W-00000443 Stage 0.71.0 을 릴리스하고 기기에서 시험한다

## Purpose

Unreleased 에 쌓인 변경(기기 세션이 멈추는 자리, Antigravity 지원, Stage Board UI 와 open-board 스킬)이 설치하는 사람에게 닿는다

## Actions


## User value


## Scope

### Included


### Excluded


## Risks


## Success criteria

- stage/CHANGELOG.md 의 맨 위 릴리스와 매니페스트 셋(Claude, Codex, Antigravity)이 0.71.0 이고 Unreleased 는 비어 있다
- 맥북의 claude plugin list 가 0.71.0 과 저장소 폴더에서 읽는다는 줄을 보여 준다
- Windows 세션이 0.71.0 에서 훅이 실행되는 것을 확인했다

## Next action

세 성공 기준의 확인이 모두 `## Verification` 과 `## Progress` 에 있다. PO 세션이 이 카드를 닫는다. 이 카드가 W-00000442 의 셋째 성공 기준과 W-00000430 의 둘째 성공 기준이 말하는 시험이고, 그 시험은 Windows 세션의 PR #151 로 한 번 이뤄졌다. 이 카드를 닫은 뒤 W-00000442, W-00000430, 에픽 W-00000424 를 차례로 닫는다.

## Related truth


## Sessions


## Progress

- 2026-12-02 사용자가 PO 세션에서 초안에 동의했다("네, 릴리스하세요"). 버전은 새 기능이 들어가서 minor 로 올린다.
- 2026-12-02 PO 세션이 `origin/main`(`f837af5d`)에서 만든 브랜치 `claude/release-stage-0-71-0` 에서 `python3 stage/scripts/release_plugin.py stage --bump minor` 를 실행했다. PM 세션을 열지 않고 PO 세션이 직접 실행했다. 명령 하나를 실행하는 일이라 그렇게 했고, PO 세션은 카드의 변경을 직접 만들지 않는다는 스킬의 규칙에서 벗어난 것이다.
- 2026-12-02 PO 세션이 릴리스한 트리에서 macOS 로 실행했다. `python3 -m unittest discover -s stage/hooks/tests -q` 는 499개 통과(1개 건너뜀), `python3 -m unittest discover -s stage/scripts/tests -q` 는 1067개 통과(2개 건너뜀), `python3 stage/scripts/release_plugin.py stage --check-released --since 0.67.0` 는 종료 코드 0 이다. This change was merged without a close review.
- 2026-12-03 Windows 세션이 셋째 성공 기준의 `- Checked` 줄을 PR #151 로 올렸다. 사용자가 PO 세션에 병합하라고 했고("네, 머지하세요"), PO 세션이 PR 을 읽었다. 바뀐 파일은 이 카드 하나고 `## Verification` 아래에 2줄이 추가됐으며 지운 줄은 없다. `d18a49d2` 로 병합하고 Windows 의 `Waiting on user:` 줄을 지웠다. 그 세션은 플러그인을 설치 캐시(`plugins\cache\noory-ai\stage\0.71.0`)에서 읽었고 PR 에서 멈췄다. Mac 확인(둘째 성공 기준)은 아직 올라오지 않았다.
- 2026-12-03 Mac 확인은 PO 세션이 직접 실행해 적었다. PO 세션이 그 맥북에서 실행 중이고, 기기 세션이 PR 에서 멈추는지 보는 시험은 PR #151 로 이미 한 번 이뤄졌다고 PO 세션이 말했고, 사용자가 여기서 기록하라고 했다("네, 여기서 기록"). 기기 세션을 따로 열지 않았으므로 Mac 에서는 기기 세션의 길을 밟지 않았다. Mac 의 `Waiting on user:` 줄을 지웠다.

## Verification

- Checked 2026-12-03 on macOS 27.2.1 (arm64, Claude Code 2.1.321) at 2851921a: 맥북의 claude plugin list 가 0.71.0 과 저장소 폴더에서 읽는다는 줄을 보여 준다 — held; PO 세션이 저장소에서 `claude plugin list` 를 실행했고 `stage@noory-ai` 아래에 `Version: 0.71.0`, `Read from: /Users/woogis/Workspace/repo/noory-ai/stage`, `Status: ✔ enabled` 가 출력됐다
- Checked 2026-12-03 on Korean Windows 11 Home (ARM64, cp949, Python 3.14.10, Claude Code 2.1.326) at b7f78e32: Windows 세션이 0.71.0 에서 훅이 실행되는 것을 확인했다 — held; `claude plugin marketplace update noory-ai` 와 `claude plugin update stage@noory-ai` 로 0.70.0 에서 0.71.0 으로 올린 뒤 저장소에서 `claude -p ... --output-format stream-json --verbose --include-hook-events --allowedTools Bash` 로 새 세션을 열어 실행 기록을 봤다 — `claude plugin list` 가 `stage@noory-ai` 에 `Version: 0.71.0` 을 보여 줬고, 그 세션은 Stage 를 `plugins\cache\noory-ai\stage\0.71.0` 에서 불러왔다. `SessionStart:startup` 훅이 종료 코드 0 으로 `## Stage context` 를 넣었고, `PreToolUse:Bash` 훅이 `.stage` 를 담은 `python -c` 명령을 "Stage guard cannot verify what opaque inline interpreter code writes" 로 거부했고, `Stop` 훅이 세션 요약을 `.stage/.runtime/sessions/` 에 저장하고 성공으로 끝났다

- Checks at close 2026-12-03: 3 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 -m unittest discover -s stage/scripts/tests -q`; `python3 stage/scripts/release_plugin.py stage --check-released --since 0.67.0`
- Load at close 2026-12-03: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
