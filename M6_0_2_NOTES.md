# M6.0.2 작업 노트 — 핫픽스 (GPT #474 P0/P1 · 뮤즈 #473 오프닝)

- 빌드: `BUILD=M6.0.2` (`data-build-end="M6.0.2"`, 진단 build `M6.0.2`, 부품 모듈 build/copyVersion 모두 `M6.0.2`)
- 신규 모듈: `m2_parts/m602_hotfix.js` (빌드에서 `m601_polish.js` 뒤에 주입)
- 최소 패치: `m49_extras.js`(오프닝 첫 버튼 연속·단일 컷 표시), `m601_polish.js`(겨울 '첫눈 커플' 실제 2인 커플 전용), `m3_style_extra.css`(M6.0.2 블록), `build_m3.py`
- 팀 지적 원문: `data/expert_90_rubric.md` — 뮤즈 `#473`, GPT `#474`

## 1) [P0 · GPT #474 ③] 청결<70 빈 객실 영구 영업 정지 차단
- **원인**: `freeRooms`·2인 후보는 `clean>=70`을 요구하는데, 저장 재개(resume) -10·퇴실 -25·청소 +25가 어긋나 `clean=65/50` 빈 객실이 `READY`·청소 job 0으로 영구 정지.
- **자동 청소 job**: `m602AutoCleanTick()`이 매 시뮬 틱(`updateJobsAndStaff` 래핑)·HUD 갱신·`restoreSnap`에서 빈 객실의 `clean<70` 또는 job 없는 dirty 침대를 찾아 `enqueueJob('clean', bedUid, zoneId)` 1개 생성(zone 당 중복 0 · dirty 고아 복구 · 저장 로드 즉시 복구).
- **1회 청소로 ≥70 회복**: `completeJob` 래핑 — room clean 이 45 미만이면 완료 직전 45로 보정해 `+25 ≥ 70`이 되게 하고, 완료 후에도 `<70`이면 70으로 보정.
- **READY/영업중 조건**: `m602RoomStatus` + `freeRooms`·`m60FindCandidates` 래핑으로 청소 작업 중(또는 dirty 침대)인 객실은 예약 후보에서 제외. `clean>=70 && 점유 해제 && 청소 완료`일 때만 `ready`(영업중·예약 가능). 임계값 70은 완화하지 않음.
- **검증**: `clean=65`·`clean=50` 강제 세이브 → 재로드 즉시 clean job 1개 → 청소 후 `clean>=70`·`ready`·`freeRooms 1` 재개. 서비스 종료 -10 + 실제 투숙/퇴실 100회 반복(수리공 포함): **영업 정지 0건**, 자동 청소 job 40~42회 생성, 최종 ready·clean 75.

## 2) [P1 · GPT #474 ④] 3★ 침대 교체 스크롤/클릭 뚫림
- **검사창 scrollTop 보존**: `updateInspector` 래핑 + `#inspectPanel` scroll 리스너 + MutationObserver + rAF/40ms 복구. `m42Layout`이 인라인 `maxHeight`를 잠시 비울 때 생기는 scrollTop 절단도 되돌림(`overflow-anchor:none`). 검사창을 120px 스크롤한 채 HUD 갱신 700ms 후에도 120 유지.
- **하단 고정 교체 바** `#m602SwapBar` (`#viewport` 하단 6px·z-index 26·`pointer-events:auto`): 3★ 객실을 선택하면 자동 노출, 버튼 높이 68px(≥44px), 바탕 클릭 차단 없음. 버튼 클릭 → `m602DoSwap` → `m601BedSwap` 직접 실행.
- **차액 환급 근거**: 각 옵션에 `기존 유료 구매 배분 1,280원(카탈로그 314원) 전액 환급 · 새 침대는 카탈로그 가격 기준` + `899원 환급 = 기존 환급 1,280원 − 새 퀸 381원` 표시(`차액 -899원` 유지 — m601 회귀 계약).
- **검증(384×824)**: 실제 마우스 hit-test 탭 → 클릭 대상은 바의 `EM`(퀸)뿐, 뒤의 객실세트 버튼 클릭 0. 1탭으로 `bed_014→bed_013` 교체·`paidCost 1280 → 381`·`cash 20,000+1,280−381=20,899`·토스트 `차액 -899원`·`정원 2명(1팀)`·교체 후 ready·검사창 유지.

## 3) [P1 · GPT #474 ⑤] 객실 상태 분리 · 1팀 정원 · 겨울 퀘스트
- **상태 분리**(`m602RoomStatus`/`m602RoomInspectorHtml`, `m601RoomStatus`·`m601ReasonLabel`·`m601RoomInspectorHtml` 재할당 + `__HA_M601__` API 갱신): `broken`(🔴 영업중지 · 🔧 침대 고장) / `cleaning`(🧹 청소 중) / `missing`(⚠ 필수 가구 누락) / `blocked`(⚠ 예약 불가 · 통로/구조) / `lowclean`(🧹 청결 부족 N%) / `occupied`(🟢 영업중 · 투숙/예약 중) / `ready`(🟢 영업중 · 예약 가능).
- **청소 중 오표시 제거**: `refreshZones` 래핑 — 침대가 dirty라서 생긴 `missing_furniture`는 방을 임시 `valid`로 두고(`m602SoftCleaning`), `m34Status=CLEANING`·캔버스 배지 `🧹 청소 중`·`reasonLabel` `🧹 청소 중`. 청소 중 검사창·캔버스 라벨에 `필수 가구 없음/누락` 0건.
- **1팀 정원 표기**: `capacityText = 정원 2명(1팀)` (퀸+싱글 혼재도 2명 1팀) / `정원 1명`.
- **겨울 '첫눈 커플'**: `m601QuestSpawnOne`이 겨울에는 `m60SpawnParty('couple')`로만 2인 커플 파티를 스폰(퀸 후보 없으면 미발동), `m601QuestTick`/`m601QuestComplete`가 두 멤버 존재 + `party.type==='couple'` + 커플 예약 `STAY/CHECKOUT`일 때만 완료(+150원·⭐+0.1 1회). 단일 손님 `toRoom` 상태만으로는 미완료.

