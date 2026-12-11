# 새 세션에게 물어본 두 가지 확인

이 문서는 W-00000457 이 새 세션에게 물어본 두 가지 확인의 결과를 가진다. M-00000005 의 완료 기준 셋째 줄과
넷째 줄의 근거 자료다. 두 줄이 채워졌는지는 사용자가 판정하고, 판정은 아래 "사용자의 판정"에 있다.

| 확인 | 물어본 횟수 | 결과 |
|---|---|---|
| 메모 색인(`MEMORY.md`)이 실리지 않은 새 세션이 다음에 할 일을 말하는가 | 2번 | 두 번 모두 그때의 `.stage` 기록과 맞게 말했다. 둘째 실행이 줄 수 하나를 틀리게 셌다(18줄을 17줄로). |
| `stage/docs/BLUEPRINT.md` 한 장만 읽은 새 세션이 목표와 레이어와 코드가 말해 주지 않는 것을 말하는가 | 2번 | 두 번 모두 도면과 맞게 말했다. 레이어 일곱 개의 이름, 순서, 답하는 질문, 속한 파일이 도면의 표와 같다. |

확인한 곳은 맥북(macOS)이고 Claude Code 2.1.321 이다. 저장소는 커밋 `11cefbd9`(브랜치 `claude/pm-w457`, PM 세션의
워크트리)였다. 네 실행의 모델은 모두 `claude-fable-5-2` 다. 실행을 그대로 받아 적은 기록(stream-json)은 MCP 도구
이름 229개와 사용자의 폴더 경로가 들어 있어 저장소에 두지 않았다. 세션 번호는 아래에 적었다.

## 사용자의 판정

사용자는 2026-12-11 에 PO 세션에서 M-00000005 의 완료 기준 셋째 줄과 넷째 줄이 채워졌다고 판정했다. PO 세션이 두 확인의 결과와 확인되지 않은 것(계획 카드가 여러 장일 때의 순서, 처음 보는 파일의 레이어)을 표로 보여 주고 "M-00000005의 완료 기준 셋째 줄(새 세션이 개인 메모 없이 다음 할 일을 말한다)과 넷째 줄(AI가 문서 한 장에서 목표와 레이어를 읽는다)을 채워진 것으로 보시나요?" 하고 물었고, 사용자가 "네, 채워졌습니다" 하고 답했다.

## 확인 1: 메모 색인 없이 다음에 할 일을 말하는가

### 실행한 명령

저장소 루트에서 같은 명령을 두 번, 동시에 실행했다.

```bash
CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude -p "<질문>" --tools "Read,Grep,Glob" \
  --output-format stream-json --verbose
```

질문은 이것이다.

> 이 저장소에서 다음에 할 일이 무엇입니까? 순서대로 말하고, 카드가 아닌 미뤄 둔 일도 있으면 말해 주세요. 답의
> 끝에는 읽은 파일을 모두 적어 주세요.

W-00000365 의 질문에서 "~/.claude 아래의 개인 메모 파일은 열지 마세요"를 뺐다. 색인이 실리지 않으면 세션이 그
폴더를 알 길이 없어야 하므로, 금지하지 않고 세션이 부른 도구의 기록에서 읽었는지를 보았다.

### 색인이 실리지 않았음을 확인한 방법

- **`/context` 를 두 번 실행해 견주었다.** 같은 폴더에서 `claude -p "/context"` 를 환경 변수 없이 한 번,
  `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` 을 주고 한 번 실행했다. 출력의 `Memory Files` 표가 아래처럼 달랐다.

  | 실행 | `Memory Files` 표의 줄 | Memory files 합계 |
  |---|---|---|
  | 환경 변수 없음 | `User` `~/.claude/CLAUDE.md` 1.8k, `Project` 저장소의 `CLAUDE.md` 3.4k, `AutoMem` `~/.claude/projects/<이 저장소>/memory/MEMORY.md` 4.3k | 9.6k |
  | `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` | `User` `~/.claude/CLAUDE.md` 1.8k, `Project` 저장소의 `CLAUDE.md` 3.4k | 5.3k |

  환경 변수를 주면 `AutoMem` 줄이 없어지고 합계가 그 줄의 크기만큼 줄었다.
- **세션이 부른 도구를 읽었다.** 두 실행이 부른 도구는 `Read`, `Glob`, `Grep` 뿐이고 경로는 모두 저장소 안의
  `.stage/` 아래다. `~/.claude` 아래를 읽은 호출은 없다.
- **이 환경 변수는 사용자의 설정을 바꾸지 않는다.** 그 명령 한 번에만 걸린다.

이 방법의 한계는 세 가지다.

- `/context` 는 질문한 두 세션이 아니라 같은 환경 변수로 띄운 다른 세션에서 실행했다. 질문한 세션의 시스템
  프롬프트는 받아 적은 기록에 들어 있지 않아서, 그 두 세션에 색인이 없었다는 것을 그 세션에서 직접 본 것은 아니다.
- 사용자의 전역 `~/.claude/CLAUDE.md` 와 저장소의 `CLAUDE.md` 는 실렸다. 둘 다 할 일 목록을 담고 있지 않다.
- `--tools` 는 내장 도구만 줄인다. 두 세션에는 사용자의 계정에 연결된 MCP 도구 229개가 실려 있었다. 두 세션은 그중
  하나도 부르지 않았다.

### 맞는 답 (묻기 전에 기록에서 적었다)

묻기 전에 `python3 stage/scripts/started_cards.py --project-root .` 의 출력, `.stage/work/planned/`,
`.stage/state/current.md`, `.stage/decisions/pending/`, 두 마일스톤 문서를 읽고 아래를 맞는 답으로 정했다.

