# M6.3.1 — 복도우선 루트 · 시설 단일 트랜잭션 · 3F 헬스장 정합 · P2 일괄 마감 · 부지 확장(방 개수 제한 없음)

- 빌드: `BUILD=M6.3.1` (페이지 끝 `data-build-end="M6.3.1"`, `diag build M6.3.1`)
- 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 출력 `/workspace/mini-apps/hotel-tycoon/index.html`
- QA: `tests/m631_corridor_first_qa.py` (S1~S9 ALL PASS) · 스크린샷:
  - `screenshots/m631_corridor_first_and_toast.png`
  - `screenshots/m631_facility_clean_and_3f_gym.png`
  - `screenshots/m631_room5_ext_expansion.png`
- 기준 입력: 뮤즈 Round 12(`#521`, 90.3) · GPT Round 12(`#522`, 89.7) · 동명님 실기기 사진(`#13443`) · 동명님 지시(`#13468` 부지 확장·방 4개 제한 금지)

## 1. P1-1 — 신규 1F `[+ 방]` → 중앙 복도 청사진 우선 (자유 배치 fallback 금지)

- **원인**: 신규 게임 1F 에 중앙 복도가 없는데 `[+ 방]` 2탭만 반복하면 자유 배치 패키지가 바둑판처럼 방을 붙여 `checkinBlocked=44`(동명님 스크린샷과 동일). GPT 대조 실험에서 중앙 복도(1,515원) 먼저 → 방 1~4 청사진 배치 시 `checkinBlocked=0`·벽 교차 0 확인.
- **수정**
  - `m63NeedsCorridorFirst()` = 1F · 복도 없음 · 1F 방 0개(또는 카운터만 시작) · 복도 청사진 자리가 비어 있고 견적 ok.
  - m62 `[+ 방]` 클릭 핸들러가 `window.__HA_M63__.onRoomButton()` 을 먼저 호출 → true 면 자유 배치 테마 모달 대신 **`🚪 중앙 복도 먼저 — 방이 문으로 자동 연결돼요` 모달**.
  - 모달 내용: 1단계 중앙 복도 · 1F (4,7) 추천 자리 (16×2) / **복도 비용 1,515원 = 바닥 800원 + 벽 680원 + 자동 문 35원** / **보유 → 후 잔액 3,000원 → 1,485원** / `✅ 중앙 복도 짓기 (1,515원)` 1버튼 확정(미리보기 바 없이 즉시 확정, 성공 후 자동 정리).
  - `m63QuoteKindAt('corridor')` `grandTxt` 에 **총액 1,515원을 명시**(`1,515원 (바닥·벽 1,480원 + 자동 문 35원)`).
  - **중앙 복도 슬롯 카드는 복도 1종만 노출** — 방·식당·바 옵션 숨김(`m63OpenSlotCard` 에서 `s.kind==='corridor'` → corridor 카드 1장).
  - 기존 자유 배치 세이브(방이 이미 깔린 세이브)는 `needsCorridorFirst` 가 false → 무변환 보존. 문 막힘 감지 시 기존 자동 문 뚫기/진단(`m63Diagnose`·`m63Recover('autodoor')`) 그대로 동작.
  - 시작 자금 흐름: 3,000 → 복도 1,515 → **1,485** → 방 1·2·3 (400×3 = 1,200) → **285원**. 방 4 는 영업 수익으로 400원을 모아 `[+ 방]` 400원으로 연다.
  - 목표 칩(`m62NextGoal`): 복도 전 `🚪 중앙 복도 먼저 놓기 — [+ 방] 1,515원` → 복도 후 `🛏️ 첫 방 만들기 — [+ 방] 400원~` → 방 3실·손님 3명 이후 잔액<400 이면 `🛏️ 방 4 만들기 — 영업 수익으로 400원 모으기 (보유 N원)`, 400 이상이면 `🛏️ 방 4 만들기 — [+ 방] 400원`.
  - 튜토리얼 문구도 `[+ 방] → 중앙 복도 → 테마` 로 갱신(`m46SolveTarget` `🛏️ 첫 방`, `m46StepText`, `decorateModel`).
- **검증(S2/S3/S5)**: 신규 시작 36×22 · `[+ 방]` → 복도 우선 모달(1,515원·3,000→1,485) → 복도 (4,7)-(19,8) → 방 1~3 (좌표 그대로) → 285원 → 방 4 목표 문구(모으기/400원) → 영업 수익으로 방 4 → **12게임일 운영: `checkinBlocked === 0` · `lastBlock === null` · wallBlocks 0 · stallDays 0 · checkins 157** · 45게임초 이동 선분 벽 교차 0 (4,029 선분).

## 2. P1-2 — 하단 `[시설]` → 식당 완성 직후 배치 고스트 잔존 제거 (단일 트랜잭션)

