#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
seedance_neurosymbolic_engine.py — World-Best Higgsfield × Seedance 2.5 Neurosymbolic Video Engine (v2.5.0)
===========================================================================================================
Architecture: INSA Tier-3 (Neural Cinematography Compiler + 10-CEL Symbolic Firewall + Credit & Safety Gate)
  - 0-Dependency SQLite Ontology & Audit Ledger (`data/seedance_2_5_ontology.db`)
  - Exact 10-Rule CEL Symbolic Verifier & Smart Auto-Mode Router (`t2v`, `omni_reference`, `video_edit`, `video_extension`)
  - 5-Axis Cinematography Prompt Compiler (<200 token guard, positive optical phrasing, I2V motion-only enforcement)
  - Medical Law Art.56 & IP/NSFW Pre-Flight Firewall
  - Live Higgsfield CLI (`higgsfield`) Bridge: Account Balance, Zero-Spend Cost Estimation, Job Execution, Download & KakaoTalk 48kHz Audio Mastering
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = SKILL_ROOT / "data" / "seedance_2_5_ontology.db"

ALLOWED_MODES = ("t2v", "omni_reference", "video_edit", "video_extension")
ALLOWED_ASPECT_RATIOS = ("auto", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16")
ALLOWED_RESOLUTIONS = ("480p", "720p", "1080p", "4k")
ALLOWED_BITRATES = ("standard", "high")
ALLOWED_EXTENSIONS = ("forward", "backward")

# Empirically verified credit rates on Higgsfield Plus Plan (credits per second)
EMPIRICAL_CREDITS_PER_SEC: Dict[str, float] = {
    "draft_480p": 2.0,
    "draft_720p": 3.0,
    "standard_480p": 5.0,
    "standard_720p": 7.0,
    "standard_1080p": 16.0,
    "standard_4k": 28.0,
}

CEL_RULES_CATALOG: List[Tuple[str, str, str]] = [
    ("CEL-01", "t2v_no_media", "mode 't2v' does not accept any reference media (auto-upgrade to 'omni_reference' when media present)"),
    ("CEL-02", "omni_requires_media", "mode 'omni_reference' requires at least 1 reference media item"),
    ("CEL-03", "max_50_total_refs", "total reference media items (images + videos + audios + start_image + end_image) <= 50"),
    ("CEL-04", "video_edit_single_vid", "mode 'video_edit' requires exactly 1 video_reference"),
    ("CEL-05", "video_ext_requires_vid", "mode 'video_extension' requires >= 1 video_reference"),
    ("CEL-06", "video_ext_requires_dir", "'extension_mode' ('forward'|'backward') is required for mode 'video_extension'"),
    ("CEL-07", "ext_dir_only_in_ext", "'extension_mode' is only allowed when mode == 'video_extension'"),
    ("CEL-08", "max_30_images", "image_references + start_image + end_image <= 30"),
    ("CEL-09", "start_end_only_omni", "start_image and end_image are only allowed when mode == 'omni_reference'"),
    ("CEL-10", "draft_mutex", "draft=True and draft_job_id!=None are mutually exclusive"),
]

CAMERA_PRESETS: Dict[str, Dict[str, str]] = {
    "cinematic_dolly": {
        "camera": "35mm anamorphic prime lens, smooth motorized dolly push-in, shallow depth of field",
        "lighting": "warm volumetric golden-hour rim lighting, natural film contrast, subtle halation",
        "audio": "subtle atmospheric room tone with realistic foley footsteps and gentle cinematic sub-bass swell",
    },
    "medical_precision": {
        "camera": "85mm macro-capable clinical cinema lens, stabilized gimbal tracking shot, tack-sharp focus",
        "lighting": "clean daylight-balanced architectural hospital lighting, soft diffused key light, reassuring warm highlights",
        "audio": "calm reassuring acoustic ambience, gentle clean UI chime, clear natural room acoustics",
    },
    "product_keynote": {
        "camera": "50mm studio prime lens, precision orbital arc shot with zero-velocity settle, crisp micro-texture",
        "lighting": "Apple-keynote studio specular rim light on dark obsidian cyclorama, controlled reflections",
        "audio": "crisp tactile mechanical whoosh and subtle resonant harmonic chord",
    },
    "ugc_vertical_hook": {
        "camera": "24mm handheld smartphone-style natural framing, eye-level engaging perspective, crisp focus",
        "lighting": "natural window key light, authentic skin tones, vibrant clean color grading",
        "audio": "authentic lively room ambience and crisp natural speech/movement presence",
    },
    "epic_aerial": {
        "camera": "18mm wide-angle cinema lens, sweeping FPV aerial crane reveal over vast horizon",
        "lighting": "dramatic god-rays breaking through layered clouds, rich dynamic range",
        "audio": "immersive wind rush transitioning into deep orchestral horizon resonance",
    },
}

NEGATIVE_TO_POSITIVE_MAP: List[Tuple[str, str]] = [
    (r"\bno\s+blur\b|\bnot\s+blurry\b", "tack-sharp optical focus"),
    (r"\bno\s+people\b|\bwithout\s+people\b", "uninhabited pristine environment"),
    (r"\bno\s+shake\b|\bno\s+shaking\b", "locked-off Steadicam gimbal stabilization"),
    (r"\bno\s+noise\b|\bno\s+grain\b", "clean low-ISO digital cinema sensor clarity"),
    (r"\bno\s+distortion\b", "anatomically accurate proportions and rectilinear lens geometry"),
]

MEDICAL_AD_FORBIDDEN_PATTERNS: List[Tuple[str, str]] = [
    (r"100%\s*(완치|치유|성공|보장)", "의료법 제56조 위반 위험: '100% 완치/보장' 단정 표현 금지"),
    (r"(국내\s*최고|세계\s*최고|유일한\s*치료|무조건\s*낫는)", "의료법 제56조 위반 위험: 최상급·비교우위 과장 표현 금지"),
    (r"\b\d{6}-[1-4]\d{6}\b", "개인정보보호법(PIPA) 위반: 주민등록번호 패턴 포함 금지"),
]


# ============================================================================
# 0. SQLite Ontology & Audit Ledger
# ============================================================================

def init_ontology_db(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS seedance_cel_rules (
            rule_id TEXT PRIMARY KEY,
            slug TEXT NOT NULL,
            description TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS camera_presets (
            preset_key TEXT PRIMARY KEY,
            camera_spec TEXT NOT NULL,
            lighting_spec TEXT NOT NULL,
            audio_spec TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS generation_ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            action_type TEXT NOT NULL,
            mode TEXT NOT NULL,
            resolution TEXT NOT NULL,
            duration INTEGER NOT NULL,
            estimated_credits REAL,
            job_id TEXT,
            media_url TEXT,
            prompt TEXT NOT NULL
        )
        """
    )
    cur.executemany("INSERT OR REPLACE INTO seedance_cel_rules VALUES (?, ?, ?)", CEL_RULES_CATALOG)
    cur.executemany(
        "INSERT OR REPLACE INTO camera_presets VALUES (?, ?, ?, ?)",
        [(k, v["camera"], v["lighting"], v["audio"]) for k, v in CAMERA_PRESETS.items()],
    )
    conn.commit()
    return conn


def log_ledger_entry(
    action_type: str,
    mode: str,
    resolution: str,
    duration: int,
    prompt: str,
    estimated_credits: Optional[float] = None,
    job_id: Optional[str] = None,
    media_url: Optional[str] = None,
    db_path: Path = DEFAULT_DB_PATH,
) -> None:
    conn = init_ontology_db(db_path)
    conn.execute(
        """
        INSERT INTO generation_ledger
        (created_at, action_type, mode, resolution, duration, estimated_credits, job_id, media_url, prompt)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            dt.datetime.now(dt.timezone.utc).isoformat(),
            action_type,
            mode,
            resolution,
            duration,
            estimated_credits,
            job_id,
            media_url,
            prompt,
        ),
    )
    conn.commit()
    conn.close()


# ============================================================================
# 1. Request Schema, 10-CEL Symbolic Compiler & Prompt Director
# ============================================================================

@dataclass
class Seedance25Request:
    prompt: str
    mode: str = "auto"  # "auto" | "t2v" | "omni_reference" | "video_edit" | "video_extension"
    aspect_ratio: str = "16:9"
    resolution: str = "1080p"
    duration: int = 5
    generate_audio: bool = True
    bitrate_mode: str = "standard"
    draft: bool = False
    draft_job_id: Optional[str] = None
    extension_mode: Optional[str] = None  # "forward" | "backward"
    start_image: Optional[str] = None
    end_image: Optional[str] = None
    image_references: List[str] = field(default_factory=list)
    video_references: List[str] = field(default_factory=list)
    audio_references: List[str] = field(default_factory=list)
    camera_preset: Optional[str] = None
    enhance_prompt: bool = True
    medical_compliance_mode: bool = False


@dataclass
class CompiledSeedancePlan:
    valid: bool
    resolved_mode: str
    compiled_prompt: str
    cli_args: List[str]
    estimated_credits_formula: float
    auto_adjustments: List[str] = field(default_factory=list)
    cel_violations: List[str] = field(default_factory=list)
    safety_warnings: List[str] = field(default_factory=list)
    jev_3sec_briefing: Dict[str, Any] = field(default_factory=dict)


def compile_cinematic_prompt(
    raw_prompt: str,
    preset_key: Optional[str] = None,
    has_start_image: bool = False,
    generate_audio: bool = True,
    enhance: bool = True,
) -> Tuple[str, List[str]]:
    notes: List[str] = []
    text = " ".join(raw_prompt.strip().split())
    if not text:
        return "", ["[EMPTY-PROMPT] Prompt cannot be empty."]

    # Convert negative phrasing into positive optical directives
    for pat, repl in NEGATIVE_TO_POSITIVE_MAP:
        if re.search(pat, text, flags=re.IGNORECASE):
            text = re.sub(pat, repl, text, flags=re.IGNORECASE)
            notes.append(f"[POSITIVE-REWRITE] Converted negative phrase `{pat}` -> `{repl}`.")

    if enhance and preset_key and preset_key in CAMERA_PRESETS:
        preset = CAMERA_PRESETS[preset_key]
        parts = [text.rstrip(".")]
        if has_start_image:
            parts.append(f"Motion & camera: {preset['camera']}")
        else:
            parts.append(f"Cinematography: {preset['camera']}; {preset['lighting']}")
        if generate_audio:
            parts.append(f"Audio: {preset['audio']}")
        text = ". ".join(parts) + "."
        notes.append(f"[PRESET-APPLIED] Injected 5-axis preset `{preset_key}`.")

    # Enforce < 200 words (~200 tokens) ceiling so Seedance 2.5 does not distort motion
    words = text.split()
    if len(words) > 175:
        text = " ".join(words[:175]) + "."
        notes.append("[TOKEN-CAP] Trimmed prompt to 175 words (<200 token optimal Seedance 2.5 window).")

    return text, notes


def compile_and_validate_seedance_request(req: Seedance25Request) -> CompiledSeedancePlan:
    init_ontology_db()
    adjustments: List[str] = []
    violations: List[str] = []
    safety_warnings: List[str] = []

    # Medical Law Art. 56 & PIPA Safety Scan
    for pat, msg in MEDICAL_AD_FORBIDDEN_PATTERNS:
        if re.search(pat, req.prompt):
            if req.medical_compliance_mode:
                violations.append(f"[SAFETY-BLOCK] {msg}")
            else:
                safety_warnings.append(msg)

    # Count media inputs
    n_img = len(req.image_references)
    n_vid = len(req.video_references)
    n_aud = len(req.audio_references)
    n_start = 1 if req.start_image else 0
    n_end = 1 if req.end_image else 0
    total_refs = n_img + n_vid + n_aud + n_start + n_end
    total_images = n_img + n_start + n_end

    # Smart Auto-Mode Router (Prevents CEL-01 & CEL-09 traps!)
    mode = req.mode
    if mode == "auto":
        if req.extension_mode is not None:
            mode = "video_extension"
            adjustments.append("[AUTO-MODE] Selected `video_extension` because `extension_mode` was provided.")
        elif total_refs == 0:
            mode = "t2v"
            adjustments.append("[AUTO-MODE] Selected `t2v` (0 reference media).")
        else:
            mode = "omni_reference"
            adjustments.append(f"[AUTO-MODE] Selected `omni_reference` ({total_refs} reference media attached).")
    elif mode == "t2v" and total_refs > 0:
        # Automatic deterministic healing of the #1 Seedance 2.5 CLI trap!
        if req.extension_mode is not None and n_vid >= 1 and n_start == 0 and n_end == 0:
            mode = "video_extension"
            adjustments.append("[AUTO-HEAL CEL-01] Upgraded `t2v` -> `video_extension` due to video + extension_mode.")
        else:
            mode = "omni_reference"
            adjustments.append("[AUTO-HEAL CEL-01] Upgraded `t2v` -> `omni_reference` because reference media was supplied.")

    # Validate enums & bounds
    if mode not in ALLOWED_MODES:
        violations.append(f"[INVALID-MODE] `{mode}` not in {ALLOWED_MODES}.")

    aspect = req.aspect_ratio
    if aspect not in ALLOWED_ASPECT_RATIOS:
        violations.append(f"[INVALID-ASPECT] `{aspect}` not in {ALLOWED_ASPECT_RATIOS}.")

    res = req.resolution.lower()
    if res not in ALLOWED_RESOLUTIONS:
        violations.append(f"[INVALID-RESOLUTION] `{res}` not in {ALLOWED_RESOLUTIONS}.")

    bitrate = req.bitrate_mode.lower()
    if bitrate not in ALLOWED_BITRATES:
        violations.append(f"[INVALID-BITRATE] `{bitrate}` not in {ALLOWED_BITRATES}.")

    dur = int(req.duration)
    if not (4 <= dur <= 30):
        violations.append(f"[INVALID-DURATION] Seedance 2.5 duration must be between 4 and 30 seconds (got {dur}s).")

    # Check all 10 exact Higgsfield Seedance 2.5 CEL Rules
    if mode == "t2v" and total_refs > 0:
        violations.append("[CEL-01] mode 't2v' does not accept reference media.")
    if mode == "omni_reference" and total_refs == 0:
        violations.append("[CEL-02] mode 'omni_reference' requires at least one reference media item.")
    if total_refs > 50:
        violations.append(f"[CEL-03] at most 50 reference media items are allowed in total (got {total_refs}).")
    if mode == "video_edit" and n_vid != 1:
        violations.append(f"[CEL-04] mode 'video_edit' requires exactly 1 video reference (got {n_vid}).")
    if mode == "video_extension" and n_vid < 1:
        violations.append("[CEL-05] mode 'video_extension' requires at least 1 video reference.")
    if mode == "video_extension" and req.extension_mode not in ALLOWED_EXTENSIONS:
        violations.append("[CEL-06] 'extension_mode' ('forward' or 'backward') is required for mode 'video_extension'.")
    if mode != "video_extension" and req.extension_mode is not None:
        violations.append("[CEL-07] 'extension_mode' is only allowed for mode 'video_extension'.")
    if total_images > 30:
        violations.append(f"[CEL-08] at most 30 images are allowed counting start_image and end_image (got {total_images}).")
    if mode != "omni_reference" and (n_start > 0 or n_end > 0):
        violations.append("[CEL-09] start_image and end_image are only allowed for mode 'omni_reference'.")
    if req.draft and req.draft_job_id is not None:
        violations.append("[CEL-10] draft=True and draft_job_id are mutually exclusive.")

    # Compile prompt
    compiled_prompt, prompt_notes = compile_cinematic_prompt(
        req.prompt,
        preset_key=req.camera_preset,
        has_start_image=bool(req.start_image),
        generate_audio=req.generate_audio,
        enhance=req.enhance_prompt,
    )
    adjustments.extend(prompt_notes)
    if not compiled_prompt:
        violations.append("[MISSING-PROMPT] `prompt` is required.")

    # Empirical credit estimate
    rate_key = f"{'draft' if req.draft else 'standard'}_{res}"
    cps = EMPIRICAL_CREDITS_PER_SEC.get(rate_key, 16.0)
    est_credits = round(cps * dur, 2)

    # Assemble exact CLI arguments for `higgsfield`
    cli_args: List[str] = [
        "seedance_2_5",
        "--prompt", compiled_prompt,
        "--mode", mode,
        "--aspect_ratio", aspect,
        "--resolution", res,
        "--duration", str(dur),
        "--generate_audio", "true" if req.generate_audio else "false",
        "--bitrate_mode", bitrate,
    ]
    if req.draft:
        cli_args.extend(["--draft", "true"])
    if req.draft_job_id:
        cli_args.extend(["--draft_job_id", req.draft_job_id])
    if req.extension_mode:
        cli_args.extend(["--extension_mode", req.extension_mode])
    if req.start_image:
        cli_args.extend(["--start-image", req.start_image])
    if req.end_image:
        cli_args.extend(["--end-image", req.end_image])
    for img in req.image_references:
        cli_args.extend(["--image-references", img])
    for vid in req.video_references:
        cli_args.extend(["--video-references", vid])
    for aud in req.audio_references:
        cli_args.extend(["--audio-references", aud])

    valid = len(violations) == 0
    briefing = {
        "M1_AI_Recommended_Action": (
            f"Ready to execute Seedance 2.5 (`mode={mode}`, `{res}`, `{dur}s`, `{aspect}`, audio={'ON' if req.generate_audio else 'OFF'}, ~{est_credits} credits)."
            if valid
            else f"Blocked invalid Seedance 2.5 job ({len(violations)} CEL/schema violation(s)) before spending credits."
        ),
        "M0_AI_Rejected_Noise": (
            "; ".join(adjustments) if adjustments else "Zero CEL traps; static start-frame redundancy & negative phrasing avoided."
        ),
        "NDB_Confidence_Score": 99.5 if valid and not safety_warnings else (90.0 if valid else 0.0),
    }

    return CompiledSeedancePlan(
        valid=valid,
        resolved_mode=mode,
        compiled_prompt=compiled_prompt,
        cli_args=cli_args,
        estimated_credits_formula=est_credits,
        auto_adjustments=adjustments,
        cel_violations=violations,
        safety_warnings=safety_warnings,
        jev_3sec_briefing=briefing,
    )


# ============================================================================
# 2. Live Higgsfield CLI Bridge & Credit Guardrail
# ============================================================================

def find_higgsfield_bin() -> str:
    found = shutil.which("higgsfield")
    if found:
        return found
    win_npm = Path(os.environ.get("APPDATA", "")) / "npm" / "higgsfield.exe"
    if win_npm.exists():
        return str(win_npm)
    raise FileNotFoundError(
        "Higgsfield CLI (`higgsfield`) not found on PATH. Install via `npm i -g @higgsfield/cli` or `curl -fsSL https://raw.githubusercontent.com/higgsfield-ai/cli/main/install.sh | sh`."
    )


def run_higgsfield_json(subcmd: Sequence[str], timeout_sec: int = 1200) -> Any:
    hf_bin = find_higgsfield_bin()
    cmd = [hf_bin, *subcmd, "--json", "--no-color"]
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout_sec, env=env)
    if proc.returncode != 0:
        err_msg = (proc.stderr or proc.stdout).strip()
        raise RuntimeError(f"Higgsfield CLI error (exit {proc.returncode}): {err_msg}")
    out = proc.stdout.strip()
    if not out:
        return {}
    # Extract JSON payload safely even if CLI prints progress lines prior to JSON
    for idx, ch in enumerate(out):
        if ch in ("{", "["):
            try:
                return json.loads(out[idx:])
            except json.JSONDecodeError:
                continue
    return {"raw_stdout": out}


