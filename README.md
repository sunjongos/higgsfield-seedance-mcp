# 🎬 Higgsfield MCP × Seedance 2.5 Neurosymbolic Video Skill (`v2.5.0`)

World-Best Neurosymbolic Agent Skill & 0-Dependency Model Context Protocol (MCP) Server for generating broadcast-grade cinematic videos with **ByteDance Seedance 2.5 (`seedance_2_5`)** on **Higgsfield AI**.

## ✨ Key Highlights
- **Zero-Dependency Stdio MCP Server (`scripts/higgsfield_seedance_mcp_server.py`)**: Exposes 6 native MCP tools (`higgsfield_account_status`, `seedance_2_5_compile_and_audit`, `seedance_2_5_estimate_cost`, `seedance_2_5_generate_video`, `higgsfield_job_inspect`, `higgsfield_virality_predict`) directly to Antigravity, Claude Code, Cursor, and Gemini CLI.
- **Left-Brain 10-CEL Symbolic Compiler (`scripts/seedance_neurosymbolic_engine.py`)**: Enforces all 10 official Higgsfield `seedance_2_5` CEL constraints and automatically upgrades `mode="t2v"` to `mode="omni_reference"` whenever reference images/videos/audio are attached.
- **Full Seedance 2.5 Multimodal Power**: 4–30s continuous single-take shots, up to 4K resolution, native synchronized audio (`generate_audio=true` at +0 extra credits), up to 50 multimodal references (up to 30 images + start/end frames + R2V video + lipsync audio), `video_edit`, and `video_extension` (`forward`/`backward`).
- **Credit Firewall & Draft-to-4K Pipeline**: Queries live credit costs (`higgsfield generate cost`) and account balance before submission, preventing accidental overdrafts and recommending `draft=true` (`3 credits/s @ 720p`) when appropriate.
- **KakaoTalk Anti-Clipping Audio Mastering**: Optional post-processing (`48kHz`, `-15.0 LUFS`, `-2.5 dBTP`, `+faststart`) for distortion-free mobile messenger sharing.

## 🧪 Run Verification Suite
```bash
python -X utf8 -m unittest discover -s tests -p "test_*.py" -v
```