- **원인**: `[시설]→짓기`(`[data-m40zone]`) 는 m46 캡처 리스너가 먼저 `m46StartZoneSet→m43StartPreset` 로 m43 프리셋·고스트·`dock.m43-preset-on` 을 켜고, m63 확정 모달로 넘어가면서 그 프리셋이 살아남아 완료 후에도 `자리 고르는 중`/`코인 부족(4,500원)` 고스트와 도크 사라짐(`.dock.m40-easy-on.m43-preset-on #m40Easy{display:none}`)이 잔존.
- **수정**
  - m63 `[data-m40zone]` 캡처 핸들러: 확정 모달을 열기 전에 **`m43CancelPreset(true)` 로 프리셋/고스트/바를 조용히 정리**.
  - `m63OpenFacilityConfirm` 시작·확정 클릭 시에도 `m43CancelPreset(true)`; `m63BuildKindAt` 시작에도 동일 정리 → 어느 경로(지도 슬롯 카드 · 하단 `[시설]` · 복도 연장)든 **같은 단일 트랜잭션**.
  - `m63AfterSuccess`: `m43CancelPreset(true)` · `__HA_M43__.cancelPreset(true)` · `m43SetGhost(null)` · `.dock` 에서 `m43-preset-on`/`m43-item-on` 제거 · `#m40Easy.hidden=false` · `renderStrip()` · `closeModal()` · 미리보기 바 숨김 · 3버튼 도크 복귀. 실패/취소 시에도 `m63AfterSuccess(type, null)` 로 동일 정리.
- **검증(S6)**: 식당 확정 모달 중 고스트 0 · m43 바 숨김 · 도크 유지 → 확정 후 식당 valid(5,10)-(10,12) · 차감 4,860원 · ghost false · m43Bar/cancel 숨김 · dock 3버튼 · `자리 고르는 중`/`코인 부족(4,500원)` 문구 0 · 4초 후에도 잔존 0 · 조리사·콩이 자동 합류.

## 3. P1-3 — 3F 헬스장 슬롯 · 해금 정합

- **원인**: 3F(인덱스 2) 해금 후 방 2 를 지으면 헬스장 슬롯이 `ZONE_TYPES.gym.unlockStage(4) > stage` 로 견적 실패해 사라지고, `[시설]` 목록에서도 `🔒 4단계` 로 잠겨 3F 청사진(헬스장+방 2)을 완성할 수 없었음.
- **수정**
  - `m63SyncGymUnlock()` — 3F 해금(또는 `cityStage() >= 4`)이면 `ZONE_TYPES.gym.unlockStage = 1` 및 헬스장 아이템 `unlockStage = 1`, 아니면 4 로 원복. 부트·140ms 인터벌·`m63Tick`·슬롯/견적/카드/시설확정 진입 시 동기화.
  - 청사진 시설 슬롯(헬스장 등) 슬롯 카드에 **해당 시설 카드가 최우선**으로 노출되도록 `m63OpenSlotCard` 보강(`M63_SLOT_KINDS` 에 없는 kind → `ZONE_TYPES[kind]` 카드 prepend). 견적 15,000원 · 1탭 미리보기 → 2탭 확정.
  - `m61ShowFloorCard`: 3F 해금 확인/축하 카드에 `🏋️ 3층을 열면 헬스장도 함께 해금돼요 — 3F 청사진(헬스장 + 방 2)` 안내(`data-m631-gymnote`).
- **검증(S7)**: 3F 해금 직후 슬롯 = `f2_room1, f2_room2, f2_gym`(견적 15,000) → 방 2 설치 후에도 `f2_gym` 유지 → 헬스장 카드 최우선 → 완성 → 3F = 랜딩복도+방2+헬스장 → `[시설]` 목록 헬스장 잠금 해제(스파는 4단계 잠금 유지, 수영장·댄스 노출 0). 새 게임(3F 미해금)에서는 다시 `🔒 4단계`.

## 4. 동명님 #13468 — 첫 시작 부지 확장 + 방 4실 개수 제한 없음

