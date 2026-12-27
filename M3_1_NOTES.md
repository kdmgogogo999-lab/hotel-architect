# 몽글몽글 호텔 아키텍트 — M3.1 · 셋톡 팀 교차검수(#304·#310·#311·#312) 9건 통합 수정 (2026-12-26)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**배포 파일**: `mini-apps/hotel-tycoon/index.html` (320,125 bytes · 307,193 chars, 단일 페이지) + 아틀라스 5장(기존 `m3_atlas_0~3.webp` + `m3_atlas_shadow.webp`, 변경 없음)
**빌드**: `python3 hotel-architect-project/build_m3.py` (M1 백업 + `m2_parts/m3_view.js` + `m2_parts/m3_ui_extra.js` + `m2_parts/m3_style_extra.css` + `m3_meta.json` 인라인)
**백업**: `backup/m3_0_index.html` · `backup/m3_0_m3_view.js` · `backup/m3_0_m3_ui_extra.js` · `backup/m3_0_m3_style_extra.css` · `backup/m3_0_build_m3.py` (M3.0 원본), `backup/m3_1_index.html` (이번 빌드)
**배포**: `mini-app update e087ab6f-…` → `ok: updated` · **저장값 25개 보존 · 키 목록 동일(25/25)**
**신규 산출물**: `tests/m31_qa.py`, `data/m31_qa_report.json`, `data/m31_atlas_memory.json`, 스크린샷 3장

---

## 1. 반영한 9건 (+ 동명님 요구)

### ① 빈 부지 진짜 0명 시작 — GPT #312-1 · 뮤즈 #311-1 · 피클-1 · 동명님 요구
- `newEmptyGame()`(브라우저 새 게임/초기화/운영 탭 `🌱 새 빈 부지로 시작`)에서 **프런트·청소·건설 스타터 3명 제거** → **가구 0 · 구역 0 · 손님 0 · 직원 0명**.
- 빈 부지: 잔디 20×16 + 맨 아래 석재 입구 길 + 입구 좌표만. 초기 자금 7,062원(기존 BOM ×1.2 공식 유지).
- **`미소`-`입구` 겹침 원천 해소**: 스타터 직원이 없어졌고, 입구 아치 스프라이트는 깊이 정렬 목록에서 빼서 **최상단 월드 레이어**로, `입구` 라벨은 **오버레이 최상단**으로 옮김.
- **미고용 3일 경과 급여 0원**: 직원 0명이면 `rollDay()` 의 wages=0, 유지비·전력도 0 → 3일 뒤 현금 7,062원 그대로(history 3행 wages 0/expTotal 0/캐시 7,062).
- **공사 인부 바로가기**: `pending_build`/`building` 또는 build 잡이 있는데 builder 가 없으면 하단 **`👷 공사할 인부가 없어요 [👷 인부 고용 160원]`** 배지(`#hireHint`) 표시. 탭 한 번으로 `hireStaff('builder')`. 배치 직후 토스트도 `📐 주문 완료! 👷 인부를 고용하면 공사가 시작돼요`.
- **빈 부지 첫 추천 구역 펄스 하이라이트**: 구역·가구가 하나도 없을 때 입구 앞 4×2 타일(`entry.x-1 … +2`, `rows-3 … rows-2`)에 부드러운 골드 펄스 + 점선 + `🟩 여기에 로비 자리를 그려요` 라벨.
- `newGame()` 프리셋은 헤드리스(`__HA_HEADLESS__`) / `?preset=1` 에서만 사용 → `verify_m1.py` **18/18 무수정 PASS**.

### ② 구역 라벨 뷰포트 safe-area clamp — 뮤즈 #311-2 · 피클-2
- 모든 오버레이 pill 을 `placeLabel()` 로 **좌우 6px · 상하 6px safe-area 안쪽으로 clamp** (구역 라벨·사유 라벨·선택 가구 이름·`입구` 라벨·첫 추천 라벨).
- 샘플샷에서 우측 `객실 3 ★`(x1=384=390-6), 좌측 `로비 1`(x0=6), `입구`(x0=6) 가 가장자리에 닿아도 **100% 읽힘**. 360px 폭에서도 전 라벨 bounds 안.
- 계측: `__HA_DEBUG__().labels / labelClamped / safeX / safeY`.

