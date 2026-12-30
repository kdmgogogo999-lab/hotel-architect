# M6.0.1 작업 노트 — 90점 기초 공사 (스토리 · 원자저장 · 패널접기 · 중복말풍선)

- 빌드: `BUILD=M6.0.1` (`data-build-end="M6.0.1"`, 진단 `build: 'M6.0.1'`, 부품 모듈 build/copyVersion 모두 `M6.0.1`)
- 신규 모듈: `m2_parts/m601_polish.js` (공유 스코프 top-level, 빌드에서 `m60_couples.js` 뒤에 주입) + `m2_parts/m3_style_extra.css` 끝에 M6.0.1 블록 추가
- 최소 패치: `m51_extras.js`(중복 말풍선 병합 `m51QuotePush`/`isQuoteActive`/`quoteMerge`), `m3_view.js`(말풍선 dedupe·고장 침대 라벨 훅), `m59_seasons.js`(DAY_CLOSE 원자 커밋 훅·저널 위임·배너 큐 게이트), `m49_extras.js`(오프닝 3컷 훅 `openingLines`/`onOpeningCut`/`onOpeningFinish`), `m3_ui_extra.js`(진단 build)
- 팀 지적 원문: `data/expert_90_rubric.md` — 뮤즈 `#463`·`#467`, GPT `#464`·`#465`·`#468` (Round-2 P0 2건 + P1 2건 포함)
- 검증: `tests/m601_polish_qa.py` (`data/m601_report.json`) + `m60_couples_qa.py`(A4 zoneId lock 시나리오 추가) + 회귀 `m59_seasons_qa` · `m58_qa` · `m571_qa` · `m57_team_fixes_qa` · `m56_single_confirm_qa` · `m55_corridor_connect_qa` · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건

