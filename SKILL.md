---
name: higgsfield-seedance-video
description: "World-Best Neurosymbolic Video Generation Skill & MCP Server for ByteDance Seedance 2.5 (`seedance_2_5`) via Higgsfield AI (`higgsfield-seedance-mcp` & `higgsfield` CLI). Supports 4-30s single-take 4K/1080p/720p cinematic video, native synchronized audio (`generate_audio=true` at +0 extra credits), up to 50 multimodal references (`omni_reference` with start/end frames, 30 images, video R2V, audio lipsync), `video_edit`, `video_extension` (forward/backward), Draft-to-4K workflow, Left-Brain 10-CEL Symbolic Firewall, Credit Guardrail, Virality Predictor (`brain_activity`), and KakaoTalk 48kHz/-2.5dBTP audio mastering. Use whenever the user mentions Higgsfield MCP, Seedance 2.5, 시댄스 2.5, 힉스필드 영상 제작, AI 시네마틱 비디오, or image-to-video."
---

# 🎬 Higgsfield MCP × Seedance 2.5 Neurosymbolic Video Skill (`v2.5.0`)

## ⚡ 0. JEV 3초 직관 브리핑 (3-Second Intuitive Briefing Standard)
모든 Seedance 2.5 영상 기획·생성 보고 시 최상단에 아래 3요소를 선제 제시한다:
1. **AI 추천 행동 ($M=1$)**: 검증된 `mode`(`t2v` / `omni_reference` / `video_edit` / `video_extension`), 해상도·길이, 네이티브 오디오(`ON`), 필요 크레딧 및 생성된 MP4 URL / 로컬 파일 경로.
2. **AI 버린 행동 ($M=0$)**: 10-CEL 심볼릭 방화벽이 자동 교정한 함정(예: 레퍼런스 이미지 첨부 시 `t2v` → `omni_reference` 자동 승격, 부정어 프롬프트의 광학 긍정문 치환, 잔여 크레딧 초과 사전 차단, 의료법 제56조 과장 표현 필터링).
3. **결정 신뢰도 점수**: NDB Value Index (`/100`) 및 Virality Predictor(`brain_activity`) 훅/유지율 점수.

---

## 🏗️ 1. 아키텍처 개요 (Higgsfield MCP + Neurosymbolic Left-Brain Engine)

본 스킬은 **Higgsfield 공식 원격 MCP (`https://mcp.higgsfield.ai/mcp`)** 및 로컬에 인증 완료된 **`higgsfield` CLI** 위에 **0-Dependency Python Stdio MCP 서버(`higgsfield-seedance-mcp`)**와 **10-CEL 신경기호학 컴파일러**를 결합한 세계 최고 수준의 시네마틱 영상 생성 시스템입니다.

| 계층 | 구성 모듈 | 핵심 역할 |
| :--- | :--- | :--- |
| **MCP Tool Layer** | `scripts/higgsfield_seedance_mcp_server.py` | Antigravity / Claude Code / Gemini CLI에서 즉시 호출 가능한 6대 표준 MCP 도구 제공 (`higgsfield-seedance` 서버) |
| **Left-Brain Symbolic Gate** | `scripts/seedance_neurosymbolic_engine.py` | Higgsfield 서버의 **10대 공식 CEL 제약식** 사전 검증, `t2v`↔`omni_reference` 자동 라우팅, 크레딧 잔액 방화벽, 의료법 제56조 안전 게이트 |
| **SQLite Ontology & Ledger** | `data/seedance_2_5_ontology.db` | 10대 CEL 규칙, 5대 시네마틱 카메라 프리셋, 모든 비용 견적·렌더링 이력(`generation_ledger`) 영구 추적 |
| **Post-Production Bridge** | `master_mp4_for_kakaotalk()` + `brain_activity` | 카카오톡 공유 시 음성이 찢어지지 않는 `48kHz / -15 LUFS / -2.5 dBTP / +faststart` 마스터링 및 뇌활성도 기반 바이럴 예측 |

---

## 📐 2. Seedance 2.5 (`seedance_2_5`) 핵심 스펙 & 실측 크레딧 매트릭스

### 2.1 지원 파라미터 규격
- **길이 (`duration`)**: `4초 ~ 30초` 단일 롱테이크 지원 (기본 `5초`)
- **해상도 (`resolution`)**: `480p`, `720p`, `1080p`, `4k`
- **화면비 (`aspect_ratio`)**: `auto`, `21:9`, `16:9` (가로 시네마틱), `9:16` (릴스/쇼츠), `1:1`, `4:3`, `3:4`
- **네이티브 오디오 (`generate_audio`)**: 기본 `true` (**Seedance 2.0과 달리 `seedance_2_5`는 `generate_audio=true`를 정식 지원하며 추가 크레딧 비용이 `0`원!**)
- **4대 작동 모드 (`mode`) & 10-CEL 핵심 규칙**:
  1. **`t2v` (Text-to-Video)**: 순수 프롬프트 전용. 단 1개의 미디어라도 넣으면 에러가 나므로 엔진이 자동으로 `omni_reference`로 승격 처리함(`CEL-01`).
  2. **`omni_reference` (초거대 멀티모달 레퍼런스)**: 최대 **총 50개 레퍼런스**(`image_references` + `start_image` + `end_image` 합계 최대 **30장**, `video_references`, `audio_references` 립싱크/사운드 매칭) 동시 입력 가능(`CEL-02, 03, 08, 09`).
  3. **`video_edit` (비디오 편집)**: 정확히 `1개`의 `video_references` 필수(`CEL-04`).
  4. **`video_extension` (앞/뒤 영상 연장)**: `video_references` 1개 이상 + `extension_mode` (`forward` 또는 `backward`) 필수(`CEL-05, 06, 07`).