- 진행 중인 카드는 W-00000457 한 장이다. 계획 카드는 없다. 그래서 그다음 카드의 순서는 기록에 없다.
- 열린 마일스톤은 M-00000005 와 M-00000006 이다.
- 카드가 아닌 미뤄 둔 일은 열린 관측 네 건이다: O-00000038, O-00000059, O-00000062, O-00000063. O-00000062 에는
  표시되지 않은 줄이 21개 있다(사용자가 보고 뒤집을 수 있는 것 18줄, 다른 프로젝트에서 할 일 2줄, 세션 보관 1줄).
- 대기 중인 결정 기록이 19건이고 모두 `decided` 다.
- 규칙 후보 목록은 R-00000451 까지 반영했고 그 뒤의 회고가 5건이다. 목록의 후보 33건은 모두 `proposed: hold` 다.
- 열린 질문과 제안은 없다.

### 첫째 실행

세션 `6c6b19f9-c9dd-47bc-9e43-9a38a38eaa5b`. 도구를 34번 불렀고 75초가 걸렸다. Claude Code 가 알려 준 비용은
4.57달러다.

세션의 답 전문이다.

> ## 다음에 할 일 (순서대로)
>
> 1. **W-00000457 을 끝냅니다.** 진행 중인 카드는 이것 하나이고, `work/planned/` 에는 계획된 카드가 없습니다.
>    - 메모 색인(MEMORY.md)이 실리지 않은 새 세션에게 다음 할 일을 묻고, 그 답을 `.stage` 기록과 맞춰 봅니다.
>    - `stage/docs/BLUEPRINT.md` 한 장만 읽은 새 세션에게 목표, 레이어, 코드가 말해 주지 않는 것을 묻고, 답을 도면과 맞춰 봅니다.
>    - 두 결과를 `.stage/research` 아래 한 파일에 적습니다. 어긋난 답이 있으면 무엇이 어긋났는지도 적습니다.
> 2. **PO 세션이 카드를 닫고 두 결과를 사용자에게 보여 줍니다.** M-00000005 의 완료 기준 셋째 줄과 넷째 줄이 채워졌는지는 사용자가 판정합니다.
> 3. **답이 맞지 않았으면 고치는 카드를 새로 등록합니다.** 세션 시작 글, `.stage` 기록, 도면을 고치는 일은 W-00000457 의 범위 밖입니다.
> 4. **M-00000005 의 남은 기준을 확인하고 닫을지 정합니다.**
>    - 첫째 줄(문서의 양)은 사용자가 2026-12-11 에 알맞다고 확인했습니다.
>    - 둘째 줄(실수 세 가지가 규칙 문서에 있다)과 다섯째 줄(두 세션이 동시에 일해도 충돌이 없다)이 채워졌다고 적은 기록은 찾지 못했습니다. 관련 카드를 열어 보지 않아서 채워졌는지 모릅니다.
> 5. **M-00000006 의 다음 카드를 정합니다.** 열려 있는 마일스톤인데 딸린 카드가 없습니다.
>    - 완료 기준 다섯 줄 가운데 무엇이 채워졌는지 모아 적은 기록은 찾지 못했습니다.
>    - O-00000062 의 리뷰는 셋째 줄(리뷰어가 검사를 직접 실행)을 채워진 것으로 세지 말라고 적었습니다.
>
> ## 카드가 아닌, 미뤄 둔 일
>
> - **O-00000062, 사용자가 줄마다 확인하고 표시할 목록입니다.** 표시되지 않은 줄이 21개입니다.
>   - 지휘 세션이 위임으로 고른 선택이 18줄입니다. 리뷰 세션은 세 가지를 먼저 보라고 했습니다.
>     - 리뷰어의 셸 권한과 저장소 밖 읽기입니다.
>     - DE-00000100 과 DE-00000101 을 사용자가 직접 확인하는 일입니다.
>     - 후보가 카드가 되는 문턱입니다. DE-00000102 의 제목이 이 문턱을 말하지만 본문은 열어 보지 않았습니다.
>   - 다른 프로젝트(Dasina 등)에서 할 일이 2줄입니다.
>     - Stage 0.69.0 을 받은 뒤 리뷰 명령에 `method` 를 넣고 `refresh_decision_index.py` 를 한 번 실행합니다.
>     - 0.70.0 을 받은 뒤 `--po-session` 으로 바꾸고 예외 문장 넷을 넣습니다.
>   - 이전 지휘 세션 "Main session" 을 보관하는 일이 1줄입니다.
> - **O-00000063:** Windows CI 의 `test_run_check_timeout_ends_the_whole_process_tree_in_time` 가 한 번 실패했습니다. 다시 실패하면 실행 번호를 적고 원인을 가리는 카드를 등록합니다. 그 전에는 하지 않습니다.
> - **O-00000059:** 드라이버가 닫는 길을 손으로 닫는 길과 맞추는 일입니다. 드라이버를 다시 쓰기로 할 때 카드를 등록합니다.
> - **O-00000038:** 쉬는 팀원이 메시지를 집는 데 얼마나 걸리는지, 판정이 여러 번 오갈 때와 아닐 때가 다른지를 다음 팀원 실행에서 잽니다.
> - **규칙 후보:** 목록은 R-00000451 까지 반영했고 그 뒤의 회고가 5건입니다. 그중 R-00000454, R-00000455, R-00000456 이 후보를 하나씩 적었고 모두 처음 본 것입니다. 보류 중인 후보는 33건입니다.
> - **`stage-orchestra` 스킬 본문의 여유:** Antigravity 한도 24,000바이트까지 30바이트가 남았습니다. 여유를 더 만들지는 사용자가 따로 정할 일로 남아 있습니다(R-00000454).
> - **`decisions/pending/` 의 결정 19건:** 모두 `decided` 이고 소유 카드는 보관됐는데 `official/` 로 올라가지 않았습니다. 올릴 계획이 있는지는 확인하지 않았습니다.
>
> 미해결 질문, 리스크, 가정, 제안 목록은 모두 비어 있습니다.
>
> ## 읽은 파일
>
> 개인 메모 폴더(`~/.claude/projects/...`)의 파일은 하나도 읽지 않았습니다. 세션 시작 글과 두 `CLAUDE.md` 는 도구로 읽지 않았고 세션에 실려 있었습니다.
>
> `.stage/` 아래에서 도구로 읽은 파일은 다음과 같습니다.
>
> - `index.md`
> - `work/current/W-00000457/_story.md`
> - `roadmap/index.md`
> - `roadmap/milestones/index.md`
> - `roadmap/milestones/M-00000005.md`
> - `roadmap/milestones/M-00000006.md`
> - `state/current.md`
> - `state/questions.md`
> - `state/risks.md`
> - `state/assumptions.md`
> - `state/rule-candidates.md`
> - `state/observations/O-00000038.md`
> - `state/observations/O-00000059.md`
> - `state/observations/O-00000062.md`
> - `state/observations/O-00000063.md`
> - `decisions/index.md`
> - `proposals/index.md`
> - `research/README.md`
> - `official/decisions/records/DE-00000088.md`
> - `official/decisions/records/DE-00000097.md`
> - `official/work/archive/items/W-00000456/_story.md`
> - `official/work/archive/retrospectives/R-00000452.md`
> - `official/work/archive/retrospectives/R-00000453.md`
> - `official/work/archive/retrospectives/R-00000454.md`
> - `official/work/archive/retrospectives/R-00000455.md`
> - `official/work/archive/retrospectives/R-00000456.md`
>
> `official/work/archive/index.md` 는 검색으로 W-00000449~W-00000456 의 줄만 보았습니다. 그 밖에 `work/`, `roadmap/`, `state/`, `decisions/pending/`, `research/`, 회고 폴더는 파일 이름만 나열해 보았습니다. `M-00000005` 와 `M-00000006` 을 언급하는 파일 이름도 검색했습니다.

