"""Tests for core/notify.py — notification text is data, never script source."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from evonest.core.notify import notify

TITLE = 'Evonest [it\'s "mine"]'
MESSAGE = """fix: don't" & (do shell script "id") & "'); id; ('"""


@pytest.mark.parametrize("system", ["Darwin", "Windows"])
def test_text_with_quotes_stays_out_of_the_script(system: str) -> None:
    with patch("platform.system", return_value=system), patch("subprocess.run") as mock_run:
        notify(TITLE, MESSAGE)

    cmd = mock_run.call_args[0][0]
    env = mock_run.call_args[1].get("env") or {}
    if system == "Darwin":
        assert cmd[-2:] == [TITLE, MESSAGE]
        script = " ".join(cmd[:-2])
    else:
        script = " ".join(cmd)
        assert env["EVONEST_NOTIFY_TITLE"] == TITLE
        assert env["EVONEST_NOTIFY_MESSAGE"] == MESSAGE
    assert "fix:" not in script
    assert "mine" not in script