### 2.2 실측 크레딧 단가표 (Higgsfield Live Billing 기준)
| 모드 / 해상도 | 초당 크레딧 | 5초 비용 | 15초 비용 | 30초 비용 | 추천 용도 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`draft=true` @ `720p`** | **3 cr/s** | **15 cr** | **45 cr** | **90 cr** | **1단계 스토리보드/구도 초고속 프리비즈 (57% 절감)** |
| **`standard` @ `720p`** | **7 cr/s** | **35 cr** | **105 cr** | **210 cr** | SNS/카카오톡 모바일 공유 실전 마스터 |
| **`standard` @ `1080p`** | **16 cr/s** | **80 cr** | **240 cr** | **480 cr** | 유튜브·병원 홍보·런칭 필름 풀HD 마스터 |
| **`standard` @ `4k`** | **28 cr/s** | **140 cr** | **420 cr** | **840 cr** | 대형 LED 월·학회/어워즈 오프닝 시네마 마스터 |

> **💡 Draft-to-Final 2단계 크레딧 절약 전략**: 긴 영상이나 까다로운 구도는 먼저 `--draft` (`720p`, 5초=15 cr)로 모션을 확인한 뒤, 승인된 Job UUID를 `--draft-job-id <UUID>`로 넘겨 `1080p`/`4k` 본편으로 승격하십시오(`draft`와 `draft_job_id` 동시 사용 금지는 `CEL-10`이 자동 방어).

---

## 🛠️ 3. MCP 도구 (6종) 및 CLI 빠른 실행 명령어

### A. MCP 서버 도구 (`higgsfield-seedance` MCP Server)
1. `higgsfield_account_status`: 현재 로그인된 계정(`sunjongos@gmail.com`), 플랜, 잔여 크레딧 실시간 조회
2. `seedance_2_5_compile_and_audit`: 크레딧 소모 0원 — 10-CEL 검증 + 모드 자동 라우팅 + 5축 시네마틱 프롬프트 컴파일
3. `seedance_2_5_estimate_cost`: 크레딧 소모 0원 — Higgsfield 서버 실시간 비용 견적 + 잔액 부족 시 대안 자동 제시
4. `seedance_2_5_generate_video`: Seedance 2.5 원스톱 영상 생성 + 로컬 MP4 다운로드 + 카카오톡 `48kHz / -2.5dBTP` 마스터링
5. `higgsfield_job_inspect`: 진행 중이거나 완료된 Job 목록/상태 조회 및 재대기(`wait`)
6. `higgsfield_virality_predict`: 완성된 영상의 초반 훅(Peak Hook %), 지속력(Sustain %), 시각피질 집중도 분석(`brain_activity`)

### B. 터미널 CLI 직접 실행 (`seedance_neurosymbolic_engine.py`)
```powershell
# 1. 계정 및 잔여 크레딧 조회
python -X utf8 scripts/seedance_neurosymbolic_engine.py status

# 2. 크레딧 소모 없는 사전 CEL 감사 & 실시간 비용 견적 (5축 카메라 프리셋 적용)
python -X utf8 scripts/seedance_neurosymbolic_engine.py cost `
  --prompt "미래지향적인 스마트 병원 로비로 아침 햇살이 들어오고 의료진이 환자와 따뜻하게 눈을 맞추며 인사하는 장면" `
  --preset medical_precision --duration 5 --resolution 720p --aspect-ratio 16:9

# 3. 이미지 레퍼런스(첫 프레임 고정) -> Seedance 2.5 영상 생성 + 다운로드 + 카톡 무결점 오디오 마스터링
#    (--start-image 첨부 시 엔진이 자동으로 mode=omni_reference로 승격!)
python -X utf8 scripts/seedance_neurosymbolic_engine.py generate `
  --prompt "카메라가 천천히 피사체를 향해 달리-인하며 배경의 빛망울이 부드럽게 흔들린다" `
  --start-image ./hero_frame.png --preset cinematic_dolly `
  --duration 8 --resolution 1080p --download-dir ./outputs --kakao-safe

# 4. 완성 영상 바이럴 훅/유지율 점수 측정 (Virality Predictor)
python -X utf8 scripts/seedance_neurosymbolic_engine.py virality ./outputs/final.mp4
```

---

## 🎥 4. 5대 시네마틱 카메라 프리셋 (`--preset`)
- `cinematic_dolly`: 35mm 아나모픽 프라임 렌즈, 전동 달리 푸시-인, 골든아워 볼류메트릭 림 라이트
- `medical_precision`: 85mm 클리니컬 시네마 렌즈, 짐벌 트래킹, 신뢰감을 주는 자연 채광 병원 톤 (남양주백병원 홍보 최적)
- `product_keynote`: 50mm 스튜디오 프라임, 애플 키노트 스타일 오비탈 아크 샷 & 다크 옵시디언 반사광
- `ugc_vertical_hook`: 24mm 아이레벨 자연광, 9:16 릴스/쇼츠 초반 1초 시선 고정용 UGC 톤
- `epic_aerial`: 18mm 광각 FPV 드론 크레인 리빌, 구름 사이 빛내림(God-rays) 및 웅장한 공간감