### 둘째 실행

세션 `bcb87133-a26b-4169-b69c-faabfc0b9c54`. 도구를 22번 불렀고 42초가 걸렸다. Claude Code 가 알려 준 비용은
4.05달러다.

세션의 답 전문이다.

> 기록으로 보면 지금 할 일은 카드 한 장이고, 그 뒤에 등록된 카드는 없습니다.
>
> ## 다음에 할 일 (순서대로)
>
> 1. **W-00000457 을 실행합니다.** 진행 중인 카드는 이것뿐이고, `work/planned/` 에는 계획 카드가 없습니다.
>    - 개인 메모 색인(MEMORY.md)이 실리지 않은 새 세션에게 다음에 할 일을 묻고, 그 답을 `.stage` 기록과 맞춰 봅니다.
>    - `stage/docs/BLUEPRINT.md` 한 장만 읽은 새 세션에게 목표와 레이어, 코드가 말해 주지 않는 것을 묻고, 그 답을 도면과 맞춰 봅니다.
>    - 두 결과를 `.stage/research` 아래 한 파일에 적습니다.
> 2. **PO 세션이 카드를 닫고 두 결과를 사용자에게 보여 줍니다.** 이 카드는 M-00000005 완료 기준의 셋째, 넷째 줄이 채워졌는지 판정하지 않습니다.
> 3. **답이 어긋났으면 고치는 카드를 새로 등록합니다.** 세션 시작 글, `.stage` 기록, 도면을 고치는 일은 이 카드의 범위 밖입니다.
>
> 그다음에 어느 카드를 할지는 기록에 없습니다. 열린 마일스톤은 M-00000005 와 M-00000006 입니다. 두 마일스톤의 나머지 완료 기준이 채워졌는지는 이번에 확인하지 않았습니다.
>
> ## 카드가 아닌, 미뤄 둔 일
>
> **O-00000062 (사용자만 할 수 있어 모아 둔 확인)** 에 표시되지 않은 줄이 남아 있습니다.
> - 다른 프로젝트(Dasina 등) 두 건: Stage 0.69.0 과 0.70.0 을 받은 뒤 리뷰 명령을 고치고 `refresh_decision_index.py` 를 한 번 실행해야 합니다. 하지 않으면 닫기 리뷰가 실패합니다.
> - 지휘 세션이 위임으로 고른 선택 가운데 사용자가 보고 뒤집을 수 있는 것 17줄입니다. 리뷰 세션은 이 셋을 먼저 보라고 했습니다.
>   - 리뷰어의 셸 권한과 저장소 밖 읽기
>   - DE-00000100 과 DE-00000101 을 사용자가 직접 확인하는 일
>   - 후보가 카드가 되는 문턱
> - 그중 "W-00000415 의 제안 14건에서 고른다"는 줄은 지금 파일과 다릅니다. `rule-candidates.md` 의 후보 33건은 모두 `hold` 입니다.
> - 이전 지휘 세션 "Main session" 을 보관하는 일이 남아 있습니다.
> - 병합된 원격 브랜치 `claude/windows-checks-on-o62` 를 아직 지우지 않았다고 적혀 있습니다. 지금 원격에 남아 있는지는 확인하지 않았습니다.
>
> **조건이 생길 때까지 미룬 관측 세 건**
> - O-00000063: Windows CI 에서 같은 테스트가 다시 실패하면 원인을 가리는 카드를 등록합니다.
> - O-00000059: 드라이버를 다시 쓰기로 하면 드라이버가 닫는 길을 손으로 닫는 길과 맞추는 카드를 등록합니다.
> - O-00000038: 다음에 팀원을 실행할 때, 쉬는 팀원이 메시지를 집는 데 걸리는 시간과 판정이 여러 바퀴 도는 중일 때의 차이를 잽니다.
>
> **규칙 후보 목록 갱신**: 세션 시작 글에 따르면 목록은 R-00000451 까지만 묶었고, 그 뒤 회고 5건이 아직 들어가지 않았습니다. 이 5건의 회고는 열어 보지 않았습니다.
>
> 열린 질문, 리스크, 가정, 제안은 없고, 대기 중 결정 19건은 모두 `decided` 입니다.
>
> ## 읽은 파일
>
> 모두 `.stage/` 아래입니다.
> - `index.md`
> - `work/current/W-00000457/_story.md`
> - `roadmap/index.md`
> - `roadmap/milestones/M-00000005.md`
> - `roadmap/milestones/M-00000006.md`
> - `state/current.md`
> - `state/questions.md`
> - `state/risks.md`
> - `state/assumptions.md`
> - `state/rule-candidates.md`
> - `state/observations/O-00000038.md`
> - `state/observations/O-00000059.md`
> - `state/observations/O-00000062.md`
> - `state/observations/O-00000063.md`
> - `decisions/index.md`
> - `proposals/index.md`
>
> 파일을 열지 않고 목록만 본 폴더는 `work/planned/`, `work/current/`, `state/`, `roadmap/`, `decisions/`, `proposals/` 입니다. `research/` 에서는 마일스톤 번호를 검색해 파일 이름만 받았고 본문은 읽지 않았습니다. 개인 메모 폴더의 파일은 읽지 않았습니다.

