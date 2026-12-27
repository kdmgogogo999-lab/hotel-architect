# 몽글몽글 호텔 아키텍트 — M3.3 · 👆 슬라이드 충돌 해결 · 원터치 컴팩트 툴바 (2026-12-26)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**동명님 직접 피드백 (2026-12-26 08:26)**: `"피클아 지금 게임 메뉴나 아이콘을 누르기위해서 슬라이드를 하면 자꾸 피클 메인메뉴가 나와"`
**배포 파일**: `mini-apps/hotel-tycoon/index.html` (356,104 bytes, 단일 페이지) + 아틀라스 5장·stage 5장(변경 없음)
**빌드**: `python3 hotel-architect-project/build_m3.py` (M1 백업 + M3 parts + 신규 `m2_parts/m3_33_toolbar.js` + `m3_meta.json` 인라인)
**백업**: `backup/m3_3_index.html`·`m3_3_build_m3.py`·`m3_3_m3_style_extra.css`·`m3_3_m3_ui_extra.js`·`m3_3_m3_view.js`·`m3_3_m3_33_toolbar.js` (이번 빌드 산출물; 직전 M3.2 원본은 `backup/m3_2_*` 그대로)
**배포**: `mini-app update e087ab6f-…` → `ok: updated` · **"Its 26 saved values are kept"** · 배포 전후 저장 키 **26/26 동일** · `mini-app pull` 바이트 일치
**신규 산출물**: `m2_parts/m3_33_toolbar.js`, `tests/m33_qa.py`, `data/m33_qa_report.json`, `screenshots/m33_build_tab.png`, `screenshots/m33_zone_tab.png` (+ `m33_item_sheet.png`, `m33_real_saved_boot.png`, `m33_360_build.png`, `m33_360_zone.png`)

---

## 1. 구현 내용

### ① 하단 툴바 — 가로 슬라이드 의존성 제거 (근본 해결)

기존 `renderStrip()` 은 `.tool-strip { display:flex; overflow-x:auto }` 로 카드가 82px씩 가로로 이어져, 건설 10개 = **874px**, 구역 8개 = **728px**, 가구 108개 = **10,216px** 이었다(390px 화면에서 옆으로 밀어야 보임 → 그 가로 스와이프가 피클 호스트의 메인메뉴 열기 제스처로 가로채짐).

`build_m3.py` 가 `renderFilterBar()`~`renderStrip()` 전체를 **2줄 컴팩트 그리드**로 교체:

| 탭 | 그리드 | 보이는 것 | 390px `scrollWidth/clientWidth` | 360px |
|---|---|---|---|---|
| 🧱 **건설** | **5열 × 2줄 (10개)** | 이동/선택·벽 세우기·문 달기·원목 마루·호텔 카펫·대리석·스파 타일·잔디·철거·자동벽(**전부 한눈에** · 자동벽 카드는 `자동 ON/OFF`) | **362 / 362** | **332 / 332** |
| 🟩 **구역** | **4열 × 2줄 (8개)** | 객실·로비·레스토랑·바·스파·헬스장·백오피스·구역 지우기 (**7종 전부 한눈에** · 미해금은 `🔒 N단계` 흐림) | **362 / 362** | **332 / 332** |
| 🛋️ **가구** | **3열 × 2줄 (6개)** | 인기 바로가기 5개(`간이 매트`·`원목 싱글침대`·`프런트데스크`·`대형화분`·`협탁`) + **`📚 전체 가구 108종 ▾`** 카드 | **362 / 362** | **332 / 332** |
| 👥 **직원** | **5열 × 1줄 (5개)** | 프런트·청소·인부·수리공·서버 (`N명 · 고용비`) | **362 / 362** | **332 / 332** |
| 📊 **운영** | **4열 × 2줄 (8개)** | 일일 정산·리뷰·목표 5단계·평판 5요소·직원 목록·지금 저장·**작은 고시원(추천 · 튜토리얼)**·**완전 빈 부지(처음부터 배치)** | **362 / 362** | **332 / 332** |

- 카드 최소 터치 영역: 390px 69.2×51.1px (건설 5열) · 360px 63.2×48.1px — 전부 ≥ 44px, 글자 잘림(`clipped`) **0**.
- 카드 구조는 기존 `cardHtml()` 그대로(`tool-emoji`/`tool-name`/`tool-cost`)라 `#toolStrip .tool-card[data-tool]` 셀렉터·`active` 클래스·`ui_smoke`/`m32_qa`/`m3_flow` 셀렉터 호환.
- 탭을 바꾸면 열려 있던 가구 시트는 자동으로 닫힘(`setMode` → `m33CloseSheet()`).
- 가구 탭에서 시트로 인기 목록에 없는 아이템을 고르면, 5번째 바로가기 자리에 **그 아이템이 `active` 로 표시**(예: `퀸 우드침대`). 시트를 다시 열면 그 카테고리 칩이 선택된 상태로 시작.

