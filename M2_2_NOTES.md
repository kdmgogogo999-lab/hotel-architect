# 몽글몽글 호텔 아키텍트 — M2.2 WebGL 정밀 진단 & 호환성 강화 노트 (2026-12-25)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**빌드 결과**: `mini-apps/hotel-tycoon/index.html` — **1,116,087 chars (1,128,814 bytes, ~1.08 MB), 단일 파일**
**백업**: `hotel-architect-project/backup/m2_2_index.html` (이번 빌드 스냅샷), `backup/m2_1_index.html` (직전 배포본)
**빌드**: `python3 hotel-architect-project/build_m2.py` (M1 백업 `backup/m1_index.html` + `m2_parts/*`)

---

## 1. M2.2 진단 배지 · 부트스트랩 · 단계 기록 (GPT #299 `gpt_webgl_diag_spec.md`)

### 1-1. HTML 구조 (스크립트 태그 정합성)
| 태그 | 위치 | 역할 |
|---|---|---|
| `#haDiagBadge` (+`#haDiagModal`) | `<body>` 최상단 (`.app` 앞) | 1줄 진단 배지. 정적 초기 문구 `BUILD=M2.2 \| S0 HTML \| JS=PENDING \| THREE=PENDING \| GL=PENDING \| RENDER=PENDING \| MODE=PENDING`, 탭 → 상세 모달(`#haDiagText` 선택 가능 + `복사` `#haDiagCopy` / `닫기` `#haDiagClose`) |
| `<script id="ha-boot">` | 배지 바로 뒤 | `window.__HA_DIAG__` 생성, `S1 JS_OK`, `window.addEventListener('error', …, true)` / `unhandledrejection` / `securitypolicyviolation` 기록(최대 12건), 배지 렌더(`__HA_DIAG_REFRESH__`)·모달·복사 |
| `<script id="three-inline">` | 종전 그대로 (인라인 three.min.js r160) | — |
| `<script id="ha-boot-three">` | three-inline **직후** | `S2 THREE=160` / `THREE=MISSING` + `typeof THREE`, `window.THREE` 검사 |
| `<script>` (무id, 유일) | 종전 그대로 | 시뮬레이션/UI 본문 (`verify_m1.py`·`ui_smoke.py`의 `r'<script>(.*)</script>'` 정확히 이 블록만 잡음 — 테스트 무수정) |
| `<span id="haBuildEnd" data-build-end="M2.2" hidden>` | `</body>` 직전 | 정적 끝 sentinel (주석 아님) |

### 1-2. 배지 상태
- **부팅 전 / 초기**: 상단 펼침, 어두운 배경, 정적 1줄 문구 그대로.
- **3D 정상**(`mode:'3D'`, 기록된 error 0): 우하단 뷰포트 안(독 위) `M2.2 · 3D OK` 작은 초록 알약(9px, opacity .8, 실측 72×16px @ (310, 705) — 390×844에서 독·가이드 필과 겹치지 않음). 탭하면 상세 모달.
- **2D 폴백/오류**: 상단에 빨간 배지로 펼쳐져 한 스샷에 원인 전체가 보임 — 1줄(아래) + 원인·프로브·시도 이력.
  - 실측(Chromium `--disable-webgl --disable-webgl2 --disable-3d-apis`):
    `BUILD=M2.2 | S1 JS_OK | JS=OK | THREE=160 | GL=null | RENDER=PENDING | MODE=2D`
    + `3D 비활성 · WebGL 오류: Error creating WebGL context. / disabled by enterprise policy or commandline switch · 2D로 표시 중 | ERR: GL: … | webgl2:null(disabled by …) · webgl:null(…) · experimental-webgl:null(…) | try1:… · try2:…` (374×151px, 상단 고정)
- 상세 모달: 1줄 요약 + 원인 + `__HA_DIAG__` 전체 JSON + env(UA/화면/dpr/inner/url/`buildEnd`). 텍스트는 `user-select: text`라 길게 눌러 복사 가능.

### 1-3. `h3CreateView()` WebGL 프로브·옵션·단계 기록 (`m2_parts/m2_3d_view.js`)
1. **프로브** `h3ProbeGLApi()`: `webgl2` / `webgl` / `experimental-webgl` **각각 새 캔버스**(8×8)로 `getContext(kind, {failIfMajorPerformanceCaveat:false, stencil:false, preserveDrawingBuffer:false, antialias:false, alpha:false, depth:true})`.
   - 캔버스마다 `webglcontextcreationerror` 리스너로 `statusMessage` 포착 → `glProbes[i].status = 'null(<statusMessage>)'` (성공 시 `OK` + RENDERER/VENDOR/VERSION/MAX_TEXTURE_SIZE).
   - 성공 즉시 `WEBGL_lose_context.loseContext()`로 테스트 컨텍스트 해제.
