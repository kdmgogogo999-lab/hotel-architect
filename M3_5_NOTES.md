# 몽글몽글 호텔 아키텍트 — M3.5 · 8방향 캐릭터 시선·자연스러운 보행 · 진단 배지 숨김 · QA 정리 · 이다도시 벤치마크 1차 (2026-12-26)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**배포 파일**: `mini-apps/hotel-tycoon/index.html` (527,981 bytes) + 아틀라스 7장(m3_atlas_0..5.webp + m3_atlas_shadow.webp)
**빌드**: `python3 hotel-architect-project/build_m3.py` (결정적, 재실행 동일) · **베이킹**: `/workspace/tmp/pw/bin/python hotel-architect-project/bake_m3.py` (33초, 1665프레임)
**백업**: `backup/m3_5_index.html` · `m3_5_m3_view.js` · `m3_5_m34_extras.js` · `m3_5_m3_style_extra.css` · `m3_5_m3_33_toolbar.js` · `m3_5_m3_ui_extra.js` · `m3_5_build_m3.py` · `m3_5_bake_m3_runner.js` · `m3_5_m3_meta.json` · 미사용 stage 이미지 `backup/unused_stages/stage1~5.png`
**배포**: `mini-app update e087ab6f-… --file mini-apps/hotel-tycoon/index.html --seen p4Ierbz…` → `ok: updated` · 파일 7개 동봉 · **“Its 29 saved values are kept”** · 배포 전/후 `mini-app state get` 29키 **값 완전 동일**(md5 `9bff256b…`) · `mini-app pull` 바이트 일치(md5 `e0f37379…`)
**신규 산출물**: `tests/m35_qa.py`, `data/m35_qa_report.json`, `screenshots/m35_walk_4dir.png`, `screenshots/m35_play_384x369.png`, `screenshots/m35_intro_trash.png`

---

## 1. 캐릭터 이동 방향 ↔ 바라보는 방향 100% 일치 · 자연스러운 움직임 (최우선)

### 1-1. 원인 (실측 확인)
- 기존 M3.4 아틀라스는 캐릭터를 **한 방향(정면=+z, yaw 0°)으로만** 구워 두고, 이동 시 좌우 반전(`flip`)만 걸고 있었다.
- 기존 코드는 화면 왼쪽 이동(`sdx<0`)에서 `flip=true`로 반전했는데, 원본 스프라이트는 **화면 왼쪽 아래(↙)** 를 바라보고 있어 **반전하면 오른쪽 아래(↘)를 보며 왼쪽으로 걷는** 상태였다. 게다가 위쪽(뒤)으로 걸을 때도 정면 얼굴 그대로라 “가는 방향과 캐릭터 방향이 다르다”는 지적(동명님 11:21)과 정확히 일치.

### 1-2. 8방향 스프라이트 베이킹 (`bake_m3_runner.js`)
- 손님 120종 × 8방향, 직원 5역할×4머리 × 8방향 = **1,120개 캐릭터 프레임** 추가 → 전체 **1,665프레임 · 아틀라스 7장**(0~5 + shadow). WebP 총 **2.40MB**(M3.4 1.55MB → +0.85MB). `m3_meta.json` 73KB(인라인).
- 프레임 키: `guest:<i>:<d>` · `staff:<role>:<style>:<d>` (d=0..7, Y축 d×45°, d=0 이 정면 +z).
- 실측 대조(아틀라스 크롭 `tmp3d/char_dirs8.png`): d=0 ↙정면, d=1 ↓카메라 정면, d=2 ↘, d=3 →, d=4 ↗뒷모습, d=5 ↑등, d=6 ↖뒷모습, d=7 ←.

