# M6.1.1 — 층간 식당 유령 서비스 P0 + GPT #484 P1 5건 + 뮤즈 #483 P1 3건

- **빌드**: `BUILD=M6.1.1` (페이지 끝 `data-build-end="M6.1.1"`, `__HA_M611__.build='M6.1.1'`, 진단 `build=M6.1.1`)
- **미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 소스 `mini-apps/hotel-tycoon/index.html` (2,096,938 B)
- **Release**: `v6.1.1` · `hotel-architect-m611-runnable.zip`

## 1. 원인과 수정

### A. [P0 · GPT #484] 층간 식당·바 좌표 혼선(유령 서비스)
- 원인: `m51Begin` 이 착석 경로를 활성 층 ctx 기반 `walkableNear/canWalk/bfsPath` 로 다시 계산 → 2F~5F 객실 손님이 1F 식당을 `using`/결제하면서도 실제로는 위층 좌표(눈밭)에 있음. 게다가 m51 식사 중 `g.state='using'` 을 base `using` 분기가 먼저 이중 종료(결제/퇴실)시켜 2차 주문 상태가 어긋남.
- 수정 (`m2_parts/m611_fixes.js` 신규 · `m51_extras.js` · `m61_floors.js`):
  - `__HA_M61__.seatPath(fromF, gx, gy, inst, seatIdx, actor)` — 다층 좌표 `(floor,x,y)` BFS(계단/엘리베이터 링크)로 착석 경로를 만들고, `walkableNear/canWalk/bfsPath` 를 손님 `floor` 기준으로 동작하게 오버라이드.
  - `m51TargetOk(g, tbl, zoneId)`: 테이블 존재 · 식당 구역 · **손님 floor === 테이블 floor** · `g.serviceUid === tbl.uid` · `g.serviceZoneId === zoneId` 전부 일치해야 통과.
  - `m51Begin/m51Tick`: 도착·ORDER·COOK·READY·DELIVER·EAT 전 단계에서 위 조건 재검증, 불일치 시 같은 층 경로 재계산 또는 취소(말풍선·주문·결제 없음). `m51ServeNow` 입구에서 즉시 차단(`ghostServeBlocked`).
  - `chooseService`: 같은 층(`a.floorId === gf`) 식당·바 우선.
  - `m611ValidateServiceStates()`: m51 외 `toService/waitServe/using` 손님의 floor↔inst.floor 불일치 시 재경로/안전 종료(결제 없음).
  - `m611CleanupGhostsOnLoad()`: 세이브에 남은 다른 층 체류 서비스 상태를 로드 시 정리.
  - `m51` updateGuests 래퍼: m51 식사 중 손님은 base `using` 분기가 이중 종료하지 않도록 그 틱만 `state='m51'` 로.
  - `m51ChefTick/m51PickCookStation/m51ReachAt`: 조리사·픽업 경로도 층별로 분리.

### B. [P1 · GPT #484 ①~⑤]
1. **미완공 엘리베이터 고객 탑승 차단**: `transits[].ready = inst.state==='ready'`, `m61CanUseTransit(tr, actor)` — 손님·일반 경로는 완공 전 사용 불가, 시공 인력(`isStaff`/role)만 임시 허용. `m61FloorHasTransit`·Dijkstra·`m61ElevBoard` 모두 `ready` 검사. `jobApproach` 는 staff actor 로 경로.
2. **`elevTrips` 계수 정상화**: 엘리베이터 이동→문 열림 도착 시 `E.trips++`, `M61.stats.elevTrips++`, `lastElevTrip` 1회만 기록(중복 0).
3. **도크/검사창 열림 시 층 레일**: `m61RailFit` 은 44px 미만으로 버튼을 축소하지 않음. 공간이 모자라면 현재 층 1버튼(`c3`, 46×44, 탭 시 층 선택 목록)만, 우측 끝 여백 `right:6px`(x 332..378, 여백 6px).
4. **층별 안내/로드맵 문구**: 5F 해금 완료 시 `🏆 5F 완공! · 자유 확장 중`(로드맵 pill 텍스트·툴팁). 빈 2F~5F 캔버스 안내는 `🛏️ N층 객실/복도를 지어 보세요`(1F 빈 부지만 `여기에 로비 자리를 그려요`).
5. **`dirty` 청소 중 `missing_furniture` 잔재 제거**: `m602` soft-cleaning 플래그 토글 버그 제거(연속 refreshZones 마다 invalid 깜빡임), `m602ZoneBeds/ZoneCleanJobs/SyncRoomStatuses` 전 층(`floorId+zoneId`) 대응, `m611SyncRoomStatusAll` 이 청소 job 있는 방의 `missing_furniture` 제거, 캔버스 경고는 `CLEANING` 제외 → 1F·2F 모두 공통 `m602RoomStatus` = `🧹 청소 중`.

