# M6.0 작업 노트 — 3D 모델링 콩이 교체 · 퀸/트윈 2인 숙박(연인·친구)

- 빌드: `BUILD=M6.0` (`data-build-end="M6.0"`, 진단 `build: 'M6.0'`, 아틀라스 8장)
- 신규 모듈: `m2_parts/m60_couples.js` (공유 스코프 top-level, 빌드에서 `m59_seasons.js` 뒤에 주입 · `__M60_KONG_META__` 자리표시자를 빌드가 `const M60_KONG_META = …`로 치환)
- 콩이 3D 파이프라인: `m60_kongyi_3d.js`(H3CB 파츠) · `m60_kongyi_runner.js`(16프레임 베이크 하니스) · `bake_m60_kongyi.py` → `m60_kong_atlas.webp`(1024×213 · 16프레임) + `m60_kong_meta.json`(anchors/metrics)
- 팀 설계 원문: `data/m60_team_specs.md` — GPT `#453` 정원·원자 예약·경제, 뮤즈 `#454` 2인 수면 연출·대사, 뮤즈 `#462` 콩이 수용 기준
- 검증: `tests/m60_couples_qa.py` (`data/m60_report.json`) + 회귀 `m59_seasons_qa` · `m58_qa` · `m571_qa` · `m57_team_fixes_qa` · `m56_single_confirm_qa` · `m55_corridor_connect_qa` · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건

## 1) [A 최우선 · 사용자 #12232 지적] 3D 모델링 콩이 교체
- `m58_extras.js` 의 Canvas 2D 도형 그리기 `m58Rr`/`m58DrawKong` 및 `window.__HA_M58_DRAW__` 등록 **완전 제거**(주석 포함 잔존 0).
- `m60_kongyi_3d.js`: 기존 손님·요리사와 같은 Three.js H3CB 파츠(`h3MakeCharGroup` 계열)로 실제 3D 메시 구성 — 긴 아기 토끼 귀(왼쪽 곧게 · 오른쪽 한쪽 살짝 접힘 · 안쪽 분홍), 둥근 머리/볼터치/입체 코, 크림 퍼 톤, 파스텔 민트 앞치마(흰 레이스·주머니·허리끈·뒤 피치 리본), 피치 목수건, **어깨 위로 들고 팔이 보이는 트레이 자세**(팔 cap 2개+발) + 은색 트레이·돔 뚜껑(서빙 시 `opt.serve` → 돔 열림·접시·번·반짝임·김).
- 베이크: `bake_m60_kongyi.py 0.74` → S=96, az45°/el42°, 8방향 × {돔 닫힘 `kong:d`, 돔 열림 `kongs:d`} = **16프레임**. 기존 아틀라스 1665프레임은 재굽기 없이 `M3_META` 에 프레임·아틀라스(`m60_kong_atlas.webp`)를 병합(빌드 `atlases: 8`, `frames: 1681`).
- 크기(손님 1.0=96px 기준): **몸통 0.93배 · 귀 끝 포함 1.022배**(≤1.1) — `metrics.bodyV/earsV`, `__HA_M58__.kongStat().last` 에 `view:'3d-atlas'`, `source:'3d-atlas'`, `atlas:'m60_kong_atlas.webp'`, `bodyPx/earsPx`, `footShadow:true`, `scale3d:0.74`.
- `m3_view.js`: staff 그리기에서 `isKong` → `kongBase = __HA_M60__.kongBase(s)`·`charFrameKey(kongBase, dir)` → 공통 `blitKey + drawCharWork`(3D 아틀라스) 후 `__HA_M60__.kongDrawStat(o, ppu, py)` → `__HA_M58__.kongDrawStat(info)` 기록. 서빙 이벤트(`__HA_M58__.kongEvent('serve')`) 후 0.9초간 `kongs:*`(돔 열림) 프레임.
- 말풍선 `m51_extras.js`:
  - `m51QuoteSpeakerPos` 서버(콩이): `__HA_VIEW3D__.charMeta(id,'kong')` + `__HA_M60__.kongAnchorTop(dir)`(귀 끝 실측 정점 `[u, topPx]`, S=96 기준) → `x=feet.x+an[0]*ppu/96`, `y=feet.y-an[1]*ppu/96`. 테스트 실측 오차 **0.82px**.
  - 요리사 `조리 완료!`: `hpx = 0.468 * 0.743 * ppu`(머리 중심) + 조리대 슬롯 lift.
  - `m51DrawQuote`: `window.__HA_M52_FLOATS__`(텍스트 플로트)와 겹치면 `pushedUp` 기록하며 한 칸(`th+4`)씩 위로(최대 6회) 밀기 — `+3원` 팁과 겹칠 때 실제로 `y1 -22px` 이동 확인.
