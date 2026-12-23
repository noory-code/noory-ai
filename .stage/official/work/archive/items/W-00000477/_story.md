---
id: W-00000477
title: 다른 브랜치의 번호와 명령 안 변수 경로를 잘못 읽던 결함 다섯을 고친다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/hooks/tests -p test_stage_guard.py"
  - "python3 -m unittest discover -s stage/scripts/tests -p test_stage_record_ids.py"
  - "python3 -m unittest discover -s stage/scripts/tests -p test_stage_id_blocks.py"
  - "python3 stage/scripts/audit_stage.py --project-root ."
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000477
promotion: not_applicable
review: passed
scope: stage/hooks/stage_guard.py,stage/hooks/stage_shell.py,stage/hooks/tests/test_stage_guard.py,stage/scripts/stage_record_ids.py,stage/scripts/stage_id_blocks.py,stage/scripts/tests/test_stage_record_ids.py,stage/scripts/tests/test_stage_id_blocks.py,stage/operations/hooks.md,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000477 다른 브랜치의 번호와 명령 안 변수 경로를 잘못 읽던 결함 다섯을 고친다

## Purpose

번호 도구가 git 설정에 따라 다른 브랜치에서 쓴 번호를 못 보고, 범위 알림과 등록 관문이 명령 안의 변수 경로를 잘못 읽는다

## Actions


## Scope

### Included

- 번호 도구가 다른 브랜치를 훑는 `git grep` 의 출력 모양을 git 설정과 무관하게 정한다(`stage_record_ids.py`, `stage_id_blocks.py`).
- 쓰기 대상의 변수를 명령이 그 변수를 쓰는 자리의 값으로 읽는다. 범위 알림과 등록 관문이 같은 값을 본다.
- `~/` 로 적은 홈 경로를 프로젝트 밖으로 읽는다.

### Excluded

- 다른 리뷰어가 말한 것 가운데 이 세션이 main 에서 확인하지 않은 것(`/HEAD` 로 끝나는 브랜치, git 이 읽지 못한 브랜치를 말없이 건너뛰는 것, `&&` 로 묶이지 않은 `cd` 뒤의 커밋).

## Success criteria

- git 의 grep·color 설정이 어떻든 번호 도구가 다른 브랜치에서 쓴 번호를 건너뛴다는 것을 테스트가 확인한다
- 변수 경로와 ~ 경로에 쓰는 명령에서, 프로젝트 안에 쓰면 알리고 밖에 쓰면 알리지 않는다는 것을 고치기 전에 실패하던 입력으로 테스트가 확인한다

## Sessions


## Progress

