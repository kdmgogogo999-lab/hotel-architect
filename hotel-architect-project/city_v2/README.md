# M6.8.8 「나홀로 도시 키우기」 city_v2 — 소프트회사 빈 책상 3석 · 원터치 채용 착석 · 모니터 ON 시스템

동명님 지시(`#18922` "사무실풍에 책상 몇개놓고 거기에 직원채용하면 거기서 일하는건어때?", `#18976` "응 그래") · 셋톡 팀 합의(`#639 [뮤즈]` + `#640 [GPT]` · `#642 [뮤즈]`) 대응 — **BUILD=M6.8.8**. 자세한 기록은 `city_v2/M688_NOTES.md`.
1호점 스토어 앱(`e087ab6f-…` · `mini-apps/hotel-tycoon/`)과 그 저장값·소스, m671/m682/m684/m686 아틀라스는 건드리지 않았다. 실시간 WebGL 0 유지.

## 빌드 · QA

```
/workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m688_city.py   # 3석 책상 아틀라스 베이크 (18셀: 베이스3·빈자리3·착석4프레임×3)
python3 hotel-architect-project/city_v2/build_city.py     # → city_v2/dist/index.html (단일 파일 · 아틀라스 6종 data URI)
python3 hotel-architect-project/city_v2/qa_m688.py         # M6.8.8 S0~S3 + 스크린샷 2장 + 회귀 qa_m687
```

- 산출물: `city_v2/dist/index.html` **795,037B** · md5 `ab24dfe813a44701d83fe4b7d68b4071` · 신규 아틀라스 `city_m688_atlas.webp` 25,026B (768×1600 · 18셀 · md5 `0dec09c1aeb3840244bb17817c37d65b`)
- 소프트 공정실 3종(앱 개발룸·서버실·AI 연구실)에 **자리 3개(0,1,2)** — 빈 자리(삐뚠 의자+꺼진 모니터 · 정적 ＋ · 코드/타이핑 정지) / 착석(타이핑 4프레임+모니터·벽면 화면 ON+`개발 중` 칩). 스테이션 공통 배율 F=0.56으로 M6.8.7 인물 비율(0.579/0.618/0.580배) 유지.
- 빈 책상 원터치 탭 → 자리 채용 카드(처리 속도 +40% · 8,000원) → 차감+예약+직원 생성 단일 커밋 → 문 앞에서 걸어와 약 1.4초 만에 착석 → 모니터 전원 ON 플래시 + 코드 스크롤.
- 처리량: 착석 0명 70% → 1명 100% → 2명 170% → 3명(만석) 230%(팀워크 +10% 포함). 만석 카드는 버튼 비활성 + `자리 없음 — 사무실을 더 지어 주세요`.
- reload 시 자리·직원 1:1 유지 · `reserved` 중 reload 복원·과금 1회 · 해고 즉시 OFF · 만석 연타 차단 · 기존 고용(작업자·엔지니어) 자동 착석 · 구 세이브 자동 재배정(초과 인원 유실 0).
- QA: `qa_m688.py` S0~S3 ALL PASS + 회귀 `qa_m687.py`(→`qa_m686`→`qa_m685`→`qa_m684`→`qa_m680~683`) ALL PASS.
- 스크린샷: `screenshots/m688_soft_empty_vs_seated.png` · `screenshots/m688_soft_full_3seats_teamwork.png` (768×1648).
- 비공개 테스트 미니앱 `ef786345-a6e2-45ce-86ff-b2cca39eed54` (`나홀로 도시 키우기 (테스트)`) 로 배포 완료 (`mini-apps/city-v2-test/index.html` 795,049B · md5 `63f4dd8e714ff369ee1a6c3cb4cf19aa`).

---

# M6.8.7 「나홀로 도시 키우기」 city_v2 — 소프트회사 사람 비율 축소 · 앵커 재베이크 · 출고 직전 강약 연출

동명님 지시(`#18909` "사람이 너무크지않냐?ㅋㅋㅋㅋㅋㅋ") 대응 — **BUILD=M6.8.7**. 자세한 기록은 `city_v2/M687_NOTES.md`.
1호점 스토어 앱(`e087ab6f-…` · `mini-apps/hotel-tycoon/`)과 그 저장값·소스, m671/m682/m684 아틀라스는 건드리지 않았다. 실시간 WebGL 0 유지.

## 빌드 · QA

```
/workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m686_city.py   # 소프트회사 3D 오피스 아틀라스 재베이크 (3종×4프레임=12셀)
python3 hotel-architect-project/city_v2/build_city.py     # → city_v2/dist/index.html (단일 파일 · 아틀라스 5종 data URI)
python3 hotel-architect-project/city_v2/qa_m687.py         # M6.8.7 S0~S3 + 스크린샷 2장 + qa_m686 회귀
```

- 산출물: `city_v2/dist/index.html` **709,928B** · md5 `deb01e735a1037560715de506c09986c` · 아틀라스 `city_m686_atlas.webp` 54,794B (md5 `122b6bad1a41b2fa0a17d49c9837cd79`)
- **사람 비율**: 앱 개발룸 개발자 `1.14 → 0.66`(0.579배) · 서버실 엔지니어 `1.10 → 0.68`(0.618배) · AI 연구실 연구원 `1.12 → 0.65`(0.580배). 앉은 머리 = 모니터 상단 +0.010/+0.027, 선 엔지니어 = 서버랙의 68.9%(캡 포함 66.3%).
- 의자 등받이 낮춤(`backScale 0.62`·헤드레스트/액센트 제거), 서버실 콘솔 0.40 → 0.32, 키보드·마우스를 몸 쪽으로 당겨 손 정렬. 앵커 재베이크(head +30.42/+42.00/+30.95px, kbd −3.27/+7.12/−3.42px, 서버실 서브 모니터 +9.52px).
- **출고 직전 강약 연출**(뮤즈 `#637`): 트럭 ready(0.55s)+depart(1.85s) 약 2.4초에 서버실 LED·AI 학습 그래프·소프트 화면이 더 선명하게 반짝(`softShipBoost`, `softFxBoost`).
- QA: `qa_m687.py` → `qa/m687_qa_report.json` S0~S3 ALL PASS + `qa_m686.py`(→`qa_m685`→`qa_m684`→`qa_m680~683`) ALL PASS.
- 스크린샷: `screenshots/m687_soft_human_scale.png` · `screenshots/m687_soft_with_truck_staff.png` (768×1648).
- 비공개 테스트 미니앱 `ef786345-a6e2-45ce-86ff-b2cca39eed54` (`나홀로 도시 키우기 (테스트)`) 로 배포 완료 (`mini-apps/city-v2-test/index.html` 709,940B · md5 `8ac3a0988202eea8170ef1256c38c843`).

---

# M6.8.6 「나홀로 도시 키우기」 city_v2 — 소프트회사 3D 오피스 설비 · 프로그래밍 연출 · 개발자 타이핑 모션