### 1-3. 시선 판정 (`m3_view.js`)
- 월드 이동 `(dx,dz)` → 화면 이동 `(dx-dz, (dx+dz)·SEL)` 과 같은 식으로 8방향 화면 시선 벡터 `CHAR_DIR_VEC` 를 만들고, 이동 벡터와 **코사인 최대**인 방향을 선택.
- **히스테리시스 0.09**: 새 방향이 현재보다 코사인 0.09 이상 확실히 좋을 때만 전환 → 미세 진동에 좌우가 깜빡이지 않음. `flip` 제거(더 이상 쓰지 않음).
- **실시간 텔레메트리**(`__HA_DEBUG__().dirStat`): 이동 중 매 프레임 `bestScore - curScore` 최대값 기록 → QA 불변식. 실측 `samples 229 · switches 19 · maxGap 0.089`(≤0.09 보장).

### 1-4. 자연스러운 움직임
- **부드러운 위치 보간**(13/s 시정수 ≈0.08초): 시뮬레이션의 타일 중심 직각 경로를 그대로 그리지 않고 보간된 위치(`st.vx/vz`)에 그림 → 코너를 둥글게 돈다. 순간이동(새 게임·슬롯 전환·리로드, 1.8타일 초과)은 스냅. 이름표·게이지·말풍선·탭 판정도 `charVis()`로 그려진 위치에 맞춤.
- **속도 연동 걸음 리듬**: `phase += dt·clamp(speed×5.2, 5.5, 17)`, `bob=|sin|·0.06·amp`(amp는 속도 비례), 좌우 틸트 `sin(phase)·0.05` + 진행 방향 약한 기울기(`dirVec.x·0.028`).
- **캐릭터별 위상 오프셋**: Math.random 대신 id 해시 → 모두 같이 통통 뛰지 않음.
- 정지 시 감쇠 → 잔잔한 호흡(`0.012+sin·0.009`), 접지 그림자 크기 바운스 연동(0.72~1.0), 걷는 동안 발끝 먼지(속도 비례, alpha 0.16).

### 1-5. 검증 (실제 플레이 384×369 · WebGL 차단)
- `screenshots/m35_walk_4dir.png` — 실제 게임 화면에서 **NE(↗)/NW(↖)/SE(↘)/SW(↙)** 로 걷는 순간을 일시정지해 크롭 + 이동 벡터 화살표. 4칸 모두 **등 돌고 걷기(위쪽 두 방향) / 얼굴 보며 걷기(아래쪽 두 방향)** 가 이동 화살표와 일치함을 눈으로 확인.
- Python 표본 검증: 이동 구간 표본 70개 중 87%가 정확히 최적 방향, 구간 평균 비교의 경계 2건은 코너 전환 중 1표본 지연(텔레메트리 불변식 maxGap 0.089 로 대체 확인). 관측 방향 6~8종, 사분면 4/4.

---

## 2. 진단 배지(`M3.4 · 3D ISO`) 숨김 → 운영 탭으로 이동
- `#haDiagBadge { display: none !important; }` — 인트로·플레이·모달 어디서도 보이지 않고 탭 불가(실측 `getComputedStyle display=none`, 크기 0×0).
- `운영` 탭 맨 아래(9번째) 카드 **`ℹ️ 버전 · 진단 정보`** (부제 `M3.5`, 오류 있으면 `⚠ 오류 N`) → 탭하면 기존 진단 모달(`BUILD=M3.5 | …`). 배지 클릭 바인딩은 남아 있으나 숨김.
- z-index 정리: HUD(≤30) < 인트로 60 < 가구 시트 70 < 일반 모달 80 < 월간 85 < 아이디어 88 < 진단 모달 95. 모달 열림 상태에서 화면 4점 `elementFromPoint` = modal/modalBg만 반환(QA).

---

