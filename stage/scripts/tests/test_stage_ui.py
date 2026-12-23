"""Tests for the Stage UI snapshot builder, MCP stdio server, and `--web` server."""

from __future__ import annotations

import http.client
import json
import re
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock


UI_ROOT = Path(__file__).resolve().parents[2] / "ui"
if str(UI_ROOT) not in sys.path:
    sys.path.insert(0, str(UI_ROOT))

import server as stage_ui_server  # noqa: E402
import snapshot as stage_ui_snapshot  # noqa: E402


def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _make_sample_stage_project(root: Path) -> None:
    _write(
        root / ".stage" / "settings.json",
        json.dumps({"schema_version": 5, "language": "ko"}, indent=2) + "\n",
    )
    _write(
        root / ".stage" / "roadmap" / "themes" / "TH-00000001.md",
        "---\nid: TH-00000001\ndecision_refs:\n---\n\n# TH-00000001 Theme Title\n\n## Intent\n\nTheme intent line.\n",
    )
    _write(
        root / ".stage" / "decisions" / "pending" / "DE-00000010.md",
        "---\nid: DE-00000010\nstatus: decided\ntransition: pursuit\nroadmap_item: M-00000001\n---\n\n# DE-00000010 Pursue\n",
    )
    _write(
        root / ".stage" / "roadmap" / "milestones" / "M-00000001.md",
        "---\nid: M-00000001\ntheme: TH-00000001\ndecision_refs: DE-00000010\n---\n\n# M-00000001 First Milestone\n\n## Purpose\n\nMilestone purpose.\n\n## Period\n\n2026-11\n\n## Completion criteria\n\n- Criterion one\n- Criterion two\n",
    )
    _write(
        root / ".stage" / "work" / "current" / "W-00000001" / "_epic.md",
        "---\nid: W-00000001\ntitle: Sample Epic\nkind: planning\nvenue: claude\nmilestone: M-00000001\nstatus: active\nverification: pending\nretrospective: pending\nretrospective_ref:\npromotion: pending\nreview: pending\nscope: stage/\n---\n\n# W-00000001 Sample Epic\n\n## Purpose\n\nEpic purpose.\n",
    )
    _write(
        root / ".stage" / "work" / "current" / "W-00000001" / "W-00000002" / "_story.md",
        "---\nid: W-00000002\ntitle: Sample Story\nkind: development\nvenue: codex\nmilestone: M-00000001\nstatus: active\nverification: pending\nretrospective: pending\nretrospective_ref:\npromotion: pending\nreview: not_required\nscope: stage/ui/\n---\n\n# W-00000002 Sample Story\n\n## Purpose\n\nStory purpose.\n",
    )
    _write(
        root / ".stage" / "work" / "current" / "W-00000001" / "W-00000002" / "W-00000003.md",
        "---\nid: W-00000003\ntitle: Sample Action\nkind: development\nvenue: codex\nmilestone: M-00000001\nstatus: blocked\nverification: pending\nretrospective: pending\nretrospective_ref:\npromotion: pending\nreview: pending\nscope: stage/ui/\n---\n\n# W-00000003 Sample Action\n\n## Purpose\n\nAction purpose.\n\n## Source\n\nM-00000001 criterion #1\n\n## Dependencies\n\n- W-00000002\n",
    )
    _write(
        root / ".stage" / "work" / "planned" / "W-00000004" / "_story.md",
        "---\nid: W-00000004\ntitle: Planned Story\nkind: development\nvenue: agy\nmilestone: M-00000001\nstatus: ready\nscope: stage/ui/\n---\n\n# W-00000004 Planned Story\n\n## Purpose\n\nPlanned purpose.\n",
    )
    _write(
        root / ".stage" / "official" / "work" / "archive" / "items" / "W-00000000" / "_story.md",
        "---\nid: W-00000000\ntitle: Archived Story\nkind: development\nvenue: claude\nmilestone: M-00000001\nstatus: completed\nverification: passed\nretrospective: completed\nretrospective_ref: R-00000000\npromotion: not_applicable\nreview: not_required\nscope: stage/\n---\n\n# W-00000000 Archived Story\n\n## Purpose\n\nDone.\n",
    )
    _write(
        root / ".stage" / "state" / "questions" / "Q-00000001.md",
        "---\nid: Q-00000001\ntitle: Sample question\nwork_items: W-00000002\n---\n\n# Q-00000001 Sample question\n\n## Question\n\nWhich option?\n\n## Decision needed\n\n| 선택지 | 내용 |\n|---|---|\n| A | Keep safe |\n| B | Go fast |\n\n## Answer owner\n\nUser.\n\n## Status\n\n열림.\n",
    )
    _write(
        root / ".stage" / "state" / "observations" / "O-00000001.md",
        "---\nid: O-00000001\nopened: 2026-11-29\ntitle: Sample observation\nwork_items: W-00000002\n---\n\n# O-00000001 Sample observation\n\n## Observation\n\nObserved detail.\n",
    )
    _write(
        root / ".stage" / "state" / "rule-candidates.md",
        "---\nthrough: R-00000000\n---\n# Rule candidates\n\n- **Always test** (seen 1: R-00000000) — proposed: hold\n",
    )
    _write(
        root / ".stage" / "official" / "decisions" / "index.md",
        "| 결정 | 제목 | 상태 | 소유자 | 링크 |\n|---|---|---|---|---|\n| DE-00000001 | Init | promoted | User | [records/DE-00000001.md](records/DE-00000001.md) |\n",
    )


