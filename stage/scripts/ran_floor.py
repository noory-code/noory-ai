"""The `ran` floor of a review at close (DE-00000111).

A card that stores a check command beyond the project's record checks closes only when the
reviewer judged at least one criterion by running something (`method: ran`). Without the floor,
a reviewer that could not run anything and wrote `read` instead of `unable` approves the work.

```yaml
floor_applies_when:
  - the verdict approves the work
  - the card's `acceptance` holds a command that is not in `review.ran_floor_exempt_checks`
    (both compared after whitespace is collapsed)
floor_holds_when:
  - at least one criterion has method `ran`
  - or every criterion has method `read` and each reason names a line kind of
    "A check recorded on the card" (`- Checked`, `- User verdict`, `- Observed`)
unchanged:
  - a card with no stored `acceptance`, or only exempt commands
  - a verdict that already rejects the work
```

`operations/review.md`, "The `ran` floor", owns the rule; this module only computes it.
"""

from __future__ import annotations

from typing import Any, Iterable

EXEMPT_CHECKS_KEY = "ran_floor_exempt_checks"
# The line kinds of `operations/review.md`, "A check recorded on the card". Its reviewer rules
# already require a reason to name the line's kind.
RECORDED_LINE_KINDS = ("- Checked", "- User verdict", "- Observed")


def normalize_command(command: str) -> str:
    """The command with every run of whitespace collapsed to one space and the ends trimmed."""

    return " ".join(command.split())


def exempt_checks(review: dict[str, Any]) -> tuple[frozenset[str] | None, str]:
    """The normalized `review.ran_floor_exempt_checks`, or (None, error) when malformed.

    An absent key exempts nothing: every stored check then puts the card under the floor.
    """

    if EXEMPT_CHECKS_KEY not in review:
        return frozenset(), ""
    raw = review[EXEMPT_CHECKS_KEY]
    if not isinstance(raw, list):
        return None, f"review.{EXEMPT_CHECKS_KEY} must be an array of command strings"
    commands: set[str] = set()
    for value in raw:
        if not isinstance(value, str) or not value.strip():
            return None, (
                f"review.{EXEMPT_CHECKS_KEY} entries must be non-empty command strings"
            )
        commands.add(normalize_command(value))
    return frozenset(commands), ""


def floor_checks(acceptance: Iterable[str], exempt: frozenset[str]) -> list[str]:
    """The card's stored checks that put it under the floor, in their order."""

    return [command for command in acceptance if normalize_command(command) not in exempt]


def _rests_on_recorded_checks(criteria: list[dict[str, object]]) -> bool:
    return all(
        entry["method"] == "read"
        and any(kind in str(entry["reason"]) for kind in RECORDED_LINE_KINDS)
        for entry in criteria
    )


def floor_error(
    verdict: dict[str, object], acceptance: Iterable[str], exempt: frozenset[str]
) -> str:
    """Why an approving verdict does not meet the floor, or "" when it does or need not."""

    if verdict.get("approved") is not True:
        return ""
    checks = floor_checks(acceptance, exempt)
    if not checks:
        return ""
    criteria = verdict["criteria"]
    assert isinstance(criteria, list)
    if any(entry["method"] == "ran" for entry in criteria):
        return ""
    if _rests_on_recorded_checks(criteria):
        return ""
    return (
        "review verdict approved the work item, but the reviewer judged no criterion with "
        "method `ran` although the card stores check command(s) outside "
        f"review.{EXEMPT_CHECKS_KEY}: {'; '.join(checks)} (DE-00000111; "
        "operations/review.md, \"The `ran` floor\")"
    )