## 3. QA 실측 결함 정리
- **미사용 `stage1~5.png` 5.85MB**: index.html·소스 어디에서도 참조 없음 확인 → `backup/unused_stages/`로 이동. 배포 번들 **8,005,369 → 2,985,649 bytes (-62.7%, 5.02MB 절감)**. `mini-app update` 경고 `files_missing: stage1~5.png` 는 의도된 결과.
- **침대 5★ 계보**: `M34_FAMILIES.bed.ids = bed_001 → bed_007 → bed_014 → bed_021 → bed_027 → bed_030`. QA에서 실제 업그레이드 5회 실행 → 차액 `79/168/358/784/312원`, 최종 `bed_030 ★5`, `paidCost 1,768`, 이후 더 이상 업그레이드 없음(`maxed`).
- **휴지통 7일 복구 UI**: 인트로 내 호텔 목록 아래 `🗑️ 삭제된 호텔 (N)` 토글 → 삭제된 호텔 행(`이름 · N일차 · 금액 · N일 남음 · 복구 가능` + `♻️ 복구`). 복구 시 이름 중복이면 `(복구)` 접미, 버퍼 없으면 빈 호텔. **8일 경과 항목은 로드/정리 시 슬롯 버퍼 키(`_A/_B`)와 함께 자동 삭제**(QA `removed 1`, 키 제거 확인). 최대 10개 제한 안내.
- **384×369 실기기 뷰포트**: `@media (max-height: 520px)` 컴팩트 레이아웃 — 캔버스 높이 **128px → 191px**(topbar 63px·dock 115px). 캐릭터·목표 카드·사이드 툴(28px 6개)·운영 9카드(5열 2행, 하단 365≤369) 모두 화면 안, 모달(top 135~bottom 234) 화면 안, 가로 넘침 0(`scrollWidth 384`). 스크린샷 `m35_play_384x369.png`.

---

## 4. 이다도시 & 인기 타이쿤 벤치마크 1차
- **입구 아치 대시보드**: 아치 스프라이트 영역 탭 → `🚪 입구 아치 · 호텔 대시보드` 모달 — `🚶 오늘 입장 손님 N명`(spawnGuest 훅으로 `G.daily.arrivals` 증가, 날짜 바뀌면 자동 0), `💰 오늘 매출`(daily.rev 합), `🏨 N일차 · 지금 호텔 안 M명 · ★`, **호텔 이름 변경** 입력+저장(`m34RenameActiveSlot`, 슬롯/인트로 동기화). QA: 아치 좌표 실클릭 → 모달 문구·이름 변경 `아치 호텔` 반영 확인.
- **다음 1개 목표 카드**: 하단 가이드 필을 `🎯 다음 목표` 라벨이 붙은 단일 카드로 정리(화면에 보이는 목표 요소 1개). 튜토리얼(1/5~5/5) 중에는 기존 단계 안내, **튜토리얼 종료 후(일반 화면)** `m35NextGoal()`이 한 가지만 고른다: 미완성 구역 → 고장 가구 → 청소 대기 → 막힌 작업 → (빈 객실 없음) 방 템플릿 → 프런트 없음 → 목표 5단계 다음 항목. **카드 본문을 탭해도** 해당 위치로 이동/메뉴 열기(예: `🛏️ 객실 3실 완성 2/3 → 목표 보기` → 목표 모달; `객실 2칸 모두 사용 중 → 방 템플릿` → build/roomtpl).
- **모달 열림 시 배경 UI 간섭 0**: 위 z-index 정리로 충족.

---

## 5. 검증 결과 (WebGL 완전 차단 `--disable-webgl --disable-webgl2 --disable-3d-apis`)

| 검증 | 결과 |
|---|---|
| `python3 hotel-architect-project/tests/verify_m1.py` (무수정) | **18/18 passed** |
| `python3 hotel-architect-project/tests/ui_smoke.py` | **예외 0** (`smoke finished without exceptions`) |
| `/workspace/tmp/pw/bin/python hotel-architect-project/tests/m35_qa.py` (신규) | **ALL PASS** → `data/m35_qa_report.json` |
| `tests/m34_qa.py` | M3.5 버전·아틀라스 수(7)에 맞춰 단언 2곳 수정(빌드 `M3.5`, `imgLoaded==atlases==7`, 리로드 후 소액 수입 허용). 이전 단계들(인트로·월간·슬롯 전환·리로드·재전환) 통과 확인했으나, **390×844 헤드리스에서 소프트웨어 Canvas가 ~1fps라 전체 완주가 시간 상한(300초) 안에 끝나지 않아 ALL PASS 로그는 못 남김** — 해당 기능은 m35_qa + verify_m1 이 커버. |