class StageUiSnapshotTest(unittest.TestCase):
    def test_snapshot_parses_hierarchy_roadmap_drawers_and_waiting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_sample_stage_project(root)
            snap = stage_ui_snapshot.build_snapshot(root)

            self.assertTrue(snap["hasStage"])
            self.assertEqual(snap["roadmap"]["themes"][0]["id"], "TH-00000001")
            milestone = snap["roadmap"]["milestones"][0]
            self.assertEqual(milestone["id"], "M-00000001")
            self.assertEqual(milestone["status"], "active")
            self.assertEqual(milestone["archivedCount"], 1)
            self.assertEqual(milestone["criteria"], ["Criterion one", "Criterion two"])

            by_id = {item["id"]: item for item in snap["work"]["current"]}
            self.assertEqual(by_id["W-00000001"]["scale"], "epic")
            self.assertEqual(by_id["W-00000002"]["scale"], "story")
            self.assertEqual(by_id["W-00000002"]["parent"], "W-00000001")
            self.assertEqual(by_id["W-00000002"]["waitingKind"], "question")
            self.assertEqual(by_id["W-00000002"]["waitingRef"], "Q-00000001")
            self.assertEqual(by_id["W-00000003"]["scale"], "action")
            self.assertEqual(by_id["W-00000003"]["waitingKind"], "blocked")
            self.assertEqual(by_id["W-00000003"]["source"], "M-00000001 criterion #1")
            self.assertEqual(by_id["W-00000003"]["dependencies"], ["W-00000002"])

            self.assertEqual(snap["work"]["planned"][0]["id"], "W-00000004")
            self.assertEqual(snap["work"]["archive"][0]["id"], "W-00000000")
            self.assertEqual(len(snap["drawers"]["questions"][0]["options"]), 2)
            self.assertEqual(snap["drawers"]["ruleCandidates"]["items"][0]["text"], "Always test")

    def test_read_stage_record_rejects_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_sample_stage_project(root)
            _write(root / "secret.txt", "nope")
            with self.assertRaises(ValueError):
                stage_ui_snapshot.read_stage_record(root, "../secret.txt")
            with self.assertRaises(ValueError):
                stage_ui_snapshot.read_stage_record(root, "secret.txt")
            ok = stage_ui_snapshot.read_stage_record(root, ".stage/state/questions/Q-00000001.md")
            self.assertIn("Sample question", ok["content"])


