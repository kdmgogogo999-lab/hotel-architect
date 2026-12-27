# 몽글몽글 호텔 아키텍트 — M3 · WebGL ZERO 3D 프리렌더 아이소메트릭 스프라이트 엔진 (2026-12-25)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**배포 파일**: `mini-apps/hotel-tycoon/index.html` (307 KB, 단일 페이지) + 아틀라스 5개(`m3_atlas_0~3.webp` 4장 + `m3_atlas_shadow.webp`) **총 1,525 KB**
→ 미니앱 폴더 전체 **7.6 MB** (기존 `stage1~5.png` 5.9MB 포함, 한도 20MB 안). **외부 CDN·Three.js 런타임 0 (three-inline 670KB 제거, 페이지 307KB)**
**백업**: `hotel-architect-project/backup/m3_index.html` (이번 빌드), `backup/m2_2_index.html` (직전 M2.2), `backup/m1_index.html` (시뮬레이션 코어 원본)
**빌드**: `python3 hotel-architect-project/build_m3.py` (M1 백업 + `m2_parts/m3_view.js` + `m2_parts/m3_ui_extra.js` + `m2_parts/m3_style_extra.css` + `bake_m3.py`가 만든 `m3_meta.json` 인라인)
**베이킹**: `/workspace/tmp/pw/bin/python hotel-architect-project/bake_m3.py` → `hotel-architect-project/bake_out/atlas_*.png`(원본) + `mini-apps/hotel-tycoon/m3_atlas_*.webp` + `hotel-architect-project/m3_meta.json`

---

## 1. 왜 M3인가 (실기기 스샷 근거)
동명님 Android 폰 스샷(`attachments/2026-12-25/1000062525-...jpg`): `BUILD=M2.2 | S1 JS_OK | JS=OK | THREE=160 | GL=null | RENDER=PENDING | MODE=2D`, `webgl2:null · webgl:null · experimental-webgl:null` → **Pickle 앱 Android 미니앱 WebView 자체가 WebGL을 차단**. Three.js를 아무리 고쳐도 폰에서 켜지지 않으므로, **WebGL 없이 Canvas 2D로 진짜 3D(Three.js r160) 프리렌더 스프라이트를 그리는 `M3-ISO` 엔진**으로 전환.

## 2. 베이킹 (`bake_m3.py` + `bake_m3_runner.js`)
- M2.2 빌드(`backup/m2_2_index.html`)에 `window.__HA_BAKE__` 노출 블록만 끼워 하네스(`bake_m3_harness.html`) 생성 → **실제 M2.2의 3D 빌더 그대로** 사용:
  `H3_MAT`·`h3Mat`·`H3TEX`(절차적 PBR 텍스처)·`h3GetModel`(108종 가구 `h3BuildItem`)·`h3GetScaffold`·`h3GuestModel`(120종 손님)·`h3StaffModel`(5역할)·`h3MakeCharGroup`·`H3MB`/`H3CB`.
- Playwright Chromium(SwiftShader WebGL)에서 **OrthographicCamera · 방위 45° · 앙각 42°**(동물의 숲 3/4 탑다운), `S=96 px/world unit`, `alpha:true`, ACESFilmic 톤매핑 + 아침 08:30 라이트 키프레임(`H3_LIGHT_KEYS` 보간)·히미·해·필 라이트를 그대로 적용해 투명 PNG로 렌더 → 2048폭 shelf 패킹 → WebP q86.
- **685 프레임**:
  - 바닥 6종 × 회전 4종 = 24 (`fl:<type>:<0..3>` — grass/road(석재 입구 길)/wood/carpet/marble/spa, 1.004 겹침으로 이음매 제거)
  - 슬림 벽(0.42 두께·캡·걸레받이·창) 16 링크 마스크 × 창 4상태(없음/S/N/둘) = 64 (`wall:<mask>:<win>`) — M2.1 벽 조립 로직 그대로(직선/모서리/T자/기둥)
  - 문 틀+경첩 문짝 × 가로/세로 × 각도 5단계 = 10 (`door:h|v:0..4`) → 문 여닫힘 애니메이션
  - 가구 **108종 전수 × 회전 4방향** = 432 (`item:<id>:<0..3>`) + `maxY`·라이트 앵커(`lights`) 메타
  - 공사 가림막 비계(발자국 크기별) 4 (`scaf:WxH`)
  - 손님 120종족×아키타입 = 120 (`guest:<rosterIdx>`) + 직원 5역할 × 머리스타일 4 = 20 (`staff:<role>:<style>`)
  - 정원 소품: 나무 2·벚꽃나무 1·덤불 2·꽃 2·울타리(2칸분)·디딤돌·입구 안내 아치(`arch`, M2와 같은 `signMat` 간판)
  - 접지 그림자용 소프트 블롭 1 (`shadow`, 128×76)
