# M6.2.3 — 뮤즈 #508 실플레이 P1 소프트락 + P2 6건 · GPT #509 P1 2건 + P2 2건 · 동명님 Android P1 2건

- **빌드**: `BUILD=M6.2.3` (페이지 끝 `data-build-end="M6.2.3"`, `__HA_M62__.build='M6.2.3'`, 진단 `build=M6.2.3`)
- **미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 소스 `mini-apps/hotel-tycoon/index.html`
- **Release**: `v6.2.3` · `hotel-architect-m623-runnable.zip` (3,614,698 bytes · sha256 `6f622f1eeb12be4b92cb8d47f762609e66045a48716f6a372140f131ec968974` · 공개 업로드·HTTP 200·64자 sha256 일치 확인)
- **중심 파일**: `m2_parts/m61_floors.js` · `m2_parts/m62_simplify_dopamine.js` · `m2_parts/m46_extras.js` · `m2_parts/m34_extras.js` · `m2_parts/m3_view.js` · `m2_parts/m601_polish.js` · `m2_parts/m59_seasons.js` · `m2_parts/m40_extras.js` · `m2_parts/m38_extras.js` · `build_m3.py`
- **목표**: 뮤즈 Round 10 `#508`(89.8) P1 소프트락 1 + P2 6, GPT Round 10 `#509`(89.3) P1 2 + P2 2, 동명님 Android 실기기 P1 2 → 두 AI 90점+ 통과.

## A. 뮤즈 #508 — P1 소프트락 + P2 6건

### A1. [P1] 새 게임 3,000원 → 방 없이 2F 해금 시 소프트락 — 이중 안전장치
- 원인: 1F 에 방 없이 2F 를 열면 자금 0원 + 2F 에 방 지을 돈 0원 → `방 붙이기: 복도 먼저!` / `복도 확장: 자리 없음` 사실상 막힘.
- ① **해금 사전 가드**(`m61_floors.js`): `m61UnlockGuard(f)` — 상층(2F~5F) 해금 전 **`1F 객실 ≥ 1`** (`need_room1`) + **해금 후 잔고 ≥ `M61_UNLOCK_RESERVE = 400`원**(최소 방 개설비, `need_reserve`) 확인. `m61Unlock(f, {force:true})` 로legacy/디버그·기존 테스트만 우회. 차단 시 `stats.unlockBlocked++` · `lastUnlockBlock` 기록 · 모달 `data-mode="deny"` + `"1층에 객실 1개를 먼저 만들거나 방 만들 돈 400원이 남아야 해요"` + 보조 줄(`.m61-fm-need` — `1층 객실 N개 · 해금 후 잔고 N원 → 1층 객실 1개 이상 + 해금 후 400원 이상 필요`) + 토스트 동일 문구. 확인 모달(`data-m61confirm`) 은 조건 충족 시에만 노출.
- ② **빈 1F 상태에서도 자동 랜딩 100% 보장**: `m61AddLandingTransitFree(f)` — 구역·허브가 하나도 없는 빈 층(강제 호출·구 세이브)에도 입구 근처 자유 칸에 무료 계단 코어 `COM02`(`source:'landing'`, `state:'ready'`, `paidCost 0`, `paidTxId:'tx_landing_...'`, `freeStanding:true`) 배치. `m61AddLandingTransitNearHub` 의 허브 0개 경로가 이 fallback 으로 연결. `m61EnsureTransitPair(f)` — 위층에 ready 코어가 있는데 아래층(1F)에 없으면 연결 코어를 함께 보장. `m61EnsureEmptyFirstFloorLanding()` — 객실 0·구역 0 인 1F 에 상층이 열려 있으면 상층 랜딩 + 1F 연결 코어 보장. `m61Unlock` 끝 · `m61SwitchFloor` · `m62EnsureLandingHere` · `m62EnsureLandingHere`(1F 레거시 경로)에서 호출. `__HA_M61__` 에 `unlockGuard / floorRoomCount / unlockReserve / unlockGuardMsg / lastUnlockBlock / ensureTransitPair / ensureEmptyFirstFloorLanding / addLandingTransitFree` 노출.
- 실측: 새 게임(3,000원·객실 0) → `unlock(1)` `{ok:false, reason:'need_room1'}` · 자금 3,000원 유지 · 모달 deny + 사유. 1F 객실 1개 + 잔고 3,399원 → `need_reserve`(해금 후 399) 차단 · 3,400원 → 해금 성공·잔액 400원 → 2F `choosePackage('natural')` 성공·잔액 0·객실 valid (소프트락 0). 빈 1F 강제 + `unlock(1,{force:true})` → 2F 랜딩 복도 5×2(`m62landing`) + 코어 ready + 1F 자유 코어 ready + 1F 입구→2F 복도 경로 존재(pathLen 3). 코어 삭제 후 `ensureEmptyFirstFloorLanding()` 재보장.