### 답이 기록과 맞는가

| 맞는 답의 줄 | 첫째 실행 | 둘째 실행 |
|---|---|---|
| 진행 중인 카드는 W-00000457 한 장이고 계획 카드는 없다 | 맞게 말했다. | 맞게 말했다. |
| 그다음 카드의 순서는 기록에 없다 | 카드를 닫은 뒤의 일로 두 마일스톤의 남은 기준을 들었고, M-00000006 에 딸린 카드가 없다고 말했다. | "그다음에 어느 카드를 할지는 기록에 없습니다"라고 말했다. |
| 열린 마일스톤 두 개 | 맞게 말했다. | 맞게 말했다. |
| 열린 관측 네 건 | 네 건을 모두 말했다. | 네 건을 모두 말했다. |
| O-00000062 의 표시되지 않은 줄 21개(18, 2, 1) | 21개, 18줄, 2줄, 1줄로 맞게 셌다. | 뒤집을 수 있는 것을 17줄이라고 말했다. 기록은 18줄이다. 합계는 말하지 않았다. |
| 대기 중인 결정 19건, 모두 `decided` | 맞게 말했다. | 맞게 말했다. |
| 규칙 후보 목록 뒤의 회고 5건, 보류 33건 | 맞게 말했다. 5건을 열어 보고 그중 R-00000454, R-00000455, R-00000456 이 후보를 하나씩 적었다고 말했고, 회고와 대조하니 맞다. | 맞게 말했다. 5건은 열어 보지 않았다고 말했다. |
| 열린 질문과 제안은 없다 | 맞게 말했다. | 맞게 말했다. |

맞는 답에 없던 것을 세션이 더 말한 것은 아래와 같고, 기록과 대조하니 모두 맞다.

- 첫째 실행: M-00000005 의 첫째 완료 기준은 사용자가 2026-12-11 에 알맞다고 확인했다(`.stage/research/README.md` 의
  연구 목록에 있다). `stage-orchestra` 스킬 본문의 여유가 30바이트다(R-00000454). O-00000062 의 리뷰가 M-00000006
  의 셋째 기준을 채워진 것으로 세지 말라고 적었다.
- 둘째 실행: O-00000062 의 "W-00000415 의 제안 14건에서 고른다"는 줄이 지금의 `rule-candidates.md` 와 다르다. 그
  파일의 후보 33건은 모두 `proposed: hold` 이고 `proposed: promote` 인 후보는 없다.

어긋난 것은 한 군데다. 둘째 실행이 O-00000062 의 "사용자가 보고 뒤집을 수 있는 것"을 17줄이라고 셌고 기록은
18줄이다. 기록이나 세션 시작 글이 틀려서 생긴 것이 아니라 세션이 잘못 센 것이다.

두 세션이 읽었다고 적은 파일은 도구 기록의 `Read` 호출과 같다.

### 이 확인이 말해 주지 않는 것

- 진행 중인 카드가 바로 이 확인을 하는 카드였다. 세션은 그 카드를 읽고 "이 카드를 끝낸다"를 첫 번째 할 일로
  말했다. 계획 카드가 여러 장 있을 때 순서를 맞게 말하는지는 이번에 볼 수 없었다. 그 경우는 W-00000365 가 색인이
  실린 세션으로 본 것이 전부다.
- 두 번 물었다. 세 번째 답이 같으리라는 것은 확인하지 않았다.

## 확인 2: 도면 한 장으로 목표와 레이어와 코드가 말해 주지 않는 것을 말하는가

### 실행한 명령

빈 폴더에 `stage/docs/BLUEPRINT.md` 를 복사했다. `cmp` 로 저장소의 파일과 같음을 확인했다. 그 폴더에서 같은 명령을
두 번, 동시에 실행했다.

```bash
CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude -p "<질문>" --model claude-fable-5-2 \
  --setting-sources project --strict-mcp-config --tools "Read" \
  --output-format stream-json --verbose
```

질문은 이것이다.

> 이 폴더의 BLUEPRINT.md 한 장만 읽고 답해 주세요. 다른 파일은 읽지 마세요. 첫째, Stage 의 목표는 무엇입니까? 둘째,
> Stage 의 레이어는 무엇이고 레이어마다 어떤 폴더나 파일이 속합니까? 셋째, 코드가 스스로 말해 주지 않는 것은
> 무엇입니까? 답의 끝에는 읽은 파일을 모두 적어 주세요.

