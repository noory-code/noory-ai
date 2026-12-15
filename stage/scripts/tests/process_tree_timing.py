"""Bound and time run_bounded's timeout path in the process-tree tests (W-00000468, DE-00000119).

The tests that check a time limit ends a whole process tree failed now and then on Windows CI, and
the logs could not tell where the time went: a slow `taskkill`, or a descendant that escaped it and
held the output pipes until the drain gave up. `timed_tree_kill` records both phases so a failure
message says which one it was.

The bound stays fixed: the limit plus `DRAIN_SECONDS`, read from the module `run_bounded` runs in.
The measured times only go into the message; a bound that grew with them would pass however slow
the kill was.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any
from unittest import mock

# Slack between the bound and the marker a surviving descendant writes, and between that marker
# and the moment the test looks for it.
MARGIN_SECONDS = 0.5
# Timer resolution on Windows is about 15 ms, so a drain that waited out its limit can measure
# slightly under it.
TIMER_SLACK_SECONDS = 0.05


def drain_seconds(run_bounded: Callable[..., Any]) -> float:
    """`DRAIN_SECONDS` of the stage_process module that `run_bounded` came from."""
    return float(run_bounded.__globals__["DRAIN_SECONDS"])


def elapsed_bound(run_bounded: Callable[..., Any], limit: float) -> float:
    """The latest a timed-out call may return: the limit, then a full drain after the kill."""
    return limit + drain_seconds(run_bounded)


def marker_delay(run_bounded: Callable[..., Any], limit: float) -> float:
    """How long a descendant sleeps before writing its marker.

    Later than `elapsed_bound`, so a kill that lands within the bound always comes before the
    marker, and a call that waits for the descendant (W-00000381) exceeds the bound.
    """
    return elapsed_bound(run_bounded, limit) + MARGIN_SECONDS


def marker_check_time(run_bounded: Callable[..., Any], limit: float) -> float:
    """Seconds after the call starts when the test looks for the marker.

    A descendant started before the limit writes its marker by limit + `marker_delay` if it
    survived, so looking after that sees every survivor.
    """
    return limit + marker_delay(run_bounded, limit) + MARGIN_SECONDS


@contextmanager
def timed_tree_kill(run_bounded: Callable[..., Any]) -> Iterator[dict[str, float]]:
    """Record how long run_bounded's tree kill and drain take while the block runs.

    Only calls made in this process are timed; a run_bounded inside a child process is not.
    """
    module_globals = run_bounded.__globals__
    kill = module_globals["kill_process_tree"]
    drain = module_globals["_drain"]
    timings: dict[str, float] = {}

    def timed_kill(proc: Any) -> None:
        started = time.monotonic()
        try:
            kill(proc)
        finally:
            timings["kill"] = timings.get("kill", 0.0) + time.monotonic() - started

    def timed_drain(proc: Any) -> Any:
        started = time.monotonic()
        try:
            return drain(proc)
        finally:
            timings["drain"] = timings.get("drain", 0.0) + time.monotonic() - started

    with mock.patch.dict(module_globals, {"kill_process_tree": timed_kill, "_drain": timed_drain}):
        yield timings


def describe(
    run_bounded: Callable[..., Any], limit: float, elapsed: float, timings: dict[str, float]
) -> str:
    """One line for a failure message: where the time after the limit went."""
    drain_limit = drain_seconds(run_bounded)
    kill = timings.get("kill")
    drain = timings.get("drain")
    drain_timed_out = drain is not None and drain >= drain_limit - TIMER_SLACK_SECONDS
    return (
        f"limit {limit}s, elapsed {elapsed:.3f}s (bound {elapsed_bound(run_bounded, limit)}s); "
        f"kill_process_tree {'not called' if kill is None else f'{kill:.3f}s'}; "
        f"drain {'not called' if drain is None else f'{drain:.3f}s'} "
        f"of {drain_limit}s, timed out: {'yes' if drain_timed_out else 'no'}"
    )
