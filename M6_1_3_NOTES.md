# M6.1.3 — 잔여 P1 4건 마감 (전층 식자재 · id 복원 · 상한 정리 · 구 세이브 초기화) + 바 실제 결제 QA

- **빌드**: `BUILD=M6.1.3` (페이지 끝 `data-build-end="M6.1.3"`, `__HA_M613__.build='M6.1.3'`, 진단 `build=M6.1.3`)
- **미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 소스 `mini-apps/hotel-tycoon/index.html`
- **Release**: `v6.1.3` · `hotel-architect-m613-runnable.zip`

## 1. 원인과 수정 (P1 4건)

### A. [GPT #490 P1] `m51OnNewDay` 식자재 일일 자동 구매 전층 기준 + 날짜별 1회 차감
- 원인: `m51OnNewDay` 가 표시층(`G.zones` = activeFloor 의 zones)만 보고 식당 완공을 판정 → 5F 를 보는 중 날짜가 바뀌면 1F 식당이 있는데도 자동 구매·충원이 누락됐다.
- 수정 (`m51_extras.js`):
  - `m51AnyRestaurantBuilt()` — 호텔 전체 **`M61.floors[0..4]`** 의 zones 를 순회해 완공 식당(`type==='restaurant' && status==='valid'`) 존재 여부 판정(다층 미준비/단층은 `G.zones` 폴백).
  - 날짜별 1회 마커 **`G.m51.stockBuyDay[day]`** — 1F/5F 어느 층에서 날짜가 바뀌어도 자동 구매·재고 충원은 그 날짜에 **정확히 1회**(중복 차감 0). 구버전 `ha_m51_budget.lastDay` 마커와 호환(같은 날이면 마커만 기록·재차감 0). `stockBuyDay` 는 최근 30일만 보관.

### B. [뮤즈 #489 P1 ①] `snapshot/restore` 의 `guest`/`job` `m51` 매칭 `id` 기준 + 깊은 복사
- 원인: `m612_fixes.js` 가 `snap.guests[i]` / `snap.jobs[i]` 를 **배열 인덱스**로 짝지어 `m51` 을 복사·재할당하고, `job.m51` 은 **참조를 그대로 공유**했다(스냅샷/라이브 상호 변형에 취약).
- 수정 (`m612_fixes.js`):
  - snapshot: `guest.id` / `job.id` → `Map` 매칭(`sgById`·`sjById`)으로 전환, `guest.m51`·`job.m51` 모두 JSON 깊은 복사(참조 공유 0).
  - restore: `snap.jobs`/`snap.guests` 를 `job.id`/`guest.id` Map(`sjR`·`sgR`)으로 매칭해 `job.m51`·`guest.m51` 을 깊은 복사로 재할당(스냅샷에 없는 손님의 잔존 m51 제거).

### C. [뮤즈 #489 P1 ②] `paidOrderIds`/`deductedOrderIds` 상한 정리
- 장기 세이브 비대화 방지: **최대 400건**(`M51_ORDER_MARK_CAP = 400`), 오래된 것부터(day → at → 삽입순 FIFO) 정리.
- **진행 중 주문의 `orderId`(손님 `g.m51.orderId`)는 최고령이어도 항상 보존**. 마킹 시점(`m51MarkPaid`/`m51MarkDeducted`)과 로드 직후(`m613_fixes.js` restore 래퍼)에 자동 정리.

### D. [뮤즈 #489 P1 ③] `snap.m51` 없는 구 세이브 로드 시 이전 세션 `G.m51` 초기화
- `m613_fixes.js` outermost `restoreSnap` 래퍼: `snap.m51` 이 없는 구 세이브를 불러오면 이전 호텔의 `G.m51`(`paidOrderIds`·`deductedOrderIds`·`rewardedZones`·`stockBuyDay`)을 **깨끗한 빈 저장소로 교체**(잔존 0건). `snap.m51` 이 있으면 정규화 후 상한(400건) 정리.
- **의도된 동작 메모**: 구 세이브(또는 새 호텔) 로드 직후 이미 완공된 시설은 `m37FacilityTick` 의 기준선(`m37FacGRef !== G`) 경로로 `G.m51.rewardedZones['fac:key'] = { baseline: true }` 만 기록되고 **보상(칭찬 리뷰·명성)은 지급되지 않는다** — 업그레이드/재로드 직후 재보상 0 을 위한 의도된 동작이다.

## 2. 검증 (384×824 · WebGL 차단)