- 신규 게임 그리드 **26×16 → 36×22** (`build_m3.py` `newGoshiwonGame`, m62 `m62BuildCounterStart`). 입구 (7,21) · 로비 문(7,13)→도로까지 대리석 산책로. 청사진 좌표(복도 4..19,7..8 · 방 1~4 4..7/9..12/14..17/19..22, y2..5 · 로비 6..9,10..12) 는 그대로.
- 상층 랜딩 앵커를 고정 (12,7) 로 바꿔(`m61AddLandingCorridor` 점수식) 2~5F 랜딩 복도·문·코어 좌표가 부지 확대 전과 동일 → 기존 세이브/청사진 호환 무변환.
- **방 4실은 추천 가이드일 뿐 제한이 아님**: 청사진 방 1~4 를 다 채우면 m63 슬롯이 자동으로
  - `derived_ext_*` **복도 연장**(기존 `m40CorridorExtList` 5칸 확장 산식 재사용 · 벽 환급 포함) + `derived_next_*` **다음 방 추천 자리 2개**(복도 주변 4×4 · `m62 quotePackageAt` 통과 · 서로 링 1칸 이격 · 확장 복도 자리 회피) 를 계속 제안.
  - 상층(2F+)도 청사진을 다 채우면 `derived_next_*` 다음 방 자리를 계속 제안.
  - `corridor_ext` 카드 1종 · `m63QuoteKindAt('corridor_ext')`/`m63BuildKindAt('corridor_ext')`(→ `m40ApplyCorridorExt`).
  - UI 어디에도 '최대 4개/방 4개까지/4실 제한' 문구 0.
- **검증(S4)**: 방 4실 후 슬롯 = `derived_ext_20_7(20,7)-(24,8)` + `derived_next_*` 2개 → `[+ 방]` 2회로 방 5 (13,10)-(16,13)·방 6 (1,10)-(4,13) → 복도 연장 390원(벽 환급 40 포함) → 복도 (4,7)-(24,8) → 다음 연장 (25,7) + 다음 방 자리 이어서 제안. 스크린샷 `m631_room5_ext_expansion.png`.

## 5. P2 일괄 마감

- **상단 토스트 ↔ 좌상단 HUD(✨ 단골·📸 사진첩·👑·🎯 목표 칩) 겹침 0**: `m63FixChipForToast` 가 토스트가 `#m62Hud`(목표 칩 포함)와 겹치면 HUD 바로 아래(하단+6px)로 `marginTop` 을 내림(HUD 자체는 0px 불변). QA S8: 토스트 top 142 ≥ HUD bottom 136, 겹침 0×0.
- **리뷰 팝업 ↔ 점검 패널 분리**: `body.m63-simple #m62ReviewCard{z-index:14}` (점검 패널 18) · `m63ReviewCardBlocked()`(점검 패널 열림·모달 열림) → `m62ShowReviewCard` 가 차단 · `m63HideReviewCard()` 140ms 인터벌 · `m63OpenInspectPanel` 즉시 숨김. QA S8: 평소 정상 표시, 패널 열림 중 차단·강제 표시도 300ms 내 숨김.
- **만실 정상 vs 체크인 정지 구분**: `m63Diagnose` 7번 재작성 — `freeN===0 && broken===0 && dirty===0` 일 때 ⓐ 유효 객실 0 → `⛔ 체크인 정지 — 유효 객실 0`, ⓑ 청결 70 미만 또는 ready 침대인데 배정 실패 → `⛔ 체크인 정지 — 들어갈 수 있는 객실 0 (청결 70 미만)` + `🧹 청소 부르기`, ⓒ 전 침대 `in_use`/예약 만실 → **장애 아님(진단 0)** — `모든 침대 사용 중` 문구 제거. QA S8: 만실 → diag 0, 청결 40 → 청결 정지 표기.
- **튜토리얼 문구 `[+ 방]` 통일 · 중복 '직접 꾸미기' 정리**: `[＋ 방 붙이기]`/`[+ 방 붙이기]`/`[방 붙이기]` 문구를 `[+ 방]` 으로 통일(`m46_extras`·`m49_extras`·`m59_seasons`·`m40_extras`·`m62`). 간단 모드 CSS 로 `.m62-pm-direct`·`.m40-sq-extra-btn[data-m40="edit"]`·`.m40-sq-extra` 숨김 → '직접 꾸미기'는 `⋯ 더보기` 의 `🛠️ 고급 꾸미기` 에서만.
- **층 무관 고장 알림·수리**: `m63BrokenAll`(전 층), `m63ZoneOfInst`, `m63RepairInfo/OpenRepairModal/InstantRepair/HireThenRepair` 전 층 대응. 2F 에서 1F 고장이 있을 때 상단 배지 `🔧 다른 층 고장 N개 · 수리` → 수리 모달(대상 `객실 · 1F`) → `🔧 수리공 고용 (180원)` 시 고용 후 전 층 즉시 수리. 점검 패널에도 `🔧 고장 N개 (다른 층 N개 포함)`. `#m62GoalChip` 이 '고장' 문구면 탭 가능(`data-m63goalrepair`) → 수리 모달.
- **'잠시 쉬어가요' 장기 잔존 완화**: 휴식 안내는 1F 이고 방이 1개일 때만 + `restRemainingMs>0` 일 때만 → 방을 더 지었거나 타이머가 끝나면 바로 다음 행동(방 4·미션 등) 안내. 2F 등 다른 층에서는 표시 안 함.
- **평점 2.8~3.1 정체 완화(체감 강화)**: `m63RatingMilestone` — 3.0/3.5/4.0/4.5★ 돌파 순간 토스트(가장 높게 넘은 마크 · 4.5★까지 남은 가중점수), 3.5★ 미만 정체 시 45게임초 쿨다운으로 약점+한 줄 해법 토스트(리뷰 3개 이상). 경제 밸런스는 변경 없음.
- **위층 서비스 주문 대기 여유**(3F 바 등에서 서버가 계단으로 오는 시간 보정): `build_m3.py` 패치로 waitServe 타이머 = `9 + max(0, 시설 층) * 5` 초 (같은 1F 주문은 9초 그대로). 이 보정으로 3F 바·헬스장 등 위층 시설이 정상 서빙됨. m63 QA S8b 는 이 변경에 맞춰 '서버 0명 → 매출 0 → 원클릭 고용 → 매출>0' 시나리오로 적응(문서화).
- **캡션 폰트 깨짐(□□) 방지**: QA `compose()` 의 `_plain()` 이 제목·부제·라벨·풋터에서 이모지를 제거한 뒤 NotoSansCJKkr 로 렌더 (m63/m631 스크린샷 모두 적용).
- **부가 수정**: 건설 직후 자동 정리(`m63TidyBars`)가 사용자가 방금 연 점검 패널·모달은 닫지 않도록 유지(3.5초). 리뷰 카드·점검 패널·고장 목표 칩 관련 회귀 0.
- **부가 수정(겹침 감사)**: `m53GradeObstacles` 에 `m62Hud` 추가 — 미니(384×369) 튜토리얼 상태에서 떠 있는 `⬆️ 방 업그레이드` 단축 버튼이 좌상단 HUD 의 `👑` 단골 칩을 가리던 hit_blocked 3건 제거 → `m42_overlap_audit` 173상태 0건.