- 메타(`m3_meta.json`, 35KB)는 빌드 시 `const M3_META = {...}` 로 **index.html 안에 인라인**(별도 fetch 없음). 아틀라스는 `m3_atlas_*.webp` 상대경로(폴더 루트에 평평하게 두어 mini-app 업로드가 확실히 함께 전달).

## 3. `M3-ISO` 런타임 엔진 (`m2_parts/m3_view.js`, 순수 Canvas 2D)
- **WebGL 전혀 사용 안 함** — `#m3Canvas` 2D 컨텍스트. `devicePixelRatio`(최대 2)에서 ppu 48 = 베이킹 96px과 1:1 픽셀 매칭(선명).
- **등각 투영**: `px=(dx−dz)·0.7071·ppu`, `py=((dx+dz)·0.7071·sin42° − y·cos42°)·ppu`; 역투영 `screenToTile`로 정확한 타일 히트.
- **깊이 정렬(화가 알고리즘)**: 바닥(외곽 잔디 링→부지) → 구역 색면 → (x+z) 오름차순으로 벽·문·울타리·나무·가구·캐릭터(동률 시 벽→가구→캐릭터) → 시간대 틴트/밤 글로우 → 라벨·말풍선·배지·선택·미리보기.
- **타일 캐시**: 타일 시그니처 변경 시에만 벽 마스크·창 상태·문 방향·바닥(벽/문 타일은 M2처럼 가장 가까운 실내 바닥 상속 BFS) 재계산(70ms 디바운스).
- **가구 상태**: `pending_build`(반투명 고스트) / `building`(고스트+비계+진행바) / `dirty`(오염 얼룩+🧹) / `broken`(흔들림+🔧) / `in_use`(초록 펄스 링). 벽걸이 가구는 M2와 동일하게 벽면 스냅 오프셋 0.42·회전 보정. 선택 시 등각 3D 바운딩 박스.
- **캐릭터**: 이동 방향에 따른 좌우 반전 + 통통 튀는 보브, 접지 그림자, 직원 이름표·손님 말풍선·선택 링.
- **카메라**: 한 손가락 팬(드래그)·두 손가락 핀치 줌(지면 고정점 추적)·휠 줌·`＋/－/⌖` 버튼. 확대 시(`ppu>74`) 벽 높이 0.72로 낮춰 방 안 가독성 확보. ↺/↻ 회전 버튼은 프리렌더 고정 방위라 숨김.
- **시간대**: `M3_LIGHT_KEYS` night 값으로 multiply 틴트(낮 미세 웜 → 노을 주황 → 밤 인디고) + `lighter` 오렌지/램프 앵커·창문·입구 랜턴 글로우 + 반딧불.
- **오버레이**(M2 이식): 구역 라벨(★등급/⚠사유), 입구 라벨, 가구 상태 배지·진행바·🚫막힘, 손님 말풍선, 직원 이름표/버블, 구역 드래그 크기 라벨, 가구 배치 고스트(발자국 파랑/빨강), 페인트 호버 셀, 플로팅 텍스트, 알림칩 점프 포커스 링.
- **진단**: 빨간 `GL=null` 배지 없음. 우하단 민트 알약 **`M3 · 3D ISO`**(탭 → 진단 모달: `BUILD=M3 | S1 JS_OK | JS=OK | ISO=READY | RENDER=OK | MODE=3D` + `__HA_DIAG__` JSON + env). `window.__HA_DEBUG__()` → `{mode:'3d-iso', build:'M3', engine:'M3-ISO', frames, atlases, imgLoaded, ppu, fps, ...}`. ResizeObserver+주기 갱신으로 독 높이가 변해도(필터바 등장) 배지가 탭 바와 겹치지 않음.
- 초기화 실패(이미지/메타 없음 등) 시에만 구형 2D 폴백 + 빨간 배지(헤드리스 QuickJS `ui_smoke`가 이 경로).

