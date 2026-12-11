# 카드 한 장에 쓰는 문서의 줄 수

M-00000005 의 완료 기준 첫 줄은 카드 한 장에 쓰는 문서가 2026-11-20 에 잰 값보다 줄었는지를 묻습니다.
이 파일은 2026-11-20 값을 어떻게 쟀는지와, 같은 방법으로 2026-12-11 에 잰 값을 적습니다.
양이 알맞은지는 사용자가 판정합니다. 판정은 아래 "사용자의 판정"에 있습니다.

## 나란히 놓은 값

| 잰 날 | 잰 카드 | 카드 수 | 카드 줄 수 (가장 작은 값~가장 큰 값) | 회고 줄 수 (가장 작은 값~가장 큰 값) |
|---|---|---|---|---|
| 2026-11-20 | 그날 보관 폴더의 마지막 열 장 (W-00000353~W-00000362) | 10장 | 132~254줄 (W-00000362, W-00000353) | 43~71줄 (R-00000355, R-00000356) |
| 2026-12-11 | 덜어내는 카드 네 장이 닫힌 뒤에 등록해서 닫은 카드 전부 (W-00000381~W-00000455) | 75장 | 55~147줄 (W-00000439, W-00000407) | 17~36줄 (R-00000439, R-00000420) |
| 2026-12-11 | 2026-11-20 과 똑같이 고른, 보관 폴더의 마지막 열 장 (W-00000443~W-00000455 가운데 맨 위 폴더) | 10장 | 64~86줄 (W-00000454, W-00000450) | 22~35줄 (R-00000452, R-00000443) |

75장 가운데 2026-11-20 의 가장 작은 값인 132줄 이상인 카드는 두 장입니다(W-00000386 132줄, W-00000407 147줄).
회고는 74개 모두 2026-11-20 의 가장 작은 값인 43줄보다 짧습니다.
75장 가운데 한 장(W-00000422, 62줄)은 거절되어 닫혔고 회고가 없습니다. 이 카드를 빼도 가장 작은 값은 55줄입니다.

## 사용자의 판정

사용자는 2026-12-11 에 PO 세션에서 이 양이 알맞다고 확인했습니다. PO 세션이 위 표를 보여 주고 "카드 한 장에 55~147줄, 회고 17~36줄이면 양이 알맞다고 보시나요?" 하고 물었고, 사용자가 "네, 알맞습니다" 하고 답했습니다. 이 답이 M-00000005 의 완료 기준 첫 줄의 뒷부분입니다.

## 카드 종류별 값

2026-11-20 의 열 장은 fix 6장, release 2장, chore 2장이었습니다. 종류가 다르면 본문 길이가 달라서
종류별로도 나눠 적습니다. 표의 종류는 카드의 `kind` 값입니다.

| 종류 | 2026-11-20 카드 수 | 2026-11-20 카드 줄 수 | 2026-11-20 회고 줄 수 | 2026-12-11 카드 수 | 2026-12-11 카드 줄 수 | 2026-12-11 회고 줄 수 |
|---|---|---|---|---|---|---|
| fix | 6장 | 154~254줄 (W-00000357, W-00000353) | 47~71줄 (R-00000353, R-00000356) | 13장 | 55~147줄 (W-00000439, W-00000407) | 17~33줄 (R-00000439, R-00000418) |
| release | 2장 | 132~182줄 (W-00000362, W-00000355) | 43~49줄 (R-00000355, R-00000362) | 5장 | 71~74줄 (W-00000449, W-00000443) | 26~35줄 (R-00000431, R-00000443) |
| chore | 2장 | 154~160줄 (W-00000361, W-00000360) | 46~47줄 (R-00000361, R-00000360) | 4장 | 64~82줄 (W-00000438, W-00000423) | 22~28줄 (R-00000452, R-00000423) |
| development | 없습니다 | | | 28장 | 65~132줄 (W-00000435, W-00000386) | 19~36줄 (R-00000434, R-00000420) |
| documentation | 없습니다 | | | 17장 | 68~98줄 (W-00000447, W-00000415) | 21~30줄 (R-00000397, R-00000442) |
| design | 없습니다 | | | 5장 | 86~116줄 (W-00000400, W-00000402) | 23~27줄 (R-00000402, R-00000414) |
| planning | 없습니다 | | | 2장 | 65~84줄 (W-00000433, W-00000399) | 19~23줄 (R-00000433, R-00000399) |
| qa | 없습니다 | | | 1장 | 123줄 (W-00000384) | 25줄 (R-00000384) |