### ② 가구 108종 — `전체 가구` 세로 스크롤 시트 (`#itemSheetBg`)

- `📚 전체 가구 108종` 카드(또는 `data-tool="itemsheet"`) → 화면 하단에서 올라오는 **바텀 시트** (배경 딤 클릭·`✕`·아이템 선택 시 닫힘).
- 머리글 `🛋️ 전체 가구 108종` → 칩 선택 시 `30종` 등 개수 갱신.
- **카테고리 칩 9종** — `전체 · 침대 · 객실 · 로비 · 레스토랑 · 바 · 스파 · 헬스장 · 공용` (`flex-wrap` 2줄, 칩 영역 344/344 · 314/314 가로 스크롤 0). 기존 `filterBar` 에 없던 **`침대`(30종)** 칩을 새로 넣어 튜토리얼의 `itemFilter='bed'` 와 맞췄고, 구 필터바는 `hidden` 상태로만 남겨 `ui_smoke` 호환.
- **3열 카드 그리드**(`.sheet-grid`) — 108개 카드가 **세로로만** 스크롤(390px: 2,557px / 429px · 360px: 2,557px / 385px), `scrollWidth == clientWidth` (344/344 · 314/314), `touch-action: pan-y; overscroll-behavior-y: contain`.
- 카드: `emoji · 이름 · 가격·★tier · 크기(x×y)·해금단계`(미해금은 `🔒 N단계 해금` 흐림). 탭 → `handleToolClick('item:id')` → 도구 선택 + 시트 닫힘(미해금 아이템은 기존처럼 토스트 안내 후 안 닫힘).
- 칩·카드·닫기·배경 모두 `click` 위임 (`#itemSheetBg`).

### ③ 터치·오버스크롤 호스트 전파 차단

**CSS (`m2_parts/m3_style_extra.css`)**
- `html, body { overscroll-behavior: none; touch-action: manipulation; -webkit-user-select: none; user-select: none; }`
- `.viewport, #mapCanvas, #m3Canvas { touch-action: none; overscroll-behavior: none; }`
- 세로 스크롤 내부 패널 `.modal-body, .inspect-panel, .sheet-grid, #haDiagModal .ha-diag-card, #haDiagText { touch-action: pan-y; overscroll-behavior-y: contain; }` (+ `.modal-body/.inspect-panel/.ha-diag-card { overflow-x: hidden }`)
- `.topbar, .dock, .side-tools, .guide-pill, .hire-hint, .modal, .sheet { touch-action: manipulation; overscroll-behavior: contain; }`
- 가로 스크롤 컨테이너 제거: `.tool-strip { display:grid; overflow:visible }`, `.filter-bar` hidden, **`.alert-strip` 은 `flex-wrap: wrap; overflow: hidden; touch-action: none`**(기존 `overflow-x:auto; touch-action:pan-x`), **`.toprow .stats { overflow: hidden }`**.
- **안전 좌우 여백 ≥ 12px**: `.dock` 좌우 패딩 `max(14px, env(safe-area-inset-*))`, `.side-tools { right: max(14px, env(safe-area-inset-right)) }`, `#haDiagBadge[data-state="ok"] { right: 14px }`. 모드탭·카드 좌우 끝 14px, 우측 버튼 우측 끝 14px(390px: x 342~376 / 360px: 312~346) 실측.
- ≤370px 미디어쿼리: 툴 카드 글자 9.5px·이모지 14px, 상단 필 `10px / 3px 5px`, 아이콘 버튼 30px — 360px에서도 상단 상태줄 `scrollWidth == clientWidth`(276/276).

**JS (`m2_parts/m3_33_toolbar.js` → `m33InstallTouchGuard`)**
- `.topbar, #viewport, .dock, .side-tools, #inspectPanel, #modalBg, #itemSheetBg, #guidePill, #hireHint, #haDiagBadge, #haDiagModal` 의 `touchstart/touchmove/touchend/touchcancel` 에 `stopPropagation`.
- `document` **capture** 단계에서 `touchstart/touchmove/touchend/touchcancel` `stopPropagation`(호스트 JS의 문서/윈도우 리스너로 전파 차단) + `touchmove` 기본동작 제어:
  - 세로 스크롤 패널(`.sheet-grid · .modal-body · .inspect-panel · .ha-diag-card · #haDiagText`) **밖**의 `touchmove` → `preventDefault()` (페이지 팬·바운스·풀투리프레시·핀치 차단)
  - 패널 **안**에서도 가로 우세 이동(`|dx| > |dy|*1.15 && dx>6`)·멀티터치 → `preventDefault()`, 세로 이동만 통과