### C. [P1 · 뮤즈 #483 ①~③]
1. **엘리베이터 배지 z-index/가림**: `#inspectPanel` 열림 시 배지에 `m611-corner`(왼쪽 8px, `z-index:17`) → 검사창 제목/패널 겹침 0px.
2. **목표/계절 배너 왼쪽 알약 가림 제거**: `#m59SeasonBanner` top = max(30, alertStrip.bottom+6), 토스트와 겹치면 토스트 아래로 이동 → 알약·토스트 겹침 0px.
3. **용어/가독성**: `도전 비용` → **`2층 여는 비용`**(잠금 카드 `N층 여는 비용`, 축하 카드 `N층 연 비용`), `.m61-fm-cost` 12.5px/900 대비 강화.

## 2. 검증 (384×824 · WebGL 차단)

- **신규 `tests/m611_crossfloor_qa.py` ALL PASS** (`data/m611_report.json`)
  - S2: 2F/4F 객실 손님이 계단·엘리베이터로 1F 식당 왕복 — 서빙 12회(2F 3 · 4F 9) · 유령 서비스 0 · 눈밭 결제 0 · 다른 층 주문 말풍선 0 · 계단 84·엘리베이터 90회 · 차단 카운터 0.
  - S3: 미완공 엘리베이터 고객 탑승 0(시공 인력만 임시 경로) → 완공 후 정상 탑승 · `elevTrips==trips` 도착 1회당 정확히 +1 · 4인 정원 만원 FIFO(1~4 탑승, 5번째 다음 운행) · 엘리베이터 고장 시 계단 전용 경로로 2F 도착(엘리베이터 0회).
  - S4: 도크 열림/접힘·검사창 열림 모두 레일 버튼 44×44 이상 · 우측 여백 6px · 배지↔검사창 겹침 0 · 계절 배너↔알약·토스트 겹침 0 · `5F 완공` 문구 · 빈 2F/3F `로비` 0건 · `2층 여는 비용` 12.5px.
  - S5: dirty+청소 job 상태 1F·2F 모두 `missing_furniture` 0 · `CLEANING` · 검사창 `청소 중`.
- **회귀 ALL PASS**: `m61_multifloor_qa` · `m602_hotfix_qa` · `m601_polish_qa` · `m60_couples_qa` · `m59_seasons_qa` · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건.
  - `m61_multifloor_qa.py` 는 컴팩트 레일(c3) 대응 헬퍼(`click_rail_floor`) · 우측 6px 여백 · `2층 여는 비용` 문구로 갱신.
- **스크린샷**: `screenshots/m611_crossfloor_dining_ok.png` · `screenshots/m611_rail_and_badge_clean.png`.

## 3. 파일
- 신규: `m2_parts/m611_fixes.js` · `tests/m611_crossfloor_qa.py` · `M6_1_1_NOTES.md` · 스크린샷 2장
- 수정: `m2_parts/m61_floors.js` · `m51_extras.js` · `m602_hotfix.js` · `m3_view.js` · `m3_style_extra.css` · `m3_ui_extra.js` · (버전 표기) 각 파트/테스트 · `build_m3.py` · `README.md` · `ROADMAP.md`

## 4. 배포 · 보존 · 릴리스
- **배포**: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierbz…Or_0` → `code: updated` (index + 9 files, 131 saved values kept). `mini-app pull` md5 `2dc310e3446e00fdef4ceaefc3f7e9b7` = 로컬 `index.html`(2,096,938 B) 바이트 동일.
- **상태 보존**: 배포 직전 `mini-app state get` → `backup/m611_state_predeploy_fulldump.json`(+`m611_state_predeploy_values.json`, 131키) · 배포 후 `m611_state_after_values.json` → **131/131 키 내용 바이트 동일**(missing 0 · diff 0 · extra 0 · agg md5 `bfd48b8b776b25732bc655371f53330e` · `backup/m611_state_compare.json` identical true).
- **GitHub**: `kdmgogogo999-lab/hotel-architect` `main` — 커밋 `5003e4d` (feat: M6.1.1 …) · `a318524..5003e4d` 푸시 완료(작성자 `kdmgogogo999-lab <373689811+kdmgogogo999-lab@users.noreply.github.com>`).
- **Release**: `v6.1.1` (https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.1.1) · asset `hotel-architect-m611-runnable.zip` 3,558,557 bytes = 3.39 MiB = 3.56 MB · sha256 `00e07091ab9028e0df870d87e4f7622d08028d1cd3011bd58b354ee2ae0f4ba8` · HTTP 200 · 다운로드 md5 `d5980b91b2c99c006cf17c6af907b5ca` = 로컬 zip 동일 · zip 안 `index.html` md5 `2dc310e3446e00fdef4ceaefc3f7e9b7` = 배포 페이지 동일 · 개인정보(이메일·전화번호) 0건 · 10개 파일(HTML+아틀라스 7+BGM) 무결성 OK.
  - 참고: `gh release create` 가 기존 릴리스 확인 단계에서 HTTP 403 을 내어, 같은 gh 인증으로 `gh api -X POST repos/…/releases` 로 릴리스 생성 후 `gh release upload` 로 asset 업로드함.

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m611_crossfloor_qa.py` ALL PASS (핀 고정 이후에도 층간 동선 유지 확인).
