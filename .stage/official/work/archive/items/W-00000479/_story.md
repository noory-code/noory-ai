---
id: W-00000479
title: 결정 번호가 아닌 decision_refs 값에 감사가 멈추는 결함과 갈라진 stage/AGENTS.md 를 고친다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -p test_malformed_decision_refs.py"
  - "python3 -m unittest discover -s stage/scripts/tests -p test_audit_stage.py"
  - "python3 -m unittest discover -s tests -q"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000479
promotion: not_applicable
review: passed
scope: stage/hooks/stage_work.py,stage/hooks/stage_roadmap.py,stage/hooks/tests,stage/scripts/audit_stage.py,stage/scripts/stage_records.py,stage/scripts/start_work.py,stage/scripts/tests,stage/skills/stage-retrospective/close_work.py,stage/skills/stage-audit/SKILL.md,stage/AGENTS.md,stage/CHANGELOG.md,.stage/
promotes:
decision_refs:
---

# W-00000479 결정 번호가 아닌 decision_refs 값에 감사가 멈추는 결함과 갈라진 stage/AGENTS.md 를 고친다

## Purpose

카드 한 장의 decision_refs 에 결정 번호가 아닌 값이 있으면 감사가 예외로 멈춰 그 저장소의 다른 결함이 하나도 보이지 않고, stage/AGENTS.md 는 stage/CLAUDE.md 의 사본인데 규칙 하나가 빠진 채 갈라져 있다

## Actions


## Scope

### Included

- 감사가 `decision_refs` 를 읽는 세 자리와, 훅·시작·등록·닫기가 함께 쓰는 `resolve_decision_record`.
- 마일스톤의 `decision_refs` 에 적힌 결정 번호가 아닌 값. 그 이름의 파일이 있어도 `CHAIN001` 로 보고한다.
- 목록으로 적은 `decision_refs`.
- `stage/AGENTS.md` 를 `evonest/AGENTS.md` 와 같은 짧은 안내로 바꾼다.

### Excluded

- 결정 번호가 아닌 값이 있는 카드의 시작과 닫기를 거부하는 것. 없는 결정을 적은 카드도 지금 거부하지 않고 감사가 잡는다.

## Success criteria

- decision_refs 에 결정 번호가 아닌 값이 있는 카드에 감사가 그 값과 할 일을 적은 오류를 내고, 다른 카드의 결함도 끝까지 보고한다
- 그런 카드를 시작하거나 닫을 때, 그런 값을 --decision 으로 넘길 때 명령이 예외로 멈추지 않는다는 것을 고치기 전에 실패하던 입력으로 테스트가 확인한다
- stage/AGENTS.md 는 stage/CLAUDE.md 를 가리키기만 하고 그 내용을 되풀이하지 않는다

## Sessions


## Progress

- 2026-12-24 지휘 세션이 정리 작업의 하나로 맡겼다. 근거로 붙인 사용자의 말은 "금요일 부터는 정리 작업에 들어갈거야" 와 "할 수 있는 건 다해라" 다. 목적과 성공 기준은 이 세션이 적었다.
- 새 시험 6개는 고치기 전 코드에서 6개 모두 실패했고(ValueError 로 멈춤) 고친 뒤 통과했다(ba429ec9).
- `WORK014`(파일이 없음)를 쓰지 않고 `WORK031` 을 새로 두었다. 파일을 찾을 일이 아니라 값을 바꾸거나 본문 링크로 옮길 일이라 할 일이 다르다.
- `stage/AGENTS.md` 에만 있던 내용은 없었다. 시험, 훅, 매니페스트 가운데 이 파일의 내용을 읽는 것도 없다(2e38873b).
- 닫지 않았다. `review.stages.implementation` 이 정한 리뷰 명령은 agy 를 부르는데 이 컨테이너에 agy 가 없다. 독립 리뷰가 남아 `review: pending` 이다.
- 2026-12-24 독립 리뷰가 막았고 471bc827 에서 고쳤다. 새 시험은 고치기 전에 실패하는 것을 먼저 확인했다. 열린 파일이 닫기를 막는 시험만 고치기 전에도 통과했고, 그 동작을 지키려고 두었다.
  - 결정 번호가 아닌 값이 `decisions/pending/<값>.md` 로 풀려서, 그 파일에 `authorizes: venue_exception` 이 있으면 등록·시작·닫기의 venue 관문을 통과했다. 이제 `decision_ref_id` 하나를 명령, 로드맵, 감사가 함께 쓰고, 번호가 아니면 파일이 있어도 없는 기록이다. 그 이름의 파일이 `status: open` 이면 닫기는 여전히 막는다.
  - `decision_refs` 를 목록이나 `[]` 로 적으면 감사와 시작이 멈췄고, 닫기는 목록의 열린 결정을 보지 못하고 닫았다. `parse_frontmatter` 한 곳에서 쉼표 형식으로 바꾼다.
  - 긴 문장이 경로가 되어 시작이 "File name too long" 으로 멈췄다. 번호가 아닌 값은 경로가 되지 않는다.
  - 감사 안내문이 `WORK031` 의 범위를 넓게 적었다. 안내문에 맞춰 `W-` 번호, URL, 다른 이름의 파일 경로도 `WORK031` 로 보고한다.
  - 마일스톤을 뺀 근거가 틀렸다. 그 이름의 파일이 있으면 마일스톤이 그 결정으로 열리고 닫혔고, 긴 값에는 감사가 멈췄다. 같은 판정을 쓰게 해 범위에 넣었다.