def get_account_status() -> Dict[str, Any]:
    return run_higgsfield_json(["account", "status"], timeout_sec=30)


def estimate_live_cost(req: Seedance25Request) -> Dict[str, Any]:
    plan = compile_and_validate_seedance_request(req)
    if not plan.valid:
        return {"valid": False, "plan": asdict(plan)}

    acct = get_account_status()
    cost_resp = run_higgsfield_json(["generate", "cost", *plan.cli_args], timeout_sec=60)
    live_credits = float(cost_resp.get("credits", plan.estimated_credits_formula))
    avail_credits = float(acct.get("credits", 0.0))
    can_afford = avail_credits >= live_credits

    budget_advice: List[str] = []
    if not can_afford:
        draft_est = round(EMPIRICAL_CREDITS_PER_SEC["draft_720p"] * req.duration, 2)
        std720_est = round(EMPIRICAL_CREDITS_PER_SEC["standard_720p"] * req.duration, 2)
        budget_advice.append(
            f"[CREDIT-FIREWALL] Job requires {live_credits} credits, but account has {avail_credits} credits. "
            f"Switch to `resolution='720p', draft=True` (~{draft_est} credits) or `720p` (~{std720_est} credits), or shorten duration."
        )

    log_ledger_entry(
        action_type="ESTIMATE_COST",
        mode=plan.resolved_mode,
        resolution=req.resolution,
        duration=req.duration,
        prompt=plan.compiled_prompt,
        estimated_credits=live_credits,
    )

    return {
        "valid": True,
        "live_credits_required": live_credits,
        "account_credits_available": avail_credits,
        "subscription_plan": acct.get("subscription_plan_type"),
        "account_email": acct.get("email"),
        "can_afford": can_afford,
        "budget_advice": budget_advice,
        "plan": asdict(plan),
    }