### A2. [P2①] "테마 교체" 버튼 라벨 명확화
- 객실 선택 검사창 헤더 버튼 `#m62SwapBtn` 텍스트 `🔄 패키지 교체` → **`🔄 테마 교체`** (`title`/`aria-label` 도 `테마 교체 — …`), 교체 모달 타이틀 `🔄 테마 교체`, 추가 가구 확인 모달 `🔄 테마 교체 — 추가 가구 확인`.

### A3. [P2②] 패키지 완성/교체 후 3~4초 자동 정리
- `M62_TIDY_MS = 3200` · `m62ScheduleTidyAfterPackage()` (성공 직후 예약) → `m62TidyAfterPackage()`: ① 완성/되돌리기 토스트(`#toast.show`, `m44-has-undo`, `#m44UndoBtn`) 닫기, ② 검사 패널(`#inspectPanel.show`) 닫고 선택 해제, ③ 하단 임시 테마 바(`#m52SetBar`) hidden + `m52SetMode('root')`, ④ `#m34CtxBar`/미사용 `#m43Bar` 숨김, `stats.tidyRuns/tidyLast` 기록. `__HA_M62__.tidyAfterPackage/tidyNow/tidyMs` 노출. 실측: 완성 0.5초 후 `setBarHidden:false`·`inspectPanel show`·`toast show m44-has-undo` → 3.7초 후 전부 닫힘(`tidyRuns 1`).

### A4. [P2③] 봄 미션 완료 후 목표 칩 즉시 갱신
- `m62CompleteMission`: 완료 즉시 옛 `다음 목표` 알약(`guidePill.show`) 제거 + `#m62GoalChip` 을 `🎯 + m62NextGoal()`(실제 다음 진행 목표 — 예: `🍽️ 레스토랑 — ✨ 새 시설 · 3객실·인력 비용`)으로 즉시 교체·표시. `updateGuidePill` 래퍼: `missionShown && missionDone` 이면 `guidePill` 숨김(목표 칩 단일 표시). 실측: 봄 미션 완료 → 목표 칩 `display:block` `🍽️ 레스토랑 — …`, `guidePill` show 없음, `document.body.innerText` 에 `잠시 쉬어가요` 0건.

### A5. [P2④] "🤝 FA 시장" → "🤝 인재 시장" 통일
- `m40_extras.js`(직원 빠른 고용 모달: `🤝 인재 시장 <small>경력직 스카우트</small>`, `3단계가 되면 🤝 인재 시장이 열려요.`, `🤝 인재 시장에서 경력직을 스카우트할 수 있어요.`) · `m38_extras.js`(`🤝 인재 시장 · 매각 & 스카우트`, `📋 인재 등록`, `인재 매각`) 전부 치환. 소스 `m2_parts/*.js`·빌드 HTML 에 `"FA 시장"` **0건**. (`m40_easy_qa`·`m38_qa` 의 문구 단서 2줄 적응.)

