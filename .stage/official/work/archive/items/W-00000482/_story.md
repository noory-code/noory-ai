---
id: W-00000482
title: 훅이 헛걸음과 반복 글을 만들던 자리를 덜어낸다
kind: development
venue: claude
environment: local-no-codex
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/hooks/tests -q"
status: archived
terminal_disposition: accepted
verification: passed
retrospective: completed
retrospective_ref: R-00000482
promotion: deferred
review: passed
scope: stage/hooks/,stage/scripts/,stage/operations/,stage/docs/,stage/skills/,stage/README.md,stage/CHANGELOG.md,.stage/decisions/,.stage/operations/session-hooks.md
promotes:
decision_refs: DE-00000127
---

# W-00000482 훅이 헛걸음과 반복 글을 만들던 자리를 덜어낸다

## Purpose

훅의 거절과 안내가 실제로 잘못을 막을 때만 나오게 해서, 세션이 읽기만 하는 코드나 프로젝트 밖의 파일 때문에 헛걸음하지 않고 같은 글을 거듭 읽지 않게 한다

## Actions

- 잘못 막던 모양을 시험으로 다시 만들고 두 관문을 고친다
- 인라인 코드 검사를 뺀다
- 카드 안내를 세션에 한 번으로 바꾼다
- 세션 시작 글을 정한 크기로 줄이고 목록을 명령으로 옮긴다
- 설명과 변경 기록을 맞춘다

## User value

막힌 명령을 다시 쓰는 일과 세션마다 같은 글에 드는 문맥이 줄어든다

## Scope

### Included

- 인라인 코드 검사, 등록 관문, 커밋 관문, 카드 안내, 세션 시작 글

### Excluded

- 승격 관문, 보관 관문, `.stage` 삭제 관문, 닫기 리뷰, 질문 게이트, 감사, 회고, `Stop` 요약, 클라우드 브리핑의 색인

## Risks

- 인라인 코드가 `.stage` 를 고치거나 지워도 막지 못한다(DE-00000127)
- 시작 글에 결정 제목이 없어서 세션이 목록을 열지 않으면 앞선 결정을 놓칠 수 있다

## Success criteria

- 인라인 코드, 프로젝트 밖과 다른 체크아웃에 쓰는 일이 카드가 없어도 거절되지 않고, 카드 없이 프로젝트 파일을 쓰거나 커밋하면 여전히 거절된다
- 카드 안내는 한 세션에서 카드마다 한 번, 그리고 그 카드의 목적이나 범위가 바뀐 뒤에만 나온다
- 세션 시작 글은 카드가 몇 장이든 코드에 정한 상한을 넘지 않고, 지금 가지의 카드와 전체 목록을 보는 길을 알려 준다

## Next action

없음

## Related truth


## Sessions


## Progress

- 훅, 시험, 설명을 고쳤다. 전체 훅 시험과 스크립트 시험을 돌렸다

## Verification

- Review 2027-01-01 by another vendor's model: changes requested, 7 findings, all confirmed.
  Findings 1-4, 6, and the pruning in 5 have a test that fails on the earlier code. The race in 5 and the Windows
  command in 7 were confirmed by reading only; neither was run.
  1. Accept: 프로젝트의 카드가 안쪽 체크아웃의 쓰기와 커밋까지 통과시켰다. 그 체크아웃의 카드만 본다.
  2. Accept: 실행되지 않았거나 실패한 `cd` 를 따라가 프로젝트의 커밋을 놓쳤다. 쓰기 대상이 쓰는 폴더 추적을 같이 쓴다.
  3. Accept: 다른 체크아웃을 가리키는 링크를 카드 없이 지울 수 있었다. 링크는 링크가 놓인 체크아웃에서 판정한다.
  4. Accept: 다른 저장소의 `git add` 가 프로젝트의 커밋을 막았다. git 명령을 체크아웃별로 모은다.
  5. Accept in part: 쓰는 세션의 기록은 정리에 지워지지 않는다. 동시에 부른 두 호출이 같은 카드의 글을 한 번씩 받는
     것은 그대로 둔다. 잠금보다 단순하고 해가 없다.
  6. Accept: 안쪽 체크아웃의 일에 그 카드의 안내가 나오지 않았다. 체크아웃마다 안내를 준다.
  7. Accept: Windows 에서는 목록 명령을 `python` 으로 적는다.