- **신규 `tests/m613_p1_sweep_qa.py` ALL PASS** (`data/m613_report.json`)
  - S2 [A]: 1F 식당만 있는 상태에서 **5F 체재 중 날짜 전환 → 자동 구매 1회**(차감 40·재고 +12·`stockBuyDay[day]`), 같은 날 1F/5F `onNewDay` 재호출 2회 모두 null·중복 차감 0, 다음 날 1F 전환 1회, 반대(5F 식당만 + 1F 체재)도 1회.
  - S3 [B]: 미지 kindId 손님을 맨 앞에 끼우고 `snap.guests`·`snap.jobs` 순서를 뒤집은 스냅샷 복원 → `g_a`(cook·d05·테이블1)·`g_b`(eat·paid·d12·테이블2)·`g_c`(order·d01·테이블3) 각자 m51 정확 보존, `job.m51`(cook/pickup 객체/take) id 기준 보존, 스냅샷↔라이브 참조 공유 0(전·후 양방향 변형 격리).
  - S4 [C]: `paidOrderIds`/`deductedOrderIds` 501건(500 + 진행 중 `active#1`) 주입 → `capMarks` 400건 · 진행 중 ID(최고령이어도) 보존 · 최신 유지 · 최고령 제거. 500건 스냅샷 `restoreSnap` 경로도 로드 직후 400건 이하·진행 중 주문 보존·`markPrunes≥1`.
  - S5 [D]: 이전 세션 `G.m51` 4맵 오염 후 `snap.m51` 없는 구 세이브 로드 → 잔존 **0건**(`legacyResets=1`), 로드 후 기완공 시설 `facilityTick` → 신규 리뷰 0·명성 불변·`baseline:true` 기준선만, 반복 틱 변화 0. 정상 세이브(`snap.m51`)는 마커 보존·`legacyResets=0`.
  - S6 [E]: **5F 객실 → 1F 바** 실제 유료 결제 `barServed +1`·매출 1회·서버 팁 정확히 1회(퇴실까지 추가 결제 0·식자재 재고 불변) · **같은 층(1F) 바** 동일 · **cook 단계 저장 → 완전 재로드** → 같은 `orderId`·`cookJobId`·`job.m51='cook'` 보존, 이어서 조리→서빙→**결제 1회·재고 차감 총 1회**(중복 0)·정상 퇴실.
- **회귀 ALL PASS** (M6.1.3 빌드 기준 재실행):
  - `m612_integrity_qa` · `m611_crossfloor_qa` · `m61_multifloor_qa` · `m602_hotfix_qa` · `m601_polish_qa` · `m60_couples_qa` · `m59_seasons_qa` · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건.
- **스크린샷**: `screenshots/m613_stock_5f_and_bar_paid.png` (5F 날짜 전환 식자재 충원 + 1F 바 실제 결제).

## 3. 파일
- 신규: `m2_parts/m613_fixes.js` · `tests/m613_p1_sweep_qa.py` · `M6_1_3_NOTES.md` · 스크린샷 1장
- 수정: `m2_parts/m51_extras.js` · `m2_parts/m612_fixes.js` · (버전 표기) 각 파트/테스트 · `build_m3.py` · `README.md` · `ROADMAP.md`

## 4. 배포 · 보존 · 릴리스
- **배포**: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBbXkrtbcRERRupeWhO7mnQ4` → `code: updated` (index + 9 files, 131 saved values kept). `mini-app pull` md5 `92a63325e9a34eeec105325a7f5842e8` = 로컬 `index.html`(2,141,311 B) 바이트 동일.
- **상태 보존**: 배포 직전 `mini-app state get` → `backup/m613_state_predeploy_fulldump.json`(+`m613_state_predeploy_values.json`, 131키) · 배포 후 `m613_state_after_fulldump.json`(+`m613_state_after_values.json`) → **131/131 키 내용 바이트 동일**(missing 0 · extra 0 · diff 0 · agg md5 `e143eb12c3487fdffddcce5e0fa50e04` 양쪽 동일 · `backup/m613_state_compare.json` identical true; 큰 값은 tool-results 스필 JSON 본문까지 비교).
- **GitHub**: `kdmgogogo999-lab/hotel-architect` `main` — 커밋 `17ee5d2` (feat: M6.1.3 …) · `dba5aa6..17ee5d2` 푸시 완료(작성자 `kdmgogogo999-lab <373689811+kdmgogogo999-lab@users.noreply.github.com>`).
- **Release**: `v6.1.3` (https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.1.3, id 500861128) · asset `hotel-architect-m613-runnable.zip` 3,566,381 bytes = 3.40 MiB = 3.57 MB · sha256 `ca32a508efe48cee80fd4a57dbd45ab14af9e207befa509471b059f8d3531aaa` · HTTP 200 · 다운로드 md5 `dded22dc6548346956067f37ca8f4b03` = 로컬 zip 동일 · zip 안 `index.html` md5 `92a63325e9a34eeec105325a7f5842e8` = 배포 페이지 동일 · 10개 파일(HTML + 아틀라스 7 + 콩이 아틀라스 + BGM) testzip OK · 개인정보(이메일·전화번호) 0건.

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m613_p1_sweep_qa.py` ALL PASS.