동명님 지시(`#18848`) "소프트회사는 컴퓨터 두드리는장면과 여러가지 프로그램하는 장면이나와야지" 대응 — **BUILD=M6.8.6**. 자세한 기록은 `city_v2/M686_NOTES.md`.
1호점 스토어 앱(`e087ab6f-…` · `mini-apps/hotel-tycoon/`)과 그 저장값·소스, m671/m682/m684 아틀라스는 건드리지 않았다. 실시간 WebGL 0 유지(사전 렌더 3D 스프라이트 + Canvas 2D).

## 빌드 · QA

```
/workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m686_city.py   # 소프트회사 3D 오피스 아틀라스 베이크 (3종×4프레임=12셀)
python3 hotel-architect-project/city_v2/build_city.py     # → city_v2/dist/index.html (단일 파일 · 아틀라스 5종 data URI)
python3 hotel-architect-project/city_v2/qa_m686.py         # M6.8.6 S0~S3 QA + 스크린샷 2장 + qa_m685 회귀
```

- 산출물: `city_v2/dist/index.html` **710,888B** · md5 `346ddbcf08d4e0c8fc575df7d2cba99e` (아틀라스 5종 WebP data URI 내장 — M6.8.6 소프트 59,566B 추가)
- 소스: `city_v2/src/city_m686_atlas.webp`(768×960 · 12셀)·`city_m686_meta.json`(앵커 포함)·`bake_m686_city.py` + `bake/harness_m686.html`·`city_m686_atlas_sources.json`
- QA: `qa_m686.py` → `qa/m686_qa_report.json` (S0~S3 + qa_m685 회귀 ALL PASS)
- 스크린샷: `screenshots/m686_soft_company_typing.png` · `screenshots/m686_soft_and_city_overview.png` (768×1648)
- 비공개 테스트 미니앱 `ef786345-a6e2-45ce-86ff-b2cca39eed54` (`나홀로 도시 키우기 (테스트)`) 로 배포 완료.

## M6.8.6 — 소프트회사 3D 오피스 · 프로그래밍 연출 · 개발자 타이핑 (`city_m680.js` → BUILD=M6.8.6)

- **3D 오피스 설비 교체(3종×4프레임)**: 앱 개발룸 `soft_pc`(듀얼 모니터·RGB PC·메쉬 의자·유리 아키텍처 보드·개발자) · 서버실 `soft_rack`(서버 랙 2대+CC0 GLB 랙·케이블 트레이·냉각 유닛·콘솔 엔지니어·상태 패널) · AI 연구실 `soft_tower`(GPU 컴퓨트 타워 3기·홀로그램 대형 디스플레이·홀로그램 프로젝터·연구원). `SOFT` 아틀라스 최우선 조회, 실패 시에만 기존 아틀라스 폴백.
- **Canvas 2D 화면 연출(실시간 WebGL 0)**: `city_m686_meta.json` 의 투영 앵커(모니터/패널/보드 4점)에 코드 에디터·UI 와이어프레임·빌드 진행 바·터미널 로그·네트워크 토폴로지·AI 학습 그래프·뉴럴넷·데이터 매트릭스·아키텍처 다이어그램을 4.4초마다 순환(공정실마다 위상·씬 조합 다름).
- **개발자 타이핑 모션**: 4프레임 양손 번갈아 타이핑 + 가끔 멈춰 생각(pause) + 키보드 `톡톡` 링·틱·글자 이펙트 + 키 입력 순간 화면 미세 플래시. 공정실마다 `softPhase` 위상 차이.
- **생각 말풍선(과밀 방지)**: `</>`·`🐛→✅`·`🚀`·`CPU`·`✅ OK`·`⚡`·`🧠`·`📈`·`💡` — 구역 내 order 1~4 공정실만, 9.2초 주기 중 슬롯당 1.7초 → 어느 순간에도 구역 전체 최대 1개.
- **QA 훅**: `softInfo()` · `softHistory()` · `resetSoftHistory()` · `renderAt(sec)` · `debugFreeze(v)` · `softCfg()`, `counters()`/`atlasInfo()` soft 확장.
- 저장 스키마 불변(`city.v1.*` · 새 localStorage 키 0).

## M6.8.6 QA 결과 (2027-01-01 · `--disable-webgl`)

- **`qa_m686.py` S0~S3 ALL PASS** (`qa/m686_qa_report.json`): S0 정적(710,888B · 12셀·앵커·CC0 sha256·프레임 픽셀 변화 849~1451px · 빌드 격리/결정적) · S1(3종 건설 · `soft_pc_2→soft_pc_3` 프레임 변화 · 화면 사각형 내부 2,439px 변화 · 4프레임 순환 · pause 81·타이핑 619 샘플 · 톡톡 279/279) · S2(위상 3종 상이 · 메인/서브 씬 전부 순환 · 501/501 샘플 서로 다른 씬 · maxBubbles 1 · 결정적) · S3(384×824 겹침 0 · 화면 7개 잘림 0 · 스크린샷 2장) · 회귀 `qa_m685.py` ALL PASS(`qa_m684.py` S0~S4 포함).

---

# M6.8.5 「나홀로 도시 키우기」 city_v2 — 출고 트럭 전용 도로(직진 차선) · 캐빈 방향 그대로 진입→정차→출발

동명님 피드백(`#18202`) "차가 와서 앞으로 가야지 옆으로 가니까 라인 쪽으로 가자나" 대응 — **BUILD=M6.8.5**.
1호점 스토어 앱(`e087ab6f-…` · `mini-apps/hotel-tycoon/`)과 그 저장값·소스는 건드리지 않았다. 실시간 WebGL 0 유지(사전 렌더 3D 스프라이트 + Canvas 2D).

## 빌드 · QA

```
python3 hotel-architect-project/city_v2/build_city.py     # → city_v2/dist/index.html (단일 파일 · 아틀라스 4종 data URI)
python3 hotel-architect-project/city_v2/qa_m685.py         # M6.8.5 S0~S3 QA + 스크린샷 2장 + qa_m684 회귀
```

- 산출물: `city_v2/dist/index.html` 595,328B (아틀라스 4종 WebP data URI 내장 — M6.8.4 와 동일, 재베이크 없음)
- QA: `qa_m685.py` → `city_v2/qa/m685_qa_report.json` (S0~S3 ALL PASS)
- 스크린샷: `screenshots/m685_truck_road_loading.png` · `screenshots/m685_truck_road_depart_straight.png` (768×1648)

## M6.8.5 — 원인과 수정 (`src/city_m680.js`)

