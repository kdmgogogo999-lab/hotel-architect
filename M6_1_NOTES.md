# M6.1 — 1~5층 다층 호텔 + Round 4 P1 마무리 (GPT #460/#477 · 뮤즈 #456/#476)

- **빌드**: `BUILD=M6.1.0` · 페이지 끝 `data-build-end="M6.1.0"` · `M61.build='M6.1.0'` · `copyVersion='M6.1.0'`
- **파트**: `m2_parts/m61_floors.js`(신규, 마지막 주입) · `m2_parts/m3_style_extra.css`(M6.1 블록) · `m2_parts/m49_extras.js`(컷3 건너뛰기 제거) · `m2_parts/m3_view.js`(활성 층만 렌더) · `build_m3.py`(m61extras 주입)
- **검증**: `tests/m61_multifloor_qa.py` ALL PASS · 회귀 `m602_hotfix_qa`·`m601_polish_qa`·`m60_couples_qa`·`m59_seasons_qa`·`verify_m1` 18/18·`m42_overlap_audit` 173상태 0건
- **스크린샷**: `screenshots/m61_floor_rail_and_unlock.png` · `m61_5f_active_guest.png` · `m61_lobby_and_elevator.png`
- **Release**: `v6.1.0` · `hotel-architect-m610-runnable.zip`

## A. Round 4 P1
1. **오프닝 3컷 시계·영업 정지** — `window.__HA_M58__.simPaused` 래핑: `#m49Opening` 이 열려 있는 동안 시뮬레이션 정지(게임시계·매출·손님 스폰 0). 시작 버튼을 누른 뒤에만 진행.
2. **오프닝 컴팩트 마무리** — 카드 상하 여백 추가 축소(gapRatio 0.486→0.462, 카드 443px) · 컷3 `#m49SkipBtn` 제거(`hidden`) · 하단 안내 글자 11.5→12.5px.
3. **384px HUD 잘림 0px** — `🏨1/4·👥1명·⏳1팀` 같은 최악값에서 `.toprow.m61-hud1c` 컴팩트 1행(패딩·폰트·아이콘 간격 축소, 같은 높이 유지) → pillRight 276 < 지도 버튼 307, pillsCut 0.
4. **3★ 교체 슬롯 연동 & Undo** — `H.zoneInspectorHtml` 래핑으로 퀸/트윈 교체 후 일반 가구 슬롯도 실제 침대(`🛏️ 퀸 우드침대 ★3`) 표시(`＋ 침대` 오표시 0) · 교체 즉시 스왑바 위 `↩ 되돌리기 · <원래 침대> 복원` 바(`#m61UndoBar`) → 원래 인스턴스(uid·itemId·paidCost·paidTxId·위치·상태)·코인·환급·capex·job 정확 복구 · `roomStatus`는 검사창/가이드(고장 침대 목표)/캔버스 배지(`z.m34Status`)가 m602 단일 함수 공통 사용.

## B. M6.1 다층 호텔
- **데이터**: `M61.floors[0..4]` = `{floorId, level, unlocked, tiles, zones, instances, camera}`. `G.tiles/zones/instances`는 활성 층 배열의 별칭(`M61.ctx`).
  - **무손실 마이그레이션**: `m61FromG()` — 기존 1층 저장값을 `floorId=0`으로 그대로 승격(타일·구역·가구 지문 100% 동일, 126키 보존). `snapshot()/restoreSnap()` 은 `snap.m61`(층별 타일·구역·가구 + 손님/직원/job의 층) 추가, 기존 베이스 스냅샷 형식 유지.
  - **해금 비용** 2F 3,000 / 3F 5,000 / 4F 8,000 / 5F 12,000원 (이전 층 해금 필수, 부족 시 안내 카드). **뷰 프리미엄** 1F 0% / 2F +3% / 3F +6% / 4F +9% / 5F +12% → `roomRate = round(base×(1+bonus))`, 150→168원.
  - **축하 카드**: `#456` 몽실 멘트(2~5층) · 5F는 `🏆 5층 달성! … 계속 플레이할 수 있어요!` 카드 · `seen5F` 기록.
- **우측 층 레일 `#m61FloorRail`**: 우측 48px 밴드(x=336..382) · 46×44px 버튼 `5F→4F→3F→2F→1F` · 잠긴 층 `🔒`+비용 툴팁 · 확인 카드(취소) · 다음 해금 `next` · 층 알림 점 1개 · 전환 시 `m61-floorfade` 0.25s.
  - **겹침·잘림 0**: `m61RailFit` 이 사이드 툴 아래·가이드 알약/컨텍스트바/스왑바 위·뷰포트 안으로 맞추고 공간이 부족하면 `c1→c2→c3(현재 층 1버튼 → 층 선택 목록)→숨김`으로 자동 축소. ResizeObserver/MutationObserver+150ms 주기 동기화.
