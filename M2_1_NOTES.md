# 몽글몽글 호텔 아키텍트 — M2.1 인라인 수정 & 비주얼 폴리싱 노트 (2026-12-25)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**배포 파일**: `mini-apps/hotel-tycoon/index.html` — **1,105,122 bytes (~1.08 MB), 단일 파일**
- Three.js r160 UMD(`hotel-architect-project/vendor/three.min.js`, 669,884 bytes)를 **페이지 안에 인라인**으로 삽입 (`<script id="three-inline">…</script>`) → 외부/상대경로 스크립트 의존 **0**. 기존 `mini-apps/hotel-tycoon/three.min.js` 중복 번들은 삭제.
- 미니앱 페이지 한도 20,480 KB 대비 여유 충분. 미니앱 폴더 파일 한도(파일당 5,120 KB / 합계 30,720 KB)도 문제 없음.
**백업**: `hotel-architect-project/backup/m2_index.html` (M2 원본, 무수정), `backup/m2_1_index.html` (이번 빌드 스냅샷)
**빌드**: `python3 hotel-architect-project/build_m2.py` (M1 백업 `backup/m1_index.html`의 시뮬레이션 코어는 그대로, `m2_parts/*`·CSS·UI 훅만 주입)

---

## 1. 근본 원인 (사용자 실기기 Android 스크린샷 기준)
- 사용자 스크린샷(`attachments/2026-12-25/1000062434-763339f4e4fb4babbf96a7e18deb8eab.jpg`)에서 M2 부티크 UI·버튼(`↺ ↻ ＋ － ⌖ 📋`, 🔊, 하단 도크)·가이드/탭은 정상인데 **중앙 뷰포트만 구형 2D 평면 `render2D()`로 폴백**돼 있었다.
- 원인 후보 두 가지가 모두 "조용히" 2D로 떨어지는 구조였다:
  1. 상대경로 `<script src="three.min.js"></script>`가 Android 미니앱 WebView에서 로드되지 않으면 `typeof THREE === 'undefined'` → `view3d = null` → 2D 폴백.
  2. `THREE.WebGLRenderer` 초기화가 throw(예: `powerPreference:'high-performance'` 컨텍스트 생성 실패, WebGL 미지원 등)하면 `catch`에서 그냥 `return null` → 2D 폴백. **화면에 아무 안내도 없었음.**
- 추가로 `bootUI()`의 `try { view3d = h3CreateView(); } catch { view3d = null; }` 구조라, 초기화 중간에 예외가 나도 조용히 2D로 떨어졌다.

## 2. M2.1 수정 목록

### 2-1. Three.js 인라인 (상대경로 로드 제거)
- `build_m2.py`가 `vendor/three.min.js`를 읽어 `<script id="three-inline">` 태그로 HTML에 직접 삽입.
  - `three.min.js`에 `</script` / `<script` / `<!--` 문자열이 없음을 빌드 시 확인(없으면 빌드 중단).
  - **일부러 `<script>`가 아닌 `<script id="three-inline">`** 로 감싼 이유: `tests/verify_m1.py`·`tests/ui_smoke.py`의 `re.search(r'<script>(.*)</script>', src, re.S)`가 시뮬레이션/UI 본문(`<script>…</script>`)만 정확히 집도록. (테스트 스크립트는 수정하지 않았고 그대로 18/18 PASS · 예외 0)
- `build_m2.py`의 `three.min.js` 복사 단계 제거, 기존 `mini-apps/hotel-tycoon/three.min.js` 삭제(원본은 `vendor/`에 보존).

