"""evonest_init — Initialize a project for evolution."""

from __future__ import annotations

import asyncio

from evonest.server import mcp


@mcp.tool()
async def evonest_init(path: str, level: str = "standard") -> str:
    """Initialize the project's data root (.noory/evonest/) in a project directory.

    Creates config, progress, and backlog files, and has an agent draft identity.md. The answer says
    so when no agent could, and identity.md is the blank template.

    Args:
        path: Absolute path to the target project directory.
        level: Analysis depth preset — "quick" (haiku, fast), "standard" (sonnet, balanced),
               or "deep" (opus, thorough). Sets active_level in config.json.
    """
    from evonest.core.initializer import init_project

    return await asyncio.to_thread(init_project, path, level=level)