- **원인**: M6.8.4 트럭은 (a) 캐빈이 향한 축(+z, 화면 왼쪽 아래)이 아니라 **+x 축으로 게걸음**(`truckRenderPos` 의 `ox=-4.8…/+5.4…`)해서 화면상 복도·조립라인 위를 가로질렀고, (b) 스프라이트를 `tileW*2.15`(셀 192×320 → 약 2.4타일 폭)로 그려 **건물만 한 크기**라 도크·복도를 덮었으며, (c) 정차 좌표 `(dock.x+0.5, dock.y+1.55)` 가 **복도 연장 ＋ 자리( row dock.y+1 ) 위**였다.
- **출고 전용 도로(직진 차선)**: 도크 서쪽 열 `x = dock.x-1 .. dock.x`(폭 `ROAD_W=0.92`)을 **+z 방향 1차선 아스팔트**로 부설 — 아스팔트 몸체·타이어 자국·연석·가장자리 실선·금색 중앙 점선·진행 셰브론·정차 베이 모서리 브래킷·도크 앞 apron(해치 패드). `roadOf(z)` · `drawRoad()`.
  - 도로 타일(x = `dock.x-1` 열 전체)과 도크 앞 apron 타일(`dock.x, dock.y+1`)은 `computeSlots` 가 **영구 예약(`'road'`/`'apron'`)** → 복도 연장·공정실 슬롯이 그 위에 생기지 않는다(초기 슬롯 17+6 그대로).
  - 청소직원 외곽 루프는 차선 중앙이 아니라 **차선 바깥 연석**(`dock.x-1-0.34`)을 돌게 조정.
- **캐빈 방향 그대로 직진**: `truckRenderPos` 는 트럭 중심 `(cx=road.cx, cz)` 만 움직인다 — 진입 `TRUCK_ENTER_Z(0.85) → TRUCK_PARK_Z(7.30)` (+z, 끝에서 감속), 출발 `7.30 → TRUCK_EXIT_Z(11.2)` (+z, 가속). x 는 상수 → 옆 이동 0. 스프라이트는 기본 방향(캐빈 = +z) 그대로, 수평 반전 없음.
  - 정차 지점은 도크 남서 모서리 앞(트럭 풋프린트 x 1.16~1.84 · z 6.81~7.79) — 도크 타일과 0.16타일 간격, 복도·도크·공정실 타일 침범 0.
  - 출발은 **화면 왼쪽 가장자리에서 페이드아웃**(`alpha = clamp((spriteScreenX-24)/30+1, 0, 1)`) — 공장 쪽을 투명하게 가로지르지 않는다.
- **크기·앵커 보정**: `TRUCK_SCALE` 2.15 → **0.95**(약 1.08타일 폭 · 1.0타일 길이). 스프라이트 지면 중심이 앵커(96,256)보다 (0.281, −0.052)×scale 만큼 어긋나 있어 `TRUCK_AX/AZ` 로 보정, 적재 게이지·도장은 트럭 머리 위로 올림.
- **첫 화면 구도**: `centerCamera` 경계에 도로 왼쪽 열과 정차 트럭을 포함 + 좌우 미세 보정 → 384×824 기본 화면에서 트럭 스프라이트(16~85px)와 도크 건물(88~125px)이 레일(325px~)·도구 버튼과 겹침 0, 잘림 0(ppu 29.48).
- 운송직원 상차 지점은 도크 앞 apron(`dock.x+0.10, parkZ-0.10`)으로 이동 — 도크 게이트와 트럭 짐칸 옆.

## M6.8.5 QA 결과 (2027-01-01 · `--disable-webgl`)

- **S0 정적**: BUILD=M6.8.5 · 도로/직진 토큰 · M6.8.4 게걸음 식(`ox=5.4*u2*u2` 등) 제거 · `city.v1.*` 불변(`localStorage.setItem` 2곳) · 빌드 격리/결정적.
- **S1 동선 수치**(382샘플): 진입 6.25타일 · 출발 3.87타일 · **진입/출발 벡터 (0,+1) 각도 0°** · x 이탈 0 · **복도/도크/공정실 타일 침범 0건(최대 겹침 면적 0.0)** · 차선 이탈 0 · 도크 간격 0.16 · 출발 끝 alpha 0 · 스크린샷 2장.
- **S2 구도·출고**: 기본 화면 트럭 (40.5~85.4, 221~261) · 도크 (88.3~125.0, 233~271) 캔버스 안·레일/도구 겹침 0 · 자동 출고 +1,800원/4건 · reload 이중 입금 0건.
- **S3 회귀**: `qa_m684.py` S0~S4 ALL PASS(= qa_m680~683 포함).

---

# M6.8.4 「나홀로 도시 키우기」 city_v2 — 살아있는 공장(자동 출고 트럭 · 3직군 모션 · 청결도)

동명님 컨셉(`#18067` "출고 차량이 오면 거기로 옮겨 담고 차가 출발하면 돈 입금되는 방식으로 호텔의 반대 개념") + 셋톡 `#616 [뮤즈]` · `#617 [GPT]` 자동 출고 설계 반영으로 **BUILD=M6.8.4**.
1호점 스토어 앱(`e087ab6f-…` · `mini-apps/hotel-tycoon/`)과 그 저장값·소스는 한 글자도 건드리지 않았다. 실시간 WebGL 0 유지(사전 렌더 3D 스프라이트 + Canvas 2D).

## 빌드 · QA

```
/workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m684_city.py   # M6.8.4 살아있는 공장 오버레이 아틀라스 베이크 (5셀)
python3 hotel-architect-project/city_v2/build_city.py     # → city_v2/dist/index.html (단일 파일 · 아틀라스 4종 data URI)
python3 hotel-architect-project/city_v2/qa_m684.py         # M6.8.4 S0~S4 QA + 스크린샷 2장
```

- 산출물: `city_v2/dist/index.html` **583,687B** (아틀라스 4종 WebP data URI 내장: m671 + alive + m682 오버레이 + **M6.8.4 9,022B**)
- 소스: `city_v2/src/city_m680.js`·`city_m680.css`·`src/city_m684_atlas.webp`(768×640 · 5셀)·`src/city_m684_meta.json`·`city_m684_atlas_sources.json`, `city_v2/bake_m684_city.py` + `bake/harness_m684.html`
- QA: `qa_m684.py` → `city_v2/qa/m684_qa_report.json` (S0~S4 ALL PASS)
- 스크린샷: `screenshots/m684_living_factory_truck_loading.png` · `screenshots/m684_truck_depart_payout.png` (768×1648)
- 비공개 테스트 미니앱 `ef786345-a6e2-45ce-86ff-b2cca39eed54` (`나홀로 도시 키우기 (테스트)`) 로 배포 완료.

## M6.8.4 — 호텔의 반대 개념: 자동 출고 트럭 사이클 (`city_m680.js` → BUILD=M6.8.4)