### 2-2. WebGLRenderer 초기화 하드닝 + 정직한 진단 필 (무음 폴백 금지)
- `m2_3d_view.js` `h3CreateView()`:
  - 옵션 3단계 재시도(매 시도마다 **새 canvas** — 한 번 컨텍스트 생성에 실패한 canvas는 재시도해도 null):
    1. `{ antialias: true, alpha: false, powerPreference: 'high-performance' }`
    2. `{ antialias: false, alpha: false, powerPreference: 'default' }`
    3. `{ antialias: false, alpha: false }`
  - `renderer.getContext()` 확인, 실패 시 `H3_LAST_ERR`에 메시지 기록 후 `console.error('[HA3D] WebGLRenderer init failed', …)`.
  - `window.devicePixelRatio` 는 `Math.min(H3_PERF.maxPixelRatio=1.5, max(1, dpr))` 로 클램프, 리사이즈 시에도 적응형 화질 단계(`perfTier` 1.5→1.25→1.0)를 유지(`dprForTier()`).
  - `resize()`: `viewport.clientWidth/Height`가 0이면 390×560 폴백, 렌더 루프에서 뷰포트 크기가 달라지면(Android WebView 첫 프레임 0/지연 측정) 자동 재측정·`renderer.setSize` 재호출.
- `m2_ui_extra.js` `h3InitBoot()`: `THREE` 없음 → `3D 비활성: THREE 미로드 · 2D로 표시 중`; 초기화 예외/실패 → `3D 비활성 · WebGL 오류: <메시지> · 2D로 표시 중` 진단 필(`#ha3dDiag`, 좌하단) 표시 + `h3Teardown3D()`로 2D 캔버스 복원.
- `build_m2.py` 메인 루프: `render(rawDt)`를 try/catch로 감싸 **런타임 렌더 예외 시에도** 3D 캔버스 정리 → 2D 폴백 + 진단 필(`3D 오류: <메시지> · 2D로 표시 중`), 루프는 계속 돎.
- `__HA_DEBUG__()`: 3D 정상 시 `mode:'3d'`, 실패 시 `mode:'2d-fallback', error:'…'`. `debug()`에 `mode/hour/initError/three/viewW/viewH` 추가.
- (덤) 뷰포트 안 HUD 요소(카메라 버튼·알림 스트립·점검 패널·가이드 필)에서 시작한 포인터 입력은 카메라 오빗/타일 선택으로 전파되지 않게 `ignorePointerTarget()` 추가 — 줌 버튼을 눌러도 뒤 타일이 선택되지 않음(검증: dist 24.8→21.33, inspector false 유지).

### 2-3. 비주얼 폴리싱
- **슬림 벽**: 벽 두께 0.94(타일 전체 블록) → **0.42** (`H3_PERF.wallThickness`). 이웃 벽/문 타일과 이어진 방향으로 연결 세그먼트를 뽑고, 모서리·T자·끝단에는 살짝 넓은 기둥(0.44, 세그먼트와 z-파이팅 없게 0.01 여유) + 크림 캡(높이 0.065, 오버행 0.08, 베벨) + 월넛 베이스보드. 벽 높이 0.56, 캡 상단 y≈0.645. 노출 벽면 창문은 얇아진 벽면에 맞춰 재배치.
- **문·문턱 바닥**: 벽/문 타일이 바닥 재질을 물려받도록(4방향 BFS 최대 4칸, 가장 가까운 실내 바닥 wood/carpet/marble/spa) → **문 타일 아래 잔디 제거**. 문틀 두께 0.16→0.24, 문 타일 문턱은 0.97 정사각 매트 대신 벽 두께(0.42+0.12) 슬림 월넛/오크 새들. 발코니처럼 실내 바닥이 없는 벽은 기존처럼 잔디.
- **아침 기본 시작**: 시각 전용 오프셋 `H3_START_HOUR = 8.5` — 새 게임은 08:30 아침 햇살로 열림(조명 키 7.8~12.0 사이 보간). HUD 시계(`timeStr`)도 같은 +8.5h 오프셋로 맞춤(`1일차 08:30` 표시). **시뮬레이션 시계(`G.gameTime`, 날짜 롤오버)는 미변경** → verify_m1 18/18 PASS 유지.
- **알림 스트립 컴팩트화**: 3개 배지가 중앙에 3줄로 쌓여 호텔을 가리던 문제 → `.alert-strip`을 상단 좌측(우측 카메라 버튼 54px 확보) **한 줄(높이 19px) 가로 스크롤 스트립**으로 변경(flex-wrap:nowrap, overflow-x:auto, 스크롤바 숨김, 우측 페이드 마스크, 배지 폰트 10px/padding 2px 8px). 스크롤은 `touch-action: pan-x`.