- Second review 2027-01-01 by the same vendor's model, of both cards' fixes: 12 of the 14 findings fixed, 2 in part, 1 new.
  Each fix below has a test that failed before it.
  1. New, accept: 하위 폴더에서 상대 경로로 `git add` 나 `git commit` 을 부르면 카드 없이 통과하거나 잘못 막혔다. 이
     작업 전의 코드에도 똑같이 있던 문제다. git 명령마다 실행 폴더를 함께 갖고, 경로를 그 폴더에서 푼다.
     `git commit .` 이 통과하던 것도 함께 막는다.
  2. Finding 5, accept: 서로 다른 카드의 기억을 동시에 쓰면 하나가 사라졌다. 카드마다 파일을 나눈다.
  3. Finding 6, accept: Antigravity 에서는 안쪽 체크아웃의 카드 안내가 나오지 않았다. 마지막으로 허용한 안쪽 체크아웃을
     적어 두고 다음 턴에 안내한다.
- Third review 2027-01-01 by the same vendor's model: the 3 fixes hold, 1 new finding, from the last commit.
  1. Accept: 확장자로 관리 대상을 정한 프로젝트에서 `git -C src add .` 이 카드 없이 통과했다. 훅이 바뀐 파일 대신 폴더를
     봤다. 커밋할 파일의 집합을 한 함수가 구하고, 경로는 git 이 직접 읽는다.
  - `hooks/tests/test_commit_files.py` 는 명령 285개를 진짜 git 으로 돌려, 커밋에 들어간 파일과 훅의 판정을 견준다. 직전
    커밋에서는 71개, 이 작업 전의 코드에서는 102개가 어긋났고 지금은 모두 맞는다. 폴더 이름, 지운 파일, 경로 없는
    `git add`, 하위 폴더의 패턴에서 어긋났다.
- Fourth review 2027-01-01 by the same vendor's model: nothing blocking, 3 findings.
  1. Accept: 훅이 부른 git 이 `.git/index` 를 새로 썼다. 훅이 git 을 읽기로 부르는 한 곳에서
     자동 갱신을 끄고, 수정 시각만 바뀐 파일은 내용을 견줘 뺀다.
  2. Accept: 경로를 적은 `git commit` 을 앞에서 추가한 다른 파일까지 보고 막았다. `--include` 가 아니면 그 경로만 본다.
     표 시험에 추가한 것과 커밋한 것이 다른 조합을 더해 명령이 432개가 됐다.
  3. Recorded as a limit: `src/*` 는 셸이 빼는 숨김 파일까지 센다. 막는 쪽으로만 틀리므로 설명에 적는다.
- CI on Windows with Python 3.9, 2027-01-01: 훅 시험 하나가 `*` 가 든 경로의 `Path.resolve` 에서 멈췄다. 시험 도우미에서 난
  것이지만 훅도 같은 일을 겪었다. `rm src/*/a.py` 가 카드 없이 통과했고(이 작업 전에도), 읽을 수 없는 변수가 든
  `git -C` 와 장기 목적 파일의 자리에서는 훅이 멈췄다(이 작업에서 생김). 경로를 푸는 일을 `real_path` 한 곳에 모으고,
  그 오류를 흉내 낸 시험을 더했다. Windows 에서는 CI 로만 확인한다.
- 실제 세션 셋(세 호스트)에서 써 본 뒤, 2027-01-01:
  1. Accept: Antigravity 는 열린 카드가 4장 이상이면 범위를 한 번도 주지 않고, 2~3장이면 상관없는 카드까지 주었다. 허용한
     호출이 바꿀 파일을 적어 두고 다음 차례에 그 파일의 카드만 준다. 아직 바꾼 것이 없으면 아무것도 주지 않는다. 다른 두
     호스트와 같은 규칙이고, 시작 글에 가지의 카드가 이미 있다.
  2. Accept: 안내가 없는 파일 `settings.json` 을 가리켰다. 메시지는 실제로 있는 파일의 이름을 적는다.