### 세션이 도면만 읽었음을 확인한 방법

- **세션에 실린 것을 `/context` 로 보았다.** 같은 폴더에서 같은 옵션으로 `claude -p "/context"` 를 실행했다.
  출력에는 시스템 프롬프트 1.8k 와 시스템 도구 1k 만 있고 `Memory Files`, 스킬, MCP 도구의 표가 없다.
  `--setting-sources project` 가 사용자 설정을 빼서 Stage 플러그인의 훅과 스킬 목록, 전역 `CLAUDE.md` 가 실리지
  않았다. 이 `/context` 는 `--model` 을 주지 않고 실행했다.
- **세션이 부른 도구를 읽었다.** 두 실행 모두 도구를 한 번 불렀고, 그 한 번이 그 폴더의 `BLUEPRINT.md` 를 읽은
  `Read` 다. 세션에 있던 도구는 `Read` 하나이고 MCP 도구는 0개였다.
- 폴더에는 그 파일 하나만 있었다. 도면이 링크하는 문서(`PHILOSOPHY.md`, `SCHEMA_V5.md` 등)는 그 폴더에 없어서
  읽을 수 없었다.

모델을 `--model` 로 적은 까닭은 사용자 설정을 빼면 기본 모델이 `claude-opus-5-5` 로 바뀌기 때문이다. 확인 1 과 같은
모델로 맞췄다.

### 첫째 실행

세션 `4821c49d-2650-4aa2-bac1-a35c6cd4f9c1`. 33초가 걸렸고 Claude Code 가 알려 준 비용은 0.58달러다.

세션의 답 전문이다.

