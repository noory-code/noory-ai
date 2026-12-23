"""Background subprocess entry point for evonest operations.

Called by MCP tools via subprocess.Popen so long-running operations
(analyze / evolve / improve) run detached from the MCP server process.

Usage:
    python -m evonest._runner analyze <project> [--persona-id X] [--group G]
                                                 [--adversarial-id A] [--level L]
                                                 [--observe-mode M] [--all-personas]
    python -m evonest._runner evolve  <project> [--cycles N] [--no-meta] [--no-scout]
                                                 [--cautious] [--resume] [--level L] ...
    python -m evonest._runner improve <project> [--proposal-id P]
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

from evonest.core.data_root import has_data_root
from evonest.core.lock import LockHeldError, process_lock
from evonest.core.process_manager import stop_on_signals
from evonest.core.state import ProjectState


def _setup_logging(log_path: Path) -> None:
    """Configure root evonest logger to write to log_path (overwrite each run)."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)-8s %(message)s"))
    root = logging.getLogger("evonest")
    root.setLevel(logging.DEBUG)
    root.handlers.clear()
    root.addHandler(handler)
    # Also print to stderr so the spawning process can redirect if needed
    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setFormatter(logging.Formatter("%(levelname)-8s %(message)s"))
    root.addHandler(stderr_handler)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="evonest._runner")
    sub = parser.add_subparsers(dest="command", required=True)

    # analyze
    p_analyze = sub.add_parser("analyze")
    p_analyze.add_argument("project")
    p_analyze.add_argument("--persona-id")
    p_analyze.add_argument("--adversarial-id")
    p_analyze.add_argument("--group")
    p_analyze.add_argument("--all-personas", action="store_true")
    p_analyze.add_argument("--observe-mode")
    p_analyze.add_argument("--level")

    # evolve
    p_evolve = sub.add_parser("evolve")
    p_evolve.add_argument("project")
    p_evolve.add_argument("--cycles", type=int)
    p_evolve.add_argument("--no-meta", action="store_true")
    p_evolve.add_argument("--no-scout", action="store_true")
    p_evolve.add_argument("--observe-mode")
    p_evolve.add_argument("--persona-id")
    p_evolve.add_argument("--adversarial-id")
    p_evolve.add_argument("--group")
    p_evolve.add_argument("--all-personas", action="store_true")
    p_evolve.add_argument("--cautious", action="store_true")
    p_evolve.add_argument("--level")
    p_evolve.add_argument("--resume", action="store_true")

    # improve
    p_improve = sub.add_parser("improve")
    p_improve.add_argument("project")
    p_improve.add_argument("--proposal-id")

    return parser


async def _run(args: argparse.Namespace) -> str:
    if args.command == "analyze":
        from evonest.core.orchestrator import run_analyze

        return await run_analyze(
            project=args.project,
            persona_id=args.persona_id,
            adversarial_id=args.adversarial_id,
            group=args.group,
            all_personas=args.all_personas,
            observe_mode=args.observe_mode,
            level=args.level,
        )

    if args.command == "evolve":
        from evonest.core.orchestrator import run_cycles

        return await run_cycles(
            project=args.project,
            cycles=args.cycles,
            no_meta=args.no_meta,
            no_scout=args.no_scout,
            observe_mode=args.observe_mode,
            persona_id=args.persona_id,
            adversarial_id=args.adversarial_id,
            group=args.group,
            all_personas=args.all_personas,
            cautious=args.cautious,
            level=args.level,
            resume=True if args.resume else None,
        )

    if args.command == "improve":
        from evonest.core.improve import run_improve

        return await run_improve(
            project=args.project,
            proposal_id=args.proposal_id,
        )

    raise ValueError(f"Unknown command: {args.command}")


# How the engine words a run that ended without an exception and without success.
_FAILURE_PREFIXES = ("Error:", "Improve failed", "Cautious evolve FAILED")


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    project = Path(args.project)
    if not has_data_root(project):
        # Opening the log below would create the data root and make the directory look initialized.
        print(f"Project not initialized. Run: evonest init {project}", file=sys.stderr)
        sys.exit(1)
    stop_on_signals()
    state = ProjectState(project)
    try:
        # Before the log is opened: opening it empties the log of a run that is still going.
        with process_lock(state.lock_path):
            _run_logged(args, project, state.root / "logs" / "current.log")
    except LockHeldError as exc:
        print(f"evonest {args.command} failed: {exc}", file=sys.stderr)
        sys.exit(1)


def _run_logged(args: argparse.Namespace, project: Path, log_path: Path) -> None:
    """Run the command, report it in the log, and exit with 1 when it raised."""
    _setup_logging(log_path)

    logger = logging.getLogger("evonest")
    proj_name = project.name
    logger.info("evonest %s started for %s", args.command, proj_name)

    from evonest.core.notify import notify

    try:
        result = asyncio.run(_run(args))
        logger.info("evonest %s completed:\n%s", args.command, result)
        mark = "❌" if result.startswith(_FAILURE_PREFIXES) else "✅"
        notify(f"Evonest [{proj_name}] — {args.command} {mark}", result[:100])
    except (KeyboardInterrupt, SystemExit):
        logger.error(
            "evonest %s was stopped. Unfinished edits were taken out of the working "
            "tree, and changes you had before the run were put back.",
            args.command,
        )
        raise
    except Exception as exc:
        # Collect execution context
        context_parts = [
            f"command: {args.command}",
            f"project: {project.absolute()}",
            f"project_name: {proj_name}",
        ]

        # Additional context per command
        if hasattr(args, "persona_id") and args.persona_id:
            context_parts.append(f"persona_id: {args.persona_id}")
        if hasattr(args, "adversarial_id") and args.adversarial_id:
            context_parts.append(f"adversarial_id: {args.adversarial_id}")
        if hasattr(args, "group") and args.group:
            context_parts.append(f"group: {args.group}")
        if hasattr(args, "level") and args.level:
            context_parts.append(f"analysis_level: {args.level}")
        if hasattr(args, "observe_mode") and args.observe_mode:
            context_parts.append(f"observation_mode: {args.observe_mode}")
        if hasattr(args, "cycles") and args.cycles:
            context_parts.append(f"cycle: {args.cycles}")
        if hasattr(args, "proposal_id") and args.proposal_id:
            context_parts.append(f"proposal_id: {args.proposal_id}")

        context_str = "\n  ".join(context_parts)
        error_msg = f"{exc}\n\nexecution context:\n  {context_str}"

        logger.error("evonest %s failed: %s", args.command, error_msg, exc_info=True)
        notify(f"Evonest [{proj_name}] — {args.command} ❌", str(exc)[:100])
        sys.exit(1)


if __name__ == "__main__":
    main()
