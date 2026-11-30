#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
higgsfield_seedance_mcp_server.py — 0-Dependency Model Context Protocol (MCP) Server for Higgsfield × Seedance 2.5
==================================================================================================================
Communicates over stdio using newline-delimited UTF-8 JSON-RPC 2.0 (official MCP StdioServerTransport spec).
Bridges AI agents (Antigravity, Claude Code, Gemini CLI, Cursor) directly to the authenticated Higgsfield CLI
and the Neurosymbolic Seedance 2.5 Video Engine with zero npm / pip dependencies.
"""
from __future__ import annotations

import json
import sys
import traceback
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List

if sys.platform == "win32":
    try:
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import seedance_neurosymbolic_engine as eng

SERVER_INFO = {
    "name": "higgsfield-seedance-mcp",
    "version": "2.5.0",
}

MCP_TOOLS: List[Dict[str, Any]] = [
    {
        "name": "higgsfield_account_status",
        "description": "Check the authenticated Higgsfield AI account email, subscription plan tier, and live remaining credits.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "seedance_2_5_compile_and_audit",
        "description": "Zero-credit Neurosymbolic pre-flight compiler for Seedance 2.5. Auto-routes mode (t2v, omni_reference, video_edit, video_extension), verifies all 10 CEL constraints, compiles a 5-axis cinematography prompt, and screens Medical Law Art.56 / IP safety.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Core scene or motion description."},
                "mode": {"type": "string", "enum": ["auto", "t2v", "omni_reference", "video_edit", "video_extension"], "default": "auto"},
                "aspect_ratio": {"type": "string", "enum": ["auto", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16"], "default": "16:9"},
                "resolution": {"type": "string", "enum": ["480p", "720p", "1080p", "4k"], "default": "1080p"},
                "duration": {"type": "integer", "minimum": 4, "maximum": 30, "default": 5},
                "generate_audio": {"type": "boolean", "default": True},
                "draft": {"type": "boolean", "default": False},
                "draft_job_id": {"type": "string"},
                "extension_mode": {"type": "string", "enum": ["forward", "backward"]},
                "start_image": {"type": "string", "description": "Local file path or Higgsfield upload/job UUID for first frame."},
                "end_image": {"type": "string", "description": "Local file path or UUID for last frame."},
                "image_references": {"type": "array", "items": {"type": "string"}},
                "video_references": {"type": "array", "items": {"type": "string"}},
                "audio_references": {"type": "array", "items": {"type": "string"}},
                "camera_preset": {"type": "string", "enum": list(eng.CAMERA_PRESETS.keys())},
                "medical_compliance_mode": {"type": "boolean", "default": False},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "seedance_2_5_estimate_cost",
        "description": "Query the exact live credit cost from Higgsfield for a Seedance 2.5 video request (0 credits spent) and check sufficiency against live account balance.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "mode": {"type": "string", "default": "auto"},
                "aspect_ratio": {"type": "string", "default": "16:9"},
                "resolution": {"type": "string", "enum": ["480p", "720p", "1080p", "4k"], "default": "1080p"},
                "duration": {"type": "integer", "minimum": 4, "maximum": 30, "default": 5},
                "generate_audio": {"type": "boolean", "default": True},
                "draft": {"type": "boolean", "default": False},
                "start_image": {"type": "string"},
                "end_image": {"type": "string"},
                "image_references": {"type": "array", "items": {"type": "string"}},
                "video_references": {"type": "array", "items": {"type": "string"}},
                "audio_references": {"type": "array", "items": {"type": "string"}},
                "camera_preset": {"type": "string", "enum": list(eng.CAMERA_PRESETS.keys())},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "seedance_2_5_generate_video",
        "description": "Generate a cinematic video using ByteDance Seedance 2.5 on Higgsfield AI (4-30s single-take, up to 4K, up to 50 multimodal references, synchronized native audio, optional local MP4 download and KakaoTalk 48kHz/-2.5dBTP anti-clipping mastering).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Visual and motion prompt for Seedance 2.5."},
                "mode": {"type": "string", "enum": ["auto", "t2v", "omni_reference", "video_edit", "video_extension"], "default": "auto"},
                "aspect_ratio": {"type": "string", "enum": ["auto", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16"], "default": "16:9"},
                "resolution": {"type": "string", "enum": ["480p", "720p", "1080p", "4k"], "default": "720p"},
                "duration": {"type": "integer", "minimum": 4, "maximum": 30, "default": 5},
                "generate_audio": {"type": "boolean", "default": True},
                "bitrate_mode": {"type": "string", "enum": ["standard", "high"], "default": "standard"},
                "draft": {"type": "boolean", "default": False, "description": "Set true for 57% cheaper rapid storyboard pre-viz (3 credits/s at 720p)."},
                "draft_job_id": {"type": "string", "description": "Promote an approved draft job UUID to final high-res render."},
                "extension_mode": {"type": "string", "enum": ["forward", "backward"]},
                "start_image": {"type": "string"},
                "end_image": {"type": "string"},
                "image_references": {"type": "array", "items": {"type": "string"}},
                "video_references": {"type": "array", "items": {"type": "string"}},
                "audio_references": {"type": "array", "items": {"type": "string"}},
                "camera_preset": {"type": "string", "enum": list(eng.CAMERA_PRESETS.keys())},
                "enhance_prompt": {"type": "boolean", "default": True},
                "medical_compliance_mode": {"type": "boolean", "default": False},
                "wait": {"type": "boolean", "default": True},
                "download_dir": {"type": "string", "description": "Optional local directory to download the rendered MP4."},
                "kakao_safe_master": {"type": "boolean", "default": False, "description": "Master downloaded MP4 to 48kHz / -15 LUFS / -2.5 dBTP for KakaoTalk."},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "higgsfield_job_inspect",
        "description": "List recent Higgsfield generation jobs or inspect/poll a specific job UUID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string", "description": "Optional job UUID. Omit to list recent jobs."},
                "wait": {"type": "boolean", "default": False, "description": "Wait until terminal status if job_id is given."},
            },
        },
    },
    {
        "name": "higgsfield_virality_predict",
        "description": "Score a finished MP4 video's hook strength, sustain, and attention retention using Higgsfield Virality Predictor (`brain_activity`).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "video": {"type": "string", "description": "Local MP4 file path or Higgsfield job/upload UUID."},
            },
            "required": ["video"],
        },
    },
    {
        "name": "higgsfield_cloud_mcp_call",
        "description": "On-demand authenticated bridge to official `https://mcp.higgsfield.ai/mcp` (241 cloud tools such as separate_stems, editing_room_*, get_presets, build_ai_influencer) using the CLI's auto-refreshed OAuth token without loading 241 schemas into context.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list_tools", "call_tool"], "default": "list_tools"},
                "search_filter": {"type": "string", "description": "Keyword filter when action='list_tools' (e.g. 'seedance', 'stem', 'editing')."},
                "tool_name": {"type": "string", "description": "Remote MCP tool name when action='call_tool'."},
                "arguments": {"type": "object", "description": "Arguments object when action='call_tool'."},
            },
        },
    },
]


def _dict_to_request(args: Dict[str, Any]) -> eng.Seedance25Request:
    return eng.Seedance25Request(
        prompt=args["prompt"],
        mode=args.get("mode", "auto"),
        aspect_ratio=args.get("aspect_ratio", "16:9"),
        resolution=args.get("resolution", "1080p"),
        duration=int(args.get("duration", 5)),
        generate_audio=bool(args.get("generate_audio", True)),
        bitrate_mode=args.get("bitrate_mode", "standard"),
        draft=bool(args.get("draft", False)),
        draft_job_id=args.get("draft_job_id"),
        extension_mode=args.get("extension_mode"),
        start_image=args.get("start_image"),
        end_image=args.get("end_image"),
        image_references=list(args.get("image_references") or []),
        video_references=list(args.get("video_references") or []),
        audio_references=list(args.get("audio_references") or []),
        camera_preset=args.get("camera_preset"),
        enhance_prompt=bool(args.get("enhance_prompt", True)),
        medical_compliance_mode=bool(args.get("medical_compliance_mode", False)),
    )


def dispatch_tool(name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    if name == "higgsfield_account_status":
        return eng.get_account_status()
    if name == "seedance_2_5_compile_and_audit":
        req = _dict_to_request(arguments)
        return asdict(eng.compile_and_validate_seedance_request(req))
    if name == "seedance_2_5_estimate_cost":
        req = _dict_to_request(arguments)
        return eng.estimate_live_cost(req)
    if name == "seedance_2_5_generate_video":
        if "resolution" not in arguments:
            arguments = {**arguments, "resolution": "720p"}
        req = _dict_to_request(arguments)
        return eng.generate_seedance_video(
            req,
            wait=bool(arguments.get("wait", True)),
            download_dir=arguments.get("download_dir"),
            kakao_safe_master=bool(arguments.get("kakao_safe_master", False)),
        )
    if name == "higgsfield_job_inspect":
        return eng.inspect_or_list_jobs(arguments.get("job_id"), wait=bool(arguments.get("wait", False)))
    if name == "higgsfield_virality_predict":
        return eng.score_virality(arguments["video"])
    if name == "higgsfield_cloud_mcp_call":
        return eng.call_remote_higgsfield_mcp(
            action=arguments.get("action", "list_tools"),
            tool_name=arguments.get("tool_name"),
            arguments=arguments.get("arguments"),
            search_filter=arguments.get("search_filter"),
        )
    raise ValueError(f"Unknown MCP tool: {name}")


def send_message(msg: Dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_rpc(msg: Dict[str, Any]) -> None:
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    # Notifications (no id) require no response
    if msg_id is None:
        return

    try:
        if method == "initialize":
            client_proto = params.get("protocolVersion", "2024-11-05")
            send_message(
                {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "protocolVersion": client_proto,
                        "capabilities": {"tools": {}},
                        "serverInfo": SERVER_INFO,
                    },
                }
            )
        elif method == "ping":
            send_message({"jsonrpc": "2.0", "id": msg_id, "result": {}})
        elif method == "tools/list":
            send_message({"jsonrpc": "2.0", "id": msg_id, "result": {"tools": MCP_TOOLS}})
        elif method == "tools/call":
            tool_name = params.get("name", "")
            tool_args = params.get("arguments") or {}
            try:
                out = dispatch_tool(tool_name, tool_args)
                send_message(
                    {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "result": {
                            "content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}],
                            "isError": False,
                        },
                    }
                )
            except Exception as tool_err:
                send_message(
                    {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "result": {
                            "content": [{"type": "text", "text": f"Tool execution error: {tool_err}"}],
                            "isError": True,
                        },
                    }
                )
        else:
            send_message(
                {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }
            )
    except Exception as exc:
        traceback.print_exc(file=sys.stderr)
        send_message(
            {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32603, "message": str(exc)},
            }
        )


def main() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        handle_rpc(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