- **정기 도착(16초)**: `wh.autoT` 카운트다운이 0이 되면 창고에 재고가 있을 때 3D 박스트럭이 출고 도크 타일(창고 남쪽)로 **도착 → 정차**(신호등 빨강→주황→초록, 정차 링·살짝 튀는 연출). 새 상수 `AUTO_TRUCK_EVERY=16`, `TRUCK_CAP=4`, `TRUCK_ARRIVE_T=0.85`, `TRUCK_READY_T=0.55`, `TRUCK_DEPART_T=1.3`, `TRUCK_LOAD_MAX_WAIT=10`.
- **운송직원 상차**: 기본 배치 1명. **창고 픽업칸 ↔ 도크 상차칸 전용 레인**(복도 타일을 침범하지 않음)만 왕복 — 갈 때는 박스를 들고 종종걸음(1.25타일/s, 약 1.4초/박스), 올 때는 빈손으로 빠르게(2.0타일/s). 도착 시 `wh.n--`·`wh.val-=v` → `truck.ld++`·`truck.val+=v`, 짐칸 옆 적재 게이지 `📦 ld/cap`.
- **출발·정산(단일 커밋)**: 만차(4/4) 또는 창고가 비면 1.35초 대기 후 부분 출발(최대 10초 대기). `ready` 0.55초 동안 **'출고 준비 완료' 도장** 쾅 → `depart` 전이 후 `settleTruck()` 이 `state.cash/shipped/earned` 에 반영하고 **같은 순간 `saveNow()`** — `truck.id`(`shipmentId`)/`lastId`/`settledId` 를 저장해 reload 시 완료 ID 재정산 금지(이중 입금 0건). 출발과 동시에 **동전 포물선(도크→좌상단 HUD) + `+N원` 팝업 + HUD 잔액 카운트업(`cashPulse`) + 먼지 파티클**. 연속 만재 시 `×N 콤보!` 배지(`truck.combo`).
- **`[🚚 지금 출고]` 연동 유지**: 수동/병목 버튼은 실린 짐칸+창고 박스를 한 번에 즉시 정산하고 트럭을 급히 출발시킨다(기존 M6.8.1·683 의미 보존).

## M6.8.4 — 3직군 살아 움직이는 직원 · 동선 분리

- **① 작업자/엔지니어**: 한가할 때는 보유 공정실을 순회(문 앞에서 렌치 🔧 톡톡 + 스파크 + ✓). 공정 처리 중에도 `wMode stay→go→tap→back` 으로 옆 공정실/통로 칸을 오가며 정비(**상태는 work 유지 → 처리율 불변**). 정비 중인 공정실은 로봇팔이 살짝 끄덕(`🤖✓`) 반응.
- **② 운송직원(신규 · 10,000원)**: `z.crew` 의 `courier`. 상차 전담, 대기 중엔 창고 문 앞 픽업칸↔대기점을 서성임. 고용 메뉴 5종으로 확장.
- **③ 공장 청소직원(신규 · 7,000원)**: `cleaner`. 복도·공정실·창고·트럭 바운딩 박스 **바깥 외곽 링**을 돌며 대걸레 카트를 끌고 거품 자국·반짝이 궤적을 남기고 먼지 뭉치 6곳을 제거.
- **청결도(벌칙 없음)**: `z.clean` 0~100. 5초마다 먼지 −3, 청소 +6. **70 이상 = ✨ 반짝 공장 버프(상차 속도 ×1.15)** — 좌상단 캔버스 칩·창고 모달에 표시. 낮아도 돈 차감 없이 먼지·문구로만 안내.
- **동선 분리**: 작업자·엔지니어(복도/문 앞 정비 존) / 운송직원(창고 픽업칸·트럭 상차칸 레인) / 청소직원(외곽 링) — 90초 시뮬레이션 평균 이격 staff-courier 1.06 · staff-cleaner 4.27 · courier-cleaner 5.87타일(최소 0.77/2.05/1.08).
- **병목 가이드 연동(M6.8.3)**: 트럭 상차 중 짐칸+창고 적체(`courier_short` · `key:'truck'`) → `🚚 상차가 밀려요 → 운송직원 고용 10,000원 · 상차 속도 2배` 원터치.

## M6.8.4 — 새로 베이크한 CC0 1.0 에셋 (`city_m684_atlas.webp` · 768×640 · 5셀 · 9,022B)

| 셀 키 | OpenAssets GLB (CC0 1.0) | 원본 크기 | tri | 사용처 |
|---|---|---:|---:|---|
| `truck` | `wave16-3d-vehicles-cars-trucks/vehicle-cargo-box-truck` | 181,600B | 1,292 | 출고 박스트럭(도착·상차·출발) |
| `dock_leveler` | `wave18-3d-industrial-factory-machinery/factory-loading-dock-leveler` | 50,644B | 336 | 창고 남쪽 출고 도크 램프 |
| `crate_stack` | `wave10-3d-pirate-harbor/harbor-smuggler-crate-stack` | 8,920B | 68 | 창고 옆 상자 더미 |
| `tool_chest` | `wave24-3d-modern-airport-runway-equipment/tarmacops-hangar-tool-chest-cabinet` | 29,920B | 200 | 첫 공정실 옆 정비 공구함 |
| `mop_cart` | `wave24-3d-hospital-asylum-corridor-props/wardhall-janitor-mop-bucket-cart` | 31,896B | 200 | 청소직원이 끄는 대걸레 카트 |

- 원본 GLB 5종 합계 302,980B · sha256/bytes 전부 `openassets_factory_m684_candidates.json` 매니페스트와 일치(`city_m684_atlas_sources.json`). 런타임은 WebP 아틀라스만 data URI 로 내장(실시간 WebGL 0). `firefighter` 블록 인체 미채택.
- 아틀라스 해석 순서: `LIVE`(M6.8.4) → `OVERLAY`(M6.8.2) → `ATLAS`(M6.7.1).

## M6.8.4 QA 결과 (2027-01-01 · `--disable-webgl`)

- **`qa_m684.py` — S0~S4 ALL PASS** (`qa/m684_qa_report.json`): S0 정적(583,687B · live 5셀 alpha 커버리지 0.12~0.27 · CC0 5종 · 빌드 격리/결정적) · S1 부팅(콘솔 에러 0 · 기본 운송1·청소1 · 고용 5종 · 작업자 정비 이동/렌치 상태 · 운송직원 박스 들고 레인 이동·상차 2박스↑ · 청소직원 52타일 이동·청결 72→78+ 버프) · S2 자동 출고(도착→상차 4/4→준비 완료→출발 +1,800원·4건 · 저장본 `st:depart`·`settledId` 단일 커밋 · **reload 이중 입금 0건** · ×2 콤보 · 부분 출고 2박스/900원 · 수동 2,250원 즉시 정산 · 운송직원 부족 병목 가이드) · S3 동선 분리·reload 보존·384×824 겹침 0px.
- **S4 회귀 ALL PASS**: `qa_m680.py`(82.4s) · `qa_m681.py`(88.3s) · `qa_m682.py`(12.9s) · `qa_m683.py`(26.7s, QA_SKIP_S4) — M6.8.4 트럭 사이클에 맞춰 회귀 스크립트만 최소 수정(고용 카드 5종, 자동 트럭 정산 대기 폴링, m683 BUILD 태그 추적).
- 참고: M6.8.3 기록의 `AUTO_TRUCK_EVERY=75` 는 M6.8.3 당시 값이며 M6.8.4 에서 16초로 바뀜(저장 필드 `wh.autoT` 는 그대로).

---

# M6.8.3 「나홀로 도시 키우기」 city_v2 — 병목 원인별 결론형 해결 가이드 & 원터치 액션

동명님 요청("병목현상이 오면 어떻게해야된다는 나오면 좋을듯") + 셋톡 `#613 [뮤즈]`·`#614 [GPT]` M6.8.2 검수 P0 병목 UX 보강 대응으로 **BUILD=M6.8.3**.

## M6.8.3 — 병목 감지 · 가이드 카드 · 원터치 (`city_m680.js` → BUILD=M6.8.3)