### m35_qa 실측 요약
- 부팅: `mode 3d-iso · build M3.5 · imgLoaded 7/7 · frames 1665 · imgFailed 0`
- 배지: `display none · 0×0`, 운영 9카드 중 마지막 `ops:diag` → 진단 모달 `M3.5 진단 정보`/`BUILD=M3.5`
- 휴지통: 삭제 → `(1)` 토글 활성 → 행 `버릴 호텔 | 1일차 · 3,000원 · 7일 남음 · 복구 가능` → 복구 → 8일 경과 항목 정리(`removed 1`)
- 모달 z: modal 80 > topbar/dock 20, 4점 최상단 = modal/modalBg
- 아치: `오늘 입장 손님 0명 · 오늘 매출 0원 · 1일차` (아치 탭 전 재생 시간만큼; 별도 실행에서 2명·48원 확인), 이름 `아치 호텔`
- 목표 카드: 튜토리얼 `1/5 · 🧳 첫 손님 맞이` → 본문 탭 → `🚶 첫 손님이 입구로 걸어와 체크인해요`; 일반 `🎯 객실 3실 완성 2/3` → 탭 → 목표 모달
- 침대: 위 1-3절
- 보행: 위 1-5절
- 384×369: `view 384×191 · topbar 63 · dock 115 · sideBottom 245≤254 · guideInView true · docScrollW 384`

### FPS (데스크톱 헤드리스 소프트웨어 렌더, 참고치)
- **384×369(실기기 inner와 동일)**: 기본 47fps · 확대(focusTile ppu 62) 33fps · 3배속 33fps
- 390×844(테스트용 큰 창, 픽셀 4.5배·소프트웨어 래스터): 0.9fps. 같은 환경에서 **M3.4 백업 빌드도 2.8fps** — 큰 캔버스에서 이 환경이 원래 느림(아틀라스 5→7장 메모리 증가로 2.8→0.9로 더 느려짐, **실기기 GPU Canvas에서 재확인 필요**).

---

## 6. 파일 변경
- 수정: `build_m3.py` (버전 M3.5, ops `diag` 카드·핸들러, 인트로 휴지통 마크업, 목표 카드 라벨, `guestSpawned` 훅), `m2_parts/m3_view.js` (8방향 시선·보간·걸음 리듬·아치 탭·dirStat/charDirs 디버그·charVis), `m2_parts/m34_extras.js` (bed_030, 휴지통, 아치 대시보드, 다음 목표 카드, arrivals 훅, `__HA_M35__`), `m2_parts/m3_ui_extra.js` (목표 카드 훅·카드 본문 탭·버전 라벨), `m2_parts/m3_style_extra.css` (배지 숨김·z-index·M3.5 UI·짧은 화면 미디어쿼리), `bake_m3_runner.js` (8방향 베이킹), `m3_meta.json`·아틀라스 7장 재생성.
- 신규: `tests/m35_qa.py`, `data/m35_qa_report.json`, `screenshots/m35_walk_4dir.png`·`m35_play_384x369.png`·`m35_intro_trash.png`.
- 이동: `mini-apps/hotel-tycoon/stage1~5.png` → `backup/unused_stages/`.

## 7. 정직하게 남기는 확인 범위
- **확인함**: WebGL 차단 384×369·390×844 헤드리스에서 부팅·8방향 시선(실제 이동 crop)·진단 배지 숨김/운영 진단·휴지통 복구·침대 계보·아치 대시보드·다음 목표 카드·모달 겹침 0·캔버스 높이 191px.
- **실기기 재확인 필요**: ① 안드로이드 WebView 실기기에서 8방향 보행이 눈에 자연스러운지(프레임 전환 포함)와 걷기 속도감, ② 실기기 체감 FPS(아틀라스 7장·2.4MB로 늘어난 뒤), ③ 실기기에서 `inner=384x369` 실제 레이아웃(헤드리스 측정과 동일할 것으로 예상), ④ 아치 탭 영역이 입구 근처 캐릭터 탭을 가리지 않는지.
- 참고: `memory/topics/hotel-architect/TOPIC.md` 는 읽기 전용이라 M3.5 상태로 갱신하지 않았다.