- Close review 2027-01-01 by another vendor's model: changes requested, 4 findings, all confirmed by a test that failed first.
  1. Accept: 풀 수 없는 글자 앞의 링크를 풀지 않아 `rm alias/*/a.py` 가 통과했다. 이 작업 전의 코드에도 있었다.
  2. Accept: `git.exe` 를 알아보지 않았다(이 작업 전에도). `--git-dir` 을 무시해 프로젝트 밖에서 부른 프로젝트 커밋을
     놓쳤다(이 작업에서 생김). `<폴더>/.git` 은 그 폴더의 커밋으로, 다른 값은 프로젝트의 커밋으로 본다. `--work-tree` 와
     환경 변수는 읽지 않는 한계로 적는다.
  3. Accept: git 이 알려 준 이름을 직접 풀다가 시작 훅이 멈췄다(이 작업에서 생김). 바깥에서 온 경로는 모두 `real_path` 로
     풀고, 직접 푸는 코드가 다시 생기면 시험이 실패한다.
  4. Accept: 설정이 길면 가지의 카드부터 빠졌다(이 작업에서 생김). 설정의 줄이 먼저 빠진다.
- CI on Windows, 2027-01-01: `test_commit_files.py` 가 30분 동안 끝나지 않았다. 표의 명령을 `cmd.exe` 로 돌렸고, 메모장 하나가
  닫히기를 기다렸다. 어느 명령이 그것을 열었는지는 명령을 읽어서는 찾지 못했다. 이제 Git 에 딸린 bash 로 돌리고, 명령마다
  시간 제한을 두어 걸리면 그 명령을 적고 실패한다. 변경의 종류마다 시험을 나눴다. Windows 에서는 CI 로만 확인한다.
- Second close review 2027-01-01 by the same vendor's model: 앞의 지적은 모두 풀렸고 1 finding. 시험이 먼저 실패했다.
  1. Accept: 열린 카드가 여럿일 때 어느 범위에도 없는 파일을 고치면 모든 카드의 글이 나왔고, 정작 그 카드의 일로 갔을 때는
     나오지 않았다. 세 호스트가 같은 함수를 쓰므로 모두 그랬다. 덮는 카드가 없으면 카드의 글 대신 한 줄만 준다. 열린 카드가
     한 장이면 그 일의 카드가 분명하므로 범위 밖의 파일에도 그 카드를 준다.
- 실제 세션에서 다시 써 본 뒤, 2027-01-01: 앞의 네 가지는 고쳐졌다. 아래 둘은 시험이 먼저 실패했다.
  1. Accept: 카드가 없어 막을 때의 글이 스크립트의 짧은 경로만 적어 다른 파일을 실행하게 했다. 지금 도는 플러그인의 전체
     경로로 된 명령을 적는다.
  2. Accept: 카드 파일을 고치면 범위와 상관없이 그 카드만 안내한다.
- Third close review 2027-01-01 by the same vendor's model: 1 finding, 바로 앞의 고침에서 생겼다. 시험이 먼저 실패했다.
  1. Accept: 활성 하위 작업이 여럿인 스토리의 파일을 고치면 하위 작업의 카드가 모두 나오고, 정작 그 작업으로 갔을 때는
     나오지 않았다. 카드 파일은 그 카드만의 것으로 보고, 하위 작업의 글은 주지도 적지도 않는다. 카드 나무, 드라이버가 고른
     카드, 고친 기록의 조합 16개를 표로 시험한다.