- **실제 시뮬레이션 수치만으로 원인 분류** (`detectBottlenecks()`):
  - `staff_short` / `staff_none` (👷 인력 부족·없음) — 공정실 대기열 ≥ Q_WARN(3) & 작업력 < 정원(capacityWeight)
  - `process_speed` (⚙️ 공정 속도 한계) — 대기열 ≥ 3 & 정원 꽉 참(또는 무인 라인)·최고 레벨
  - `warehouse_warn` / `warehouse_full` (📦 창고 80%↑ / 창고 가득) — `WH_WARN_FRAC=0.8` / `WH_FULL_FRAC`
  - `conveyor_jam` (🛤️ 컨베이어 정체) — 작업 토큰 상한 `MAX_TOKENS=24` 까지 꽉 차 새 투입이 막힌 상태
  - 심각도 정렬: 창고 100% 막힘 > 공정실 빨강(Q_BAD=6) > 창고 80% > 공정실 노랑(Q_WARN=3) > 컨베이어 정체
- **결론형 한 줄 가이드 + 원터치 카드** (크림/산업 톤 `#bnBg`·`#bnCard`, 하단 시트):
  - `⚠️ [조립 라인 1호기] 대기 7건 → 업그레이드` · `📦 창고 가득 참 → 지금 출고하거나 확장하세요` 등
  - 버튼에 **가격 + 예상 효과**: `⬆️ 업그레이드 20,000원 · 처리 +22%` / `👷 작업자 고용 8,000원 · 작업력 +1.0` / `🤖 로봇 배치 15,000원 · 작업력 +1.0 · 벨트↑` / `🧑‍🔧 엔지니어 30,000원 · 전 공정 처리 +12%` / `🚚 지금 출고 +7,650원 정산` / `📐 창고 확장 30,000원 · +10칸`
  - 자금 부족 시 버튼 `disabled` + `N원 부족`을 비활성 사유로 표기, 카드에 `💸 잔액 부족 · N원 부족 — 출고로 자금 확보`(재고 있으면) 한 줄
  - 정원 꽉 참 → `👥 작업자 정원 2명 꽉 참 → 업그레이드·엔지니어`, 무인 라인 → `🤖 무인 라인 · 작업자 배치 불가 → …`
- **수치 변화 연출**: 액션 직후 카드 안 `📉` 플래시 + 토스트 (`처리 0.42→0.51건/초 (+22%)`, `작업자 1→2명 · 0.19→0.42건/초`, `창고 17→0/20칸`, `🏭 확장! 20→30칸`), 병목이 풀리면 `✅ 병목 해소! 대기 7→2건 · 처리 0.42→0.51건/초` 1회 요약 후 카드 자동 닫힘(1.6초)
- **알림 폭탄 제한**: 가이드 카드는 오직 사용자 탭(칩·설비 배지)에만 열림(자동 팝업 0), 닫은 뒤 자동 재열림 0, 같은 버튼 250ms 연타 1회만 실행, 동일 토스트 3초 스로틀
- **비간섭 UI**: 병목 0건 → 칩 자동 숨김(display:none, 공간 0). 병목 ≥1건 → 뷰포트 하단 중앙 컴팩트 칩 `⚠️ 병목 N건 · 보기 ›`(노랑/빨강). 칩 탭 → 가장 급한 병목으로 카메라 포커스 + 가이드 카드. 설비 위 병목 배지(😱/⏳ 말풍선 · 🚚 만적 배지) 탭 → 해당 병목 가이드. 다중 병목 `[다음 병목 ›]` 순환
- 저장 스키마 불변(`city.v1.state` · 새 localStorage 키 0) · `city.v1.*` 그대로 · 아틀라스/렌더 경로 변경 없음
- QA 훅: `bottlenecks()`, `bnChip()`, `bnGuideState()`, `openBnGuide(key)`, `closeBnGuide()`, `bnBadgeScreen(key)`, `camInfo()`, `debugQueueBurst(n)`, `debugTick(dt, n)`
- QA `qa_m683.py`: S0 정적 · S1 공정실(원터치 업그레이드 → 0.42→0.51건/초 → 해소) · S1b 인력 부족(설비 배지 탭 → 로봇 배치 연타 1회 → 0.19→0.42건/초 → 해소) · S1c 잔액 부족(비활성+부족 금액) · S2 창고 85%/100%([지금 출고] 정산 → 해소 · 출고 직후 reload 이중 입금 0건 · [창고 확장] 20→30칸) · S2b 다중 병목 정렬·순환 · S3 384×824 겹침 0px·자동 숨김·reload 재감지 · S4 회귀(qa_m680/681/682)
  - 참고: 셀 명령 시간 제한 때문에 `QA_SKIP_S4=1`로 S0~S3 후 `QA_REGRESSION=qa_m680`처럼 하나씩 병합 실행할 수 있다(기본 실행은 전부 순차).
- 스크린샷: `screenshots/m683_bottleneck_guide_process.png` · `screenshots/m683_bottleneck_guide_warehouse.png` (768×1648)

### M6.8.6 후보 (미구현 · 기록만)
- 첫 30초 정상 루프 온보딩(첫 병목 전에 조작을 가르치는 짧은 유도)
- 투자 회수시간(ROI초) 비교 표시 — 업그레이드/고용/창고 확장 버튼에 회수 시간 병기

---

# M6.8.2 「나홀로 도시 키우기」 city_v2 — 로봇공장 과자집 퇴출 · 진짜 3D 산업용 설비 교체 (호텔 엔진 재사용 + Factory 타이쿤 레퍼런스)

동명님 `#17507`("조립라인 1호기 무슨 헨젤과 그레텔과자집같자나 그냥 로봇팔같은거나 공장에 맞는 것들로바꿔") 대응 —
1구역 🤖 로봇공장의 4종 설비가 동화풍 과자집(`casual-models/workshop`)을 쓰던 것을 **Three.js 오프스크린 사전 렌더 3D 산업용 설비**(`city_m682_atlas.webp` · 4종 × 4프레임 = 16셀)로 전부 교체한 **M6.8.2**.
M6.8.0(호텔 엔진 100% 재사용 프로토타입) → M6.8.1(Factory 회사 타이쿤 3축: 제품 티어 즉시 교체 · 컨베이어/출고 창고 · 고속 가동) 위에 얹었다.
`hotel.*`/`ha_*` 네임스페이스와 배포 중인 1호점 미니앱(`e087ab6f-…` · `mini-apps/hotel-tycoon/index.html`), `m2_parts/`, `m671_city_atlas.webp`/`m671_city_meta.json`, `data/expert_90_rubric.md`는 **일절 수정하지 않았다**.

## 빌드 · QA

```
/workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m682_city.py   # M6.8.2 산업용 설비 오버레이 아틀라스 재베이크 (16셀)
python3 hotel-architect-project/city_v2/build_city.py     # → city_v2/dist/index.html (단일 파일, 외부 요청 0)
python3 hotel-architect-project/city_v2/qa_m682.py         # M6.8.2 S0~S4 QA + 스크린샷 m682_real_industrial_factory.png
python3 hotel-architect-project/city_v2/qa_m681.py         # M6.8.1 회귀 (S0~S4)
python3 hotel-architect-project/city_v2/qa_m680.py         # M6.8.0 회귀 (S0~S4)
```

