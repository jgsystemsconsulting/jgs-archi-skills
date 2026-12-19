#!/usr/bin/env python3
# Copyright (c) 2026 JG Systems Consulting Ltd. Source: https://github.com/jgsystemsconsulting/jgs-archi-skills. See LICENSE.
# SPDX-License-Identifier: MPL-2.0
"""Offline unit tests for tests/live_mcp_smoke.py helpers and templates."""
from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))
if str(ROOT / "helpers") not in sys.path:
    sys.path.insert(0, str(ROOT / "helpers"))

import completion_summary_schema  # noqa: E402
import live_mcp_smoke as smoke  # noqa: E402
import rationale_schema  # noqa: E402
import view_plan_schema  # noqa: E402
import viewpoint_trace_schema  # noqa: E402


class _FakeResp:
    def __init__(self, body: str, ctype: str = "application/json", sid: str | None = None):
        self._body = body.encode("utf-8")
        self.headers = {"Content-Type": ctype}
        if sid:
            self.headers["mcp-session-id"] = sid

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> _FakeResp:
        return self

    def __exit__(self, *args: object) -> None:
        return None


class TestResolveTargetModelId(unittest.TestCase):
    def test_exact_match_list(self) -> None:
        models = [
            {"id": "id-other", "name": "Hatherley Plate Ltd"},
            {"id": "id-smoke", "name": "JGS Skills Live Smoke"},
        ]
        self.assertEqual(smoke.resolve_target_model_id(models), "id-smoke")

    def test_exact_match_dict_wrapper(self) -> None:
        models = {"models": [{"modelId": "id-smoke-2", "name": "JGS Skills Live Smoke"}]}
        self.assertEqual(smoke.resolve_target_model_id(models), "id-smoke-2")

    def test_missing_model_refuses(self) -> None:
        models = [{"id": "id-other", "name": "Hatherley Plate Ltd"}]
        with self.assertRaises(RuntimeError) as ctx:
            smoke.resolve_target_model_id(models)
        self.assertIn("refusing to mutate", str(ctx.exception))

    def test_empty_list_refuses(self) -> None:
        with self.assertRaises(RuntimeError):
            smoke.resolve_target_model_id([])

    def test_duplicate_name_refuses(self) -> None:
        models = [
            {"id": "id-1", "name": "JGS Skills Live Smoke"},
            {"id": "id-2", "name": "JGS Skills Live Smoke"},
        ]
        with self.assertRaises(RuntimeError):
            smoke.resolve_target_model_id(models)


class TestPngAndIds(unittest.TestCase):
    def test_is_valid_png(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p_ok = Path(tmp) / "ok.png"
            p_ok.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
            self.assertTrue(smoke.is_valid_png(p_ok))

            p_empty = Path(tmp) / "empty.png"
            p_empty.write_bytes(b"")
            self.assertFalse(smoke.is_valid_png(p_empty))

            p_bad = Path(tmp) / "bad.png"
            p_bad.write_bytes(b"NOTAPNGDATA1234")
            self.assertFalse(smoke.is_valid_png(p_bad))

            self.assertFalse(smoke.is_valid_png(Path(tmp) / "missing.png"))

    def test_pick_id(self) -> None:
        self.assertEqual(smoke.pick_id("abc"), "abc")
        self.assertEqual(smoke.pick_id({"id": "e-1"}), "e-1")
        self.assertEqual(smoke.pick_id({"element": {"id": "e-2"}}), "e-2")
        self.assertEqual(smoke.pick_id({"group": {"id": "g-1"}}), "g-1")
        with self.assertRaises(KeyError):
            smoke.pick_id({"name": "no-id"})

    def test_abstraction(self) -> None:
        self.assertEqual(smoke.abstraction("BusinessProcess"), "business")
        self.assertEqual(smoke.abstraction("DataObject"), "application")
        self.assertEqual(smoke.abstraction("Node"), "technology")
        self.assertEqual(smoke.abstraction("Equipment"), "physical")
        self.assertEqual(smoke.abstraction("Goal"), "motivation")
        self.assertEqual(smoke.abstraction("Capability"), "strategy")
        self.assertEqual(smoke.abstraction("Plateau"), "implementation")
        self.assertEqual(smoke.abstraction("Grouping"), "cross")
        self.assertEqual(smoke.abstraction("UnknownThing"), "other")


class TestMCPClientAndTemplates(unittest.TestCase):
    def test_json_and_sse_parsing(self) -> None:
        mcp = smoke.MCP("http://127.0.0.1:18090/mcp")
        sse_body = "event: message\ndata: " + json.dumps(
            {"jsonrpc": "2.0", "id": 1, "result": {"serverInfo": {"name": "Bridge"}}}
        ) + "\n\n"
        with mock.patch("urllib.request.urlopen", return_value=_FakeResp(sse_body, "text/event-stream", "sid-1")):
            res = mcp.request("initialize", {})
        self.assertEqual(mcp.sid, "sid-1")
        self.assertEqual(res["result"]["serverInfo"]["name"], "Bridge")

        call_body = json.dumps({
            "jsonrpc": "2.0",
            "id": 2,
            "result": {"content": [{"type": "text", "text": json.dumps({"id": "el-99"})}]},
        })
        with mock.patch("urllib.request.urlopen", return_value=_FakeResp(call_body, "application/json")):
            out = mcp.call("get-or-create-element", {"type": "Goal", "name": "G"})
        self.assertEqual(out["id"], "el-99")

    def test_is_error_raises(self) -> None:
        mcp = smoke.MCP("http://127.0.0.1:18090/mcp")
        err_body = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"isError": True, "content": [{"type": "text", "text": "boom"}]},
        })
        with mock.patch("urllib.request.urlopen", return_value=_FakeResp(err_body)):
            with self.assertRaises(RuntimeError):
                mcp.call("validate-model", {})

    def test_embedded_markdown_templates_valid(self) -> None:
        self.assertEqual(view_plan_schema.problems(smoke.VIEW_PLAN_MD), [])
        self.assertEqual(viewpoint_trace_schema.validate(smoke.VIEWPOINT_TRACE_MD), [])
        self.assertEqual(rationale_schema.validate_rationale(smoke.RATIONALE_MD), [])
        self.assertEqual(
            completion_summary_schema.validate_completion_summary(smoke.COMPLETION_SUMMARY_MD),
            [],
        )


if __name__ == "__main__":
    unittest.main()