- 캔버스 팬/핀치/구역 칠하기/가구 배치는 **pointer 이벤트 + `touch-action:none`** 그대로라 영향 없음. 클릭·탭(터치 `click` 합성)도 그대로 동작(아래 터치 탭 검증).
- 검증용 API: `window.__HA_M33__ = { popular, staffShort, openSheet, closeSheet, sheetOpen, renderSheet }`.

### ④ M3.2 기능·품질 유지

- 우하단 진단 알약 **`M3.3 · 3D ISO`**, 진단 모달 **`BUILD=M3.3`** · **`MODE=iso-baked`**, `data-build-end="M3.3"`, `__HA_DEBUG__().build='M3.3'` (문자열만 교체).
- `MODE=iso-baked`, 아틀라스 5장, 작은 고시원 스타터(3 zones·6 inst·3 staff·3,000원), 튜토리얼 `1/5~5/5`, 운영 리셋 2종, 108종 가구, 구역 라벨 safe-area clamp, 접지 그림자·노을/밤 틴트·골드 글로우·`uid` tie-breaker·뷰포트 컬링 — 코드/동작 변경 없음.

---

## 2. 검증 결과 (전부 `--disable-webgl --disable-webgl2 --disable-3d-apis` · DPR2)
| 검증 | 결과 |
|---|---|
| `python3 hotel-architect-project/tests/verify_m1.py` | **18/18 passed** (파일 무수정) |
| `python3 hotel-architect-project/tests/ui_smoke.py` | **예외 0** (`smoke finished without exceptions`) |
| `hotel-architect-project/tests/m32_qa.py` (배지·빌드 기대값 `M3.3` 반영) | **ALL PASS** (튜토리얼 1/5→5/5 완주·리셋 2종·레거시 이전 전부) |
| `hotel-architect-project/tests/m33_qa.py` (신규) | **ALL PASS** |
| `hotel-architect-project/tests/m3_check.py` (`M3.3` 기대값) | **OK** |
| `hotel-architect-project/tests/m3_flow.py` (`BUILD=M3.3` 기대값) | **OK** |

### `m33_qa.py` 상세 (`data/m33_qa_report.json`)
- **boot**: `mode 3d-iso` · `build M3.3` · `imgLoaded 5/5` · 배지 `M3.3 · 3D ISO` · `BUILD=M3.3 … MODE=iso-baked` · 튜토리얼 `1/5` 유지 · fps **58~60** · 콘솔/페이지 에러 **0**.
- **390×844 / 360×780 레이아웃 (두 폭 모두 통과)**:
  - 5개 탭 전부 `#toolStrip.scrollWidth == clientWidth` (390: **362/362**, 360: **332/332**), `.dock` 가로 스크롤 0, 문서 `scrollWidth == clientWidth` (390/390 · 360/360), `.alert-strip` 가로 스크롤 0, `.toprow .stats` 276/276.
  - 모든 카드: w ≥ 63 / h ≥ 48, **화면 좌우 여백 ≥ 12px** (실측 14px), 카드 텍스트 잘림 0, 그리드 밖으로 안 넘침, 스트립 높이 ≤ 106px (2줄, 3줄 없음).
  - 모드탭 좌우 끝 14px / `side-tools` 우측 끝 14px / `.dock` 패딩 좌우 14px.
  - 건설 핵심 버튼 실제 클릭 `wall→door→floor:wood→demolish→pan` 전환 + `autowall` 토글(ON/OFF 라벨 갱신) 확인 · 구역 `zone:lobby→zone:room→zoneerase` 전환 + 미해금 4개(`restaurant/bar/spa/gym`) `locked` 표시 확인.
  - 가구: 시트 열기 → 108개 · 3열 · 세로 스크롤 2,557/429(360: 2,557/385) · 가로 344/344(360: 314/314) · `touch-action: pan-y` · `overscroll-behavior-y: contain` · 칩 9개 · 칩 2줄 · 칩 가로 스크롤 0 · 제목 `전체 가구 108종` → `침대` 칩 → 30종·제목 `30종`·그리드 711/429 → `scrollTop=320` 실제 스크롤 → `item:bed_013` 탭 → 시트 닫힘·`item:bed_013` active·5번째 바로가기가 `bed_013` 으로 바뀜(그리드 3열×2 유지) → 다시 열면 `침대` 칩 유지 → `전체` → 108 → `✕` 닫기 → 바깥(딤) 탭 닫기.
  - 운영: `작은 고시원`카드에 `추천` · `빈 부지` 카드 → `ops:goals` 모달 `.modal-body` `touch-action: pan-y` · `overscroll-behavior-y: contain` · 가로 스크롤 0.
  - CSS 적용 확인: html/body `touch-action: manipulation` · `overscroll-behavior: none`, `#viewport`·`#m3Canvas` `touch-action: none` · `overscroll-behavior: none`, `#inspectPanel` `pan-y`/`contain`.