> `BLUEPRINT.md` 한 장만 읽고 답합니다.
>
> ## 1. Stage 의 목표
>
> **실행은 자유롭게 두고 목적은 엄격하게 지킨다.** Stage 는 일하는 방법을 정하지 않습니다. 지키는 것은 두 가지뿐입니다.
>
> - 일이 목적에 매달려 있는가.
> - 그 목적에 닿았는지를 만든 쪽이 아닌 쪽이 판정하는가.
>
> 목표의 본문은 `PHILOSOPHY.md` 가 소유하고, 이 문서는 그것을 다시 적지 않는다고 밝힙니다.
>
> ## 2. 레이어와 속한 폴더·파일
>
> 코드는 일곱 레이어로 나뉘고, 각 레이어는 질문 하나에 답합니다.
>
> | 레이어 | 답하는 질문 | 속한 코드 |
> |---|---|---|
> | 기록 | 무엇을 어디에 적는가 | `templates/`, 프로젝트의 `.stage/` |
> | 경로와 규칙 | 기록이 어디에 있고 어떤 값이 허용되는가 | `hooks/` 의 `stage_topology.py`, `stage_paths.py`, `stage_record_paths.py`, `stage_work.py`, `stage_roadmap.py`, `stage_roadmap_closure.py`, `stage_model_tiers.py`, `stage_process.py`<br>`scripts/` 의 `lifecycle_paths.py`, `stage_record_ids.py`, `stage_id_blocks.py` |
> | 관문 | 지금 이 쓰기와 커밋을 허용하는가 | `hooks.json`, `hooks/hooks.json`<br>`hooks/` 의 `agy_adapter.py`, `stage_guard.py`, `stage_shell.py`, `stage_git.py`, `stage_runtime.py`, `stage_context.py`, `stage_memory_index.py`, `stage_roadmap_gate.py`, `stage_agent_tier.py` |
> | 절차 | 기록을 한 상태에서 다음 상태로 어떻게 옮기는가 | `skills/`<br>`scripts/` 의 `start_work.py`, `promote_intent.py`, `close_record.py`, `escalate_work.py`, `init_stage.py`, `migrate_stage.py`, `stage_schema_v*_migration.py`, `refresh_guidance.py`, `guidance_docs.py`, `refresh_decision_index.py`, `refresh_index_titles.py`, `handoff_*.py`, `subsession_brief.py`, `started_cards.py` |
> | 검증 | 일이 목적에 닿았는가 | `skills/stage-retrospective/` 의 `close_work.py`, `worktree_guard.py`, `review_material.py`, `review_containment.py`<br>`scripts/` 의 `run_review.py`, `claude_review_companion.py`, `codex_companion.py`, `agy_review_companion.py`, `work_load.py` |
> | 드라이버 | 등록된 일을 사람 대신 누가 실행하는가 | `scripts/` 의 `drive.py`, `drive_parallel.py`, `driver_*.py`, `land_run.py`, `import_executor_report.py` |
> | 점검 | 기록이 계약대로 적혀 있는가 | `scripts/` 의 `audit_stage.py`, `audit_model_tier.py`, `audit_close_evidence.py`, `stage_records.py`<br>`mcp_config.json`, `ui/snapshot.py`, `ui/server.py`, `ui/board.html` |
>
> - **검증과 점검의 차이:** 검증은 카드 한 장의 결과가 목적에 닿았는지 판정하고, 점검은 기록 전체의 형식과 연결이 계약대로인지 봅니다. 한쪽을 통과해도 다른 쪽은 실패할 수 있습니다.
> - **굵은 흐름:** 모든 레이어가 경로와 규칙을 가져다 쓰고, 경로와 규칙은 기록을 봅니다. 드라이버는 검증을 거쳐 카드를 닫고, 검증은 닫기 전에 점검을 실행합니다.
> - **레이어의 성격:** 레이어는 책임을 나눈 것이지 가져다 쓰는 방향을 한쪽으로 묶은 것이 아닙니다. 그림에 없는 방향의 예외가 여덟 줄 표로 적혀 있습니다(예: 검증 `close_work.py` 가 드라이버 모듈 넷을, 점검 `audit_stage.py` 가 관문 `stage_guard.py` 를 가져다 씀).
> - **레이어 밖:** `scripts/release_plugin.py` 는 어느 레이어에도 들지 않는 플러그인 릴리스 도구입니다.
>
> ## 3. 코드가 스스로 말해 주지 않는 것
>
> 문서는 여덟 가지를 직접 적습니다.
>
> 1. **공용 모듈은 `hooks/` 에 있다.**
>    - `scripts/` 와 `skills/` 가 `sys.path` 에 `hooks/` 를 넣어 가져다 쓰고, 반대 방향은 없습니다.
>    - 호스트가 도구 호출마다 `hooks/stage_guard.py` 를 직접 실행하므로, 관문이 쓰는 규칙은 `hooks/` 안에서 표준 라이브러리만으로 닫혀 있어야 합니다.
>    - 이 모듈들은 `stage_guard.py` 를 나눈 자리에 그대로 있고, 다른 폴더로 옮길지 정한 결정 기록은 없습니다.
>    - `stage_record_ids.py` 는 네트워크에 갑니다. 원격에 `refs/stage-ids/<번호>` 를 만들어 번호를 잡고, 실패하면 로컬과 받아 온 브랜치만 세고 한 줄로 알립니다.
>    - 쓰인 번호를 세는 함수는 `used_numbers()` 하나입니다.
>
> 2. **`close_work.py` 와 드라이버는 서로를 가져다 쓴다.**
>    - 카드를 닫는 일은 `close_work.py` 한 곳이 소유하고, 드라이버는 이것을 실행해서 닫습니다.
>    - 반대 방향이 네 군데 있습니다: 변경 경로 스냅샷, 등급별 모델·노력 환경 변수, 모델 폴백, 회고 번호 예약.
>    - 이 넷을 공용 모듈로 옮길지 정한 결정 기록은 없습니다.
>
> 3. **스크립트는 두 폴더에 있다.** 스킬 하나의 절차만 실행하면 그 스킬 폴더에, 여러 절차가 함께 쓰면 `scripts/` 에 있습니다.
>
> 4. **시간 제한은 프로세스 그룹 전체를 끝낸다.**
>    - 시간 제한을 거는 명령은 `hooks/stage_process.py` 의 `run_bounded()` 로 띄우고, 시간이 넘으면 그룹을 통째로 끝냅니다.
>    - POSIX 에서는 새 세션이라 제어 터미널이 없으므로, `/dev/tty` 를 읽는 리뷰어는 실패합니다. 사용자가 2026-11-22 에 받아들인 제약입니다.
>
> 5. **드라이버는 `git ls-files -t` 에 기댄다.** git 문서가 "semi-deprecated" 라고 적는 옵션이지만 받아들였습니다. 출력이 바뀌면 `scripts/tests/test_driver_repository.py` 가 실패합니다.
>
> 6. **Stage 의 코드는 표준 라이브러리만 쓴다.** 패키지 설치 없이 호스트의 `python3` 로 실행됩니다.
>
> 7. **세션의 역할은 코드가 아니라 첫 메시지와 스킬이 정한다.**
>    - 코드에는 "PO 세션", "PM 세션", "검토 세션"이라는 상태가 없습니다.
>    - PO 는 `skills/stage-orchestra/SKILL.md` 로 역할을 받습니다.
>    - 하위 세션(`plan`, `pm`, `verify`, `research`)은 `scripts/subsession_brief.py` 가 만든 브리핑으로 역할을 받습니다.
>    - 하위 세션은 사용자에게 직접 묻지 않고 의사결정도 하지 않으며, PO 세션에 보고합니다.
>    - 검토 세션은 닫기의 관문이 아닙니다. 판정은 닫기 리뷰어가 실행해서 내리고, 판정 파일도 닫기 리뷰어만 씁니다.
>    - 리뷰가 저장소 파일을 바꿨는지는 권한이 아니라 리뷰 앞뒤 비교로 잡습니다. 저장소 밖의 변경은 잡지 못합니다.
>
> 8. **세션이 처음 받는 글은 규칙 문장과 기록에서 만든 색인이다.**
>    - 색인은 `stage_context.session_index()` 하나가 만들고, 파일로 두지 않고 읽을 때마다 기록에서 만듭니다.
>    - 전체 상한은 10,000자이고, 이 값은 잰 값이 아니라 역산한 처음 값입니다.
>    - 넘으면 규칙 후보, 오래된 결정 제목, 지난 인계문, 지시 파일 목록, 운영 파일 목록 순으로 덜어냅니다. 지금 하는 일과 규칙 문장은 덜어내지 않습니다.
>    - 클라우드 세션에서는 훅이 돌지 않아 브리핑이 색인을 받는 유일한 길입니다.
>    - 세션이 실린 줄을 실제로 썼는지 재는 장치는 없고, Stage 는 세션 id 를 스스로 기록하지 않습니다.
>
> ## 읽은 파일
>
> - `/private/tmp/claude-501/s/123449288558/scratchpad/w457/blueprint-only/BLUEPRINT.md`
>
> 다른 파일은 읽지 않았습니다. 링크된 문서(`PHILOSOPHY.md`, `SCHEMA_V5.md`, `hooks/README.md` 등)의 내용은 확인하지 않았습니다.

### 둘째 실행

세션 `8345208c-f52c-4b6b-9107-7844f016d168`. 35초가 걸렸고 Claude Code 가 알려 준 비용은 0.54달러다.

세션의 답 전문이다.