- 2026-12-27 맥북 세션이 컨텍스트가 분리된 Claude 서브에이전트(Opus)에게 바뀐 코드와 성공 기준만 주고 리뷰를 맡겼다. 세 기준은 모두 PASS 였고(1 ran, 2 ran, 3 read) 지적이 다섯 나왔다. 코드에서 확인해 둘을 d5d37826 에서 고쳤다.
  - 고침: `DE-00000001 # why` 나 `[DE-00000001]` 처럼 번호 옆에 다른 글자가 있으면 그 결정이 열려 있어도 카드가 닫혔다. 값 안의 번호가 가리키는 기록이 열려 있으면 닫기를 막는다. 새 테스트는 고치기 전에 여섯 입력 모두에서 실패했다.
  - 고침: CHANGELOG 가 YAML 목록을 모두 읽는다고 적었는데 한 줄 목록은 읽지 않는다. 여러 줄 목록이라고 바꿨다.
  - 고치지 않음: 300자 폴더 이름이 붙은 경로에 감사가 멈추는 것, NUL 문자나 300자리 번호에 명령이 멈추는 것. 사람이 정직하게 적어서 나올 값이 아니다.
  - 고치지 않음: 계획된 카드에는 `WORK031` 이 나오지 않는 것. 감사는 카드가 시작된 뒤에 작업 필드를 본다는 정해진 동작이다.

## Verification

- Checked 2026-12-24 on Linux (클라우드 컨테이너) at 2e38873b: `python3 -m unittest discover -s stage/scripts/tests -p test_malformed_decision_refs.py` 6개 통과, `-p test_audit_stage.py` 139개 통과, `python3 -m unittest discover -s tests -q` 21개 통과, `python3 stage/scripts/audit_stage.py --project-root .` 오류 0건.
- 전체 시험: hooks 는 통과했다. scripts 1154개는 새 시험 하나만 실패했는데, 시험이 만든 설정에 venue 하나가 빠진 탓이라 시험을 고쳤고 그 파일만 다시 돌려 통과했다. 전체를 다시 돌리지는 않았다.
- Checked 2026-12-24 on Linux (클라우드 컨테이너) at 471bc827, 리뷰를 고친 뒤: `test_malformed_decision_refs.py` 11개 통과(Python 3.13, 3.9), `test_audit_stage.py` 139개 통과, scripts 전체 1159개 통과(2개 건너뜀), hooks 전체 523개 통과(2개 건너뜀), `tests` 21개 통과, 저장소 감사 오류 0건. Windows 에서는 돌리지 않았다.
- 독립 리뷰 2026-12-24 (이 세션이 띄운 Claude 서브에이전트, 쓴 쪽과 같은 모델): 첫 번째는 BLOCK(1 FAIL ran, 2 FAIL ran, 3 PASS read), 지적을 고친 뒤 두 번째는 PASS(1 PASS ran, 2 PASS ran, 3 PASS read). 막지 않는 작은 지적 넷이 남았다: 목록 모양 기록에 다시 쓰면 옛 줄이 남는다, 목록 모양 마일스톤을 다시 여는 편집이 거절된다, CHAIN001 이 파일이 있어도 없다고 말한다, `.MD` 로 끝나는 값이 이제 오류다.
- `close_work.py` 로는 닫지 않았다. 정해진 리뷰 명령(agy)이 이 컨테이너에 없다.
- Checked 2026-12-27 on macOS 27.2.1 arm64 at d5d37826: `test_malformed_decision_refs.py` 13개 통과(Python 3.9, 3.11), `test_audit_stage.py` 139개 통과(3.9), hooks 전체 530개 통과(1개 건너뜀), scripts 전체 1161개 통과(2개 건너뜀), `tests` 21개 통과(3.11), 저장소 감사 오류 0건.
- 닫기 리뷰는 정해진 agy 가 아니라 `settings.json` 의 `reviewers.claude` 명령으로 한다. agy 사용량이 다 떨어졌고, 그럴 때는 컨텍스트가 분리된 에이전트로 리뷰하라는 사용자의 말에 따랐다. 쓴 쪽과 같은 모델의 리뷰이며 다른 venue 의 리뷰가 아니다. 이 명령으로 바꾼 설정은 커밋하지 않았다.

- Checks at close 2026-12-27: 4 passed — `python3 -m unittest discover -s stage/scripts/tests -p test_malformed_decision_refs.py`; `python3 -m unittest discover -s stage/scripts/tests -p test_audit_stage.py`; `python3 -m unittest discover -s tests -q`; `python3 stage/scripts/audit_stage.py --project-root .`
- Review at close 2026-12-27 by claude: approved (1 PASS ran, 2 PASS ran, 3 PASS read)
- Load at close 2026-12-27: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
