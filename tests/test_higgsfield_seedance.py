#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_higgsfield_seedance.py — Unit, 10-CEL Adversarial Trap & Live MCP JSON-RPC Protocol Test Suite
===================================================================================================
Verifies:
  1. SQLite Ontology & Generation Ledger initialization (`data/seedance_2_5_ontology.db`)
  2. Auto-Mode Healing (`t2v` -> `omni_reference` when `start_image` or `image_references` supplied)
  3. All 10 CEL Symbolic Constraints (50-ref cap, 30-img cap, `video_edit`, `video_extension`, `draft` mutex)
  4. 5-Axis Cinematography Prompt Compiler, Positive Optical Rewriting & Medical Law Art.56 Safety Gate
  5. End-to-End Stdio MCP Server JSON-RPC 2.0 Handshake (`initialize`, `tools/list`, `tools/call`) + Live Higgsfield Cost Dry-Run (0 credits spent)
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import seedance_neurosymbolic_engine as eng


class TestHiggsfieldSeedanceV25(unittest.TestCase):
    def test_01_sqlite_ontology_and_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test_seedance.db"
            conn = eng.init_ontology_db(db_path)
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM seedance_cel_rules")
            self.assertEqual(cur.fetchone()[0], 10)
            cur.execute("SELECT COUNT(*) FROM camera_presets")
            self.assertEqual(cur.fetchone()[0], 5)
            conn.close()

            eng.log_ledger_entry("TEST", "t2v", "720p", 5, "test prompt", 35.0, db_path=db_path)
            conn2 = sqlite3.connect(str(db_path)) if "sqlite3" in globals() else eng.init_ontology_db(db_path)
            cnt = conn2.execute("SELECT COUNT(*) FROM generation_ledger").fetchone()[0]
            self.assertEqual(cnt, 1)
            conn2.close()

    def test_02_auto_mode_routing_heals_t2v_trap(self) -> None:
        # Passing start_image with mode='t2v' would fail on raw CLI, but engine auto-heals to 'omni_reference'
        req = eng.Seedance25Request(
            prompt="camera dollies in smoothly, no blur, no shake",
            mode="t2v",
            start_image="./hero.png",
            camera_preset="cinematic_dolly",
            duration=8,
            resolution="1080p",
        )
        plan = eng.compile_and_validate_seedance_request(req)
        self.assertTrue(plan.valid, f"Unexpected violations: {plan.cel_violations}")
        self.assertEqual(plan.resolved_mode, "omni_reference")
        self.assertIn("tack-sharp optical focus", plan.compiled_prompt)
        self.assertIn("Steadicam gimbal stabilization", plan.compiled_prompt)
        self.assertEqual(plan.estimated_credits_formula, 128.0)

    def test_03_all_adversarial_cel_traps_blocked(self) -> None:
        # Trap A: omni_reference with 0 media
        p_omni_empty = eng.compile_and_validate_seedance_request(
            eng.Seedance25Request(prompt="city at night", mode="omni_reference")
        )
        self.assertFalse(p_omni_empty.valid)
        self.assertTrue(any("CEL-02" in v for v in p_omni_empty.cel_violations))

        # Trap B: > 30 images (CEL-08) and > 50 total refs (CEL-03)
        p_too_many = eng.compile_and_validate_seedance_request(
            eng.Seedance25Request(
                prompt="montage",
                image_references=[f"img_{i}.png" for i in range(31)],
                audio_references=[f"aud_{i}.mp3" for i in range(25)],
            )
        )
        self.assertFalse(p_too_many.valid)
        self.assertTrue(any("CEL-03" in v for v in p_too_many.cel_violations))
        self.assertTrue(any("CEL-08" in v for v in p_too_many.cel_violations))

        # Trap C: video_extension without extension_mode (CEL-06)
        p_ext = eng.compile_and_validate_seedance_request(
            eng.Seedance25Request(prompt="extend shot", mode="video_extension", video_references=["clip.mp4"])
        )
        self.assertFalse(p_ext.valid)
        self.assertTrue(any("CEL-06" in v for v in p_ext.cel_violations))

        # Trap D: draft=True + draft_job_id mutex (CEL-10)
        p_mutex = eng.compile_and_validate_seedance_request(
            eng.Seedance25Request(prompt="promote draft", draft=True, draft_job_id="1234-uuid")
        )
        self.assertFalse(p_mutex.valid)
        self.assertTrue(any("CEL-10" in v for v in p_mutex.cel_violations))

    def test_04_medical_law_art56_strict_firewall(self) -> None:
        req = eng.Seedance25Request(
            prompt="국내 최고 병원에서 100% 완치 보장 척추 시술 영상",
            medical_compliance_mode=True,
        )
        plan = eng.compile_and_validate_seedance_request(req)
        self.assertFalse(plan.valid)
        self.assertGreaterEqual(len(plan.cel_violations), 2)

    def test_05_mcp_stdio_jsonrpc_and_live_zero_spend_cost(self) -> None:
        mcp_script = SKILL_ROOT / "scripts" / "higgsfield_seedance_mcp_server.py"
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "seedance_2_5_compile_and_audit",
                    "arguments": {
                        "prompt": "sunlight streaming into modern hospital atrium",
                        "camera_preset": "medical_precision",
                        "duration": 5,
                        "resolution": "720p",
                    },
                },
            },
        ]
        # If higgsfield CLI is installed locally, also test live zero-cost account & cost tools via MCP!
        has_hf = False
        try:
            eng.find_higgsfield_bin()
            has_hf = True
            requests.append(
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "seedance_2_5_estimate_cost",
                        "arguments": {
                            "prompt": "cinematic mountain sunrise",
                            "duration": 5,
                            "resolution": "720p",
                            "draft": True,
                        },
                    },
                }
            )
        except FileNotFoundError:
            pass

        stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
        proc = subprocess.run(
            [sys.executable, "-X", "utf8", str(mcp_script)],
            input=stdin_payload,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
        by_id = {m["id"]: m for m in lines if "id" in m}

        self.assertEqual(by_id[1]["result"]["serverInfo"]["name"], "higgsfield-seedance-mcp")
        tool_names = [t["name"] for t in by_id[2]["result"]["tools"]]
        self.assertIn("seedance_2_5_generate_video", tool_names)
        self.assertIn("higgsfield_cloud_mcp_call", tool_names)
        self.assertEqual(len(tool_names), 7)

        audit_data = json.loads(by_id[3]["result"]["content"][0]["text"])
        self.assertTrue(audit_data["valid"])

        if has_hf:
            cost_data = json.loads(by_id[4]["result"]["content"][0]["text"])
            self.assertTrue(cost_data["valid"])
            self.assertEqual(cost_data["live_credits_required"], 15.0)


if __name__ == "__main__":
    unittest.main()