- `tests/m60_couples_qa.py` A1: 아틀라스 8장·imgFailed 0·프레임 16개·Canvas2D 훅 부재·크기 비율·**5방향 이상 회전(kong:0,1,2,3,4,6 관측)**·요리사와 나란히 서빙샷(`screenshots/m60_kongi_3d.png`)·꼬리 tip 검증·플로트 회피.

## 2) [B] 2인 숙박 시스템 (m60_couples.js · GPT #453)
### 침대 정원·종류
- `m60BedKind`: `single`(capacity≤1) / `twin`(`bed_016` 트윈 연결 침대) / `queen`(그 외 capacity≥2 — 퀸·더블·벙커 등). 라벨 `🛏️ 퀸 · 2인` / `🛌 트윈 · 2인` / `🛏️ 싱글 · 1인`, 베개 `×2`/`×1`.
- `m60FindCandidates(type)`: 유효 room(clean≥70)·빈 침대(reserved 0·ready/in_use)만 후보. 연인=queen 1개(레인 2개), 친구=twin 연결 침대(레인 2개) 또는 **같은 방 싱글 2개(실제 슬롯 2개)**. `m60BFSPath` 로 멤버별 접근(actor `{isGuest, zoneId}`·`instAccess`·`canWalk`·`bfsPath`) BFS 확인 — 한 명이라도 실패하면 후보 탈락(임의 1인 분리 금지).
### 원자 예약 상태기계
- `RESERVING → RESERVED → CHECKIN → STAY → CHECKOUT → CLEANING → READY` (필요 시 `CANCELLED/FAILED`), 기록 `booking.history[]`.
- `guestCheckin` 래핑: 파티 멤버면 `m60TryBook` — 두 멤버 BFS·가구 상태·정원 재검증 → 두 멤버 id 를 슬롯에 한 번에 기입(`reserved=[A,B]` 또는 싱글 2개 각 1명) + `state='in_use'` → 불변식 검증(정원 초과·타 파티 id → 예외) → 실패 시 스냅샷 롤백(`stats.rollbacks`).
- 요금: 객실당 1회 `Math.round(roomRate(zone) * 1.5)` (등급1 150→**225원**·등급2 300→450원) → `addRevenue('room')`·`payCount=1`·`+N원` 플로트. 두 번째 멤버는 `m60JoinBooking`(재 BFS, 결제 0).
- 결제/체크아웃/청소 객실당 1회: `roomCheckouts=1`·`checkoutCount=2`. 싱글 2개 트윈 쌍은 침대별 청소 작업 1회씩(총 2, 중복 0). 객실 청결 감소(-25)도 객실당 1회 — 두 번째 멤버 체크아웃 직전 `+25` 상쇄(동일 틱 동시 퇴실도 75 유지).
- 모르는 손님 합방 금지: `freeRooms` 래핑으로 `reserved` 있는 침대 제외, 파티가 잡은 방은 다른 파티 후보에서 제외.
- 스폰: `spawnGuest` 래핑 — 20% 확률로 2인 파티(연인 60%·친구 40%) *유효 2인실 후보가 있을 때만*, 없으면 일반 1인으로 대체(`stats.noRoomDrops`). 실측 표본 240: 1인 188 / 커플 30 / 친구 22.
### 경제
- 객실 추가 전력 ×1.25: `m60PowerMultForInst(inst)` → `m59InstRates` 의 `power += d.power*0.25*mult`(STAY/CHECKOUT 중인 파티 booking 의 zone). 실측 전력 2.0→2.5(×1.25).
- 체크인 팁 ×1.3 상한(파티 단위 1회): `__HA_M34_H__.checkinDone` 래핑 — 기본 팁(계절 포함) 지급 후 차액을 보정해 **정확히 1.3** (여름 tipMult 1.05 여도 1.3, `lastTip.seasonTip=1.05·adjusted=0.25` — 중복 곱 0).
### 1인 80 / 2인 20 · 100회 경합 QA
- A2: single 2번째 입실 거부·freeRooms 0 · queen 2명 동일 party OK / 3명 거부 · **100회 두 파티 동시 경합 → 매회 정확히 1건 승인·overbooking 0·타 party id 0** · 트윈 독립 슬롯·BFS(한 침대 dirty 시 후보 제외) · 결제/청소/체크아웃 1회 · 스폰 비율.