- 2026-12-23 W-00000471 의 재기에서 드러난 결함 다섯을 main 25334e11 에서 다시 일으킨 뒤 고쳤다. 원인은 둘이다. 번호 도구는 `git grep` 의 줄 앞에 번호나 색이 붙으면 아무것도 못 찾았다. 훅은 명령을 다 읽은 뒤에 대상 경로를 명령의 낱말과 다시 맞춰 변수를 풀어서, 나중 대입을 쓰거나 다른 낱말을 대상으로 여겼다. 그 맞추기를 없애고 셸 파서가 대상을 읽는 자리에서 변수를 푼다. `.stage` 관문은 지금처럼 적힌 그대로의 경로를 본다.
- 등록 관문에도 같은 구멍이 있었다. 열린 일이 없어도 `S=<프로젝트>/a.py && echo x > "$S" && S=<밖>` 이 통과했다. 함께 막혔고 시험이 있다.
- 새 시험은 main 의 코드에서 14가지 입력이 실패했고 고친 뒤 통과했다. hooks 508개, scripts 1145개, 감사 오류 0건이다.
- 2026-12-23 첫 닫기 리뷰가 둘째 기준을 반려했다. 첫 시도가 새로 낸 결함이다. `S=<밖>; S=$(git rev-parse --show-toplevel)/lib; echo x > "$S/a.py"` 처럼 대입이 여러 낱말로 쪼개지거나 뒤에 주석이 붙으면 앞의 값이 남아, main 에서는 알리던 프로젝트 쓰기를 알리지 않고 등록 관문도 통과시켰다. 둘째 시도(b38029ba)가 고쳤고 그 입력을 시험에 넣었다.
- 둘째 시도 뒤, 지어낸 명령 500개를 bash 로 실제로 돌려 프로젝트에 쓴 것과 훅의 판정을 견줬다. 프로젝트에 쓴 101개 가운데 main 의 코드는 14개를 알리지 않았고 고친 코드는 0개다. 견주는 스크립트는 커밋하지 않았다. 여기서 만들지 않은 모양의 명령은 이 수가 말해 주지 않는다.
- 2026-12-23 둘째 닫기 리뷰도 둘째 기준을 반려했다. `${...}` 안의 빈칸으로 쪼개진 값, 반복문의 다음 바퀴나 함수 호출이 쓰는 뒤쪽 값, 따옴표 친 `~` 에서 main 이 알리던 쓰기를 알리지 않았다. 셋 다 변수의 값을 하나로 믿은 탓이라, 셋째 시도(68a31c20)는 입력을 하나씩 막지 않고 규칙을 바꿨다. 변수가 가질 수 있는 값이 모두 프로젝트 밖일 때만 알리지 않는다.
- 셋째 시도 뒤, 반복문·함수·조건·서브셸을 섞어 지어낸 명령 900개를 bash 로 실제로 돌려 견줬다. 프로젝트에 쓴 261개 가운데 main 의 코드는 47개를 알리지 않았고 셋째 시도는 0개다. 대신 밖에만 쓰는데 새로 알리는 명령이 67개 있다. 훅이 값을 확신하지 못하는 경우다.
- 2026-12-23 셋째 닫기 리뷰도 둘째 기준을 반려했다. 줄 끝에 `&&` 가 오면 훅이 다음 줄을 같은 명령으로 읽어 그 줄의 대입을 놓쳤다. 이 구멍은 이 카드 전부터 있었고 `.stage` 를 통째로 지우는 것을 막는 관문도 같은 까닭으로 뚫린다. main 에서 `true &&` 다음 줄의 `rm -rf .stage` 가 거부되지 않는 것을 시험으로 확인했다. 넷째 시도(aba0cd35)가 명령을 나누는 자리를 고쳐 둘 다 막았다.
- 넷째 시도 뒤, 줄 끝 연산자·주석·백틱·함수의 여러 꼴을 더한 명령 900개로 다시 견줬다. 프로젝트에 쓴 253개 가운데 main 의 코드는 110개를 알리지 않았고 넷째 시도는 0개다. main 이 알리지 않던 것을 새로 알리는데 프로젝트에 쓰지 않은 명령은 142개다. 지어낸 명령은 한 변수에 안팎의 값을 번갈아 넣은 것이 많아 실제보다 많이 나온다. 손으로 적은 보통 명령 15개에서는 1개가 새로 알려졌다.
- 2026-12-23 넷째 닫기 리뷰도 둘째 기준을 반려했다. 넷째 시도가 더한 주석 읽기가 `echo $(date)#x` 처럼 낱말 안의 `#` 뒤도 지워, main 이 막던 `.stage` 삭제까지 통과시켰다. 다섯째 시도(91dd831a)가 고쳤다. 관문이 느슨해지는 것을 넷째 시도까지 재지 않았던 탓이라, `.stage` 를 쓰고 지우고 커밋하는 명령 10,000개의 판정을 main 과 견주는 비교를 더했다. main 이 막았는데 지금 통과하는 것 가운데, 주석 낱말 때문에 막혔던 것을 빼고 bash 로 돌려 `.stage` 를 실제로 건드린 것은 없었다.
- 다섯째 시도 뒤 쓰기 비교를 새 명령 900개로 다시 했다. 프로젝트에 쓴 258개 가운데 main 은 116개, 다섯째 시도는 1개를 알리지 않았다. 그 1개는 따옴표 친 `$(...)` 안의 `mv` 이고 main 도 못 본다. 놓치지 않는 대신 헛알림은 는다. 프로젝트에 쓰지 않았는데 새로 알린 것이 152개다.
- 2026-12-23 다섯째 닫기 리뷰도 둘째 기준을 반려했다. 주석을 지우고 읽는 방식이 `"$(echo "a #b")"` 처럼 겹친 따옴표 안의 `#` 뒤를 지워, main 이 막던 `.stage` 삭제와 커밋을 통과시켰다. 여섯째 시도(22f6555a)는 주석을 지우지 않는다. 주석이 있으면 지운 것과 그대로 둔 것을 다 읽어 둘 다 판정한다.
- 여섯째 시도 뒤 관문 비교를 새 명령 10,800개로 다시 했다. main 이 막았는데 지금 통과하는 것은 8개이고, 모두 앞줄의 `cd` 로 폴더를 나간 뒤의 일이다. 한 줄로 쓰면 main 도 통과시킨다. 쓰기 비교 1,800개에서는 프로젝트에 쓴 461개 가운데 main 은 209개, 여섯째 시도는 2개를 알리지 않았다. 그 2개는 main 도 알리지 않는다. 프로젝트에 쓰지 않았는데 새로 알린 것은 334개다.
- 2026-12-23 여섯째 닫기 리뷰도 둘째 기준을 반려했다. 반복문의 목록에 `../*` 나 `{a,b}` 가 있으면 그 글자를 그대로 바깥 경로로 읽어, main 이 알리던 쓰기를 알리지 않았다. 관문은 리뷰어가 따로 만든 명령 9,000개에서도 느슨해지지 않았다. 일곱째 시도(c0727681)는 무늬 앞의 폴더 아래에 프로젝트가 있으면 알린다. 비교를 새 명령 1,500개로 다시 했고, 프로젝트에 쓴 417개 가운데 main 은 164개, 일곱째 시도는 1개를 알리지 않았다. 그 1개는 main 도 알리지 않는다.
- 2026-12-23 일곱째 닫기 리뷰도 둘째 기준을 반려했다. `"$1/$name.py"` 처럼 자리 변수로 시작하고 뒤에 이름 변수가 있는 경로에서 훅이 예외로 멈춰, 알리지도 막지도 않았다. 여덟째 시도(54486c25)가 고쳤고, 아무 낱말이나 섞은 입력을 22만 개쯤 넣어 멈추는 것이 없는지 봤다. `(true; rm -rf .stage)` 와 `D=.stage; rm -rf "$D"` 가 `.stage` 삭제 관문을 지나던 것도 막았다. 뒤의 것은 main 에서도 지난다. 쓰기 비교는 새 명령 900개에서 프로젝트에 쓴 275개 가운데 main 109개, 여덟째 시도 0개를 알리지 않았다.
- 2026-12-23 여덟째 닫기 리뷰도 둘째 기준을 반려했다. `$(basename "$PWD")` 를 "폴더 없는 이름"으로 읽은 것이 프로젝트 폴더의 이름과 같을 수 있는데, 그 이름을 진짜 폴더로 믿고 알리지 않았다. 아홉째 시도(f483f7d2)는 경로에서 읽지 못하는 조각(`*`, `{a,b}`, 둘째 변수, 치환)을 모두 "아무 이름이나 될 수 있는 것"으로 보고 프로젝트의 폴더 이름과 맞춰 본다. 쓰기 비교는 새 명령 1,800개에서 프로젝트에 쓴 557개 가운데 main 216개, 아홉째 시도 2개를 알리지 않았고, 그 2개는 main 도 알리지 않는다.
- 2026-12-23 아홉째 닫기 리뷰도 둘째 기준을 반려했다. `~/{out,ws/project}` 처럼 빗금이 든 묶음과 `**` 를 폴더 이름 하나와만 맞춰 봐서, 두 칸 아래의 프로젝트에 쓰는 것을 알리지 않았다. 관문이 느슨해진 데는 없다고 리뷰어가 따로 확인했다. 열째 시도(e1b1a014)는 경로 전체를 프로젝트 폴더와 글자 차례로 맞춘다. 새 명령 1,800개에서 프로젝트에 쓴 554개 가운데 main 211개, 열째 시도 3개를 알리지 않았고 그 3개는 main 도 알리지 않는다. 관문 비교 3,600개에서 새로 통과하는 것은 없었다.
- 2026-12-24 열째 닫기 리뷰도 둘째 기준을 반려했다. 줄을 잇는 PowerShell 의 백틱 둘을 한 쌍으로 읽어 `.stage` 에 쓰는 것이 관문을 지났고, 서브셸 안의 `cd` 뒤에 `$PWD` 를 믿었고, `[[:lower:]]*` 를 중간에서 끊었고, 긴 스크립트를 읽는 시간이 열 배로 늘었다. 열한째 시도(a8d0b82a)가 넷을 고쳤다. 새 명령 1,800개에서 프로젝트에 쓴 595개 가운데 main 234개, 열한째 시도 0개를 알리지 않았다. 관문 비교 7,200개에서 새로 통과하는 4개는 모두 앞줄의 `cd` 로 폴더를 옮긴 뒤의 일이다. 400줄 스크립트를 읽는 시간은 main 0.8초, 지금 0.7초다.
- 2026-12-24 열한째 닫기 리뷰도 둘째 기준을 반려했다. `( cp a "$S/a.py" )` 처럼 닫는 괄호 앞을 띄우면 괄호를 마지막 파일로 읽어 진짜 대상을 놓쳤고, `sed -i ... $(grep -rl a .stage/...)` 가 승격 관문을 지났다. 열두째 시도(964cf09c)가 둘을 고쳤다. 새 명령 1,800개에서 프로젝트에 쓴 613개 가운데 main 248개, 열두째 시도 1개를 알리지 않았고 그 1개는 main 도 알리지 않는다. 관문 비교에서 새로 통과하는 216개 가운데 215개는 main 이 `)` 를 파일로 읽어서 막던 것이고, 괄호 없이 쓰면 main 도 통과시킨다. 나머지 1개는 `cd` 로 프로젝트를 나간 뒤의 일이다.
- 2026-12-24 열두째 닫기 리뷰도 둘째 기준을 반려했다. `( S=lib; cp a "$S/a.py" ) 2>/dev/null` 처럼 닫는 괄호 뒤에 출력 돌리기가 붙으면 대상을 놓쳤다. 열셋째 시도(915ee389)는 닫는 괄호에서 명령을 끝낸다. 새 명령 1,800개에서 프로젝트에 쓴 627개 가운데 main 257개, 열셋째 시도 1개를 알리지 않았고 그 1개는 main 도 알리지 않는다. 관문 비교 7,200개에서 새로 통과하는 것은 main 이 `)` 를 파일로 읽던 것과 프로젝트 밖의 일뿐이다.
- 2026-12-24 열셋째 닫기 리뷰도 둘째 기준을 반려했다. 셋째 뒤의 반려는 모두 새 읽기가 main 의 읽기를 대신하면서 main 이 잡던 것을 놓친 탓이었다. 열넷째 시도(0189161d)는 원칙을 바꿨다. 새 읽기는 더하기만 하고, main 이 읽던 대로도 함께 판정한다. 지어낸 명령 12,000개를 두 판에 넣어 main 은 알리고 새 판은 알리지 않는 389개를 뽑아 모두 bash 로 돌렸고, 프로젝트에 쓴 것은 없었다. 쓰기 비교 1,800개에서는 프로젝트에 쓴 596개 가운데 main 238개, 열넷째 시도 3개를 알리지 않았고 그 3개는 main 도 알리지 않는다. 관문 비교 7,200개에서 새로 통과하는 242개는 모두 main 이 `)` 를 파일로 읽어서 막던 것이다.
- 2026-12-24 열넷째 닫기 리뷰는 두 모양을 짚었다. 갈래 안에서만 값을 받아 비어 있을 수 있는 변수(`"${P}lib/a.py"`)와, 경로 가운데에서 읽지 못한 값이 아는 값에 가려진 변수다. 열다섯째 시도(5d02ed94)는 반드시 값을 받았다고 할 수 없는 변수를 빈 값으로도 읽고, 읽지 못한 값은 적힌 그대로도 남긴다. 갈래에서만 값을 주는 명령을 지어내는 생성기를 더해 32,000개를 두 판에 넣었다. main 은 알리고 새 판은 알리지 않는 399개를 모두 bash 로 돌렸고 프로젝트에 쓴 것은 없었다. 쓰기 비교 1,800개에서는 프로젝트에 쓴 1,000개 가운데 main 346개, 새 판 4개를 알리지 않았고 그 4개는 main 도 알리지 않는다. `T=$(mktemp -d); cp a "$T/"` 처럼 임시 폴더에 쓰는 흔한 명령은 이제 알리지 않는다.
- 2026-12-24 열다섯째 닫기 리뷰는 열다섯째 시도가 새로 만든 추측을 짚었다. `(S=/tmp/o/); echo x > "${S}lib/a.py"` 에서 main 이 알리던 것을 놓쳤고, 앞에 함수나 정규식이 있으면 밖에 쓰는 `$P.log` 를 새로 알렸다. 열여섯째 시도(31e7721a)는 main 의 규칙(명령 첫머리의 읽을 수 있는 대입)을 바닥에 두고 그 위에서 좁히기만 한다. 갈래를 잘못 읽어도 알림이 늘 수는 있고 main 이 알리던 것이 빠지지는 않는다. 리뷰가 쓴 모양들을 생성기에 넣어 20,000개를 더 견줬다. main 은 알리고 새 판은 알리지 않는 144개를 모두 bash 로 돌렸고 프로젝트에 쓴 것은 없었다.
- 2026-12-24 열여섯째 닫기 리뷰는 한 모양을 짚었다. 프로젝트 밖으로 나갔다가 `cd "$ROOT"` 나 `cd "$OLDPWD"` 로 돌아와 `"$PWD/lib/a.py"` 에 쓰면 알리지 않았다. main 은 `$PWD` 를 훅의 환경에서 읽어 알렸다. 견주는 도구가 훅에 프로젝트 밖의 `$PWD` 를 주고 있어서 보이지 않던 것이다. 열일곱째 시도(6b105b6f)는 돌아오는 `cd` 를 따라가고, 두 번째 `cd` 뒤의 `$PWD` 는 적힌 그대로 남긴다. 도구를 고치고 36,000개를 다시 견줬다. main 은 알리고 새 판은 알리지 않는 632개를 모두 bash 로 돌렸고, main 이 짚은 파일에 쓴 것은 없었다. 3개는 다른 프로젝트 파일에 썼는데 main 도 그 파일은 짚지 못한다. 쓰기 비교 1,200개에서는 프로젝트에 쓴 421개 가운데 main 116개, 새 판 0개를 알리지 않았다.
- 2026-12-24 열일곱째 시도를 리뷰하기 전에 Windows CI 가 실패했다. 그쪽 낱말 나누기는 따옴표를 남기므로 `cd "$R"` 로 돌아오는 것, `C:/x/$f.txt` 안의 변수, `for f in "$S"/*.py` 를 읽지 못했다. 고쳐서 71315041 로 올렸다. 훅 테스트와 비교 도구를 이제 Windows 방식으로도 이 기기에서 돌린다. 두 방식 모두 8,000개를 견줬고, main 이 짚은 파일에 실제로 썼는데 새 판이 알리지 않은 것은 없었다.
- 2026-12-24 열일곱째 시도는 닫기 리뷰를 두 번 받았고 둘 다 반려했다. 첫 리뷰는 `( cd /tmp/o && rm -rf build )` 를 `.stage` 전체 삭제로 잘못 막는 것과, `S=/tmp/o; S=lib export S; echo x > "$S/a.py"` 에서 main 이 알리던 것을 놓치는 것을 짚었다. 고친 판을 올리기 전에 같은 커밋을 한 번 더 리뷰하게 됐고, 그 리뷰는 이름이 `~` 인 프로젝트 폴더에 쓰는 것(`"$PWD/~/a.txt"`)을 놓친다고 짚었다. 둘째 리뷰의 판정은 닫기 도구에 넣지 않고 여기에 적는다. 열여덟째 시도(02952cf9)가 셋을 모두 고쳤다. 삭제 관문이 막지 말아야 할 명령을 견주는 도구가 없어서 만들었다. 지어낸 삭제 명령 10,000개를 실행하지 않고 두 판의 답만 견줬고, main 이 막던 것 가운데 풀린 것은 0개다. 새로 막는 것은 1,291개다. 그 가운데 글에 `.stage` 가 없는 12개는 프로젝트 폴더를 변수에 넣고 그 변수를 지우는 명령인데, 대부분은 순서를 모르니 막는 것이고 실제로는 지워지지 않는다. 나머지 1,279개는 하나씩 읽지 않았다.
- 2026-12-24 바로잡음: 위의 열일곱째 줄에 적은 36,000개와 632개는 마지막 고침 전에 돌린 것까지 센 수다. 마지막 코드로 돌린 것은 20,000개이고 알리지 않게 된 것은 435개다.
- 2026-12-24 열여덟째 시도의 닫기 리뷰는 놓치는 쓰기를 새로 찾지 못했다(이미 적어 둔 한계 하나만 다시 봤다). 대신 `for d in build dist; do rm -rf "$d/"; done` 를 `.stage` 삭제로 잘못 막고, 밖의 파일만 도는 반복문을 알린다고 짚어 반려했다. 열아홉째 시도(d7d718bb)는 반복문의 변수를 그 반복문 안에서는 비어 있지 않은 값으로 읽는다. 삭제 명령 10,000개의 답을 다시 견줬고 main 이 막던 것 가운데 풀린 것은 0개, 새로 막는 것은 1,019개다. 글에 `.stage` 가 없는 13개는 모두 프로젝트 폴더를 변수에 넣는 줄이 있다. 쓰기는 8,000개에서 알리지 않게 된 79개를 bash 로 돌렸고 프로젝트에 쓴 것은 없었다.
- 2026-12-24 바로잡음: 열여덟째 커밋(02952cf9)의 보고에 "서브셸 안의 다른 삭제 넷을 보는 테스트"를 넣었다고 적었는데 그 커밋에는 들어 있지 않았다. 그 테스트는 열아홉째 커밋에 일곱 개로 넣었고, 고치기 전 코드에서 실패하는 것을 확인했다.
- 2026-12-24 열아홉째 시도의 닫기 리뷰는 넷을 짚었다. 갈래 뒤의 `: "${OUT:=lib}"` 와, 비어 있을 수 있는 변수 뒤에 프로젝트 절대 경로가 붙은 쓰기를 놓쳤다. `(cd lib && find . -name '*.o' -delete)` 를 `.stage` 삭제로 잘못 막았다. 여러 폴더에 걸친 패턴을 도는 반복문에서 훅이 몇 초 걸렸다. 스무째 시도(c96ac93a)가 넷을 고쳤다. 괄호로 연 셸 안의 `cd` 는 그 안에서만 옮긴 것으로 읽는다. 그래서 `( cd lib; rm -rf .stage )` 는 이제 통과한다. lib/.stage 를 지우는 명령이고, main 도 괄호가 없으면 통과시킨다. 삭제 명령 10,000개에서 새로 통과하는 것은 71개이고, 괄호 안을 따로 판정하게 하면 main 도 71개를 모두 통과시킨다. 쓰기는 12,000개에서 알리지 않게 된 196개를 bash 로 돌렸고 프로젝트에 쓴 것은 없었다.
- 2026-12-24 스무째 시도의 닫기 리뷰는 괄호 안 셸의 `cd` 를 따라가던 방식이 새로 낸 구멍을 짚었다. `(cd /tmp/o && make) > build.log` 의 리다이렉트를 밖의 폴더에서 판정했고, 괄호가 겹치거나 따옴표 안에 괄호가 있으면 그 뒤의 명령까지 놓쳤다. 스물한째 시도(9f5f0491)는 그 방식을 걷어냈다. 괄호가 있는 명령을 괄호 없는 글 여럿으로 떼어 따로 판정한다. `a; (b; c) > d` 는 `a; : > d` 와 `a; b; c` 다. 삭제 명령 10,000개에서 새로 통과하는 55개는, 떼어 낸 글을 주면 main 도 모두 통과시킨다. 쓰기는 16,000개에서 알리지 않게 된 237개를 bash 로 돌렸고 프로젝트에 쓴 것은 없었다.
- 2026-12-24 스물한째 시도의 닫기 리뷰는 괄호를 떼는 규칙이 `case` 문의 홀로 닫는 괄호와, 몸이 괄호로 된 함수에서 틀린다고 짚었다. 괄호를 500겹 겹치면 훅이 오류로 끝나는 것도 찾았다. 스물두째 시도(7e3cdd70)는 `case` 나 함수가 있는 명령을 떼지 않고 전처럼 통째로 판정한다. 너무 깊이 겹친 명령도 그렇다. 쓰기 16,000개에서 알리지 않게 된 226개를 bash 로 돌렸고 프로젝트에 쓴 것은 없었다. 이 수는 마지막 한 줄(`<<<` 를 heredoc 으로 읽지 않기)을 넣기 전에 잰 것이고, 그 뒤에는 훅 테스트만 다시 돌렸다.


