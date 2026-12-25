---
id: W-00000272
title: Stage·Distill·Avatar로 기준 변경과 세션 인계를 연결한다
kind: planning
venue: claude
milestone:
autonomous: false
acceptance: []
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000272
promotion: not_applicable
review: not_required
scope: .stage/research/llm-work/, stage/, avatar/, /Users/woogis/Workspace/novel-workspace/novel-ai/plugins/distill/
promotes:
decision_refs:
---

# W-00000272 Stage·Distill·Avatar로 기준 변경과 세션 인계를 연결한다

## Purpose

사용자가 밝힌 판단 기준을 다른 AI 세션에서도 적용하고 기준이 바뀐 이유와 실제 선택을 다시 살펴볼 수 있게 합니다

## Stories

| 순서 | 작업 | 결과 |
|---|---|---|
| 1 | [연결 약속](W-00000273/_story.md) | 기록의 소유 위치와 교환 형식, 변경 처리 방법을 정합니다. |
| 2 | [Distill](W-00000274/_story.md) | 출처와 적용 조건을 보존하고 현재 기준을 돌려줍니다. |
| 3 | [Stage](W-00000275/_story.md) | 목적과 현재 기준, 실제 결과를 읽고 이어갑니다. |
| 4 | [Avatar](W-00000276/_story.md) | 선택과 기준의 변화를 돌아보고 수정합니다. |
| 5 | [실제 AI 검증](W-00000277/_story.md) | 두 호스트에서 첫 흐름을 끝까지 확인합니다. |

## User value

이미 밝힌 기준을 매번 다시 설명하는 수고를 줄이고, 기준을 바꾼 뒤에도 AI가 옛 기준을 계속 쓰는 일을 막으려 합니다.

사용자는 “Stage·Distill·Avatar 세 플러그인”을 지정한 뒤 제안한 첫 구현 흐름에 “네 진행해주세요.”라고 답했습니다.
마일스톤 질문에는 “마일스톤 없이 이번 구현을 하나의 작업 묶음으로 등록”이라고 답했습니다.

## Scope

### Included

- Stage와 Distill의 기존 구조를 보완하고 Avatar를 새로 만듭니다.
- 기준 저장, 다른 AI의 작업 인계, 기준 변경 반영, Avatar의 출처·변경 이유 조회를 연결합니다.
- 공개 도구나 파일과 안정적인 ID로 연결하며 다른 플러그인의 내부 모듈을 가져오지 않습니다.
- 첫 버전은 사용자가 밝힌 기준과 허용한 기록을 다룹니다. 자동 수집 범위는 설계에서 명시합니다.

### Excluded

- 관련 없는 기존 변경의 정리, 자동 커밋·푸시, 공개 배포는 이 묶음의 완료 조건에 넣지 않습니다.
- 사람의 취향을 완전히 학습했다거나 메타인지가 개선됐다고 주장하지 않습니다.

| 포함한 결과 | 증명할 성공 기준 |
|---|---|
| 기준을 적용하며 세션을 이어갑니다. | 첫 번째 기준 |
| 기준 변경을 반영합니다. | 두 번째 기준 |
| 선택을 돌아보고 기준을 고칩니다. | 세 번째 기준 |
| 독립 사용과 두 호스트의 연결을 확인합니다. | 네 번째 기준 |

## Risks

| 확인할 부분 | 수 | 영향받는 곳 | 확인했지만 바꾸지 않을 곳 |
|---|---:|---|---|
| 진입 경로와 사용자 | 4곳 | Claude, Codex, Stage 재개, Avatar에서 사람이 기준을 수정하는 경로 | 기존 리뷰의 독립성은 유지합니다. |
| 상태 변화 | 6가지 | 생성, 확인, 임시 예외, 변경, 철회, 세션 재개 | 첫 범위에서 외부 서비스의 실행을 자동 재시도하지 않습니다. |
| 기존 책임 | 3곳 | Stage의 작업·결정 기록, Distill의 저장·검색·규칙 생성, Avatar의 개인 기준 | Distill의 전역 기억 기능을 새 기능처럼 만들지 않습니다. |
| 결과와 실패 기록 | 4곳 | 조회 결과, Stage 인계, Avatar 변경 이력, 실제 CLI 검증 기록 | 관련 없는 기존 작업 기록은 보존합니다. |