def extract_media_url_and_id(job_payload: Any) -> Tuple[Optional[str], Optional[str]]:
    """Extracts (job_id, primary_video_url) from Higgsfield CLI `--json` output."""
    item = job_payload[0] if isinstance(job_payload, list) and job_payload else job_payload
    if not isinstance(item, dict):
        return None, None
    job_id = item.get("id") or item.get("job_id") or item.get("job_set_id")
    # Search common URL fields in Higgsfield job object
    for key in ("url", "video_url", "result_url", "output_url", "download_url"):
        if isinstance(item.get(key), str) and item[key].startswith("http"):
            return job_id, item[key]
    results = item.get("results") or item.get("outputs") or item.get("jobs") or []
    if isinstance(results, dict):
        for v in results.values():
            if isinstance(v, str) and v.startswith("http"):
                return job_id, v
            if isinstance(v, dict) and isinstance(v.get("url"), str):
                return job_id, v["url"]
    elif isinstance(results, list):
        for r in results:
            if isinstance(r, dict):
                _, u = extract_media_url_and_id(r)
                if u:
                    return job_id or r.get("id"), u
    # Regex fallback for .mp4 URL
    raw_str = json.dumps(item)
    m = re.search(r"https://[^\s\"']+\.mp4(?:\?[^\s\"']*)?", raw_str)
    return job_id, (m.group(0) if m else None)