## 4) [P1 · 뮤즈 #473 1·14] 오프닝 3컷 다듬기
- **컷2 중복 줄 제거**: `m49_extras.js` — 현재 컷 대사만 `is-on`(나머지 `display:none`), 각 컷에 자기 대사 1줄만 표시.
- **하늘 얼굴 초상**: `m602HaneulPortrait()` 인라인 SVG(하늘 배경·구름·갈색 단발·별 머리핀·민트 카디건·볼터치)를 `onOpeningCut(1)`에서 `#m49OpenPortrait`에 표시(가방 아이콘 제거).
- **컴팩트 비율·가독성**: `@media (min-height:600px)`에서 카드 352px·초상 146px·다이얼로그 min-height 74px — 384×824에서 카드 423px, 위아래 빈 공간 `gapRatio 0.486(<0.5)`. 안내 글자 11.5px·#4a3626·흰 알약 배경(대비 10.28:1), 건너뛰기 11.19:1, 본문 4.5:1 이상.
- **첫 버튼 연속 감상**: `m49StartNext()` — 컷 1·2에서는 `✦ 다음 대사 보기 ▸`로 다음 컷 진행, 컷 3에서 `✨ 좋아요, 시작해요!`로 완료(`opening3Done`·`openingRewardDone` 저장). `건너뛰기`는 별도 즉시 종료(`lastResult='skip'`, `skippedOpen=true`).

## 5) 검증 증거
- `tests/m602_hotfix_qa.py` → **[ALL PASS]** (`data/m602_report.json`):
  - P0: 65/50 재로드 복구 · 100회 반복 정지 0건 · 청소 중 후보 0 · 청소 중 라벨/배지 · 정원 2명(1팀)
  - P1b: 겨울 단일 침대 미발동 · 퀸 커플 스폰→toRoom 미완료→예약 STAY 완료(+150원·⭐+0.1)
  - P1c: 하단 바 384px 안·버튼 68px·hit-test 탭(뒤 UI 0)·scrollTop 120 유지·정확 정산
  - P1d: 컷 1→2→3 첫 버튼 연속·컷별 단일 대사(중복 0)·하늘 얼굴·gap 0.486·대비 10.28:1·건너뛰기 분리
- 회귀: `m601_polish_qa` · `m60_couples_qa` · `m59_seasons_qa` ALL PASS · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건.
- 스크린샷: `screenshots/m602_opening_fixed.png` (오프닝 3컷 montage) · `screenshots/m602_clean_and_swap.png` (청소 상태 분리 + 3★ 교체 바 384px).

## 6) 산출물 · 배포
- Release ZIP: `hotel-architect-m602-runnable.zip` — **3,522,307 bytes = 3.36 MiB = 3.52 MB** (sha256 `f46be2a0094b015e3761cf2322dd1a3434ad2f2b93b88efb467320e3c8ee2a42`), 구성 `index.html`(1,957,108B) + 아틀라스 7장(`m3_atlas_0..5`, `m3_atlas_shadow`) + `m60_kong_atlas.webp` + `hotel_lobby_bgm_loop.mp3`.
- **배포**: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierbz…6JQ` → `code: updated`(index + 9 files, 126 saved values kept). `mini-app pull` md5 `fa57e552cc0b64f916d1b8fdbe755271` = 로컬 `index.html`(1,957,108B) 바이트 동일.
- **상태 보존**: 배포 직전 `mini-app state get` → `backup/m602_state_predeploy_fulldump.json`(126키), 배포 후 `backup/m602_state_after_fulldump.json`(126키). 큰 값은 `saved_to` tool-results 본문에서 해석해 비교 → **126/126 키 내용 동일**(agg md5 `27148a881388e7b93a8c24c374b0bba9`, `backup/m602_state_compare.json` identical true).
- **GitHub `origin main`**: feat 커밋 `f59f512` (M6.0.2 소스+테스트+리포트+스크린샷+노트) + 본 docs 커밋. `backup/`·저장값·ZIP·개인정보 제외(staged grep 0건). `data/expert_90_rubric.md`·`data/gpt_hourly_reviews.md`(메인 에이전트 편집분)·이전 zip·`screenshots/_m54_*`·`screenshots/settalk_402_corridor.webp`는 커밋하지 않음.
- **Release `v6.0.2`**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.0.2 — `hotel-architect-m602-runnable.zip` (release id 500474718, asset id 956808174, digest sha256 `f46be2a0…8ee2a42`), 다운로드 **HTTP 200**·sha256 일치·ZIP 10파일·개인정보/저장값 grep 0건.

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m602_hotfix_qa.py` ALL PASS (자동저장 가드 이후에도 재결제·리뷰 복사 핫픽스 유지 확인).