## 3) [B 연출] 2인 수면 연출·대사 (뮤즈 #454)
- 시계는 게임 시계(`G.gameTime`) 기준 — 일시정지·배속과 연동, 테스트 결정적.
- **퀸/더블(연인)**: `m60DrawBedScene` — 드레이프·시트·좌/우 베개 2개 고정, **공유 이불 1장** + `m60DrawSharedRidge` 가운데 능선, 두 손님 포즈 3종 로테이션(4.5초: ①나란히 ②마주보기(좌우 미러)+작은 하트 1개 ③등 돌리기 💤만). 하트는 입실 직후 1회 + 마주보기 전환 시만(`heartUntil = +1.4s`), 상시 아님. A↔B 3초 교대 💤. 0.5초 시차 기상(두 번째 멤버 timer = 첫 멤버+0.5).
- **트윈(친구)**: 같은 침대(`bed_016`)는 이불을 `[b0, mid-0.02]`/`[mid+0.02, b1]` **두 장으로 분리**(공유 금지), 각자 베개·독립 포즈·힐끗 보기(하트 절대 없음, `hearts=0`). 싱글 2개 쌍은 각 침대가 기존 단독 씬(m54) 그대로. 교대 💤 · 먼저 일어난 쪽 `👋` 손 흔들기(`booking.wave`·`stats.waves`, 1회) 후 퇴실.
- 대사(`M60_LINES`): 연인 `"퀸 침대라 둘이 딱 붙어 잘 수 있겠다!"`(입실) → `"잘 자, 내일 조식도 같이 먹자."`(5.2초 후), 친구 `"트윈이라 다행이다, 너 코 골잖아."` → `"각자 침대인데 왜 네 이불이 내 쪽에 와 있어?"`. `m52SayPose` 에서 파티 베드 기본 대사 억제.
- **HUD**: `updateHud` 래핑 → `#guestPill` = `🏨X/Y·👥Z명·⏳W팀`(384px 예산 축약형, title = `객실 X/Y · 투숙 Z명 · 대기 W팀(N명)`, `data-m60` 속성). `m42_overlap_audit` 173상태 0건 유지(가로 넘침 0).
- **객실 카드**: `__HA_M34_H__.zoneInspectorHtml` 래핑 → 침대별 `🛏️ 퀸 · 2인 · 베개 ×2 · ●○ (1/2)`(1명 입실 시 채움+빈 윤곽) / `🛌 트윈 · 2인` / `🛏️ 싱글 · 1인`, `💕 커플/🤝 친구`, `🛌 트윈 · 2인 가능(싱글 2개)`, `💕 퀸 · 2인 가능(공유 이불)`.
- **같은 partyId 색**: `bubbleStyle(g)` → 연인 핑크(`#ff7fa8`/연핑크 배경), 친구 블루(`#4fa3e0`/연블루 배경). `m3_view` 손님 말풍선 border/bg 에 훅.