fix 13장 가운데 한 장은 회고가 없어서 fix 의 회고는 12개입니다.

## 2026-11-20 값의 출처

저장소의 기록에는 값만 있고 잰 방법이 없습니다. `132~254` 를 적은 파일은 M-00000005 와 이 일을 맡은
카드 W-00000456 뿐입니다. DE-00000089 의 "2026-11-20 에 센 값" 표는 다른 것(칸마다 차지하는 비율, 빈 칸의 수)을
셉니다.

잰 명령은 그날 마일스톤을 만든 Claude Code 세션의 기록에 있습니다. 세션 번호는
`0c2e6057-da69-4e2d-a103-0bee0b8e3685` 이고, 이 기록은 사용자의 맥북에만 있어 저장소에서는 읽을 수 없습니다.
그 세션이 실행한 명령의 해당 부분은 아래와 같습니다.

```bash
for d in $(ls -d .stage/official/work/archive/items/W-000003[5-6]* | tail -10); do n=$(basename $d); w=$(cat $d/*.md $d 2>/dev/null | wc -l); r=$(wc -l < .stage/official/work/archive/retrospectives/R-${n#W-}.md 2>/dev/null); echo "$n card=$w retro=$r"; done
```

이 명령이 한 일은 세 가지입니다.

- 보관 폴더(`.stage/official/work/archive/items/`)의 맨 위 카드 폴더 가운데 번호가 가장 큰 열 개를 골랐습니다. 그날은 W-00000353~W-00000362 였습니다.
- 카드 폴더 바로 아래 `.md` 파일의 줄을 `wc -l` 로 세어 카드 줄 수로 삼았습니다. 맨 위 설정 칸과 닫을 때 붙은 줄도 함께 셉니다.
- 카드와 번호가 같은 회고 파일의 줄을 `wc -l` 로 세었습니다. 그 열 장은 모두 `retrospective_ref` 가 같은 번호의 회고를 가리킵니다.

그날의 출력은 W-00000353 254줄에서 W-00000362 132줄까지, 회고는 R-00000355 43줄에서 R-00000356 71줄까지였습니다.
마일스톤을 만든 커밋 `591b076a` 에서 아래 "재는 명령"의 첫 명령으로 다시 세면 같은 값이 나옵니다.

## 이번에 잰 방법

줄을 세는 방법은 2026-11-20 과 같습니다. 카드 폴더 바로 아래 `.md` 파일의 줄바꿈 문자 수가 카드 줄 수이고,
카드의 `retrospective_ref` 가 가리키는 회고 파일의 줄바꿈 문자 수가 회고 줄 수입니다. `wc -l` 이 세는 것과 같습니다.
잰 것은 보관된 뒤의 파일입니다. 작업 폴더가 아니라 커밋 `d1d44138` 에 든 파일을 읽었습니다.

카드를 고른 방법은 두 가지이고, 위 표에 줄을 따로 두었습니다.

- 카드 전부: 카드 폴더에 처음 파일을 더한 커밋이 W-00000371 을 보관한 커밋 `ee8eee7a` (2026-11-22 06:03 UTC)보다 늦은 카드입니다. 커밋 시각으로 비교했습니다. W-00000371 은 덜어내는 카드 네 장(W-00000368, W-00000369, W-00000370, W-00000371) 가운데 마지막으로 닫혔습니다. 75장이 여기에 듭니다.
- 마지막 열 장: 2026-11-20 의 명령처럼 맨 위 카드 폴더 가운데 번호가 가장 큰 열 개입니다.

2026-11-20 과 다른 점은 두 가지입니다.

