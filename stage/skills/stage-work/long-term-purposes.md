# A project that lists its long-term purposes

The `stage-work` skill applies with these changes:

- Ask which of the listed long-term purposes the work serves, and show their names. This is the
  answer to "the larger achievement it reaches". When none fits, the human decides whether to add
  one; never add a heading yourself.
- Pass `--serves "<name>"` and `--next-action "<the first thing to do>"`. A planned card can leave the
  next action out; write it in the card before `start_work.py`. With `--maintenance`, leave
  `--serves` out; the card then has `## Next action` too, unlike other maintenance cards.
- Skip "Ask the milestone question for top-level work". `--milestone` and `--scale epic` are refused.
- Keep "Count affected places before drafting" and "Cover included outcomes with success criteria":
  show both tables during confirmation. The card itself has only `## Purpose`,
  `## Success criteria`, and `## Next action`, so put what they change into the success criteria.
- Add `## Verification`, `## Progress`, or `## Sessions` to the card when you write its first line.

The file's shape is in [SCHEMA_V5.md](../../docs/SCHEMA_V5.md) → `Long-term purposes`.
