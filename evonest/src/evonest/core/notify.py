"""Cross-platform notification utility for evonest phase completion."""

from __future__ import annotations

import os
import platform
import subprocess

from evonest.core.programs import program


def notify(title: str, message: str) -> None:
    """Send a desktop notification. No-op if unsupported or unavailable.

    The text often comes from a model (a commit message), so it is handed over as data. Placed in
    the AppleScript or PowerShell source, a quote in it would end the string and run the rest.
    """
    system = platform.system()
    try:
        if system == "Darwin":
            subprocess.run(
                [
                    "osascript",
                    "-e",
                    "on run argv",
                    "-e",
                    "display notification (item 2 of argv) with title (item 1 of argv)",
                    "-e",
                    "end run",
                    title,
                    message,
                ],
                timeout=3,
                stdin=subprocess.DEVNULL,
                capture_output=True,
            )
        elif system == "Linux":
            subprocess.run(
                ["notify-send", "--", title, message],
                timeout=3,
                stdin=subprocess.DEVNULL,
                capture_output=True,
            )
        elif system == "Windows":
            # PowerShell toast notification (built-in, no extra packages)
            ps_script = (
                "[Windows.UI.Notifications.ToastNotificationManager, "
                "Windows.UI.Notifications, ContentType = WindowsRuntime] > $null; "
                "$template = [Windows.UI.Notifications.ToastNotificationManager]::"
                "GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::"
                "ToastText02); "
                "$textNodes = $template.GetElementsByTagName('text'); "
                "$textNodes.Item(0).AppendChild("
                "$template.CreateTextNode($env:EVONEST_NOTIFY_TITLE)) > $null; "
                "$textNodes.Item(1).AppendChild("
                "$template.CreateTextNode($env:EVONEST_NOTIFY_MESSAGE)) > $null; "
                "$toast = [Windows.UI.Notifications.ToastNotification]::new($template); "
                "[Windows.UI.Notifications.ToastNotificationManager]::"
                "CreateToastNotifier('Evonest').Show($toast)"
            )
            subprocess.run(
                [program("powershell"), "-Command", ps_script],
                env={
                    **os.environ,
                    "EVONEST_NOTIFY_TITLE": title,
                    "EVONEST_NOTIFY_MESSAGE": message,
                },
                timeout=5,
                stdin=subprocess.DEVNULL,
                capture_output=True,
            )
    except Exception:
        pass  # never crash the main flow