두 저장소의 변경·검증·릴리스 규칙이 다릅니다. 외부 저장소 변경을 noory-ai 드라이버의 관측 결과처럼 보고하지 않습니다.
현재 noory-ai에는 기존 미커밋 변경이 있습니다. 독립 실행에 앞서 이 변경과 새 등록만 구별해야 합니다.

## Success criteria

- 기준을 저장한 뒤 다른 AI가 그 기준과 앞선 결과를 읽고 같은 작업을 이어갑니다
- 기준을 바꾸면 다음 판단에서 이전 기준을 현재 기준처럼 적용하지 않습니다
- Avatar에서 선택의 근거와 기준의 변경 이력을 출처까지 확인하고 개인 기준을 고칠 수 있습니다
- 각 플러그인은 독립적으로 사용할 수 있고 Claude와 Codex에서 첫 연결 흐름을 실제 실행해 확인합니다

## Next action

2026-10-07 현재: 세 제품의 구현·테스트·독립 리뷰를 마쳤습니다. 실제 시험에서 인계 기록 오류와 시간 제한 실패를 찾았습니다.
정해진 Avatar 기록 절차를 묶은 별도 시험에서는 새 수신 세션 여섯 개가 모두 정상 종료했고 전체 검사도 통과했습니다.
독립 리뷰도 성공 기준 세 가지를 통과시켰습니다. 검사 누락 두 곳의 보완도 확인했습니다.
사용자 승인 뒤 세 제품을 각 작업 브랜치에 커밋했습니다. 커밋 번호와 소스 대조 결과는 구현·검증 기록에 있습니다.
작업별 회고와 카드 완료 절차가 남았습니다. 푸시·병합·배포는 하지 않았습니다.

아래는 구현을 시작할 때의 경위입니다.

등록 커밋 `43ab3615` 뒤 Claude가 설계했고 Codex가 독립 검토를 마쳤습니다.
다음은 Distill과 Avatar 구현이며, 그 결과를 Stage에 연결한 뒤 실제 Claude·Codex 양방향 시험을 수행합니다.
2026-10-06 사용자가 준비물 커밋과 구현 진행을 승인했습니다.
noory-ai 전용 가지 `codex/criteria-integration`에 설계와 작업 지시 12개 파일을 `59b00ff0`으로 커밋했습니다.
novel-ai 전용 가지 `codex/criteria-distill`에는 실행 준비물 77개 파일을 `32964c6c`로 커밋했습니다.
두 작업 폴더가 깨끗한 것을 확인하고 Distill과 Avatar의 감독 모드 드라이버를 시작했습니다.
구현·테스트·독립 리뷰 결과를 확인한 뒤 Stage를 연결합니다. 제품 변경의 커밋과 푸시는 이번 준비물 승인에 포함하지 않습니다.

두 실행은 2026-10-06 Codex CLI의 사용량 한도 오류로 중단됐습니다. 제품 변경은 worktree에 남아 있습니다.
사용자는 `stage-drive`의 직접 구현 금지 규칙에 예외를 허용하고 “이 세션에서 직접 구현을 이어가세요”라고 답했습니다.
이에 이 Codex 세션이 남은 구현과 로컬 검사를 이어가고 Claude가 독립 리뷰합니다.
실행 주체는 계속 Codex이며 카드의 venue와 scope는 바꾸지 않습니다. SSOT, TDD, Honesty, Completion을 적용합니다.

## Related truth