## 4) 산출물
- 스크린샷: `screenshots/m60_kongi_3d.png` (3D 콩이 + 요리사 + 말풍선 2개·꼬리), `screenshots/m60_couple_queen_twin.png` (좌: 퀸 커플 공유 이불·마주보기 / 우: 트윈 친구 각자 이불), 보조 `_m60_queen_close.png`·`_m60_twin_close.png`·`_m60_kong_float_avoid.png`
- 리포트: `data/m60_report.json` (A_static / A1_kong3d / A2_capacity / A3_visuals)
- 테스트: `tests/m60_couples_qa.py`
- 빌드 스탬프: 부품 모듈 `build`·`copyVersion`·진단 모두 `M6.0` 통일(회귀 테스트의 빌드 라벨·기존 콩이 2D 하드코딩 갱신)

## 5) 배포 · GitHub · Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update` 완료 (`code: updated`, 9 files uploaded: index.html + 아틀라스 8장 + BGM, 126 saved values kept)
  - `mini-app pull` md5 `438843aeb74748933f27992e2c451f4e` = 로컬 `index.html` md5 (`backup/m60_pulled_index.html`)
  - (참고: update 경고 `clipboard_blocked` 1건 — 기존 페이지의 navigator.clipboard 사용분, 이번 변경과 무관)
- 상태 보존: 배포 전 `backup/m60_state_predeploy_fulldump.json` (126키, md5 `521c40779afc1a0c87d1247f5da6a549`) ↔ 배포 후 `backup/m60_state_after_fulldump.json` (md5 `521c40779afc1a0c87d1247f5da6a549`) — **126/126 키 바이트 동일** (`backup/m60_state_compare.json`: identical true)
- GitHub 커밋: `7f9b08c` (feat M6.0) → `origin main` 푸시 (개인정보·저장값·`backup/`·zip 미포함, 정적 grep 0건)
  - 같은 커밋에 `M6_0_COUPLE_TWIN_QUEEN_PLAN.md`·`M6_1_MULTI_FLOOR_PLAN.md`·`data/m60_team_specs.md`·`data/m61_team_specs.md`·`data/expert_90_rubric.md` 포함
- GitHub Release: **`v6.0.0`** — `hotel-architect-m600-runnable.zip` (3,480,104 bytes · sha256 `6b798f812121714d0e7edf7095b48fc08e97066b907f5cf492b73833b3a97622` · `index.html` + 아틀라스 8장(기존 7 + `m60_kong_atlas.webp`) + BGM) · 정적 개인정보 grep 0건 · 다운로드 HTTP 200 · sha256 일치
  - Release 생성은 `gh api -X POST repos/.../releases`(id 500354190) · 에셋 업로드 id 956212504 — `gh release create` 가 기존 릴리스 확인 단계에서 403/404 오류를 내어 REST API 직접 호출로 생성
- Release URL: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.0.0
- 회귀 테스트 갱신(빌드 라벨 M5.9→M6.0 · 콩이 2D 하드코딩 → 3D): `tests/m59_seasons_qa.py`(has_kongi_34·A4 앵커 공식=귀 끝/요리사 머리 중앙·클램프 말풍선 꼬리 규칙·회귀 스크린샷명), `tests/m58_qa.py`(m58DrawKong 부재·__HA_M58_DRAW__ 제거 확인 반전·HUD M6.0 형식), `tests/m571_qa.py`·`tests/m57_team_fixes_qa.py`·`tests/m56_single_confirm_qa.py`·`tests/m55_corridor_connect_qa.py`(빌드 라벨)