- **터치 가드(합성 TouchEvent)**: 도크 카드에서 `touchstart→touchmove` 시 document 버블 리스너 `bubbled=0`, 카드 리스너 `reachedCard=0`(전파 차단) · 도크 가로/세로 이동 모두 `defaultPrevented=true` · 시트 카드 **세로** 이동 `defaultPrevented=false`(스크롤 허용) · 시트 **가로** 이동 `defaultPrevented=true`.
- **터치 탭(`has_touch` 컨텍스트)**: `pg.tap` 으로 모드 탭(구역/건설/가구) → 도구 카드(`zone:lobby`·`wall`) → `전체 가구` → `침대` 칩 → `item:bed_007` 선택·시트 닫힘 → `guideGo`(가이드 버튼) → 캔버스 탭까지 **전부 정상**, 에러 0.
- **성능**: fps 58 · frameCount 1,465 · console_errors 0.

## 3. 스크린샷 (직접 눈 검수 완료)
- `screenshots/m33_build_tab.png` — 390×844 DPR2 · 건설 탭. 하단 건설 5열×2줄(이동/선택·벽 세우기·문 달기·원목 마루·호텔 카펫 / 대리석·스파 타일·잔디·철거·자동벽 `자동 OFF`), **가로 스크롤 0·한눈에 전부**, 좌우 14px 여백, 우측 `+ − ⌖ 📋` 14px 여백, `M3.3 · 3D ISO` 알약, 튜토리얼 `1/5`.
- `screenshots/m33_zone_tab.png` — 구역 탭. 객실·로비(활성/최소 4칸) · 레스토랑·바·스파·헬스장(`🔒 2/3/4단계` 흐림) · 백오피스 · 구역 지우기 8개가 **7종 전부 한눈에**.
- 보조: `screenshots/m33_item_sheet.png`(전체 가구 108종 시트 · 칩 2줄 · 3열 카드), `m33_real_saved_boot.png`(동명님 실제 저장 부팅), `m33_360_build.png`·`m33_360_zone.png`(360×780).

## 4. 배포 확인
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierbz…` → `ok: updated` · "Its **26** saved values are kept" · 파일 10개(아틀라스 5 + stage 5) 동봉.
- 배포 직후 `mini-app state get` — **26개 / 26개, 키 목록 완전 동일**. 값 3개(`ha_m1_save` active 포인터 · `ha_m1_saveA` · `ha_v1_map` v1 호환 키)는 **사용자 화면이 새 페이지로 리로드된 뒤 게임이 스스로 저장**하며 바뀐 것(day 3·cash 2,369·zones 4·inst 6·staff 5, `savedAt` 갱신) — 저장 손실 아님.
- `mini-app pull` 로 받은 페이지 = 로컬 `mini-apps/hotel-tycoon/index.html` **바이트 일치**(356,104 bytes, sha256 동일).
- **동명님 실제 저장값을 그대로 심어 부팅 재현**: `build M3.3` · `badge M3.3 · 3D ISO` · day 3 · cash 2,369 · zones `로비 1 valid / 고시원 1 valid / 고시원 2 invalid / 객실 3 invalid` · inst 6 · staff 5 · 튜토리얼 `2/5 · 🧱 빛나는 자리에 벽 두르기` · 스트립 362/362 · 에러 0.
- 경고 `clipboard_blocked`(진단 모달 복사 버튼)는 기존과 동일한 플랫폼 한계 — 동작 영향 없음.

## 5. 남은 확인
- **실기기 확인**: 게임에서 툴바 아이콘을 고를 때 이제 **가로로 밀 필요가 없다** — 건설·구역·직원·운영은 2줄 그리드에서 바로 탭, 가구는 인기 5개 또는 `전체 가구` 세로 시트(세로만 스크롤). 앱을 다시 열면 새 페이지로 리로드된다.
- 만약 실기기에서 **여전히** 피클 메인메뉴가 뜬다면, (a) 피클 앱이 화면 가장자리 native 제스처로 가로채는 영역이 14px보다 넓거나(그 경우 `m3_style_extra.css` 의 dock/side-tools 여백만 키우면 됨), (b) 피클 앱 자체의 호스트 제스처 처리 문제일 수 있어 앱 쪽 확인이 필요하다. 재현 시 어떤 탭에서 어느 동작(탭/드래그)에 메뉴가 떴는지 한 줄 알려주면 바로 조정한다.
- `memory/topics/hotel-architect/TOPIC.md` 의 "지금 상태"는 아직 M3 기준이라 M3.2·M3.3 반영 갱신 필요(메모리는 읽기 전용이라 여기서 미수정).