class StageUiServerTest(unittest.TestCase):
    def test_mcp_server_protocol_and_visibility(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_sample_stage_project(root)
            srv = stage_ui_server.StageMcpServer(default_project_root=str(root))

            init_resp = srv.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"capabilities": {"roots": {}}}})
            self.assertIn("tools", init_resp[0]["result"]["capabilities"])
            self.assertIn("resources", init_resp[0]["result"]["capabilities"])

            roots_req = srv.handle_message({"jsonrpc": "2.0", "method": "notifications/initialized"})
            self.assertEqual(roots_req[0]["method"], "roots/list")

            tools_resp = srv.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            tools = tools_resp[0]["result"]["tools"]
            model_visible = [
                t["name"]
                for t in tools
                if "app" not in ((t.get("_meta") or {}).get("ui") or {}).get("visibility", [])
                or "model" in ((t.get("_meta") or {}).get("ui") or {}).get("visibility", [])
            ]
            self.assertEqual(model_visible, ["open_stage_board"])
            open_tool = next(t for t in tools if t["name"] == "open_stage_board")
            self.assertEqual(open_tool["_meta"]["ui"]["resourceUri"], "ui://stage/board.html")
            entrypoints = [e["type"] for e in open_tool["_meta"]["com.google.antigravity/ui"]["entrypoints"]]
            self.assertEqual(entrypoints, ["aux_pane", "global"])

            res_list = srv.handle_message({"jsonrpc": "2.0", "id": 3, "method": "resources/list"})
            self.assertEqual(res_list[0]["result"]["resources"][0]["mimeType"], "text/html;profile=mcp-app")

            res_read = srv.handle_message({"jsonrpc": "2.0", "id": 4, "method": "resources/read", "params": {"uri": "ui://stage/board.html"}})
            self.assertEqual(res_read[0]["result"]["contents"][0]["mimeType"], "text/html;profile=mcp-app")
            self.assertIn("Stage Board", res_read[0]["result"]["contents"][0]["text"])

            call_open = srv.handle_message({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "open_stage_board", "arguments": {}}})
            self.assertFalse(call_open[0]["result"]["isError"])
            self.assertTrue(call_open[0]["result"]["structuredContent"]["hasStage"])

            call_snap = srv.handle_message({"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "stage_get_snapshot", "arguments": {}}})
            current_ids = {item["id"] for item in call_snap[0]["result"]["structuredContent"]["work"]["current"]}
            self.assertEqual(current_ids, {"W-00000001", "W-00000002", "W-00000003"})

            call_rec = srv.handle_message({"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "stage_read_record", "arguments": {"path": ".stage/state/observations/O-00000001.md"}}})
            self.assertIn("Observed detail", call_rec[0]["result"]["structuredContent"]["content"])

            with mock.patch.object(stage_ui_snapshot, "run_audit", return_value={"exitCode": 0, "errors": 0, "warnings": 0, "findings": []}):
                call_audit = srv.handle_message({"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "stage_run_audit", "arguments": {}}})
            self.assertEqual(call_audit[0]["result"]["structuredContent"]["errors"], 0)

    def test_web_server_serves_board_and_api(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_sample_stage_project(root)
            status, ctype, html_body = stage_ui_server.dispatch_web_get("/", default_project_root=str(root))
            self.assertEqual(status, 200)
            self.assertIn("text/html", ctype)
            self.assertIn("Stage Board", html_body.decode("utf-8"))

            status, ctype, snap_body = stage_ui_server.dispatch_web_get("/api/snapshot", default_project_root=str(root))
            self.assertEqual(status, 200)
            self.assertIn("application/json", ctype)
            data = json.loads(snap_body.decode("utf-8"))
            self.assertTrue(data["hasStage"])
            self.assertEqual(data["roadmap"]["milestones"][0]["id"], "M-00000001")

            status, _, rec_body = stage_ui_server.dispatch_web_get(
                "/api/record?path=.stage/state/questions/Q-00000001.md",
                default_project_root=str(root),
            )
            self.assertEqual(status, 200)
            self.assertIn("Sample question", json.loads(rec_body.decode("utf-8"))["content"])

            status, _, bad_body = stage_ui_server.dispatch_web_get(
                "/api/record?path=../secret.txt",
                default_project_root=str(root),
            )
            self.assertEqual(status, 400)
            self.assertIn("error", json.loads(bad_body.decode("utf-8")))

    def _get(self, port: int, path: str, headers: dict[str, str]) -> tuple[int, dict[str, object]]:
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            connection.putrequest("GET", path, skip_host=True)
            for name, value in headers.items():
                connection.putheader(name, value)
            connection.endheaders()
            response = connection.getresponse()
            body = response.read().decode("utf-8")
            is_json = "json" in (response.getheader("Content-Type") or "")
            return response.status, json.loads(body) if is_json else {}
        finally:
            connection.close()

    def test_web_server_answers_only_this_machine_and_its_own_page(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_sample_stage_project(root)
            httpd = stage_ui_server.create_web_server("127.0.0.1", 0, default_project_root=str(root))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            try:
                port = httpd.server_address[1]
                api = "/api/snapshot"
                for host in (f"localhost:{port}", f"127.0.0.1:{port}", f"[::1]:{port}", "LOCALHOST"):
                    with self.subTest(host=host):
                        self.assertEqual(200, self._get(port, api, {"Host": host})[0])
                        self.assertEqual(200, self._get(port, "/", {"Host": host})[0])
                for host in (
                    None,
                    "",
                    f"example.test:{port}",
                    f"localhost.example.test:{port}",
                    f"127.0.0.1.example.test:{port}",
                    f"0.0.0.0:{port}",
                ):
                    with self.subTest(host=host):
                        for path in (api, "/"):
                            status, body = self._get(port, path, {} if host is None else {"Host": host})
                            self.assertEqual(403, status)
                            self.assertEqual(["error"], list(body))

                local = {"Host": f"localhost:{port}"}
                for site, expected in (
                    ("same-origin", 200),
                    ("none", 200),
                    ("same-site", 403),
                    ("cross-site", 403),
                ):
                    with self.subTest(site=site):
                        headers = {**local, "Sec-Fetch-Site": site}
                        self.assertEqual(expected, self._get(port, api, headers)[0])
                        # The page itself holds no project data, so a link may open it.
                        self.assertEqual(200, self._get(port, "/", headers)[0])
            finally:
                httpd.shutdown()
                httpd.server_close()
                thread.join(timeout=10)

    def test_board_markup_carries_record_values_as_data_and_never_as_code(self) -> None:
        html = (UI_ROOT / "board.html").read_text(encoding="utf-8")
        head, rest = html.split("<script>", 1)
        app = html.rsplit("<script>", 1)[1]
        for part in (head, app):
            self.assertNotRegex(part, r"""\son[a-z]+\s*=\s*["'\\]""")
            self.assertNotIn("javascript:", part)
        self.assertNotIn("setAttribute(", app)

        # `t.id` in a tab list is one of the constants the script itself declares.
        for value in re.findall(r'data-arg2?="([^"]*)"', app):
            with self.subTest(value=value):
                self.assertRegex(value, r"^(?:[a-z]+|\$\{esc\([^{}]+\)\}|\$\{t\.id\})$")
        for character in "&<>\"'":
            self.assertIn(f"replace(/{character}/g", app)

        actions = app.split("const actions = {", 1)[1].split("\n      };", 1)[0]
        declared = set(re.findall(r"(?m)^        (\w+): \(", actions))
        used = set(re.findall(r'data-act="(\w+)"', head + app))
        self.assertEqual(declared, used)

    def test_open_board_skill_contract(self) -> None:
        skill_md = UI_ROOT.parent / "skills" / "open-board" / "SKILL.md"
        self.assertTrue(skill_md.is_file())
        text = skill_md.read_text(encoding="utf-8")
        self.assertIn("name: open-board", text)
        self.assertIn("open_stage_board", text)
        self.assertIn("ui/server.py", text)
        self.assertIn("--web", text)
        body = text.split("\n---\n", 1)[1] if text.startswith("---\n") else text
        self.assertLessEqual(len(body.encode("utf-8")), 24000)


if __name__ == "__main__":
    unittest.main()