- 산출물: `city_v2/dist/index.html` **489,142B** (아틀라스 3종 WebP data URI 내장: m671 69,614B + alive 102,840B + **M6.8.2 오버레이 83,736B**)
- 소스: `city_v2/src/city_m680.js`, `city_v2/src/city_m680.css`, `city_v2/src/city_m682_atlas.webp` + `city_v2/src/city_m682_meta.json`, `city_v2/build_city.py` (BUILD=`M6.8.2`), `city_v2/bake_m682_city.py` + `city_v2/bake/harness_m682.html`
- QA: `city_v2/qa_m682.py` → `city_v2/qa/m682_qa_report.json` / `qa_m681.py` → `m681_qa_report.json` / `qa_m680.py` → `m680_qa_report.json`
- 스크린샷: `screenshots/m682_real_industrial_factory.png` (4종 한 화면 · 768×1648)

## M6.8.2 — 로봇공장 과자집 퇴출 → 진짜 3D 산업용 설비 (`city_m680.js` → BUILD=M6.8.2)

### 교체한 3D 설비 (전 → 후)

| 공정실 | 전 (M6.8.1) | 후 (M6.8.2) | 스프라이트 키 (4프레임) |
|---|---|---|---|
| 조립 라인 (Lv.1~5) | `robot_workshop` = `casual-models/workshop` 파스텔 주황 지붕 **동화풍 과자집** | **강철 프레임 갠트리(노랑-검정 안전 띠 기둥 + 크레인 빔) + 롤러 컨베이어 + 스윙하는 소형 로봇팔(집게) + 부품 상자 적재대(파렛트 랙) + 매달린 작업등** | `robot_workshop` · `_1` · `_2` · `_3` (신규) |
| 로봇 암실 | `robot_arm` = `factory-articulated-robot-arm` 단일 팔 회전 4프레임 | **이중 로봇 암**(노란 용접 로봇팔 + 오렌지 토치 로봇팔) + **오렌지 안전 펜스 부스**(용접 셀) + 작업등 + 안전 띠 기둥 | `robot_arm` · `_1` · `_2` · `_3` (오버레이 교체) |
| AI 검수실 | `robot_line` = 컨베이어+버틀러봇+로봇팔 합성(검수 설비 아님) | **시안 LED 스캐너 아치(portal) + 컨베이어 터널 + 스윕 스캔광선 + 상단 카메라 센서 2기 + 폴 카메라 + 컬러 스크린 판독 콘솔** | `robot_inspect` · `_1` · `_2` · `_3` (신규) |
| 풀오토 라인 | `robot_auto` = 과자집 + 미니로봇 | **유리/금속 클린룸 캡슐(시안 발광 바닥·링) + 다중 로봇팔(오렌지 집게팔 + 노란 용접팔) + 컨베이어 + 적/황/녹 상태등 타워(갠트리 기둥 상단)** | `robot_auto` · `_1` · `_2` · `_3` (오버레이 교체) |

- **파이프라인 100% 동일**: `bake_m682_city.py` → `bake/harness_m682.html` = m671 과 같은 Three.js r160 직교 2:1 아이소 카메라(AZ 45°·EL 30°) · 투명 배경 · 셀 192×320 · 앵커(96,256) · designW 144 · WebP q86 → SwiftShader 오프스크린 렌더.
- **재료**: OpenAssets **CC0 1.0** GLB 5종(`factory-roller-conveyor-belt` · `factory-pallet-racking-bay` · `factory-welding-cell-booth` · `factory-control-room-console` · `robot-factory-welding-arm` — sha256·bytes 매니페스트 검증, 출처 `city_v2/city_m682_atlas_sources.json`) + 자체 제작 절차적 3D 파츠(강철 판/안전 띠·갠트리·스캐너 아치·상태등·CCTV 폴·작업등·다관절 로봇팔·유리 캡슐).
- **오버레이 아틀라스**: `city_v2/src/city_m682_atlas.webp`(768×1280, 16셀) —  같은 키는 OVERLAY 가 우선하고, 오버레이에 없는 키(타 구역·작업자·데코)는 기존 `m671_city_atlas.webp` 그대로. 오버레이 로드 실패(`overlayErr`) 시에만 m671 로 폴백. `meta.models` 에 **`casual-models/workshop` 0건**.
- **애니메이션**(`IND_ANIM`): 조립 라인·로봇 암실·풀오토 = 로봇팔 4프레임 스윙(레벨에 따라 가속), AI 검수실 = 시안 스캔 라인 상→하 스윕(4프레임). 건설 모달 썸네일도 오버레이 아틀라스 배경 사용.
- **QA 훅 추가**: `spriteMap(zi)`(공정실별 spr·anim·overlay·frames), `atlasInfo()`(base/overlay 셀 수·모델·키), `counters()` 에 `overlayReady/overlayErr/overlayDrawn`, `sprSeen()`(그려진 스프라이트 키 집계), `resetCounters()`.

## M6.8.1 — Factory 타이쿤 레퍼런스 3축 (`city_m680.js` → BUILD=M6.8.1)

1. **생산 라인별 「생산 제품 교체」 — 대기 지옥 없는 즉시 교체**
   - 공정실 상세 모달에 `[🔄 생산 제품 교체]` 섹션. 구역 테마별 티어: 🤖 로봇공장 4단계(장난감 모듈 ×1.0 → 센서 키트 ×1.8/15,000 → 가정용 미니봇 ×3.0/50,000 → 프리미엄 AI 로봇 ×5.0/150,000), 💻 소프트(미니 앱 ×1.0 → 클라우드 ×2.0/20,000 → AI 모델 ×3.5/60,000), 🚢 무역(소포 ×1.0 → 컨테이너 ×2.0/25,000 → 대형 선적 ×3.5/75,000), 🎮 게임(인디 게임 ×1.0 → 모바일 게임 ×2.0/30,000 → AAA 타이틀 ×3.5/90,000), 🏦 은행(적금 ×1.0 → 펀드 ×2.0/35,000 → 프라이빗뱅킹 ×3.5/120,000).
   - 교체비만 내면 **즉시(대기 0, 2초 연출)** 교체: 수입 배수·`분당 생산량(약 +OO원/분)` 통계·티어 카드별 `▲ 현재보다 +△△원/분`·HUD `원/분`이 바로 오르고, 대기·작업 중인 상자와 컨베이어 링크 롤러 색이 즉시 바뀐다. 교체 중에도 다른 라인은 계속 돈다.