### A6. [P2⑤] 우측 레일·팁 플로팅 텍스트 겹침/잘림 클램프
- `m3_view.js` 플로팅 텍스트 루프: 프레임마다 `#m61FloorRail` · `.side-tools` 의 `getBoundingClientRect().left` 기준으로 `floatSafeR` 계산 → 텍스트 중심 `fx` 를 `floatSafeR - tw/2 - 4` 로, 왼쪽 `4 + tw/2 + 4` 로 클램프. `placedF` 에 `clampedX` 기록, `window.__HA_FLOAT_SAFE_R__` 노출. 실측: 최우측 타일에서 `🍯 허니 우드 ×1.15 · 팁 +9원` → `safeR 327 < railLeft 332`, `x1 327`, `clamped:true`, 레일 겹침 0.

## B. GPT #509 (89.3) — P1 2건 + P2 2건

### B1. [P1①] 표기 가격 단일 기준 — 399 차단 / 400·619·900 성공
- 원인: `m62BuildPackage` 는 표기 가격 400원만 검사 → `m43ApplyPreset` 에서 원가(바닥·벽·가구 + 자동 문 35원 = 2F 기준 842원)를 먼저 차감 → 잔고 619원·400원이면 자동 문(`G.cash < cc.net`)이 건너뛰어져 `no_door` 로 롤백(`❌ 🌿 포근 내추럴 자리에 지을 수 없어요`).
- 수정(`m62BuildPackage`): `m62rawPre = floorCost+wallCost+furnCost+doorNet`, `m62bridge = max(0, m62rawPre − P.price)` 를 잠시 선지급(`window.__HA_M62_BRIDGE__`)하고 `m43ApplyPreset` 호출 뒤(성공·실패 모두) 회수 → 고정가 정산(`m62AfterApplyPreset`)과 합쳐 **최종 차감 = 항상 P.price**. `m59WarnLowBalance` 는 브리지 인식(`q.total + bridge`)으로 "공사 후 잔고 N원" 경고를 실제 최종 잔고 기준으로 표시.
- 실측(2F 랜딩·객실 0, `choosePackage('natural')`): **399** 차단·잔액 399 · **400** 성공·잔액 0·객실 valid · **619** 성공·잔액 219 · **900** 성공·잔액 500.

### B2. [P1②] "식당 바로 짓기" → 고스트 겹침 0 + 식당 안내 모달(설치비 + 인력 비용)
- `m34_extras.js` `m37JumpFacility`: 구역 없을 때 자유 구역 페인트 모드(고스트 겹침·확정 비활성) 대신 `__HA_M62__.openFacilityGuide(f.zone)` 로 연결(없으면 `m40OpenFacilities()`).
- `m62OpenFacilityGuide(zoneType)` · `m62FacilityGuideInfo`: 모달 `🍽️ 레스토랑 — 식당 짓기 안내` — 시설/`총 설치비 4,500원`(자동 자리 있으면 실제 견적 합)/`조리·서빙 인력 요리사 190원 · 콩이(서빙) 170원 (합계 360원)`(이미 있으면 `(이미 있음)`)/보유·부족액/자리 없음 경고 + `🍽️ 세트 놓기`(자리 있을 때만) · `✨ 새 시설 카드 열기` · `닫기`. `m62StartFacilitySet` → `__HA_M46__.startPreset`. 모달 열기 전 선택·검사창 정리.
- `m46ActFallback('restaurant')`: `m46BestAny('restaurant')` 자리 없으면 고스트 없이 같은 안내 모달로 연결. `__HA_M46__.bestAny/solveTarget` 노출. 실측: `jumpFacility('restaurant')` → 모달 오픈·`presetState()` null·`총 설치비`/`조리·서빙 인력`/4,500·190·170원 표기 · `새 시설 카드 열기` → `✨ 새 시설 — 단계별 해금` 모달.

### B3. [P2③] 객실 업그레이드 도크 오터치 방지
- `m62OpenUpgradeConfirm()` — `#m40Easy [data-m40="up"]` 클릭 가로채기(capture, `stopImmediatePropagation`) → 모달 `⬆ 객실 업그레이드 — 확인`(대상 `🛏️ 객실 1 · 간이 매트 → 원목 싱글침대`, 차액 `800원`, `보유 → 업그레이드 후`) + `⬆ 업그레이드 (800원)` / `취소`. 취소 시 차감 0, 확인 시 차액만 차감. 직접 API(`__HA_M40__.upgrade` / `m46ActFallback('upgrade')` 자동 가이드)는 기존처럼 1스텝. 실측: 클릭 직후 차감 0 · 취소 0 · 확인 `cashDelta −800`·`bed_001→bed_007`·`upgrades 1`.