2. **렌더러**: 프로브와 **별도의 새 캔버스**(`#ha3dCanvas`)에서 `THREE.WebGLRenderer` 생성. `glAttempts` 2단계 모두 필수 옵션 포함
   `{antialias:false, alpha:false, stencil:false, preserveDrawingBuffer:false, failIfMajorPerformanceCaveat:false, depth:true}` (+1차 `powerPreference:'default'`). 캔버스에 `webglcontextcreationerror` 리스너 부착, 시도별 성공/실패를 `glAttempts`에 기록.
3. `renderer.getContext()`가 `WebGL2RenderingContext`인지(+`capabilities.isWebGL2`)로 `GL=webgl2|webgl` 판정 → `__HA_DIAG__.gl`.
4. **단계별 기록** (`m2_parts/m2_ui_extra.js` `h3InitBoot`):
   - 렌더러 생성 → `GL=…`
   - **첫 `render()`** 호출(try/catch) → `RENDER=OK` 또는 `ERR:…` (실패 시 정리 후 2D 폴백)
   - `#ha3dCanvas.getBoundingClientRect()` → `RECT=390x707` (0이면 error 기록)
   - 성공 시 `MODE=3D`, 실패/예외 시 `MODE=2D` + `h3ShowDiag`
   - 런타임 render 예외(메인 루프 try/catch)도 `RENDER=ERR:…` + `MODE=2D` 기록. M2.1의 좌하단 `#ha3dDiag` 알약은 M2.2 배지가 있으면 중복 표시하지 않음.
5. `window.__HA_DEBUG__()`: 기존 3D 통계에 `build:'M2.2'`, `gl`(3D) 및 `diag`(요약+glProbes+glAttempts+errors) 추가.

## 2. 뮤즈(#298) UX 2건

### 2-1. 알림 배지 탭 → 문제 위치 카메라 점프 + 링 하이라이트
- `updateHud`의 알림 생성(빌드 시 치환)이 배지마다 점프 좌표를 붙임: `data-ax`/`data-ay`(타일 중심 월드 좌표)/`data-ar`(강조 반경).
  - 미완성 구역: 첫 invalid 구역 중심·반경 / 막힌 작업: `targetUid` 가구(또는 구역) 중심 / 고장·청소 대기: 첫 해당 가구 중심.
  - 배지에 `.jump` 클래스 + `›` 표시.
- 이벤트 위임 리스너(`#alertStrip`, `m2_ui_extra.js`): 탭 → 3D는 `view3d.focusTile(x, z, r)` — 카메라 타깃 이동, `distT>18`이면 14로 당김, 오버레이에 4.4초 펄스 링(주황 `#e86b58`, 28각형, 페이드). 2D 폴백은 `centerOnTile` + 토스트.
- 검증: 알림 탭 → 카메라 `(8.4, 9.2) → (3.5, 6.5)`, dist `24.8 → 14.29`, 스크린샷 `screenshots/m22_alert_jump.png`에서 객실 둘레 링 확인. 2D 폴백에서도 클릭 시 pageerror 0 + 토스트.

### 2-2. 카메라 시인성 — 근접 시 벽 낮춤 (가벼운 폴리싱)
- 0.42 슬림 벽은 그대로 유지. `cam.dist < 15`로 가까이 들어가면 벽 메시(plaster/캡/걸레받이/창문)와 문틀 그룹의 `scale.y`를 0.7까지 부드럽게 낮춰(≈0.645→0.45) 방 안 가구가 가려지지 않게 함. 넓은 조감(dist≥15)은 기존 실루엣 100% 그대로(기본 시작 화면 육안 변화 0 — `m22_start.png` vs `m21_start.png`).
- `screenshots/m22_closeup.png`에서 낮아진 벽 확인(dist 8.0).