### ③ 온보딩·완료 카피 플레이어 언어화 — 뮤즈 #311-3
- 단계 표시 **`1/7` ~ `7/7`** · 행동 문구: `로비 자리 정하기 → 벽 세우기 → 문 달기 → 프런트데스크 → 인부 고용 → 객실 구역 → 침대 놓기` (7단계).
- 5단계 `인부 고용` 버튼은 바로 `hireStaff('builder')` 실행(실패 시 직원 탭 안내).
- 7단계 후 객실에 문만 없으면 `7/7 · 🚪 객실 문만 달면 완성!` → 완료되면 **`🏨 호텔 문 열 준비 끝! ★★★`** 토스트 + 가이드가 목표 카피로 전환.
- 점검 패널의 개발 용어 정리: `유효/무효` → `✓ 완성 / 아직: `, `🚫 BLOCKED 작업` → `🚫 막힌 작업`.
- **QA 중 발견·수정**: 벽 6칸 세운 뒤 한 칸을 문으로 바꾸면 wallN 이 5로 줄어 가이드가 `2/7 벽 세우기`로 되돌아가는 버그 → `wallN + doorN < 6` 기준으로 수정.

### ④ 비주얼·시간대 조명·선택 글로우 — 제미나이 #310-1·2·3
- **접지 페더링**: `drawSoftGround()` — 부지 외곽선 3겹 저알파 라운드 스트로크로 잔디 타일 이음매를 부드럽게, 입구 아치 밑에 방사형 타원 접지 그림자 + 잔디색 페더(픽셀 계단 완화).
- **시간대 색온도 강화**: `applyTint()` 재작성 — 아침08:30 `overlay` 웜 워시(0.13) / 노을(15.2시 이후·6.4시 이전) `multiply(255, 255-62s, 255-132s, 0.48s)` + `overlay(255,150-18s,78, 0.34s)` + `lighter(255,136,50,0.16s)` / 밤 `multiply(66,82,176, 0.90)` + `overlay(44,58,150,0.30)` + 램프·창문·랜턴 글로우 상향(0.80/0.62/0.86).
  - 픽셀 평균(390×844, 7,334 샘플): 아침 `175.7/171.6/118.5` · 낮 `168.5/166.3/114.7` · 노을 `224.4/172.3/94.7`(R↑·B↓) · 밤 `101.5/99.7/113.1`(B>R, 밝기 0.70×).
- **선택 골드 글로우**: 선택된 가구 스프라이트에 `shadowColor rgba(255,194,58)` + `shadowBlur 22/8` 이중 블리트 외곽 글로우, 지면에 방사형 골드 할로, 골드 3D 바운딩 박스 + 가구 이름 pill. 계측 `debug().glow / glowFrames`.

### ⑤ 정직한 모드 표기 + 깊이 tie-breaker + 뷰포트 컬링 — GPT #312-2·3
- 진단 모달 **`MODE=iso-baked`** (`__HA_DIAG__.mode='iso-baked'`), 우하단 민트 알약 **`M3.1 · 3D ISO`**, `BUILD=M3.1`, `data-build-end="M3.1"`, `__HA_DEBUG__().build='M3.1'`.
- 깊이 정렬 키: `(x+z) → 레이어(wall/fence/decor→item→char) → uid 문자열 tie-breaker` (가구 `inst.uid`, 캐릭터 `c:<id>`, 벽 `w:x,y` …).
- **뷰포트 컬링**: 카메라 가시영역(화면 코너 역투영 + 여유 마진) 밖 벽·문·울타리·수목·디딤돌·가구(스프라이트 bbox)·캐릭터를 정렬·그리기에서 제외. 부팅 직후(빈 부지): 객체 71개 중 **43개 컬링**, 타일 600 → 계측 `debug().cull`.

### ⑥ 아틀라스 메모리 (기록)
| 파일 | 크기 | 해상도 | 압축 | 디코딩(w×h×4) |
|---|---:|---|---:|---:|
| m3_atlas_0.webp | 2048×1864 | 14.56 MB | 353,392 B | 15,269,888 B |
| m3_atlas_1.webp | 2048×2013 | 15.73 MB | 443,434 B | 16,490,496 B |
| m3_atlas_2.webp | 2048×1935 | 15.12 MB | 433,540 B | 15,851,520 B |
| m3_atlas_3.webp | 2048×1191 | 9.30 MB | 329,068 B | 9,756,672 B |
| m3_atlas_shadow.webp | 128×76 | 0.04 MB | 2,516 B | 38,912 B |
| **합계** | | **54.75 MB** | **1,561,950 B (1,525.3 KB)** | **57,407,488 B** |

→ `hotel-architect-project/data/m31_atlas_memory.json`

---