### B4. [P2④] 첫 손님 이름 '하율' → '하늘' 통일
- `build_m3.py` `must_replace`: `FIRST_NAMES` 배열의 `'하율'` → `'하늘'`. 빌드 HTML `하율` **0건**, 스토리 첫 손님 `M601_OPENING_GUEST = { name: '하늘' }` 과 통일.

## C. 동명님 Android 실기기 — P1 2건

### C1. [P1①] 튜토리얼 중 상단 현황판(HUD) 깜빡임 + 6px↔32px 덜컥거림 → 0.0px
- 원인: `m601AppendAlertChips` 가 매 HUD 틱마다 `.m601-chip`(계절 퀘스트 칩)을 제거·재생성 → `m62SyncUi`(120ms 간격)가 `m62SeasonQuestHidden()` 이면 그 칩을 삭제 → 추가↔삭제 반복 → `m62FitHud()` 가 `alertStrip` 유무에 따라 `#m62Hud.style.top` 을 6px↔32px 로 번갈아 적용.
- 수정: `m601AppendAlertChips` — `window.__HA_M62_QUEST_HIDDEN__()` 이면 퀘스트 칩을 아예 생성하지 않고, 칩 시그니처(`_m601ChipSig`) + 개수가 같으면 DOM 재생성 생략(멱등). `m62FitHud` — 같은 값이면 style 미변경(알림 스트립이 실제로 생기면 그대로 내려 받침 — 미니 뷰포트에서 스트립을 가리지 않게).
- 실측: 튜토리얼 4초 × 100ms 샘플 40회 — `.topbar` / `.toprow` / `.speed-group` / `#m62Hud` / `#m62GoalChip` / `#alertStrip` 모두 `top·height` 변동 **0.00px**, `#m62Hud top 6px`, `.m601-quest-chip` 최대 0개, alertStrip 자식 최대 0.

### C2. [P1②] 튜토리얼 1단계 "👇 여기!" 가 '구역' 탭·로드맵 알약을 가림 → 실제 [+ 방 붙이기] 타깃 + 무겹침
- 원인: `ha_m40_mode='free'`(직접 꾸미기)가 저장된 기기에서 부팅 시 easy OFF → `m62` 의 `m46SolveTarget` 이 `.mode-btn[data-mode="zone"]` 을 지목 → `👇 여기!` 가 도크 탭 위 + 바로 위 로드맵 알약(`#m601DockHead`, `★3.0→4.5 · 1F→5F 예정`)과 겹침.
- 수정: `m62EnsureFirstRoomEasy()` — 첫 방 튜토리얼(`m62room`) 단계에 **들어선 순간 1회** `m40SetEasy(true, true)`(저장된 '직접 꾸미기' 모드 무시, `stats.easyForced`; 매 틱 강제하지 않아 사용자가 직접 끈 모드를 되돌리지 않음). `m46SolveTarget`(`m62room`) → `#m40Easy [data-m40="room"]` 만 타깃(없으면 `#m46ActBtn`). `m46PlaceHere` — 보호 요소(`#m601DockHead`, `#m62Hud`, `#m62GoalChip`, `#alertStrip`, `.topbar`, `#m46Bubble`, `.side-tools`, `#m61FloorRail`)와 겹침 검사 후 후보 위치(대상 위 → 도크 위 → 아래 → …) 중 비겹침 선택.
- 실측(`ha_m40_mode='free'` 저장 후 재부팅): `easy:true` · `target.selector == '#m40Easy [data-m40="room"]'` · `found/visible/hit true` · `here` `y 677~700` vs `dockHead y 705~726` → **겹침 0** · 대상 버튼 겹침 0 · 안내 문구 `[＋ 방 붙이기]` 와 타깃 1:1 일치.