2. **컨베이어 흐름 + 출고 창고(버퍼) & 대량 트럭 정산**
   - 복도 타일이 굴러가는 롤러 컨베이어가 되고, 공정실 문↔복도 사이에 티어 색 롤러 컨베이어 라인이 놓인다. 완성 박스는 티어별 색·크기·엠블렘·반짝임(글리프)을 가진 상자로 흐른다.
   - 도크 타일은 **출고 창고** 건물 + 적재 박스 더미 + 게이지(`🏭 n/cap`, 기본 0/20, 확장 +10칸 · 30,000×1.8^(lv-1), 최고 Lv.5)로 강화. 하단 도크에 `🏭 출고 창고 [게이지] n/cap` + 원터치 `[🚚 지금 출고 +OO원]` 바 추가.
   - 완성 박스는 창고에 적재되고, **80%↑ 노랑 `🚚 출고하세요!` → 만적(100%) 빨강 `만적! 지금 출고!`** 배지가 뜬다. 만적이면 박스가 도크 앞에서 대기(hold). `지금 출고`로 한꺼번에 정산하면 잔액↑ · 재고 0 · 트럭이 복도를 달려 나가며 돈 링·코인 버스트 + `🚚 +OO원` 팝업. **75초마다 자동 트럭**도 안전망으로 출발.
   - 도크 탭(또는 창고 바) → 창고 모달: 적재량/적재 가치/자동 트럭 카운트다운/창고 레벨/용량 확장.
3. **자동화할수록 빨라지는 고속 가동 체감**
   - 컨베이어 벨트 속도 = 1 + (미니로봇 0.045·전담 엔지니어 0.07) + 평균 티어 0.06 + 평균 레벨 0.03 배(박스 이동·롤러 애니메이션 동시 가속). 공정실 스파크 수·속도·글로우는 작업자·로봇·엔지니어·레벨·티어에 반응하고, 업그레이드 순간에도 티어 교체와 같은 2초 링 연출이 돈다.

## 호텔 엔진에서 재사용한 것 (읽기 전용 · 복사/적응, 원본 무수정)

| 호텔 원본 | city_v2 재사용 내용 |
|---|---|
| `m2_parts/m3_view.js` | 2:1 아이소 투영(`project/unproject`, `el=0.733038`, `SQ=0.7071`, `PPU_MIN 22 ~ PPU_MAX 110`), 카메라 lerp·`centerCamera`·`zoomStep`, 포인터 팬/핀치줌/휠줌/탭 판정 |
| `m2_parts/m61_floors.js` | 우측 층 레일(1F~5F) → **1구역~5구역 레일**로 교체, 잠금 게이트·구역 전환 UX |
| `m2_parts/m63_simple_ux.js` | 빈 슬롯(＋) 원터치 건설 + 슬롯/시설 탭 카드(바텀시트) 모달 UX |
| `m2_parts/m67_city_branch.js` | `m671_city_atlas.webp` 3D 스프라이트(로봇암·갠트리·트로피 회전 프레임), `m671_alive_atlas.webp` 작업자 8방향×4프레임 보행, 도심 야경 배경, 10배 스케일 경제 상수 |

새로 작성: 작업 토큰 파이프라인(생성 → 대기열 → 공정 처리 → 다음 공정 → 출고 창고 적재 → 출고 정산), 작업자/로봇 AI(BFS 통로 이동·가동률 기반 배치/재배치), 대기열 병목 말풍선, 제품 티어·창고·자동 트럭·컨베이어 렌더, `city.v1.*` 세이브 격리.

## 게임 내용

- **격자 16×12 · 아이소메트릭**. 1구역 시작: 메인 작업 통로 9칸 + 출고 창고 + 조립 라인 1호기 Lv.1 + 작업자 1 + 미니로봇 1, 시작 자금 100,000원.
- **슬롯 탭 UX**: 파란 `＋` = 복도 연장(300원) · 골드 `＋` = 공정실(2×2) 슬롯 → 건설 모달. 공정실 탭 → 상세 모달(레벨·대기열·처리 속도·수입·분당 생산량·생산 제품 교체·업그레이드 `cost×1.6^(lv-1)` 최고 Lv.5).
- **5구역 + 공정실 16종**: 1구역 🤖 뚝딱 로봇공장(해금 없음): 조립 라인 20,000 · 로봇 암실 45,000 · AI 검수실 90,000 · 풀오토 라인 180,000 / 2구역 💻 반짝 소프트(50,000): 앱 개발룸 30,000 · 서버실 60,000 · AI 연구실 120,000 / 3구역 🚢 물결 무역(80,000): 화물 창고 35,000 · 컨테이너 야적장 70,000 · 수출 통관실 140,000 / 4구역 🎮 두근 게임회사(120,000): 스튜디오 40,000 · 아케이드 룸 80,000 · e스포츠 아레나 160,000 / 5구역 🏦 통통 은행(200,000): 입출금 창구 50,000 · 철제 금고실 120,000 · 투자 본부 250,000.
- **고용**: 안전모 작업자 8,000 · 미니로봇 15,000 · 전담 엔지니어 30,000(작업력 ×1.4 + 구역 전체 +12%/명).
- **작업 토큰 & 병목**: 공정실 순서대로 토큰이 라인을 통과. 대기열 3건↑ 노랑 `⏳`, 6건↑ 빨강 `😱 병목!`. 고용/업그레이드/지금 출고로 해소.
- **세이브**: `city.v1.state` / `city.v1.rejected_raw` 두 키만 사용. `saveVersion: 1` 유지 — 방 `tier`·구역 `wh{lv,n,val,autoT}` 필드 추가, **M6.8.0 구 세이브는 기본 티어 0·창고 0/20 으로 자동 보정**. 외국 세이브(호텔 등)는 거부 + 원본 보존.
- **QA 훅**: `window.__CITY680__` (= `__CITY681__`): state/slotList/slotScreen/roomScreen/roomInfo/whInfo/whScreen/tiers/switchTier/shipWhNow/upgradeWh/openWhModal/openRoomModal/wh… + `debugSetCash/debugSetWh/debugSetAutoT/debugSpawnBurst`.

## QA 결과 (2026-12-31 · `--disable-webgl --disable-webgl2 --disable-3d-apis`)