### Executor report at close — 2026-12-23

```
What changed: Twenty-second attempt. stage/hooks/stage_shell.py: a command that holds `case` or a function is judged whole, as before 9f5f0491, and so is one nested too deep to take apart; a here-string no longer counts as a heredoc; a cd to a pattern goes to the folders it matches now. stage/operations/hooks.md says so. test_stage_guard.py gains three inputs for the report and two for the delete gate.
Why: W-00000477's second criterion and the .stage gates, which the close review of the twenty-first attempt rejected.
Decisions made: Taking a command apart is only right when every subshell's end is certain, so anything that makes it uncertain sends the command to the reading main gives it, plus the readings this branch added. Over 10000 generated delete commands, read as text and never run, 50 are let through that main denied, all in a subshell of its own, and 822 are denied now that main let through; 10 of those hold no `.stage`, and all 10 assign the project's own folder to a variable. Sweep of 16000 commands for writes, with `case`, functions, and multi-line subshells added: main reports 226 that this version does not, and bash, run on each of the 226, wrote in the project for none. Write comparison over 600 commands: of 186 that wrote in the project main reports nothing for 53 and this version for 2; one is `${S%/}`, which main misses too, and the other was a here-string beside a subshell, which this commit then fixed. 64433 fuzz inputs raise nothing. These numbers are from the code before the here-string line; the hooks suite ran after it.
Work not done: What 6b105b6f, 71315041, and 9f5f0491 list. In a command with a `case` or a function, a subshell's cd is not followed, as on main, so an outside write there may be reported.
```