## 1) [A P0] 말풍선 · UI · HUD 핫픽스 (뮤즈 #467 + GPT #465)
- **전 화자 중복 말풍선 병합(A1)**: `m51_extras.js` 에 `m51QuotePush/canvas` 경로 통합 — 같은 화자(직원 `staffId` / 손님 `guestId` / 이름) + 같은 문장이 이미 노출 중이면 새 말풍선을 만들지 않고 기존 말풍선의 `until` 타이머만 갱신(`quoteMerge.merged`). `m51Say`(요리사·콩이)도 쿨다운으로 버리기 전에 같은 화자+문장 활성 말풍선을 찾아 병합하고, `m3_view.js` 말풍선(스피치) 루프는 같은 화자 id+문장 중복과 **이미 대사 말풍선(m51Quotes)으로 노출 중인 같은 화자·문장**을 건너뛴다. 팁 플로트(`+3원`)와 겹침 0(플로트가 말풍선·라벨을 피해 위로 쌓이고, 대사 말풍선은 `__HA_M52_FLOATS__` 회피 유지 — QA에서 `overlap 0`).
- **HUD `👥` 간격 · 3명 잘림(A2/P1)**: `guestPill`의 textContent 형식(`🏨X/Y·👥Z명·⏳W팀`)은 그대로 두고, 아이콘/구분점만 `<span class="m601-hico">`·`<span class="m601-hdot">` 로 감싸 `margin-right:2px` 간격 부여(아이콘-숫자 실측 간격 2px). 384px 예산 확보를 위해 `.toprow .stats` gap 2px·pill 좌우 패딩 5px(`pill.guest` 4px·letter-spacing -0.3px)로 조정 — `🏨2/2·👥3명` 상태에서 상단바/통계/알약 overflow 0, 3명 잘림 0.
- **목표 알약 글자 겹침 제거(A2)**: `m35NextGoal` 래핑으로 `.gp-label`("🎯 다음 목표")과 중복되는 선행 `🎯` 를 제거하고, `.gp-label` 좌우 여백·대비(#7a4a10 on #fffdf6, 7.9:1) 보정. 라벨/본문/버튼 rect 겹침 0·잘림 0.
- **모달/계절 배너 단일 큐(A3)**: `m59ShowBanner` 진입부에 `__HA_M601__.holdBanner` 게이트 — 모달(`#modalBg.show`·m34 시트/인트로/월간/진단)·축하 토스트(`🎉|달성|완성|축하`)·컷신 카드·1층 완성 연출 중이면 배너를 보류(`bannerQueue`)하고, 닫히면 `flushBanner()`(160ms 폴링 + updateHud)로 표시. 모달/토스트와 동시 겹침 0.
- **하단 패널 접기/펼치기(A4)**: `.dock` 첫 줄에 `#m601RoadmapPill`(장기 목표) + `#m601DockToggle`(`▼ 접기`/`▲ 열기`) 헤더 추가. 접으면 나머지 도크 자식 숨김(높이 27px) — 384×824 접힘 빈 공간 **86.9%**, 384×369 **76.7%**(≥75%), easy 모드 펼침도 **75.4%**. 첫 5분(고시원 튜토리얼 진행 중)에는 `body.m601-first5` 로 `#goalChip` 을 숨겨 관리인 말풍선 1개 목표만 노출(완료 즉시 다음 1개).
- **우측 툴 컴팩트 + 더보기(⋯)**: `.side-tools.m601-tidy` 34×36·gap 3(기존 38×42·gap 5) + `#m601MoreBtn`(`⋯ 더보기`) 토글 — 자주 쓰는 4개(확대·축소·호텔·점검)+더보기만 남기고 확장 4개(템플릿·타이틀·확장·라벨)를 접는다(8→5). 좁은 화면 자동 컴팩트/타이트에서는 확장 4개가 자동으로 접힘.
- **대비 ≥4.5:1**: `.tool-cost` #7a4e00(6.05), `.tool-name` 11.5, `.mode-btn` 7.9, `.guide-pill .gp-label` 7.9, `#guideText` 11+, `.gp-x`, `.m49-skip` 10.6, `.m49-line` 11.3, `.m49-tap-hint` 8.0, `.m53-cut-skip`, `.m601-dock-toggle` 11.2, `#m601RoadmapPill` 8.1 — QA 자동 측정 전부 ≥4.5.

## 2) [B P0] 저장 원자성 · 정산 정밀도 · 고장 침대 (GPT #464·#465)
- **DAY_CLOSE 단일 durable revision 원자 커밋(B1)**: `m59CloseStore/Save` 가 `__HA_M601__.closeJournal()/setCloseJournal()` 로 위임해 별도 `localStorage` 키(`ha_m59_close`) 분할 쓰기를 제거(초기 상태에서 legacyKey null). `m59CloseDay` 는 `__HA_M601__.commitDayClose(txn, day, rep, store)` 로 저널(`txn=hotelUUID:gameDay:DAY_CLOSE`) + 잔액 + `day` + 리포트를 **같은 snapshot revision 객체(`state.m601.closeJournal`)** 안에 넣어 `saveState(true)` 1회로 커밋한다(A/B 슬롯 revision +1). 실패 주입(`Storage.prototype.setItem` 이 `ha_v4_slot_*` 에 throw) 시 active revision 포인터·이전 버퍼·`day`·잔액 모두 무손상(재시작 후 day2·5000원 유지, 새 txn 미기록). 같은 txn 재정산은 dup 가드로 중복 차감 0.
- **0.01 고정 소수(cent)(B2)**: `m601Cent = Math.round(x*100)/100` 로 `saveState`·`snapshot.cash`·DAY_CLOSE `rep.cash`·`G.cash` 를 통일 — `2399.54057 → 2399.54`(재접속 후에도 동일, `2342.54` 정산 리포트 일치).
- **고장 침대 정확한 원인 · 원터치(B3)**: 객실 침대가 전부 고장나 `missing_furniture` 가 되면 라벨/사유가 `'침대 고장 · 수리공 180원 부르기'` 로 교체(`m601ReasonLabel`, `m3_view` 훅·`m35NextGoal` 래핑 `key:'brokenbed:z_id'`·`btn:'수리공 부르기'`). 객실 인스펙터에 `🔧 침대 고장 · 수리공 180원 부르기` 원터치 버튼(`data-m601repair`) + 객실 상태 카드(`🟢 영업중/🔴 영업중지 · 👥 정원 N명·투숙 N명 · 🔧 고장 N · 🧹 청소 N%`) 분리 표기. 버튼 1탭 → 수리공 고용(첫 180원) + 수리 작업 큐 → 수리 완료 후 침대 ready·객실 valid 복귀.
- **튜토리얼 회귀 금지(B3)**: `m46StepInfo` 래핑 — `G.tutDone=true` 면 항상 null(고장/철거로 되살아남 0), 고시원 튜토리얼은 `G.m601.tutHwm` 최고 도달 단계를 기억해 고장·철거가 생겨도 이전 단계로 되돌아가지 않는다(3/5 유지, 4/5 유지).
- **바(8,000원) 전담 서버 추천(B4)**: 바+식당이 유효한데 서버가 1명 이하(겸임)면 `🍹 바 전담 서버 추천` 1탭 배지(알림 스트립 `🍹 바 서버 추천` + 바/식당 인스펙터 버튼). 1탭으로 서버 채용 → 서버 2명 → 배지 사라짐.

## 3) [C P0] 게임스토리 뼈대 (뮤즈 #463 + GPT #465)
- **오프닝 3컷 고정(C1)**: 신규 호텔 첫 진입(`mode:'new'`)에 한해 `m49OpeningLines` 훅이 3컷 대사를 공급 — ① 몽실 `"이 호텔, 다시 열어보자!"` ② 첫 손님 「하늘」 — `"먼 길을 달려와 문 앞에서 숨을 고르고 있어요."` ③ `"첫 팁 +3원 — 작은 팁 하나가 호텔의 첫 마음이 돼요!"`. 컷마다 초상/이름표/리본(`1/3`·`2/3`·`3/3`) 갱신, 시작 시 `G.m601.opening3Done/openingRewardDone/firstGuest` 저장. 다시보기(replay)는 기존 대본 유지. 스크린샷 `screenshots/m601_opening_story.png`(3컷 montage).
- **계절별 사건 퀘스트 4종(C2)**: 봄 `🌸 벚꽃 축제 손님`, 여름 `☀️ 피서객 바캉스`, 가을 `🍁 단풍 여행객`, 겨울 `❄️ 첫눈 커플` — 계절마다 1개(`seasonCycle:key`) · 특수 손님(미소/태양/가을/눈송) + 전용 말풍선 + 완료 말풍선 · 체크인 완료 시 **+150원 · 평판(별점) +0.1**(rep 5필드 +2.5) 1회만 지급 · 알림 스트립 칩 `🌸 벚꽃 축제 손님 +150원`. 타이틀/컷신 등 시뮬 정지 중에는 스폰하지 않음(`sawTick`).
- **손님 이름 + 한 줄 사연 + 재방문(C3)**: 스폰 시 24개 이름·12개 사연 중 해시 배정, **동일 사연 연속 반복 금지**(`lastStory` 회피) · 같은 이름 두 번째 방문은 `revisit:true` + 전용 대사 `"지난번 그 방, 또 주세요!"` · 손님 인스펙터 카드(`.m601-guestcard`)에 이름/사연/재방문 표시.
- **장기 목표 로드맵 알약(C4)**: 도크 헤더 `⭐3.0→4.5 · 🏨 1F→5F 예정`(현재 별점 → 다음 목표 4.5/5.0, 층수 1F→5F 예정) 상시 표시, 탭하면 `🗺️ 목표` 로 접힘/펼침, 하단 패널을 접어도 보인다.

## 4) [D] #468 GPT Round-2 반영
- **P0#1 zoneId 단위 점유 잠금**: `m60FindCandidates`·`freeRooms` 래핑 + `m601TryBook` 재검증 — 같은 객실(zone)의 **다른 침대까지 포함**해 예약/투숙 중이면 후보·단일 입실 차단. HUD 객실 수는 침대 uid 가 아니라 구분 `zoneId` 기준(`🏨1/1·👥2명`). `m60_couples_qa.py` A4 로 커플 먼저(다른 침대 싱글 침범 0)/단일 먼저(빈 퀸 침대에도 커플 거부)/2구역 3팀 경합(2승 1패·중복 zone 0) 검증.
- **P0#2 예약/파티 영구 저장 · 원자 롤백**: snapshot `state.m601.m60`(parties/bookings/poseState/stats/seq) + guest `m60/m601/m601Quest` 저장, `restoreSnap` 후 `m601RecoverOrphans` 로 양방향 참조 복원·레거시 고아 `reserved`/`in_use`/손상 예약 정리(정상 1인 예약 보존). STAY 저장→재접속 STAY 유지·결제 1회(`payCount=1`, `daily.rev.room` 불변), checkout/cleaning 저장→재접속 CLEANING 유지→READY 복구. `m601TryBook` catch 는 기존 침대뿐 아니라 현금·일일매출·통계·목표·m46·파티·양 멤버 상태/좌표/타이머/결제액/경로까지 전체 스냅샷 롤백(주입 실패 후 재시도 정확히 1회 결제).
- **P1 HUD 3명 잘림 0**: `🏨2/2·👥3명` 에서 pill 안 텍스트 wrap 이 pill 경계 안에 들어오고 cut 0.
- **P1 퀸 두 명 Zz/머리 위 배지 겹침 0**: `m60BedOverlay` 재정의 — 💤 레인을 멤버별 좌/우(−48/+52px)로 이격, `__HA_M52__.anchor` 래핑으로 두 번째 멤버 게이지를 +8px/−21px 이동(겹침 0, dy 16.4). 하트는 이모지 폰트 의존 없이 벡터 하트+`+1`로 그려 모든 기기에서 보이게(스크린샷 `screenshots/m601_queen_heart_and_ui.png` — 마주보기 포즈·벡터 하트·접힌 하단 패널·로드맵).
- **P1 3★ 침대 싱글/퀸/트윈 직접 교체 UI**: 3★ 객실 인스펙터에 3버튼(싱글 `bed_014` / 퀸 `bed_013` / 트윈 `bed_016`) — **차액을 미리 표시**(`차액 +381원` 등 = 새 가격 − 기존 환급), 빈 객실(손님/예약 없음)·같은 등급 해금·코인 충분·배치 가능 자리·접근 경로 BFS·교체 후 객실 `validateZone` 통과까지 사전 검증 후 1탭 원자 교체(실패 시 롤백), 차액 정산(`refunds/capex`).

## 5) 검증 증거
- `tests/m601_polish_qa.py` → [ALL PASS], `data/m601_report.json`: A1/A2/A3/A4, B1(원자 커밋·실패 주입·재접속·중복 txn)/B2(cent), B3(고장 침대·원터치 수리·튜토리얼 회귀 금지·객실 상태 카드), B4(바 전담 서버), C1(오프닝 3컷)/C2(4계절 퀘스트 보상 1회)/C3(이름·사연·재방문)/C4(로드맵), P0#1, P0#2, P1, 대비 ≥4.5, 스크린샷 3장 생성.
- 회귀: `m60_couples_qa`(A4 포함) · `m59_seasons_qa` · `m58_qa` · `m571_qa` · `m57_team_fixes_qa` · `m56_single_confirm_qa` · `m55_corridor_connect_qa` ALL PASS · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건.
- 스크린샷:
  - `screenshots/m601_kongi_3d_turnaround.png` — 콩이 3D 4방향(정면·3/4·측면·후면) + 서빙(돔 열림) montage (얼굴·민트 앞치마·긴 귀 한쪽 접힘·은색 트레이&돔 식별).
  - `screenshots/m601_queen_heart_and_ui.png` — 퀸 마주보기 포즈 하트 순간 + 접힌 하단 패널(빈 공간 86.9%) + 로드맵 알약 + 컴팩트 우측 툴.
  - `screenshots/m601_opening_story.png` — 신규 호텔 오프닝 3컷 montage.

## 6) 산출물 · 배포
- 소스: `m2_parts/m601_polish.js`(신규) · `m3_style_extra.css`(M6.0.1 블록) · `m51_extras.js` · `m3_view.js` · `m59_seasons.js` · `m49_extras.js` · `m3_ui_extra.js` · 부품 build 문자열 · `build_m3.py`(M6.0.1 라벨 + m601 주입) · `tests/m601_polish_qa.py`(신규) · `tests/m60_couples_qa.py`(A4) · 회귀 테스트 build 허용 갱신 · `m42_overlap_audit.py`(playwright 경로 보강)
- Release ZIP: `hotel-architect-m601-runnable.zip` — **3,508,776 bytes = 3.35 MiB = 3.51 MB** (sha256 `dbbc474458192bde6e3e1d0e10c0ea755dc1032859b870a377abafc6855e9d01`), 구성 `index.html`(1,911,707B) + 아틀라스 7장(`m3_atlas_0..5`, `m3_atlas_shadow`) + **`m60_kong_atlas.webp`**(별도 파일 1장, `M3_META.atlases[7]` 로 인라인 메타에 병합) + `hotel_lobby_bgm_loop.mp3`. (이전 v6.0.0: 3,480,104B = 3.32 MiB = 3.48 MB)
- 배포/푸시/Release 결과는 아래에 기록.
- **배포**: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierbz…6Y_CoQ` → `code: updated`(index + 9 files, 126 saved values kept). `mini-app pull` md5 `d202c878e33510574decb56040fc1c63` = 로컬 `index.html`(1,911,707B) 바이트 동일.
- **상태 보존**: 배포 직전 `mini-app state get` → `backup/m601_state_predeploy_fulldump.json`(126키), 배포 후 `backup/m601_state_after_fulldump.json`(126키). 큰 값 13개(맵 1 + 슬롯 12)는 `saved_to` tool-results 텍스트로 생략돼 있어 본문까지 해석해 비교 → **126/126 키 내용 동일**(resolved md5 `81926f266da4e3bad365fc079341db80`, `backup/m601_state_compare.json` identical true).
- **GitHub `origin main`**: `a68d51b` feat M6.0.1(68파일 +10625/−6507) + docs 커밋. `backup/`·저장값·zip·개인정보 제외(staged grep 0건).
- **Release `v6.0.1`**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.0.1 — `hotel-architect-m601-runnable.zip` (3,508,776 bytes = 3.35 MiB = 3.51 MB · sha256 `dbbc474458192bde6e3e1d0e10c0ea755dc1032859b870a377abafc6855e9d01` · release id 500419930, asset id 956544086), 다운로드 **HTTP 200**·sha256 일치·개인정보/저장값 grep 0건(코드 내 키 접두사 `ha_v4_slot_` 만 존재).

## 참고 (작업 범위 밖, 손대지 않음)
- 커밋하지 않은 항목: 이전 실행 zip 3개(`m590`·`m600`·`m601`), `screenshots/_m54_*.png`·`screenshots/settalk_402_corridor.webp`, 수정된 `data/expert_90_rubric.md`·`data/gpt_hourly_reviews.md`(메인 에이전트 편집분).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m601_polish_qa.py` ALL PASS (핀 고정·자동저장 보호 이후에도 아트/모션 폴리시 유지 확인).