### `qa_m682.py` — S0~S4 ALL PASS (`qa/m682_qa_report.json`)
- **S0 정적/픽셀 PASS**: BUILD=M6.8.2 · dist 489,142B(<1.2MB) · 오버레이 data URI 주입(3종 webp) · 오버레이 16키 · `models` 5종 전부 `wave*` OpenAssets CC0 1.0(**`casual-models/workshop` 0건**) · sources sha256=atlas 실제값 · 로봇공장 4종이 전부 오버레이 키 + `anim` · `robot_line` 은퇴 · **아틀라스 픽셀 히스토그램 교집합(옛 과자집 셀 대비)**: robot_workshop **0.285** · robot_arm 0.228 · robot_inspect 0.159 · robot_auto 0.239 (동일 그림=1.0 → 전부 과자집 아님) · 4프레임 변화량 1642/2354/215/2261 px · 호텔 산출물·m671 아틀라스 빌드 전후 md5 무변경 · dist 결정적 동일.
- **S1 부팅 PASS**: 콘솔 에러 0 · `atlasReady`/`aliveReady`/`overlayReady` true · atlas/alive/overlayErr 0 · base 38셀 + overlay 16셀 · `overlayDrawn` 77>0 · `spriteMap(0)` 4종 전부 `overlay`·`baseOverlayKey`·`overlayAllFrames` true · 조립 라인이 오버레이로 그려지고 `base:robot_workshop`/`base:robot_auto`(과자집) **0회** · 캔버스 애니메이션 · visible 오버레이 키 `robot_workshop`·`robot_workshop_1`.
- **S2 4종 건설 + 스크린샷 PASS**: `로봇 암실`(3,4)·`조립 라인 1호기`(5,4, 기본)·`AI 검수실`(7,4)·`풀오토 라인`(9,4) 4종을 한 화면에 건설 → 카메라 `setCam({gx:7.25,gz:4.75,ppu:47})` · `overlayDrawn` 76 · 그려진 키 `robot_arm_*`·`robot_workshop_*`·`robot_inspect_*`·`robot_auto*` (과자집 키 0회) · 콘솔 에러 0 · 스크린샷 `screenshots/m682_real_industrial_factory.png`(768×1648, 4종 라벨 모두 표기·과자집 0개).
- **S3 건설 모달 PASS**: 빈 자리 탭 → 카드 4장(조립 라인·로봇 암실·AI 검수실·풀오토 라인) 썸네일 4장 전부 `data:image/webp`(오버레이 아틀라스) 배경 · background-size 216px.
- **S4 세이브/레이아웃 PASS**: reload 후 4종·배치 보존 · 오버레이 재로드(overlayDrawn 164) · 384×824 겹침 0건 · 뷰포트 637px · 공정실 모달 `⚙️ 조립 라인 — 뚝딱 로봇공장`·티어 카드 4장 · 콘솔 에러 0.

### `qa_m681.py` 회귀 — S0~S4 ALL PASS (`qa/m681_qa_report.json`)
- M6.8.2 빌드 기준으로 재실행: 변경점은 `BUILD` 가 `build_city.py`의 현재 빌드를 따라가는 것 하나(QA 스크립트만, 게임 로직 무점).
- 결과: S0 정적 PASS(489,142B) · S1 부팅·티어0 박스 이동·창고 적재·자동 트럭 PASS · S2 티어 교체 0.119초·×1.8·HUD 11,250→20,250 PASS · S3 창고 16/20→20/20·원터치 +132,000원 정산·확장 20→30 PASS · S4 reload/구세이브·레이아웃 PASS. (m681_* 스크린샷은 M6.8.2 산업 설비 화면으로 재생성됨)

### `qa_m680.py` 회귀 — S0~S4 ALL PASS (`qa/m680_qa_report.json`)
- M6.8.2 빌드 기준 재실행: S1 첫 출고 76.2초(20건·+109,000원) · S2 maxQueue 3 → 고용 후 1 · S3 reload/호텔 세이브 거부/saveVersion 거부 · S4 겹침 0 · 콘솔 에러 0. (m680_*.png 스크린샷은 M6.8.2 화면으로 재생성됨)

### (참고) M6.8.1 시점 기록

### `qa_m681.py` — S0~S4 ALL PASS (`qa/m681_qa_report.json`) — M6.8.1 시점
- **S0 정적 PASS**: BUILD=M6.8.1 · 구역별 티어 16종 명칭·배수·비용 · 창고/원터치 출고 토큰 · `city.v1.*` 전용 · `build_city.py` 재실행 전후 호텔 산출물 md5 무변경(빌드 격리)·dist 결정적 동일 · 369,795B(<1.2MB).
- **S1 부팅 PASS**: 콘솔 에러 0 · 아틀라스/얼라이브 로드 · 초기 rooms 1/corridor 9/staff 2 · 티어 0 박스가 컨베이어를 실제 이동(Δ1.08타일/0.45초) · 창고 적재 whN 2·whVal 900(잔액 불변) · 자동 트럭 출고(출고 2건 · +900원 → 100,900원).
- **S2 티어 교체 PASS**: 공정실 탭 → `생산 제품 교체` 카드 4장(로봇공장) → 티어 0→1 **0.114초** 만에 반영(대기 없음) · 수입 450→810원/건(×1.8) · HUD 원/분 11,250→20,250(×1.8) · 잔액 -15,000 · 모달 `✅ 생산 중` 이동·`분당 생산량 약 +20,250원/분`·`▲ 현재보다 +13,500원/분` 표기 · 대기/작업 상자 tier 1 즉시 변경 · 잔액 부족(1,000원) 시 tier 3 교체 거부 · 스크린샷 `m681_product_tier_switch_modal.png`.
- **S3 출고 창고 PASS**: 2번째 공정실(로봇 암실) + 직원 4명(엔지니어1·로봇3) → 벨트 1.045→1.25, 티어 2·3 교체(-200,000) 후 1.40 · 20박스 투입 → 창고 16/20(`wh-bar warn has`, 노랑 `🚚 출고하세요!`) 스크린샷 → 만적 20/20(`warn bad`, 빨강) + 도크 대기 hold 1 · `[🚚 지금 출고 +105,600원]` → +132,000원 정산(잔액 680,000→812,000) · 출고 20건 · 재고 0 리셋 · 트럭/버스트 이펙트 · 대기 박스 재적재 · 도크 탭 창고 모달 → 확장 20→30칸(-30,000) · 자동 트럭 출고 확인.
- **S4 세이브/레이아웃 PASS**: reload 후 티어 1(수입 810)·창고 Lv.2/30칸·잔액 보존 · M6.8.0 구 세이브(티어·창고 필드 없음) 로드 시 거부 없이 tier 0(495원/건)·wh 0/20 보정 후 정상 적재 · 384×824 겹침 0건(HUD·도크·레일·창고 바·시트) · 뷰포트 637px · 티어 카드 4장·창고 버튼 2개 경계 이탈 0 · 콘솔 에러 0.
- 참고: 동시 진행 중인 M6.7.2 호텔 작업이 `mini-apps/hotel-tycoon/index.html`을 재배포해 md5가 M6.8.0 기준값(`004ee311…`)에서 바뀌었다 → 빌드 전후 md5 무변경(격리)으로 city_v2 무관 확인.

### `qa_m680.py` 회귀 — S0~S4 ALL PASS (`qa/m680_qa_report.json`) — M6.8.1 시점
- 변경점 2가지만 반영: ① `build_tag` 가 `build_city.py`의 현재 BUILD를 따라감 ② 호텔 md5 가드는 외부 재배포 시 빌드 격리로 판정.
- 출고가 창고 정산 방식으로 바뀌어 S1 첫 출고 대기를 85초(만적/75초 자동 트럭)로, S2 30초 구간은 플레이어처럼 `[🚚 지금 출고]`를 눌러 정산하도록 수정.
- 결과: S1 첫 출고 76.2초(20건·+9,000원) · S2 maxQueue 3 → 고용 후 1 · S3 reload/호텔 세이브 거부/saveVersion 거부 · S4 겹침 0 · 콘솔 에러 0. (m680_*.png 스크린샷은 M6.8.1 화면으로 재생성됨)

## 범위 밖(의도적으로 안 한 것)

- 미니앱 배포·스토어 초안·1호점 코드/저장값 변경 없음(동명님 검수 후 결정).
- 호텔 1호점과의 모드 스위치/지갑 연동, 배경 수익 정산, 미니앱 업로드는 이후 과제.