## Verification

- 환경은 `cloud` 다. 닫기 리뷰는 이 세션이 띄운 Claude 서브에이전트가 `review.reviewers.claude` 의 지시문으로 한다. 교차 venue 리뷰가 아니다. 이 컨테이너에는 agy 도 Codex 도 없고 `claude` CLI 도 로그인되어 있지 않다. `close_work.py` 에는 그 판정 파일을 넘기는 명령만 이번 닫기에 한해 주고 `settings.json` 은 커밋하지 않는다.
- 사용자 확인 — 2026-12-23 (DE-00000087, 메인 채팅이 전달): 사용자가 "병합하고 셋 다 둬" 라고 했다. 메인 채팅의 "195번을 병합하고 장치 셋을 다 둘까요, 게이트만 뺄까요?" 에 대한 답이다. 사용자가 그 전에 받은 것: 고친 것 두 묶음과 등록 관문의 구멍, 리눅스 시험 통과와 남은 CI, 병합하려면 닫기 리뷰를 한 번 더 돌린다는 것.

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)
- Reviewer traces at close 2026-12-23: ignored files written 17 (stage/hooks/__pycache__/stage_agent_tier.cpython-313.pyc, stage/hooks/__pycache__/stage_context.cpython-313.pyc, stage/hooks/__pycache__/stage_git.cpython-313.pyc, stage/hooks/__pycache__/stage_guard.cpython-313.pyc, stage/hooks/__pycache__/stage_memory_index.cpython-313.pyc, stage/hooks/__pycache__/stage_model_tiers.cpython-313.pyc, stage/hooks/__pycache__/stage_paths.cpython-313.pyc, stage/hooks/__pycache__/stage_record_paths.cpython-313.pyc, stage/hooks/__pycache__/stage_roadmap.cpython-313.pyc, stage/hooks/__pycache__/stage_roadmap_closure.cpython-313.pyc, +7 more)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)
- Reviewer traces at close 2026-12-23: ignored files written 3 (stage/hooks/__pycache__/stage_guard.cpython-313.pyc, stage/hooks/__pycache__/stage_shell.cpython-313.pyc, stage/hooks/tests/__pycache__/test_stage_guard.cpython-313.pyc)

- Review at close 2026-12-23 by claude-subagent: rejected (1 PASS ran, 2 FAIL ran)

- Checks at close 2026-12-23: 5 passed — `python3 -m unittest discover -s stage/hooks/tests -p test_stage_guard.py`; `python3 -m unittest discover -s stage/scripts/tests -p test_stage_record_ids.py`; `python3 -m unittest discover -s stage/scripts/tests -p test_stage_id_blocks.py`; `python3 stage/scripts/audit_stage.py --project-root .`; `python3 -m unittest discover -s stage/hooks/tests -q`
- Review at close 2026-12-23 by claude-subagent: approved (1 PASS ran, 2 PASS ran)
- Load at close 2026-12-23: attempts 23, review FAIL rounds 21, repeated findings unknown, driver rounds 0, driver failures 0 (timed out 0)