- **층간 이동**: `(floor,x,y)` Dijkstra(`m61DijkstraMulti`) — 같은 층 내부는 계단/방 비용, 수직 엣지는 인접 층 양쪽의 계단(COM02)·엘리베이터(COM01) 접근 칸을 연결(계단 8 / 엘리베이터 4). 계단 3초/층, 엘리베이터 정원 4명 FIFO·문 1초·0.8초/층·`딩동♪`+`▲N F` 배지 2초(`#m61ElevBadge`).
- **전 층 사이클**: 1F 로비 체크인 → 엘리베이터/계단 → 5F 입실 → 결제(뷰 프리미엄) → 퇴실 → 청소 job(`floorId+zoneId`) → 청소 담당 이동 → 1F 복귀. `m602AutoCleanTick`·`DAY_CLOSE`·`freeRooms`·`guestCap`·HUD(`m60HudInfo`) 전 층 합산.
- **전 층 청소 job**: `clean<70` 빈 객실에 `floorId+zoneId` 기준 자동 job 생성(2F·4F 동시) → 청소 완료 ≥70.
- **뷰**: `m3_view.js` 는 활성 층만 그림(`isOnActive` 9개 루프).

## 검증 요약 (`tests/m61_multifloor_qa.py`)
- S2 legacy 스냅샷(`m61` 삭제) → `restoreSnap` → 5층 구조·`floorId=0`·타일/구역/가구 지문 동일·재로드 보존.
- S3 레일 클릭으로 2F→5F 실제 해금(오거부 카드·비용 3,000/5,000/8,000/12,000·축하 카드·5F 카드) → 계단 5+엘리베이터 3 시공(인부 5개 층 이동) → 5F 객실 → 손님 1F→엘리베이터→5F 입실(결제 168원=+12%)→퇴실→청소(floorId=4)→1F 복귀 → 재로드 후 전 층 해금·전송·객실 유효 유지.
- S4 clean 55 → floorId 1·3 job 생성 → ≥70 완료. S5 뷰 프리미엄 0/3/6/9/12% → [150,155,159,164,168].
- S6 384×824 레일 46×44·우측 48px·사이드툴/가이드 겹침 0·HUD `🏨1/4·👥1명·⏳1팀` 잘림 0.
- S7 오프닝 3컷 시계·매출·손님 0 · gapRatio 0.462 · 컷3 건너뛰기 제거 · 안내 12.5px.
- S8 교체 → 슬롯 `🛏️ 퀸 우드침대 ★3`·Undo 바 → 되돌리기: uid `bs1`·`bed_014`·`paidCost 1280`·`tx_set_1`·cash 20000·refunds 0·capex 0 복구 · 고장 상태 검사창/가이드/배지 일치.

## 배포 · 상태 보존 · GitHub/Release
- **배포**: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierbz…Lhjo` → `code: updated` (index + 9 files, **131 saved values kept**). `mini-app pull` md5 `d955df5745bb86bbe71967f99b7cdf12` = 로컬 `index.html`(2,057,618 B) 바이트 동일.
- **상태 보존**: 배포 직전 `mini-app state get` → `backup/m61_state_predeploy_fulldump.json`(+`m61_state_predeploy_values.json`, 131키) · 배포 후 `m61_state_after_values.json` → **131/131 키 내용 바이트 동일**(missing 0 · diff 0 · extra 0 · agg md5 `fe6278443c67d26456487ac4b2c83414` · `backup/m61_state_compare.json` identical true).
- **GitHub**: `kdmgogogo999-lab/hotel-architect` `origin main` — feat commit `bf18427` 푸시 완료(77 files, +3,872/−349) · 이 노트 커밋(이 메시지).
- **Release**: `v6.1.0` (https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.1.0) · asset `hotel-architect-m610-runnable.zip` 3,548,244 bytes = 3.38 MiB = 3.55 MB · sha256 `c4c728907498be98551bddeed3bf912fe8f6611b2cf259cc5d16f515bec1c634` · HTTP 200 · 다운로드 md5 `51d5630611e25f282ab29aa523b61a6c` = 로컬 zip 동일 · 개인정보(이메일·전화번호) 0건.
- **회귀 최종**: `m602_hotfix_qa` ALL PASS · `m601_polish_qa` ALL PASS · `m60_couples_qa` ALL PASS · `m59_seasons_qa` ALL PASS · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건.
- **테스트 수정 메모**: 회귀 테스트 빌드 허용 목록에 M6.1.0 추가 · `m602_hotfix_qa` 컷3 `건너뛰기` 제거 반영(컷1·2만 표시 검증) · `m42_overlap_audit` JSON 기록 시 이모지 서로게이트 안전 인코딩.

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m61_multifloor_qa.py` ALL PASS (다층 저장·해금 유지 확인).