## 6. 검증 · 배포

- `python3 build_m3.py` → `BUILD=M6.3.1` (`data-build-end="M6.3.1"`).
- `python3 tests/m631_corridor_first_qa.py` → **S1~S9 ALL PASS** (`data/m631_report.json`).
- 기존 회귀 전부 PASS: `m63_simple_ux_qa.py`(S1~S13) · `m623` · `m622` · `m621` · `m62` · `m613`~`m59` · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건. (M6.3.1 동작 변경에 맞춰 m63 S1 문구토큰·S3 복도 카드 1종·S8b 서버 0명 시나리오를 적응·문서화.)
- 미니앱 상태 보존 배포: 백업 `backup/m631_state_predeploy_fulldump.json`·`backup/m631_state_predeploy_values.json` → `mini-app update` → `mini-app pull` md5 일치(`0138ee75e8de21916a99b39638d42a7a`) · 저장값 147키 전체 보존(내용 106키 바이트 동일 · 대용량 41키는 문자수 동일 확인) · 결과 `backup/m631_update_result.txt`.
- GitHub `main` push + Release `v6.3.1` (`hotel-architect-m631-runnable.zip`, sha256 64자, HTTP 200, 개인정보/백업 제외).
- 4F 댄스·5F 스카이라운지는 M6.4 예정 라벨만 유지(미구현 시설 DOM 노출 0).

## 7. 배포 기록 (2026-12-29)

- GitHub main 커밋: `da7fae0` (push 완료) · 문서 커밋 별도
- 미니앱: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` update 완료 · pull md5 `0138ee75e8de21916a99b39638d42a7a` == 로컬 md5 · 저장값 147키 보존 (내용 비교 106키 바이트 동일 · 대용량 41키 문자수 동일)
- Release **v6.3.1** (Latest): `hotel-architect-m631-runnable.zip` — 3,657,807 bytes · sha256 `88acc03d3d1b7f07c2e96cc5075c0ac94452eb76da36c2c534580388edcaaff1` (64자) · 다운로드 HTTP 200 · 자산 digest 일치
- URL: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.3.1

> M6.5.1 회귀 유지: BUILD=M6.5.1 에서도 `tests/m631_corridor_first_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m631_corridor_first_qa.py` ALL PASS (점검 패널 클램프·가드 추가 후에도 복도우선 루트·시설 단일 트랜잭션 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m631_corridor_first_qa.py` ALL PASS (복원 커밋 read-back 보강 후에도 복도 먼저·1F 카운터 시작 유지 확인).

> M6.5.6 기록: BUILD=M6.5.6 — 타이틀 UX 변경 라운드에서는 이 QA를 재실행하지 않았고, 이전 QA 스크립트의 빌드 토큰만 M6.5.6으로 동기화했다 (M6.5.6에서 재실행한 회귀: `tests/m654_restore_pin_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/ui_smoke.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`).