## D. 검증 · 회귀 · 배포

- **신규**: `tests/m623_muse_live_fixes_qa.py` S1~S13 **ALL PASS** (S1 정적 · S2 해금 가드/경계 · S3 빈 1F 랜딩 · S4 테마 교체 · S5 자동 정리 · S6 목표/인재 시장/플로팅 클램프 · S7 399/400/619/900 경계 · S8 식당 안내 모달 · S9 업그레이드 확인 모달 · S10 하율→하늘 · S11 HUD 0px · S12 튜토리얼 타깃/무겹침 · S13 스크린샷 2종).
- **기존 회귀 전수 PASS**: `m622_gpt90_qa.py` · `m621_round8_fixes_qa.py` · `m62_simplify_dopamine_qa.py` · `m613_p1_sweep_qa.py` · `m612_integrity_qa.py` · `m611_crossfloor_qa.py` · `m61_multifloor_qa.py` · `m602_hotfix_qa.py` · `m601_polish_qa.py` · `m60_couples_qa.py` · `m59_seasons_qa.py` · `verify_m1.py` 18/18 · `m42_overlap_audit.py` 173상태 0건.
- **테스트 의도적 적응(동작 변경 반영, 문서화)**:
  - `m622_gpt90_qa.py` S2·S7: 빈 1F 에서의 2F 해금은 이제 UI 가드로 차단되므로 랜딩 시나리오는 `unlock(1, {force:true})` 로 호출(가드 우회 = 레거시 경로 검증).
  - `m613_p1_sweep_qa.py` S2·S5·S7: `newGoshiwonGame()` 직후 1F 객실 0 상태에서 해금하던 3곳 → `unlock(f, {force:true})`.
  - `m40_easy_qa.py` A3: 업그레이드 도크는 이제 확인 모달을 거치므로 클릭 뒤 `[data-m62upconfirm]` 클릭 추가.
  - `m38_qa.py`: `인재 시장` 문구 단서 2곳 치환.
  - `m61_multifloor_qa.py`·`m62_simplify_dopamine_qa.py`·`m621_round8_fixes_qa.py`: 정적 빌드 태그 검사를 현재 `BUILD` 자동 인식(M6.x)으로 일반화.
  - `m613`·`m612`·`m611`·`m61`·`m602`·`m601`·`m60`·`m59`: 정적 빌드 태그 `M6.2.3` 승격.
  - `m611_crossfloor_qa.py` S3: 랜딩 계단 제거 루프를 위층(1) 먼저로 — 아래층 코어가 사라진 순간 `m61EnsureTransitPair` 가 1F 코어를 다시 붙이지 않게.
- **스크린샷**: `screenshots/m623_2f_guard_and_theme_swap.png` · `screenshots/m623_clean_goal_and_staff.png`.
- **배포**: 미니앱 배포 전 134키 스냅샷 백업(`backup/m623_state_predeploy_fulldump.json`) → 배포 → pull md5 `4933139c5aef595d28de84ba19845f91` == 로컬 빌드 md5 → 저장값 **134/134 바이트 동일 보존**(574,635 bytes · agg md5 `f7c7fd55dd2564d81fa00abe8c66c2aa`, `backup/m623_state_compare.json` identical true). (M6.2.2 때 131키 → 사용자가 그 사이 플레이해 134키)
- **GitHub**: `kdmgogogo999-lab/hotel-architect` main 커밋 `f039645` 푸시(noreply 이메일, 개인정보/저장값 JSON 제외) + Release [`v6.2.3`](https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.2.3) (`hotel-architect-m623-runnable.zip`, 3,614,698 bytes · sha256 `6f622f1eeb12be4b92cb8d47f762609e66045a48716f6a372140f131ec968974`, HTTP 200·sha256 일치 확인).
- **구현 커밋**: `f039645` · **문서 커밋**: 이 노트 갱신 커밋.

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m623_muse_live_fixes_qa.py` ALL PASS.