## 3. 검증 결과 (2026-12-25, 헤드리스 Chromium + SwiftShader)
| 검증 | 결과 |
|---|---|
| `python3 hotel-architect-project/tests/verify_m1.py` | **esprima parse OK · QuickJS eval OK · 18/18 PASS** (테스트 스크립트 무수정) |
| `python3 hotel-architect-project/tests/ui_smoke.py` | **예외 0** (boot: `dayPill=📅 1일차 08:30`, 모든 탭/모달/포인터 드래그 OK) |
| 신규 부팅 (390×844, DPR 2 → pixelRatio 1.5) | `__HA_DEBUG__()` → `mode:'3d'`, `three:'160'`, `hour:8.69`, `initError:''`, `contextLost:false`, calls 158 · tris 219,214 · tex 27 · shadowMap 1024 · view 390×644 |
| 스크립트 태그 | `inline#three-inline:669886`, `inline#main:402339` — **외부 script src 0** |
| 캔버스 상태 | `#ha3dCanvas` ✓, `#ha3dOverlay` ✓, `#mapCanvas.style.display='none'`, `#ha3dDiag` 없음(정상) |
| 카메라 버튼 포인터 누수 | `#zoomInBtn` 클릭 → dist 24.8→21.33, inspector false→false ✓ |
| 알림 스트립 (자연 발생 3개: 미완성 1·고장 1·청소 1) | 한 줄, 박스 328×19px, y=85(상단바 바로 아래), scrollWidth=328=clientWidth (3개 모두 한 줄에 들어감) |
| 알림 스트립 (강제 3개 최악 케이스) | 한 줄 328×19px 유지 ✓ |
| 콘솔/페이지 에러 | **0** (fresh·강제알림·클로즈업·선셋 컨텍스트 모두) |
| 2D 폴백 진단 필 (Chromium `--disable-webgl --disable-webgl2 --disable-3d-apis`) | `__HA_DEBUG__()` → `{mode:'2d-fallback', error:'Error creating WebGL context.'}` · `#ha3dDiag` 표시 `3D 비활성 · WebGL 오류: Error creating WebGL context. · 2D로 표시 중` (좌하단 300×35px) · 2D 캔버스 복원(`mapCanvas.style.display=''`, `#ha3dCanvas` 없음) ✓ (`tmp3d/m21_diag.py`) |
| 스크린샷 | `hotel-architect-project/screenshots/m21_start.png` (새 게임 아침 08:44) · `m21_lobby_close.png` (프런트·문 바닥·슬림 벽 모서리) · `m21_rooms_close.png` · `m21_sunset.png` (hour 17.6) · `m21_alerts.png` · `m21_alerts3.png` |
| 렌더 스크립트 | `tmp3d/m21.py`, `tmp3d/m21_shots.py` (`/workspace/tmp/pw/bin/python`) |

### 참고 사항
- 헤드리스 SwiftShader에서 클로즈업 연속 촬영 중 1회 `webglcontextlost` 이벤트가 발생한 적이 있음(복구 토스트 표시). 같은 조건 재실행·스크립트 검증에서는 재현되지 않는 소프트웨어 렌더러 측 일시 현상으로 보이며, M2.1의 `webglcontextlost/restored` 처리(기존)와 렌더 예외 폴백으로 흡수된다. 실기기 하드웨어 GL에서의 복구는 여전히 실기기 확인 항목.
- `mini-apps/hotel-tycoon/` 폴더에 남아 있는 `stage1~5.png`(M0 시절 스크린샷, index.html에서 미참조)는 손대지 않음(업로드 용량 한도 내).

## 4. 배포
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBcHd7wt_Ik8brMZQT3MM0yk`
- 결과: **`updated`** ✓ (`updated_at 2026-12-25T12:06:52Z`, 새 seen `p4IerbzxtRaSaJRCLhanBBYtzpdVj60rjh5ElFZU1m74`), **저장값 25개 유지** ✓, 페이지 바이트 검증 완료. 폴더 동봉 파일: `stage1~5.png`(5개). `three.min.js`는 더 이상 참조하지 않아 업로드에서 빠짐(경고 `files_missing: three.min.js` — 의도된 것).