- "카드 전부"는 에픽 폴더 안에 든 스토리 카드도 한 장으로 셉니다. 75장 가운데 15장이 그런 카드입니다. 2026-11-20 의 열 장에는 다른 카드 안에 든 카드가 없었습니다.
- 회고는 번호를 맞춰 찾지 않고 `retrospective_ref` 로 찾습니다. 2026-11-20 의 열 장에서는 두 방법이 같은 파일을 가리킵니다.

## 이 숫자가 말하지 않는 것

- 줄 수는 시간이 아닙니다. 문서를 쓰는 데 걸린 시간은 재지 않았습니다.
- 카드와 회고만 셌습니다. 카드 한 장이 닫힐 때까지 생기는 결정 기록, 목록 파일의 줄, 커밋 글, CHANGELOG 는 두 날 모두 세지 않았습니다.
- W-00000371 이 정한 회고의 칸(DE-00000093)이 양식에 들어간 때는 따로 확인하지 않았습니다. 회고 줄 수는 R-00000381 부터 17~36줄이고, 그 앞의 R-00000372~R-00000380 은 29~71줄입니다.
- 줄 하나의 길이는 세지 않았습니다. 긴 줄 하나와 짧은 줄 하나가 같은 한 줄입니다.

## 재는 명령

저장소의 맨 위 폴더에서 실행합니다. 스크립트는 git 에 든 파일만 읽으므로 어느 브랜치에서 실행해도 같은 값이 나옵니다.

```bash
python3 .stage/research/card-document-lines/measure.py --rev 591b076a --first 353 --last 362
python3 .stage/research/card-document-lines/measure.py --rev d1d44138 --registered-after ee8eee7a
python3 .stage/research/card-document-lines/measure.py --rev d1d44138 --first 443 --top-level-only
```

첫 명령은 2026-11-20 값을, 둘째는 75장의 값과 종류별 값을, 셋째는 마지막 열 장의 값을 출력합니다.
나중에 다시 잴 때는 `--rev` 에 그때의 커밋을 넣습니다.

## 카드별 값 (2026-12-11, 75장)

`closed as` 는 카드의 `terminal_disposition` 값입니다.