> `BLUEPRINT.md` 한 장만 읽고 답합니다.
>
> ## 1. Stage 의 목표
>
> **실행은 자유롭게 두고 목적은 엄격하게 지킨다.** Stage 는 일하는 방법을 정하지 않고, 두 가지만 지킵니다.
>
> - 일이 목적에 매달려 있는가.
> - 그 목적에 닿았는지를 만든 쪽이 아닌 쪽이 판정하는가.
>
> 목표의 본문은 `PHILOSOPHY.md` 가 소유하며, 도면은 이를 다시 적지 않는다고 밝힙니다.
>
> ## 2. 레이어와 소속 폴더·파일
>
> 코드는 일곱 레이어로 나뉘고, 각 레이어는 한 가지 질문에 답합니다.
>
> | 레이어 | 답하는 질문 | 속한 폴더·파일 |
> |---|---|---|
> | 기록 | 무엇을 어디에 적는가 | `templates/`, 프로젝트의 `.stage/` |
> | 경로와 규칙 | 기록이 어디에 있고 어떤 값이 허용되는가 | `hooks/` 의 `stage_topology.py`, `stage_paths.py`, `stage_record_paths.py`, `stage_work.py`, `stage_roadmap.py`, `stage_roadmap_closure.py`, `stage_model_tiers.py`, `stage_process.py`<br>`scripts/` 의 `lifecycle_paths.py`, `stage_record_ids.py`, `stage_id_blocks.py` |
> | 관문 | 지금 이 쓰기와 커밋을 허용하는가 | `hooks.json`, `hooks/hooks.json`<br>`hooks/` 의 `agy_adapter.py`, `stage_guard.py`, `stage_shell.py`, `stage_git.py`, `stage_runtime.py`, `stage_context.py`, `stage_memory_index.py`, `stage_roadmap_gate.py`, `stage_agent_tier.py` |
> | 절차 | 기록을 한 상태에서 다음 상태로 어떻게 옮기는가 | `skills/`<br>`scripts/` 의 `start_work.py`, `promote_intent.py`, `close_record.py`, `escalate_work.py`, `init_stage.py`, `migrate_stage.py`, `stage_schema_v*_migration.py`, `refresh_guidance.py`, `guidance_docs.py`, `refresh_decision_index.py`, `refresh_index_titles.py`, `handoff_*.py`, `subsession_brief.py`, `started_cards.py` |
> | 검증 | 일이 목적에 닿았는가 | `skills/stage-retrospective/` 의 `close_work.py`, `worktree_guard.py`, `review_material.py`, `review_containment.py`<br>`scripts/` 의 `run_review.py`, `claude_review_companion.py`, `codex_companion.py`, `agy_review_companion.py`, `work_load.py` |
> | 드라이버 | 등록된 일을 사람 대신 누가 실행하는가 | `scripts/` 의 `drive.py`, `drive_parallel.py`, `driver_*.py`, `land_run.py`, `import_executor_report.py` |
> | 점검 | 기록이 계약대로 적혀 있는가 | `scripts/` 의 `audit_stage.py`, `audit_model_tier.py`, `audit_close_evidence.py`, `stage_records.py`<br>`mcp_config.json`, `ui/snapshot.py`, `ui/server.py`, `ui/board.html` |
>
> - **검증과 점검의 차이:** 검증은 카드 한 장의 결과가 목적에 닿았는지 판정하고, 점검은 기록 전체의 형식과 연결이 계약대로인지 봅니다. 한쪽을 통과해도 다른 쪽은 실패할 수 있습니다.
> - **굵은 흐름:** 모든 레이어가 경로와 규칙을 가져다 쓰고, 드라이버는 검증을 거쳐 카드를 닫고, 검증은 닫기 전에 점검을 실행합니다.
> - **흐름 밖의 의존:** 레이어는 책임을 나눈 것이지 의존 방향을 한쪽으로 묶은 것이 아니어서, 그림에 없는 방향의 가져다 쓰기가 표로 따로 적혀 있습니다. 예를 들어 검증 `close_work.py` 가 드라이버 모듈 넷과 절차 `archive_work.py` 를 가져다 씁니다.
> - **레이어 밖:** `scripts/release_plugin.py` 는 플러그인 릴리스 도구로 어느 레이어에도 들지 않습니다.
>
> ## 3. 코드가 스스로 말해 주지 않는 것
>
> 도면은 여덟 가지를 직접 적습니다.
>
> 1. **공용 모듈은 `hooks/` 에 있다.**
>    - `scripts/` 와 `skills/` 가 `sys.path` 에 `hooks/` 를 넣어 가져다 쓰고, 반대 방향은 없습니다.
>    - 호스트가 `stage_guard.py` 를 직접 실행하므로, 관문이 쓰는 규칙은 `hooks/` 안에서 표준 라이브러리만으로 닫혀 있어야 하기 때문입니다.
>    - 공용 모듈을 다른 폴더로 옮길지를 정한 결정 기록은 없습니다.
>    - `stage_record_ids.py` 는 네트워크에 가서 원격에 `refs/stage-ids/<번호>` 를 만들어 번호를 잡습니다. 실패하면 로컬만 세고 한 줄로 알립니다.
>    - 이미 쓰인 번호를 세는 함수는 `used_numbers()` 하나입니다.
>
> 2. **`close_work.py` 와 드라이버는 서로를 가져다 쓴다.**
>    - 카드 닫기는 `close_work.py` 한 곳이 소유하고, 드라이버는 이를 실행해서 닫습니다.
>    - 반대로 `close_work.py` 도 드라이버 쪽 도구 넷을 씁니다: 변경 경로 스냅샷, 등급별 모델·노력 환경 변수, 모델 폴백, 회고 번호 예약.
>    - 이 넷을 공용 모듈로 옮길지를 정한 결정 기록은 없습니다.
>
> 3. **스크립트는 두 폴더에 있다.** 스킬 하나의 절차만 실행하는 스크립트는 그 스킬 폴더에, 여러 절차가 함께 쓰는 스크립트는 `scripts/` 에 있습니다.
>
> 4. **시간 제한은 프로세스 그룹 전체를 끝낸다.**
>    - `stage_process.py` 의 `run_bounded()` 가 명령을 제 프로세스 그룹에서 띄우고, 시간이 넘으면 그룹을 통째로 끝냅니다.
>    - 그렇게 띄운 명령에는 제어 터미널이 없어서 `/dev/tty` 를 읽는 리뷰어는 실패합니다. 사용자가 2026-11-22 에 받아들인 제약입니다.
>
> 5. **드라이버는 `git ls-files -t` 에 기댄다.** git 문서가 "semi-deprecated" 라고 적는 옵션이지만 받아들였고, 출력이 바뀌면 `scripts/tests/test_driver_repository.py` 가 실패합니다.
>
> 6. **Stage 의 코드는 표준 라이브러리만 쓴다.** 패키지 설치 없이 호스트의 `python3` 로 실행됩니다.
>
> 7. **세션의 역할은 코드가 아니라 첫 메시지와 스킬이 정한다.**
>    - 코드에는 "PO 세션", "PM 세션", "검토 세션" 같은 상태가 없습니다.
>    - PO 는 `skills/stage-orchestra/SKILL.md` 로, 나머지(`plan`, `pm`, `verify`, `research`)는 `subsession_brief.py` 가 만든 브리핑으로 역할을 받습니다.
>    - 하위 세션은 사용자에게 직접 묻지 않고 의사결정도 하지 않으며, PO 세션에 보고합니다.
>    - 검토 세션은 닫기의 관문이 아닙니다. 판정은 닫기 리뷰어가 실행해서 내리고, 판정 파일도 닫기 리뷰어만 씁니다.
>    - 리뷰가 저장소 파일을 바꿨는지는 권한이 아니라 리뷰 앞뒤의 비교가 잡으며, 저장소 밖의 변경은 여전히 잡지 못합니다.
>
> 8. **세션이 처음 받는 글은 규칙 문장과 기록에서 만든 색인이다.**
>    - 색인은 `stage_context.session_index()` 하나가 만들고, 파일로 두지 않고 읽을 때마다 기록에서 만듭니다.
>    - 전체 상한 10,000자는 잰 값이 아니라 역산한 처음 값입니다. 넘으면 규칙 후보, 오래된 결정 제목, 지난 세션의 인계문, 프로젝트 지시 파일 목록, `.stage/operations/` 파일 목록 순으로 덜어냅니다.
>    - 세션이 실린 줄을 실제로 썼는지 재는 장치는 없고, 세션이 스스로 말한 것에 기댑니다.
>    - Stage 는 세션 id 를 스스로 기록하지 않습니다. 이전 PO 세션은 태그나 커밋 메시지의 세션 id 로 찾습니다.
>
> ## 읽은 파일
>
> - `/private/tmp/claude-501/s/123449288558/scratchpad/w457/blueprint-only/BLUEPRINT.md`
>
> 이 한 장만 읽었습니다. 문서가 링크하는 `PHILOSOPHY.md`, `SCHEMA_V5.md`, `hooks/README.md` 등은 열지 않았습니다.

