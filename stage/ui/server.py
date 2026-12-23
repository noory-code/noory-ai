"""Dual-mode MCP App stdio server and `--web` local HTTP server for Stage UI."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse


UI_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = UI_DIR.parent
if str(UI_DIR) not in sys.path:
    sys.path.insert(0, str(UI_DIR))

import snapshot  # noqa: E402


APP_RESOURCE_URI = "ui://stage/board.html"
LOOPBACK_HOST_RE = re.compile(r"(?:localhost|127\.0\.0\.1|\[::1\])(?::[0-9]{1,5})?", re.IGNORECASE)
SUPPORTED_PROTOCOL_VERSION = "2025-03-26"


def _plugin_version() -> str:
    manifest = PLUGIN_ROOT / ".antigravity-plugin" / "plugin.json"
    if manifest.is_file():
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            if isinstance(data.get("version"), str) and data["version"]:
                return data["version"]
        except (OSError, json.JSONDecodeError):
            pass
    return "0.70.0"


def load_board_html() -> str:
    """Return the bundled Stage board HTML document (honoring `STAGE_UI_HTML` for iteration)."""

    override = os.environ.get("STAGE_UI_HTML", "").strip()
    html_path = Path(override) if override else UI_DIR / "board.html"
    return html_path.read_text(encoding="utf-8")


def _tool_definitions() -> list[dict[str, Any]]:
    return [
        {
            "name": "open_stage_board",
            "title": "Stage Board",
            "description": (
                "Open the interactive Stage Kanban, Waiting lane, Roadmap, Drawers, "
                "Archive, and Audit UI for the active workspace."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "project_root": {
                        "type": "string",
                        "description": "Optional workspace path containing .stage/.",
                    }
                },
                "additionalProperties": False,
            },
            "_meta": {
                "ui": {"resourceUri": APP_RESOURCE_URI},
                "com.google.antigravity/ui": {
                    "entrypoints": [
                        {"type": "aux_pane", "title": "Stage"},
                        {"type": "global", "title": "Stage"},
                    ]
                },
            },
        },
        {
            "name": "stage_get_snapshot",
            "title": "Get Stage Snapshot",
            "description": "Return the live .stage JSON snapshot for the Stage UI app.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "project_root": {
                        "type": "string",
                        "description": "Optional workspace path containing .stage/.",
                    }
                },
                "additionalProperties": False,
            },
            "_meta": {"ui": {"visibility": ["app"]}},
        },
        {
            "name": "stage_run_audit",
            "title": "Run Stage Audit",
            "description": "Run audit_stage.py on the workspace and return findings.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "project_root": {
                        "type": "string",
                        "description": "Optional workspace path containing .stage/.",
                    }
                },
                "additionalProperties": False,
            },
            "_meta": {"ui": {"visibility": ["app"]}},
        },
        {
            "name": "stage_read_record",
            "title": "Read Stage Record",
            "description": "Read a single Markdown or JSON record inside .stage/.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path inside .stage/ (relative to project root or absolute).",
                    },
                    "project_root": {
                        "type": "string",
                        "description": "Optional workspace path containing .stage/.",
                    },
                },
                "required": ["path"],
                "additionalProperties": False,
            },
            "_meta": {"ui": {"visibility": ["app"]}},
        },
    ]


class StageMcpServer:
    """Minimal JSON-RPC 2.0 MCP stdio handler with zero external dependencies."""

    def __init__(self, default_project_root: str | None = None) -> None:
        self.default_project_root = default_project_root
        self.client_roots: list[str] = []
        self.client_supports_roots = False

    def _resolve_root(self, arguments: dict[str, Any] | None) -> Path:
        explicit = None
        if isinstance(arguments, dict) and isinstance(arguments.get("project_root"), str):
            explicit = arguments["project_root"]
        elif self.default_project_root:
            explicit = self.default_project_root
        root = snapshot.find_project_root(explicit, self.client_roots)
        if root is None:
            raise ValueError("Unable to resolve a workspace directory")
        return root

    def _summarize_snapshot(self, data: dict[str, Any]) -> str:
        if not data.get("hasStage"):
            return f"Opened Stage Board for {data.get('projectRoot')} (no .stage directory found)."
        current = data["work"]["current"]
        open_cards = sum(1 for c in current if c["status"] in {"active", "blocked", "review"})
        waiting = sum(1 for c in current if c.get("waitingKind") or c["status"] == "blocked")
        questions = sum(1 for q in data["drawers"]["questions"] if q.get("isOpen"))
        milestones = sum(1 for m in data["roadmap"]["milestones"] if m.get("status") == "active")
        return (
            f"Stage Board ready for {data['projectName']}: "
            f"{open_cards} open card(s), {waiting} waiting, "
            f"{questions} open question(s), {milestones} active milestone(s)."
        )

    def _call_tool(self, name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
        args = arguments if isinstance(arguments, dict) else {}
        try:
            root = self._resolve_root(args)
            if name == "open_stage_board":
                data = snapshot.build_snapshot(root)
                return {
                    "content": [{"type": "text", "text": self._summarize_snapshot(data)}],
                    "structuredContent": data,
                    "isError": False,
                }
            if name == "stage_get_snapshot":
                data = snapshot.build_snapshot(root)
                return {
                    "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}],
                    "structuredContent": data,
                    "isError": False,
                }
            if name == "stage_run_audit":
                result = snapshot.run_audit(root)
                return {
                    "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}],
                    "structuredContent": result,
                    "isError": False,
                }
            if name == "stage_read_record":
                rel = str(args.get("path") or "")
                record = snapshot.read_stage_record(root, rel)
                return {
                    "content": [{"type": "text", "text": record["content"]}],
                    "structuredContent": record,
                    "isError": False,
                }
        except (OSError, ValueError) as exc:
            return {
                "content": [{"type": "text", "text": str(exc)}],
                "isError": True,
            }
        raise KeyError(name)

    def handle_message(self, message: dict[str, Any]) -> list[dict[str, Any]]:
        """Process one decoded JSON-RPC message and return outbound messages."""

        method = message.get("method")
        if method is None:
            if message.get("id") == "stage-roots-1":
                result = message.get("result") or {}
                roots = result.get("roots")
                if isinstance(roots, list):
                    self.client_roots = [
                        str(entry["uri"])
                        for entry in roots
                        if isinstance(entry, dict) and entry.get("uri")
                    ]
            return []

        msg_id = message.get("id")
        params = message.get("params") or {}

        if msg_id is None:
            if method == "notifications/initialized" and self.client_supports_roots:
                return [
                    {
                        "jsonrpc": "2.0",
                        "id": "stage-roots-1",
                        "method": "roots/list",
                        "params": {},
                    }
                ]
            if method == "notifications/roots/list_changed" and self.client_supports_roots:
                return [
                    {
                        "jsonrpc": "2.0",
                        "id": "stage-roots-1",
                        "method": "roots/list",
                        "params": {},
                    }
                ]
            return []

        def ok(result: Any) -> list[dict[str, Any]]:
            return [{"jsonrpc": "2.0", "id": msg_id, "result": result}]

        def err(code: int, msg: str) -> list[dict[str, Any]]:
            return [{"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": msg}}]

        if method == "initialize":
            caps = params.get("capabilities") if isinstance(params, dict) else {}
            self.client_supports_roots = isinstance(caps, dict) and "roots" in caps
            client_proto = params.get("protocolVersion") if isinstance(params, dict) else None
            return ok(
                {
                    "protocolVersion": client_proto or SUPPORTED_PROTOCOL_VERSION,
                    "capabilities": {
                        "tools": {},
                        "resources": {},
                    },
                    "serverInfo": {
                        "name": "stage-ui",
                        "version": _plugin_version(),
                    },
                }
            )
        if method == "ping":
            return ok({})
        if method == "tools/list":
            return ok({"tools": _tool_definitions()})
        if method == "tools/call":
            tool_name = params.get("name") if isinstance(params, dict) else None
            tool_args = params.get("arguments") if isinstance(params, dict) else None
            if not isinstance(tool_name, str):
                return err(-32602, "Tool name is required")
            try:
                return ok(self._call_tool(tool_name, tool_args))
            except KeyError:
                return err(-32601, f"Unknown tool: {tool_name}")
        if method == "resources/list":
            return ok(
                {
                    "resources": [
                        {
                            "uri": APP_RESOURCE_URI,
                            "name": "Stage Board App",
                            "description": "Self-contained HTML UI for Stage Kanban & Roadmap.",
                            "mimeType": "text/html;profile=mcp-app",
                            "_meta": {"ui": {"prefersBorder": False}},
                        }
                    ]
                }
            )
        if method == "resources/read":
            uri = params.get("uri") if isinstance(params, dict) else None
            if uri != APP_RESOURCE_URI:
                return err(-32002, f"Unknown resource URI: {uri}")
            try:
                html = load_board_html()
            except OSError as exc:
                return err(-32603, f"Unable to load UI HTML: {exc}")
            return ok(
                {
                    "contents": [
                        {
                            "uri": APP_RESOURCE_URI,
                            "mimeType": "text/html;profile=mcp-app",
                            "text": html,
                            "_meta": {"ui": {"prefersBorder": False}},
                        }
                    ]
                }
            )
        return err(-32601, f"Method not found: {method}")


def run_stdio_server(project_root: str | None = None) -> int:
    server = StageMcpServer(default_project_root=project_root)
    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer
    for raw_line in stdin:
        line = raw_line.decode("utf-8", errors="replace").strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            stdout.write((json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8"))
            stdout.flush()
            continue
        if not isinstance(message, dict):
            continue
        for outbound in server.handle_message(message):
            stdout.write((json.dumps(outbound, ensure_ascii=False) + "\n").encode("utf-8"))
            stdout.flush()
    return 0


def dispatch_web_get(
    raw_path: str,
    default_project_root: str | None = None,
) -> tuple[int, str, bytes]:
    """Handle one HTTP GET path for `--web` mode without socket side effects."""

    parsed = urlparse(raw_path)
    query = parse_qs(parsed.query)
    if parsed.path in {"/", "/index.html"}:
        try:
            body = load_board_html().encode("utf-8")
            return HTTPStatus.OK, "text/html; charset=utf-8", body
        except OSError as exc:
            body = json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")
            return HTTPStatus.INTERNAL_SERVER_ERROR, "application/json; charset=utf-8", body

    def resolve() -> Path:
        explicit = query.get("project_root", [None])[0] or default_project_root
        root = snapshot.find_project_root(explicit)
        if root is None:
            raise ValueError("Unable to resolve workspace directory")
        return root

    if parsed.path == "/api/snapshot":
        try:
            payload = snapshot.build_snapshot(resolve())
            return HTTPStatus.OK, "application/json; charset=utf-8", json.dumps(payload, ensure_ascii=False).encode("utf-8")
        except (OSError, ValueError) as exc:
            return HTTPStatus.BAD_REQUEST, "application/json; charset=utf-8", json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")

    if parsed.path == "/api/audit":
        try:
            payload = snapshot.run_audit(resolve())
            return HTTPStatus.OK, "application/json; charset=utf-8", json.dumps(payload, ensure_ascii=False).encode("utf-8")
        except (OSError, ValueError) as exc:
            return HTTPStatus.BAD_REQUEST, "application/json; charset=utf-8", json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")

    if parsed.path == "/api/record":
        rel = query.get("path", [""])[0]
        try:
            payload = snapshot.read_stage_record(resolve(), rel)
            return HTTPStatus.OK, "application/json; charset=utf-8", json.dumps(payload, ensure_ascii=False).encode("utf-8")
        except FileNotFoundError as exc:
            return HTTPStatus.NOT_FOUND, "application/json; charset=utf-8", json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")
        except (OSError, ValueError) as exc:
            return HTTPStatus.BAD_REQUEST, "application/json; charset=utf-8", json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")

    return HTTPStatus.NOT_FOUND, "application/json; charset=utf-8", json.dumps({"error": "Not found"}, ensure_ascii=False).encode("utf-8")


def web_request_refusal(path: str, host: str | None, fetch_site: str | None) -> str:
    """Why `--web` mode refuses this request, or "" when it is served.

    The API answers for any project path the user types into the board, so it answers only
    the board itself. The `Host` header must name this machine, which a page on another
    domain cannot send, and a browser must not report the call as coming from another site.
    The page at `/` holds no project data, so a link to it may be opened from anywhere.
    """

    if not LOOPBACK_HOST_RE.fullmatch((host or "").strip()):
        return "Stage UI answers only on localhost, 127.0.0.1, or [::1]"
    if urlparse(path).path.startswith("/api/") and (fetch_site or "none").strip().lower() not in {
        "same-origin",
        "none",
    }:
        return "Stage UI answers its API only to the board page"
    return ""


def create_web_server(
    host: str,
    port: int,
    default_project_root: str | None = None,
) -> ThreadingHTTPServer:
    """Create the local HTTP server serving `board.html` and JSON APIs."""

    class StageUiHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def do_GET(self) -> None:  # noqa: N802
            refusal = web_request_refusal(
                self.path, self.headers.get("Host"), self.headers.get("Sec-Fetch-Site")
            )
            if refusal:
                status = HTTPStatus.FORBIDDEN
                content_type = "application/json; charset=utf-8"
                body = json.dumps({"error": refusal}, ensure_ascii=False).encode("utf-8")
            else:
                status, content_type, body = dispatch_web_get(self.path, default_project_root)
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return ThreadingHTTPServer((host, port), StageUiHandler)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Stage UI MCP App & local web server.")
    parser.add_argument(
        "--project-root",
        default=None,
        help="Optional default project root containing .stage/.",
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Run a local HTTP server instead of stdio MCP mode.",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind host in --web mode. Requests are answered only when they name localhost, "
        "127.0.0.1, or [::1].",
    )
    parser.add_argument("--port", type=int, default=8765, help="Bind port in --web mode.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.web:
        httpd = create_web_server(args.host, args.port, default_project_root=args.project_root)
        actual_port = httpd.server_address[1]
        print(f"Stage UI web server listening on http://{args.host}:{actual_port}/", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            httpd.server_close()
        return 0
    return run_stdio_server(project_root=args.project_root)


if __name__ == "__main__":
    raise SystemExit(main())