## 4. 빈 부지 시작 (사용자 추가 요구 반영)
> `"내가 배치하기전까지는 아무것도 없어야해 하나하나 배치하는맛이있게"`
- **브라우저 새 게임 = 빈 부지**: `newEmptyGame()` — `buildTiles()`로 **잔디 20×16 + 맨 아래 석재 입구 길(road) + 입구(7,15)** 만 존재. 구역 0·가구 0·손님 0. 프런트·청소·건설 스타터 직원 3명은 입구에 대기(무료). **초기 자금 7,062원**(기존 샘플 프리셋 BOM 기준 `(builtCost+staffBOM+opex10)×1.2` 그대로라 넉넉).
- **`verify_m1.py` 18/18 유지**: `newGame()`(샘플 호텔 3객실+로비+침대+프런트+직원3)은 그대로 두었고, 헤드리스(`window.__HA_HEADLESS__`)·`?preset=1` URL 에서만 `newGame()` 사용. 브라우저 기본 부트(`!loadState()`)는 `newEmptyGame()`. `window.__HA.newEmptyGame` 도 노출.
- **온보딩 가이드 Pill**(`m3_ui_extra.js`) — 빈 부지 단계별 + 버튼 한 번으로 해당 도구 자동 선택:
  1️⃣ 🟩 구역 ▸ 🛎️ 로비 칠하기 → 2️⃣ 🧱 벽 세우기 → 3️⃣ 🚪 문 달기 → 4️⃣ 🛋️ 프런트데스크 → 5️⃣ 🟩 객실 구역 → 6️⃣ 🛋️ 침대 → 목표 1 진행도. (로비·객실이 valid 되면 기존 목표 카피로 복귀, `ha_m3_guide` 저장)
- **운영 탭**: `🌱 새 빈 부지로 시작` 카드(확인 모달 `openEmptyModal`) 추가. `🔄 새 게임`(초기화)도 빈 부지로 시작. 기존 저장(localStorage A/B 슬롯)과 미니앱 state 25개 값은 **삭제하지 않음** — 예전 프리셋 저장이 남아 있으면 그대로 열리고, 운영 탭의 `새 빈 부지로 시작`으로 새로 시작하면 됨.
- 첫 화면 카메라: 빈 부지일 때는 입구 길·울타리·아치·대기 직원이 보이도록 `(entry.x−0.2, entry.y−4.2)`, ppu 44로 프레이밍.

## 5. 검증 결과 (전부 `--disable-webgl --disable-webgl2 --disable-3d-apis`, 390×844 DPR2)
| 검증 | 결과 |
|---|---|
| `python3 hotel-architect-project/tests/verify_m1.py` | **18/18 passed** (테스트 무수정) |
| `python3 hotel-architect-project/tests/ui_smoke.py` | **예외 0** (`smoke finished without exceptions`) |
| `hotel-architect-project/tests/m3_check.py` | **OK** — 부트 `mode:3d-iso`, `imgLoaded:5`, `imgFailed:0`, 배지 `M3 · 3D ISO`, 빈 상태(구역0·가구0·직원3·현금 7,062), 가이드 클릭→구역 도구, 드래그로 로비 구역 생성, 벽 6칸·문 3칸 페인트, 팬 이동, 핀치 줌(ppu 44→87.7), 프리셋 `newGame()` 후 손님2·직원3 렌더, 화면 내 가구 탭 선택→점검 패널 표시. 콘솔/페이지 에러 0 |
| `hotel-architect-project/tests/m3_flow.py` | **OK** — 빈 부지에서 **포인터만으로** 로비 4×2 구역→벽 16칸(둘레)→문 1개→LOB01 배치→건설 인부가 시공(`ready`)→**로비 구역 valid(2★)**. 진단 모달, 운영 탭 `새 빈 부지로 시작`→빈 상태, 리로드 후 빈 상태 유지, 기존 프리셋 저장(4구역·10가구) 로드 유지, `새 게임` 모달→빈 부지. 에러 0 |
| 프레임 | 헤드리스(WebGL 차단) Canvas 2D **47~60 fps** (390×844 DPR2) |
| 스크린샷 | `screenshots/m3_nowebgl_empty_start.png` (실제 첫 화면 빈 부지), `screenshots/m3_nowebgl_built_sample.png` (프리셋 샘플: 벽·문·창·바닥·침대·소파·화분·프런트·손님/직원). 보조: `tmp3d/m3_built_closeup.png`, `m3_built_sunset.png`, `m3_built_night_overview.png`, `m3_flow_lobby.png` |

## 6. 남은 확인 항목 (실기기)
- Android 실기기에서 아틀라스(2048×~2000 WebP 4장+shadow) 디코딩 메모리(장당 ~16MB)와 캔버스 2D 프레임레이트(특히 3x 배속·손님 다수). 필요 시 아틀라스 1024 분할·베이킹 S 축소로 조정.
- 확대(ppu≥74) 시 스프라이트가 베이크 해상도(96px/unit) 이상으로 2배 업스케일되어 약간 부드러움 — 필요하면 고배율 전용 소형 아틀라스 추가 가능.
- `?preset=1` 로 열면 예전 샘플 호텔(3객실)로 시작(검증/시연용). 일반 오픈은 빈 부지.