## 3. 검증 결과 (2026-12-25, 헤드리스 Chromium 390×844 DPR2 + SwiftShader)
| 검증 | 결과 |
|---|---|
| `python3 hotel-architect-project/tests/verify_m1.py` | **18/18 passed** (테스트 스크립트 무수정) |
| `python3 hotel-architect-project/tests/ui_smoke.py` | **예외 0** (`[ui] smoke finished without exceptions`) |
| `<script>` 정합성 | `ha-boot`(1) · `three-inline`(1) · `ha-boot-three`(1) · 무id `<script>`(1) · `</script>`(4), 외부 `src` 0, sentinel `data-build-end="M2.2"` ✓, 정적 배지 문구 ✓ |
| **정상 3D 부팅** | `__HA_DEBUG__()` → `mode:'3d'`, `build:'M2.2'`, `gl:'webgl2'`, `three:'160'`, `initError:''`, calls 158 · tris 219,214 · view 390×644 · hour 8.70. `__HA_DIAG__` → `s1:'JS_OK'`, `s2:'THREE=160'`, `three:'160'`, `gl:'webgl2'`, `render:'OK'`, `rect:'390x707'`, `mode:'3D'`, `errors:[]`, `glProbes` 3종 모두 `OK`(WebGL 2.0 / WebGL 1.0 / WebGL 1.0). 배지 `state:'ok'` `M2.2 · 3D OK` 72×16 @ (310,705). **콘솔 error 0, pageerror 0** |
| 배지 탭 → 모달 | `#haDiagModal` 표시, `#haDiagText` 1,347자(요약+`__HA_DIAG__` JSON+env), `복사`/`닫기` 동작. 스샷 `tmp3d/m22_modal.png` |
| **WebGL 강제 차단** (`--disable-webgl --disable-webgl2 --disable-3d-apis`) | `__HA_DEBUG__()` → `mode:'2d-fallback'`, `gl:'null'`, `diag.mode:'2D'`, `errors:['GL: Error creating WebGL context. / disabled by enterprise policy or commandline switch']`, `glProbes` 3종 `null(…statusMessage…)`, `glAttempts` 2회 실패 기록. 배지 상단 펼침 `GL=null … MODE=2D` (374×151 @ y=6). 스샷 `screenshots/m22_diag_fallback.png`, 모달 `tmp3d/m22_diag_modal.png` |
| 스크린샷 (`read_file` 확인) | `hotel-architect-project/screenshots/m22_start.png` (우하단 `M2.2 · 3D OK` 알약), `m22_diag_fallback.png` (상단 빨간 진단 배지), `m22_alert_jump.png`, `m22_closeup.png` |
| 스크립트 | `tmp3d/m22.py` (전체), `tmp3d/m22_rect.py` (레이아웃 실측), `tmp3d/m22_2dclick.py` (2D 알림 클릭) — `/workspace/tmp/pw/bin/python` |

### 참고 / 남은 확인 항목
- 헤드리스 Chromium(SwiftShader)의 `webgl2` 성공은 **Android 실기기 성공의 증거가 아니다**(GPT #299 명시). 이제 실기기에서 3D가 안 나오면 화면 최상단 빨간 배지의 `GL=…`, `glProbes`의 `statusMessage`(예: "Too many active WebGL contexts", "disabled by …")로 원인이 한 스크린샷에 특정된다 — 사용자 스샷을 받아 `M2_2_NOTES.md`/`__HA_DIAG__` 기준으로 다음 수정.
- 2D 폴백 시 콘솔에 `THREE.WebGLRenderer: A WebGL context could not be created…` error가 시도 횟수만큼 찍힘(WebGL 차단 환경에서만, 의도된 실패 로그). 정상 3D에선 0.
- 배포 시 `clipboard_blocked` 경고(정적 감지: `navigator.clipboard` 사용): 모달 텍스트는 `user-select:text` 선택 영역으로 길게 눌러 복사 가능하고, `navigator.clipboard`가 없는 화면은 `execCommand('copy')` fallback → 실패 시 버튼이 "길게 눌러 복사"로 안내. 모달에 안내 문구 추가.

## 4. 배포
- 1차: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBYtzpdVj60rjh5ElFZU1m74` → `updated` ✓ (25개 저장값 유지)
- 최종(모달 안내 문구 추가 후): 같은 명령 `--seen p4IerbzxtRaSaJRCLhanBBUnfrtD9cUaWiWhmmpSqRxY` → **`updated`** ✓, **25개 저장값 유지** ✓, 새 seen `p4IerbzxtRaSaJRCLhanBBVIFD7uEV0aRjH0Yndz2Bmk`, 폴더 동봉 `stage1~5.png` 5개, 저장 바이트 일치 확인.