| card | level | kind | closed as | card lines | retrospective | retrospective lines |
|---|---|---|---|---|---|---|
| W-00000381 | story | fix | accepted | 93 | R-00000381 | 24 |
| W-00000382 | story | development | accepted | 95 | R-00000382 | 23 |
| W-00000383 | story | development | accepted | 80 | R-00000383 | 24 |
| W-00000384 | story | qa | accepted | 123 | R-00000384 | 25 |
| W-00000385 | story | design | accepted | 89 | R-00000385 | 26 |
| W-00000386 | story | development | accepted | 132 | R-00000386 | 27 |
| W-00000387 | story | development | accepted | 76 | R-00000387 | 22 |
| W-00000388 | story | development | accepted | 88 | R-00000388 | 24 |
| W-00000389 | story | documentation | accepted | 77 | R-00000389 | 23 |
| W-00000390 | story | development | accepted | 73 | R-00000390 | 21 |
| W-00000391 | story | fix | accepted | 80 | R-00000391 | 23 |
| W-00000392 | story | development | accepted | 80 | R-00000392 | 24 |
| W-00000393 | story | fix | accepted | 81 | R-00000393 | 22 |
| W-00000394 | story | fix | accepted | 80 | R-00000394 | 24 |
| W-00000395 | story | documentation | accepted | 75 | R-00000395 | 22 |
| W-00000396 | story | development | accepted | 77 | R-00000396 | 22 |
| W-00000397 | story | documentation | accepted | 83 | R-00000397 | 21 |
| W-00000398 | story | fix | accepted | 74 | R-00000398 | 23 |
| W-00000399 | story | planning | accepted | 84 | R-00000399 | 23 |
| W-00000400 | story | design | accepted | 86 | R-00000400 | 25 |
| W-00000401 | story | design | accepted | 89 | R-00000401 | 24 |
| W-00000402 | story | design | accepted | 116 | R-00000402 | 23 |
| W-00000403 | story | development | accepted | 91 | R-00000403 | 27 |
| W-00000404 | story | development | accepted | 90 | R-00000404 | 25 |
| W-00000405 | story | development | accepted | 91 | R-00000405 | 24 |
| W-00000406 | story | development | accepted | 95 | R-00000406 | 24 |
| W-00000407 | story | fix | accepted | 147 | R-00000407 | 32 |
| W-00000408 | story | development | accepted | 100 | R-00000408 | 26 |
| W-00000409 | story | development | accepted | 103 | R-00000409 | 27 |
| W-00000410 | story | development | accepted | 105 | R-00000410 | 27 |
| W-00000411 | epic | development | accepted | 82 | R-00000411 | 22 |
| W-00000412 | story | development | accepted | 95 | R-00000412 | 26 |
| W-00000413 | story | development | accepted | 101 | R-00000413 | 26 |
| W-00000414 | story | design | accepted | 102 | R-00000414 | 27 |
| W-00000415 | story | documentation | accepted | 98 | R-00000415 | 24 |
| W-00000416 | story | development | accepted | 102 | R-00000416 | 30 |
| W-00000417 | story | development | accepted | 100 | R-00000417 | 24 |
| W-00000418 | story | fix | accepted | 92 | R-00000418 | 33 |
| W-00000419 | story | fix | accepted | 86 | R-00000419 | 31 |
| W-00000420 | story | development | accepted | 95 | R-00000420 | 36 |
| W-00000421 | story | development | accepted | 91 | R-00000421 | 29 |
| W-00000422 | story | fix | rejected | 62 | - | - |
| W-00000423 | story | chore | accepted | 82 | R-00000423 | 28 |
| W-00000424 | epic | documentation | accepted | 77 | R-00000424 | 22 |
| W-00000425 | story | documentation | accepted | 72 | R-00000425 | 21 |
| W-00000426 | story | documentation | accepted | 72 | R-00000426 | 21 |
| W-00000427 | story | documentation | accepted | 72 | R-00000427 | 21 |
| W-00000428 | story | documentation | accepted | 72 | R-00000428 | 21 |
| W-00000429 | story | documentation | accepted | 72 | R-00000429 | 21 |
| W-00000430 | story | documentation | accepted | 70 | R-00000430 | 23 |
| W-00000431 | story | release | accepted | 72 | R-00000431 | 26 |
| W-00000432 | story | fix | accepted | 99 | R-00000432 | 31 |
| W-00000433 | epic | planning | accepted | 65 | R-00000433 | 19 |
| W-00000434 | story | development | accepted | 66 | R-00000434 | 19 |
| W-00000435 | story | development | accepted | 65 | R-00000435 | 19 |
| W-00000436 | story | development | accepted | 66 | R-00000436 | 19 |
| W-00000437 | story | development | accepted | 66 | R-00000437 | 19 |
| W-00000438 | story | chore | accepted | 64 | R-00000438 | 26 |
| W-00000439 | story | fix | accepted | 55 | R-00000439 | 17 |
| W-00000440 | story | development | accepted | 66 | R-00000440 | 20 |
| W-00000441 | story | development | accepted | 66 | R-00000441 | 19 |
| W-00000442 | story | documentation | accepted | 90 | R-00000442 | 30 |
| W-00000443 | story | release | accepted | 74 | R-00000443 | 35 |
| W-00000444 | story | chore | accepted | 74 | R-00000444 | 23 |
| W-00000445 | epic | documentation | accepted | 83 | R-00000445 | 26 |
| W-00000446 | story | documentation | accepted | 71 | R-00000446 | 24 |
| W-00000447 | story | documentation | accepted | 68 | R-00000447 | 22 |
| W-00000448 | story | documentation | accepted | 72 | R-00000448 | 27 |
| W-00000449 | story | release | accepted | 71 | R-00000449 | 28 |
| W-00000450 | story | fix | accepted | 86 | R-00000450 | 29 |
| W-00000451 | story | release | accepted | 71 | R-00000451 | 31 |
| W-00000452 | story | chore | accepted | 71 | R-00000452 | 22 |
| W-00000453 | story | documentation | accepted | 83 | R-00000453 | 26 |
| W-00000454 | story | fix | accepted | 64 | R-00000454 | 28 |
| W-00000455 | story | release | accepted | 72 | R-00000455 | 28 |
