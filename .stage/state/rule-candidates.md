---
through: R-00000477
---
# Rule candidates

회고의 `## Rule candidate` 를 한 목록으로 묶은 것이다. 형식과 올리는 기준은 설치된 Stage 플러그인의
`skills/stage-retrospective/rule-promotion.md` ("Consolidating candidates")가 소유한다. 두 번 이상 본
`proposed: promote` 줄은 사용자에게 묻지 않고 규칙이 되고, 한 번 본 `proposed: promote` 줄은 사용자가 판정한다
(DE-00000104). 규칙 파일이 이미 말하는 후보는 여기에 없다.

- **병렬 실행의 출력을 `tail -N` 같은 것으로 자르지 않는다.** (seen 1: R-00000246; caught by a person: 감독이 결과를 찾다 알아챘다; user declined 2026-11-26) — proposed: hold
- **관측에 "통과했다"를 적을 때는 막힌 쪽과 같은 무게로 증거를 남긴다.** (seen 1: R-00000247) — proposed: hold
- **알림이나 오류 문구를 새로 지을 때 그 말이 이미 다른 뜻으로 쓰이고 있는지 본다.** (seen 1: R-00000255; caught by the close reviewer) — proposed: hold
- **카드에 "이것이 첫 판단이다"라고 쓰기 전에 그 질문을 이미 소유한 문서가 있는지 연다.** (seen 1: R-00000258) — proposed: hold
- **대신 쓰는 경로를 고를 때는 바뀌기 전 경로가 다루던 경우를 모두 실측한다.** (seen 1: R-00000326; caught by the close reviewer) — proposed: hold
- **결정을 정하는 카드는 닫을 때 그 결정을 지금 올릴지 나중에 올릴지 정하고, 나중이면 이유를 Follow-up 에 적는다.** (seen 1: R-00000337. 회고는 같은 날 한 번에 찾은 다섯 건을 센다) — proposed: hold
- **텍스트를 출력하는 Stage 스크립트는 `main()` 에서 stdout 을 UTF-8 로 맞춘다.** (seen 1: R-00000393; caught by CI) — proposed: hold
- **출력 디코딩을 바꾸기 전에 `test_subprocess_text_encoding.py` 가 지키는 계약을 읽고 그 시험을 먼저 돌린다.** (seen 1: R-00000394; caught by CI. O-00000061 도 적었다) — proposed: hold
- **함수를 다른 파일로 옮기기 전에 시험이 그 이름을 가로채는 자리를 센다.** (seen 1: R-00000243) — proposed: hold
- **셸을 거치는 문자열에 백틱을 쓰지 않는다.** (seen 1: R-00000251) — proposed: hold
- **돌릴 수 없는 검사는 지침에 적지 않고 셀 수 있는 것을 준다.** (seen 1: R-00000261) — proposed: hold
- **플러그인 계약을 바꿀 때는 그 계약을 읽는 스크립트까지 센다.** (seen 1: R-00000266) — proposed: hold
- **카드 기준을 넓힐 때는 넓힌 종류마다 그 문제가 실제로 일어나는지 먼저 재현한다.** (seen 1: R-00000268) — proposed: hold
- **스토리가 채우는 에픽의 성공 기준을 하나도 가리킬 수 없으면 최상위 스토리로 등록한다.** (seen 1: R-00000272) — proposed: hold
- **같은 모양의 예외 결정이 세 번 이상 쌓이면 정책 후보로 올린다.** (seen 1: R-00000292) — proposed: hold
- **닫기·등록 같은 쓰기 도구가 받아들이는 값은 감사가 받아들이는 값과 같은 함수로 판정한다.** (seen 1: R-00000294) — proposed: hold
- **권한을 실험할 때는 규칙을 하나씩 주어 어느 규칙이 허락하는지 가른다.** (seen 1: R-00000296) — proposed: hold
- **상태를 되돌리는 검사는 판정 사슬의 단락 평가 밖에서 항상 돌린다.** (seen 1: R-00000300; caught by the close reviewer) — proposed: hold
- **쓰기 도구 몫의 칸은 다른 행위자가 바꾸면 문장으로 막지 않고 거절하고 되돌린다.** (seen 1: R-00000300) — proposed: hold
- **결정 레코드를 근거로 삼을 때는 그 레코드의 Follow-up 을 닫은 카드까지 읽는다.** (seen 1: R-00000323) — proposed: hold
- **Stage 의 게이트나 번호 할당 동작을 근거로 위험을 말하기 전에 해당 스크립트를 먼저 읽는다.** (seen 1: R-00000325) — proposed: hold
- **카드를 닫기 전에 브랜치에 main 을 합쳐 충돌이 없는지 확인한다.** (seen 1: R-00000360) — proposed: hold
- **무엇을 줄일지 정하기 전에 어디서 생기는지 먼저 센다.** (seen 1: R-00000363) — proposed: hold
- **기록의 상태를 바꾼 뒤에는 그 상태를 읽는 쪽의 출력을 한 번 직접 본다.** (seen 1: R-00000365) — proposed: hold
- **구조를 설명하는 문장을 쓰기 전에 그 구조를 코드에서 세어 본다.** (seen 1: R-00000366) — proposed: hold
- **충돌이나 오류의 개수를 줄이는 안은 줄어든 개수만 보지 않고 결과가 맞는지를 사람이 만든 결과와 비교한다.** (seen 1: R-00000367) — proposed: hold
- **양식을 고치면 프로젝트의 양식 사본도 `refresh_guidance.py` 로 맞춘다.** (seen 1: R-00000370) — proposed: hold
- **클라우드 하위 세션은 원격 브랜치를 만들기 전에 지울 수 있는지 확인하거나 원격에 남는 일을 메인 세션에 맡긴다.** (seen 1: R-00000377) — proposed: hold
- **성능 카드의 성공 기준에는 측정한 노이즈 폭을 함께 적는다.** (seen 1: R-00000380) — proposed: hold
- **세션이나 실행기에 일을 넘기기 전에 `stage-handoff` 의 위임 계약을 읽는다.** (seen 1: R-00000385) — proposed: hold
- **번호를 고르는 규칙을 바꿀 때는 번호를 고르는 모든 자리를 센다.** (seen 1: R-00000398) — proposed: hold
- **장치를 빼 보는 카드는 시작 전에 하중을 볼 기록이 커밋돼 있는지와 뺀 뒤 그 장치를 지날 일이 있는지 확인한다.** (seen 1: R-00000403) — proposed: hold
- **훅이 저장소의 상태를 읽어 판정을 바꾸는 결정에는, 같은 셸 명령이 그 상태를 바꾼 뒤 판정받는 명령을 실행하는 경우를 적는다.** (seen 1: R-00000450) — proposed: hold
- **`stage/skills/` 아래의 스킬 파일을 바꾸는 카드는 닫기 전에 저장소 루트에서 `python3 -m unittest discover -s tests -q` 를 실행한다.** (seen 1: R-00000454; caught by CI) — proposed: hold
- **CI 가 끝났는지는 PO 세션이 이벤트를 기다려 스스로 읽고, 사용자에게 알려 달라고 하지 않는다.** (seen 1: R-00000455; caught by a person: 사용자가 왜 자기에게 묻느냐고 했다) — proposed: promote
- **마일스톤의 완료 기준에 잰 값을 적을 때는 잰 대상과 명령을 저장소의 기록에 함께 적는다.** (seen 1: R-00000456) — proposed: hold
- **새 세션을 띄워 묻는 확인을 카드로 등록할 때는 한 번 묻는 데 드는 비용을 먼저 어림해 사용자에게 알린다.** (seen 1: R-00000457) — proposed: hold
- **측정 문서에 "넣는 쪽으로 바꿀 관측"을 적을 때는 그 관측이 실패인지(규칙으로 틀린 판정인지)까지 적는다.** (seen 1: R-00000461) — proposed: hold
- **카드에 검사 출력의 근거를 옮길 때는 처음 몇 줄이 아니라 실패한 항목 전부를 센다.** (seen 1: R-00000462) — proposed: hold
- **절차를 명령으로 옮기는 카드는 그 명령으로 자기 자신을 닫아, 등록 때 적은 성공 기준을 머지 전에 시험한다.** (seen 1: R-00000464) — proposed: hold
- **빼기의 효과를 재는 기준은 시작 전 값이 0 이 아닌 지표로 고른다.** (seen 1: R-00000465) — proposed: hold
- **호출 수를 지표로 쓰려면 세는 범위와 묶음 처리를 카드에 먼저 적는다.** (seen 1: R-00000466) — proposed: hold
- **PR 의 CI 를 성공 기준으로 두는 카드는 PR 을 연 뒤에 닫는다.** (seen 1: R-00000466; caught by the close reviewer) — proposed: hold
- **감사가 이미 하는 검사를 명령에서 앞당길 때는 같은 함수를 부르게 한다.** (seen 1: R-00000467) — proposed: hold
- **시간을 재는 시험은 실패 메시지에 시간이 어디에 쓰였는지를 남긴다.** (seen 1: R-00000468) — proposed: hold
- **장치를 빼 보기 전에 장치 목록의 설명을 지금 코드와 맞춰 본다.** (seen 1: R-00000470) — proposed: hold
- **리뷰어를 견줄 때는 결함이 든 판과 통과해야 할 판을 함께 잰다.** (seen 1: R-00000471) — proposed: hold
- **기록에서 세어 "적혀 있지 않다"고 분류한 줄은 그 카드의 본문 전체와 그 번호를 부르는 다른 기록에서 다시 찾아본다.** (seen 1: R-00000473; caught by the close reviewer) — proposed: hold
- **파일의 한 부분만 다시 만드는 명령의 결과를 감사할 때는 다시 만들지 않는 부분에 충돌 표시가 남았는지도 본다.** (seen 1: R-00000474) — proposed: hold
- **훅이 명령을 읽는 방식을 바꿀 때는 바꾸기 전과 뒤의 코드로 많은 명령을 판정해 새로 조용해진 것을 뽑고 임시 폴더에서 돌려 본다.** (seen 1: R-00000477) — proposed: hold