- 원칙: SSOT, MECE, AHA, TDD, Honesty, Completion.
- 기존 연구는 /Users/woogis/Workspace/repo/noory-ai/.stage/research/llm-work/synthesis.md에서 시작합니다.
- Stage 목적은 stage/docs/PHILOSOPHY.md를 따릅니다.
- Distill 저장소는 /Users/woogis/Workspace/novel-workspace/novel-ai입니다. 해당 저장소 CLAUDE.md와 plugins/distill/CONTRIBUTING.md를 따릅니다.

## Progress

2026-10-05: 사용자 합의에 따라 마일스톤 없이 묶음과 하위 작업 다섯 개를 등록했습니다. 제품 구현은 아직 시작하지 않았습니다.

2026-10-06: 사용자 허용에 따라 감독 세션이 세 제품을 직접 구현하고 Claude 독립 리뷰를 받았습니다. 제품별 테스트는 통과했습니다. 실제 Codex·Claude 양방향 인계와 커밋·배포는 아직 끝나지 않았습니다. 상세 결과는 .stage/research/llm-work/integration/implementation-status.md에 기록합니다.

2026-10-07: 실제 첫 인계 시험 여섯 사례에서 코드 동작과 이전 파일 보존은 확인했습니다.
독립 QA 리뷰가 근거 없는 기준 상태 한 건과 낡은 다음 할 일 두 건을 찾았습니다.
첫 시험을 통과했다고 쓴 판정을 정정하고 별도 후속 시험을 시작했습니다. 원본과 수정 이유는
.stage/research/llm-work/findings/2026-10-07-three-plugin-handoff.md에서 확인합니다.

후속 시험의 코드·기록 여섯 사례는 통과했습니다. 한 사례가 최종 응답 전에 시간 제한으로 끝났으므로 전체 완료로 보고하지 않습니다.

## Verification

### 닫을 때의 확인 — 2026-11-14

사용자가 낡은 카드를 닫으라고 지시했다. 에픽의 성공 기준 넷은 하위 스토리가 각자 검증하고 닫았다: 설계 W-00000273, Distill W-00000274, Stage W-00000275, Avatar W-00000276, Claude·Codex 양방향 시험 W-00000277, 병합과 배포 확인 W-00000278. 이 세션은 그 기준을 다시 실행하지 않았고 각 스토리의 닫기 기록에 기댄다. 닫기 도구가 지금 실행한 것은 Stage 감사뿐이다.

W-00000280 계층은 이 에픽의 기준에 속하지 않는 새 제품 기획이었고, 다시나 저장소로 넘어간 뒤 따로 닫혔다.
2026-12-24에 그 기록(W-00000280, W-00000281, W-00000282, R-00000280, R-00000281)을 지웠다. 커밋 `063a3b4f`에 있다.


등록 후 Stage 감사를 실행했습니다. 오류는 0개였고 기존 보관 기록의 빈 성공 기준에 대한 경고 32개가 나왔습니다.
연구 자료 검사와 `git diff --check`도 통과했습니다. 구현과 실제 CLI 검증은 하위 작업에서 증거를 모읍니다.

### Executed at close — 2026-11-14

```
$ python3 stage/scripts/audit_stage.py --project-root .
[exit 0]
k — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000034/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000035/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000036/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000037/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000038/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000039/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000048/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000055/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000061/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000074/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000080/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000090/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000123/_epic.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000137/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000154/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000159/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000160/_story.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000189/W-00000191.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
WARNING WORK029 [.stage/official/work/archive/items/W-00000189/W-00000192.md]: Success criteria are empty in archived work — do not invent a historical answer; ask the human before registering future work.
Summary: errors=0, warnings=32
```

## Retrospective

하위 작업의 결과와 독립 검토가 끝난 뒤 작성합니다.

## Promotion decision

설계 결정은 소유자가 승인한 뒤 해당 작업에서 승격 여부를 정합니다.
