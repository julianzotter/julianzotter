"""Tests NEXUS MCP-Bridge. Aufruf: python -I -m unittest discover -s mcp-bridge/tests -v

Server-Tests laufen nur, wenn die Binärdateien vorhanden sind:
  NEXUS_EC2_MCP (Default: ../ec2-mcp-bench/target/release/ec2-mcp)
  NEXUS_FS_JS   (Filesystem-MCP-Server dist/index.js, @modelcontextprotocol/server-filesystem@2.0.1)
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import nexus_mcp_bridge as b  # noqa: E402

EC2 = Path(os.environ.get("NEXUS_EC2_MCP", ROOT.parent / "ec2-mcp-bench/target/release/ec2-mcp"))
FS_JS = Path(os.environ.get("NEXUS_FS_JS", "/nonexistent"))
HBV_INPUT = ROOT.parent / "ec2-mcp-bench/inputs/hbv_typ01_rev1_lV440.json"


class Unit(unittest.TestCase):
    def test_expand_env(self) -> None:
        os.environ["NEXUS_T1"] = "G:\\Meine Ablage"
        self.assertEqual(b.expand_env({"a": ["${env:NEXUS_T1}\\_INDEX"]}), {"a": ["G:\\Meine Ablage\\_INDEX"]})
        self.assertEqual(b.expand_env("${env:NEXUS_UNSET_X:-deepseek-chat}"), "deepseek-chat")
        with self.assertRaises(b.BridgeError):
            b.expand_env("${env:NEXUS_UNSET_X}")

    def test_number_gate(self) -> None:
        ev = ['{"w_inst_mm": 9.507, "eta_max": 1.10829}']
        self.assertEqual(b.number_gate("w = 9.51 mm, η = 1,108", ev)["number_gate"], "PASS")
        g = b.number_gate("w = 9.51 mm, η = 0.95", ev)
        self.assertEqual((g["number_gate"], g["numbers_unverified"]), ("FAIL", ["0.95"]))

    def test_number_gate_norms_and_units(self) -> None:
        ev = ['{"w_inst_mm": 9.507}', "Spannweite 9,0 m"]
        g = b.number_gate("Nach EN 1995-1-1 §6.2.3 und ÖNORM B 1992-1-1, Gl. 6.17: L = 9000 mm, w = 9.51 mm", ev)
        self.assertEqual((g["number_gate"], g["numbers_unit_scaled"]), ("PASS", ["9000"]))
        self.assertEqual(b.number_gate("w = 12.3 mm", ev)["numbers_unverified"], ["12.3"])
        ev2 = ['{"deviation_w_inst_pct": -3.1181658, "checks": [1, 2]}']
        self.assertEqual(b.number_gate("Abweichung \u22123,118 %, Quelle checks[16]", ev2)["number_gate"], "PASS")
        txt = "Beton C25/30 bzw. C30/37, Holz GL24h oder C24, Stahl B500B / S355 – keine Messwerte"
        self.assertEqual(b.number_gate(txt, [])["numbers_checked"], 0)
        g = b.number_gate("Abweichung 3,118 %", ev2)
        self.assertEqual((g["number_gate"], g["numbers_sign_differs"]), ("REVIEW", ["3.118"]))

    def test_number_gate_index_only_in_field_path(self) -> None:
        self.assertEqual(b.number_gate("Quelle: discrete.checks[15]", [])["numbers_checked"], 0)
        self.assertEqual(b.number_gate("w = [12] mm", ["9.5"])["numbers_unverified"], ["12"])
        self.assertEqual(b.number_gate("n = 16", ['{"n": [16]}'])["number_gate"], "PASS")

    def test_retry_on_connect_error(self) -> None:
        ok = mock.MagicMock()
        ok.__enter__.return_value.read.return_value = b'{"choices": [{"message": {"content": "ok"}}]}'
        llm = b.http_llm({"base_url": "https://llm.invalid", "model": "m", "api_key": "k", "retries": 2})
        for err in (urllib.error.URLError(TimeoutError("connect")), ConnectionResetError("read")):
            with mock.patch.object(b.time, "sleep") as pause, \
                    mock.patch.object(b.urllib.request, "urlopen", side_effect=[err, ok]):
                self.assertEqual(llm([], [])["content"], "ok")
                pause.assert_called_once_with(2)
        with mock.patch.object(b.time, "sleep") as pause, \
                mock.patch.object(b.urllib.request, "urlopen", side_effect=urllib.error.URLError("DNS")):
            self.assertRaises(b.BridgeError, llm, [], [])
            pause.assert_not_called()

    def test_flat_deepseek_code_format(self) -> None:
        os.environ["NEXUS_T_KEY"], os.environ["NEXUS_T_MODEL"] = "sk-test", "m-1"
        cfg = b.normalize_flat_format({"provider": "deepseek", "model": "env:NEXUS_T_MODEL", "apiKey": "env:NEXUS_T_KEY",
                                       "mcpServers": {"a": {"command": "x", "enabled": True},
                                                      "b": {"command": "y", "enabled": False}}})
        self.assertEqual((cfg["llm"]["api_key"], cfg["llm"]["model"], cfg["llm"]["temperature"]), ("sk-test", "m-1", 0))
        self.assertEqual(list(cfg["mcpServers"]), ["a"])
        with self.assertRaises(b.BridgeError):
            b.normalize_flat_format({"apiKey": "env:NEXUS_UNSET_KEY_Z", "mcpServers": {}})

    def test_repo_configs_parse(self) -> None:
        for f in [ROOT / ".deepseek-code.json", *ROOT.glob("config/*.json"), *ROOT.glob("gemini/*.json")]:
            self.assertIsInstance(json.loads(f.read_text(encoding="utf-8"))["mcpServers"], dict, f.name)

    def test_permitted(self) -> None:
        s = b.McpServer("x", "true", [])
        ro, rw = {"name": "r", "annotations": {"readOnlyHint": True}}, {"name": "w", "annotations": {"readOnlyHint": False}}
        self.assertEqual([s.permitted(ro), s.permitted(rw), s.permitted({"name": "n"})], [True, False, False])
        s.allow_tools = ["w"]
        self.assertEqual([s.permitted(ro), s.permitted(rw)], [False, True])


@unittest.skipUnless(EC2.exists() and FS_JS.exists() and shutil.which("node"), "ec2-mcp / Filesystem-Server fehlen")
class EndToEnd(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.drive = self.tmp / "Meine Ablage" / "_INDEX"
        (self.drive / "HBV").mkdir(parents=True)
        self.file = self.drive / "HBV" / "bestellschein.json"
        shutil.copy(HBV_INPUT, self.file)
        self.cfg = {"llm": {"max_steps": 6}, "audit_log": str(self.tmp / "audit.jsonl"), "mcpServers": {
            "drive": {"command": "node", "args": [str(FS_JS), str(self.drive)], "read_only": True},
            "ec2": {"command": str(EC2), "args": [], "read_only": True}}}
        self.servers = b.start_servers(self.cfg)

    def tearDown(self) -> None:
        for s in self.servers.values():
            s.stop()
        shutil.rmtree(self.tmp)

    def test_tool_filter_read_only(self) -> None:
        drive = {t["name"] for t in self.servers["drive"].tools}
        self.assertIn("read_text_file", drive)
        self.assertFalse(drive & {"write_file", "edit_file", "move_file", "create_directory"})
        self.assertIn("hbv_tcc_beam", {t["name"] for t in self.servers["ec2"].tools})

    def test_scope_outside_mount_denied(self) -> None:
        is_err, text = self.servers["drive"].call("read_text_file", {"path": str(self.tmp / "audit.jsonl")})
        self.assertTrue(is_err, text)

    def test_agent_offline_script(self) -> None:
        args = json.loads(self.file.read_text(encoding="utf-8"))
        args.pop("_evidence")
        script = (HERE / "fake_llm_hbv.json").read_text(encoding="utf-8")
        script = script.replace("__DRIVE_FILE__", json.dumps(str(self.file))[1:-1])
        script = script.replace('"__HBV_ARGS__"', json.dumps(json.dumps(args)))
        p = self.tmp / "script.json"
        p.write_text(script, encoding="utf-8")
        res = b.run_agent("Prüfe HBV/bestellschein.json", self.servers, b.scripted_llm(p), self.cfg)
        self.assertEqual(res["number_gate"], "PASS", res)
        log = [json.loads(line) for line in (self.tmp / "audit.jsonl").read_text(encoding="utf-8").splitlines()]
        calls = {r["tool"]: r for r in log if "tool" in r}
        self.assertFalse(calls["read_text_file"]["is_error"])
        self.assertFalse(calls["hbv_tcc_beam"]["is_error"])
        self.assertTrue(calls["write_file"]["is_error"], "Schreib-Tool muss abgewiesen werden")
        self.assertTrue(log[-1]["final"])


if __name__ == "__main__":
    unittest.main()