## 2. 검증 결과 (전부 `--disable-webgl --disable-webgl2 --disable-3d-apis` · 390×844 DPR2)
| 검증 | 결과 |
|---|---|
| `python3 hotel-architect-project/tests/verify_m1.py` | **18/18 passed** (파일 무수정) |
| `python3 hotel-architect-project/tests/ui_smoke.py` | **예외 0** (`smoke finished without exceptions`) |
| `hotel-architect-project/tests/m31_qa.py` (신규) | **ALL PASS** — 아래 ①~⑥ 전부 |
| `hotel-architect-project/tests/m3_check.py` | **OK** (배지·build·staff 0 기대값만 M3.1 로 갱신) |
| `hotel-architect-project/tests/m3_flow.py` | **OK** (빈 부지 리셋 staff 0 · BUILD=M3.1 기대값만 갱신) |

### `m31_qa.py` 상세
- **boot**: `mode 3d-iso` · `build M3.1` · `imgLoaded 5/5` · 배지 `M3.1 · 3D ISO` · `MODE=iso-baked` · fps 56~58 · 콘솔/페이지 에러 0.
- **① 빈 부지**: 시작 `{zones:0, inst:0, staff:0, guests:0, jobs:0, day:1, cash:7062}` → `simulateSeconds(366)` → day 4, staff 0, history 3행 `wages:0 / expTotal:0 / cash:7062` (현금 변화 0).
- **①-b 온보딩**: 단계 번호 `[1,2,3,4,5,6,7,7]` · `hireHint` 표시(`👷 인부 고용 160원`) → 클릭 시 builder 1명 고용·현금 -160·배지 숨김 · 최종 `step:null`, lobby/room valid, 토스트 `🏨 호텔 문 열 준비 끝! ★★★`.
- **② 현금 증식 0**: COM02(90원) 배치→철거(45원 환급) 5회 = 매 회 -45원 · 벽(-10)×5 · 문(-18)×5 · 바닥(-8)×5 모두 이득 0 · 도로/구역 밖 배치 거부 & 차감 0 · 구역 칠하기/지우기 반복 차감 0.
- **③ 서쪽 확장(26×16, entry.x 13) + 팬 + 줌**: ppu 33.6(0.7) 타일(10,10) · 48(1.0) (10,8) · 72(1.5) (11,10) — `screenToTile` 왕복 일치·**오배치 0**·각 90원 정확 차감 · 점유 타일 재클릭 거부(`다른 가구가 있는 칸이에요`) 차감 0 · **두 손가락 제스처 중 배치 0**(가구 수·현금 변화 0).
- **④ 글로우 + 라벨 clamp**: 샘플 탭 선택 `i_7` → `glow=i_7`, `glowFrames +25`, 점검 패널 표시 · 390px·360px 에서 전 라벨이 safe-area 안, 왼쪽 가장자리 강제 시 `clamped=true`(`x0=6`).
- **⑤ 아틀라스**: 위 표와 동일 · `decoded = 57,407,488 bytes (54.75 MB)`.
- **⑥ 틴트**: 위 픽셀 평균 + 노을(17.9) 선택 스크린샷 `hour 17.9`, `glow=i_7`, glowFrames 증가 확인.

## 3. 스크린샷 (직접 눈 검수 완료)
- `screenshots/m31_empty_start.png` — 빈 잔디 부지, **직원 0명**, 입구 앞 4×2 펄스 추천 하이라이트 + `🟩 여기에 로비 자리를 그려요`, 가이드 `1/7 · 🟩 로비 자리 정하기`, 배지 `M3.1 · 3D ISO`.
- `screenshots/m31_built_sample.png` — 프리셋 샘플. 좌측 `로비 1`·우측 `객실 3 ★`·`입구` 라벨 모두 safe-area 안에 온전히 표시.
- `screenshots/m31_sunset_selected.png` — 노을 틴트 + 간이 매트 선택(골드 외곽 글로우·지면 할로·골드 바운딩 박스·이름 pill).
- 보조: `tmp3d/m31_hire_hint.png`(인부 고용 배지+5/7 가이드), `tmp3d/m31_guide_done.png`(완료 토스트).

## 4. 배포 확인
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierbz…` → `ok: updated` · "Its 25 saved values are kept".
- 배포 전후 `mini-app state get` — **25개 / 25개, 키 목록 완전 동일**.
- 경고 `clipboard_blocked`(진단 모달 복사 버튼)는 기존 M3 진단 모달 안내 문구대로 "지원되는 화면에서 동작" — 동작 영향 없음.

## 5. 남은 확인 (실기기)
- Android 실기기 WebView 에서 아틀라스 디코딩 메모리 **54.75 MB** · 캔버스 2D 프레임레이트(47~58fps, 테스트 환경).
- 노을/밤 틴트가 기존보다 진하게 들어가므로 실기기 색감 확인 후 계수(0.48/0.34/0.16, 0.90/0.30) 미세 조정 가능.