- CI on Windows, 2027-01-02: 멈춤은 없어졌고 훅 시험 두 종류가 실패했다. 까닭은 하나다. Windows 에서만 명령을 낱말로 나눌 때
  따옴표를 낱말에 남기고, 닫는 따옴표에서 낱말을 끊었다.
  1. `git add "*.py"` 의 따옴표가 git 에 그대로 넘어가 맞는 파일이 없었다(이 작업에서 생김). git 이 `*` 를 스스로 펼친 것은
     아니다. Git for Windows 는 `compat/mingw.c` 의 `_CRT_glob = 0` 으로 그것을 끈다.
  2. `git -C '<폴더>'$NAME commit` 에서 `$NAME` 을 git 의 하위 명령으로 읽어 커밋을 놓쳤다(이 작업 전에도).
  - 이제 어디서나 따옴표를 셸처럼 읽고, Windows 에서는 `\` 를 폴더 구분으로 남긴다. 맥에서 낱말 나누기만 Windows 의 것으로
    바꿔 돌리면 전의 코드에서 CI 와 같은 시험이 같은 경우에 실패하고, 지금은 모두 통과한다. Windows 자체는 CI 로만 확인한다.
- Review of that fix 2027-01-02 by another vendor's model: 1 blocking finding, 1 minor. 막는 지적은 시험이 먼저 실패했다.
  1. Accept: `cmd` 에서는 `'` 가 보통 글자라 `del O'Brien.py` 와 `git commit -m x && echo It's done` 이 나눌 수 없는 명령으로
     통과했다(바로 앞의 고침에서 생김). Windows 에서는 전의 읽기로도 한 번 더 판정한다. 닫히지 않은 따옴표는 보통 글자로 읽어
     빈 결과로 통과하지 않게 한다. `bash -c` 도 그런 따옴표 앞의 줄은 실행하므로 모든 플랫폼에서 같다(전부터 있던 틈).
  2. Recorded: `echo "git" "commit"` 을 커밋으로 본다. macOS 와 Linux 에서는 이 작업 전에도 그랬고, 막는 쪽으로만 틀린다.
  - 셸 셋, 명령 모양, 관문 넷의 표를 시험으로 두었다. 같은 꼴의 명령 102개를 이 작업 전의 코드, 낱말 나누기를 고치기 전의
    코드와 견줬고, 전에 막던 것이 통과하는 칸은 없다. `cmd` 에서 앞뒤 모두에 `'` 가 있는 쓰기와 삭제 셋은 전과 같이 통과한다.
- Close review of that fix 2027-01-02 by another vendor's model: PASS, no findings, at `8a3c8ea5`.
- CI 2027-01-02 at `8a3c8ea5`: Windows(Python 3.9, 3.12), macOS, Ubuntu 의 작업 31개가 모두 통과했다.
- Checked 2027-01-02, macOS 의 실제 Codex 세션(`codex exec`, 시험용 프로젝트, `8a3c8ea5`): 카드 없이 한 apply_patch, `printf >>`,
  `git add README.md && git commit`, `git add "*.py" && git commit` 이 모두 막혔고 커밋이 생기지 않았다. `.stage` 를 읽는 cat, grep,
  `python3 -c`, heredoc 은 통과했다. 카드 안내는 그 카드의 파일을 처음 고칠 때만 나왔다. 시작 글은 1,025자이고 가지의 카드와 목록
  명령이 있었다. held.
- Checked 2027-01-01, macOS 의 실제 Claude Code 와 Antigravity 세션(시험용 프로젝트, `3891957c`): 시작 글(977자, 979자), 카드
  안내, 카드 없을 때의 거절, 읽기 명령의 통과가 모두 됐다. held.
- 알려진 한계: 명령 안에 바로 적은 인라인 코드가 파일을 고치면 카드가 없어도 막지 못한다. 실제 Codex 세션이 한 번 그렇게 시도했다.

- Checks at close 2027-01-02: 2 passed — `python3 -m unittest discover -s stage/hooks/tests -q`; `python3 stage/scripts/audit_stage.py`
- Review at close 2027-01-02 by agy: approved (1 PASS ran, 2 PASS ran, 3 PASS ran)
- Load at close 2027-01-02: attempts 1, review FAIL rounds 0, repeated findings 0, driver rounds 0, driver failures 0 (timed out 0)