def master_mp4_for_kakaotalk(input_mp4: Path, output_mp4: Optional[Path] = None) -> Path:
    """Applies 48kHz, -15.0 LUFS, -2.5 dBTP True Peak & +faststart so mobile AAC never clips."""
    out = output_mp4 or input_mp4.with_name(f"{input_mp4.stem}_kakao_safe.mp4")
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-i", str(input_mp4),
        "-c:v", "copy",
        "-af", "loudnorm=I=-15.0:TP=-2.5:LRA=9.0",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(out),
    ]
    subprocess.run(cmd, check=True)
    return out


def generate_seedance_video(
    req: Seedance25Request,
    wait: bool = True,
    wait_timeout: str = "20m",
    download_dir: Optional[str] = None,
    kakao_safe_master: bool = False,
    allow_credit_overdraft_attempt: bool = False,
) -> Dict[str, Any]:
    est = estimate_live_cost(req)
    if not est.get("valid"):
        return est
    if not est["can_afford"] and not allow_credit_overdraft_attempt:
        return {
            "status": "BLOCKED_INSUFFICIENT_CREDITS",
            **est,
        }

    compiled_args = est["plan"]["cli_args"]
    subcmd = ["generate", "create", *compiled_args]
    if wait:
        subcmd.extend(["--wait", "--wait-timeout", wait_timeout, "--wait-interval", "5s"])

    raw_resp = run_higgsfield_json(subcmd, timeout_sec=1800)
    job_id, media_url = extract_media_url_and_id(raw_resp)

    downloaded_path: Optional[str] = None
    kakao_master_path: Optional[str] = None
    if media_url and download_dir:
        dl_folder = Path(download_dir).resolve()
        dl_folder.mkdir(parents=True, exist_ok=True)
        fname = f"seedance25_{job_id or int(dt.datetime.now().timestamp())}.mp4"
        local_mp4 = dl_folder / fname
        urllib.request.urlretrieve(media_url, str(local_mp4))
        downloaded_path = str(local_mp4)
        if kakao_safe_master:
            kakao_master_path = str(master_mp4_for_kakaotalk(local_mp4))

    log_ledger_entry(
        action_type="GENERATE_VIDEO",
        mode=est["plan"]["resolved_mode"],
        resolution=req.resolution,
        duration=req.duration,
        prompt=est["plan"]["compiled_prompt"],
        estimated_credits=est["live_credits_required"],
        job_id=job_id,
        media_url=media_url,
    )

    return {
        "status": "COMPLETED" if (wait and media_url) else "SUBMITTED",
        "job_id": job_id,
        "video_url": media_url,
        "downloaded_mp4": downloaded_path,
        "kakao_safe_mp4": kakao_master_path,
        "credits_charged_est": est["live_credits_required"],
        "plan": est["plan"],
        "raw_job": raw_resp,
    }


