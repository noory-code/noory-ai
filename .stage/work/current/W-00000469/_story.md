---
id: W-00000469
title: 계획 카드로 등재할 때 준 --review 를 카드에 적는다
kind: fix
maintenance: true
venue: claude
environment: cloud
milestone:
autonomous: false
acceptance:
  - "python3 -m unittest discover -s stage/scripts/tests -q"
status: active
verification: pending
retrospective: pending
retrospective_ref:
promotion: pending
review: pending
scope: stage/skills/stage-work/register_work.py,stage/scripts/tests/test_work_cards.py,stage/CHANGELOG.md
promotes:
decision_refs:
---

# W-00000469 계획 카드로 등재할 때 준 --review 를 카드에 적는다

## Purpose

register_work.py --backlog --review 로 등재하면 카드에 review: not_required 가 적혀, 나중에 시작한 코드 카드가 리뷰 없이 닫힐 수 있다(noory-workspace O-00000101, W-00000385 에서 확인).

## Actions

- `register_backlog_card` 의 `content_for` 가 `--review` 를 받으면 `review: pending` 을 적는다. `start_work.py` 는 카드에 적힌 것을 그대로 지니고 시작한다.
- 시험 `test_backlog_capture_records_review_when_asked`: 고치기 전 실패, 고친 뒤 통과. Stage 시험 1131+506 개 통과.

## Scope

### Included


### Excluded


## Success criteria

- register_work.py --backlog --review 로 만든 계획 카드에 review: pending 이 적히고, --review 없이 만든 계획 카드는 review: not_required 그대로다
- start_work.py 로 시작한 그 카드가 review: pending 을 지닌다

## Sessions


## Progress


## Verification