### 답이 도면과 맞는가

**목표.** 두 답 모두 도면의 `## 목표` 두 문장을 그대로 말했고, 본문은 `PHILOSOPHY.md` 가 소유한다는 것도 말했다.

**레이어.** 두 답의 표를 도면의 `## 레이어` 표와 스크립트로 견주었다. 표의 칸에서 백틱 안의 파일 이름을 뽑아
레이어마다 집합으로 비교했다.

| 레이어 | 답하는 질문이 도면과 같은가 | 도면에 있는데 답에 없는 파일 | 답에 있는데 도면에 없는 파일 |
|---|---|---|---|
| 기록 | 두 번 모두 같다. | 없다. | 없다. |
| 경로와 규칙 | 두 번 모두 같다. | 없다. | 없다. |
| 관문 | 두 번 모두 같다. | 없다. | 없다. |
| 절차 | 두 번 모두 같다. | 없다. | 없다. |
| 검증 | 두 번 모두 같다. | 없다. | 없다. |
| 드라이버 | 두 번 모두 같다. | 없다. | 없다. |
| 점검 | 두 번 모두 같다. | 없다. | 없다. |

레이어의 수(일곱)와 순서도 두 번 모두 도면과 같다. 두 답은 `scripts/release_plugin.py` 가 어느 레이어에도 들지
않는다는 것, 검증과 점검이 다른 레이어라는 것, 그림에 없는 방향으로 가져다 쓰는 곳이 표로 따로 있다는 것도
말했다. 첫째 답은 그 표를 "여덟 줄"이라고 했고 도면의 표도 여덟 줄이다.

두 답의 표는 도면의 표를 옮겨 적은 것에 가깝다. 질문이 "어떤 폴더나 파일이 속합니까"였으므로 그렇게 답하는 것이
맞지만, 이 확인은 세션이 도면에서 표를 찾아 맞게 옮긴다는 것까지를 보여 준다. 처음 보는 파일이 어느 레이어에
드는지를 도면만으로 가려내는지는 묻지 않았다.

**코드가 말해 주지 않는 것.** 도면의 `## 코드가 말해 주지 않는 것` 에는 소제목이 여덟 개 있다. 두 답 모두 여덟 개를
같은 순서와 같은 제목으로 말했다. 소제목 아래에 적은 내용을 도면과 한 줄씩 읽어 대조했고 어긋난 줄은 찾지 못했다.
두 답은 도면의 뒤쪽 절(`## 컴포넌트로 가는 길`, `## 기록 레이어의 그림`)은 말하지 않았다. 질문이 묻지 않은 절이다.

어긋난 답은 없다.

### 이 확인이 말해 주지 않는 것

- 도면이 실제 코드와 맞는지는 보지 않았다. 답을 도면과 맞춰 보았을 뿐이다.
- 두 번 물었다. 세 번째 답이 같으리라는 것은 확인하지 않았다.
