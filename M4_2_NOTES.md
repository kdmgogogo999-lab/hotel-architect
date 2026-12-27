# 몽글몽글 호텔 아키텍트 — M4.2 · 전 화면 UI 겹침·잘림 전수 수정 (2026-12-26)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**배포 파일**: `mini-apps/hotel-tycoon/index.html` (774,634 bytes · md5 `e2707d62104b8a2276559265a7824a1f`) + 아틀라스 7장(변경 없음)
**빌드**: `python3 hotel-architect-project/build_m3.py` (M1 백업 + M3 parts + m34/m38/m39/m40/m41/**m42_extras.js 신규** + m3_meta 인라인)
**백업**: `backup/m4_2_index_before.html` (M4.1 배포본 md5 `743b0c83…`) · `m4_2_build_m3.py` · `m4_2_m3_style_extra.css` · `m4_2_m3_ui_extra.js` · `m4_2_m3_view.js` · `m4_2_m38_extras.js` · `m4_2_m41_autodoor_qa.py`
**배포**: `mini-app update e087ab6f-… --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBfcNvnqu7EfWsgOFfhbmJK8` → `ok: updated` · 폴더 파일 7개 동봉 · **"Its 39 saved values are kept"** · 새 seen `p4IerbzxtRaSaJRCLhanBBcLQ3E3erUeZhLG4o1jE-ok` · `mini-app pull` 바이트 일치(md5 `e2707d62…`) · `data-build-end="M4.2"` 확인
- `clipboard_blocked` 경고 1건은 이전부터 있던 진단 모달 복사 버튼 건(이번 변경과 무관).
- **저장값 보존 확인**: 배포 전후 `mini-app state get` **39개 전 키 md5 동일** (total_chars 120,700 그대로, missing 0 · new 0 · changed 0). 활성 슬롯 `ha_v4_slot_36760ea3-032f-b3e4_A/B` 포함. (M4.1 기록 시점 36키 → 동명님이 그 뒤 더 플레이해 현재 39키.)
- 빌드 버전 표기: `BUILD=M4.2` · `M4.2 · 3D ISO` · `M4.2 진단 정보` · `data-build-end="M4.2"` · 운영 탭 진단 카드 = `window.__HA_DIAG__.build`(동적).

---

## 1. 동명님 제보 → M4.2

동명님 직접 지시(2026-12-26 18:45) + 실기기 스샷 `attachments/2026-12-26/1000062551-b17db791ccca449ca7cadf96d89d4c4f.jpg`:
- **`다음 목표` 카드 오른쪽 `건너뛰기` 글자가 우측 플로팅 `📋` 아이콘에 가려짐**
- **`2/6 · 🛏 빛나는 자리에 고시원 방 칠...` 말줄임 잘림**
- **"응 이런문제점 니들이 알아서 수정해 다플레이해보고"**

## 2. 전 화면 자동 감사 스크립트 — `tests/m42_overlap_audit.py` (신규)

두 뷰포트에서 전 화면·전 상태를 실제 게임 API/버튼으로 순회하며 DOM 바운딩 박스로 검사한다.
- **384×824 (실기기 전체 화면)**: 74개 상태
- **384×369 (인앱 미니 뷰포트 · SM-S918N 실측)**: 75개 상태
- **높이 스윕 384×(824→369, 12단계)** — 실기기 중간 높이(≈620·580·540 등)에서도 같은 상태 재검사: 24개 상태
- 총 **173개 상태**.

### 상태 순회 범위
- **인트로**: 슬롯 1개 → 3개 생성 · 휴지통 열기 · 🎁 이달의 선물(월간) 모달 · 💌 아이디어 팝업
- **고시원 튜토리얼 1/6~6/6**: 1/6(첫 손님) → 2/6(빛나는 자리에 방 칠하기 ← 동명님 스크린샷 그 상태) → 3/6(원목 침대) → 4/6(편의시설) → 5/6(직원 칭찬·애칭) → 6/6(인부·수리공 추가) — 각 단계에서 쉬운 모드 + 자유 건축 5탭
- **쉬운 모드**: 1단계 바(방 붙이기 · 객실 업그레이드 · 복도 확장 · 직원) · 3단계 바(✨ 새 시설 · ⭐ 리뷰 · 🤝 FA · ✈️ 지점 · 🛠️ 직접 꾸미기) · 직원 빠른 고용/새 시설/리뷰/FA/지점 모달 · 🌙 오프라인 방치 수익 팝업
- **자유 건축 5탭 전부**: `건설` · `구역`(복도 빠른 바 포함) · `가구`(전체 가구 시트 108종 top/bottom) · `직원`(구인광고 30종 top/bottom · FA 시장 top/bottom) · `운영`(일일 정산 · 리뷰 · 목표 5단계 · 평판 5요소 · 직원 목록 · 지점 이적 · 진단 모달 · 고시원 재시작 확인 · 빈 부지 확인 · 지금 저장)
- **다음 목표 카드 표시 상태**: 튜토리얼 종료 후 목표 카드 · 미완성 구역/고장/청소 대기 메시지 변형 · 알림 여러 개(고장+청소 대기+미완성) + 2줄 알림 스트립 + 토스트
- **플로팅 레이어 동시 표시**: 점검 패널 + 컨텍스트 바(구역 선택 · 가구 선택) · 인부 없음 고용 힌트 · 긴 토스트(자동벽 ON 안내) · 튜토리얼 건너뛰기 긴 토스트 · 빈 부지 새 게임(1/7 가이드)
- **서브 모달**: 직원 카드 모달

### 탐지 항목
1. `overlap` — 우측 플로팅 툴바(+ − ⌖ 🏠 🎬 📋) · 다음 목표 카드 · 컨텍스트 바 · 토스트 · 고용 힌트 · 알림 스트립 · 점검 패널 사이의 실제 픽셀 교차 (`intersect > 0`)
2. `outside_viewport` — 플로팅 레이어가 뷰포트 밖으로 잘려 나감(터치 불가)
3. `text_cut_x` / `text_cut_y` — 말줄임·잘림 (`scrollWidth > clientWidth` / `scrollHeight > clientHeight`)
4. `overflow_x` — 페이지 · 상단바 · 도크 가로 넘침
5. `hit_blocked` / `hit_offscreen` / `hit_clipped` — 버튼 5지점(중앙+모서리 4)을 `document.elementFromPoint` 로 찍어 다른 요소에 가려졌거나 화면 밖/클립되어 탭 불가한지
6. 콘솔/페이지 오류 0

### 수정 전 1차 감사 결과 (M4.1 빌드)
129개 상태에서 **718건** (text_cut_x 129 · hit_offscreen 488 · overlap 71 · hit_blocked 4 · outside_viewport 26) — 실제 결함으로 추린 것:
- **`#guideText` 말줄임**: 모든 상태(129개)에서 `scrollWidth > clientWidth` (예: 1/6 `over 21px`, 2/6 `over 19px`, 5/6 `over 44px`, 미니 `over 46px`)
- **`guidePill` × 우측 툴바 겹침**: 미니(384×369) 구역 탭 등에서 카드 우상단/건너뛰기 쪽이 `📋` 버튼과 교차(실기기 스샷과 동일 증상) · 실제 `hit_blocked`(guideGo/guideClose ← ctxBar) 도 발생
- **우측 툴바 잘림**: 미니에서 `side:inspectToggle`(📋)가 뷰포트 밖으로 20.2px 잘림 → 탭 불가
- **`ctxBar` × `guidePill`**, **`ctxBar` × `hireHint`** 겹침 (전체/미니) · 전체에서 `hireHintBtn` 탭 지점이 ctxBar 버튼에 가려짐(`hit_blocked`)
- **`toast` × `alertStrip`** 겹침 (알림 칩이 있을 때 토스트가 그 위에 겹침)
- **`alertStrip` × `inspectPanel`** 겹침 · 미니에서 **`inspectPanel` × 우측 툴바**(`right:36px` 규칙이 툴바 자리를 침범) · 미니에서 inspectPanel × guidePill/ctxBar
- **전체 가구 시트 이름 잘림**: `몽글몽글 시그니처 침대`(over 4) · `몽글몽글 시그니처 소품 세트`(over 27) · `크리스마스 트리 벽난로`(over 4)

## 3. 수정 내용

### 3-1. CSS (`m2_parts/m3_style_extra.css` 끝에 M4.2 블록 추가)
- `.guide-pill #guideText`: `white-space: normal; overflow: visible; text-overflow: clip; word-break: keep-all; overflow-wrap: anywhere; flex: 1 1 auto; min-width: 0; max-width: none` → 긴 문구도 **말줄임 없이 줄바꿈**(1~2줄)
- `.guide-pill`, `.m34-ctxbar`, `.hire-hint`, `.toast`: `width: -webkit-max-content; width: max-content` → 줄바꿈 도입 뒤 `left:50%; translateX(-50%)` 중앙정렬 요소의 폭이 무너지지 않게
- `.sheet-card .sc-name` / `.sc-meta`: 줄바꿈 허용(잘림 0)
- `.toast`: 줄바꿈 허용·가운데 정렬
- `.m34-ctxbar`: `flex-wrap: wrap; justify-content: center; row-gap: 4px` (좁으면 버튼이 다음 줄로)
- `.hire-hint`: 텍스트 줄바꿈 허용 · 버튼 `flex-shrink: 0`
- `.side-tools.m42-compact`(24px, gap 2) / `.m42-tight`(20px, gap 1) — `min-width/min-height/padding`까지 덮어써 28px 최소폭에 막히지 않게
- `.guide-pill.m42-ctx-hold { display: none !important }` — 짧은 화면에서 ctxBar가 뜰 때 다음 목표 카드가 잠시 비켜줌

### 3-2. JS 동적 레이아웃 — `m2_parts/m42_extras.js` (신규, ~14KB, UI 블록 안에서만 실행)
실측 기반으로 매 HUD 갱신(250ms)·토스트·리사이즈·DOM 변화 때 `m42Layout()`:
1. **우측 툴바 자동 축소**: 뷰포트 높이를 재서 `bottom > vh-1` 이면 `m42-compact`, 그래도 넘치면 `m42-tight` → 📋 까지 항상 안에 들어옴 (384×369 자유 구역 탭: 6버튼 24px → 158px ≤ 162px)
2. **하단 스택**: 다음 목표 카드 → 컨텍스트 바 → 인부 고용 힌트 순으로 실제 높이만큼 위로 쌓음 (`bottom` 인라인 지정) → 어떤 조합에서도 서로 겹침 0
3. **우측 여유 확보**: 하단 스택의 꼭대기가 우측 툴바 밴드(y)와 겹치면 툴바 왼쪽 폭만큼 비운 `[8, sideLeft-8]` 중앙에 놓음 (카드 `left`/`maxWidth` 인라인, 툴바와 수평 겹침 0) — 예: 384×620(실기기 체감 높이)에서 카드 8..328 · 툴바 336..370
4. **토스트**: 알림 스트립이 있으면 그 아래(`alertBottom+6`)로, 우측 툴바 밴드를 침범하면 그 왼쪽으로
5. **점검 패널**: `right = vw - sideLeft + 6`(미니의 `right:36px` 침범 제거) · `top = alertBottom+6` · `maxHeight = 하단 스택 위`(최소 24px, 내부 스크롤)
6. **짧은 화면(vp 높이 < 260px)**: 선택 컨텍스트 바가 표시되는 동안 다음 목표 카드는 잠시 숨김 → 좁은 캔버스를 가리지 않고, 라벨 오버레이(캔버스)가 장애물에 밀려 겹치던 문제도 해결 (선택 해제 시 카드 복귀)
- **자기 트리거 루프 방지**: 입력 시그니처(vw×vh·카드/컨텍스트/토스트/알림/점검 텍스트 길이·툴바 버튼 수 등)가 그대로면 즉시 return, `style`/`class` 도 현재 값과 다를 때만 씀. 유휴 2초 실측: rAF 루프 없음(calls +18/runs +1).
- 훅: `updateHud`·`showToast` 래핑, `window.resize`, `ResizeObserver(#viewport)`, `MutationObserver`(guidePill/m34CtxBar/hireHint/inspectPanel/toast/alertStrip/m34Intro), `bootAfter`.
- 테스트 API: `window.__HA_M42__ = { layout, sig, stats, snap, padX, gap }`

### 3-3. 기존 테스트에 손댄 곳
- `tests/m41_autodoor_qa.py` A1의 진단 모달 제목 버전 단언만 유연화 (`'M4.1' in diag['h']` → `re.search(r'M\d+\.\d+', diag['h']) is not None`) — 이전 마일스톤들(`m38/m39/m40`)이 버전 정규식을 유연화한 것과 동일. 동작·좌표·수치 검증은 그대로.
- `verify_m1.py`(**무수정**), `m37_stress.py`, `m40_easy_qa.py` 무수정 통과.

## 4. 검증 결과 (WebGL 완전 차단 `--disable-webgl --disable-webgl2 --disable-3d-apis`)

| 검증 | 결과 |
|---|---|
| `.../tests/m42_overlap_audit.py` (**신규**) | **173개 상태 · 겹침 0 · 잘림 0 · 터치 미스 0 · 콘솔/페이지 오류 0** → `data/m42_overlap_report.json` |
| `python3 hotel-architect-project/tests/verify_m1.py` (**무수정**) | **18/18 passed** (esprima OK · QuickJS eval OK) |
| `PYTHONPATH=/usr/local/lib/python3.12/site-packages python3 .../tests/ui_smoke.py` | **예외 0** (`[ui] smoke finished without exceptions`) |
| `/workspace/tmp/pw/bin/python .../tests/m37_stress.py` | **ALL PASS** (1,000회 불변 diff 0 · 슬롯 3개/휴지통 · 384×369 라벨 겹침 0) |
| `.../tests/m40_easy_qa.py` (무수정) | **ALL PASS** |
| `.../tests/m41_autodoor_qa.py` (버전 단언 유연화만) | **ALL PASS** |
| `.../tests/m39_corridor_qa.py` (무수정) | **ALL PASS** — 중간에 B3 미니 라벨이 새 하단 스택 장애물에 밀려 obstacleHits 3 발생 → 위 3-2-6(ctx-hold)으로 해결 후 재통과 |
| `.../tests/m37_qa.py` · `.../tests/m38_qa.py` (무수정) | **ALL PASS** |

### 감사 리포트 요약 (`data/m42_overlap_report.json`)
- `state_count` 173 (full 74 · mini 75 · sweep 24) · `issue_count` 0 · `by_type` `{}` · `errors` `[]`
- 레이어 커버리지: guidePill 173 · side 버튼 733 · toast 25 · alertStrip 36 · ctxBar 12 · inspectPanel 5 · hireHint 6
- 오버레이 커버리지: `.m34-intro` 6 · `.m34-sheet-bg` 2 · `.m34-idea-bg` 2 · `.sheet-bg` 4 · `.modal-bg.show` 42 · `#haDiagModal` 2 · 없음 115
- 높이 스윕(384px 폭): 824 → 760 → 700 → 660 → 620 → 580 → 540 → 500 → 460 → 420 → 390 → 369 전 단계 겹침 0.
  - 620·580px(실기기 체감 높이대): 카드가 우측 툴바 왼쪽으로 비켜 `8..328` / 툴바 `336..370` 겹침 0
  - 540px·390px 이하: 툴바 compact(24px) + 카드 밀어냄, 460px: 툴바 28px(미디어 규칙) + 카드 밀어냄

## 5. 스크린샷 (직접 눈 확인 완료)
- `screenshots/m42_zone_fixed.png` — 384×824: 동명님이 보내신 **구역 탭 + 튜토리얼 2/6** 상태. `2/6 · 🛏️ 빛나는 자리에 고시원 방 칠하기` 2줄로 **전문 표시**, `방 자리 보기` · `건너뛰기` 온전.
- `screenshots/m42_zone_fixed_384x369.png` — 384×369 같은 상태(수정 전 겹침이 재현되던 뷰포트). 카드 `8..338`, 우측 툴바 `346..370`(24px compact)로 **겹침 0**, 📋 까지 뷰포트 안.
- `screenshots/m42_easy_384x369.png` — 384×369 쉬운 모드 + 튜토리얼 2/6. 1줄 전문 표시 + 버튼 온전.
- `screenshots/m42_zone_before_384x369.png` — **수정 전(M4.1) 같은 상태** 증거: `2/6 · 🏨 빛나는 자리에 고시…` 말줄임 + `건너뛰기` 위로 `🎬`/`📋` 겹침.

## 6. 파일 변경
- **신규**: `m2_parts/m42_extras.js`, `tests/m42_overlap_audit.py`, `data/m42_overlap_report.json`, `screenshots/m42_zone_fixed.png`, `screenshots/m42_zone_fixed_384x369.png`, `screenshots/m42_easy_384x369.png`, `screenshots/m42_zone_before_384x369.png`, `M4_2_NOTES.md`
- **수정**: `build_m3.py` (버전 문자열 M4.2 · m42_extras 주입), `m2_parts/m3_style_extra.css` (M4.2 블록), `m2_parts/m3_ui_extra.js` · `m2_parts/m3_view.js` (버전 문자열 M4.2), `tests/m41_autodoor_qa.py` (버전 단언 유연화만)
- **백업**: `backup/m4_2_*` (수정 전 원본 전체)

## 7. 정직하게 남기는 확인 범위
- **확인함**: 헤드리스(WebGL 차단) 384×824 · 384×369 · 중간 높이 스윕에서 173개 UI 상태의 DOM 겹침·잘림·터치 가림 0, 콘솔 오류 0. 다음 목표 카드 문구는 모든 튜토리얼 단계(1/6~6/6)·다음 목표 메시지 변형에서 줄바꿈으로 전문 표시. 우측 툴바·컨텍스트 바·고용 힌트·점검 패널·토스트·알림 스트립 동시 표시 조합 전부 겹침 0. verify_m1 18/18 무수정 · ui_smoke 예외 0 · m37_stress/m37_qa/m38_qa/m39_corridor_qa/m40_easy_qa/m41_autodoor_qa ALL PASS · 배포 후 pull 바이트 일치 · 39키 md5 전부 동일.
- **실기기 재확인 필요**: ① 실제 Android WebView(Pickle 앱 화면, 상하단 앱 크롬으로 유효 높이가 줄어든 상태)에서 `구역` 탭 + 튜토리얼 2/6 의 다음 목표 카드가 2줄로 전문 보이고 `건너뛰기`가 온전한지, ② 우측 툴바가 화면 높이에 따라 24px로 작아지는 체감(터치 크기), ③ 짧은 화면에서 구역/가구를 선택했을 때 컨텍스트 바가 뜨는 동안 다음 목표 카드가 잠시 숨었다가 선택 해제 시 돌아오는 흐름.
- **알려진 단순화**: ① 감사는 DOM 바운딩 박스 기반(캔버스 위 라벨 겹침은 기존 m37/m39 라벨 실시간 감사로 커버 — 이번에 그 감사가 잡아낸 미니 라벨 장애물 문제도 함께 수정). ② 짧은 화면(vp<260px)에서 ctxBar 표시 중 다음 목표 카드는 숨김(설계 선택). ③ 실기기에서 쓰는 접힌 창 크기·안전영역(노치/제스처 바)은 `env(safe-area-inset-*)` 그대로 따르며 헤드리스에는 0으로 계산됨. ④ `m3_check.py`(M3.x 버전 하드코딩)·`m31~m36` 구 테스트는 이번에도 갱신하지 않았다. `memory/topics/hotel-architect/TOPIC.md`는 읽기 전용이라 갱신하지 않았다.