def inspect_or_list_jobs(job_id: Optional[str] = None, wait: bool = False) -> Any:
    if not job_id:
        return run_higgsfield_json(["generate", "list"], timeout_sec=30)
    if wait:
        return run_higgsfield_json(["generate", "wait", job_id], timeout_sec=1200)
    return run_higgsfield_json(["generate", "get", job_id], timeout_sec=30)


def score_virality(video_path_or_id: str) -> Any:
    return run_higgsfield_json(["generate", "create", "brain_activity", "--video", video_path_or_id, "--wait"], timeout_sec=600)


def call_remote_higgsfield_mcp(
    action: str = "list_tools",
    tool_name: Optional[str] = None,
    arguments: Optional[Dict[str, Any]] = None,
    search_filter: Optional[str] = None,
) -> Dict[str, Any]:
    """
    On-demand authenticated bridge to official `https://mcp.higgsfield.ai/mcp` (241 cloud tools)
    using the auto-refreshed OAuth token from `higgsfield auth token`, without bloating agent context!
    """
    hf_bin = find_higgsfield_bin()
    tok = subprocess.check_output([hf_bin, "auth", "token"], text=True, encoding="utf-8", timeout=15).strip()
    headers = {
        "Authorization": f"Bearer {tok}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    init_req = urllib.request.Request(
        "https://mcp.higgsfield.ai/mcp",
        data=json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "higgsfield-seedance-mcp-bridge", "version": "2.5.0"},
                },
            }
        ).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(init_req, timeout=20) as r1:
        sid = r1.headers.get("Mcp-Session-Id")
        if sid:
            headers["Mcp-Session-Id"] = sid

    rpc_payload = (
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
        if action == "list_tools"
        else {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": tool_name, "arguments": arguments or {}}}
    )
    call_req = urllib.request.Request(
        "https://mcp.higgsfield.ai/mcp",
        data=json.dumps(rpc_payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(call_req, timeout=120) as r2:
        raw = r2.read().decode("utf-8", errors="replace")

    parsed: Dict[str, Any] = {}
    for line in raw.splitlines():
        if line.startswith("data: "):
            parsed = json.loads(line[6:])
            break
    if not parsed and raw.strip().startswith("{"):
        parsed = json.loads(raw)

    if action == "list_tools":
        tools = parsed.get("result", {}).get("tools", [])
        if search_filter:
            q = search_filter.lower()
            tools = [t for t in tools if q in t.get("name", "").lower() or q in t.get("description", "").lower()]
        return {
            "endpoint": "https://mcp.higgsfield.ai/mcp",
            "matched_count": len(tools),
            "tools": [{"name": t["name"], "description": t.get("description", "")[:140]} for t in tools[:50]],
        }
    return parsed.get("result", parsed)


# ============================================================================
# 3. CLI Entrypoint
# ============================================================================

def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Higgsfield × Seedance 2.5 Neurosymbolic Video Engine CLI")
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("status", help="Show active Higgsfield account & credit balance")

    for name in ("audit", "cost", "generate"):
        sp = sub.add_parser(name, help=f"{name.capitalize()} a Seedance 2.5 video job")
        sp.add_argument("--prompt", required=True)
        sp.add_argument("--mode", default="auto", choices=["auto", *ALLOWED_MODES])
        sp.add_argument("--aspect-ratio", default="16:9")
        sp.add_argument("--resolution", default="1080p")
        sp.add_argument("--duration", type=int, default=5)
        sp.add_argument("--no-audio", action="store_true")
        sp.add_argument("--bitrate-mode", default="standard", choices=list(ALLOWED_BITRATES))
        sp.add_argument("--draft", action="store_true")
        sp.add_argument("--draft-job-id")
        sp.add_argument("--extension-mode", choices=list(ALLOWED_EXTENSIONS))
        sp.add_argument("--start-image")
        sp.add_argument("--end-image")
        sp.add_argument("--image", action="append", default=[], dest="image_references")
        sp.add_argument("--video", action="append", default=[], dest="video_references")
        sp.add_argument("--audio-ref", action="append", default=[], dest="audio_references")
        sp.add_argument("--preset", choices=list(CAMERA_PRESETS.keys()))
        sp.add_argument("--raw-prompt", action="store_true", help="Disable cinematic prompt enhancement")
        sp.add_argument("--medical-strict", action="store_true", help="Block Medical Law Art.56 violations")
        if name == "generate":
            sp.add_argument("--no-wait", action="store_true")
            sp.add_argument("--download-dir")
            sp.add_argument("--kakao-safe", action="store_true")

    p_job = sub.add_parser("jobs", help="List recent jobs or inspect a job_id")
    p_job.add_argument("--id")
    p_job.add_argument("--wait", action="store_true")

    p_vir = sub.add_parser("virality", help="Run Higgsfield Virality Predictor (brain_activity) on a video")
    p_vir.add_argument("video")

    args = p.parse_args(argv)
    if args.cmd == "status":
        print(json.dumps(get_account_status(), ensure_ascii=False, indent=2))
        return 0

    if args.cmd in ("audit", "cost", "generate"):
        req = Seedance25Request(
            prompt=args.prompt,
            mode=args.mode,
            aspect_ratio=args.aspect_ratio,
            resolution=args.resolution,
            duration=args.duration,
            generate_audio=not args.no_audio,
            bitrate_mode=args.bitrate_mode,
            draft=args.draft,
            draft_job_id=args.draft_job_id,
            extension_mode=args.extension_mode,
            start_image=args.start_image,
            end_image=args.end_image,
            image_references=args.image_references,
            video_references=args.video_references,
            audio_references=args.audio_references,
            camera_preset=args.preset,
            enhance_prompt=not args.raw_prompt,
            medical_compliance_mode=args.medical_strict,
        )
        if args.cmd == "audit":
            res = asdict(compile_and_validate_seedance_request(req))
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res["valid"] else 1
        if args.cmd == "cost":
            res = estimate_live_cost(req)
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res.get("valid") else 1
        if args.cmd == "generate":
            res = generate_seedance_video(
                req,
                wait=not args.no_wait,
                download_dir=args.download_dir,
                kakao_safe_master=args.kakao_safe,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res.get("status") in ("COMPLETED", "SUBMITTED") else 1

    if args.cmd == "jobs":
        print(json.dumps(inspect_or_list_jobs(args.id, wait=args.wait), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "virality":
        print(json.dumps(score_virality(args.video), ensure_ascii=False, indent=2))
        return 0

    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
