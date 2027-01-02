/* =========================================================================
 * M6.9.0 「나홀로 도시 키우기」 city_v2 — 소프트회사 프로젝트 출시 루프 · 직원 역할/드래프트
 *   - M6.9.0: 2구역 소프트회사(반짝 소프트)를 박스·트럭 납품 대신 [기획 → 개발(완성도%) → 버그 수정 → 출시 리뷰 → 판매 그래프 입금]
 *     프로젝트 출시 루프로 전환(구역 생산 타입: 로봇공장 1구역='truck' 그대로 / 소프트회사 2구역='project').
 *     소프트 전용 5역할(💻 프로그래머·🎨 디자이너·🎵 사운드·💡 기획자·🛡️ QA/마케팅) + 직원 드래프트(후보 3명 중 선택 · 리롤 · 등급).
 *     4색 개발 구슬 · 탭 버그 수정 · 출시 리뷰 4점수/별점/히트작 · 실시간 판매 그래프 · 🖥️ 서버 용량 확장.
 *     구 세이브(박스/트럭 진행)는 로드 시 1회 완성도(%)로 변환(이중 입금 0). city.v1.* 스키마 불변 · 실시간 WebGL 0.
 * M6.8.9 「나홀로 도시 키우기」 city_v2 — 수동 출고 버튼 제거 · 자동 출고 트럭 상태 바
 *   - M6.8.9: 하단 출고 바 오른쪽의 예전 수동 출고 버튼([🚚 +N원])을 완전히 제거하고,
 *     그 자리를 자동 트럭 실시간 상태 바(대기 카운트다운 → 도착 → 상차 n/4 → 출발! +N원 입금)로 정리.
 *     창고 포화(80%/100%) 병목 가이드는 수동 출고 대신 [창고 확장]·[운송직원 고용]으로 연결.
 *     자리 채용 카드의 처리 속도는 고정 %가 아니라 실제 전/후 수치(지금 70% → 100% 등)로 표시하고,
 *     잔액이 8,000원 미만이면 채용 버튼을 비활성으로 두고 부족액을 표시한다.
 * M6.8.8 「나홀로 도시 키우기」 city_v2 — 소프트회사 3석 책상 · 빈자리 탭 채용 · 착석/모니터 ON 시스템
 *   - M6.8.8: 2구역 소프트 공정실 3종(앱 개발룸·서버실·AI 연구실)에 개발 책상 자리 3개(0,1,2)를 배치.
 *     빈 자리 = 삐뚤어진 의자 + 꺼진 어두운 모니터(코드/생산 애니메이션 정지 · 은은한 ＋표시).
 *     착석 자리 = 개발자가 앉아 양손 타이핑 4프레임 + 모니터 전원 ON(코드 스크롤·터미널·빌드 바·뉴럴넷·서버 LED)
 *     + 자리 위 '개발 중' 상태 표시. 빈 책상 원터치 탭 → 그 자리 채용 카드(가격 · 결론형 효과 '처리 속도 +40%').
 *     채용 확정 → 직원이 문 앞에서 걸어와 앉음(~1.4초) → 모니터 전원 ON 플래시 + 타이핑 시작 → 처리 속도 상승.
 *     착석 인원 처리량 배율: 0명 70%(자동 유지) → 1명 100% → 2명 170% → 3명(만석) 230%(팀워크 +10% 포함).
 *     자리 ↔ 직원 1:1 · 단일 저장 커밋(차감+예약+직원 생성) · reload 복원 · 해고 즉시 OFF · 만석 연타 차단.
 *     (아틀라스: city_m688_atlas.webp · 18셀 — 베이스 3 · 빈자리 3 · 착석 4프레임×3 · 실시간 WebGL 0)
 * M6.8.7 「나홀로 도시 키우기」 city_v2 — 소프트회사 사람 비율 축소(자연스러운 실물 비율) · 출고 직전 강약 연출
 *   - M6.8.7: 소프트회사 3종(앱 개발룸·서버실·AI 연구실)의 개발자·엔지니어·연구원 캐릭터를 책상·듀얼 모니터·서버랙·GPU 타워·
 *     도크 운송/청소직원과 어울리는 크기로 축소(기존 대비 0.58~0.62배 · 앉으면 머리 높이 ≈ 모니터 상단~약간 위, 서면 랙 높이의 ~66~71%).
 *     의자 등받이·콘솔 데스크 높이·키보드/마우스 위치를 작아진 몸에 맞춰 재정렬하고 아틀라스·앵커(kbd·head·화면 4점)를 재베이크.
 *     추가: 출고 직전 2초(ready 0.55s + depart 1.85s)에 서버실 LED·AI 연구실 학습 그래프·소프트 화면이 살짝 더 선명하게 반짝이는 강약 연출.
 * M6.8.6 「나홀로 도시 키우기」 city_v2 — 소프트회사 3D 오피스 설비 · 살아 움직이는 프로그래밍 연출 · 개발자 타이핑 모션
 *   - M6.8.6: 2구역 💻 반짝 소프트 3종(앱 개발룸·서버실·AI 연구실)을 새 사전 렌더 3D 오피스 아틀라스(city_m686_atlas.webp · 3종×4프레임)로 교체.
 *     모니터/패널/보드 화면 위에 Canvas 2D 로 코드 에디터·UI 와이어프레임·빌드 진행 바·터미널 로그·네트워크 토폴로지·
 *     AI 학습 그래프·뉴럴넷·데이터 매트릭스·아키텍처 다이어그램을 살아 움직이게 그리고, 개발자 양손 타이핑(4프레임)+'톡톡' 키 이펙트+생각 말풍선.
 *     실시간 WebGL 0 · 저장 스키마(city.v1.*) 불변.
 * M6.8.5 「나홀로 도시 키우기」 city_v2 — 출고 트럭 전용 도로(직진 차선) · 캐빈 방향 그대로 진입→정차→출발
 *   - M6.8.5: 도크 서쪽 열(x = dock.x-1 .. dock.x)에 공장·복도·공정실을 1px도 침범하지 않는 1차선 아스팔트 '출고 전용 도로'를 부설.
 *     트럭은 캐빈(+z) 방향 그대로 차선을 따라 진입 → 도크 앞 정차 → 상차 → 같은 방향 직진 출발(도로 따라 화면 밖 페이드아웃).
 *     (M6.8.4 는 트럭이 +x 로 게걸음하며 복도·조립라인 위를 가로질렀고, 스프라이트가 2.15배(건물 크기)로 도크를 덮었다.)
 *     도로 타일은 computeSlots 가 영구 예약 → 복도 연장·공정실 슬롯이 그 위에 생기지 않는다. 기본 카메라는 도크+정차 트럭이 잘리지 않게 보정.
 * M6.8.4 「나홀로 도시 키우기」 city_v2 — 살아있는 공장 (호텔의 반대 개념: 자동 출고 트럭 · 3직군 모션)
 *   - M6.8.4: 출고 도크로 3D 박스트럭이 정기 도착(신호등 초록불) → 운송직원이 창고↔트럭 전용 레인을 왕복하며 박스를 실제로 상차
 *     (짐칸 적재 게이지 ld/cap) → 만차/대기 완료 → '출고 준비 완료' 도장 → 트럭 출발(먼지) → 동전 포물선 + HUD 카운트업 입금.
 *     연속 만재 시 ×N 콤보 배지 · 출고 정산은 voyage(txId) 단위로 saveNow 즉시 저장(reload 이중 입금 0건).
 *     작업자/엔지니어는 보유 공정실을 순회하며 렌치 정비(스파크·체크·로봇팔 끄덕) · 신규 운송직원·공장 청소직원 고용(기본 1명씩).
 *     청결도 시스템(벌칙 없음 · 70 이상 ✨ 반짝 공장 = 상차 속도 +15%) · 3직군 동선 분리(정비 존 / 상차 레인 / 외곽 청소 루프).
 * M6.8.3 「나홀로 도시 키우기」 city_v2 — 병목 원인별 결론형 해결 가이드 & 원터치 액션
 *   - M6.8.3: 공정실 대기열(노랑 Q_WARN=3 / 빨강 Q_BAD=6) · 출고 창고 포화(80% / 100%)를 실제 시뮬레이션 수치로 감지,
 *     원인별 한 줄 가이드 + 원터치 [작업자 고용/로봇 배치/업그레이드/창고 확장/운송직원 고용] 카드(크림·산업 톤) ·
 *     병목 칩(겹침 0px) · 설비 위 병목 배지 탭 → 가이드 · [다음 병목] 순환.
 * M6.8.2 「나홀로 도시 키우기」 city_v2 — M6.8.1 Factory 타이쿤 레퍼런스 + 로봇공장 산업용 3D 설비 교체
 *   - M6.8.2: 1구역 🤖 로봇공장 4종(조립 라인·로봇 암실·AI 검수실·풀오토 라인)을 동화풍 과자집(casual-models/workshop)
 *     대신 Three.js 오프스크린 사전 렌더 3D 산업용 설비 스프라이트(city_m682_atlas.webp · 16셀 · 4프레임 애니메이션)로 교체.
 *     아틀라스 조회는 OVERLAY(M6.8.2) → ATLAS(M6.7.1) 순. 오버레이에 없는 키는 기존 아틀라스 그대로.
 * M6.8.0 「나홀로 도시 키우기」 city_v2 — 호텔 엔진 100% 재사용 플레이어블 프로토타입
 * -------------------------------------------------------------------------
 * 호텔 1호점 엔진에서 그대로/적응 재사용한 부분:
 *   - m3_view.js  : 2:1 아이소메트릭 Canvas 2D 투영(project/unproject, el=0.733, SQ=0.7071),
 *                   카메라 팬/핀치줌/휠줌/zoomStep/centerOnTile 제스처 (PPU_MIN~PPU_MAX)
 *   - m61_floors.js: 우측 층 레일(1F~5F) → 도시 1구역~5구역 레일로 교체, 구역 전환 UX
 *   - m63_simple_ux.js: 빈 슬롯(＋) 탭 원터치 건설 + 슬롯/시설 탭 카드 모달 UX
 *   - m67_city_branch.js: m671_city_atlas.webp 3D 스프라이트 드로잉(drawSpr/thumbCss/animSprKey),
 *                   m671_alive_atlas.webp 작업자 8방향×4프레임 보행(drawAlive/aliveDir),
 *                   도심 야경 배경(별·달·스카이라인), 10배 스케일 경제 상수(2만~25만원)
 * 새로 작성: 작업 토큰 파이프라인(생성→대기→처리→다음 공정→출고), 작업자/로봇 AI, 병목 도파민,
 *            city.v1.* 세이브 네임스페이스(gameId=solo-city, saveVersion=1).
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var BUILD = 'M6.9.16';
  var GAME_ID = 'solo-city';
  var SAVE_VERSION = 1;
  var SAVE_KEY = 'city.v1.state';
  var REJECT_KEY = 'city.v1.rejected_raw';
  var KEY_PREFIX = 'city.v1.';

  /* m671_city_atlas.webp (38셀 192×320) · m671_alive_atlas.webp (136프레임) — build_city.py 가 data URI 주입 */
  var ATLAS = /*__M671_ATLAS__*/null;
  var ALIVE = /*__M671_ALIVE__*/null;
  var atlasImg = null, atlasReady = false, atlasErr = 0;
  var aliveImg = null, aliveReady = false, aliveErr = 0;
  /* M6.8.2 산업용 설비 오버레이 아틀라스 (city_m682_atlas.webp · 16셀 192×320 · 4종×4프레임) — build_city.py 가 data URI 주입.
     같은 키(robot_workshop · robot_arm · robot_arm_1..3 · robot_auto · robot_inspect ..)는 오버레이가 우선한다. */
  var OVERLAY = /*__M682_ATLAS__*/null;
  var overlayImg = null, overlayReady = false, overlayErr = 0;
  /* M6.8.4 살아있는 공장 오버레이 아틀라스 (city_m684_atlas.webp · 5종: truck·dock_leveler·crate_stack·tool_chest·mop_cart) */
  var LIVE = /*__M684_ATLAS__*/null;
  var liveImg = null, liveReady = false, liveErr = 0;
  /* M6.8.6 소프트회사 3D 오피스 오버레이 아틀라스 (city_m686_atlas.webp · 12셀: soft_pc·soft_rack·soft_tower × 4프레임) */
  var SOFT = /*__M686_ATLAS__*/null;
  var softImg = null, softReady = false, softErr = 0;
  /* M6.8.8 소프트회사 3석 책상 아틀라스 (city_m688_atlas.webp · 18셀: 베이스 3 · 빈자리 3 · 착석 4프레임×3) */
  var SOFT8 = /*__M688_ATLAS__*/null;
  var soft8Img = null, soft8Ready = false, soft8Err = 0;
  var INDUSTRY = /*__M691_ATLAS__*/null;
  var industryImg = null, industryReady = false, industryErr = 0, industryDrawn = 0;
  var MATERIALS=/*__M695_MATERIALS__*/null,materialImg=null,materialReady=false,materialDrawn=0;
  var HUMANS=/*__M698_HUMANS__*/null,humanImg=null,humanReady=false,humanDrawn=0;
  /* M6.9.16 실내(사무실·회의실·탕비실·휴게실·은행) 셀 아틀라스 — build_city.py 가 data URI 주입 */
  var ROOMS=/*__M6916_ROOMS__*/null,roomsImg=null,roomsReady=false,roomsErr=0,roomsDrawn=0;

  /* 호텔 m3_view.js 와 동일한 아이소 각도 상수 (el = 0.733038 rad = 42°) */
  var EL = 0.7330382858376184, SQ = 0.70710678;
  var SEL = Math.sin(EL), CEL = Math.cos(EL);
  var PPU_MIN = 22, PPU_MAX = 110, PPU_BASE = 46;

  var COLS = 16, ROWS = 12;
  var START_CASH = 100000;
  var CORRIDOR_COST = 300;
  var SPAWN_EVERY = 3.2;
  var MAX_TOKENS = 24;
  var Q_WARN = 3, Q_BAD = 6;
  var MAX_LV = 5;
  var WALL_H = 0.55;
  var TOKEN_SPD = 2.3;
  var STAFF_SPD = 2.9;
  /* M6.8.1 Factory 레퍼런스 — 출고 창고(버퍼) · 자동 트럭 · 제품 티어 교체 */
  var WH_BASE_CAP = 20, WH_CAP_STEP = 10, WH_MAX_LV = 5, WH_UP_COST = 30000;
  var AUTO_TRUCK_EVERY = 16.0;   /* M6.8.4: 다음 출고 트럭 도착까지(정기 도착 주기 · GPT #617 12~20초) — 만차 전이라도 창고 재고를 실어 나간다 */
  /* M6.8.4 살아있는 공장 — 자동 출고 트럭 사이클 · 3직군 · 청결도 */
  var TRUCK_CAP = 4;             /* 짐칸 박스 칸 (GPT #617 4박스 내외) */
  /* M6.8.5 출고 전용 도로 — 도크 서쪽 열(x = dock.x-1 .. dock.x)을 +z(화면 왼쪽 아래)로 직진하는 1차선.
     트럭은 차선 위에서만 달리고(공장·복도·공정실 타일 침범 0), 캐빈(+z) 방향 그대로 진입→정차→출발한다. */
  var ROAD_W = 0.92;                 /* 차선 폭(타일) */
  var TRUCK_SCALE = 0.95;            /* 트럭 스프라이트 배율(tileW 대비) — M6.8.4 2.15 는 건물만 해 도크·복도를 덮었다 */
  var TRUCK_HW = 0.34, TRUCK_HL = 0.49;   /* 트럭 몸체 반폭(x)·반길이(z) — 침범 0 검증용 월드 풋프린트 */
  var TRUCK_AX = -0.281, TRUCK_AZ = 0.052; /* 앵커 보정(×TRUCK_SCALE) — 스프라이트 지면 중심 = 앵커 + (0.281, −0.052) */
  var TRUCK_PARK_Z = 7.30;           /* 도크 남서 모서리 앞 정차 지점(트럭 중심 z) */
  var TRUCK_ENTER_Z = 0.85;          /* 차선 북단 진입 시작 z */
  var TRUCK_EXIT_Z = 11.2;           /* 차선 남단 출발 종점 z (화면 밖) */
  var TRUCK_ARRIVE_T = 1.55, TRUCK_READY_T = 0.55, TRUCK_DEPART_T = 1.85;
  var TRUCK_EMPTY_WAIT = 1.35;   /* 창고가 비면 마지막 박스 뒤 이만큼 기다렸다 출발 */
  var TRUCK_LOAD_MAX_WAIT = 10.0;   /* 재고 부족 시 최대 10초 대기 후 부분 출고 */
  var COURIER_CARRY_SPD = 1.25, COURIER_EMPTY_SPD = 2.0, COURIER_PACE_SPD = 0.7;   /* 박스당 약 1.5초 상차(왕복 포함) */
  var CLEANER_SPD = 1.75;
  var CLEAN_MAX = 100, CLEAN_BUFF = 70, DIRT_EVERY = 5.0, DIRT_LOSS = 3, CLEAN_GAIN = 6, DUST_N = 6;
  /* ======================================================================
   * M6.9.16 — 동명님 손그림 평면도(#20166·#20177·#20196) 반영
   *  - 소프트(2)·게임(4): 복도 없는 3×3 맞붙은 오픈 오피스 + 하단 가로 긴 유리 회의실
   *    좌상 사무실(기본 데스크) · 중우 탕비실 · 좌하 휴게실 · 확장 6칸(같은 셀 슬롯)
   *  - 은행(5): 왼쪽 세로 긴 창구(손님 대기 줄 + 창구 데스크) + 오른쪽 VIP·예금상담·대출/카드 상담 3칸
   *  - 1구역 로봇공장: 기존 컨베이어 라인 + 출고 전용 도로 그대로 유지
   *  - 구 세이브 호환: 저장 스키마(city.v1.*) 불변 · layout()가 없는 구 저장은 기본 배치로 자동 보정
   * ====================================================================== */
  var LAYOUT_VERSION = 2;
  function officeLayout() {
    /* 격자 원점 (0,0)~(7,7) 3×3(각 2×2 타일) + 하단 회의실 y=8..10 (6×2.x) */
    return {
      office:  { bx: 0, by: 0 }, pantry: { bx: 4, by: 0 }, lounge: { bx: 0, by: 4 },
      meeting: { bx: 0, by: 8, w: 6, h: 2.6 },
      grid: [[0,0],[2,0],[4,0],[0,2],[2,2],[4,2],[0,4],[2,4],[4,4]]
    };
  }
  function bankLayout() {
    return {
      counter: { bx: 0, by: 0, w: 2, h: 8 },        /* 왼쪽 세로 긴 창구 */
      consult: [ { id: 'vip',    bx: 4, by: 0 }, { id: 'deposit', bx: 4, by: 4 }, { id: 'loan', bx: 4, by: 6 } ],
      bank:    { bx: 0, by: 0, w: 6, h: 8 }
    };
  }
  /* 3×3+회의실을 쓰는 구역 (로봇공장 제외 · 무역은 항만 마당 유지) */
  function isOfficeZone(zi) { return zi === SOFT_ZONE || zi === 3; }
  function isBankZone(zi) { return zi === 4; }
  var BUFF_LOAD_MUL = 1.15;      /* ✨ 반짝 공장 — 상차 속도 +15% */
  var TIER_FX_MS = 2000;
  var WH_WARN_FRAC = 0.8;
  var WH_FULL_FRAC = 0.999;

  /* ======================================================================
   * 1) 도시 데이터 테이블 (뮤즈 #602 · 기획 #17024 10배 스케일)
   * ====================================================================== */
  var ZONES = [
    { key: 'robot', no: 1, name: '뚝딱 로봇공장', rail: '로봇공장', emoji: '🤖', color: '#ff9d5c',
      sky: ['#160f06', '#2a1a0a', '#120c06'], floor: '#4a3a2c', unlock: null,
      facs: [
        { id: 'line',    name: '조립 라인',    cost: 20000,  proc: 2.4, per: 450,  spr: 'robot_workshop', anim: 'robot_workshop', desc: '꾸준한 조립 생산' },
        { id: 'arm',     name: '로봇 암실',    cost: 45000,  proc: 2.6, per: 1050, spr: 'robot_arm', anim: 'robot_arm', desc: '정밀 로봇 암 용접' },
        { id: 'inspect', name: 'AI 검수실',    cost: 90000,  proc: 3.4, per: 2200, spr: 'robot_inspect', anim: 'robot_inspect', desc: 'AI 품질 검수 라인' },
        { id: 'auto',    name: '풀오토 라인',  cost: 180000, proc: 4.0, per: 4800, spr: 'robot_auto', anim: 'robot_auto', auto: true, desc: '작업자 없이도 풀가동' }
      ] },
    { key: 'soft', no: 2, name: '반짝 소프트', rail: '소프트', emoji: '💻', color: '#7aa8ff',
      sky: ['#0a1230', '#16234d', '#0c1430'], floor: '#2c3a5a', unlock: 50000,
      facs: [
        { id: 'app',    name: '앱 개발룸',   cost: 30000,  proc: 2.4, per: 620,  spr: 'soft_pc', desc: '성장형 앱 개발' },
        { id: 'server', name: '서버실',      cost: 60000,  proc: 3.0, per: 1400, spr: 'soft_rack', desc: '24시간 서버 가동' },
        { id: 'ailab',  name: 'AI 연구실',   cost: 120000, proc: 3.6, per: 3000, spr: 'soft_tower', desc: '차세대 AI 학습' }
      ] },
    { key: 'trade', no: 3, name: '물결 무역', rail: '무역', emoji: '🚢', color: '#4fc3e8',
      sky: ['#04202e', '#0b3550', '#051a28'], floor: '#26414a', unlock: 80000,
      facs: [
        { id: 'cargo',   name: '화물 창고',     cost: 35000,  proc: 2.6, per: 850,  spr: 'trade_cargo', desc: '부두 화물 집하' },
        { id: 'yard',    name: '컨테이너 야적장', cost: 70000,  proc: 3.2, per: 1900, spr: 'trade_container_red', desc: '컨테이너 선적 대기' },
        { id: 'customs', name: '수출 통관실',   cost: 140000, proc: 3.8, per: 4200, spr: 'trade_gantry', anim: 'trade_gantry', desc: '통관·서류 검수 후 확정 운송료' }
      ] },
    { key: 'game', no: 4, name: '두근 게임회사', rail: '게임', emoji: '🎮', color: '#c08cff',
      sky: ['#190a2c', '#2b144d', '#150926'], floor: '#3c2c5a', unlock: 120000,
      facs: [
        { id: 'studio',  name: '게임 개발실',    cost: 40000,  proc: 2.4, per: 1000, spr: 'game_cabinet', desc: '실제 개발 작업→신작 출시→디지털 판매' },
        { id: 'arcade',  name: '아케이드 룸',   cost: 80000,  proc: 3.2, per: 2300, spr: 'game_arch', desc: '플레이테스트로 신작 품질 향상 및 이용료' },
        { id: 'esports', name: 'e스포츠 아레나', cost: 160000, proc: 4.0, per: 5200, spr: 'game_trophy', anim: 'game_trophy', desc: '대회 이용료 및 신작 홍보' }
      ] },
    { key: 'bank', no: 5, name: '통통 은행', rail: '은행', emoji: '🏦', color: '#ffd35c',
      sky: ['#0b1226', '#1b2442', '#0a0f1e'], floor: '#4a4426', unlock: 200000,
      facs: [
        { id: 'window', name: '입출금 창구', cost: 50000,  proc: 2.6, per: 1500, spr: 'bank_hall', desc: '도시민 금융 업무·서비스 수수료' },
        { id: 'vault',  name: '철제 금고실', cost: 120000, proc: 3.2, per: 3500, spr: 'bank_vault', desc: '보관·금고 관리 서비스 수수료' },
        { id: 'invest', name: '대출·투자 본부', cost: 250000, proc: 4.0, per: 8000, spr: 'bank_exchange', desc: '가상 고객 예금 일부 운용 · 순이자 수익' }
      ] }
  ];

  /* 도시별 실제 작업 경로·표시. 기존 저장·원장 경로는 동일한 1회 정산으로 유지한다. */
  var WORKFLOW = {
    0: { queue:'출고 창고', unit:'박스', done:'출고', symbol:'🚚', courier:'운송직원', detail:'품질 검수한 제품을 창고로 보내고 차량 상차·납품 후 대금을 받아요.' },
    2: { queue:'화물 집하장', unit:'화물', done:'수출', symbol:'🚢', courier:'하역직원', detail:'검수·통관한 화물을 집하하고 항공 또는 선박에 싣습니다. 선적이 완료될 때 확정 운송료만 정산합니다.' },
    3: { queue:'플레이 대기실', unit:'이용권', done:'이용', symbol:'🎮', courier:'운영직원', detail:'개발실에서 신작을 만들고 시연·대회로 품질과 홍보를 높입니다. 이용 종료 시 서비스와 게임 판매를 분리 정산합니다.' },
    4: { queue:'금융 업무 접수대', unit:'거래', done:'업무', symbol:'🏦', courier:'정산직원', detail:'창구·금고 업무 수수료 및 가상 순이자를 정산합니다. 고객 예금 원금은 회사 현금과 별개입니다.' }
  };
  function workflow(zi) { return WORKFLOW[zi] || WORKFLOW[0]; }
  function tradeMode(z) { var max = 0; for (var i=0;i<z.rooms.length;i++) max=Math.max(max,z.rooms[i].tier||0); return max>=1?'sea':'air'; }
  function shippingMode(zi,z) { return zi===2 ? ((z.truck&&z.truck.mode)||tradeMode(z)) : (zi===3?'service':zi===4?'finance':'road'); }
  function settlementParts(zi,z,gross){
    var rate=zi===2?(shippingMode(zi,z)==='air'?.22:.12):zi===3?.10:zi===4?.08:0;
    var g=Math.max(0,Math.round(gross||0)), cost=Math.min(g,Math.round(g*rate));
    return {gross:g,cost:cost,net:g-cost};
  }
  function serviceTime(zi,z,base) { return zi===2 ? base*(shippingMode(zi,z)==='air'?0.82:1.25) : base; }
  var STAFF_KINDS = {
    worker:   { id: 'worker',   name: '안전모 작업자', cost: 8000,  power: 1.0, frame: 'wy', role: 'work', desc: '통로를 걸어 공정실을 돕고, 한가하면 공정실을 순회 정비합니다' },
    robot:    { id: 'robot',    name: '미니로봇',      cost: 15000, power: 1.0, spr: 'robot_bot', role: 'work', desc: '빠르게 대기열을 처리합니다' },
    engineer: { id: 'engineer', name: '전담 엔지니어', cost: 30000, power: 1.4, frame: 'wo', role: 'work', desc: '작업 효율 +40% · 병목 해소 · 순회 정비' },
    courier:  { id: 'courier',  name: '운송직원',      cost: 10000, power: 0,   frame: 'wo', role: 'load',  desc: '창고 ↔ 출고 트럭 전용 레인에서 박스를 싣습니다' },
    cleaner:  { id: 'cleaner',  name: '공장 청소직원', cost: 7000,  power: 0,   frame: 'wy', role: 'clean', desc: '공장 외곽 구석을 돌며 먼지를 닦아 ✨ 반짝 공장 버프' }
  };
  var STAFF_ORDER = ['worker', 'robot', 'engineer', 'courier', 'cleaner'];
  var CREW_KINDS = { courier: 1, cleaner: 1 };

  /* 구역별 생산 제품 티어 (Factory 회사 타이쿤 레퍼런스 — 대기 없이 즉시 교체 · 수익 배수) */
  var TIERS = {
    robot: [
      { name: '장난감 모듈',      mul: 1.0, cost: 0,      color: '#9fb0c8', glyph: '🔩', desc: '기본 조립 모듈' },
      { name: '센서 키트',        mul: 1.8, cost: 15000,  color: '#4fc3e8', glyph: '📡', desc: '정밀 센서 묶음' },
      { name: '가정용 미니봇',    mul: 3.0, cost: 50000,  color: '#ffd35c', glyph: '🤖', desc: '인기 가정용 로봇' },
      { name: '프리미엄 AI 로봇', mul: 5.0, cost: 150000, color: '#ff6bd6', glyph: '🦾', desc: '최상위 AI 로봇' }
    ],
    soft: [
      { name: '미니 앱',   mul: 1.0, cost: 0,     color: '#9fb0c8', glyph: '📱', desc: '가벼운 유틸 앱' },
      { name: '클라우드',  mul: 2.0, cost: 20000, color: '#4fc3e8', glyph: '☁️', desc: '구독형 클라우드 서비스' },
      { name: 'AI 모델',   mul: 3.5, cost: 60000, color: '#ff6bd6', glyph: '🧠', desc: '차세대 AI 모델' }
    ],
    trade: [
      { name: '소포',       mul: 1.0, cost: 0,     color: '#9fb0c8', glyph: '📦', desc: '동네 소포 배송' },
      { name: '컨테이너',   mul: 2.0, cost: 25000, color: '#4fc3e8', glyph: '🚛', desc: '컨테이너 단위 선적' },
      { name: '대형 선적',  mul: 3.5, cost: 75000, color: '#ffd35c', glyph: '🚢', desc: '대형 화물선 수출' }
    ],
    game: [
      { name: '인디 게임',   mul: 1.0, cost: 0,     color: '#9fb0c8', glyph: '🕹️', desc: '소규모 인디 게임' },
      { name: '모바일 게임', mul: 2.0, cost: 30000, color: '#4fc3e8', glyph: '📲', desc: '구독형 모바일 게임' },
      { name: 'AAA 타이틀',  mul: 3.5, cost: 90000, color: '#ffd35c', glyph: '🏆', desc: '대형 AAA 출시' }
    ],
    bank: [
      { name: '적금',           mul: 1.0, cost: 0,      color: '#9fb0c8', glyph: '🪙', desc: '도시민 적금 상품' },
      { name: '펀드',           mul: 2.0, cost: 35000,  color: '#4fc3e8', glyph: '📈', desc: '수익형 펀드 상품' },
      { name: '프라이빗뱅킹',   mul: 3.5, cost: 120000, color: '#ffd35c', glyph: '💎', desc: '고액 자산가 전용' }
    ]
  };
  function tiersOf(zi) { var zc = ZONES[zi]; return (zc && TIERS[zc.key]) ? TIERS[zc.key] : TIERS.robot; }
  function tierOf(zi, r) { var T = tiersOf(zi); return T[clamp(Math.round(Number(r && r.tier) || 0), 0, T.length - 1)]; }
  function tierIndex(zi, r) { var T = tiersOf(zi); return clamp(Math.round(Number(r && r.tier) || 0), 0, T.length - 1); }
  function defaultWh() { return { lv: 1, n: 0, val: 0, autoT: AUTO_TRUCK_EVERY, contractN:0 }; }
  function whCapOf(z) { var lv = (z && z.wh) ? clamp(Math.round(Number(z.wh.lv) || 1), 1, WH_MAX_LV) : 1; return WH_BASE_CAP + (lv - 1) * WH_CAP_STEP; }
  function whUpCost(z) { var lv = (z && z.wh) ? clamp(Math.round(Number(z.wh.lv) || 1), 1, WH_MAX_LV) : 1; return Math.round(WH_UP_COST * Math.pow(1.8, lv - 1)); }

  function facDef(zi, defId) {
    var facs = ZONES[zi] && ZONES[zi].facs;
    if (!facs) return null;
    for (var i = 0; i < facs.length; i++) if (facs[i].id === defId) return facs[i];
    return null;
  }
  function roomDef(zi, room) { return facDef(zi, room.defId); }

  /* ======================================================================
   * 2) 유틸 (호텔 m67 유틸 계승)
   * ====================================================================== */
  function $(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function fmt(n) { n = Math.round(Number(n) || 0); return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function esc(v) { return String(v === null || v === undefined ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function nowMs() { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); }
  function hexA(hex, a) {
    try {
      var h = String(hex || '#ffffff').replace('#', '');
      if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
      var n = parseInt(h, 16);
      return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
    } catch (e) { return 'rgba(255,255,255,' + a + ')'; }
  }
  function tkey(x, y) { return x + ',' + y; }

  var diag = { build: BUILD, errors: [], rejected: false, rejectReason: '', sprites: 0, frames: 0, overlaySprites: 0, liveSprites: 0 };
  try {
    window.addEventListener('error', function (ev) {
      try { diag.errors.push(String((ev && ev.message) || 'error').slice(0, 180)); } catch (e) {}
    });
    window.addEventListener('unhandledrejection', function (ev) {
      try { diag.errors.push('rejection: ' + String((ev && ev.reason && (ev.reason.message || ev.reason)) || '?').slice(0, 160)); } catch (e) {}
    });
  } catch (e) {}

  var toastTimer = 0;
  function toast(msg) {
    var el = $('toast'); if (!el) return;
    el.textContent = msg; el.hidden = false;
    try { clearTimeout(toastTimer); } catch (e) {}
    toastTimer = setTimeout(function () { el.hidden = true; }, 2200);
  }
  function sfx(name) { try { if (window.AudioFX && AudioFX.play) AudioFX.play(name); } catch (e) {} }

  /* ======================================================================
   * 3) 상태 · 세이브 (city.v1.* 네임스페이스 완전 분리 · gameId=solo-city)
   * ====================================================================== */
  var state = null;
  var holdSave = false;     /* 거부된 외부 세이브 원본 보호: 사용자 액션 전까지 city.v1.state 덮어쓰기 금지 */
  var slotsDirty = true;
  var slotsCache = null;
  var watching=false, watchCamera=null, saveWarnAt=0,storageUncertain=false;
  function saveFaultMsg(){return storageUncertain?'저장 상태를 확인할 수 없어요. 게임을 다시 열어 주세요.':'저장 실패 · 비용/입금은 반영하지 않았습니다';}
  function warnSave(){var now=nowMs();if(now-saveWarnAt>2000){saveWarnAt=now;toast(saveFaultMsg());}}
  function newsList(o){if(!o.news||!Array.isArray(o.news))o.news=[];if(!o.newsSeen||typeof o.newsSeen!=='object')o.newsSeen={};return o.news;}
  function headline(id,title,detail){
    if(!state)return false;var news=newsList(state);
    if(state.newsSeen[id])return false;
    state.newsSeen[id]=true;news.unshift({id:id,title:String(title).slice(0,70),detail:String(detail).slice(0,140),at:Date.now()});if(news.length>24)news.length=24;
    var b=$('newsBtn');if(b)b.classList.add('fresh');return true;
  }
  function restoreNewsSnapshot(o){state.news=o.news;state.newsSeen=o.seen;}
  function newsSnapshot(){newsList(state);return {news:state.news.slice(),seen:Object.assign({},state.newsSeen)};}
  // Actual factory customer logistics orders. They replace ordinary trade jobs rather than minting a bonus.
  function newNetwork(){return {issued:0,pending:0,fulfilled:0,feeNet:0,localOnly:0};}
  function cleanNetwork(v){var n=newNetwork();if(!v||typeof v!=='object')return n;Object.keys(n).forEach(function(k){var q=Number(v[k]);n[k]=isFinite(q)?Math.max(0,Math.min(1e12,Math.floor(q))):0;});return n;}
  var GAME_DEV_TARGET=8,GAME_TITLE_STOCK=24;
  function newIndustry(g,b){return {game:{dev:0,tests:0,promo:0,releaseSeq:0,quality:0,remaining:0,totalUnits:0,gameNet:0,serviceNet:g||0,carry:0,lastUnits:0,lastGross:0,lastCost:0,lastNet:0,price:0},bank:{policy:50,deposit:0,loans:0,reserve:0,feeNet:b||0,interestNet:0,lastGross:0,lastFunding:0,lastRisk:0,lastNet:0,settlements:0}};}
  function industryLevels(z,id){return z.rooms.reduce(function(n,r){return n+(r.defId===id?(r.lv||1):0);},0);}
  function bankCapacity(z){return 1200000+industryLevels(z,'vault')*1000000;}
  function cleanIndustry(v,o){
    var ge=Math.max(0,Math.round(Number(o.zones[3].earned)||0)),be=Math.max(0,Math.round(Number(o.zones[4].earned)||0)),a=newIndustry(ge,be);
    if(!v||typeof v!=='object')return a;
    ['game','bank'].forEach(function(k){var x=v[k];if(!x||typeof x!=='object')return;Object.keys(a[k]).forEach(function(f){var n=Number(x[f]);if(isFinite(n))a[k][f]=Math.max(0,Math.min(1e12,Math.floor(n)));});});
    var g=a.game,b=a.bank;g.dev=Math.min(8,g.dev);g.tests=Math.min(8,g.tests);g.promo=Math.min(8,g.promo);g.quality=Math.min(100,g.quality);g.remaining=Math.min(24,g.remaining);g.carry=Math.min(99,g.carry);g.price=Math.min(4000,g.price);g.gameNet=Math.min(ge,g.gameNet);g.serviceNet=ge-g.gameNet;
    b.policy=[30,50,70].indexOf(b.policy)>=0?b.policy:50;b.deposit=Math.min(bankCapacity(o.zones[4]),b.deposit);b.loans=Math.min(b.deposit,b.loans);b.reserve=b.deposit-b.loans;b.interestNet=Math.min(be,b.interestNet);b.feeNet=be-b.interestNet;return a;
  }
  function industryOf(o){if(!o.industry)o.industry=newIndustry(o.zones[3].earned,o.zones[4].earned);return o.industry;}
  function gameWork(r){var g=industryOf(state).game;if(r.defId==='studio')g.dev=Math.min(8,g.dev+Math.max(1,r.lv||1));if(r.defId==='arcade')g.tests=Math.min(8,g.tests+1);if(r.defId==='esports')g.promo=Math.min(8,g.promo+1);}
  function businessSettlement(zi,z,n,part){
    if(n<=0||(zi!==3&&zi!==4))return part;var a=industryOf(state),g=a.game,b=a.bank;
    if(zi===3){g.serviceNet+=part.net;if(g.remaining===0&&g.dev>=8&&industryLevels(z,'studio')){
      g.releaseSeq++;g.quality=Math.min(100,48+Math.min(24,industryLevels(z,'studio')*4)+g.tests*2+g.promo);g.price=1200+g.quality*12;g.remaining=24;g.carry=0;g.dev=0;g.tests=0;g.promo=0;
      headline('game-release-'+g.releaseSeq,'신작 게임 #'+g.releaseSeq+' 출시','개발·시연 완료 · 품질 '+g.quality+'점');
    }
    var demand=Math.min(85,25+Math.floor(g.quality*.6)+g.promo),credits=g.carry+n*demand,units=g.remaining?Math.min(g.remaining,n,Math.floor(credits/100)):0;
    g.carry=g.remaining?credits%100:0;g.remaining-=units;g.totalUnits+=units;g.lastUnits=units;g.lastGross=units*g.price;g.lastCost=Math.round(g.lastGross*.15);g.lastNet=g.lastGross-g.lastCost;g.gameNet+=g.lastNet;
    part.gross+=g.lastGross;part.cost+=g.lastCost;if(units)headline('game-first-sale','첫 디지털 게임 판매','이용객 구매 '+units+'건 · 플랫폼비 차감 후 '+fmt(g.lastNet)+'원.');
    }else{b.feeNet+=part.net;var w=industryLevels(z,'window'),i=industryLevels(z,'invest');if(w)b.deposit=Math.min(bankCapacity(z),b.deposit+n*(25000+w*2500));
      b.loans=i?Math.min(i*2000000,Math.floor(b.deposit*b.policy/100)):0;b.reserve=b.deposit-b.loans;
      b.lastGross=i?Math.round(b.loans*.006):0;b.lastFunding=i?Math.min(Math.round(b.lastGross*.65),Math.round(b.deposit*.0015)):0;b.lastRisk=i?Math.round(b.loans*(.0001+(b.policy-30)*.00001)):0;b.lastNet=b.lastGross-b.lastFunding-b.lastRisk;b.interestNet+=b.lastNet;b.settlements++;
      part.gross+=b.lastGross;part.cost+=b.lastFunding+b.lastRisk;if(b.lastNet)headline('bank-first-interest','첫 금융 순이자','고객 원금은 별도 · 운용 순이자 '+fmt(b.lastNet)+'원.');
    }part.net=part.gross-part.cost;return part;
  }
  function businessCard(zi){var a=industryOf(state),z=state.zones[zi];if(zi===3){var g=a.game;
    return '<div class="profit-card"><b>🎮 신작 개발 · 디지털 판매</b><span>다음 신작 '+g.dev+'/8 · 시연 '+g.tests+' · 홍보 '+g.promo+'</span><span>'+(g.releaseSeq?'신작 #'+g.releaseSeq+' · 품질 '+g.quality+'점 · 캠페인 남은 고객 '+g.remaining+'/24명':'개발실의 작업 완료로 신작을 출시해요.')+'</span><span>최근 판매 '+g.lastUnits+'개 · 매출 '+fmt(g.lastGross)+'원 · 플랫폼비 −'+fmt(g.lastCost)+'원</span><strong>게임 판매 누적 +'+fmt(g.gameNet)+'원</strong><span>이용료 누적 '+fmt(g.serviceNet)+'원 · 판매가 '+fmt(g.price)+'원</span></div>';
    }if(zi===4){var b=a.bank,has=industryLevels(z,'invest')>0;
    var avail=Math.max(0,b.deposit-b.loans-b.reserve),loanOK=b.loans<=b.deposit+0.001;
    return '<div class="profit-card"><b>🏦 고객 자금 · 금융 수익 (게임)</b><span>예금 원금 '+fmt(b.deposit)+'원 / '+fmt(bankCapacity(z))+'원</span><span>대출 '+fmt(b.loans)+'원 · 준비금 '+fmt(b.reserve)+'원 · <b style="color:'+(loanOK?'#2E9E6B':'#D64545')+'">'+(loanOK?'✅ 가진 돈(예금 원금) 범위 내 대출 가능':'⚠️ 예금 원금 < 대출 — 규정 위반')+'</b></span><span>대출 가능 여유 '+fmt(avail)+'원 (예금 원금 − 대출 − 준비금)</span><span>최근 순이자 +'+fmt(b.lastNet)+'원 · 이자 '+fmt(b.lastGross)+' − 예금비 '+fmt(b.lastFunding)+' − 충당금 '+fmt(b.lastRisk)+'</span><strong>순이자 누적 +'+fmt(b.interestNet)+'원</strong><span>서비스 수수료 순수익 '+fmt(b.feeNet)+'원 · 원금은 회사 잔액과 별개</span>'+(has?'<div class="btn-row">'+[30,50,70].map(function(p){return '<button class="btn-sub" data-act="bankPolicy" data-policy="'+p+'" '+(p===b.policy?'disabled':'')+'>'+p+'% '+(p===b.policy?'✓':'')+'</button>';}).join('')+'</div><span>대출 목표 비중 (다음 정산부터) · 높이면 준비금 감소 및 충당금 증가</span>':'<span>대출·투자 본부를 지으면 가상 순이자가 발생합니다.</span>')+'</div>';}return '';
  }
  function setBankPolicy(p){
    if(state.cur!==4||[30,50,70].indexOf(p)<0||!industryLevels(activeZone(),'invest'))return;
    /* M6.9.16 손그림 메모 "은행은 돈 가진 만큼 대출 가능" — 예금 원금을 넘는 비중은 선택 불가(원자적 보존) */
    var b=industryOf(state).bank;
    if(Math.floor(b.deposit*p/100)>b.deposit+0.001){toast('🏦 가진 돈(예금 원금)만큼만 대출할 수 있어요');return;}
    var snap=beginAction();industryOf(state).bank.policy=p;if(commitAction(snap)){openWhModal();renderHUD();}}
  function networkOf(o){if(!o.network)o.network=newNetwork();return o.network;}
  function networkProgress(o){
    var n=networkOf(o),z=o.zones[2],moving=z.tokens.reduce(function(a,t){return a+(t.contract?1:0);},0),stock=z.wh.contractN||0,tr=z.truck;
    var loaded=tr&&tr.settledId!==tr.id?tr.contractN||0:0;
    return {issued:n.issued,pending:n.pending,moving:moving,stock:stock,loaded:loaded,fulfilled:n.fulfilled,feeNet:n.feeNet,localOnly:n.localOnly,balanced:n.issued===n.pending+moving+stock+loaded+n.fulfilled};
  }
  function networkIssue(q){
    var net=networkOf(state),z=state.zones[2];if(!z.unlocked||!z.rooms.length||!q)return;
    var n=Math.min(q,Math.max(0,120-net.pending));net.pending+=n;net.issued+=n;net.localOnly+=q-n;
    if(n)headline('contract-first-issued','공장 고객의 첫 수출 계약','납품한 제품의 운송 주문 '+n+'건을 무역 구역에 연결했어요.');
  }
  function networkSettle(tr,n,pay){
    var net=networkOf(state),q=clamp(Math.floor(tr.contractN||0),0,n);
    if(!q)return;net.fulfilled+=q;net.feeNet+=Math.round(pay*q/Math.max(1,n));
    headline('contract-first-fulfilled','첫 공장–무역 연계 운송 완료','공장 제품 '+q+'건 수출 완료 · 제조대금과 별도 운송료 정산.');
  }
  function networkCard(){
    var n=networkProgress(state),z=state.zones[2];
    if(!z.unlocked||!z.rooms.length)return '<div class="sheet-note">공장–무역 공급 계약: 무역 구역을 열고 첫 시설을 지으면 시작돼요.</div>';
    return '<div class="profit-card"><b>공장 → 무역 운송 계약</b><span>접수 '+fmt(n.issued)+'건 · 대기 '+fmt(n.pending)+'건</span><span>검수 '+n.moving+' · 집하 '+n.stock+' · 선적 '+n.loaded+'</span><strong>운송 완료 '+fmt(n.fulfilled)+'건</strong><span>운송료 순수익 배분 '+fmt(n.feeNet)+'원 (기존 무역 수익 포함)</span>'+(n.localOnly?'<span>대기 상한 120건 초과, 국내 납품으로 유지 '+fmt(n.localOnly)+'건</span>':'')+(n.pending>=80?'<span>물류 시설·인력을 늘리면 수출 대기를 줄일 수 있어요.</span>':'')+'</div>';
  }
  function cityStoryLinks(){
    var z=state.zones;
    if(z[0].shipped>0&&z[2].shipped>0)headline('network-trade','생산과 수출, 도시의 첫 공급망','로봇공장의 납품과 무역 구역의 첫 수출이 모두 시작됐어요.');
    if(z[1].proj&&z[1].proj.done>0&&z[3].shipped>0)headline('network-game','소프트와 게임, 디지털 도시','소프트 프로젝트 출시와 게임 이용료 정산을 모두 달성했어요.');
    if(z.every(function(q,i){return q.unlocked&&(i===1?q.proj&&q.proj.done>0:q.shipped>0);}))headline('network-all','5개 산업이 살아 움직이는 도시','모든 구역이 수익을 만든 첫 순간을 기록합니다.');
  }
  function openNews(){
    var b=$('newsBtn');if(b)b.classList.remove('fresh');var ns=newsList(state),html='<div class="news-hero"><small>CITY JOURNAL</small><b>우리 도시의 기록</b><p>실제 플레이로 달성한 순간들이 남아요.</p></div>';
    if(!ns.length)html+='<div class="sheet-note">첫 납품·고용·구역 해금부터 기록이 쌓입니다.</div>';
    for(var i=0;i<ns.length;i++){var item=ns[i];html+='<article class="news-entry"><b>'+esc(String(item.title||''))+'</b><p>'+esc(String(item.detail||''))+'</p></article>';}
    openSheet('📰 도시 일지',html);
  }
  function setWatch(on){
    if(!state||!activeZone().unlocked)return;
    var b=$('watchBtn'),v=$('viewport');
    if(on&&!watching){watchCamera={gx:cam.gx,gz:cam.gz,ppu:cam.ppuT};var z=activeZone(),r=z.rooms.find(function(q){return !!q.active;})||z.rooms[0];if(r){cam.gx=r.bx+1;cam.gz=r.by+1;cam.ppuT=clamp(Math.max(65,cam.ppuT*1.65),PPU_MIN,PPU_MAX);}watching=true;v.classList.add('watching');if(b){b.classList.add('active');b.textContent='종료';b.setAttribute('aria-label','작업 관찰 종료');}}
    else if(!on&&watching){watching=false;v.classList.remove('watching');if(watchCamera){cam.gx=watchCamera.gx;cam.gz=watchCamera.gz;cam.ppuT=watchCamera.ppu;}if(b){b.classList.remove('active');b.textContent='관찰';b.setAttribute('aria-label','작업 관찰 모드');}}
  }
  var saveTimer = 0;

  function defaultTruck() {
    return { st: 'idle', t: 0, id: 0, ld: 0, val: 0, cap: TRUCK_CAP, combo: 0, comboAt: 0,
             loadT: 0, waitT: 0, lastId: 0, lastPay: 0, lastN: 0, settledId: 0, contractN:0 };
  }
  var crewSeq = 0;
  function newCrew(zi, z, kind, idx) {
    if (!z || !z.dock) return null;
    var d = z.dock;
    var c = { uid: 'c' + (++crewSeq), kind: kind, x: d.x + 0.5, y: d.y + 0.9, vx: 0, vy: 0,
              state: kind === 'courier' ? 'wait' : 'loop', carry: false, boxVal: 0, tgt: 0,
              ci: 0, animT: (zi + idx) * 0.41, paceI: 0, dir: 4 };
    if (kind === 'courier') { c.x = d.x + 0.9; c.y = d.y + 0.55; }
    else if (kind === 'cleaner') { var R = cleanRing(z); var p0 = ringPoint(R, 0); c.x = p0[0]; c.y = p0[1]; c.ci = 1; }
    return c;
  }
  function defaultCrew(zi, z) {
    // 기본 1명씩 배치 — 첫날부터 움직이는 볼거리 보장 (M6.8.4)
    return [newCrew(zi, z, 'courier', 0), newCrew(zi, z, 'cleaner', 1)].filter(function (c) { return !!c; });
  }
  function newZoneState(i) {
    return { unlocked: i === 0, corridor: [], dock: null, rooms: [], staff: [], tokens: [],
             shipped: 0, earned: 0, spawnT: 1.0, nud: 0, wh: defaultWh(),
             truck: defaultTruck(), crew: [], clean: CLEAN_MAX, dust: null, dirtT: 0 };
  }
  function newGame() {
    state = { gameId: GAME_ID, saveVersion: SAVE_VERSION, cash: START_CASH, cur: 0, seq: 0,
              zones: [newZoneState(0), newZoneState(1), newZoneState(2), newZoneState(3), newZoneState(4)], news:[], newsSeen:{}, network:newNetwork(),industry:newIndustry(0,0) };
    initZone(0, true);
    slotsDirty = true;
  }
  function initZone(zi, starter) {
    var z = state.zones[zi];
    if (starter) {
      z.unlocked = true;
      z.corridor = [];
      for (var x = 3; x <= 11; x++) z.corridor.push([x, 6]);
      z.dock = { x: 2, y: 6, nx: 3, ny: 6 };
      z.rooms = [];
      z.staff = [];
      z.tokens = [];
      z.rooms.push({ uid: 'r' + (++state.seq), defId: 'line', bx: 5, by: 4, doorSide: 'S', lv: 1, order: 1, active: null, done: 0, tag: '1호기', tier: 0 });
      addStaff(zi, 'worker', 5, 6);
      addStaff(zi, 'robot', 6, 6);
      z.spawnT = 0.8;
      z.wh = defaultWh();
      z.truck = defaultTruck(); z.crew = defaultCrew(zi, z); z.clean = CLEAN_MAX; z.dust = null; z.dirtT = 0;
    } else if (!z.corridor || !z.corridor.length) {
      z.corridor = [];
      for (var x2 = 5; x2 <= 11; x2++) z.corridor.push([x2, 6]);
      z.dock = { x: 4, y: 6, nx: 5, ny: 6 };
      z.spawnT = 1.0;
      z.wh = defaultWh();
      z.truck = defaultTruck(); z.clean = CLEAN_MAX; z.dust = null; z.dirtT = 0;
      /* M6.9.0: 소프트회사는 박스·트럭·운송/청소 직원 없이 프로젝트 출시 루프(project)로 동작 */
      if (zi === SOFT_ZONE) { z.crew = []; ensureProj(zi, z); }
      else z.crew = defaultCrew(zi, z);
    }
    if (zi === SOFT_ZONE) { ensureProj(zi, z); z.crew = []; }
    /* M6.9.16 — 사무 구역(소프트·게임·은행)은 손그림 평면도로 재구성(복도 강제 없음).
       구 세이브의 기존 시설 좌표는 그대로 보존하고, layout 원장이 없을 때만 1회 보정 기록. */
    ensureLayout(zi, z);
  }
  /* M6.9.16 구역 평면 원장 — layout 이 없으면 기본 배치를 채워 저장(시설 좌표는 유실 0) */
  function ensureLayout(zi, z) {
    if (!z.layout) z.layout = { v: LAYOUT_VERSION };
    if (isOfficeZone(zi)) {
      var L = officeLayout();
      if (!z.layout.office) {
        z.layout.office = true;
        /* 기존 시설이 3×3 영역 밖에 있어도 좌표는 그대로 둔다 — 시각 평면만 손그림 구도로 새로 그린다 */
        if (!z.rooms.some(function (r) { return r.defId === 'app' || r.defId === 'studio'; })) {
          z.rooms.push({ uid: 'r' + (++state.seq), defId: zi === SOFT_ZONE ? 'app' : 'studio', bx: L.office.bx, by: L.office.by, doorSide: 'S', lv: 1, order: 1, active: null, done: 0, tag: '1호기', tier: 0 });
          if (zi === SOFT_ZONE) ensureSeats(z.rooms[z.rooms.length - 1]);
        }
      }
    } else if (isBankZone(zi)) {
      if (!z.layout.bank) z.layout.bank = true;
    }
  }

  function validSave(o) {
    if (!o || typeof o !== 'object') return false;
    if (o.gameId !== GAME_ID) return false;
    if (o.saveVersion !== SAVE_VERSION) return false;
    if (typeof o.cash !== 'number' || !isFinite(o.cash) || o.cash < 0) return false;
    if (!Array.isArray(o.zones) || o.zones.length !== 5) return false;
    for (var i = 0; i < 5; i++) {
      var z = o.zones[i];
      if (!z || typeof z !== 'object') return false;
      if (!Array.isArray(z.corridor) || !Array.isArray(z.rooms) || !Array.isArray(z.staff) || !Array.isArray(z.tokens)) return false;
      for (var c = 0; c < z.corridor.length; c++) {
        var p = z.corridor[c];
        if (!Array.isArray(p) || typeof p[0] !== 'number' || typeof p[1] !== 'number') return false;
      }
    }
    if (typeof o.cur !== 'number' || o.cur < 0 || o.cur > 4) return false;
    return true;
  }

  function loadState() {
    var raw = null;
    try { raw = localStorage.getItem(SAVE_KEY); } catch (e) { raw = null; }
    if (!raw) return null;
    var obj = null;
    try { obj = JSON.parse(raw); } catch (e) { obj = null; }
    if (!validSave(obj)) {
      diag.rejected = true;
      diag.rejectReason = !obj ? 'parse' : (obj.gameId !== GAME_ID ? ('gameId=' + String(obj.gameId)) : (obj.saveVersion !== SAVE_VERSION ? ('saveVersion=' + String(obj.saveVersion)) : 'shape'));
      try { if (!localStorage.getItem(REJECT_KEY)) localStorage.setItem(REJECT_KEY, raw); } catch (e2) {}
      holdSave = true;   /* 원본(city.v1.state) 무손상 — 사용자가 조작하기 전엔 덮어쓰지 않음 */
      return null;
    }
    /* 정규화 */
    obj.news = Array.isArray(obj.news)?obj.news.filter(function(n){return n&&typeof n.id==='string'&&typeof n.title==='string'&&typeof n.detail==='string';}).slice(0,24):[];
    obj.newsSeen = obj.newsSeen&&typeof obj.newsSeen==='object'&&!Array.isArray(obj.newsSeen)?obj.newsSeen:{};
    obj.network=cleanNetwork(obj.network);
    // Allocate new token IDs above all restored IDs; fix old duplicate IDs without changing goods.
    var usedTokenIds={};for(var ti0=0;ti0<5;ti0++){var tks=obj.zones[ti0].tokens;for(var tj0=0;tj0<tks.length;tj0++){var m=String((tks[tj0]&&tks[tj0].id)||'').match(/^tk(\d+)$/);if(m)tokenId=Math.max(tokenId,Number(m[1]));}}
    for (var i = 0; i < 5; i++) {
      var z = obj.zones[i];
      z.unlocked = !!z.unlocked;
      z.shipped = Number(z.shipped) || 0;
      z.earned = Number(z.earned) || 0;
      z.spawnT = (typeof z.spawnT === 'number') ? z.spawnT : 1.0;
      z.rooms = z.rooms.filter(function (r) { return r && typeof r === 'object' && facDef(i, r.defId) && typeof r.bx === 'number' && typeof r.by === 'number'; });
      for (var r2 = 0; r2 < z.rooms.length; r2++) {
        var rm = z.rooms[r2];
        rm.lv = clamp(Number(rm.lv) || 1, 1, MAX_LV);
        rm.order = Number(rm.order) || (r2 + 1);
        rm.active = null; rm.done = Number(rm.done) || 0;
        rm.tier = clamp(Math.round(Number(rm.tier) || 0), 0, tiersOf(i).length - 1);   /* M6.8.0 구 세이브 → 기본 티어 0 */
        if (!rm.uid) rm.uid = 'r' + (++obj.seq);
        if (rm.doorSide !== 'N' && rm.doorSide !== 'S' && rm.doorSide !== 'E' && rm.doorSide !== 'W') rm.doorSide = 'S';
      }
      /* M6.8.1 출고 창고 — 구 세이브에 없으면 기본값(stock 0, cap 20)으로 보정 */
      if (!z.wh || typeof z.wh !== 'object') z.wh = defaultWh();
      z.wh.lv = clamp(Math.round(Number(z.wh.lv) || 1), 1, WH_MAX_LV);
      z.wh.n = clamp(Math.floor(Number(z.wh.n) || 0), 0, whCapOf(z));
      z.wh.val = Math.max(0, Number(z.wh.val) || 0);
      z.wh.contractN=i===2?clamp(Math.floor(Number(z.wh.contractN)||0),0,z.wh.n):0;
      z.wh.autoT = (typeof z.wh.autoT === 'number' && z.wh.autoT > 0.05 && z.wh.autoT <= AUTO_TRUCK_EVERY) ? z.wh.autoT : AUTO_TRUCK_EVERY;
      /* M6.8.4 살아있는 공장 — 트럭 사이클·청결도·운송/청소 직원(구 세이브는 기본값으로 보정) */
      if (!z.truck || typeof z.truck !== 'object') z.truck = defaultTruck();
      var tr0 = z.truck;
      if (['idle', 'arrive', 'load', 'ready', 'depart'].indexOf(tr0.st) < 0) tr0.st = 'idle';
      tr0.t = Math.max(0, Number(tr0.t) || 0);
      tr0.id = Math.max(0, Math.floor(Number(tr0.id) || 0));
      tr0.ld = clamp(Math.floor(Number(tr0.ld) || 0), 0, TRUCK_CAP);
      tr0.val = Math.max(0, Number(tr0.val) || 0);
      tr0.contractN=i===2?clamp(Math.floor(Number(tr0.contractN)||0),0,tr0.ld):0;
      tr0.cap = TRUCK_CAP;
      tr0.combo = Math.max(0, Math.floor(Number(tr0.combo) || 0));
      tr0.comboAt = 0; tr0.loadT = 0; tr0.waitT = 0;
      tr0.lastId = Math.max(0, Math.floor(Number(tr0.lastId) || 0));
      tr0.lastPay = Math.max(0, Number(tr0.lastPay) || 0);
      tr0.lastGross=Math.max(tr0.lastPay,Number(tr0.lastGross)||0);tr0.lastCost=tr0.lastGross-tr0.lastPay;
      tr0.lastN = Math.max(0, Math.floor(Number(tr0.lastN) || 0));
      tr0.mode = i===2 && (tr0.mode==='air'||tr0.mode==='sea') ? tr0.mode : (i===2 ? tradeMode(z) : null);
      tr0.settledId = Math.max(0, Math.floor(Number(tr0.settledId) || 0));   /* shipmentId/shipment 단위 단일 커밋 — 완료 ID 재정산 금지 */
      if (tr0.st === 'idle' || tr0.st === 'depart') tr0.settledId = Math.max(tr0.settledId, tr0.lastId || 0, tr0.id || 0);
      else if (tr0.settledId >= tr0.id) tr0.settledId = tr0.id - 1;   /* 아직 정산 전인 voyage */
      z.clean = clamp((typeof z.clean === 'number' && isFinite(z.clean)) ? z.clean : CLEAN_MAX, 0, CLEAN_MAX);
      /* M6.9.16 평면 원장 — 없으면 기록만(시설 좌표 유실 0). 회의 상태는 재현(저장 안 함). */
      if (!z.layout || typeof z.layout !== 'object') z.layout = { v: LAYOUT_VERSION };
      z.meeting = null;
      z.dust = null; z.dirtT = 0;
      if (!Array.isArray(z.crew)) z.crew = [];
      var seenC = {}, crew2 = [];
      for (var c2i = 0; c2i < z.crew.length; c2i++) {
        var cr0 = z.crew[c2i]; if (!cr0 || !CREW_KINDS[cr0.kind] || seenC[cr0.kind]) continue;
        seenC[cr0.kind] = 1;
        var nc = newCrew(i, z, cr0.kind, c2i); if (!nc) continue;
        nc.uid = cr0.uid || nc.uid;
        crew2.push(nc);
      }
      if (i !== SOFT_ZONE && z.unlocked && z.dock) {
        if (!seenC.courier) crew2.push(newCrew(i, z, 'courier', 0));
        if (!seenC.cleaner) crew2.push(newCrew(i, z, 'cleaner', 1));
      }
      z.crew = (i === SOFT_ZONE) ? [] : crew2;
      z.staff = z.staff.filter(function (s) { return s && STAFF_KINDS[s.kind]; });
      for (var s2 = 0; s2 < z.staff.length; s2++) {
        var st = z.staff[s2];
        if (!st.uid) st.uid = 's' + (++obj.seq);
        st.state = 'idle'; st.roomUid = null; st.path = []; st.pi = 0; st.idleT = 0.5 + (s2 % 4) * 0.4;
        if (!isCorridorTile(z, Math.floor(st.x), Math.floor(st.y))) {
          var c0 = z.corridor[0];
          if (c0) { st.x = c0[0] + 0.5; st.y = c0[1] + 0.5; } else { st.x = 0.5; st.y = 0.5; }
        }
      }
      /* M6.8.8 소프트 3석 책상 — 저장된 자리 예약/착석 복원(1:1 · 유령 자리 정리 · 구 세이브 자동 재배정) */
      var staffUid = {}; for (var su = 0; su < z.staff.length; su++) staffUid[z.staff[su].uid] = 1;
      var seatSeen = {};
      for (var sr0 = 0; sr0 < z.rooms.length; sr0++) {
        var srm = z.rooms[sr0];
        if (!isSoftDef(roomDef(i, srm))) { if (srm.seats) delete srm.seats; continue; }
        ensureSeats(srm);
        for (var sq = 0; sq < srm.seats.length; sq++) {
          var ss = srm.seats[sq];
          var okS = (ss.st === 'reserved' || ss.st === 'seated') && ss.uid && staffUid[ss.uid] && isSeatStaffKind(ss.kind) && !seatSeen[ss.uid];
          if (!okS) { softSeatClear(ss); continue; }
          seatSeen[ss.uid] = 1;
          ss.t = ss.st === 'seated' ? 1 : 0;   /* reserved(걸어오는 중)는 복원 후 착석을 마친다 */
          ss.flash = 0;
        }
      }
      autoSeatSoft(i, z);
      if (i === SOFT_ZONE) normalizeSoftZone(i, z, obj);
      z.tokens=z.tokens.filter(function(t){return t&&typeof t==='object';});
      for (var t2 = 0; t2 < z.tokens.length; t2++) {
        var tk = z.tokens[t2];
        if(!tk.id||usedTokenIds[tk.id])tk.id='tk'+(++tokenId);usedTokenIds[tk.id]=1;
        tk.contract=i===2&&tk.contract===true;
        tk.path = []; tk.pi = 0;
        tk.tier = clamp(Math.round(Number(tk.tier) || 0), 0, tiersOf(i).length - 1);
        if (tk.state === 'hold') { tk.state = 'move'; tk.dest = 'dock'; tk.roomUid = null; tk.x = (z.dock ? z.dock.nx : 0) + 0.5; tk.y = (z.dock ? z.dock.ny : 0) + 0.5; tk.path = []; tk.pi = 0; }
        if (!tk.uid) tk.uid = 't' + (++obj.seq);
        if (tk.state === 'process') {
          var tr = z.rooms.filter(function (rr) { return rr.uid === tk.roomUid; })[0];
          if (!tr) { if(tk.contract)obj.network.pending++;z.tokens.splice(t2, 1); t2--; continue; }
          if(tr.active){tk.state='queue';tk.prog=0;}else tr.active = tk.id;
        } else if (tk.state === 'move') {
          var dest = null;
          if (tk.dest === 'dock' && z.dock) dest = [z.dock.nx, z.dock.ny];
          else if (tk.roomUid) { var rr2 = z.rooms.filter(function (x) { return x.uid === tk.roomUid; })[0]; if (rr2) { var dd = roomDoor(rr2); dest = [dd.cx, dd.cy]; } }
          if (dest) { var pth = findPath(z, Math.floor(tk.x), Math.floor(tk.y), dest[0], dest[1]); tk.path = pth || []; tk.pi = 0; }
        }
      }
    }
    // Reconcile malformed legacy counts fail-safe, never add cash or grant completed orders.
    var np=networkProgress(obj),known=np.moving+np.stock+np.loaded+np.fulfilled;
    obj.network.issued=Math.max(known,np.issued);obj.network.pending=obj.network.issued-known;
    obj.industry=cleanIndustry(obj.industry,obj);
    return obj;
  }

  function saveNow(force) {
    if (!state||storageUncertain) return false;
    if (holdSave && !force) return false;
    try {
      var out = { gameId: GAME_ID, saveVersion: SAVE_VERSION, cash: state.cash, cur: state.cur, seq: state.seq,
                  savedAt: Date.now(), news:newsList(state).slice(0,24), newsSeen:state.newsSeen,network:networkOf(state),industry:industryOf(state), zones: state.zones.map(function (z) {
        return { unlocked: z.unlocked, corridor: z.corridor, dock: z.dock,
                 rooms: z.rooms.map(function (r) { var o = { uid: r.uid, defId: r.defId, bx: r.bx, by: r.by, doorSide: r.doorSide, lv: r.lv, order: r.order, done: r.done, tag: r.tag, tier: r.tier || 0 };
                   if (r.seats) o.seats = r.seats.map(function (s) { return { st: s.st, uid: s.uid || null, kind: s.kind || null, role: s.role || null }; });
                   return o; }),
                 staff: z.staff.map(function (s) { var so = { uid: s.uid, kind: s.kind, x: s.x, y: s.y };
                   if (s.role) so.role = s.role;
                   if (s.stats) so.stats = s.stats;
                   if (s.grade) so.grade = s.grade;
                   if (s.cname) so.cname = s.cname;
                   if (s.cemoji) so.cemoji = s.cemoji;
                   return so; }),
                 tokens: z.tokens.map(function (t) { return { id: t.id, uid: t.uid, roomUid: t.roomUid, state: t.state, prog: t.prog, paid: t.paid, x: t.x, y: t.y, dest: t.dest, tier: t.tier || 0,contract:!!t.contract }; }),
                 shipped: z.shipped, earned: z.earned, spawnT: z.spawnT,
                 wh: { lv: z.wh.lv, n: z.wh.n, val: z.wh.val, autoT: z.wh.autoT,contractN:z.wh.contractN||0 },
                 truck: { st: z.truck.st, t: z.truck.t, id: z.truck.id, ld: z.truck.ld, val: z.truck.val,
                          combo: z.truck.combo, lastId: z.truck.lastId, lastPay: z.truck.lastPay, lastGross:z.truck.lastGross||z.truck.lastPay||0,lastCost:z.truck.lastCost||0,lastN: z.truck.lastN,
                          settledId: z.truck.settledId || 0, mode: z.truck.mode || null,contractN:z.truck.contractN||0 },
                 clean: z.clean,
                 layout: z.layout || undefined,
                 meeting: z.meeting && z.meeting.active ? { active: 1 } : undefined,
                 crew: (z.crew || []).map(function (c) { return { uid: c.uid, kind: c.kind, x: c.x, y: c.y }; }),
                 proj: serializeProj(z), draft: serializeDraft(z) };
      }) };
      var encoded=JSON.stringify(out),previous=localStorage.getItem(SAVE_KEY),back,known=false;
      try{localStorage.setItem(SAVE_KEY,encoded);}catch(writeError){}
      try{back=localStorage.getItem(SAVE_KEY);known=true;}catch(readError){}
      if(known&&back===encoded)return true;
      if(known&&back===previous)return false;
      // If a store implementation silently corrupts/loses a write, restore exactly the previous value.
      try{if(previous===null)localStorage.removeItem(SAVE_KEY);else localStorage.setItem(SAVE_KEY,previous);
        if(localStorage.getItem(SAVE_KEY)===previous)return false;
      }catch(restoreError){}
      storageUncertain=true;return false;
    } catch (e) { return false; }
  }
  function queueSave() {
    if (holdSave) return;
    try { clearTimeout(saveTimer); } catch (e) {}
    saveTimer = setTimeout(function () { saveNow(); }, 600);
  }
  function userActed() { holdSave = false; }
  function beginAction(){
    var snap={state:JSON.parse(JSON.stringify(state)),hold:holdSave,crew:crewSeq,token:tokenId};userActed();return snap;
  }
  function rollbackAction(snap){
    state=snap.state;holdSave=snap.hold;crewSeq=snap.crew;tokenId=snap.token;slotsDirty=true;
    renderHUD();renderDock();renderRail();if(!activeZone().unlocked)showLock(state.cur);if($('newsBtn')&&!state.news.length)$('newsBtn').classList.remove('fresh');
    toast(saveFaultMsg());return false;
  }
  function commitAction(snap){return saveNow()?true:rollbackAction(snap);}


  /* ======================================================================
   * 4) 구역 지오메트리 · 슬롯 (호텔 m63_simple_ux 슬롯 탭 건설 계승)
   * ====================================================================== */
  function activeZone() { return state.zones[state.cur]; }
  function isCorridorTile(z, x, y) {
    for (var i = 0; i < z.corridor.length; i++) if (z.corridor[i][0] === x && z.corridor[i][1] === y) return true;
    return false;
  }
  function roomDoor(room) {
    if (room.doorSide === 'N') return { dx: room.bx, dy: room.by, cx: room.bx, cy: room.by - 1 };
    if (room.doorSide === 'W') return { dx: room.bx, dy: room.by + 1, cx: room.bx - 1, cy: room.by + 1 };
    if (room.doorSide === 'E') return { dx: room.bx + 1, dy: room.by + 1, cx: room.bx + 2, cy: room.by + 1 };
    return { dx: room.bx, dy: room.by + 1, cx: room.bx, cy: room.by + 2 }; /* 'S' */
  }
  function roomByUid(z, uid) {
    for (var i = 0; i < z.rooms.length; i++) if (z.rooms[i].uid === uid) return z.rooms[i];
    return null;
  }
  function routeOf(z) {
    return z.rooms.slice().sort(function (a, b) { return (a.order || 0) - (b.order || 0); });
  }
  function capacityWeight(r) { if (r && r.seats) return SOFT_SEATS; return 2 + (r.lv >= 3 ? 1 : 0) + (r.lv >= 5 ? 1 : 0); }
  function roomRate(zi, z, r) {
    var def = roomDef(zi, r); if (!def) return 0;
    /* M6.8.8 소프트 공정실 — 착석 인원 기준 처리량 배율(0명 70% · 1명 100% · 2명 170% · 3명 230% = 팀워크 +10% 포함).
       별도 수익 배율 없음(처리량 증가로 자연스럽게 매출 상승) · 엔지니어 전역 보너스 이중 가산 없음. */
    if (isSoftDef(def)) {
      var sn = softSeatedCount(r);
      return (1 / def.proc) * (1 + 0.22 * (r.lv - 1)) * SEAT_MUL[clamp(sn, 0, SOFT_SEATS)];
    }
    var w = 0;
    for (var i = 0; i < z.staff.length; i++) {
      var s = z.staff[i];
      if (s.roomUid === r.uid && (s.state === 'work' || s.state === 'move')) w += STAFF_KINDS[s.kind].power;
    }
    var eng = 0; for (var e = 0; e < z.staff.length; e++) if (z.staff[e].kind === 'engineer') eng++;
    var ws = Math.min(capacityWeight(r), w);
    var staffMul = def.auto ? 1.0 : (ws >= 2 ? 1.0 : (0.1 + 0.35 * ws));
    return (1 / def.proc) * (1 + 0.22 * (r.lv - 1)) * staffMul * (1 + 0.12 * eng);
  }
  function upgradeCost(r, def) { return Math.round(def.cost * Math.pow(1.6, r.lv - 1)); }
  function roomPer(zi, r, def) { var t = tierOf(zi, r); return Math.round(def.per * (1 + 0.1 * (r.lv - 1)) * (t ? t.mul : 1)); }
  /* M6.8.1 자동화·티어·업그레이드 체감: 로봇·엔지니어·티어·레벨이 오를수록 컨베이어가 빨라진다 */
  function zoneBeltSpeed(z) {
    var rb = 0, eg = 0;
    for (var i = 0; i < z.staff.length; i++) { if (z.staff[i].kind === 'robot') rb++; else if (z.staff[i].kind === 'engineer') eg++; }
    var tn = z.rooms.length, tsum = 0, lsum = 0;
    for (var r = 0; r < tn; r++) { tsum += (Number(z.rooms[r].tier) || 0); lsum += ((Number(z.rooms[r].lv) || 1) - 1); }
    var avgTier = tn ? tsum / tn : 0, avgLv = tn ? lsum / tn : 0;
    return 1 + Math.min(0.75, 0.045 * rb + 0.07 * eg) + 0.06 * avgTier + 0.03 * avgLv;
  }
  /* 공정실별 자동화 강도(스파크·글로우) 0~2 — 작업자·로봇·엔지니어·레벨·티어에 즉시 반응 */
  function roomSparkLevel(zi, z, r) {
    var def = roomDef(zi, r); var lv = 0;
    for (var i = 0; i < z.staff.length; i++) {
      var s = z.staff[i];
      if (s.roomUid === r.uid && (s.state === 'work' || s.state === 'move')) lv += (s.kind === 'robot' ? 0.5 : (s.kind === 'engineer' ? 0.6 : 0.3));
    }
    if (def && def.auto) lv += 0.6;
    lv += 0.12 * ((Number(r.lv) || 1) - 1) + 0.14 * tierIndex(zi, r);
    return Math.min(2.0, lv);
  }

  /* M6.8.5 출고 전용 도로 기하 — 도크 서쪽 열(도크 타일을 뺀 한 칸) 전체를 세로(z)로 달린다 */
  function roadOf(z) {
    var d = z && z.dock; if (!d) return null;
    var pad = (1 - ROAD_W) / 2;
    return { x0: d.x - 1 + pad, x1: d.x - pad, cx: d.x - 0.5, z0: 0, z1: ROWS };
  }
  function computeSlots(z) {
    var occ = {};
    for (var i = 0; i < z.corridor.length; i++) occ[tkey(z.corridor[i][0], z.corridor[i][1])] = 'c';
    for (var r = 0; r < z.rooms.length; r++) {
      var rm = z.rooms[r];
      for (var dy = 0; dy < 2; dy++) for (var dx = 0; dx < 2; dx++) occ[tkey(rm.bx + dx, rm.by + dy)] = 'r';
    }
    if (z.dock) {
      occ[tkey(z.dock.x, z.dock.y)] = 'd';
      /* M6.8.5 출고 전용 도로 차선(도크 서쪽 열 전체) + 도크 앞 apron 타일은 영구 예약 — 복도 연장·공정실 슬롯 0 */
      for (var rz = 0; rz < ROWS; rz++) occ[tkey(z.dock.x - 1, rz)] = 'road';
      occ[tkey(z.dock.x, z.dock.y + 1)] = 'apron';
    }
    var dirs = [[0, -1], [0, 1], [-1, 0], [1, 0]];
    var corrSlots = [], seenC = {};
    for (var c = 0; c < z.corridor.length; c++) {
      var cx = z.corridor[c][0], cy = z.corridor[c][1];
      for (var d = 0; d < 4; d++) {
        var nx = cx + dirs[d][0], ny = cy + dirs[d][1];
        if (nx < 0 || ny < 0 || nx >= COLS || ny >= ROWS) continue;
        var k = tkey(nx, ny);
        if (occ[k] || seenC[k]) continue;
        seenC[k] = 1; corrSlots.push({ x: nx, y: ny });
      }
    }
    corrSlots.sort(function (a, b) { return (a.y - b.y) || (a.x - b.x); });
    var roomSlots = [], seenR = {};
    function trySlot(bx, by, side, cx2, cy2) {
      if (bx < 0 || by < 0 || bx + 1 >= COLS || by + 1 >= ROWS) return;
      for (var yy = 0; yy < 2; yy++) for (var xx = 0; xx < 2; xx++) if (occ[tkey(bx + xx, by + yy)]) return;
      var key = tkey(bx, by); if (seenR[key]) return;
      seenR[key] = 1;
      roomSlots.push({ key: key, bx: bx, by: by, side: side, corrX: cx2, corrY: cy2, wx: bx + 1, wz: by + 1 });
    }
    for (var c2 = 0; c2 < z.corridor.length; c2++) {
      var cx3 = z.corridor[c2][0], cy3 = z.corridor[c2][1];
      trySlot(cx3, cy3 - 2, 'S', cx3, cy3);     /* 통로 위쪽 방 (문이 남쪽) */
      trySlot(cx3, cy3 + 1, 'N', cx3, cy3);     /* 통로 아래쪽 방 (문이 북쪽) */
      trySlot(cx3 + 1, cy3 - 1, 'W', cx3, cy3); /* 통로 오른쪽 방 (문이 서쪽) */
      trySlot(cx3 - 2, cy3 - 1, 'E', cx3, cy3); /* 통로 왼쪽 방 (문이 동쪽) */
    }
    /* 희소 배치: 호텔 M3.9 처럼 통로 옆 자리를 촘촘히 다 보여주지 않고
       기존 공정실(없으면 출고 게이트)과 가까운 자리부터 1칸 간격을 두고 골라 보여준다 */
    var refX = z.dock ? z.dock.nx : COLS / 2, refZ = z.dock ? z.dock.ny : ROWS / 2;
    if (z.rooms.length) {
      var sx0 = 0, sz0 = 0;
      for (var rr = 0; rr < z.rooms.length; rr++) { sx0 += z.rooms[rr].bx + 1; sz0 += z.rooms[rr].by + 1; }
      refX = sx0 / z.rooms.length; refZ = sz0 / z.rooms.length;
    }
    function slotScore(q) {
      var dx = Math.abs(q.bx + 1 - refX), dz = Math.abs(q.by + 1 - refZ);
      return dx + dz + (dx > dz ? 0.01 * dx : 0.02 * dz);
    }
    roomSlots.sort(function (a, b) {
      var sa = slotScore(a), sb = slotScore(b);
      if (Math.abs(sa - sb) > 1e-9) return sa - sb;
      return (a.by - b.by) || (a.bx - b.bx);
    });
    var sparse = [];
    for (var si2 = 0; si2 < roomSlots.length; si2++) {
      var cand = roomSlots[si2]; var okSep = true;
      for (var aj = 0; aj < sparse.length; aj++) {
        if (Math.abs(cand.bx - sparse[aj].bx) <= 2 && Math.abs(cand.by - sparse[aj].by) <= 2) { okSep = false; break; }
      }
      if (okSep) sparse.push(cand);
    }
    sparse.sort(function (a, b) { return (a.by - b.by) || (a.bx - b.bx); });
    return { corridorSlots: corrSlots, roomSlots: sparse };
  }
  function getSlots() {
    if (!slotsDirty && slotsCache) return slotsCache;
    slotsCache = computeSlots(activeZone()); slotsDirty = false;
    return slotsCache;
  }

  /* BFS — 호텔 직원 길찾기와 동일한 격자 최단경로 (통로만 통행) */
  function findPath(z, sx, sy, tx, ty) {
    if (sx === tx && sy === ty) return [];
    var cs = {}; for (var i = 0; i < z.corridor.length; i++) cs[tkey(z.corridor[i][0], z.corridor[i][1])] = 1;
    if (!cs[tkey(sx, sy)] || !cs[tkey(tx, ty)]) return null;
    var q = [[sx, sy]], prev = {}, seen = {}; seen[tkey(sx, sy)] = 1;
    var dirs = [[0, -1], [0, 1], [-1, 0], [1, 0]];
    while (q.length) {
      var cur = q.shift();
      if (cur[0] === tx && cur[1] === ty) break;
      for (var d = 0; d < 4; d++) {
        var nx = cur[0] + dirs[d][0], ny = cur[1] + dirs[d][1];
        var k = tkey(nx, ny);
        if (!cs[k] || seen[k]) continue;
        seen[k] = 1; prev[k] = cur; q.push([nx, ny]);
      }
    }
    var tk = tkey(tx, ty);
    if (!seen[tk]) return null;
    var path = [], n = [tx, ty];
    while (!(n[0] === sx && n[1] === sy)) { path.push(n); n = prev[tkey(n[0], n[1])]; }
    path.reverse();
    return path;
  }

  /* ======================================================================
   * 5) 시뮬레이션 — 작업 토큰(생성→대기→공정→다음 공정→출고) + 작업자/로봇 AI
   * ====================================================================== */
  var tokenId = 0;
  var floatList=[],incomeFloats={},receiptDiag={sumIn:0,sumShown:0,events:0,merged:0};
  var truckFx = [];

  function addStaff(zi, kind, tx, ty) {
    var z = state.zones[zi]; var k = STAFF_KINDS[kind]; if (!k) return null;
    var s = { uid: 's' + (++state.seq), kind: kind, state: 'idle', roomUid: null,
              x: tx + 0.5, y: ty + 0.5, path: [], pi: 0, dir: 4, animT: (zi + z.staff.length) * 0.37, idleT: 1.0, wob: 0 };
    z.staff.push(s);
    return s;
  }

  function spawnToken(zi, z, firstRoom) {
    if (!z.dock) return;
    var dd = roomDoor(firstRoom);
    var path = findPath(z, z.dock.nx, z.dock.ny, dd.cx, dd.cy);
    if (path === null) return;
    var t = { id: 'tk' + (++tokenId), uid: 't' + (++state.seq), roomUid: firstRoom.uid, state: 'move', dest: 'room',
              prog: 0, paid: 0, x: z.dock.nx + 0.5, y: z.dock.ny + 0.5, path: path, pi: 0, tier: tierIndex(zi, firstRoom) };
    if(zi===2&&networkOf(state).pending>0){t.contract=true;state.network.pending--;}
    z.tokens.push(t);
  }

  function advanceAlong(ent, dt, spd) {
    if (!ent.path || !ent.path.length) return true;
    var remain = spd * dt;
    while (remain > 0 && ent.pi < ent.path.length) {
      var tx = ent.path[ent.pi][0], ty = ent.path[ent.pi][1];
      var cx = tx + 0.5, cy = ty + 0.5;
      var dx = cx - ent.x, dy = cy - ent.y;
      var d = Math.sqrt(dx * dx + dy * dy);
      if (d <= remain + 1e-6) { ent.x = cx; ent.y = cy; ent.pi++; remain -= d; if (d > 1e-6) { ent.vx = dx; ent.vy = dy; } }
      else { ent.x += dx / d * remain; ent.y += dy / d * remain; ent.vx = dx; ent.vy = dy; remain = 0; }
    }
    if (ent.pi >= ent.path.length) { ent.path = []; ent.pi = 0; return true; }
    return false;
  }

  function addFloatAt(wx, wz, txt, color, zi, ttl) {
    zi=zi===undefined?state.cur:zi;var now=nowMs(),m=String(txt).match(/(?:^|\s)\+([\d,]+)원$/);
    if(m){var amt=Number(m[1].replace(/,/g,''));if(amt>0){var q=incomeFloats[zi];receiptDiag.sumIn+=amt;receiptDiag.events++;if(q&&now-q.start<850){q.amount+=amt;q.t0=now;receiptDiag.merged++;}else incomeFloats[zi]={amount:amt,start:now,t0:now};receiptDiag.sumShown+=amt;return;}}
    floatList=floatList.filter(function(f){return f.zi!==zi;});
    floatList.push({x:wx,z:wz,txt:txt,color:color||'#ffe08a',t0:now,ttl:ttl||1300,zi:zi});
  }

  /* M6.8.1 출고 창고(버퍼) — 완성 박스가 적재되고, 자동 트럭이 도착해 운송직원이 싣고 출발하면 정산된다 */
  function unloadToken(zi, z, t) {
    var wh = z.wh; if (!wh) return true;
    if (wh.n >= whCapOf(z)) return false;            /* 창고 만적 → 도크 앞 대기(hold) */
    var pay = Math.round(t.paid || 0);
    wh.n += 1; wh.val += pay;if(zi===2&&t.contract)wh.contractN=(wh.contractN||0)+1;
    // Pending receipts displayed only in warehouse information.
    return true;
  }

  /* M6.8.4 — 출고 정산(원자적): voyage id 를 기록하고 즉시 saveNow() 로 저장해 reload 이중 입금을 막는다.
     M6.8.9 — 수동 출고 경로 제거: 정산은 자동 트럭 출발(settleTruck) 한 곳에서만 일어난다. */
  var lastSettle = { id: 0, pay: 0, n: 0, at: 0, zi: 0 };
  var cashPulse = null;

  function startTruck(zi, z) {
    if (!z.truck) z.truck = defaultTruck();
    var tr = z.truck; if (!z.wh || z.wh.n <= 0) return false;
    if (tr.st !== 'idle') return false;
    tr.id = (tr.id || 0) + 1;
    tr.st = 'arrive'; tr.mode=zi===2?tradeMode(z):null; tr.t = 0; tr.ld = 0; tr.val = 0;tr.contractN=0; tr.loadT = 0; tr.waitT = 0;
    tr.settledId = tr.id - 1;
    sfx('tap');
    return true;
  }
  function settleTruck(zi, z) {
    var tr = z.truck; if (!tr || tr.settledId===tr.id) return 0;
    var part=settlementParts(zi,z,tr.val),n=tr.ld||0;
    var snapshot={cash:state.cash,shipped:z.shipped,earned:z.earned,truck:Object.assign({},tr),autoT:z.wh.autoT,news:newsSnapshot(),network:Object.assign({},networkOf(state)),industry:JSON.parse(JSON.stringify(industryOf(state)))};
    part=businessSettlement(zi,z,n,part);var pay=part.net;
    tr.settledId=tr.id;
    if(pay<=0&&n<=0)return 0;
    state.cash+=pay;z.shipped+=n;z.earned+=pay;tr.lastId=tr.id;tr.lastPay=pay;tr.lastGross=part.gross;tr.lastCost=part.cost;tr.lastN=n;
    tr.combo=n>=TRUCK_CAP?((tr.combo||0)+1):0;if(tr.combo>=2)tr.comboAt=nowMs();
    z.wh.autoT=AUTO_TRUCK_EVERY;
    headline('first-settle-'+zi,ZONES[zi].name+' 첫 '+workflow(zi).done,workflow(zi).unit+' '+n+'건 완료 · 순수익 '+fmt(pay)+'원');
    if(zi===0)networkIssue(n);if(zi===2)networkSettle(tr,n,pay);
    cityStoryLinks();
    if(!saveNow()){
      state.cash=snapshot.cash;z.shipped=snapshot.shipped;z.earned=snapshot.earned;Object.assign(tr,snapshot.truck);
      z.wh.autoT=snapshot.autoT;state.network=snapshot.network;state.industry=snapshot.industry;restoreNewsSnapshot(snapshot.news);tr.st='ready';tr.t=Math.max(0,TRUCK_READY_T-.25);warnSave();return 0;
    }
    lastSettle={id:tr.id,pay:pay,n:n,at:nowMs(),zi:zi,gross:part.gross,cost:part.cost};
    if(z.dock)addFloatAt(z.dock.x+.95,z.dock.y+1.35,workflow(zi).symbol+' +'+fmt(pay)+'원','#ffe066',zi,1900);
    truckFx.push({zi:zi,t0:nowMs(),dur:1500,pay:pay,n:n,voyage:tr.id,arc:true});if(truckFx.length>8)truckFx.shift();
    cashPulse={from:state.cash-pay,to:state.cash,t0:nowMs(),dur:800};sfx('coin');return pay;
  }
  function tickTruck(zi, z, dt) {
    var tr = z.truck; if (!tr || tr.st === 'idle') return;
    tr.t += dt;
    if (tr.st === 'arrive') {
      if (tr.t >= serviceTime(zi,z,TRUCK_ARRIVE_T)) { tr.st = 'load'; tr.t = 0; tr.loadT = 0; tr.waitT = 0; }
    } else if (tr.st === 'load') {
      tr.loadT += dt; tr.waitT += dt;
      var cap = tr.cap || TRUCK_CAP;
      if ((tr.ld || 0) >= cap) { tr.st = 'ready'; tr.t = 0; }
      else if ((tr.ld || 0) > 0 && z.wh.n <= 0 && tr.waitT >= TRUCK_EMPTY_WAIT) { tr.st = 'ready'; tr.t = 0; }
      else if ((tr.ld || 0) <= 0 && z.wh.n <= 0 && tr.waitT >= 1.5) { tr.st = 'depart'; tr.t = 0; tr.settledId = tr.id; tr.lastPay = 0; tr.lastN = 0; }
      else if (tr.loadT >= TRUCK_LOAD_MAX_WAIT && tr.waitT >= 1.0) { tr.st = 'ready'; tr.t = 0; }
    } else if (tr.st === 'ready') {
      if (tr.t >= TRUCK_READY_T) { tr.st = 'depart'; tr.t = 0; settleTruck(zi, z); }   /* 먼저 depart 로 전이한 뒤 정산·저장(저장본이 ready 면 재정산 위험) */
    } else if (tr.st === 'depart') {
      if (tr.t >= serviceTime(zi,z,TRUCK_DEPART_T)) { tr.st = 'idle'; tr.t = 0; tr.ld = 0; tr.val = 0;tr.contractN=0; }
    }
  }

  function tickZoneWh(zi, z, dt) {
    var wh = z.wh; if (!wh) return;
    if (!z.truck) z.truck = defaultTruck();
    var tr = z.truck;
    wh.autoT -= dt;
    if (wh.autoT <= 0) {
      wh.autoT = AUTO_TRUCK_EVERY;
      if (wh.n > 0) {
        if (tr.st === 'idle') startTruck(zi, z);
        else if (tr.st === 'load') tr.waitT = Math.max(tr.waitT, TRUCK_EMPTY_WAIT);   /* 자동 트럭 시계가 오면 서둘러 마무리 */
      } else wh.autoT = Math.min(wh.autoT, 6);
    }
    tickTruck(zi, z, dt);
  }
  function courierCount(z) { var n = 0; if (!z.crew) return 0; for (var i = 0; i < z.crew.length; i++) if (z.crew[i].kind === 'courier') n++; return n; }
  function cleanerCount(z) { var n = 0; if (!z.crew) return 0; for (var i = 0; i < z.crew.length; i++) if (z.crew[i].kind === 'cleaner') n++; return n; }
  function cleanBuffOn(z) { return (z.clean === undefined ? CLEAN_MAX : z.clean) >= CLEAN_BUFF; }
  function crewSpeedMul(z) { return cleanBuffOn(z) ? BUFF_LOAD_MUL : 1.0; }
  /* 청소 루프 — 공장(복도·공정실·창고·트럭 자리) 바운딩 박스 바깥 외곽 링 */
  function cleanRing(z) {
    var minx = COLS, maxx = -1, miny = ROWS, maxy = -1;
    var i;
    for (i = 0; i < z.corridor.length; i++) { minx = Math.min(minx, z.corridor[i][0]); maxx = Math.max(maxx, z.corridor[i][0]); miny = Math.min(miny, z.corridor[i][1]); maxy = Math.max(maxy, z.corridor[i][1]); }
    for (i = 0; i < z.rooms.length; i++) { var r = z.rooms[i]; minx = Math.min(minx, r.bx); maxx = Math.max(maxx, r.bx + 1); miny = Math.min(miny, r.by); maxy = Math.max(maxy, r.by + 1); }
    if (z.dock) { minx = Math.min(minx, z.dock.x); maxx = Math.max(maxx, z.dock.x); miny = Math.min(miny, z.dock.y); maxy = Math.max(maxy, z.dock.y + 1); }
    if (maxx < 0) return [[1, 1], [COLS - 1, 1], [COLS - 1, ROWS - 1], [1, ROWS - 1]];
    /* M6.8.5 출고 전용 도로(x = dock.x-1 열)는 청소 루프의 서쪽 변보다 안쪽이다 — 차선 중앙이 아니라 차선 바깥 연석을 돈다 */
    var x0 = z.dock ? clamp(Math.min(minx - 0.55, z.dock.x - 1 - 0.34), 0.12, COLS - 1) : clamp(minx - 0.55, 0.2, COLS - 1);
    var x1 = clamp(maxx + 1.55, 1, COLS - 0.2);
    var z0 = clamp(miny - 0.55, 0.2, ROWS - 1), z1 = clamp(maxy + 1.55, 1, ROWS - 0.2);
    return [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
  }
  function ringLen(R) { var L = 0; for (var i = 0; i < 4; i++) { var a = R[i], b = R[(i + 1) % 4]; L += Math.hypot(b[0] - a[0], b[1] - a[1]); } return L || 1; }
  function ringPoint(R, fr) {
    var L = ringLen(R), d = ((fr % 1) + 1) % 1 * L;
    for (var i = 0; i < 4; i++) {
      var a = R[i], b = R[(i + 1) % 4]; var s = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (d <= s || i === 3) { var u = s > 0 ? clamp(d / s, 0, 1) : 0; return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]; }
      d -= s;
    }
    return R[0];
  }
  function ensureDust(z) {
    if (z.dust) return z.dust;
    var R = cleanRing(z); var fr = [0.06, 0.22, 0.40, 0.58, 0.76, 0.91];
    var arr = [];
    for (var i = 0; i < DUST_N; i++) { var p = ringPoint(R, fr[i]); arr.push({ x: p[0], y: p[1], dirty: i < 2, seed: i * 1.7 + 0.3 }); }
    z.dust = arr; return arr;
  }
  var foamList = [];   /* 청소 거품·반짝이·먼지 연출 */
  function addFoam(x, y, type, zi) {
    foamList.push({ x: x, y: y, type: type || 'foam', t0: nowMs(), ttl: type === 'dust' ? 700 : 1100, zi: zi === undefined ? state.cur : zi });
    if (foamList.length > 40) foamList.shift();
  }
  function tickCourier(zi, z, c, dt) {
    var d = z.dock; if (!d) return;
    var tr = z.truck || defaultTruck();
    /* M6.8.4 동선 분리 — 복도 타일(정비·통행)을 침범하지 않는 창고 픽업칸 ↔ 도크 상차칸 전용 레인 */
    var pick = { x: d.x + 0.85, y: d.y + 0.92 };      /* 창고 픽업칸 (창고 남동쪽 모서리) */
    var pacePt = { x: d.x + 0.3, y: d.y + 0.92 };     /* 대기 중 서성이는 지점 (창고 문 앞) */
    /* M6.8.5 도크 앞 apron — 도로 차선에 정차한 트럭 짐칸 옆 (예전: 복도 쪽 truckPt (d.x+0.62, d.y+1.28)) */
    var truckPt = { x: d.x + 0.10, y: TRUCK_PARK_Z - 0.10 };
    var tx, ty, spd;
    if (c.state === 'wait' || c.state === 'pace') {
      /* 트럭이 상차 중이고 창고에 박스가 있으면 집하점으로 → 박스 들고 트럭으로 */
      if (tr.st === 'load' && z.wh.n > 0) {
        var dp0 = Math.hypot(c.x - pick.x, c.y - pick.y);
        if (dp0 < 0.22) {
          c.state = 'toTruck'; c.carry = true;
          c.boxVal = z.wh.n === 1 ? Math.round(z.wh.val) : Math.round(z.wh.val / z.wh.n);
          c.x = pick.x; c.y = pick.y;
          return;
        }
        tx = pick.x; ty = pick.y; spd = COURIER_EMPTY_SPD;
        moveCrewTo(c, tx, ty, spd, dt);
        return;
      }
      /* 트럭 없을 때: 집하점↔대기점을 천천히 오가며 대기 (고정 정체 없음) */
      var tgt = c.paceI % 2 ? pacePt : pick;
      if (moveCrewTo(c, tgt.x, tgt.y, COURIER_PACE_SPD, dt)) c.paceI = (c.paceI + 1) % 2;
      return;
    }
    if (c.state === 'toTruck') {
      spd = COURIER_CARRY_SPD * crewSpeedMul(z);
      if (moveCrewTo(c, truckPt.x, truckPt.y, spd, dt)) {
        /* 짐칸에 상차 */
        if (tr.st === 'load' && z.wh.n > 0) {
          var v = Math.min(c.boxVal || 0, Math.round(z.wh.val));
          z.wh.n -= 1; z.wh.val = Math.max(0, Math.round(z.wh.val) - v);
          tr.ld = (tr.ld || 0) + 1; tr.val = Math.round(tr.val || 0) + v; tr.waitT = 0;
          if(zi===2&&(z.wh.contractN||0)>0){z.wh.contractN--;tr.contractN=(tr.contractN||0)+1;}
          addFloatAt(truckPt.x, truckPt.y - 0.2, '📦 ' + tr.ld + '/' + (tr.cap || TRUCK_CAP), '#9fe8ff', zi, 800);
          sfx('tap');
        }
        c.carry = false; c.state = 'toWh';
      }
      return;
    }
    if (c.state === 'toWh') {
      if (moveCrewTo(c, pick.x, pick.y, COURIER_EMPTY_SPD, dt)) { c.state = 'wait'; }
      return;
    }
  }
  function moveCrewTo(c, tx, ty, spd, dt) {
    var dx = tx - c.x, dy = ty - c.y; var dist = Math.hypot(dx, dy);
    var step = spd * dt;
    if (dist <= Math.max(0.03, step)) { c.x = tx; c.y = ty; c.vx = dx; c.vy = dy; c.animT += dt; return true; }
    c.x += dx / dist * step; c.y += dy / dist * step; c.vx = dx; c.vy = dy; c.animT += dt;
    return false;
  }
  function tickCleaner(zi, z, c, dt) {
    var R = cleanRing(z);
    var tgt = R[c.ci % 4];
    c.trailT = (c.trailT || 0) + dt;
    if (c.trailT >= 0.26) { c.trailT = 0; addFoam(c.x, c.y, 'foam', zi); }
    if (moveCrewTo(c, tgt[0], tgt[1], CLEANER_SPD, dt)) {
      c.ci = (c.ci + 1) % 4;
      addFoam(c.x, c.y, 'foam', zi);
    }
    /* 먼지 뭉치 제거 — 청소직원이 가까이 지나가면 거품 자국·반짝이와 함께 사라진다 */
    var dust = ensureDust(z);
    for (var i = 0; i < dust.length; i++) {
      var sp = dust[i]; if (!sp.dirty) continue;
      if (Math.hypot(c.x - sp.x, c.y - sp.y) <= 0.62) {
        sp.dirty = false;
        z.clean = Math.min(CLEAN_MAX, (z.clean === undefined ? CLEAN_MAX : z.clean) + CLEAN_GAIN);
        addFoam(sp.x, sp.y, 'spark', zi);
        addFloatAt(sp.x, sp.y, '✨', '#b8ffd8', zi, 900);
        sfx('tap');
      }
    }
  }
  function tickCrew(zi, z, dt) {
    if (!z.crew) z.crew = [];
    /* 청결도: 시간이 지나면 먼지가 늘어 조금씩 떨어지고(벌칙 없음), 청소직원이 닦으면 회복 */
    if (z.clean === undefined) z.clean = CLEAN_MAX;
    z.dirtT = (z.dirtT || 0) + dt;
    if (z.dirtT >= DIRT_EVERY) {
      z.dirtT = 0;
      var dust = ensureDust(z);
      for (var i = 0; i < dust.length; i++) {
        if (!dust[i].dirty) {
          dust[i].dirty = true;
          z.clean = Math.max(0, z.clean - DIRT_LOSS);
          addFoam(dust[i].x, dust[i].y, 'dust', zi);
          break;
        }
      }
    }
    for (var k = 0; k < z.crew.length; k++) {
      var c = z.crew[k];
      if (c.kind === 'courier') tickCourier(zi, z, c, dt);
      else if (c.kind === 'cleaner') tickCleaner(zi, z, c, dt);
    }
  }

  function tickZone(zi, z, dt) {
    if (!z.unlocked) return;
    var i, t, r, def;
    /* M6.9.0 구역 생산 타입 분리 — 소프트회사(2구역)는 박스·트럭 대신 프로젝트 출시 루프 */
    if (zi === SOFT_ZONE) {
      tickSeats(zi, z, dt);
      tickProject(zi, z, dt);
      tickStaff(zi, z, dt, []);
      /* M6.9.16 회의실·탕비실·휴게실 왕복 — 착석 직원만 대상(처리량 이중 계산 0) */
      tickMeeting(zi, z, dt);
      return;
    }
    var route = routeOf(z);
    var belt = zoneBeltSpeed(z);

    /* 1) 토큰 생성 */
    if (route.length && z.corridor.length && z.dock) {
      z.spawnT -= dt;
      if (z.spawnT <= 0) {
        if (z.tokens.length < MAX_TOKENS) { spawnToken(zi, z, route[0]); z.spawnT = SPAWN_EVERY; }
        else z.spawnT = 0.6;
      }
    }

    /* 2) 이동 중 토큰 (컨베이어 벨트 속도 = 로봇·엔지니어 수에 따라 가속) */
    for (i = z.tokens.length - 1; i >= 0; i--) {
      t = z.tokens[i];
      if (t.state === 'hold') { if (unloadToken(zi, z, t)) z.tokens.splice(i, 1); continue; }
      if (t.state !== 'move') continue;
      var arrived = advanceAlong(t, dt, TOKEN_SPD * belt);
      if (!arrived) continue;
      if (t.dest === 'dock') {
        if (unloadToken(zi, z, t)) z.tokens.splice(i, 1);
        else t.state = 'hold';
        continue;
      }
      t.state = 'queue'; t.prog = 0;
      t.tier = tierIndex(zi, z.rooms.filter(function (rr) { return rr.uid === t.roomUid; })[0] || {});
    }

    /* 3) 대기열 집계 */
    var q = {}; var i2;
    for (i2 = 0; i2 < z.tokens.length; i2++) {
      t = z.tokens[i2];
      if (t.roomUid && (t.state === 'queue' || t.state === 'process')) q[t.roomUid] = (q[t.roomUid] || 0) + 1;
    }

    /* 4) 공정 처리 */
    for (r = 0; r < z.rooms.length; r++) {
      var rm = z.rooms[r]; def = roomDef(zi, rm);
      if (!def) continue;
      var at = null;
      if (rm.active) { for (i2 = 0; i2 < z.tokens.length; i2++) if (z.tokens[i2].id === rm.active) { at = z.tokens[i2]; break; } if (!at) rm.active = null; }
      if (!at) {
        for (i2 = 0; i2 < z.tokens.length; i2++) {
          t = z.tokens[i2];
          if (t.state === 'queue' && t.roomUid === rm.uid) { t.state = 'process'; t.prog = 0; rm.active = t.id; at = t; break; }
        }
      }
      if (!at) continue;
      var rate = roomRate(zi, z, rm);
      at.prog += rate * dt;
      if (at.prog >= 1) {
        at.paid += roomPer(zi, rm, def); at.prog = 0;
        at.tier = tierIndex(zi, rm);
        rm.active = null; rm.done = (rm.done || 0) + 1;
        if(zi===3)gameWork(rm);
        var idx = route.indexOf(rm); var nxt = (idx >= 0) ? route[idx + 1] : null;
        if (nxt) {
          var nd = roomDoor(nxt);
          var pth = findPath(z, Math.floor(at.x), Math.floor(at.y), nd.cx, nd.cy);
          at.roomUid = nxt.uid; at.state = 'move'; at.dest = 'room'; at.path = pth || []; at.pi = 0;
          if (pth === null) { at.state = 'queue'; } /* 통로가 끊기면 대기 */
        } else {
          var pd = findPath(z, Math.floor(at.x), Math.floor(at.y), z.dock.nx, z.dock.ny);
          at.roomUid = null; at.state = 'move'; at.dest = 'dock'; at.path = pd || []; at.pi = 0;
          if (pd === null) { if (!unloadToken(zi, z, at)) at.state = 'hold'; else z.tokens.splice(z.tokens.indexOf(at), 1); }
        }
      }
    }

    tickZoneWh(zi, z, dt);
    if (zi === SOFT_ZONE) tickSeats(zi, z, dt);
    tickStaff(zi, z, dt, route);
    tickCrew(zi, z, dt);
    /* M6.9.16 게임회사(4구역)도 사무실·회의실 왕복 — 일반 staff 중 이동 아닌 자 재자 대상 */
    if (zi === 3) tickMeetingGame(zi, z, dt);
  }
  /* 게임회사(4구역) 직원 왕복 — 소프트와 같은 상태머신을 일반 staff(state work/idle/patrol)에 적용 */
  function tickMeetingGame(zi, z, dt) {
    if (!z.meetingT) z.meetingT = 10 + Math.random() * 12;
    if (!z.meeting || !z.meeting.active) {
      z.meetingT -= dt;
      if (z.meetingT <= 0) {
        var pool = z.staff.filter(function (s) { return s.state === 'work' || s.state === 'idle' || s.state === 'patrol'; });
        if (pool.length >= 2) {
          var n = Math.min(pool.length, MEETING_PARTICIPANTS[Math.floor(Math.random() * MEETING_PARTICIPANTS.length)]);
          var crew = [];
          for (var i = 0; i < n; i++) {
            var k = Math.floor(Math.random() * pool.length);
            var s = pool.splice(k, 1)[0];
            s.prevState = s.state; s.prevRoomUid = s.roomUid;
            s.roomUid = null; s.state = 'toMeeting'; s.meetT = 0;
            var tgt = i % 2 ? { x: meetingAnchor(zi).x2, y: meetingAnchor(zi).y2 } : { x: meetingAnchor(zi).x, y: meetingAnchor(zi).y };
            s.meetTarget = tgt;
            crew.push(s.uid);
          }
          z.meeting = { active: true, kind: 'meeting', phase: 'walk', t: 0, crew: crew,
            dur: MEETING_MIN_T + Math.random() * (MEETING_MAX_T - MEETING_MIN_T),
            text: MEET_BUBBLES[Math.floor(Math.random() * MEET_BUBBLES.length)] };
        } else z.meetingT = 6;
      }
      return;
    }
    var m = z.meeting; m.t += dt;
    var arr = (m.crew || []).map(function (uid) { return z.staff.filter(function (s) { return s.uid === uid; })[0]; }).filter(function (s) { return s; });
    var anchor = meetingAnchor(zi);
    if (m.phase === 'walk') {
      for (var a2 = 0; a2 < arr.length; a2++) {
        var s2 = arr[a2], tgt = s2.meetTarget;
        var dx = tgt.x - s2.x, dy = tgt.y - s2.y, d = Math.hypot(dx, dy);
        if (d > 0.02) {
          var step = STAFF_SPD * 0.8 * dt;
          if (d <= Math.max(0.03, step)) { s2.x = tgt.x; s2.y = tgt.y; }
          else { s2.x += dx / d * step; s2.y += dy / d * step; }
          s2.animT += dt;
        }
      }
      if (arr.length && arr.every(function (s) { var t3 = s.meetTarget; return Math.hypot(t3.x - s.x, t3.y - s.y) <= 0.06; })) { m.phase = 'sit'; m.t = 0; }
    } else if (m.phase === 'sit') {
      for (var a3 = 0; a3 < arr.length; a3++) { arr[a3].state = 'meeting'; arr[a3].animT += dt; }
      if (m.t >= m.dur) { m.phase = 'return'; m.t = 0; }
    } else if (m.phase === 'return') {
      for (var a4 = 0; a4 < arr.length; a4++) {
        var s3 = arr[a4];
        s3.state = s3.prevState === 'work' && s3.prevRoomUid && roomByUid(z, s3.prevRoomUid) ? 'idle' : 'idle';
        s3.roomUid = null; s3.idleT = 0.2; s3.meetTarget = null;
        s3.meetBuff = { until: nowMs() + 30000, mul: 1 + MEETING_BUFF };
      }
      z.meeting = null; z.meetingT = MEETING_PERIOD_MIN + Math.random() * (MEETING_PERIOD_MAX - MEETING_PERIOD_MIN);
    }
  }

  /* M6.8.4 순회 정비 목적지 — 다른 공정실 문 앞(여럿) 또는 옆 통로 칸(1개) */
  function pickMaintSpot(z, route, rm, s) {
    var i, j;
    if (route.length > 1) {
      s.maintI = ((s.maintI === undefined ? 0 : s.maintI) + 1) % route.length;
      var nr = route[s.maintI];
      if (nr && nr.uid !== rm.uid) {
        var dd0 = roomDoor(nr);
        var p0 = findPath(z, Math.floor(s.wHome.x), Math.floor(s.wHome.y), dd0.cx, dd0.cy);
        if (p0 && p0.length >= 2) {
          /* 경로 중간에서 한 칸 옆 정비 스팟까지 (왕복이 보이게) */
          var mid = p0[Math.min(p0.length - 1, Math.max(0, Math.floor(p0.length * 0.6)))];
          return [mid[0] + 0.5, mid[1] + 0.5];
        }
      }
    }
    var drow = roomDoor(rm);
    var nb = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    var cands = [];
    for (i = 0; i < 4; i++) {
      var tx = drow.cx + nb[i][0], ty = drow.cy + nb[i][1];
      if (!isCorridorTile(z, tx, ty)) continue;
      if (tx === drow.cx && ty === drow.cy) continue;
      cands.push([tx + 0.5, ty + 0.5]);
    }
    if (!cands.length) return null;
    s.maintI = ((s.maintI === undefined ? -1 : s.maintI) + 1) % cands.length;
    return cands[s.maintI];
  }

  function tickStaff(zi, z, dt, route) {
    var i, j, s, r;
    /* M6.8.8 소프트 공정실은 자리(좌석) 기반 — 일반 작업자 배정/재배치는 소프트가 아닌 공정실만 본다 */
    if (zi === SOFT_ZONE) {
      route = route.filter(function (rr) { return !isSoftDef(roomDef(zi, rr)); });
    }
    var q = {}; var w = {};
    for (i = 0; i < z.tokens.length; i++) {
      var t = z.tokens[i];
      if (t.roomUid && (t.state === 'queue' || t.state === 'process')) q[t.roomUid] = (q[t.roomUid] || 0) + 1;
    }
    for (i = 0; i < z.staff.length; i++) {
      s = z.staff[i];
      if (s.roomUid && (s.state === 'work' || s.state === 'move')) w[s.roomUid] = (w[s.roomUid] || 0) + STAFF_KINDS[s.kind].power;
    }
    function release(s2, rmUid) {
      if (rmUid && w[rmUid] !== undefined) w[rmUid] = Math.max(0, w[rmUid] - STAFF_KINDS[s2.kind].power);
      s2.roomUid = null; s2.state = 'idle'; s2.idleT = 1.2 + ((s2.animT * 7) % 2.2); s2.patrolRoom = null;
    }
    function wander(s2) {
      /* M6.8.4 — 작업자·엔지니어는 제자리에 서 있지 않고 보유 공정실을 순회하며 정비(렌치 톡톡) */
      if ((s2.kind === 'worker' || s2.kind === 'engineer') && route.length) {
        s2.patrolI = ((s2.patrolI === undefined ? -1 : s2.patrolI) + 1) % route.length;
        var pr = route[s2.patrolI]; var pdd = roomDoor(pr);
        var pp = findPath(z, Math.floor(s2.x), Math.floor(s2.y), pdd.cx, pdd.cy);
        if (pp && pp.length) {
          s2.path = pp; s2.pi = 0; s2.state = 'move'; s2.roomUid = null; s2.patrolRoom = pr.uid; s2.patrolT = 0;
          s2.idleT = 0.8; return;
        }
        if (pp && !pp.length) { s2.state = 'patrol'; s2.patrolRoom = pr.uid; s2.patrolT = 0; s2.dir = dirToRoom(pdd); s2.roomUid = null; return; }
      }
      var c = z.corridor[Math.floor((s2.animT * 13 + s2.x * 7 + s2.y * 3) % 1 * z.corridor.length)] || z.corridor[0];
      if (!c) { s2.idleT = 2; return; }
      var p = findPath(z, Math.floor(s2.x), Math.floor(s2.y), c[0], c[1]);
      if (p && p.length) { s2.path = p; s2.pi = 0; s2.state = 'move'; s2.roomUid = null; s2.idleT = 1.0; }
      else s2.idleT = 2.0;
    }
    for (i = 0; i < z.staff.length; i++) {
      s = z.staff[i];
      if (s.state === 'seated' || s.state === 'seatwalk') continue;   /* M6.8.8 자리 직원은 tickSeats 가 관리 */
      if (s.state === 'work') {
        var rm = s.roomUid ? roomByUid(z, s.roomUid) : null;
        if (!rm) { release(s, s.roomUid); }
        else if ((w[rm.uid] || 0) > capacityWeight(rm) + 0.001) { release(s, s.roomUid); }
        else if (!(q[rm.uid] > 0)) {
          /* 큰곰 자리를 지킨다 — 잠시 한가해져도 2초가량 그 공정실에 머무른다 */
          s.linger = (s.linger === undefined ? 2.2 : s.linger) - dt;
          if (s.linger <= 0) release(s, s.roomUid);
        } else {
          s.linger = 2.2;
          /* M6.8.4 — 작업자·엔지니어는 붙어 있는 동안에도 잠시씩 자리를 옮겨 정비 점검(렌치 톡톡)을 한다.
             상태는 'work' 그대로 유지(공정 처리율 불변) — 자리만 문 앞 ↔ 옆 공정실/통로 칸을 오간다. */
          var sk = STAFF_KINDS[s.kind];
          if (sk && !sk.spr) {
            var drow = roomDoor(rm);
            if (s.wRoom !== rm.uid) { s.wRoom = rm.uid; s.wHome = { x: drow.cx + 0.5, y: drow.cy + 0.5 }; s.wMode = 'stay'; s.wT = 1.4 + ((s.animT * 5) % 2.2); s.wtx = s.x; s.wty = s.y; }
            s.wT = (s.wT === undefined ? 1.5 : s.wT) - dt;
            if (s.wMode === 'stay' || s.wMode === 'go' || s.wMode === 'back') {
              if (s.wMode === 'stay') {
                if (s.wT <= 0) {
                  var spot = pickMaintSpot(z, route, rm, s);
                  if (spot) { s.wMode = 'go'; s.wtx = spot[0]; s.wty = spot[1]; s.wT = 4.0; }
                  else s.wT = 2.0;
                }
              } else {
                var mvx = s.wtx - s.x, mvy = s.wty - s.y; var mvd = Math.hypot(mvx, mvy);
                var mstep = STAFF_SPD * 0.72 * dt;
                if (mvd <= Math.max(0.02, mstep)) {
                  s.x = s.wtx; s.y = s.wty; s.vx = mvx; s.vy = mvy;
                  if (s.wMode === 'go') { s.wMode = 'tap'; s.wT = 1.7; }
                  else { s.wMode = 'stay'; s.wT = 2.4 + ((s.animT * 3) % 1.8); }
                } else {
                  s.x += mvx / mvd * mstep; s.y += mvy / mvd * mstep; s.vx = mvx; s.vy = mvy; s.animT += dt;
                }
              }
            } else if (s.wMode === 'tap') {
              s.animT += dt;
              if (s.wT <= 0) { s.wMode = 'back'; s.wtx = s.wHome.x; s.wty = s.wHome.y; s.wT = 4.0; }
            }
          }
        }
      } else if (s.state === 'patrol') {
        /* M6.8.4 순회 정비 — 공정실 문 앞에서 렌치 톡톡 (2.4초) */
        s.patrolT = (s.patrolT || 0) + dt;
        s.animT += dt;
        if (s.patrolT >= 2.4) { s.state = 'idle'; s.idleT = 0.5 + ((s.animT * 5) % 1.2); s.patrolRoom = null; }
      } else if (s.state === 'move') {
        var arrived = advanceAlong(s, dt, STAFF_SPD);
        if (s.roomUid) {
          var rr = roomByUid(z, s.roomUid);
          if (!rr) { release(s, s.roomUid); }
          else if (arrived) {
            var dr = roomDoor(rr);
            s.x = dr.cx + 0.5; s.y = dr.cy + 0.5; s.state = 'work';
            s.dir = dirToRoom(dr);
            s.linger = 2.2;
          }
        } else if (arrived && s.patrolRoom) {
          var prr = roomByUid(z, s.patrolRoom);
          if (prr) { s.state = 'patrol'; s.patrolT = 0; s.dir = dirToRoom(roomDoor(prr)); }
          else { s.state = 'idle'; s.idleT = 1.0; s.patrolRoom = null; }
        } else if (arrived) { s.state = 'idle'; s.idleT = 1.0 + ((s.animT * 5) % 2.0); }
      } else { /* idle */
        s.idleT -= dt;
        if (s.idleT <= 0) wander(s);
      }
    }
    /* 재배치: 한 공정실에 작업자가 몰려 있고(가동률 차이 0.5↑) 다른 공정실이 비었으면 한 명을 빼서 보낸다 */
    var maxR = null, minR = null;
    for (i = 0; i < route.length; i++) {
      r = route[i];
      if (!((q[r.uid] || 0) > 0)) continue;
      var fr = (w[r.uid] || 0) / capacityWeight(r);
      if ((w[r.uid] || 0) > 0 && (!maxR || fr > (w[maxR.uid] || 0) / capacityWeight(maxR))) maxR = r;
      if (!minR || fr < (w[minR.uid] || 0) / capacityWeight(minR)) minR = r;
    }
    if (maxR && minR && maxR !== minR) {
      var fmax = (w[maxR.uid] || 0) / capacityWeight(maxR), fmin = (w[minR.uid] || 0) / capacityWeight(minR);
      if (fmax - fmin >= 0.5001) {
        for (i = 0; i < z.staff.length; i++) {
          s = z.staff[i];
          if (s.roomUid === maxR.uid && (s.state === 'work' || s.state === 'move')) { release(s, maxR.uid); break; }
        }
      }
    }
    /* 배정: 비어 있는 작업자를 가동률(배정/정원)이 가장 낮은 공정실부터 채우고, 같으면 대기열 많은 곳 우선 */
    for (i = 0; i < z.staff.length; i++) {
      s = z.staff[i];
      if (!(s.state === 'idle' || s.state === 'patrol' || (s.state === 'move' && !s.roomUid))) continue;
      var bestR = null, bestF = 1e9, bestQ = -1;
      for (j = 0; j < route.length; j++) {
        r = route[j];
        if (!((q[r.uid] || 0) > 0)) continue;
        if ((w[r.uid] || 0) + 0.001 >= capacityWeight(r)) continue;
        var fr2 = (w[r.uid] || 0) / capacityWeight(r);
        if (fr2 < bestF - 1e-9 || (Math.abs(fr2 - bestF) <= 1e-9 && (q[r.uid] || 0) > bestQ)) { bestF = fr2; bestR = r; bestQ = q[r.uid] || 0; }
      }
      if (!bestR) break;
      var dd = roomDoor(bestR);
      var pth = findPath(z, Math.floor(s.x), Math.floor(s.y), dd.cx, dd.cy);
      if (pth === null) continue;
      s.roomUid = bestR.uid; s.state = 'move'; s.path = pth; s.pi = 0; s.linger = 2.2; s.patrolRoom = null;
      w[bestR.uid] = (w[bestR.uid] || 0) + STAFF_KINDS[s.kind].power;
    }
  }

  /* ======================================================================
   * M6.9.16 — 회의실 왕복 상태머신 (GPT #684·#689 체크 반영)
   *  desk(착석 업무) → toMeeting(회의실로 걸어감, 이동 중 처리량 0 · 이중 계산 없음)
   *  → meeting(긴 테이블 착석·말풍선, 소폭 버프) → toDesk(복귀) → 자리 원자적 재할당
   *  저장 스키마 불변: 회의 상태는 저장하지 않고 reload 시 자리에서 재개(자리 유실 0).
   * ====================================================================== */
  var MEETING_PERIOD_MIN = 18, MEETING_PERIOD_MAX = 28;   /* 회의 시작 주기(초) */
  var MEETING_MIN_T = 3.0, MEETING_MAX_T = 6.0;           /* 회의 시간(초) */
  var MEETING_BUFF = 0.06;                                 /* 회의 완료 개발 속도 버프(6%) — 30초 */
  var MEETING_PARTICIPANTS = [2, 3];                       /* 2~3명씩 */
  var MEET_BUBBLES = ['일정 체크', '기획 OK!', '버그 회의', '밸런스 논의', '리뷰 준비', '스프린트!'];
  var SIDE_TRIP_CHANCE = 0.35;                             /* 회의 대신 탕비실/휴게실 방문 확률 */
  var SIDE_BUBBLES = { pantry: ['☕ 한잔!', '정수기 급水', '🥤 휴틈'], lounge: ['잠깐 쉬기', '🛋️ 눈 좀 쉬자', '🌿 상쾌'] };
  function meetingAnchor(zi) {
    /* 회의실(하단 가로 긴 방) 내부 좌석 — 3×3 그리드 아래 y=8.6~9.2 라인 */
    var L = officeLayout();
    var z0 = state.zones[zi];
    var baseX = z0 && z0.rooms.length ? clamp(Math.round(z0.rooms.reduce(function (a, r) { return a + r.bx + 1; }, 0) / z0.rooms.length), 2, 6) : 3;
    return {
      x: baseX - 1.2, y: 9.1,      /* 테이블 왼쪽 */
      x2: baseX + 1.2, y2: 9.1,    /* 테이블 오른쪽 */
      doorX: baseX, doorY: 7.9     /* 회의실 입구(상단 중앙) */
    };
  }
  function sideSpot(zi, kind) {
    /* 탕비실(중우 5,1) / 휴게실(좌하 1,5) 앞 대기 지점 */
    return kind === 'pantry' ? { x: 4.6, y: 2.6 } : { x: 1.4, y: 4.6 };
  }
  function pickMeetingCrew(zi, z) {
    /* 착석 중인 직원 중 회의 참석자 선정 — 자리 예약(seatwalk)·이미 회의 중인 사람 제외 */
    var seated = softSeatedStaff(z);
    var pool = seated.filter(function (it) { return it.staff.state === 'seated'; });
    if (pool.length < 2) return [];
    var n = MEETING_PARTICIPANTS[Math.floor(Math.random() * MEETING_PARTICIPANTS.length)];
    var picked = [], used = {};
    for (var i = 0; i < n && pool.length; i++) {
      var k = Math.floor(Math.random() * pool.length);
      var it = pool.splice(k, 1)[0];
      if (used[it.staff.uid]) continue;
      used[it.staff.uid] = 1; picked.push(it);
    }
    return picked;
  }
  function startMeetingTrip(zi, z) {
    if (z.meeting && z.meeting.active) return;
    var picked = pickMeetingCrew(zi, z);
    if (picked.length < 2) { z.meetingT = 4 + Math.random() * 6; return; }
    var side = Math.random() < SIDE_TRIP_CHANCE;
    var kind = side ? (Math.random() < 0.5 ? 'pantry' : 'lounge') : 'meeting';
    var spot = side ? sideSpot(zi, kind) : meetingAnchor(zi);
    var crew = picked.map(function (it, i) {
      var s = it.staff;
      s.state = side ? 'toSide' : 'toMeeting';
      s.meetRole = kind;
      s.meetT = 0;
      s.seatBack = { roomUid: it.room.uid, idx: it.seat, seatObj: it.seatObj };
      /* 자리를 원자적으로 해제(처리량 이중 계산 방지) — 복귀 시 autoSeatSoft가 재할당 */
      it.seatObj.st = 'empty'; it.seatObj.uid = null; it.seatObj.kind = null; it.seatObj.role = null; it.seatObj.t = 0;
      var tgt = side ? spot : (i % 2 ? { x: spot.x2, y: spot.y2 } : { x: spot.x, y: spot.y });
      s.meetTarget = tgt;
      return s;
    });
    z.meeting = { active: true, kind: kind, phase: 'walk', t: 0, crew: crew.map(function (s) { return s.uid; }), dur: 0 };
    if (kind === 'meeting') {
      z.meeting.dur = MEETING_MIN_T + Math.random() * (MEETING_MAX_T - MEETING_MIN_T);
      z.meeting.text = MEET_BUBBLES[Math.floor(Math.random() * MEET_BUBBLES.length)];
    } else {
      z.meeting.dur = 4.5 + Math.random() * 2;
      z.meeting.text = SIDE_BUBBLES[kind][Math.floor(Math.random() * SIDE_BUBBLES[kind].length)];
    }
  }
  function tickMeeting(zi, z, dt) {
    if (!z.meetingT) z.meetingT = 8 + Math.random() * 10;
    if (!z.meeting || !z.meeting.active) {
      z.meetingT -= dt;
      if (z.meetingT <= 0) startMeetingTrip(zi, z);
      return;
    }
    var m = z.meeting; m.t += dt;
    var arr = (m.crew || []).map(function (uid) { return softStaffByUid(z, uid); }).filter(function (s) { return s; });
    var anchor = m.kind === 'meeting' ? meetingAnchor(zi) : sideSpot(zi, m.kind);
    for (var i = 0; i < arr.length; i++) {
      var s = arr[i];
      var tgt = s.meetTarget || { x: anchor.x, y: anchor.y };
      var dx = tgt.x - s.x, dy = tgt.y - s.y, d = Math.hypot(dx, dy);
      if (m.phase === 'walk') {
        if (d > 0.02) {
          var spd = STAFF_SPD * 0.8, step = spd * dt;
          if (d <= Math.max(0.03, step)) { s.x = tgt.x; s.y = tgt.y; s.vx = dx; s.vy = dy; }
          else { s.x += dx / d * step; s.y += dy / d * step; s.vx = dx; s.vy = dy; }
          s.animT += dt;
        }
      }
    }
    var arrived = arr.length && arr.every(function (s) {
      var t2 = s.meetTarget || { x: anchor.x, y: anchor.y };
      return Math.hypot(t2.x - s.x, t2.y - s.y) <= 0.06;
    });
    if (m.phase === 'walk' && arrived) { m.phase = 'sit'; m.t = 0; }
    else if (m.phase === 'sit') {
      for (var j = 0; j < arr.length; j++) { arr[j].state = 'meeting'; arr[j].animT += dt; }
      if (m.t >= m.dur) { m.phase = 'return'; m.t = 0; }
    } else if (m.phase === 'return') {
      for (var j2 = 0; j2 < arr.length; j2++) {
        var s2 = arr[j2], back = s2.seatBack;
        if (s2.state === 'meeting') {
          s2.state = 'toDesk';
          /* 회의 버프(소폭 · 30초) */
          s2.meetBuff = { until: nowMs() + 30000, mul: 1 + MEETING_BUFF };
        }
      }
      /* 복귀 = 자리 재할당(autoSeatSoft)에 맡기고 상태 해제 */
      z.meeting = null; z.meetingT = MEETING_PERIOD_MIN + Math.random() * (MEETING_PERIOD_MAX - MEETING_PERIOD_MIN);
      /* 복귀한 직원을 즉시 원자적으로 원래 자리에 재예약 */
      for (var k2 = 0; k2 < arr.length; k2++) {
        var s3 = arr[k2], bk = s3.seatBack;
        if (!bk) continue;
        var room = roomByUid(z, bk.roomUid);
        if (room && isSoftDef(roomDef(zi, room))) {
          var st = ensureSeats(room);
          var seat = st[clamp(bk.idx, 0, SOFT_SEATS - 1)];
          if (seat && seat.st === 'empty') {
            seat.st = 'reserved'; seat.uid = s3.uid; seat.kind = s3.kind; seat.t = 0;
            s3.state = 'seatwalk'; s3.seatT = 0;
          }
        } else {
          var dd = z.dock ? { cx: z.dock.nx, cy: z.dock.ny } : { cx: 3, cy: 6 };
          s3.x = dd.cx + 0.5; s3.y = dd.cy + 0.5; s3.state = 'idle'; s3.idleT = 1;
        }
        s3.seatBack = null; s3.meetTarget = null;
      }
    }
  }
  /* 회의/방문 중 직원은 자리 처리량 계산에서 제외됨(softSeatedStaff 가 'seated'만 세므로 자동) —
     회의 참석자의 seat은 이미 empty 로 해제했으므로 이중 계산 0. (GPT #684 체크) */

  function dirToRoom(dd) {
    /* 통로 타일 → 방문 타일 방향 (스프라이트 8방향 인덱스용 월드 벡터) */
    var vx = dd.dx - dd.cx, vy = dd.dy - dd.cy;
    return aliveDirIndex(vx, vy);
  }

  function tick(dt) {
    if (!state||storageUncertain) return;
    for (var zi = 0; zi < 5; zi++) tickZone(zi, state.zones[zi], dt);
    var now = nowMs();
    for (var i = floatList.length - 1; i >= 0; i--) if (now - floatList[i].t0 > floatList[i].ttl) floatList.splice(i, 1);
    for (var k = truckFx.length - 1; k >= 0; k--) if (now - truckFx[k].t0 > truckFx[k].dur + 200) truckFx.splice(k, 1);
    for (var f2 = foamList.length - 1; f2 >= 0; f2--) if (now - foamList[f2].t0 > foamList[f2].ttl) foamList.splice(f2, 1);
    for (var dm = devMarbles.length - 1; dm >= 0; dm--) if (now - devMarbles[dm].t0 > devMarbles[dm].dur * 1000 + 120) devMarbles.splice(dm, 1);
    if (cashPulse && now - cashPulse.t0 > cashPulse.dur) cashPulse = null;
  }

  /* ======================================================================
   * 6) 액션 (복도 연장 · 공정실 건설 · 업그레이드 · 고용 · 구역 해금/전환)
   * ====================================================================== */
  function extendCorridor(x, y) {
    var z = activeZone(); if (!z.unlocked) return false;
    /* M6.9.16 — 사무/은행 구역은 복도 연장 없음(오픈 플로어) — 시설은 3×3 슬롯에 바로 배치 */
    if (isOfficeZone(state.cur) || isBankZone(state.cur)) { toast('🚫 이 구역은 복도 연장이 없어요 — 노란 ＋ 자리에 바로 지어요'); return false; }
    var ok = false, sl = getSlots().corridorSlots;
    for (var i = 0; i < sl.length; i++) if (sl[i].x === x && sl[i].y === y) { ok = true; break; }
    if (!ok) return false;
    if (state.cash < CORRIDOR_COST) { toast('💰 잔액이 부족해요 (' + fmt(CORRIDOR_COST) + '원 필요)'); return false; }
    var actionSnap=beginAction();
    state.cash -= CORRIDOR_COST;
    z.corridor.push([x, y]);
    slotsDirty = true;
    if(!commitAction(actionSnap))return false;
    addFloatAt(x + 0.5, y + 0.5, '-' + fmt(CORRIDOR_COST) + '원', '#ff9a9a');
    toast('🛣️ 작업 통로 +1칸 (-' + fmt(CORRIDOR_COST) + '원)');
    sfx('tap'); renderHUD(); renderDock();
    return true;
  }

  function buildRoom(slotKey, defId) {
    var zi = state.cur, z = activeZone(); if (!z.unlocked) return false;
    var slots = getSlots().roomSlots, slot = null;
    for (var i = 0; i < slots.length; i++) if (slots[i].key === slotKey) { slot = slots[i]; break; }
    if (!slot) { toast('지금은 지을 수 없는 자리예요'); return false; }
    var def = facDef(zi, defId); if (!def) return false;
    if (state.cash < def.cost) { toast('💰 잔액 부족 — ' + fmt(def.cost) + '원 필요'); return false; }
    var actionSnap=beginAction();
    state.cash -= def.cost;
    var order = 1; for (var r = 0; r < z.rooms.length; r++) if ((z.rooms[r].order || 0) >= order) order = z.rooms[r].order + 1;
    z.rooms.push({ uid: 'r' + (++state.seq), defId: defId, bx: slot.bx, by: slot.by, doorSide: slot.side, lv: 1, order: order, active: null, done: 0 });
    if (isSoftDef(def)) ensureSeats(z.rooms[z.rooms.length - 1]);
    slotsDirty = true;
    if(!commitAction(actionSnap))return false;
    addFloatAt(slot.wx, slot.wz, '-' + fmt(def.cost) + '원', '#ff9a9a');
    toast('🏗️ ' + def.name + ' 완공! (-' + fmt(def.cost) + '원)');
    sfx('build'); renderHUD(); renderDock();
    return true;
  }

  function upgradeRoom(uid, noSheet) {
    var zi = state.cur, z = activeZone();
    var r = roomByUid(z, uid); if (!r) return false;
    var def = roomDef(zi, r); if (!def) return false;
    if (r.lv >= MAX_LV) { toast('이미 최고 레벨이에요'); return false; }
    var cost = upgradeCost(r, def);
    if (state.cash < cost) { toast('💰 잔액 부족 — ' + fmt(cost) + '원 필요'); return false; }
    var actionSnap=beginAction();
    state.cash -= cost; r.lv++;
    if(!commitAction(actionSnap))return false;
    r._fxAt = nowMs(); r._fxLabel = '⬆️ Lv.' + r.lv + ' 업그레이드!'; r._fxColor = '#9fe8ff';
    addFloatAt(r.bx + 1, r.by + 1, 'Lv.' + r.lv + '!', '#9fe8ff');
    toast('⬆️ ' + def.name + ' Lv.' + r.lv + ' (-' + fmt(cost) + '원)');
    sfx('upgrade'); renderHUD(); if (!noSheet) openRoomModal(uid);
    return true;
  }

  function hire(kind) {
    var zi = state.cur, z = activeZone(); if (!z.unlocked) return false;
    var k = STAFF_KINDS[kind]; if (!k) return false;
    if (state.cash < k.cost) { toast('💰 잔액 부족 — ' + fmt(k.cost) + '원 필요'); return false; }
    var actionSnap=beginAction();
    state.cash -= k.cost;
    var d = z.dock || { nx: z.corridor[0] ? z.corridor[0][0] : 0, ny: z.corridor[0] ? z.corridor[0][1] : 0 };
    var tx = d.nx, ty = d.ny;
    if (CREW_KINDS[kind]) {
      /* M6.8.4 운송직원 · 공장 청소직원 — 전용 레인/외곽 루프 직원 */
      if (!z.crew) z.crew = [];
      var cnew = newCrew(zi, z, kind, z.crew.length);
      if (cnew) z.crew.push(cnew);
    } else {
      /* 입구(독) 통로 타일 주변으로 스폰 */
      var s = addStaff(zi, kind, tx, ty);
      if (s) { s.x = tx + 0.5; s.y = ty + 0.5; }
    }
    headline('hire-'+zi,ZONES[zi].name+' 첫 직원','첫 출근! '+k.name+'이(가) 업무를 시작했어요.');
    if(!commitAction(actionSnap))return false;
    addFloatAt(tx+.5,ty+.5,'-'+fmt(k.cost)+'원','#ff9a9a');
    toast('👷 ' + k.name + ' 고용! (-' + fmt(k.cost) + '원)');
    sfx('hire'); renderHUD(); renderDock();
    return true;
  }

  /* ===================== M6.8.8 소프트 3석 책상 — 자리 채용/해고/카드 ===================== */
  function seatHire(roomUid, idx, kind) {
    var zi = state.cur, z = activeZone(); if (!z.unlocked) return false;
    if (zi !== SOFT_ZONE) return false;
    var r = roomByUid(z, roomUid); if (!r) return false;
    var def = roomDef(zi, r); if (!isSoftDef(def)) return false;
    var sts = ensureSeats(r);
    idx = Number(idx); if (!(idx >= 0 && idx < SOFT_SEATS)) return false;
    var seat = sts[idx];
    if (!seat || seat.st !== 'empty') { toast('🪑 이미 채용된 자리예요'); return false; }
    var kd = kind || SEAT_HIRE_KIND; var k = STAFF_KINDS[kd];
    if (!k || !isSeatStaffKind(kd)) return false;
    if (state.cash < k.cost) { toast('💰 잔액 부족 — ' + fmt(k.cost) + '원 필요'); return false; }
    var actionSnap=beginAction();
    /* 단일 저장 커밋: 채용비 차감 + 자리 예약(reserved) + 직원 생성 → saveNow() 한 번 */
    state.cash -= k.cost;
    var dd = roomDoor(r);
    var s = addStaff(zi, kd, dd.cx, dd.cy);
    if(!s)return rollbackAction(actionSnap);
    s.x = dd.cx + 0.5; s.y = dd.cy + 0.5; s.vx = 0; s.vy = 0;
    s.state = 'seatwalk'; s.roomUid = null; s.patrolRoom = null; s.seatT = 0;
    /* M6.9.0: 직접 훅 채용에도 역할·스탯 자동 부여(worker→💻 프로그래머 · engineer→💡 기획자, 일반 등급) */
    s.role = defaultRoleForKind(kd); s.grade = 'normal'; s.stats = softBaseStats(s.role, 'normal');
    seat.st = 'reserved'; seat.uid = s.uid; seat.kind = kd; seat.role = s.role; seat.t = 0; seat.flash = 0;
    var gainTx = SEAT_GAIN_TXT[clamp(Math.max(0,softSeatedCount(r)+softReservedCount(r)-1), 0, SOFT_SEATS - 1)].replace('지금 ', '');
    if(!commitAction(actionSnap))return false;
    addFloatAt(dd.cx + 0.5, dd.cy + 0.5, '-' + fmt(k.cost) + '원', '#ff9a9a', zi, 1300);
    toast('🪑 ' + def.name + ' ' + (idx + 1) + '번 자리 채용! 처리 속도 ' + gainTx + ' (-' + fmt(k.cost) + '원)');
    sfx('hire'); renderHUD(); renderDock();
    return true;
  }
  function seatFire(roomUid, idx) {
    var zi = state.cur, z = activeZone(); if (!z.unlocked) return false;
    var r = roomByUid(z, roomUid); if (!r) return false;
    var def = roomDef(zi, r); if (!isSoftDef(def)) return false;
    var sts = ensureSeats(r); idx = Number(idx);
    var seat = sts[idx]; if (!seat || seat.st === 'empty') return false;
    var actionSnap=beginAction();var uid = seat.uid;
    for (var i = z.staff.length - 1; i >= 0; i--) if (z.staff[i].uid === uid) z.staff.splice(i, 1);
    softSeatClear(seat);
    if(!commitAction(actionSnap))return false;
    var pw = softSeatWorldPos(r, idx);
    addFloatAt(pw.x, pw.y - 0.1, '모니터 OFF', '#b9c6e6', zi, 1500);
    toast('🧹 해고 완료 — ' + def.name + ' ' + (idx + 1) + '번 자리 비움 (모니터 OFF)');
    sfx('tap'); renderHUD(); renderDock();
    return true;
  }
  function openSeatModal(roomUid, idx) {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked) return;
    var r = roomByUid(z, roomUid); if (!r) return;
    var def = roomDef(zi, r); if (!isSoftDef(def)) return;
    var sts = ensureSeats(r); idx = clamp(Math.round(Number(idx) || 0), 0, SOFT_SEATS - 1);
    var seat = sts[idx];
    /* M6.9.0: 빈 책상 탭 → 직원 드래프트 모달(후보 3명 중 선택) */
    if (seat && seat.st === 'empty') { openDraftModal({ roomUid: roomUid, idx: idx }); return; }
    if (seat && seat.st !== 'empty') {
      var sf = softStaffByUid(z, seat.uid); if (sf) ensureStaffRole(sf);
      var rd0 = sf ? softRoleOf(sf) : null;
      var beforeN = Math.max(0, softSeatedCount(r) - (seat.st === 'seated' ? 1 : 0));
      var html1 = '<div class="stat-grid">' +
        '<div class="stat-box"><b>자리</b><span>' + (idx + 1) + '번 책상 · ' + (seat.st === 'seated' ? '🟢 착석' : '⏳ 출근 중') + '</span></div>' +
        '<div class="stat-box"><b>역할</b><span>' + (rd0 ? rd0.icon + ' ' + rd0.name : '-') + '</span></div>' +
        '<div class="stat-box"><b>등급</b><span>' + (sf && SOFT_GRADES[sf.grade] ? SOFT_GRADES[sf.grade].name : '일반') + '</span></div>' +
        '<div class="stat-box"><b>처리량 배율</b><span>' + Math.round(SEAT_MUL[clamp(softSeatedCount(r), 0, SOFT_SEATS)] * 100) + '%' + (softSeatedCount(r) >= SOFT_SEATS ? ' 🤝' : '') + '</span></div>' +
        '</div>' +
        (sf && sf.stats ? '<div class="pj-statline">' +
          '<div class="stat-box"><b>💻 코드</b><span>+' + sf.stats.code + '</span></div>' +
          '<div class="stat-box"><b>🎨 디자인</b><span>+' + sf.stats.design + '</span></div>' +
          '<div class="stat-box"><b>🎵 사운드</b><span>+' + sf.stats.sound + '</span></div>' +
          '<div class="stat-box"><b>💡 아이디어</b><span>+' + sf.stats.idea + '</span></div>' +
          '</div>' : '') +
        '<div class="sheet-note">' + (sf && sf.cname ? ('🎯 드래프트 영입: ' + esc(sf.cemoji || '') + ' ' + esc(sf.cname) + ' · ') : '') +
        esc(def.name) + ' ' + (idx + 1) + '번 자리 — ' + (seat.st === 'reserved' ? '직원이 자리로 걸어오는 중입니다… 곧 앉아서 모니터가 켜져요.' : '착석해 개발·디자인·사운드·기획 스탯을 올리는 중입니다.') + '</div>' +
        '<div class="btn-row"><button class="btn-sub seat-fire" type="button" data-act="seatFire" data-uid="' + r.uid + '" data-seat="' + idx + '">🧹 해고 (자리 비우기 · 모니터 OFF)</button></div>';
      openSheet('🪑 ' + esc(def.name) + ' — ' + (idx + 1) + '번 책상', html1);
      return;
    }
    var n = softSeatedCount(r), res = softReservedCount(r), full = softSeatFull(r);
    var kind = SEAT_HIRE_KIND, k = STAFF_KINDS[kind];
    var gain = SEAT_GAIN_TXT[clamp(n+res, 0, SOFT_SEATS - 1)];
    var gainShort = gain.replace('지금 ', '');
    var poor = state.cash < k.cost, shortAmt = poor ? Math.ceil(k.cost - state.cash) : 0;
    var pctNow = Math.round(SEAT_MUL[clamp(n, 0, SOFT_SEATS)] * 100);
    var html = '<div class="seat-hero">' +
      '<div class="seat-hero-cell"><b>착석 시 처리 속도</b><span class="seat-big seat-range">' + (full ? '만석' : gain) + '</span></div>' +
      '<div class="seat-hero-cell"><b>채용 가격</b><span class="seat-price">' + (full ? '자리 없음' : '💰 ' + fmt(k.cost) + '원') + '</span></div>' +
      '</div>';
    if (full) html += '<div class="seat-full">🤝 자리 3/3 만석 — 팀워크 +10% 보너스 적용 중! 처리량 230%</div>';
    else if (seat.st === 'empty' && n === SOFT_SEATS - 1) html += '<div class="seat-full">🤝 이 자리를 채우면 만석! 팀워크 +10% 보너스!</div>';
    html += '<div class="stat-grid">' +
      '<div class="stat-box"><b>착석 현황</b><span>' + n + ' / ' + SOFT_SEATS + '명' + (res ? ' · ⏳' + res : '') + '</span></div>' +
      '<div class="stat-box"><b>처리량 배율</b><span>' + pctNow + '%' + (n >= SOFT_SEATS ? ' 🤝' : '') + '</span></div>' +
      '<div class="stat-box"><b>자리</b><span>' + (idx + 1) + '번 책상</span></div>' +
      '</div>' +
      '<div class="sheet-note">' + esc(def.name) + ' ' + (idx + 1) + '번 자리 — ' +
      (seat.st === 'empty' ? '빈 책상입니다. 채용하면 직원이 문 앞에서 걸어와 앉고 모니터가 켜지며 개발을 시작합니다.' :
        (seat.st === 'reserved' ? '직원이 자리로 걸어오는 중입니다… 곧 앉아서 모니터가 켜져요.' : '개발자가 앉아 개발 중입니다. 모니터 ON · 코드 스크롤 중.')) + '</div>';
    if (seat.st === 'empty' && !full) {
      if (poor) {
        html += '<button class="btn-main seat-hire seat-poor" type="button" data-act="seatHire" data-uid="' + r.uid + '" data-seat="' + idx + '" data-kind="' + kind + '" disabled>🧑‍💻 개발자 채용 · 💰 ' + fmt(k.cost) + '원 · ' + fmt(shortAmt) + '원 부족</button>' +
                '<div class="sheet-note seat-short">💰 잔액이 ' + fmt(shortAmt) + '원 부족해요 — 보유 ' + fmt(state.cash) + '원 · 필요 ' + fmt(k.cost) + '원</div>';
      } else {
        html += '<button class="btn-main seat-hire" type="button" data-act="seatHire" data-uid="' + r.uid + '" data-seat="' + idx + '" data-kind="' + kind + '">🧑‍💻 개발자 채용 · 💰 ' + fmt(k.cost) + '원 · 처리 속도 ' + gainShort + '</button>';
      }
    } else if (seat.st === 'reserved') {
      html += '<button class="btn-main seat-hire" type="button" disabled>⏳ 출근 중… 잠시만요</button>';
    } else if (seat.st === 'seated') {
      html += '<div class="seat-status">🟢 개발 중 · ' + (STAFF_KINDS[seat.kind] ? STAFF_KINDS[seat.kind].name : '개발자') + ' · 모니터 ON</div>';
    }
    if (full) {
      html += '<button class="btn-main seat-full-btn" type="button" disabled>🪑 자리 없음 — 사무실을 더 지어 주세요</button>' +
              '<div class="seat-reason">이유: 자리 없음 — 사무실을 더 지어 주세요 (3/3 만석 · 새 공정실을 지으면 자리가 늘어나요)</div>';
    }
    if (seat.st === 'seated' || seat.st === 'reserved') {
      html += '<div class="btn-row"><button class="btn-sub seat-fire" type="button" data-act="seatFire" data-uid="' + r.uid + '" data-seat="' + idx + '">🧹 해고 (자리 비우기 · 모니터 OFF)</button></div>';
    }
    openSheet('🪑 ' + esc(def.name) + ' — ' + (idx + 1) + '번 책상', html);
  }

  function unlockZone(zi) {
    var z = state.zones[zi]; if (!z || z.unlocked) return false;
    var cost = ZONES[zi].unlock || 0;
    if (state.cash < cost) { toast('💰 해금비 부족 — ' + fmt(cost) + '원 필요'); return false; }
    var actionSnap=beginAction();
    state.cash -= cost; z.unlocked = true; initZone(zi, false);
    slotsDirty = true;
    headline('unlock-'+zi,ZONES[zi].name+' 오픈','새 산업이 열렸어요. 첫 시설과 직원을 배치해 보세요.');
    if(!commitAction(actionSnap))return false;
    toast('🔓 ' + (ZONES[zi].no) + '구역 ' + ZONES[zi].name + ' 해금!');
    sfx('unlock'); renderHUD(); renderRail(); renderDock(); hideLock(); centerCamera();
    return true;
  }

  function switchZone(i) {
    if (i < 0 || i > 4) return;
    if(watching)setWatch(false);
    if(state.cur!==i&&!storageUncertain){var el=$('toast');if(el)el.hidden=true;clearTimeout(toastTimer);}
    state.cur = i;
    slotsDirty = true;
    try { closeBnGuide(); } catch (e) {}
    renderRail(); renderHUD(); renderDock(); centerCamera();
    if (!state.zones[i].unlocked) showLock(i); else hideLock();
    try { closeSheet(); } catch (e) {}
    try { refreshBottlenecks(); } catch (e) {}
  }

  /* M6.8.1 — [생산 제품 교체] 즉시 교체(대기 없음) · 교체비만 내면 수익 배수 즉시 상승 + 2초 연출 */
  function switchTier(uid, tierIdx) {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked) return false;
    var r = roomByUid(z, uid); if (!r) return false;
    var T = tiersOf(zi); var ti = Math.round(Number(tierIdx)); var t = T[ti]; if (!t) return false;
    var def = roomDef(zi, r);
    var cur = tierIndex(zi, r);
    if (cur === ti) { toast('이미 생산 중인 제품이에요'); return false; }
    if (t.cost > 0 && state.cash < t.cost) { toast('💰 잔액 부족 — ' + fmt(t.cost) + '원 필요'); return false; }
    var actionSnap=beginAction();
    if (t.cost > 0) state.cash -= t.cost;
    r.tier = ti;
    r._fxAt = nowMs(); r._fxLabel = '✨ NEW ' + t.name + ' ×' + t.mul.toFixed(1); r._fxColor = t.color;
    /* 대기 중·작업 중인 상자도 새 티어 색·모양으로 바로 바뀌어 컨베이어 위에서 즉시 보인다 */
    for (var i = 0; i < z.tokens.length; i++) { var tk = z.tokens[i]; if (tk.roomUid === r.uid) tk.tier = ti; }
    if(!commitAction(actionSnap))return false;
    addFloatAt(r.bx + 1, r.by + 1, '✨ ' + t.name + ' ×' + t.mul.toFixed(1), '#9fe8ff', zi, 2000);
    if (t.cost > 0) addFloatAt(r.bx + 1, r.by + 1, '-' + fmt(t.cost) + '원', '#ff9a9a', zi, 1500);
    toast('🔄 ' + (def ? def.name : '공정실') + ' → ' + t.name + ' (×' + t.mul.toFixed(1) + ') 즉시 교체!');
    sfx('upgrade');
    renderHUD(); openRoomModal(uid);
    return true;
  }

  function upgradeWh(noSheet) {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked) return false;
    var wh = z.wh; if (!wh) return false;
    if (wh.lv >= WH_MAX_LV) { toast('🗃️ 창고가 이미 최고 레벨이에요'); return false; }
    var cost = whUpCost(z);
    if (state.cash < cost) { toast('💰 잔액 부족 — ' + fmt(cost) + '원 필요'); return false; }
    var actionSnap=beginAction();
    state.cash -= cost; wh.lv += 1;
    if(!commitAction(actionSnap))return false;
    if (zi === SOFT_ZONE) {
      if (z.dock) addFloatAt(z.dock.nx + 0.5, z.dock.ny + 0.5, '🖥️ 서버 Lv.' + wh.lv + ' (' + whCapOf(z) + '칸)', '#9fe8ff', zi, 1700);
      toast('🖥️ 서버 용량 확장! ' + whCapOf(z) + '칸 · 틱당 ' + fmt(softServerCap(z) * SOFT_SERVER_CAP_UNIT) + '원 (-' + fmt(cost) + '원)');
      sfx('upgrade'); renderHUD(); if (!noSheet) openServerModal();
      return true;
    }
    if (z.dock) addFloatAt(z.dock.nx + 0.5, z.dock.ny + 0.5, '🏭 창고 Lv.' + wh.lv + ' (' + whCapOf(z) + '칸)', '#9fe8ff', zi, 1700);
    toast('🏭 출고 창고 확장! 적재 ' + whCapOf(z) + '칸 (-' + fmt(cost) + '원)');
    sfx('upgrade'); renderHUD(); if (!noSheet) openWhModal();
    return true;
  }

  /* M6.8.9 — 수동 출고 경로 삭제: 출고는 자동 트럭 사이클뿐이다. */

  /* ======================================================================
   * 6b) M6.8.3 병목 감지(실제 시뮬레이션 수치) · 결론형 해결 가이드 · 원터치 액션
   *   - 공정실: 대기열(queue) Q_WARN=3(노랑) / Q_BAD=6(빨강) — 작업자·로봇 정원/잔액에 맞춘 해법 제시
   *   - 출고 창고: 80% 경고 / 100% 만적 — M6.8.9 [📐 창고 확장] + [🚚 운송직원 고용](상차 가속)
   *   - 가장 심각한 것(창고 100% 막힘 > 공정실 빨강 > 창고 80% > 공정실 노랑) 우선 정렬 · [다음 병목] 순환
   * ====================================================================== */
  function roomQueueCount(z, uid) {
    var n = 0;
    for (var i = 0; i < z.tokens.length; i++) { var t = z.tokens[i]; if (t.roomUid === uid && t.state === 'queue') n++; }
    return n;
  }
  function roomStaffAssigned(z, uid) {
    var r0 = roomByUid(z, uid);
    if (r0 && r0.seats) return softSeatedCount(r0);
    var n = 0;
    for (var i = 0; i < z.staff.length; i++) { var s = z.staff[i]; if (s.roomUid === uid && (s.state === 'work' || s.state === 'move')) n++; }
    return n;
  }
  function detectBottlenecks() {
    var zi = state.cur, z = activeZone(); var out = [];
    if (!z || !z.unlocked) return out;
    /* 1) 출고 창고 포화 (80% 경고 / 100% 만적) */
    var wh = z.wh || defaultWh(); var cap = whCapOf(z); var frac = cap > 0 ? wh.n / cap : 0;
    if (frac >= WH_FULL_FRAC) {
      out.push({ key: 'wh', kind: 'warehouse', level: 'bad', sev: 2000 + Math.round(frac * 100), frac: frac, n: wh.n, cap: cap, val: Math.round(wh.val), lv: wh.lv,
        cause: 'warehouse_full', causeLabel: '📦 창고 가득',
        name: '출고 창고', icon: '😱', guide: '📦 창고 가득 참 → 창고 확장 또는 운송직원 채용으로 비우세요', short: '창고 만적' });
    } else if (frac >= WH_WARN_FRAC) {
      out.push({ key: 'wh', kind: 'warehouse', level: 'warn', sev: 1000 + Math.round(frac * 100), frac: frac, n: wh.n, cap: cap, val: Math.round(wh.val), lv: wh.lv,
        cause: 'warehouse_warn', causeLabel: '📦 창고 80%↑',
        name: '출고 창고', icon: '⚠️', guide: '📦 창고 ' + Math.round(frac * 100) + '% 찼어요 → 창고 확장·운송직원 채용으로 빠르게 비우세요', short: '창고 ' + Math.round(frac * 100) + '%' });
    }
    /* 2) 공정실 처리 지연 / 대기열 병목 */
    var route = routeOf(z);
    for (var r = 0; r < route.length; r++) {
      var rm = route[r]; var def = roomDef(zi, rm); if (!def) continue;
      var qc = roomQueueCount(z, rm.uid);
      if (qc < Q_WARN) continue;
      var bad = qc >= Q_BAD;
      var w = roomStaffPower(z, rm.uid), capW = capacityWeight(rm);
      var canStaff = !def.auto && w < capW - 0.001;
      var maxed = (Number(rm.lv) || 1) >= MAX_LV;
      var nm = def.name + (rm.tag ? ' ' + rm.tag : '');
      var how = canStaff ? '작업자·로봇 배치' : (maxed ? '엔지니어 투입' : '업그레이드');
      var cause = canStaff ? (w <= 0.001 ? 'staff_none' : 'staff_short') : 'process_speed';
      var causeLabel = def.auto ? '⚙️ 공정 속도 한계' : (canStaff ? (w <= 0.001 ? '👷 인력 없음' : '👷 인력 부족') : '⚙️ 공정 속도 한계');
      /* M6.8.8 소프트 공정실 — 빈 책상(자리) 기준 병목 안내 */
      if (isSoftDef(def)) {
        var snB = softSeatedCount(rm);
        canStaff = snB < SOFT_SEATS;
        how = canStaff ? '빈 책상 탭해 개발자 채용' : (maxed ? '업그레이드' : '업그레이드');
        cause = canStaff ? 'seat_empty' : 'process_speed';
        causeLabel = canStaff ? ('🪑 빈자리 ' + (SOFT_SEATS - snB) + '개') : '⚙️ 공정 속도 한계';
        capW = SOFT_SEATS; w = snB;
      }
      out.push({ key: 'room:' + rm.uid, kind: 'room', level: bad ? 'bad' : 'warn', sev: (bad ? 1500 : 500) + qc,
        roomUid: rm.uid, qc: qc, w: w, capW: capW, defId: rm.defId, auto: !!def.auto,
        cause: cause, causeLabel: causeLabel,
        name: nm, icon: bad ? '😱' : '⚠️', guide: (bad ? '😱 ' : '⚠️ ') + '[' + nm + '] 대기 ' + qc + '건 → ' + how, short: nm + ' 대기 ' + qc + '건' });
    }
    /* 2b) M6.8.4 출고 트럭 상차 지연 / 운송직원 부족 — 실제 트럭·창고 상태 기반 */
    var trB = z.truck || null;
    if (trB && trB.st === 'load') {
      var tcapT = trB.cap || TRUCK_CAP, leftT = tcapT - (trB.ld || 0);
      var cc = courierCount(z);
      var backlog = (trB.ld || 0) + wh.n > 4 && (wh.n >= leftT + 2 || (trB.loadT || 0) >= 6.0);
      if (backlog && cc < 3) {
        out.push({ key: 'truck', kind: 'truck', level: (trB.loadT || 0) >= 9.0 ? 'bad' : 'warn', sev: 420 + Math.round((trB.loadT || 0) * 10) + (cc <= 1 ? 60 : 0),
          ld: trB.ld || 0, capT: tcapT, whN: wh.n, couriers: cc, loadT: trB.loadT || 0,
          cause: 'courier_short', causeLabel: '🚛 운송직원 ' + (cc <= 1 ? '부족' : '여유'),
          name: '출고 트럭', icon: '🚚', guide: '🚚 상차가 밀려요 (짐칸 ' + (trB.ld || 0) + '/' + tcapT + ') → 운송직원을 더 고용하면 2배 빠르게!', short: '운송직원 부족' });
      }
    }
    /* 3) 컨베이어 정체 — 작업 토큰 상한(MAX_TOKENS)까지 꽉 차 새 투입이 막힌 상태 */
    if (z.tokens.length >= MAX_TOKENS && route.length) {
      var topRoom = null, topQ = 0;
      for (var c2 = 0; c2 < route.length; c2++) { var q2 = roomQueueCount(z, route[c2].uid); if (q2 > topQ) { topQ = q2; topRoom = route[c2]; } }
      var td = topRoom ? roomDef(zi, topRoom) : null;
      var tw = topRoom ? roomStaffPower(z, topRoom.uid) : 0;
      var tcap = topRoom ? capacityWeight(topRoom) : 0;
      out.push({ key: 'conv', kind: 'conveyor', level: 'warn', sev: 450 + Math.min(20, topQ),
        roomUid: topRoom ? topRoom.uid : null, qc: topQ, w: tw, capW: tcap, auto: !!(td && td.auto), defId: topRoom ? topRoom.defId : null, tokens: z.tokens.length,
        cause: zi===0?'conveyor_jam':'queue_jam',causeLabel:zi===0?'🛤️ 컨베이어 정체':zi===2?'🚚 하역 대기':'👥 고객 대기',
        name:zi===0?'컨베이어':zi===2?'하역 동선':'고객 대기열',icon:zi===0?'🛤️':zi===2?'🚚':'👥',
        guide:(zi===0?'🛤️ 컨베이어 정체':zi===2?'🚚 하역 대기':'👥 고객 대기')+' · '+z.tokens.length+'/'+MAX_TOKENS+'건 → 처리 시설의 병목부터 풀기',
        short:zi===0?'컨베이어 정체':zi===2?'하역 대기':'고객 대기' });
    }
    out.sort(function (a, b) { return (b.sev - a.sev) || (a.key < b.key ? -1 : (a.key > b.key ? 1 : 0)); });
    return out;
  }
  function roomStaffPower(z, uid) {
    var r0 = roomByUid(z, uid);
    if (r0 && r0.seats) return softSeatedCount(r0) + softReservedCount(r0) * 0.5;
    var w = 0;
    for (var i = 0; i < z.staff.length; i++) { var s = z.staff[i]; if (s.roomUid === uid && (s.state === 'work' || s.state === 'move')) w += STAFF_KINDS[s.kind].power; }
    return w;
  }
  /* 병목 항목 → 지금 실제로 누를 수 있는 원터치 액션(비용 · 부족 금액 포함) */
  function bnActionsOf(bn) {
    var zi = state.cur, z = activeZone(); var acts = [];
    if (!bn || !z) return acts;
    var cash = state.cash;
    function add(a) { a.cost = Math.round(Number(a.cost) || 0); a.afford = (a.cost <= 0) || (cash >= a.cost); a.short = a.afford ? 0 : Math.ceil(a.cost - cash); acts.push(a); }
    if (bn.kind === 'truck') {
      var whT = z.wh || defaultWh();
      add({ act: 'hire', kind: 'courier', icon: '🚚', label: '운송직원 고용', eff: '상차 속도 2배', cost: STAFF_KINDS.courier.cost, primary: true });
      if (whT.lv < WH_MAX_LV) add({ act: 'whUp', icon: '📐', label: '창고 확장', eff: '+' + WH_CAP_STEP + '칸', cost: whUpCost(z) });
      return acts;
    }
    if (bn.kind === 'warehouse') {
      var wh = z.wh || defaultWh();
      if (wh.lv < WH_MAX_LV) add({ act: 'whUp', icon: '📐', label: '창고 확장', eff: '+' + WH_CAP_STEP + '칸', cost: whUpCost(z), primary: true });
      else add({ act: 'whMax', icon: '🏆', label: '최대 용량', sub: whCapOf(z) + '칸', cost: 0, disabled: true, primary: true });
      add({ act: 'hire', kind: 'courier', icon: '🚚', label: '운송직원 고용', eff: '상차 속도 2배', cost: STAFF_KINDS.courier.cost, primary: wh.lv >= WH_MAX_LV });
      return acts;
    }
    var r = bn.roomUid ? roomByUid(z, bn.roomUid) : null; if (!r) return acts;
    var def = roomDef(zi, r); if (!def) return acts;
    var canStaff = !def.auto && bn.w < bn.capW - 0.001;
    var maxed = r.lv >= MAX_LV;
    var upCost = maxed ? 0 : upgradeCost(r, def);
    if (isSoftDef(def)) {
      /* M6.8.8 소프트 공정실 — 빈 책상 채용(원터치) + 업그레이드 */
      var sOpen = softSeatOpen(r);
      if (sOpen >= 0) add({ act: 'seatHire', uid: r.uid, kind: SEAT_HIRE_KIND, icon: '🧑‍💻', label: '개발자 채용', eff: '예약 포함 착석 시 ' + SEAT_GAIN_TXT[clamp(softSeatedCount(r)+softReservedCount(r), 0, SOFT_SEATS - 1)].replace('지금 ', ''), cost: STAFF_KINDS[SEAT_HIRE_KIND].cost, primary: true });
      if (!maxed) add({ act: 'upgrade', uid: r.uid, icon: '⬆️', label: '업그레이드', eff: '처리 +22%', cost: upCost, primary: sOpen < 0 });
      return acts;
    }
    if (canStaff) {
      add({ act: 'hire', kind: 'worker', icon: '👷', label: '작업자 고용', eff: '작업력 +1.0', cost: STAFF_KINDS.worker.cost, primary: true });
      add({ act: 'hire', kind: 'robot', icon: '🤖', label: '로봇 배치', eff: '작업력 +1.0 · 벨트↑', cost: STAFF_KINDS.robot.cost });
      if (!maxed) add({ act: 'upgrade', uid: r.uid, icon: '⬆️', label: '업그레이드', eff: '처리 +22%', cost: upCost });
    } else if (!maxed) {
      add({ act: 'upgrade', uid: r.uid, icon: '⬆️', label: '업그레이드', eff: '처리 +22%', cost: upCost, primary: true });
    }
    /* 엔지니어는 정원과 무관하게 전 공정 +12% — 정원이 꽉 찼거나 최고 레벨일 때의 해법 */
    add({ act: 'hire', kind: 'engineer', icon: '🧑‍🔧', label: '엔지니어', eff: '전 공정 처리 +12%', cost: STAFF_KINDS.engineer.cost, primary: (!canStaff && maxed) });
    return acts;
  }
  function bnSubOf(bn) {
    var zi = state.cur, z = activeZone();
    if (bn.kind === 'truck') {
      return '짐칸 ' + bn.ld + '/' + bn.capT + ' · 창고 ' + bn.whN + '칸 대기 · 운송직원 ' + bn.couriers + '명';
    }
    if (bn.kind === 'warehouse') {
      var wh = z.wh || defaultWh();
      return wh.n + '/' + bn.cap + '칸 · +' + fmt(wh.val) + '원 · 다음 트럭 ' + Math.max(0, Math.ceil(wh.autoT)) + '초';
    }
    if (bn.kind === 'conveyor' && !bn.roomUid) return '투입 ' + bn.tokens + '/' + MAX_TOKENS + '건';
    var r = roomByUid(z, bn.roomUid); if (!r) return '';
    var rate = roomRate(zi, z, r);
    var cnt = roomStaffAssigned(z, bn.roomUid);
    if (r.seats) return '대기 ' + bn.qc + '건 · 처리 ' + rate.toFixed(2) + '건/초 · 착석 ' + cnt + '/' + SOFT_SEATS + '명' + (cnt >= SOFT_SEATS ? ' · 🤝 팀워크 +10%' : '');
    return '대기 ' + bn.qc + '건 · 처리 ' + rate.toFixed(2) + '건/초 · 작업자 ' + cnt + '/' + bn.capW + '명';
  }
  /* 해결 액션 직후 수치 변화 연출용 — 같은 병목의 대기 건수·처리 속도·적재량 스냅샷 */
  function bnMetricOf(bn) {
    var zi = state.cur, z = activeZone(); if (!bn || !z) return null;
    if (bn.kind === 'warehouse') {
      var wh = z.wh || defaultWh(); var cap = whCapOf(z);
      return { n: wh.n, cap: cap, pct: cap ? Math.round(wh.n / cap * 100) : 0 };
    }
    if (!bn.roomUid) return null;
    var r = roomByUid(z, bn.roomUid); if (!r) return null;
    return { qc: roomQueueCount(z, bn.roomUid), rate: roomRate(zi, z, r), staff: roomStaffAssigned(z, bn.roomUid) };
  }

  var bnCache = { list: [] };
  var bnGuide = { open: false, key: null, idx: 0, solved: false, shown: false, sig: '', solvedAt: 0, closeT: 0, lastName: '', flash: null,
    start: null, lastMsg: '', lastMsgAt: 0, lastTapSig: '', lastTapAt: 0, recentKey: '', recentUntil: 0 };

  function bnFind(list, key) {
    for (var i = 0; i < list.length; i++) if (list[i].key === key) return list[i];
    return null;
  }
  function renderBnChip(list) {
    var chip = $('bnChip'), vp = $('viewport'), txt = $('bnChipTxt');
    if (!chip) return;
    if (!list.length) {
      if (!chip.hidden) chip.hidden = true;
      chip.className = 'bn-chip';
      if (vp && vp.classList.contains('has-bn')) vp.classList.remove('has-bn');
      return;
    }
    var bad = list[0].level === 'bad';
    chip.hidden = false;
    chip.className = 'bn-chip ' + (bad ? 'bad' : 'warn');
    if (txt) txt.textContent = '⚠️ 병목 ' + list.length + '건 · 보기';
    chip.setAttribute('aria-label', '병목 ' + list.length + '건 — 가장 급한 병목 보기: ' + list[0].short);
    if (vp && !vp.classList.contains('has-bn')) vp.classList.add('has-bn');
  }
  function refreshBottlenecks() {
    var list = detectBottlenecks();
    bnCache.list = list;
    renderBnChip(list);
    if (bnGuide.open) renderBnGuide(list);
    return list;
  }
  function focusBn(bn) {
    if (!bn) return;
    var z = activeZone();
    if (bn.kind === 'warehouse' || bn.kind === 'truck') { if (z.dock) { cam.gx = z.dock.x + 0.5; cam.gz = z.dock.y + 0.9; } }
    else { var r = roomByUid(z, bn.roomUid); if (r) { cam.gx = r.bx + 1; cam.gz = r.by + 1; } }
    if (cam.ppuT < 46) cam.ppuT = 46;
    clampCam();
  }
  function openBnGuide(key) {
    var list = detectBottlenecks(); bnCache.list = list; renderBnChip(list);
    if (!list.length) { renderBnGuide(list); return false; }
    var idx = 0;
    if (key) { for (var i = 0; i < list.length; i++) if (list[i].key === key) { idx = i; break; } }
    bnGuide.open = true; bnGuide.idx = idx; bnGuide.key = list[idx].key; bnGuide.solved = false; bnGuide.shown = true; bnGuide.sig = ''; bnGuide.flash = null;
    bnGuide.lastName = list[idx].name;
    bnGuide.start = bnMetricOf(list[idx]);
    try { closeSheet(); } catch (e) {}
    focusBn(list[idx]);
    renderBnGuide(list, true);
    sfx('tap');
    return true;
  }
  function closeBnGuide() {
    bnGuide.open = false; bnGuide.key = null; bnGuide.solved = false; bnGuide.shown = false; bnGuide.sig = ''; bnGuide.flash = null;
    try { if (bnGuide.closeT) clearTimeout(bnGuide.closeT); } catch (e) {}
    bnGuide.closeT = 0;
    var bg = $('bnBg'); if (bg) bg.hidden = true;
  }
  function bnActSub(a) {
    if (a.cost > 0) return fmt(a.cost) + '원 · ' + (a.afford ? (a.eff || '처리 개선') : (fmt(a.short) + '원 부족'));
    return a.sub || '';
  }
  function bnLockLineOf(bn, acts) {
    var zi = state.cur, z = activeZone();
    var anyAfford = false; for (var i = 0; i < acts.length; i++) if (acts[i].afford && !acts[i].disabled) anyAfford = true;
    var primary = null; for (var j = 0; j < acts.length; j++) if (acts[j].primary) { primary = acts[j]; break; }
    if (!primary && acts.length) primary = acts[0];
    var lockLine = '';
    if (primary && !primary.afford && primary.cost > 0) {
      var funding = (z.wh && z.wh.n > 0) ? '출고로 자금 확보' : '생산·출고로 자금 확보';
      lockLine = '💸 잔액 부족 · ' + fmt(primary.short) + '원 부족 — ' + funding;
    } else if (bn.kind !== 'warehouse' && bn.kind !== 'truck') {
      var r = bn.roomUid ? roomByUid(z, bn.roomUid) : null; var def = r ? roomDef(zi, r) : null;
      if (def && def.auto) lockLine = '🤖 무인 라인 · 작업자 배치 불가 → 업그레이드·엔지니어';
      else if (r && r.seats) lockLine = softSeatedCount(r) >= SOFT_SEATS ? ('👥 자리 3/3 만석 · 🤝 팀워크 +10% → 업그레이드') : ('🪑 빈자리 ' + (SOFT_SEATS - softSeatedCount(r)) + '개 — 빈 책상을 탭해 채용');
      else if (r && bn.w >= bn.capW - 0.001) lockLine = '👥 작업자 정원 ' + bn.capW + '명 꽉 참 → 업그레이드·엔지니어';
      else if (!r) lockLine = '🛤️ 막힌 공정실이 없어요 — 대기 중인 상자가 빠지면 풀려요';
    }
    if (!lockLine && !anyAfford) lockLine = '💸 지금 누를 수 있는 해결 액션이 없어요';
    return lockLine;
  }
  function bnApplyFlash(card) {
    if (!card) return;
    var fl = card.querySelector('.bn-flash'); if (!fl) return;
    var on = !!(bnGuide.flash && nowMs() < bnGuide.flash.until);
    if (on) { if (fl.textContent !== bnGuide.flash.text) fl.textContent = bnGuide.flash.text; fl.hidden = false; }
    else fl.hidden = true;
  }
  function bnGuideHtml(bn, list, acts, lockLine) {
    var h = '<div class="bn-top">' +
      '<span class="bn-ico">' + bn.icon + '</span>' +
      '<div class="bn-ttl"><b>' + esc(bn.name) + '</b><span class="bn-cause">' + esc(bn.causeLabel || '') + '</span>' +
      '<small class="bn-sub">' + esc(bnSubOf(bn)) + '</small></div>' +
      '<button class="bn-x" type="button" data-bnact="close" aria-label="닫기">✕</button>' +
      '</div>' +
      '<div class="bn-line">' + esc(bn.guide) + '</div>' +
      '<div class="bn-flash" hidden></div>' +
      (lockLine ? '<div class="bn-lock">' + esc(lockLine) + '</div>' : '') +
      '<div class="bn-acts">';
    for (var k = 0; k < acts.length; k++) {
      var a = acts[k];
      var off = (!a.afford || a.disabled);
      h += '<button class="bn-act' + (a.primary ? ' primary' : '') + (off ? ' poor' : '') + '" type="button" data-bnact="' + a.act + '"' +
        (a.kind ? ' data-kind="' + a.kind + '"' : '') + (a.uid ? ' data-uid="' + a.uid + '"' : '') + (off ? ' disabled' : '') + '>' +
        '<span class="bn-act-l">' + a.icon + ' ' + esc(a.label) + '</span>' +
        '<span class="bn-act-s">' + esc(bnActSub(a)) + '</span></button>';
    }
    h += '</div><div class="bn-foot"><span class="bn-pager">병목 ' + (bnGuide.idx + 1) + ' / ' + list.length + '</span>';
    if (list.length > 1) h += '<button class="bn-next" type="button" data-bnact="next">다음 병목 ›</button>';
    h += '</div>';
    return h;
  }
  function bnNowByKey(key) {
    var zi = state.cur, z = activeZone(); if (!z || !key) return null;
    if (key === 'wh') { var wh = z.wh || defaultWh(); var cap = whCapOf(z); return { n: wh.n, cap: cap, pct: cap ? Math.round(wh.n / cap * 100) : 0 }; }
    if (key.indexOf('room:') !== 0) return null;
    var uid = key.slice(5); var r = roomByUid(z, uid); if (!r) return null;
    return { qc: roomQueueCount(z, uid), rate: roomRate(zi, z, r), staff: roomStaffAssigned(z, uid) };
  }
  function renderBnGuide(list, force) {
    var bg = $('bnBg'), card = $('bnCard'); if (!bg || !card) return;
    if (!bnGuide.open) { if (!bg.hidden) bg.hidden = true; return; }
    bg.hidden = false;
    list = list || bnCache.list;
    if (bnGuide.solved) {
      var sigS = 'solved|' + bnGuide.lastName;
      if (!force && bnGuide.sig === sigS) { bnApplyFlash(card); return; }
      bnGuide.sig = sigS;
      card.className = 'bn-card solved';
      card.innerHTML = '<div class="bn-top"><span class="bn-ico">✅</span><div class="bn-ttl"><b>병목 해소!</b><small class="bn-sub">' + esc(bnGuide.lastName || '') + '</small></div>' +
        '<button class="bn-x" type="button" data-bnact="close" aria-label="닫기">✕</button></div>' +
        '<div class="bn-line ok">✅ 해결됐어요 — 대기열이 빠지고 있어요</div>' +
        '<div class="bn-flash" hidden></div>';
      bnApplyFlash(card);
      return;
    }
    var bn = bnFind(list, bnGuide.key);
    if (!bn) {
      if (bnGuide.shown) {
        bnGuide.solved = true; bnGuide.solvedAt = nowMs(); bnGuide.sig = '';
        /* 해소 요약 — 실제 대기 건수/처리량/재고가 얼마나 좋아졌는지 한 번만 알림 */
        var st0 = bnGuide.start, nw = bnNowByKey(bnGuide.key), msgS = '';
        if (bnGuide.key === 'wh' && st0 && nw) msgS = '✅ 병목 해소! 창고 ' + st0.pct + '%→' + nw.pct + '% (' + nw.n + '/' + nw.cap + '칸)';
        else if (st0 && nw) msgS = '✅ 병목 해소! 대기 ' + st0.qc + '→' + nw.qc + '건 · 처리 ' + st0.rate.toFixed(2) + '→' + nw.rate.toFixed(2) + '건/초';
        if (msgS) bnNotify(msgS);
        bnGuide.recentKey = bnGuide.key; bnGuide.recentUntil = nowMs() + 6000;
        renderBnGuide(list, true);
        try { if (bnGuide.closeT) clearTimeout(bnGuide.closeT); } catch (e) {}
        bnGuide.closeT = setTimeout(function () { if (bnGuide.open && bnGuide.solved) closeBnGuide(); }, 1600);
      } else {
        closeBnGuide();
      }
      return;
    }
    bnGuide.idx = list.indexOf(bn);
    var acts = bnActionsOf(bn);
    var lockLine = bnLockLineOf(bn, acts);
    var subTxt = bnSubOf(bn);
    var sig = bnGuide.key + '|' + bn.icon + '|' + bn.guide + '|' + (bn.causeLabel || '') + '|' + lockLine + '|' + bnGuide.idx + '/' + list.length + '|' +
      acts.map(function (a) { return a.act + ':' + (a.kind || '') + ':' + (a.uid || '') + ':' + a.cost + ':' + a.eff + ':' + a.afford + ':' + a.short + ':' + a.disabled; }).join(',');
    if (!force && bnGuide.sig === sig) {
      var subEl = card.querySelector('.bn-sub');
      if (subEl && subEl.textContent !== subTxt) subEl.textContent = subTxt;
      bnApplyFlash(card);
      return;
    }
    bnGuide.sig = sig;
    card.className = 'bn-card' + (bn.level === 'bad' ? ' bad' : '');
    card.innerHTML = bnGuideHtml(bn, list, acts, lockLine);
    bnApplyFlash(card);
  }
  function bnNotify(msg) {
    if (!msg) return;
    var t = nowMs();
    /* 같은 알림 도배 방지 — 3초 내 동일 문구는 토스트를 다시 띄우지 않는다 */
    if (bnGuide.lastMsg === msg && (t - bnGuide.lastMsgAt) < 3000) return;
    bnGuide.lastMsg = msg; bnGuide.lastMsgAt = t;
    toast(msg);
  }
  function bnFeedback(msg) {
    if (!msg) return;
    bnGuide.flash = { text: '📉 ' + msg, until: nowMs() + 2200 };
    bnGuide.sig = '';
    bnNotify(msg);
  }
  /* 설비 위 병목 아이콘/배지(캔버스 드로잉과 동일 좌표) 탭 판정 */
  function hitBnBadge(sx, sy) {
    var z = activeZone(); if (!z || !z.unlocked) return null;
    var list = bnCache.list; if (!list.length) return null;
    for (var i = 0; i < list.length; i++) {
      var bn = list[i]; if (bn.kind === 'warehouse' || !bn.roomUid) continue;
      var r = roomByUid(z, bn.roomUid); if (!r) continue;
      var ctr = project(r.bx + 1, r.by + 1, 0);
      var sw = 2 * SQ * cam.ppu * 1.7;
      var lx = ctr.x, ly = ctr.y - sw * 0.98 - 22;
      if (Math.abs(sx - lx) <= 46 && Math.abs(sy - ly) <= 17) return bn.key;
    }
    for (var k = 0; k < list.length; k++) {
      if (list[k].kind !== 'warehouse' || !z.dock) continue;
      var top = project(z.dock.x + 0.5, z.dock.y + 0.5, 0.6);
      var gy = top.y - 8;
      var cx = clamp(top.x, 62, VW - 62);
      if (Math.abs(sx - cx) <= 66 && sy >= gy - 46 && sy <= gy - 14) return list[k].key;
    }
    return null;
  }

  /* ======================================================================
   * 7) 카드 모달 (호텔 m63 슬롯 탭 카드 UX 계승)
   * ====================================================================== */
  function openSheet(title, bodyHtml) {
    var bg = $('sheetBg'), t = $('sheetTitle'), b = $('sheetBody');
    if (!bg || !t || !b) return;
    t.innerHTML = title; b.innerHTML = bodyHtml; bg.hidden = false;
  }
  function closeSheet() { var bg = $('sheetBg'); if (bg) bg.hidden = true; }

  var thumbCssInjected = false;
  function ensureThumbCss() {
    if (thumbCssInjected || !ATLAS || !ATLAS.uri) return;
    thumbCssInjected = true;
    try {
      var st = document.createElement('style'); st.id = 'cityThumbCss';
      st.textContent = '.card .thumb{background-image:url(' + ATLAS.uri + ');background-repeat:no-repeat;}' +
        (ALIVE && ALIVE.uri ? '.card .thumb.alive{background-image:url(' + ALIVE.uri + ');background-repeat:no-repeat;}' : '');
      document.head.appendChild(st);
    } catch (e) {}
  }
  function aliveThumbStyle(key, boxW, boxH) {
    if (!ALIVE || !ALIVE.sprites || !ALIVE.sprites[key]) return '';
    var rc = ALIVE.sprites[key];
    var k = Math.min(boxW / ALIVE.cw, boxH / ALIVE.ch);
    var bw = ALIVE.w * k, bh = ALIVE.h * k;
    var ox = -(rc[0] * ALIVE.cw * k) + (boxW - ALIVE.cw * k) / 2;
    var oy = -(rc[1] * ALIVE.ch * k) + (boxH - ALIVE.ch * k) / 2;
    return 'background-size:' + bw.toFixed(1) + 'px ' + bh.toFixed(1) + 'px;background-position:' + ox.toFixed(1) + 'px ' + oy.toFixed(1) + 'px;';
  }
  function thumbStyle(key, boxW, boxH) {
    /* M6.8.2: 오버레이 아틀라스(산업용 설비) 우선 → 없으면 기존 m671 아틀라스 */
    var A = null, rc = null;
    if (INDUSTRY && INDUSTRY.sprites) { rc = sprRecOf(INDUSTRY,key); if(rc) A=INDUSTRY; }
    if (!rc && OVERLAY && OVERLAY.sprites) { rc = sprRecOf(OVERLAY, key); if (rc) A = OVERLAY; }
    if (!rc && ATLAS && ATLAS.sprites) { rc = sprRecOf(ATLAS, key); if (rc) A = ATLAS; }
    if (!rc) return '';
    var c = { x: rc[0] * A.cw, y: rc[1] * A.ch };
    var k = boxW / A.cw;
    var bw = A.w * k, bh = A.h * k;
    var offY = -(c.y * k) - (A.ch * k - boxH) / 2;
    var st = 'background-size:' + bw.toFixed(1) + 'px ' + bh.toFixed(1) + 'px;background-position:' + (-c.x * k).toFixed(1) + 'px ' + offY.toFixed(1) + 'px;';
    if (A===INDUSTRY && INDUSTRY.uri) st='background-image:url('+INDUSTRY.uri+');'+st;
    if (A === OVERLAY && OVERLAY.uri) st = 'background-image:url(' + OVERLAY.uri + ');' + st;
    return st;
  }

  var curSlotKey = null;
  function openBuildModal(slotKey) {
    var zi = state.cur, z = activeZone(); if (!z.unlocked) return;
    curSlotKey = slotKey;
    ensureThumbCss();
    var sc = ZONES[zi];
    var html = '<div class="sheet-note">빈 자리 ✨ 원터치로 붙이는 ' + esc(sc.name) + ' 공정실 · 현재 잔액 ' + fmt(state.cash) + '원</div>';
    for (var i = 0; i < sc.facs.length; i++) {
      var f = sc.facs[i]; var poor = state.cash < f.cost;
      html += '<button class="card' + (poor ? ' poor' : '') + '" type="button" data-act="build" data-def="' + f.id + '">' +
        '<span class="thumb" style="' + thumbStyle(f.spr, 54, 74) + '"></span>' +
        '<span class="c-main"><span class="c-name">' + esc(f.name) + '</span>' +
        '<span class="c-meta">💰 ' + fmt(f.cost) + '원 · ⏱ ' + f.proc.toFixed(1) + '초 · +' + fmt(f.per) + '원/건' + (f.auto ? ' · 🤖 무인' : '') + '</span>' +
        '<span class="c-desc">' + esc(f.desc) + (zi===SOFT_ZONE&&f.id==='server'?' · 서버 +10칸 · 판매 상한 +600원/틱':' · 대기열이 쌓이면 작업자를 붙이세요') + '</span></span>' +
        '<span class="c-cta">짓기</span></button>';
    }
    openSheet('🏗️ 시설 추가 — ' + esc(sc.name), html);
  }

  function openRoomModal(uid) {
    var zi = state.cur, z = activeZone();
    var r = roomByUid(z, uid); if (!r) return;
    var def = roomDef(zi, r); if (!def) return;
    var qc = 0, proc = 0;
    for (var i = 0; i < z.tokens.length; i++) { var t = z.tokens[i]; if (t.roomUid === r.uid) { if (t.state === 'queue') qc++; else if (t.state === 'process') proc++; } }
    var onsite = 0; for (var s = 0; s < z.staff.length; s++) if (z.staff[s].roomUid === r.uid && (z.staff[s].state === 'work' || z.staff[s].state === 'move')) onsite++;
    var up = upgradeCost(r, def); var maxed = r.lv >= MAX_LV;
    var per = roomPer(zi, r, def);
    var rate = roomRate(zi, z, r);
    var T = tiersOf(zi), ti = tierIndex(zi, r), tcur = T[ti];
    var curPerMin = Math.round(per * rate * 60);
    var lvMul = 1 + 0.1 * (r.lv - 1);
    if (isSoftDef(def)) {
      var sMul = SEAT_MUL[clamp(softSeatedCount(r), 0, SOFT_SEATS)];
      var devSpd = rate * SOFT_DEV_K / (1 + 0.4 * ((z.proj && z.proj.cur && z.proj.cur.tier) || 0));
      var roleTxt = '';
      var stsS = ensureSeats(r);
      for (var si = 0; si < stsS.length; si++) {
        if (stsS[si].st === 'seated' && stsS[si].uid) { var sfS = softStaffByUid(z, stsS[si].uid); if (sfS) { ensureStaffRole(sfS); var rdS = softRoleOf(sfS); roleTxt += (si ? ' · ' : '') + (rdS ? rdS.icon + rdS.name : ''); } }
        else roleTxt += (si ? ' · ' : '') + '🪑빈자리';
      }
      var htmlS = '<div class="stat-grid">' +
        '<div class="stat-box"><b>레벨</b><span>Lv.' + r.lv + ' / ' + MAX_LV + '</span></div>' +
        '<div class="stat-box"><b>착석</b><span>' + softSeatedCount(r) + ' / ' + SOFT_SEATS + '명' + (softSeatedCount(r) >= SOFT_SEATS ? ' 🤝' : '') + '</span></div>' +
        '<div class="stat-box"><b>개발 속도</b><span>+' + devSpd.toFixed(1) + '%/초</span></div>' +
        '<div class="stat-box"><b>처리량 배율</b><span>' + Math.round(sMul * 100) + '%</span></div>' +
        '</div>' +
        '<div class="sheet-note">' + esc(def.name) + ' · ' + esc(roleTxt) + ' — 착석 직원의 역할(💻🎨🎵💡🛡️)이 프로젝트 스탯을 올려요.</div>' +
        '<div class="btn-row">' +
        '<button class="btn-main" type="button" data-act="upgrade" data-uid="' + r.uid + '"' + (maxed ? ' disabled' : '') + '>' + (maxed ? '🏆 최고 레벨' : '⬆️ 업그레이드 ' + fmt(up) + '원') + '</button>' +
        '<button class="btn-sub" type="button" data-act="openDraft">🎯 직원 드래프트</button>' +
        '</div>';
      openSheet('🏢 ' + esc(def.name) + ' — ' + esc(ZONES[zi].name), htmlS);
      return;
    }
    var html = '<div class="stat-grid">' +
      '<div class="stat-box"><b>레벨</b><span>Lv.' + r.lv + ' / ' + MAX_LV + '</span></div>' +
      '<div class="stat-box"><b>대기열</b><span>' + qc + '건' + (qc >= Q_BAD ? ' 🔴 병목!' : (qc >= Q_WARN ? ' 🟡 주의' : '')) + '</span></div>' +
      '<div class="stat-box"><b>처리 속도</b><span>' + (rate > 0 ? (rate).toFixed(2) + '건/초' : '0') + '</span></div>' +
      '<div class="stat-box"><b>이 공정실 수입</b><span>+' + fmt(per) + '원/건</span></div>' +
      '<div class="stat-box"><b>분당 생산량</b><span id="roomPerMin">약 +' + fmt(curPerMin) + '원/분</span></div>' +
      '<div class="stat-box"><b>붙은 작업자</b><span>' + onsite + ' / ' + capacityWeight(r) + '명</span></div>' +
      '</div>' +
      '<div class="sheet-note">' + esc(def.desc) + (def.auto ? ' · 🤖 무인 자동(작업자 없이도 풀가동)' : ' · 작업자/로봇이 붙을수록 빨라져요') + ' · 누적 처리 ' + (r.done || 0) + '건</div>' +
      '<div class="tier-sec" id="tierSec">' +
      '<div class="tier-head"><b>🔄 생산 제품 교체</b><span class="tier-now" style="color:' + tcur.color + '">' + esc(tcur.glyph + ' ' + tcur.name) + ' ×' + tcur.mul.toFixed(1) + ' · 약 +' + fmt(curPerMin) + '원/분</span></div>' +
      '<div class="tier-list">';
    for (var k = 0; k < T.length; k++) {
      var tt = T[k], on = (k === ti), poor = state.cash < tt.cost;
      var perK = Math.round(def.per * lvMul * tt.mul);
      var perMinK = Math.round(perK * rate * 60);
      var diffK = perMinK - curPerMin;
      var deltaTxt = on ? '' : ('<span class="tier-delta' + (diffK < 0 ? ' down' : '') + '">' + (diffK >= 0 ? '▲ 현재보다 +' : '▼ ') + fmt(diffK) + '원/분</span>');
      html += '<button class="tier-card' + (on ? ' on' : '') + ((poor && !on) ? ' poor' : '') + '" type="button" data-act="tier" data-uid="' + r.uid + '" data-tier="' + k + '"' + (on ? ' disabled' : '') + '>' +
        '<span class="tier-ico" style="--tc:' + tt.color + '">' + tt.glyph + '</span>' +
        '<span class="tier-main"><span class="tier-name">' + esc(tt.name) + ' <em>×' + tt.mul.toFixed(1) + '</em></span>' +
        '<span class="tier-sub">' + esc(tt.desc) + ' · 약 +' + fmt(perMinK) + '원/분</span>' + deltaTxt + '</span>' +
        '<span class="tier-cta">' + (on ? '✅ 생산 중' : (tt.cost > 0 ? '💰 ' + fmt(tt.cost) : '무료')) + '</span></button>';
    }
    html += '</div><div class="sheet-note">교체 비용만 내면 <b>대기 없이 즉시</b> 새 제품으로 바뀌고 수익 배수·박스 색이 바로 오릅니다. 다른 라인은 멈추지 않고 계속 돌아가요.</div></div>' +
      '<div class="btn-row">' +
      '<button class="btn-main" type="button" data-act="upgrade" data-uid="' + r.uid + '"' + (maxed ? ' disabled' : '') + '>' + (maxed ? '🏆 최고 레벨' : '⬆️ 업그레이드 ' + fmt(up) + '원') + '</button>' +
      '<button class="btn-sub" type="button" data-act="openHire">👷 작업자 추가</button>' +
      '</div>';
    openSheet('⚙️ ' + esc(def.name) + ' — ' + esc(ZONES[zi].name), html);
  }

  /* M6.8.1 출고 창고 상세 — 적재 현황 · 용량 확장 · 운송직원 (M6.8.9 수동 출고 제거) */
  function openWhModal() {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked || !z.wh) return;
    if (zi === SOFT_ZONE) { openServerModal(); return; }   /* M6.9.0: 소프트회사는 🖥️ 서버 용량 확장 */
    var wh = z.wh, cap = whCapOf(z), lv = wh.lv;
    var tr0 = z.truck || defaultTruck();
    var frac = cap > 0 ? wh.n / cap : 0;
    var maxed = lv >= WH_MAX_LV, cost = whUpCost(z), wf=workflow(zi), phase=whTruckState(z);
    var html = (zi===3||zi===4?businessCard(zi):'')+'<div class="stat-grid">' +
      '<div class="stat-box"><b>'+wf.unit+' 대기량</b><span>' + wh.n + ' / ' + cap + '칸' + (frac >= 1 ? ' 🔴 만적' : (frac >= WH_WARN_FRAC ? ' 🟡 출고!' : '')) + '</span></div>' +
      '<div class="stat-box"><b>확정 전 수익</b><span>+' + fmt(wh.val) + '원</span></div>' +
      '<div class="stat-box"><b>진행 상태</b><span>' + esc(phase.txt) + '</span></div>' +
      '<div class="stat-box"><b>수용 레벨</b><span>Lv.' + lv + ' / ' + WH_MAX_LV + '</span></div>' +
      '<div class="stat-box"><b>청결도</b><span>' + Math.round(z.clean === undefined ? CLEAN_MAX : z.clean) + '% ' + (cleanBuffOn(z) ? '✨ 반짝 +15%' : '🧹') + '</span></div>' +
      '<div class="stat-box"><b>운송·청소</b><span>🚚 ' + courierCount(z) + '명 · 🧹 ' + cleanerCount(z) + '명</span></div>' +
      '</div>' +
      '<div class="wh-gauge big"><i style="width:' + Math.round(Math.min(1, frac) * 100) + '%;background:' + (frac >= WH_FULL_FRAC ? '#ff6a6a' : (frac >= WH_WARN_FRAC ? '#ffd35c' : '#63e08a')) + '"></i></div>' +
      (zi>=2?'<div class="profit-card"><b>최근 정산내역</b><span>매출 '+fmt(tr0.lastGross||0)+'원</span><span>업무·운영비 −'+fmt(tr0.lastCost||0)+'원</span><strong>순수익 +'+fmt(tr0.lastPay||0)+'원</strong></div>':'')+
      (zi===0||zi===2?networkCard():'')+
      '<div class="sheet-note">'+esc(wf.detail)+'</div>' +
      '<div class="btn-row">' +
      '<button class="btn-main" type="button" data-act="whUp"' + (maxed ? ' disabled' : '') + '>' + (maxed ? '🏆 최대 용량' : '⬆️ 용량 +' + WH_CAP_STEP + '칸 (' + fmt(cost) + '원)') + '</button>' +
      '<button class="btn-sub" type="button" data-act="whHireCourier">'+wf.symbol+' '+esc(wf.courier)+' · ' + fmt(STAFF_KINDS.courier.cost) + '원</button>' +
      '</div>';
    openSheet(wf.symbol+' '+(zi===3?'신작 개발·판매':zi===4?'예금·대출·순이자':wf.queue)+' — ' + esc(ZONES[zi].name), html);
  }

  function hireCounts(z) {
    var c = { worker: 0, robot: 0, engineer: 0, courier: 0, cleaner: 0 };
    for (var i = 0; i < z.staff.length; i++) if (c[z.staff[i].kind] !== undefined) c[z.staff[i].kind]++;
    if (z.crew) for (var j = 0; j < z.crew.length; j++) if (c[z.crew[j].kind] !== undefined) c[z.crew[j].kind]++;
    return c;
  }
  function openHireModal() {
    var zi = state.cur, z = activeZone(); if (!z.unlocked) return;
    if (zi === SOFT_ZONE) { openDraftModal(null); return; }   /* M6.9.0: 소프트회사는 🎯 직원 드래프트 */
    ensureThumbCss();
    var c = hireCounts(z);
    var html = '<div class="sheet-note">고용한 작업자는 작업 통로를 실제로 걸어 다니며 대기열 병목을 해소해요 · 현재 잔액 ' + fmt(state.cash) + '원</div>';
    for (var i = 0; i < STAFF_ORDER.length; i++) {
      var k = STAFF_KINDS[STAFF_ORDER[i]];
      var poor = state.cash < k.cost;
      var aliveKey = k.id === 'worker' ? 'wy_4_0' : (k.id === 'engineer' || k.id === 'courier' ? 'wo_4_0' : (k.id === 'cleaner' ? 'wy_4_0' : null));
      var th = aliveKey ? aliveThumbStyle(aliveKey, 54, 74) : thumbStyle(k.spr || 'robot_bot', 54, 74);
      var ico = k.id === 'worker' ? '👷 ' : k.id === 'robot' ? '🤖 ' : (k.id === 'engineer' ? '🧑‍🔧 ' : (k.id === 'courier' ? '🚚 ' : '🧹 '));
      var wf=workflow(zi), roleName=(zi>=2&&k.id==='courier')?wf.courier:(zi>=2&&k.id==='worker'?(zi===2?'물류작업자':zi===3?'게임 운영자':'은행원'):k.name);
      var meta = k.id === 'courier' ? ('💰 ' + fmt(k.cost) + '원 · '+(zi>=2?'정산 전담':'상차 전담')+' · 기본 1명')
        : (k.id === 'cleaner' ? ('💰 ' + fmt(k.cost) + '원 · ✨ 반짝 공장 버프') : ('💰 ' + fmt(k.cost) + '원 · 작업력 ×' + k.power.toFixed(1)));
      html += '<button class="card' + (poor ? ' poor' : '') + '" type="button" data-act="hire" data-kind="' + k.id + '">' +
        '<span class="thumb' + (aliveKey ? ' alive' : '') + '" style="' + th + '"></span>' +
        '<span class="c-main"><span class="c-name">' + ico + esc(roleName) + ' <small style="color:#9db0d8;font-weight:700">· 보유 ' + c[k.id] + '명</small></span>' +
        '<span class="c-meta">' + meta + '</span>' +
        '<span class="c-desc">' + esc(k.desc) + '</span></span>' +
        '<span class="c-cta">고용</span></button>';
    }
    openSheet('👷 직원 고용 — ' + esc(ZONES[zi].name), html);
  }

  function openNearestBuild() {
    var z = activeZone(); if (!z.unlocked) return;
    var slots = getSlots().roomSlots;
    /* M6.9.16 — 사무/은행 구역: 3×3 확장 슬롯이 가득하면 안내(복도 확장 경로 없음) */
    if ((isOfficeZone(state.cur) || isBankZone(state.cur)) && !slots.length) {
      openSheet('🏗️ 부지 가득 참', '<div class="sheet-note">3×3 평면의 확장 자리를 모두 사용했어요. 기존 시설을 업그레이드해 보세요.</div>');
      return;
    }
    if(!slots.length){var a=getSlots().corridorSlots;if(!a.length){openSheet('🏗️ 부지 가득 참','<div class="sheet-note">기존 시설을 업그레이드해 보세요.</div>');return;}
      var q=a[0],best=-1;for(var i=0;i<a.length;i++){var c=a[i];z.corridor.push([c.x,c.y]);var n=computeSlots(z).roomSlots.length;z.corridor.pop();if(n>best){best=n;q=c;}}
      openSheet('🏗️ 시설 자리가 필요해요','<div class="sheet-note">파란 ＋는 통로, 노란 ＋는 시설입니다. 추천 통로를 확장하면 빈 자리가 생겨요.</div><button class="btn-main" data-act="extendNearest" data-x="'+q.x+'" data-y="'+q.y+'">통로 확장 '+fmt(CORRIDOR_COST)+'원</button>');return;}
    openBuildModal(slots[0].key);
  }

  /* ======================================================================
   * 8) DOM UI (HUD · 구역 레일 · 도크 · 잠금 게이트)
   * ====================================================================== */
  function renderHUD() {
    if (!state) return;
    var z = activeZone();
    var cashEl = $('hudCash'), statEl = $('hudStat');
    var cashShown = state.cash;
    if (cashPulse) {
      var pu = (nowMs() - cashPulse.t0) / cashPulse.dur;
      if (pu < 1) { var pe = 1 - Math.pow(1 - Math.max(0, pu), 3); cashShown = Math.round(cashPulse.from + (cashPulse.to - cashPulse.from) * pe); }
      else cashPulse = null;
    }
    if (cashEl) cashEl.textContent = '💰 ' + fmt(cashShown) + '원';
    if (statEl) {
      var route = routeOf(z); var qn = 0; for (var i = 0; i < z.tokens.length; i++) if (z.tokens[i].state === 'queue') qn++;
      var perSec = 0;
      for (var r = 0; r < route.length; r++) {
        var d = roomDef(state.cur, route[r]);
        if (d) perSec += roomPer(state.cur, route[r], d) * roomRate(state.cur, z, route[r]);
      }
      var whn = z.wh ? z.wh.n : 0, whc = whCapOf(z);
      if (state.cur === SOFT_ZONE) {
        var pj0 = z.proj ? z.proj : ensureProj(state.cur, z);
        var curP = pj0 && pj0.cur ? pj0.cur : null;
        var ph0 = curP ? ({ plan: '기획', dev: '개발', bug: '버그', review: '리뷰', sales: '판매' }[curP.phase] || curP.phase) : '-';
        statEl.innerHTML = '🚀 완료 ' + (pj0.done || 0) + ' · 🏆 히트 ' + (pj0.hits || 0) + ' · ' + (softProjectHold(z)?'준비 대기':ph0) + '<br>⭐ 최고 ★' + (pj0.best || 0).toFixed(1) + (curP && curP.phase === 'sales' && curP.hit ? ' 🏆' : '');
      } else {
        var wf=workflow(state.cur); statEl.innerHTML = wf.symbol+' '+wf.done+' ' + z.shipped + '건 · ⏳ ' + qn + ' · ' + whn + '/' + whc + '<br>💰 누적 수익 ' + fmt(z.earned) + '원'+(state.cur===2&&networkOf(state).issued?' · 연계 '+fmt(networkOf(state).fulfilled)+'건':'');
        if(state.cur===3){var g=industryOf(state).game;statEl.innerHTML='🎮 신작 '+g.releaseSeq+' · 판매 '+g.totalUnits+'개<br>💰 누적 수익 '+fmt(z.earned)+'원';}
        if(state.cur===4){var b=industryOf(state).bank;statEl.innerHTML='🏦 거래 '+z.shipped+'건 · 순이자 '+fmt(b.interestNet)+'원<br>💰 누적 수익 '+fmt(z.earned)+'원';}
      }
    }
    renderWH();
  }

  /* M6.8.9 자동 출고 트럭 상태 요약 — 하단 바 전용 (대기 → 도착 → 상차 n/4 → 출발! +N원 입금) */
  function whTruckState(z) {
    var wh = z.wh || defaultWh(); var cap = whCapOf(z);
    var tr = z.truck || defaultTruck(); var tcap = tr.cap || TRUCK_CAP, ld = tr.ld || 0;
    var st = tr.st || 'idle';
    var zi=state.cur,wf=workflow(zi);
    if(zi>=2){
      var mode=shippingMode(zi,z), transport=zi===2?(mode==='air'?'화물기':'화물선'):(zi===3?'이용 정산':'금융 정산'), ico=zi===2?(mode==='air'?'✈️':'🚢'):wf.symbol;
      var pre=zi===2?'선적':zi===3?'이용 처리':'업무 처리';
      if(!z.unlocked)return {st:'locked',cls:'locked',ico:ico,txt:'구역 잠금',amt:'',pct:0};
      if(st==='arrive')return {st:st,cls:st,ico:ico,txt:transport+' 준비 중',amt:'',pct:Math.round(clamp(tr.t/serviceTime(zi,z,TRUCK_ARRIVE_T),0,1)*100)};
      if(st==='load')return {st:st,cls:st,ico:ico,txt:pre+' '+ld+'/'+tcap+' · 대기 '+wh.n,amt:'',pct:Math.round(clamp(ld/tcap,0,1)*100)};
      if(st==='ready')return {st:st,cls:st,ico:ico,txt:zi===2?'선적 완료 · 출발 준비':'처리 완료 · 정산 준비',amt:'+'+fmt(settlementParts(zi,z,tr.val).net)+'원'+(zi>=3?' 기본':''),pct:100};
      if(st==='depart')return {st:st,cls:st,ico:'💸',txt:zi===2?(mode==='air'?'이륙!':'출항!'):(zi===3?'게임·이용료 정산!':'금융 수익 정산!'),amt:'+'+fmt(tr.lastPay||0)+'원 입금',pct:Math.round((1-clamp(tr.t/serviceTime(zi,z,TRUCK_DEPART_T),0,1))*100)};
      return {st:'idle',cls:wh.n?'idle waiting':'idle',ico:ico,txt:wh.n?transport+' '+Math.ceil(Math.max(0,wh.autoT))+'초':'처리할 '+wf.unit+' 대기 중',amt:'',pct:Math.round(clamp(1-wh.autoT/AUTO_TRUCK_EVERY,0,1)*100)};
    }
    if (!z.unlocked) return { st: 'locked', cls: 'locked', ico: '🚚', txt: '구역 잠금 — 해금하면 트럭이 자동으로 출고해요', amt: '', pct: 0 };
    if (st === 'arrive') {
      var ua = clamp((tr.t || 0) / TRUCK_ARRIVE_T, 0, 1);
      return { st: st, cls: 'arrive', ico: '🚚', txt: '트럭 도착! 상차 준비 중 · 창고 ' + wh.n + '/' + cap, amt: '', pct: Math.round(ua * 100) };
    }
    if (st === 'load') {
      var ul = clamp(ld / tcap, 0, 1);
      return { st: st, cls: 'load', ico: '🚚', txt: '상차 ' + ld + '/' + tcap + ' · 창고 ' + wh.n + '/' + cap, amt: '', pct: Math.round(ul * 100) };
    }
    if (st === 'ready') {
      return { st: st, cls: 'ready', ico: '🚚', txt: '상차 완료! 출발 준비 · 창고 ' + wh.n + '/' + cap, amt: '+' + fmt(Math.round(tr.val || 0)) + '원', pct: 100 };
    }
    if (st === 'depart') {
      var ud = clamp((tr.t || 0) / TRUCK_DEPART_T, 0, 1);
      return { st: st, cls: 'depart', ico: '💸', txt: '출발!', amt: '+' + fmt(Math.round(tr.lastPay || 0)) + '원 입금', pct: Math.round((1 - ud) * 100) };
    }
    var wait = Math.max(0, wh.autoT === undefined ? AUTO_TRUCK_EVERY : wh.autoT);
    var up = clamp(1 - wait / AUTO_TRUCK_EVERY, 0, 1);
    return { st: 'idle', cls: (wh.n > 0 ? 'idle waiting' : 'idle'), ico: '🚚', txt: '다음 트럭 ' + Math.ceil(wait) + '초 · 창고 ' + wh.n + '/' + cap, amt: '', pct: Math.round(up * 100) };
  }

  /* M6.8.9 출고 바 — 적재 게이지 + 자동 트럭 상태 바 (수동 출고 버튼 없음) */
  function renderWH() {
    if (!state) return;
    if (state.cur === SOFT_ZONE) { renderPJ(); return; }
    var pjBarEl = $('pjBar'); if (pjBarEl) pjBarEl.hidden = true;
    var z = activeZone(); var wh = z.wh || defaultWh();
    var cap = whCapOf(z); var frac = cap > 0 ? wh.n / cap : 0;
    var bar = $('whBar'), fill = $('whFill'), nEl = $('whN'), lbl = $('whLbl');
    if (bar) bar.hidden = false;
    var truckEl = $('whTruck'), tIco = $('whTruckIco'), tTxt = $('whTruckTxt'), tAmt = $('whTruckAmt'), tBar = $('whTruckBar');
    if (!bar) return;
    var warn = z.unlocked && frac >= WH_WARN_FRAC, bad = z.unlocked && frac >= WH_FULL_FRAC;
    var ts = whTruckState(z);
    bar.className = 'wh-bar' + (warn ? ' warn' : '') + (bad ? ' bad' : '') + (z.unlocked ? '' : ' locked') + ' st-' + ts.st;
    if (fill) {
      fill.style.width = Math.round(Math.min(1, frac) * 100) + '%';
      fill.style.background = bad ? '#ff6a6a' : (warn ? '#ffd35c' : '#63e08a');
    }
    if (nEl) nEl.textContent = wh.n + '/' + cap;
    if(lbl)lbl.textContent=state.cur===3?'신작 '+industryOf(state).game.dev+'/8 · 판매 내역':state.cur===4?'예금 · 대출 · 순이자':workflow(state.cur).queue;
    if (truckEl) truckEl.className = 'wh-truck ' + ts.cls;
    if (tIco) tIco.textContent = ts.ico;
    var whIcon=bar.querySelector('.wh-ico');if(whIcon)whIcon.textContent=workflow(state.cur).symbol;
    if (tTxt) tTxt.textContent = ts.txt;
    if (tAmt) tAmt.textContent = ts.amt;
    if (tBar) tBar.style.width = ts.pct + '%';
  }

  function renderRail() {
    var rail = $('zoneRail'); if (!rail) return;
    var html = '';
    for (var i = 0; i < 5; i++) {
      var sc = ZONES[i]; var z = state.zones[i];
      html += '<button class="zone-btn' + (state.cur === i ? ' active' : '') + (!z.unlocked ? ' locked' : '') + '" type="button" data-zone="' + i + '">' +
        '<span class="zb-emoji">' + sc.emoji + '</span><span class="zb-name">' + sc.rail + '</span>' + (!z.unlocked ? '<span class="zb-lock">🔒</span>' : '') + '</button>';
    }
    rail.innerHTML = html;
  }

  function renderDock() {
    if (!state) return;
    var zi = state.cur, z = activeZone(); var c = hireCounts(z);
    var hs=$('hireSub'),hl=$('hireLbl'),hint=$('dockHint'),bs=$('buildSub');if(bs)bs.textContent=zi===SOFT_ZONE?'서버실·개발룸·AI 연구실':'노란 ＋와 동일';
    if (zi === SOFT_ZONE) {
      var rc = softRoleCounts(z);
      if (hs) hs.textContent = '💻' + rc.prog + ' 🎨' + rc.design + ' 🎵' + rc.sound + ' 💡' + rc.plan + ' 🛡️' + rc.qa;
      if (hl) hl.textContent = '🎯 직원 드래프트';
      if (hint) {
        if (!z.unlocked) hint.textContent = '🔒 이 구역은 아직 잠겨 있어요 — 해금하면 프로젝트가 시작돼요';
        else if (!z.rooms.length) hint.textContent = '🟡 통로 옆 ＋ 자리를 탭해 첫 공정실을 지어보세요';
        else if (softOpenSeatList(z).length > 0 && softSeatedStaff(z).length === 0) hint.textContent = '🎯 첫 직원이 착석하면 프로젝트 시작 · 천천히 영입하세요';
        else if (z.proj && z.proj.cur && z.proj.cur.phase === 'bug') hint.textContent = '🐛 빨간 버그를 직접 탭하면 즉시 제거 + 보너스!';
        else if (z.proj && z.proj.cur && z.proj.cur.phase === 'sales') hint.textContent = '📈 판매 중 — 연속 입금! 🖥️ 서버로 판매 상한을 올려요';
        else hint.textContent = '🚀 기획→개발→버그→출시 리뷰→판매 루프 가동 중';
      }
      return;
    }
    if (hl) hl.textContent = '👷 직원 고용';
    if (hs) hs.textContent = (zi>=2?(zi===2?'물류 ':zi===3?'운영 ':'은행 '):'작업 ') + c.worker + '·로봇 ' + c.robot + '·엔지 ' + c.engineer + '·'+workflow(zi).courier.slice(0,2)+' ' + c.courier + '·청소 ' + c.cleaner;
    if (hint) {
      if (!z.unlocked) hint.textContent = '🔒 이 구역은 아직 잠겨 있어요 — 해금하면 지을 수 있어요';
      else if (!z.rooms.length) hint.textContent = '🟡 통로 옆 ＋ 자리를 탭해 첫 공정실을 지어보세요';
      else if (queueTotal(z) >= Q_WARN) hint.textContent = '🔴 대기열 병목! 작업자·로봇을 고용하면 바로 풀려요';
      else hint.textContent = zi>=2 ? (zi===2?'화물 검수→집하→선적→운송료':zi===3?'이용객 접수→플레이→이용료':'고객 업무→확정→수수료') : '🟦 ＋ 자리 = 복도 연장(300원) · 🟨 ＋ 자리 = 공정실 짓기';
      if ((isOfficeZone(state.cur) || isBankZone(state.cur)) && z.unlocked) hint.textContent = '🟨 ＋ 자리 = 시설 추가 · 복도 없는 오픈 오피스';
    }
  }
  function queueTotal(z) {
    var n = 0; for (var i = 0; i < z.tokens.length; i++) if (z.tokens[i].state === 'queue') n++;
    return n;
  }

  function showLock(i) {
    var el = $('zoneLock'); if (!el) return;
    var sc = ZONES[i]; var cost = sc.unlock || 0;
    el.innerHTML = '<div class="zl-card"><div class="zl-emoji">' + sc.emoji + '</div>' +
      '<div class="zl-title">' + sc.no + '구역 · ' + esc(sc.name) + '</div>' +
      '<div class="zl-desc">' + esc(sc.rail) + ' 구역은 아직 잠겨 있어요.<br>해금하면 메인 통로와 출고 게이트가 열려요.</div>' +
      '<div class="zl-cost">🔓 해금비 ' + fmt(cost) + '원</div>' +
      '<button class="zl-btn" type="button" data-act="unlock" data-zone="' + i + '">🔓 ' + fmt(cost) + '원 내고 해금하기</button>' +
      '<button class="zl-back" type="button" data-act="backzone">← 1구역으로 돌아가기</button></div>';
    el.hidden = false;
  }
  function hideLock() { var el = $('zoneLock'); if (el) el.hidden = true; }

  /* ======================================================================
   * 9) 캔버스 렌더러 (m3_view 아이소 투영 + m67 도시 3D 아틀라스 드로잉)
   * ====================================================================== */
  var cvs = null, ctx = null, viewport = null;
  var VW = 384, VH = 520;
  var cam = { gx: 7, gz: 5, tx: 7, tz: 5, ppu: 46, ppuT: 46 };
  var stars = null;
  function getStars() {
    if (stars) return stars;
    var arr = [], seed = 20261231;
    function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
    for (var i = 0; i < 46; i++) arr.push({ x: rnd(), y: rnd() * 0.55, r: rnd() * 1.3 + 0.4, a: rnd() * 0.6 + 0.25, tw: rnd() * 6.28 });
    stars = arr; return arr;
  }

  function project(wx, wz, h) {
    var dx = wx - cam.tx, dz = wz - cam.tz;
    return { x: VW / 2 + (dx - dz) * SQ * cam.ppu, y: VH / 2 + ((dx + dz) * SQ * SEL - (h || 0) * CEL) * cam.ppu };
  }
  function unproject(sx, sy) {
    var u = (sx - VW / 2) / (cam.ppu * SQ);
    var v = (sy - VH / 2) / (cam.ppu * SQ * SEL);
    return { x: cam.tx + (v + u) / 2, z: cam.tz + (v - u) / 2 };
  }
  function screenToTile(sx, sy) {
    var p = unproject(sx, sy); var tx = Math.floor(p.x), ty = Math.floor(p.z);
    if (tx < 0 || ty < 0 || tx >= COLS || ty >= ROWS) return null;
    return { x: tx, y: ty };
  }
  function clampCam() { cam.gx = clamp(cam.gx, -2, COLS + 2); cam.gz = clamp(cam.gz, -2, ROWS + 2); }
  function centerCamera() {
    if(cvs){VW=cvs.clientWidth||VW;VH=cvs.clientHeight||VH;}
    var z = activeZone();
    var x1 = COLS, y1 = ROWS, x2 = -1, y2 = -1;
    if (z.corridor.length) {
      for (var i = 0; i < z.corridor.length; i++) { var c = z.corridor[i]; x1 = Math.min(x1, c[0]); y1 = Math.min(y1, c[1]); x2 = Math.max(x2, c[0]); y2 = Math.max(y2, c[1]); }
      for (var r = 0; r < z.rooms.length; r++) { var rm = z.rooms[r]; x1 = Math.min(x1, rm.bx); y1 = Math.min(y1, rm.by); x2 = Math.max(x2, rm.bx + 1); y2 = Math.max(y2, rm.by + 1); }
      if (z.dock) { x1 = Math.min(x1, z.dock.x); y1 = Math.min(y1, z.dock.y); x2 = Math.max(x2, z.dock.x); y2 = Math.max(y2, z.dock.y + 1);
        /* M6.8.5 기본 구도 — 도크 서쪽 출고 전용 도로와 정차 트럭 전체가 화면 안에 들어오게 경계를 넓힌다 */
        x1 = Math.min(x1, z.dock.x - 1 + 0.02); y2 = Math.max(y2, TRUCK_PARK_Z + TRUCK_HL + 0.06);
      }
      var bx = x2 - x1 + 1, bz = y2 - y1 + 1;
      cam.gx = (x1 + x2 + 1) / 2 + 0.18; cam.gz = (y1 + y2 + 1) / 2 + 0.35 - 0.18;   /* M6.8.5: 왼쪽 도로·트럭에 여유(출발 주행 여백), 오른쪽 복도 끝은 레일 앞에서 끝나도록 미세 보정 */
      var fitW = (VW - 36) / ((bx + bz + 1.2) * SQ);
      var fitH = (VH - 150) / ((bx + bz + 1.6) * SQ * SEL + 2.4 * CEL);
      cam.ppuT = clamp(Math.min(fitW * 1.02, fitH * 1.05), 28, 54);
    } else {
      cam.gx = COLS / 2; cam.gz = ROWS / 2; cam.ppuT = 42;
    }
    cam.tx = cam.gx; cam.tz = cam.gz; cam.ppu = cam.ppuT;
  }
  function zoomStep(f) { cam.ppuT = clamp(cam.ppuT * f, PPU_MIN, PPU_MAX); }
  function panByPixels(dx, dy) {
    var A = dx / (cam.ppu * SQ), B = dy / (cam.ppu * SQ * SEL);
    cam.gx -= (A + B) / 2; cam.gz -= (B - A) / 2;
    clampCam();
    cam.tx += (cam.gx - cam.tx) * 0.6; cam.tz += (cam.gz - cam.tz) * 0.6;
  }

  function ensureAtlas() {
    if (!atlasImg && ATLAS && ATLAS.uri) {
      var im = new Image();
      im.onload = function () { atlasReady = true; diag.sprites = ATLAS.count || 0; };
      im.onerror = function () { atlasErr = 1; };
      im.src = ATLAS.uri; atlasImg = im;
      if (im.complete && im.naturalWidth > 0) atlasReady = true;
    }
    if (!aliveImg && ALIVE && ALIVE.uri) {
      var im2 = new Image();
      im2.onload = function () { aliveReady = true; diag.frames = ALIVE.count || 0; };
      im2.onerror = function () { aliveErr = 1; };
      im2.src = ALIVE.uri; aliveImg = im2;
      if (im2.complete && im2.naturalWidth > 0) aliveReady = true;
    }
    if (!overlayImg && OVERLAY && OVERLAY.uri) {
      var im3 = new Image();
      im3.onload = function () { overlayReady = true; diag.overlaySprites = OVERLAY.count || 0; };
      im3.onerror = function () { overlayErr = 1; };
      im3.src = OVERLAY.uri; overlayImg = im3;
      if (im3.complete && im3.naturalWidth > 0) overlayReady = true;
    }
    if (!liveImg && LIVE && LIVE.uri) {
      var im4 = new Image();
      im4.onload = function () { liveReady = true; diag.liveSprites = LIVE.count || 0; };
      im4.onerror = function () { liveErr = 1; };
      im4.src = LIVE.uri; liveImg = im4;
      if (im4.complete && im4.naturalWidth > 0) liveReady = true;
    }
    if (!softImg && SOFT && SOFT.uri) {
      var im5 = new Image();
      im5.onload = function () { softReady = true; diag.softSprites = SOFT.count || 0; };
      im5.onerror = function () { softErr = 1; };
      im5.src = SOFT.uri; softImg = im5;
      if (im5.complete && im5.naturalWidth > 0) softReady = true;
    }
    if(!humanImg&&HUMANS&&HUMANS.uri){var hi=new Image();humanImg=hi;hi.onload=function(){humanReady=true;diag.humanSprites=HUMANS.count;};hi.src=HUMANS.uri;if(hi.complete&&hi.naturalWidth>0)humanReady=true;}
    if(!materialImg&&MATERIALS&&MATERIALS.uri){
      var mi=new Image();materialImg=mi;mi.onload=function(){materialReady=true;floorTiles={};groundCache={};groundCacheOrder=[];};mi.src=MATERIALS.uri;
      if(mi.complete&&mi.naturalWidth>0){materialReady=true;floorTiles={};groundCache={};groundCacheOrder=[];}
    }
    if (!industryImg && INDUSTRY && INDUSTRY.uri) {
      var im7=new Image();im7.onload=function(){industryReady=true;diag.industrySprites=INDUSTRY.count||0};im7.onerror=function(){industryErr=1};im7.src=INDUSTRY.uri;industryImg=im7;
      if(im7.complete&&im7.naturalWidth>0)industryReady=true;
    }
    if (!roomsImg && ROOMS && ROOMS.uri) {
      var imr=new Image();
      imr.onload=function(){ roomsReady=true; diag.roomsSprites=ROOMS.count||0; };
      imr.onerror=function(){ roomsErr=1; };
      imr.src=ROOMS.uri; roomsImg=imr;
      if(imr.complete&&imr.naturalWidth>0)roomsReady=true;
    }
    if (!soft8Img && SOFT8 && SOFT8.uri) {
      var im6 = new Image();
      im6.onload = function () { soft8Ready = true; diag.soft8Sprites = SOFT8.count || 0; };
      im6.onerror = function () { soft8Err = 1; };
      im6.src = SOFT8.uri; soft8Img = im6;
      if (im6.complete && im6.naturalWidth > 0) soft8Ready = true;
    }
  }
  var sprDrawn = 0, aliveDrawn = 0, overlayDrawn = 0, liveDrawn = 0, sprSeen = {};
  /* 애니메이션 프레임 키(robot_arm_2 등)가 없으면 기본 키(robot_arm)로 폴백해 셀을 찾는다 */
  function sprRecOf(A, key) {
    if (!A || !A.sprites || !key) return null;
    var rc = A.sprites[key]; if (rc) return rc;
    var m = /^(.+)_(\d+)$/.exec(key);
    if (m && A.sprites[m[1]]) return A.sprites[m[1]];
    return null;
  }
  function drawSprFrom(A, img, key, cx, cy, tileW, alpha) {
    var rc = sprRecOf(A, key); if (!rc) return false;
    var k = tileW / (A.designW || 144);
    var sx = rc[0] * A.cw, sy = rc[1] * A.ch;
    var dx = cx - (A.ax || 96) * k, dy = cy - (A.ay || 256) * k;
    var pa = ctx.globalAlpha;
    if (alpha !== undefined && alpha !== null) ctx.globalAlpha = pa * alpha;
    try { ctx.drawImage(img, sx, sy, A.cw, A.ch, dx, dy, A.cw * k, A.ch * k); } catch (e) { ctx.globalAlpha = pa; return false; }
    ctx.globalAlpha = pa;
    return true;
  }
  function drawSpr(key, cx, cy, tileW, alpha) {
    if(INDUSTRY&&industryReady&&industryImg&&sprRecOf(INDUSTRY,key)) {
      if(drawSprFrom(INDUSTRY,industryImg,key,cx,cy,tileW,alpha)){industryDrawn++;sprDrawn++;sprSeen[key]=(sprSeen[key]||0)+1;return true;}
    }
    /* M6.8.4: 살아있는 공장(트럭·도크·상자·공구함·대걸레 카트) 아틀라스 최우선 */
    if (LIVE && LIVE.sprites && sprRecOf(LIVE, key)) {
      if (liveReady && liveImg) {
        if (drawSprFrom(LIVE, liveImg, key, cx, cy, tileW, alpha)) { sprDrawn++; liveDrawn++; sprSeen[key] = (sprSeen[key] || 0) + 1; return true; }
      }
      if (!liveErr) return false;
    }
    /* M6.8.6: 소프트회사 3D 오피스 아틀라스 (soft_pc·soft_rack·soft_tower + _1.._3). 로드 실패 시에만 기존 아틀라스로 폴백. */
    if (SOFT && SOFT.sprites && sprRecOf(SOFT, key)) {
      if (softReady && softImg) {
        if (drawSprFrom(SOFT, softImg, key, cx, cy, tileW, alpha)) { sprDrawn++; softDrawn++; sprSeen[key] = (sprSeen[key] || 0) + 1; return true; }
      }
      if (!softErr) return false;
    }
    /* M6.8.2: 오버레이(산업용 설비) 우선. 오버레이 키인데 이미지 로드 실패(overlayErr)일 때만 기존 아틀라스로 폴백. */
    if (OVERLAY && OVERLAY.sprites && sprRecOf(OVERLAY, key)) {
      if (overlayReady && overlayImg) {
        if (drawSprFrom(OVERLAY, overlayImg, key, cx, cy, tileW, alpha)) { sprDrawn++; overlayDrawn++; sprSeen[key] = (sprSeen[key] || 0) + 1; return true; }
      }
      if (!overlayErr) return false;
    }
    if (!atlasReady || !atlasImg || !ATLAS || !ATLAS.sprites) return false;
    if (!drawSprFrom(ATLAS, atlasImg, key, cx, cy, tileW, alpha)) return false;
    sprDrawn++; sprSeen['base:' + key] = (sprSeen['base:' + key] || 0) + 1;
    return true;
  }
  function aliveCell(key) {
    if (!ALIVE || !ALIVE.sprites) return null;
    var rc = ALIVE.sprites[key]; if (!rc) return null;
    return { x: rc[0] * ALIVE.cw, y: rc[1] * ALIVE.ch, w: ALIVE.cw, h: ALIVE.ch };
  }
  function drawHuman(kind,dir,frame,cx,cy,hCss){
    if(!humanReady||!HUMANS)return false;var rc=HUMANS.sprites[kind+'_'+dir+'_'+frame];if(!rc)return false;
    var k=hCss/HUMANS.fitH;ctx.drawImage(humanImg,rc[0]*HUMANS.cw,rc[1]*HUMANS.ch,HUMANS.cw,HUMANS.ch,cx-HUMANS.ax*k,cy-HUMANS.ay*k,HUMANS.cw*k,HUMANS.ch*k);
    humanDrawn++;aliveDrawn++;return true;
  }
  function drawAlive(key, cx, cy, hCss) {
    if (!aliveReady || !aliveImg || !ALIVE) return false;
    var c = aliveCell(key); if (!c) return false;
    var k = (hCss || 26) / ((ALIVE.fitH && ALIVE.fitH.worker) || 68);
    try { ctx.drawImage(aliveImg, c.x, c.y, c.w, c.h, cx - ALIVE.ax * k, cy - ALIVE.ay * k, ALIVE.cw * k, ALIVE.ch * k); } catch (e) { return false; }
    aliveDrawn++;
    return true;
  }
  function aliveDirIndex(vx, vy) {
    /* 월드(x,z) 이동 벡터 → 화면 방향 벡터로 변환 후 아틀라스 8방향 angles 중 최근접 (m67 aliveDir67 계승) */
    var svx = vx - vy, svy = (vx + vy) * SEL;
    var ang = Math.atan2(svy, svx) * 180 / Math.PI;
    var A = (ALIVE && ALIVE.angles) ? ALIVE.angles : [153.4, 90, 26.6, 0, -26.6, -90, -153.4, -180];
    var best = 0, bd = 1e9;
    for (var i = 0; i < A.length; i++) {
      var d = Math.abs(((A[i] - ang) % 360 + 540) % 360 - 180);
      if (d < bd) { bd = d; best = i; }
    }
    return best;
  }
  function drawBoxIso(x, y, s, cTop, cLeft, cRight) {
    try {
      var bh = s;
      ctx.fillStyle = cLeft || '#c98a3e';
      ctx.beginPath(); ctx.moveTo(x - s, y - bh); ctx.lineTo(x, y + s * 0.5 - bh); ctx.lineTo(x, y + s * 0.5); ctx.lineTo(x - s, y); ctx.closePath(); ctx.fill();
      ctx.fillStyle = cRight || '#9c6a2c';
      ctx.beginPath(); ctx.moveTo(x + s, y - bh); ctx.lineTo(x, y + s * 0.5 - bh); ctx.lineTo(x, y + s * 0.5); ctx.lineTo(x + s, y); ctx.closePath(); ctx.fill();
      ctx.fillStyle = cTop || '#e9b35c';
      ctx.beginPath(); ctx.moveTo(x, y - s * 0.5 - bh); ctx.lineTo(x + s, y - bh); ctx.lineTo(x, y + s * 0.5 - bh); ctx.lineTo(x - s, y - bh); ctx.closePath(); ctx.fill();
    } catch (e) {}
  }

  /* M6.8.1 — 티어별 제품 박스(색·크기·엠블렘·반짝임) + 컨베이어 롤러 라인 + 출고 창고 렌더 */
  function shadeHex(hex, f) {
    try {
      var h = String(hex || '#ffffff').replace('#', '');
      if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
      var n = parseInt(h, 16); var r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
      if (f >= 0) { r += (255 - r) * f; g += (255 - g) * f; b += (255 - b) * f; } else { r *= (1 + f); g *= (1 + f); b *= (1 + f); }
      return 'rgb(' + Math.round(r) + ',' + Math.round(g) + ',' + Math.round(b) + ')';
    } catch (e) { return hex; }
  }
  function drawTierBox(x, y, s, ti, tier, glow, tSec) {
    var col = tier.color;
    try {
      if (glow > 0) { ctx.shadowColor = col; ctx.shadowBlur = Math.min(18, 4 + glow * 9); }
      drawBoxIso(x, y, s, shadeHex(col, 0.2), shadeHex(col, -0.2), shadeHex(col, -0.5));
      ctx.shadowBlur = 0; ctx.shadowColor = 'transparent';
      if (ti >= 1) {
        ctx.fillStyle = 'rgba(255,255,255,' + (0.26 + 0.12 * Math.min(2, ti)) + ')';
        var bw = Math.max(1.2, s * 0.15);
        ctx.fillRect(x - s * 0.82, y - s * 0.6, s * 0.8, bw);
        ctx.fillRect(x + s * 0.02, y - s * 0.6, s * 0.8, bw);
      }
      ctx.font = '900 ' + Math.max(7, Math.round(s * 1.05)) + 'px Pretendard, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(tier.glyph, x, y - s * 0.95 + 1);
      if (ti >= 1) {
        var tw = (tSec || 0) * 3.1 + x * 0.13;
        for (var k = 0; k < ti; k++) {
          var a = 0.55 + 0.45 * Math.sin(tw + k * 2.1);
          if (a < 0.4) continue;
          ctx.globalAlpha = a; ctx.fillStyle = '#ffffff';
          var ox = x + Math.cos(tw * 0.7 + k * 1.9) * s * 1.25, oy = y - s * 1.25 + Math.sin(tw + k) * s * 0.5;
          ctx.beginPath(); ctx.arc(ox, oy, Math.max(1, s * 0.13), 0, 6.283); ctx.fill();
          ctx.globalAlpha = 1;
        }
      }
    } catch (e) { try { ctx.shadowBlur = 0; } catch (e2) {} }
  }

  function drawConveyorLink(ax, az, bx2, bz2, tSec, speed, color) {
    try {
      var dx = bx2 - ax, dz = bz2 - az; var len = Math.sqrt(dx * dx + dz * dz); if (len < 0.01) return;
      var ux = dx / len, uz = dz / len; var px = -uz, pz = ux; var half = 0.16;
      var p1 = project(ax + px * half, az + pz * half, 0.03), p2 = project(bx2 + px * half, bz2 + pz * half, 0.03),
          p3 = project(bx2 - px * half, bz2 - pz * half, 0.03), p4 = project(ax - px * half, az - pz * half, 0.03);
      ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y); ctx.lineTo(p4.x, p4.y); ctx.closePath();
      ctx.fillStyle = 'rgba(22,30,50,.9)'; ctx.fill();
      ctx.strokeStyle = 'rgba(150,180,235,.5)'; ctx.lineWidth = 1; ctx.stroke();
      var spacing = 0.24; var phase = (tSec * speed * 0.7) % spacing;
      for (var w = phase; w < len; w += spacing) {
        var cxp = ax + ux * w, czp = az + uz * w;
        var r1 = project(cxp + px * 0.125, czp + pz * 0.125, 0.04), r2 = project(cxp - px * 0.125, czp - pz * 0.125, 0.04);
        ctx.strokeStyle = color || '#9fc4ff'; ctx.lineWidth = 2.2;
        ctx.beginPath(); ctx.moveTo(r1.x, r1.y); ctx.lineTo(r2.x, r2.y); ctx.stroke();
      }
    } catch (e) {}
  }

  /* M6.8.5 — 출고 전용 도로: 도크 서쪽 열을 +z 로 직진하는 1차선 아스팔트
     (아스팔트 · 타이어 자국 · 연석 · 가장자리 실선 · 금색 중앙 점선 · 진행 셰브론 · 정차 베이 모서리 · 도크 apron) */
  function drawRoad(z, tSec, tileW) {
    try {
      var rd = roadOf(z); if (!rd) return;
      var d = z.dock, sc = cam.ppu / 46;
      var x0 = rd.x0, x1 = rd.x1, cx = rd.cx, z0 = rd.z0, z1 = rd.z1;
      function wq(pts, fill, stroke, lw) {
        ctx.beginPath();
        for (var i = 0; i < pts.length; i++) { var p = project(pts[i][0], pts[i][1], 0); if (i === 0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y); }
        ctx.closePath();
        if (fill) { ctx.fillStyle = fill; ctx.fill(); }
        if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1; ctx.stroke(); }
      }
      function wline(ax, az, bx, bz, stroke, lw) {
        var a = project(ax, az, 0), b = project(bx, bz, 0);
        ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1;
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      }
      /* 1) 아스팔트 몸체 */
      wq([[x0, z0], [x1, z0], [x1, z1], [x0, z1]], '#242a3a', 'rgba(126,140,176,.42)', Math.max(1, 1.2 * sc));
      /* 2) 타이어 자국(어두운 두 줄) */
      wq([[x0 + 0.13, z0 + 0.15], [cx - 0.05, z0 + 0.15], [cx - 0.05, z1 - 0.15], [x0 + 0.13, z1 - 0.15]], 'rgba(10,13,22,.42)');
      wq([[cx + 0.05, z0 + 0.15], [x1 - 0.13, z0 + 0.15], [x1 - 0.13, z1 - 0.15], [cx + 0.05, z1 - 0.15]], 'rgba(10,13,22,.42)');
      /* 3) 연석(양쪽 가장자리 밝은 띠) */
      wq([[x0 - 0.05, z0], [x0 + 0.04, z0], [x0 + 0.04, z1], [x0 - 0.05, z1]], '#7d879e', 'rgba(16,22,36,.5)', 0.6);
      wq([[x1 - 0.04, z0], [x1 + 0.05, z0], [x1 + 0.05, z1], [x1 - 0.04, z1]], '#7d879e', 'rgba(16,22,36,.5)', 0.6);
      /* 4) 가장자리 실선 + 금색 중앙 점선 */
      wline(x0 + 0.10, z0 + 0.1, x0 + 0.10, z1 - 0.1, 'rgba(226,234,255,.46)', Math.max(1, 1.0 * sc));
      wline(x1 - 0.10, z0 + 0.1, x1 - 0.10, z1 - 0.1, 'rgba(226,234,255,.46)', Math.max(1, 1.0 * sc));
      for (var dz = 0.3; dz < z1 - 0.5; dz += 0.86) wline(cx, dz, cx, Math.min(z1 - 0.08, dz + 0.4), 'rgba(255,211,92,.92)', Math.max(1.3, 1.7 * sc));
      /* 5) 진행 방향 셰브론 (+z = 화면 왼쪽 아래) */
      ctx.strokeStyle = 'rgba(226,234,255,.34)'; ctx.lineWidth = Math.max(1.2, 1.6 * sc);
      var chev = [2.1, 4.3, 9.3];
      for (var ci = 0; ci < chev.length; ci++) {
        var zc2 = chev[ci];
        var m0 = project(cx - 0.2, zc2, 0), m1 = project(cx, zc2 + 0.26, 0), m2 = project(cx + 0.2, zc2, 0);
        ctx.beginPath(); ctx.moveTo(m0.x, m0.y); ctx.lineTo(m1.x, m1.y); ctx.lineTo(m2.x, m2.y); ctx.stroke();
      }
      /* 6) 도크 앞 apron — 게이트(남쪽 면)와 차선을 잇는 하역 패드 (tile dock.x, dock.y+1) */
      var gx0 = d.x + 0.04, gx1 = d.x + 0.84, gz0 = d.y + 0.96, gz1 = d.y + 1.44;
      wq([[gx0, gz0], [gx1, gz0], [gx1, gz1], [gx0, gz1]], '#2e3547', 'rgba(255,211,92,.5)', Math.max(1, 1.3 * sc));
      ctx.save();
      ctx.beginPath();
      var hpts = [[gx0, gz0], [gx1, gz0], [gx1, gz1], [gx0, gz1]];
      for (var hi = 0; hi < hpts.length; hi++) { var hq = project(hpts[hi][0], hpts[hi][1], 0); if (hi === 0) ctx.moveTo(hq.x, hq.y); else ctx.lineTo(hq.x, hq.y); }
      ctx.closePath(); ctx.clip();
      ctx.strokeStyle = 'rgba(255,211,92,.26)'; ctx.lineWidth = Math.max(1, 1.3 * sc);
      for (var hz = gz0 - 0.3; hz < gz1 + 0.3; hz += 0.16) {
        var h1 = project(gx0 - 0.05, hz, 0), h2 = project(gx1 + 0.05, hz + 0.22, 0);
        ctx.beginPath(); ctx.moveTo(h1.x, h1.y); ctx.lineTo(h2.x, h2.y); ctx.stroke();
      }
      ctx.restore();
      /* 7) 정차 베이 모서리 브래킷 — 트럭이 서는 자리 (노란 ㄱ자 4개) */
      var bz0 = TRUCK_PARK_Z - TRUCK_HL - 0.24, bz1 = TRUCK_PARK_Z + TRUCK_HL + 0.24, bx0 = x0 + 0.06, bx1 = x1 - 0.06, bl = 0.2;
      var bcol = 'rgba(255,211,92,.86)'; var blw = Math.max(1.4, 1.9 * sc);
      wline(bx0, bz0, bx0 + bl, bz0, bcol, blw); wline(bx0, bz0, bx0, bz0 + bl, bcol, blw);
      wline(bx1, bz0, bx1 - bl, bz0, bcol, blw); wline(bx1, bz0, bx1, bz0 + bl, bcol, blw);
      wline(bx0, bz1, bx0 + bl, bz1, bcol, blw); wline(bx0, bz1, bx0, bz1 - bl, bcol, blw);
      wline(bx1, bz1, bx1 - bl, bz1, bcol, blw); wline(bx1, bz1, bx1, bz1 - bl, bcol, blw);
    } catch (e) {}
  }

  /* 도크 타일을 출고 창고 건물로 강화 (M6.8.1) */
  function drawWarehouse(z, tSec, tileW, tileH) {
    try {
      var dk = z.dock; if (!dk) return;
      var x0 = dk.x + 0.06, x1 = dk.x + 0.94, z0 = dk.y + 0.06, z1 = dk.y + 0.94, H = 0.52;
      diamond(dk.x, dk.y, dk.x + 1, dk.y + 1, 0);
      ctx.fillStyle = 'rgba(255,211,92,.16)'; ctx.fill();
      ctx.strokeStyle = 'rgba(255,211,92,.85)'; ctx.lineWidth = 1.4; ctx.stroke();
      function fq(pts, fill, stroke) {
        ctx.beginPath(); ctx.moveTo(pts[0].x, pts[0].y); for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y); ctx.closePath();
        ctx.fillStyle = fill; ctx.fill();
        if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1; ctx.stroke(); }
      }
      var st = 'rgba(40,26,8,.55)';
      /* 동쪽 면 (x = x1) */
      fq([project(x1, z0, 0), project(x1, z1, 0), project(x1, z1, H), project(x1, z0, H)], '#b37a1d', st);
      /* 남쪽 면 (z = z1) */
      fq([project(x0, z1, 0), project(x1, z1, 0), project(x1, z1, H), project(x0, z1, H)], '#d99b2e', st);
      /* 지붕 */
      diamond(x0, z0, x1, z1, H);
      ctx.fillStyle = '#f4bc42'; ctx.fill();
      ctx.strokeStyle = 'rgba(90,58,12,.8)'; ctx.lineWidth = 1.2; ctx.stroke();
      /* 지붕 턱 라인 */
      var tA = project(x0, z0, H), tB = project(x1, z0, H), tC = project(x1, z1, H), tD = project(x0, z1, H);
      ctx.strokeStyle = 'rgba(255,240,180,.75)'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(tD.x, tD.y); ctx.lineTo(tA.x, tA.y); ctx.lineTo(tB.x, tB.y); ctx.stroke();
      /* 출고 게이트 문 (남쪽 면) */
      var xc = (x0 + x1) / 2, dw = 0.17, dh = 0.3;
      fq([project(xc - dw, z1, 0), project(xc + dw, z1, 0), project(xc + dw, z1, dh), project(xc - dw, z1, dh)], '#3a2a12', '#ffe08a');
      /* 적재 박스가 지붕 위에 티어별 상자 더미로 쌓인다 (n/cap 에 비례, 최대 14개) */
      var wh = z.wh || defaultWh(); var capZ = whCapOf(z); var frac = capZ ? wh.n / capZ : 0;
      var TZ = tiersOf(state.cur);
      var nb = Math.min(10, Math.ceil(Math.min(1, frac) * 10));
      var bs = Math.max(3, tileW * 0.065);
      var baseP = project(x0 + 0.44, z0 + 0.42, H);
      var leftB = nb, layB = 0;
      while (leftB > 0 && layB < 5) {
        var nrow = Math.min(leftB, Math.max(1, 4 - layB));
        for (var ib = 0; ib < nrow; ib++) {
          var cxb = baseP.x + (ib - (nrow - 1) / 2) * bs * 2.2;
          var cyb = baseP.y - layB * bs * 1.45;
          drawTierBox(cxb, cyb, bs, (layB + ib) % TZ.length, TZ[(layB + ib) % TZ.length], 0, tSec);
        }
        leftB -= nrow; layB++;
      }
      /* 창고 이름 탭 */
      var dp = project(dk.x + 0.5, dk.y + 0.5, 0);
      ctx.font = '900 ' + Math.max(9, 10 * cam.ppu / 46) + 'px Pretendard, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(8,12,24,.8)'; ctx.strokeText('출고', dp.x, dp.y + 2);
      ctx.fillStyle = '#ffe08a'; ctx.fillText('출고', dp.x, dp.y + 2);
    } catch (e) {}
  }

  function drawWarehouseBadge(z, tSec) {
    try {
      var dk = z.dock; if (!dk) return;
      var wh = z.wh || defaultWh(); var cap = whCapOf(z); var frac = cap ? wh.n / cap : 0;
      var top = project(dk.x + 0.5, dk.y + 0.5, 0.6);
      var w = Math.max(50, 1.45 * (2 * SQ * cam.ppu) * 0.72), h = 7;
      var gx = top.x - w / 2, gy = top.y - 8;
      var col = frac >= WH_FULL_FRAC ? '#ff6a6a' : (frac >= WH_WARN_FRAC ? '#ffd35c' : '#63e08a');
      /* 적재량 칩 */
      var txt = '🏭 ' + wh.n + '/' + cap;
      ctx.font = '900 10px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var tw = ctx.measureText(txt).width + 12;
      var chipX = clamp(top.x, tw / 2 + 4, VW - tw / 2 - 4);
      ctx.fillStyle = 'rgba(10,16,32,.86)'; roundRect(chipX - tw / 2, gy - 17, tw, 15, 7); ctx.fill();
      ctx.strokeStyle = col; ctx.lineWidth = 1; roundRect(chipX - tw / 2 + 0.5, gy - 16.5, tw - 1, 14, 7); ctx.stroke();
      ctx.fillStyle = '#ffe9a8'; ctx.fillText(txt, chipX, gy - 9);
      /* 적재 게이지 */
      ctx.fillStyle = 'rgba(8,12,24,.88)'; roundRect(gx, gy, w, h, 3.5); ctx.fill();
      if (frac > 0) {
        ctx.fillStyle = col;
        roundRect(gx + 1, gy + 1, Math.max(2, (w - 2) * Math.min(1, frac)), h - 2, 2.5); ctx.fill();
      }
      ctx.strokeStyle = 'rgba(255,255,255,.4)'; ctx.lineWidth = 1; roundRect(gx, gy, w, h, 3.5); ctx.stroke();
      /* 80%↑ 출고 유도 배지 (노랑 → 빨강) */
      if (z.unlocked && frac >= WH_WARN_FRAC) {
        var pulse = 0.62 + 0.38 * Math.sin(tSec * 8);
        ctx.globalAlpha = pulse;
        var bad = frac >= WH_FULL_FRAC;
        var t2 = bad ? '📦 만적! 확장·운송 보강' : ('📦 ' + Math.round(frac * 100) + '% · 확장·운송 보강');
        ctx.font = '900 10px Pretendard, sans-serif';
        var tw2 = ctx.measureText(t2).width + 14;
        var bx2 = clamp(top.x - tw2 / 2, 4, VW - tw2 - 4);
        ctx.fillStyle = bad ? 'rgba(230,62,62,.95)' : 'rgba(255,196,54,.95)';
        roundRect(bx2, gy - 38, tw2, 18, 9); ctx.fill();
        ctx.strokeStyle = bad ? '#ffb3b3' : '#7a5200'; ctx.lineWidth = 1.2; roundRect(bx2, gy - 38, tw2, 18, 9); ctx.stroke();
        ctx.fillStyle = '#2a1400'; ctx.fillText(t2, bx2 + tw2 / 2, gy - 28.5);
        ctx.globalAlpha = 1;
      }
    } catch (e) {}
  }

  function corridorDistToDock(z) {
    var cs = {}; for (var i = 0; i < z.corridor.length; i++) cs[tkey(z.corridor[i][0], z.corridor[i][1])] = 1;
    var dist = {}; if (!z.dock) return dist;
    var sk = tkey(z.dock.nx, z.dock.ny); if (!cs[sk]) return dist;
    var q = [[z.dock.nx, z.dock.ny]]; dist[sk] = 0; var head = 0;
    var dirs = [[0, -1], [0, 1], [-1, 0], [1, 0]];
    while (head < q.length) {
      var c = q[head++]; var cd0 = dist[tkey(c[0], c[1])];
      for (var d = 0; d < 4; d++) {
        var nx = c[0] + dirs[d][0], ny = c[1] + dirs[d][1]; var k = tkey(nx, ny);
        if (!cs[k] || dist[k] !== undefined) continue;
        dist[k] = cd0 + 1; q.push([nx, ny]);
      }
    }
    return dist;
  }

  function drawTruckFx(z, dtSec) {
    if (!truckFx.length || !z.dock) return;
    var cdist = corridorDistToDock(z);
    var seq = [[z.dock.x + 0.5, z.dock.y + 0.5]];
    var cs = z.corridor.slice().sort(function (a, b) { return (cdist[tkey(a[0], a[1])] || 0) - (cdist[tkey(b[0], b[1])] || 0); });
    for (var i = 0; i < cs.length; i++) seq.push([cs[i][0] + 0.5, cs[i][1] + 0.5]);
    if (seq.length < 2) return;
    var now = nowMs();
    for (var k = 0; k < truckFx.length; k++) {
      var tr = truckFx[k]; if (tr.zi !== state.cur) continue;
      var u = (now - tr.t0) / tr.dur; if (u < 0 || u > 1) continue;
      var f = u * (seq.length - 1); var i0 = Math.min(seq.length - 2, Math.floor(f)); var fr = f - i0;
      var wx = seq[i0][0] + (seq[i0 + 1][0] - seq[i0][0]) * fr;
      var wz = seq[i0][1] + (seq[i0 + 1][1] - seq[i0][1]) * fr;
      var p = project(wx, wz, 0.16); var sc = cam.ppu / 46;
      /* 출고 버스트: 도크에서 돈 링·코인이 튀는 연출 (트럭 출발 직후) */
      if (u < 0.45) {
        var bu = u / 0.45;
        var dp0 = project(z.dock.x + 0.5, z.dock.y + 0.5, 0.25);
        ctx.globalAlpha = 1 - bu;
        ctx.strokeStyle = '#ffe066'; ctx.lineWidth = 3 * (1 - bu) + 1;
        ctx.beginPath(); ctx.arc(dp0.x, dp0.y, 10 + 46 * bu * sc, 0, 6.283); ctx.stroke();
        ctx.fillStyle = '#ffe066';
        for (var ci = 0; ci < 7; ci++) {
          var angc = ci * 0.9 + 0.3;
          var rcx = dp0.x + Math.cos(angc) * (8 + 34 * bu) * sc, rcy = dp0.y - 6 * sc - Math.sin(angc) * (14 + 26 * bu) * sc - 10 * bu;
          ctx.beginPath(); ctx.arc(rcx, rcy, Math.max(1.5, 3.2 * (1 - bu) * sc), 0, 6.283); ctx.fill();
        }
        ctx.globalAlpha = 1;
      }
      /* M6.8.4 — 동전 포물선: 출고 도크에서 HUD 잔액(좌상단)으로 동전이 날아가 카운트업 */
      if (tr.arc && tr.pay > 0) {
        var ua = clamp(u / 0.78, 0, 1);
        if (ua > 0 && ua < 1) {
          var ans = Math.min(9, 5 + Math.floor((tr.pay || 0) / 1200));
          var sp0 = project(z.dock.x + 0.75, z.dock.y + 1.15, 0.35);
          var ex = 58, ey = 16;
          for (var ai2 = 0; ai2 < ans; ai2++) {
            var tt = clamp(ua - ai2 * 0.034, 0, 1); if (tt <= 0 || tt >= 1) continue;
            var cxp2 = sp0.x + (ex - sp0.x) * tt;
            var cyp2 = sp0.y + (ey - sp0.y) * tt - Math.sin(Math.PI * tt) * (44 + (ai2 % 3) * 9);
            ctx.globalAlpha = 0.9;
            ctx.fillStyle = '#ffd94a'; ctx.strokeStyle = '#a86a00'; ctx.lineWidth = 1;
            ctx.beginPath(); ctx.arc(cxp2, cyp2, 3.4 * sc, 0, 6.283); ctx.fill(); ctx.stroke();
            ctx.fillStyle = '#fff6c0'; ctx.beginPath(); ctx.arc(cxp2 - 1 * sc, cyp2 - 1 * sc, 1.1 * sc, 0, 6.283); ctx.fill();
            ctx.globalAlpha = 1;
          }
        }
      }
    }
  }
  /* M6.8.2 산업용 설비 애니메이션 — 4프레임(스윙·스캔)을 레벨에 따라 가속 */
  var IND_ANIM = {
    robot_workshop: { seq: [0, 1, 2, 3, 2, 1], spd: 1.05 },
    robot_arm:      { seq: [0, 1, 2, 3, 2, 1], spd: 0.95 },
    robot_inspect:  { seq: [0, 1, 2, 3],       spd: 1.30 },
    robot_auto:     { seq: [0, 1, 2, 3, 2, 1], spd: 0.90 }
  };
  function animSprKey(def, r, tSec) {
    if (!def) return null;
    /* M6.8.6 소프트회사 — 4프레임 타이핑 모션(좌/우 손 번갈아) + 가끔 멈춰 생각 */
    if (SOFT_ANIM[def.spr]) {
      var sst = softTypingState(def, r, tSec);
      if (sst) return sst.fi === 0 ? def.spr : def.spr + '_' + sst.fi;
    }
    var ia = IND_ANIM[def.anim];
    if (ia) {
      var fi0 = ia.seq[Math.floor(tSec * ia.spd * (0.85 + r.lv * 0.22) + (r.bx + r.by) * 0.63) % ia.seq.length];
      return fi0 === 0 ? def.spr : def.spr + '_' + fi0;
    }
    if (def.anim === 'trade_gantry') {
      var f2 = Math.floor(tSec * (0.35 + r.lv * 0.12) + (r.bx + r.by) * 0.5) % 4;
      return f2 === 0 ? 'trade_gantry' : 'trade_gantry_' + f2;
    }
    if (def.anim === 'game_trophy') {
      var f3 = Math.floor(tSec * (1.1 + r.lv * 0.28) + (r.bx + r.by) * 0.4) % 4;
      return f3 === 0 ? 'game_trophy' : 'game_trophy_' + f3;
    }
    return def.spr;
  }

  function roundRect(x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath();
  }
  function diamond(x, y, x2, y2, h) {
    var p1 = project(x, y, h), p2 = project(x2, y, h), p3 = project(x2, y2, h), p4 = project(x, y2, h);
    ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y); ctx.lineTo(p4.x, p4.y); ctx.closePath();
  }

  /* Real sector workspaces: no fantasy moon/stars. Soft vignette expresses materials and task lighting. */
  function drawBackground(sc, tSec, H, W) {
    /* M6.9.16 현실 톤(뮤즈 #687): 중성 베이스 70 / 포인트 20 / 강조 10 — 네온 그라데이션 금지 */
    var zi=state.cur, pal=[['#3d4249','#4a5058','#33383e'],['#4b5560','#5d6874','#414a54'],['#3f5661','#4d6773','#374b55'],['#4a4d59','#5b5f6d','#3c3f4a'],['#4d5257','#5d6268','#3f4449']][zi];
    var g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,pal[0]);g.addColorStop(.48,pal[1]);g.addColorStop(1,pal[2]);ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
    var r=ctx.createRadialGradient(W*.43,H*.44,0,W*.48,H*.45,Math.max(W,H)*.77);r.addColorStop(0,'rgba(224,239,247,.10)');r.addColorStop(1,'rgba(0,0,0,.38)');ctx.fillStyle=r;ctx.fillRect(0,0,W,H);
  }
  // Deterministic original material textures, cached once; no added network or per-frame random work.
  var floorTiles={};
  function floorMaterial(zi,variant){
    var key=zi+':'+variant;if(floorTiles[key])return floorTiles[key];
    var c=document.createElement('canvas'),sz=96;c.width=c.height=sz;var g=c.getContext('2d');
    if(materialReady&&materialImg){
      g.save();g.translate(sz/2,sz/2);if(variant===2&&zi!==1)g.rotate(Math.PI);
      g.drawImage(materialImg,zi*192,0,192,192,-sz/2,-sz/2,sz,sz);g.restore();
      if(variant!==1){g.fillStyle=variant===0?'rgba(15,20,25,.05)':'rgba(235,235,230,.035)';g.fillRect(0,0,sz,sz);}
      floorTiles[key]=c;return c;
    }
    var im=g.createImageData(sz,sz);
    /* M6.9.16 현실 바닥: 소프트=그레이 카펫, 게임=밝은 오크, 은행=밝은 석재 (뮤즈 #687) */
    var base=[[78,86,92],[185,190,198],[110,117,119],[196,178,151],[165,158,148],[178,176,168]][zi],seed=9817+zi*557+variant*83;
    function rnd(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;}
    for(var y=0;y<sz;y++)for(var x=0;x<sz;x++){
      var k=(y*sz+x)*4,n=(rnd()-.5)*(zi===3?13:18),wave=Math.sin(x*.21+y*.16)*1.9+Math.sin(x*.05-y*.07)*2.8;
      if(zi===1)wave+=Math.sin(x*.7)*4;
      if(zi===4)wave+=Math.sin(x*.09+Math.sin(y*.065)*1.4)*4;
      var fleck=rnd()<.022?(zi===4?-18:9):0;
      for(var j=0;j<3;j++)im.data[k+j]=base[j]+n+wave+fleck+(variant-1)*2;im.data[k+3]=255;
    }
    g.putImageData(im,0,0);
    // Floorboard seams in the software workspace; subtle industrial slab joints elsewhere.
    if(zi===1){g.strokeStyle='rgba(18,30,36,.18)';g.lineWidth=1;for(var i=0;i<3;i++){g.beginPath();g.moveTo(i*32,0);g.lineTo(i*32,96);g.stroke();}}
    else if(zi===4){g.strokeStyle='rgba(255,255,255,.18)';g.lineWidth=1;g.strokeRect(.5,.5,95,95);}
    floorTiles[key]=c;return c;
  }
  // Cache the static projected floor as a single bitmap. Runtime draws 1 image, not 192 tiles.
  // Keep only the two most recently viewed sectors; the texture atlas remains the source.
  var groundCache={},groundCacheOrder=[],groundBuilds=0;
  function groundFor(zi){
    if(groundCache[zi]){groundCacheOrder=groundCacheOrder.filter(function(q){return q!==zi;});groundCacheOrder.push(zi);return groundCache[zi];}
    var res=70,ax=ROWS*SQ*res+50,ay=50,c=document.createElement('canvas');
    c.width=Math.ceil((COLS+ROWS)*SQ*res+100);c.height=Math.ceil((COLS+ROWS)*SQ*SEL*res+108);
    var g=c.getContext('2d');
    function pp(x,y,h){return{x:ax+(x-y)*SQ*res,y:ay+((x+y)*SQ*SEL-(h||0)*CEL)*res};}
    function poly(x,y,x2,y2,h){var a=pp(x,y,h),b=pp(x2,y,h),d=pp(x2,y2,h),e=pp(x,y2,h);g.beginPath();g.moveTo(a.x,a.y);g.lineTo(b.x,b.y);g.lineTo(d.x,d.y);g.lineTo(e.x,e.y);g.closePath();}
    poly(-.36,-.36,COLS+.36,ROWS+.36,-.19);g.fillStyle='#2e3438';g.fill();
    poly(-.42,-.42,COLS+.42,ROWS+.42,-.02);g.fillStyle=zi===2?'#6d8288':'#8b9196';g.fill();
    for(var y=0;y<ROWS;y++)for(var x=0;x<COLS;x++){
      var a=pp(x,y,0),b=pp(x+1,y,0),d=pp(x,y+1,0),im=floorMaterial(zi,(x*7+y*11)%3);
      g.save();g.transform((b.x-a.x)/96,(b.y-a.y)/96,(d.x-a.x)/96,(d.y-a.y)/96,a.x,a.y);g.drawImage(im,0,0,96,96);g.restore();
      poly(x,y,x+1,y+1,0);g.strokeStyle=zi===4?'rgba(40,55,56,.28)':'rgba(14,24,29,.24)';g.lineWidth=.85;g.stroke();
    }
    var out={im:c,ax:ax,ay:ay,res:res};groundCache[zi]=out;groundCacheOrder.push(zi);groundBuilds++;
    while(groundCacheOrder.length>2){var old=groundCacheOrder.shift();if(groundCache[old]){groundCache[old].im.width=1;groundCache[old].im.height=1;delete groundCache[old];}}
    return out;
  }
  function drawGround(zi){
    var gr=groundFor(zi),p=project(0,0,0),k=cam.ppu/gr.res;
    ctx.drawImage(gr.im,p.x-gr.ax*k,p.y-gr.ay*k,gr.im.width*k,gr.im.height*k);
    if(materialReady)materialDrawn++;
  }
  function drawBusinessPerson(p,height,color,tSec,moving,seed){
    var h=height,bb=moving?-Math.abs(Math.sin(tSec*8+seed))*h*.045:0,xx=p.x,yy=p.y+bb;
    ctx.fillStyle='rgba(0,0,0,.23)';ctx.beginPath();ctx.ellipse(xx,yy+1,h*.21,h*.09,0,0,6.283);ctx.fill();
    var swing=moving?Math.sin(tSec*8+seed)*h*.07:0;
    ctx.fillStyle='#222b34';roundRect(xx-h*.14,yy-h*.31+swing,h*.11,h*.29,1.5);ctx.fill();roundRect(xx+h*.025,yy-h*.31-swing,h*.11,h*.29,1.5);ctx.fill();
    var coat=ctx.createLinearGradient(xx-h*.2,0,xx+h*.2,0);coat.addColorStop(0,'#26333e');coat.addColorStop(.5,color);coat.addColorStop(1,'#34434e');
    ctx.fillStyle=coat;roundRect(xx-h*.19,yy-h*.68,h*.38,h*.39,2.5);ctx.fill();
    ctx.fillStyle='#e4e3dc';ctx.beginPath();ctx.moveTo(xx-h*.065,yy-h*.64);ctx.lineTo(xx+h*.07,yy-h*.64);ctx.lineTo(xx,yy-h*.47);ctx.closePath();ctx.fill();
    ctx.fillStyle='#ab8c73';ctx.beginPath();ctx.arc(xx,yy-h*.8,h*.14,0,6.283);ctx.fill();ctx.fillStyle='#3b342e';ctx.beginPath();ctx.arc(xx,yy-h*.84,h*.135,Math.PI,Math.PI*2);ctx.fill();
    ctx.fillStyle='rgba(235,227,211,.6)';ctx.fillRect(xx-h*.10,yy-h*.59,h*.04,h*.07);
  }

  function drawScene(now) {
    if (!ctx || !state) return;
    var W=cvs.clientWidth||384,H=cvs.clientHeight||520,dpr=Math.min(2,window.devicePixelRatio||1);
    // Correct canvas physical buffer after dock/viewport changes, not only browser window resize.
    var bw=Math.max(1,Math.floor(W*dpr)),bh=Math.max(1,Math.floor(H*dpr));
    if(cvs.width!==bw||cvs.height!==bh){cvs.width=bw;cvs.height=bh;ctx.setTransform(dpr,0,0,dpr,0,0);}
    VW=W;VH=H;
    /* 카메라 보간 (m3_view 동일: tx/tz/ppu → target lerp) */
    cam.tx += (cam.gx - cam.tx) * 0.18; cam.tz += (cam.gz - cam.tz) * 0.18; cam.ppu += (cam.ppuT - cam.ppu) * 0.18;
    var tSec = now / 1000;
    var zi = state.cur, sc = ZONES[zi], z = activeZone();
    softLastNow = now;
    softFrameInfo = { tSec: tSec, rooms: [] };
    ctx.clearRect(0, 0, W, H);
    drawBackground(sc, tSec, H, W);

    var tileW = 2 * SQ * cam.ppu;              /* 아이소 타일 한 변(화면) */
    var tileH = 2 * SQ * SEL * cam.ppu;

    drawGround(zi);
    /* --- M6.8.5 출고 전용 도로 — 도크 서쪽 열의 1차선 아스팔트 (공장·복도·공정실 타일 밖). M6.9.0: 소프트회사(project)는 도로 없음 --- */
    if(z.unlocked&&z.dock){if(zi===2)drawHarborLane(z,tSec,tileW);else if(zi===0||zi===4)drawRoad(z,tSec,tileW);}
    /* M6.9.16 — 사무 구역(소프트·게임) 손그림 평면: 3×3 오픈 오피스 + 하단 회의실. 복도 강제 없음 */
    if (z.unlocked && isOfficeZone(zi) && roomsReady && ROOMS) drawOfficePlan(zi, z, tSec, tileW, tileH);
    /* M6.9.16 — 은행(5) 손그림 평면: 왼쪽 긴 창구(대기 줄) + 오른쪽 VIP·예금상담·대출/카드 상담 */
    if (z.unlocked && isBankZone(zi) && roomsReady && ROOMS) drawBankPlan(zi, z, tSec, tileW, tileH);
    /* --- 통로 타일 = 컨베이어 벨트 (M6.8.1: 도크 방향으로 롤러가 흐르고, 로봇·엔지니어가 늘수록 빨라진다) --- */
    diag.corridorRender={zone:zi,rollers:0,roomBelts:0,vehicleLane:0,pedestrian:0,carts:0};
    var cdist = z.dock ? corridorDistToDock(z) : {};
    var beltSpd = z.unlocked ? zoneBeltSpeed(z) : 1;
    for (var c = 0; c < z.corridor.length; c++) {
      var ct = z.corridor[c];
      var dc0 = cdist[tkey(ct[0], ct[1])];
      var dirx = 0, dirz = 0;
      if (z.dock && dc0 !== undefined) {
        if (dc0 === 0) { dirx = z.dock.x - ct[0]; dirz = z.dock.y - ct[1]; }
        else {
          var nb4 = [[0, -1], [0, 1], [-1, 0], [1, 0]];
          for (var q4 = 0; q4 < 4; q4++) {
            var nx4 = ct[0] + nb4[q4][0], ny4 = ct[1] + nb4[q4][1];
            if (cdist[tkey(nx4, ny4)] === dc0 - 1) { dirx = nb4[q4][0]; dirz = nb4[q4][1]; break; }
          }
        }
      }
      // Factory alone uses belt equipment. Other pathways are actual floor/marked transportation surfaces.
      diamond(ct[0],ct[1],ct[0]+1,ct[1]+1,0);
      if(zi===0){
        ctx.fillStyle='#3b4864';ctx.fill();ctx.strokeStyle='rgba(160,185,235,.45)';ctx.lineWidth=1.2;ctx.stroke();
        diamond(ct[0]+.1,ct[1]+.1,ct[0]+.9,ct[1]+.9,.01);ctx.fillStyle='rgba(20,27,44,.78)';ctx.fill();
      }else if(zi===2){
        ctx.fillStyle='rgba(56,67,69,.78)';ctx.fill();ctx.strokeStyle='rgba(211,185,101,.65)';ctx.lineWidth=.8;ctx.stroke();
        diag.corridorRender.vehicleLane++;
        if(dirx||dirz){
          var ux=-dirz,uz=dirx,cx=ct[0]+.5,cz=ct[1]+.5;
          for(var side of [-1,1]){
            laneLine(cx+ux*.39*side-dirx*.35,cz+uz*.39*side-dirz*.35,cx+ux*.39*side+dirx*.35,cz+uz*.39*side+dirz*.35,'rgba(232,199,91,.82)',Math.max(1,1.3*cam.ppu/46));
          }
        }
      }else{
        // Clear normal walkways: wood in office, commercial carpet in arcade, polished stone in bank.
        ctx.fillStyle=zi===1?'rgba(255,255,255,.34)':zi===3?'rgba(255,252,244,.30)':'rgba(234,231,213,.34)';
        ctx.fill();ctx.strokeStyle=zi===4?'rgba(104,120,119,.22)':'rgba(155,165,167,.20)';ctx.lineWidth=.55;ctx.stroke();
        diag.corridorRender.pedestrian++;
      }
      if((dirx||dirz)&&zi===0){
        diag.corridorRender.rollers++;
        var pxr = -dirz, pzr = dirx;
        var phase = (tSec * 1.35 * beltSpd) % 0.22;
        for (var jr = 0; jr < 4; jr++) {
          var off = -0.33 + jr * 0.22 + phase;
          var rx0 = ct[0] + 0.5 + dirx * off - pxr * 0.3, rz0 = ct[1] + 0.5 + dirz * off - pzr * 0.3;
          var rx1 = ct[0] + 0.5 + dirx * off + pxr * 0.3, rz1 = ct[1] + 0.5 + dirz * off + pzr * 0.3;
          var sp0 = project(rx0, rz0, 0.015), sp1 = project(rx1, rz1, 0.015);
          ctx.strokeStyle = hexA(sc.color, 0.5 + 0.25 * Math.sin(tSec * 4 + ct[0] + ct[1]));
          ctx.lineWidth = Math.max(1.5, 2.2 * cam.ppu / 46);
          ctx.beginPath(); ctx.moveTo(sp0.x, sp0.y); ctx.lineTo(sp1.x, sp1.y); ctx.stroke();
        }
      }
    }
    /* --- 출고 창고 (도크) + M6.8.4 도크 레벨러·상자 더미·공구함 / M6.9.0 소프트회사는 프로젝트 출시 보드 허브 --- */
    if (z.dock) {
      if (zi === SOFT_ZONE) drawSoftHub(z, tSec, tileW, tileH);
      else if(zi>=2)drawIndustryHub(zi,z,tSec,tileW,tileH);
      else { drawWarehouse(z, tSec, tileW, tileH); drawDockProps(z, tSec, tileW); }
    }

    /* --- 도심 데코 (m67 city 데코 계승): 격자 밖 벚꽃나무·가로등 --- */
    var decor = zi===2?[[0.2,3.2,'z345_lighthouse',.8],[COLS-.45,3.6,'z345_port_office',.8],[COLS-5.6,.25,'z345_radar',.62]]:
      zi===3?[[0.2,3.2,'z345_arcade_portal',.68],[COLS-.45,3.6,'z345_arcade_racer',.67],[COLS-2.2,ROWS-.30,'z345_arcade_drink',.45]]:
      zi===4?[[-.32,3.2,'z345_bank_exterior',.78],[COLS-.15,3.6,'z345_bank_tower',.75],[COLS-2.2,ROWS-.2,'z345_bank_cctv',.47]]:
      [[.18,3.2,'city_lantern',.58],[COLS-.18,3.6,'city_lantern',.58],[COLS-2.2,ROWS-.18,'city_lantern',.58]];
    for (var di = 0; di < decor.length; di++) {
      var dc=decor[di],txd=Math.floor(dc[0]),tyd=Math.floor(dc[1]);
      if(isCorridorTile(z,txd,tyd)||z.rooms.some(function(q){return txd>=q.bx&&txd<q.bx+2&&tyd>=q.by&&tyd<q.by+2;}))continue;
      var dpp=project(dc[0],dc[1],0);
      drawSpr(dc[2], dpp.x, dpp.y, tileW * dc[3], 0.92);
    }
    /* --- 슬롯 마커 (＋) : 바닥 점선·복도 연장 슬롯은 방/캐릭터 아래, 골드 배지는 방 위 --- */
    if (z.unlocked&&!watching) drawSlotsUnder(z,tSec);

    /* --- 방(공정실) — 뒤에서 앞으로 (bx+by 정렬) --- */
    var rooms = z.rooms.slice().sort(function (a, b) { return (a.bx + a.by) - (b.bx + b.by); });
    for (var ri = 0; ri < rooms.length; ri++) drawRoom(zi, z, rooms[ri], sc, tSec, tileW, tileH);
    if (z.unlocked&&!watching) drawSlotsBadges(z,tSec);

    /* --- M6.8.4: 바닥 먼지 뭉치 · 거품/반짝이 궤적 (액터 아래) --- */
    if (z.unlocked && zi<3) drawDustFloor(z, tSec, zi);

    /* --- 직원 + 작업 토큰 --- */
    var actors = [];
    var workSeen = {};
    for (var si = 0; si < z.staff.length; si++) {
      var st = z.staff[si];
      if (st.state === 'work' && st.roomUid) { var kk = st.roomUid; var wn = workSeen[kk] || 0; workSeen[kk] = wn + 1; st._ox = (wn % 2 === 0) ? -0.15 : 0.15; }
      else st._ox = 0;
      actors.push({ kind: 'staff', o: st, depth: st.x + st.y });
    }
    if (zi !== SOFT_ZONE && z.unlocked && z.crew) {
      for (var cj = 0; cj < z.crew.length; cj++) {
        var cc0 = z.crew[cj];
        actors.push({ kind: 'crew', o: cc0, depth: cc0.x + cc0.y + (cc0.kind === 'courier' ? 0.02 : -0.02) });
      }
    }
    var trAct = z.truck;
    if (zi !== SOFT_ZONE && z.unlocked && trAct && trAct.st !== 'idle' && z.dock) { var trRp = truckRenderPos(z, trAct); if (trRp) actors.push({ kind: 'truck', depth: trRp.cx + trRp.cz - 0.02 }); }
    var queuedGroups={},queuedBadges=[];
    for(var ti=0;zi!==SOFT_ZONE&&ti<z.tokens.length;ti++){
      var tk=z.tokens[ti];if(tk.state==='process')continue;
      var qidx=0,stationary=tk.state==='queue'||tk.state==='hold';
      if(stationary){
        var qkey=tk.state+':'+(tk.roomUid||'')+':'+tk.x+':'+tk.y;
        var grp=queuedGroups[qkey];if(!grp){grp={n:0,x:tk.x,y:tk.y};queuedGroups[qkey]=grp;queuedBadges.push(grp);}
        qidx=grp.n++;if(qidx>=6)continue; // render six physical items max; all queue & settlement state retained
      }
      var qpos=stationary?queuePosition(tk,qidx):{x:tk.x,y:tk.y};
      actors.push({kind:'token',o:tk,depth:qpos.x+qpos.y+.01,qidx:qidx});
    }
    actors.sort(function (a, b) { return a.depth - b.depth; });
    for (var ai = 0; ai < actors.length; ai++) {
      var a = actors[ai];
      if (a.kind === 'staff') drawStaff(a.o, z, tSec);
      else if (a.kind === 'crew') drawCrew(a.o, z, tSec, zi);
      else if (a.kind === 'truck') drawTruck(z, tSec, tileW, zi);
      else drawToken(a.o, a.qidx, sc, tSec);
    }
    for(var qb=0;qb<queuedBadges.length;qb++){var qg=queuedBadges[qb];if(qg.n<=6)continue;var qp=project(qg.x,qg.y,.07);var qt='+'+(qg.n-6);ctx.font='800 9px Pretendard,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';var qw=ctx.measureText(qt).width+9;ctx.fillStyle='rgba(15,25,37,.92)';roundRect(qp.x-qw/2,qp.y+4,qw,13,5);ctx.fill();ctx.fillStyle='#f1dd9b';ctx.fillText(qt,qp.x,qp.y+10.5);}
    /* --- M6.8.4: 출고 도크 신호등 + 상차 게이지/도장/콤보 (트럭 위 오버레이) · M6.9.0 소프트회사는 프로젝트 FX --- */
    if (zi===0&&z.unlocked&&z.dock) drawTruckOverlay(z,tSec,zi);
    else if(zi>=2&&z.unlocked&&z.dock)drawIndustryOverlay(zi,z,tSec,tileW);

    /* --- 말풍선 · 이름표 --- */
    if(!watching)for (var r2 = 0; r2 < z.rooms.length; r2++) drawRoomLabel(zi,z,z.rooms[r2],tSec);

    /* --- M6.8.1: 출고 트럭 이펙트 + 창고 적재 게이지 배지 / M6.9.0 소프트회사는 개발 구슬·버그·출시 리뷰·판매 그래프 --- */
    if (zi === SOFT_ZONE) {
      drawSoftProjectFx(zi, z, tSec);
    } else {
      if(zi===0)drawTruckFx(z,tSec);
      if(z.unlocked&&zi===0)drawWarehouseBadge(z,tSec);
    }

    /* --- 떠오르는 +원 --- */
    for (var f = floatList.length - 1; f >= 0; f--) {
      var fl = floatList[f]; if (fl.zi !== undefined && fl.zi !== zi) continue; var age = (now - fl.t0) / 1000;
      var p = project(fl.x, fl.z, 0.75);
      var al = Math.max(0, 1 - age / (fl.ttl / 1000));
      ctx.globalAlpha = al; ctx.font = '900 13px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var line=String(fl.txt),maxW=Math.max(100,VW-30);while(line.length>3&&ctx.measureText(line).width>maxW)line=line.slice(0,-2)+'…';
      var fw=Math.min(maxW,ctx.measureText(line).width+16),fy=watching?48:91;
      ctx.fillStyle='rgba(12,20,33,.90)';roundRect((VW-fw)/2,fy-10,fw,20,9);ctx.fill();ctx.fillStyle=fl.color;ctx.fillText(line,VW/2,fy+.5);
      ctx.globalAlpha = 1;
    }

    var receipt=incomeFloats[zi];if(receipt&&now-receipt.t0<1350){var msg='+'+fmt(receipt.amount)+'원';ctx.font='900 13px Pretendard,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
      var rw=ctx.measureText(msg).width+24,rx=VW-rw/2-8,ry=watching?19:67;ctx.globalAlpha=clamp((1350-(now-receipt.t0))/350,0,1);ctx.fillStyle='rgba(11,23,30,.96)';roundRect(rx-rw/2,ry-11,rw,22,10);ctx.fill();ctx.strokeStyle='#f7d66b';ctx.lineWidth=1;ctx.stroke();ctx.fillStyle='#ffdc78';ctx.fillText(msg,rx,ry+.5);ctx.globalAlpha=1;}
    /* 구역 배지 */
    ctx.font = '900 11px Pretendard, sans-serif'; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
    var zy=watching?8:56;
    ctx.fillStyle = 'rgba(10,16,32,.78)'; roundRect(8,zy,Math.min(W-20,150),22,11);ctx.fill();
    ctx.strokeStyle=hexA(sc.color,.55);ctx.lineWidth=1;roundRect(8.5,zy+.5,Math.min(W-20,150)-1,21,11);ctx.stroke();
    ctx.fillStyle=sc.color;ctx.fillText(sc.no+'구역 · '+sc.name,16,zy+12);
    if (z.unlocked && zi === 0) drawCleanChip(z, tSec);
  }

  /* ======================================================================
   * M6.9.16 — 손그림 평면도 렌더 (rooms 아틀라스 셀 + 구역 포인트 칩)
   *  - 사무실: 상단 3×3(좌상 사무실·중우 탕비실·좌하 휴게실 + 확장 6칸) + 하단 가로 회의실
   *  - 은행: 왼쪽 세로 창구(대기 줄 + 창구 데스크) + 오른쪽 VIP·예금·대출/카드 상담 3칸
   *  - 기존 시설 좌표는 유지하고 평면 셀은 배경 레이어로 얹는다(충돌 없음).
   * ====================================================================== */
  function roomsCell(name, wx, wz, tilesW, tilesH, tileW) {
    var rc = ROOMS && ROOMS.sprites && ROOMS.sprites[name]; if (!rc) return false;
    var k = (tileW * tilesW) / (ROOMS.designW || 144);
    var p = project(wx, wz, 0);
    /* 아이소 대각선 폭: tilesW 타일 = (tilesW) * tileW 스크린 폭 */
    try {
      ctx.save();
      ctx.globalAlpha = 0.97;
      ctx.drawImage(roomsImg, rc[0] * ROOMS.cw, rc[1] * ROOMS.ch, ROOMS.cw, ROOMS.ch,
        p.x - (96 * k), p.y - ((ROOMS.ay || 256) * k) * (ROOMS.ch / 320) * (320 / ROOMS.ch) - (320 * k - (ROOMS.ay || 256) * k) * 0 , ROOMS.cw * k, ROOMS.ch * k);
      ctx.restore(); roomsDrawn++;
      return true;
    } catch (e) { return false; }
  }
  function drawOfficePlan(zi, z, tSec, tileW, tileH) {
    var L = officeLayout();
    var pt = zi === SOFT_ZONE ? '#7fb3d5' : '#7fc8a9';   /* 구역 포인트: 소프트 스카이 / 게임 민트 */
    var cell = zi === SOFT_ZONE ? 'rm_office_soft' : 'rm_office_soft';  /* 사무실 셀 공용, 포인트 칩으로 구분 */
    /* 3×3 셀 — 사무실(좌상), 탕비실(중우), 휴게실(좌하) */
    roomsCell('rm_office_soft', L.office.bx, L.office.by + 2, 2.6, 2.6, tileW);
    roomsCell('rm_pantry', L.pantry.bx, L.pantry.by + 2, 2.6, 2.6, tileW);
    roomsCell('rm_lounge', L.lounge.bx, L.lounge.by + 2, 2.6, 2.6, tileW);
    /* 회의실 (하단 가로 긴 방) — 유리 파티션 톤 */
    roomsCell('rm_meeting', L.meeting.bx, L.meeting.by + 2.6, 6.2, 2.6, tileW);
    /* 회의 중 말풍선(상태칩 — 색 전환 없음, 뮤즈 #687 규칙) */
    if (z.meeting && z.meeting.active && z.meeting.kind === 'meeting' && z.meeting.phase === 'sit') {
      var a = meetingAnchor(zi);
      var p = project(a.x + 1.0, a.y + 0.9, 0.9);
      ctx.font = '800 10px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var w = ctx.measureText('💬 ' + z.meeting.text).width + 14;
      ctx.fillStyle = 'rgba(10,16,32,.9)'; roundRect(p.x - w / 2, p.y - 24, w, 18, 9); ctx.fill();
      ctx.strokeStyle = pt; ctx.lineWidth = 1; roundRect(p.x - w / 2 + .5, p.y - 23.5, w - 1, 17, 9); ctx.stroke();
      ctx.fillStyle = '#eaf2ff'; ctx.fillText('💬 ' + z.meeting.text, p.x, p.y - 15);
    } else if (z.meeting && z.meeting.active && z.meeting.phase === 'sit') {
      var a2 = meetingAnchor(zi);
      var p2 = project(z.meeting.kind === 'pantry' ? 4.9 : 1.6, z.meeting.kind === 'pantry' ? 2.9 : 4.9, 0.9);
      ctx.font = '800 10px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var w2 = ctx.measureText('☕ ' + z.meeting.text).width + 14;
      ctx.fillStyle = 'rgba(10,16,32,.9)'; roundRect(p2.x - w2 / 2, p2.y - 24, w2, 18, 9); ctx.fill();
      ctx.strokeStyle = pt; ctx.lineWidth = 1; roundRect(p2.x - w2 / 2 + .5, p2.y - 23.5, w2 - 1, 17, 9); ctx.stroke();
      ctx.fillStyle = '#eaf2ff'; ctx.fillText('☕ ' + z.meeting.text, p2.x, p2.y - 15);
    }
    /* 공간 라벨 (작게 · 대비 4.5:1) */
    var labels = [[L.office.bx + 1, L.office.by + 1, '사무실'], [L.pantry.bx + 1, L.pantry.by + 1, '탕비실'], [L.lounge.bx + 1, L.lounge.by + 1, '휴게실'], [L.meeting.bx + 3, L.meeting.by + 1.3, '회의실']];
    for (var li = 0; li < labels.length; li++) {
      var lb = labels[li], lp = project(lb[0], lb[1], 1.5);
      ctx.font = '900 8.5px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.lineWidth = 2.5; ctx.strokeStyle = 'rgba(10,14,20,.75)'; ctx.strokeText(lb[2], lp.x, lp.y);
      ctx.fillStyle = '#f2f5f9'; ctx.fillText(lb[2], lp.x, lp.y);
    }
    diag.corridorRender = diag.corridorRender || {}; diag.corridorRender.officePlan = 1;
  }
  function drawBankPlan(zi, z, tSec, tileW, tileH) {
    var L = bankLayout();
    /* 왼쪽 세로 창구 (2×8) */
    roomsCell('rm_bank_counter', L.counter.bx, L.counter.h, 2.6, 8, tileW);
    /* 오른쪽 상담 3칸 (VIP·예금상담·대출/카드) */
    roomsCell('rm_bank_vip', 4, 2, 2.6, 2.6, tileW);
    roomsCell('rm_bank_deposit', 4, 6, 2.6, 2.6, tileW);
    roomsCell('rm_bank_loan', 4, 8, 2.6, 2.6, tileW);
    var labels = [[L.counter.bx + 1, L.counter.h / 2, '은행 창구'], [5, 1, 'VIP'], [5, 5, '예금상담'], [5, 7, '대출·카드 상담']];
    for (var li = 0; li < labels.length; li++) {
      var lb = labels[li], lp = project(lb[0], lb[1], 1.5);
      ctx.font = '900 8.5px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.lineWidth = 2.5; ctx.strokeStyle = 'rgba(10,14,20,.75)'; ctx.strokeText(lb[2], lp.x, lp.y);
      ctx.fillStyle = '#f2f5f9'; ctx.fillText(lb[2], lp.x, lp.y);
    }
    /* "가진 돈만큼 대출" — 대출 가능/초과 배지(숫자 옆, 배경 침범 금지) */
    var b = industryOf(state).bank;
    var avail = Math.max(0, b.deposit - b.loans - b.reserve);
    var ok = b.loans <= b.deposit + 0.001;
    var txt = ok ? ('✅ 가진 돈만큼 대출 가능 ' + fmt(avail) + '원') : ('⚠️ 한도 초과');
    var bp = project(1.2, 8.4, 1.7);
    ctx.font = '800 9px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var w = ctx.measureText(txt).width + 12;
    ctx.fillStyle = 'rgba(10,16,32,.9)'; roundRect(bp.x - w / 2, bp.y - 9, w, 16, 8); ctx.fill();
    ctx.strokeStyle = ok ? '#2E9E6B' : '#D64545'; ctx.lineWidth = 1; roundRect(bp.x - w / 2 + .5, bp.y - 8.5, w - 1, 15, 8); ctx.stroke();
    ctx.fillStyle = ok ? '#b9f2d4' : '#ffc9c9'; ctx.fillText(txt, bp.x, bp.y - .5);
    diag.corridorRender = diag.corridorRender || {}; diag.corridorRender.bankPlan = 1;
  }
  function drawRoom(zi, z, r, sc, tSec, tileW, tileH) {
    var def = roomDef(zi, r); if (!def) return;
    var bx = r.bx, by = r.by;
    var dd = roomDoor(r);
    /* 바닥 2×2 */
    for (var dy = 0; dy < 2; dy++) for (var dx = 0; dx < 2; dx++) {
      diamond(bx + dx, by + dy, bx + dx + 1, by + dy + 1, 0);
      ctx.fillStyle = zi===0?'rgba(193,201,197,.24)':zi===1?'rgba(255,255,255,.30)':zi===2?'rgba(126,151,160,.19)':zi===3?'rgba(255,252,244,.30)':'rgba(238,236,226,.26)'; ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.14)'; ctx.lineWidth = 1; ctx.stroke();
    }
    /* 뒤쪽 벽 (북쪽·서쪽) — 호텔 컷어웨이 방처럼 앞벽은 낮은 턱만 */
    var wallTop = 0.78, wallLow = 0.12;
    function wallQuad(ax, ay, bx2, by2, h, fill, stroke) {
      var p1 = project(ax, ay, 0), p2 = project(bx2, by2, 0), p3 = project(bx2, by2, h), p4 = project(ax, ay, h);
      ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y); ctx.lineTo(p4.x, p4.y); ctx.closePath();
      ctx.fillStyle = fill; ctx.fill();
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1; ctx.stroke(); }
    }
    /* M6.8.6 소프트회사는 벽도 테크 오피스 톤(네이비 슬레이트 + 시안 엣지) */
    var isSoft = (zi === SOFT_ZONE);
    /* M6.9.16 벽: 웜화이트 #F4F1EA / 연회색 #E8EAED (뮤즈 #687) — 포인트는 문틀·간판만 */
    var wN1 = zi===1?'#f4f1ea':zi===2?'#e8eaed':zi===3?'#f4f1ea':zi===4?'#e8eaed':'#e6dfd0',
        wN2 = zi===1?'#e8e4d9':zi===2?'#dfe2e6':zi===3?'#eae7dd':zi===4?'#dfe2e6':'#d9d2c2';
    var wW1 = zi===1?'#ece8dd':zi===2?'#dfe2e6':zi===3?'#ece8dd':zi===4?'#d5d8dc':'#cfc8b8',
        wW2 = zi===1?'#e2ded2':zi===2?'#d3d6da':zi===3?'#e2ded2':zi===4?'#c8ccd0':'#c2bbab';
    var wStroke = 'rgba(40,44,60,.45)';
    /* 북쪽 벽: (bx,by)-(bx+1,by), (bx+1,by)-(bx+2,by) */
    wallQuad(bx, by, bx + 1, by, wallTop, wN1, wStroke);
    wallQuad(bx + 1, by, bx + 2, by, wallTop, wN2, wStroke);
    /* 서쪽 벽: (bx,by)-(bx,by+1), (bx,by+1)-(bx,by+2) */
    wallQuad(bx, by, bx, by + 1, wallTop, wW1, wStroke);
    wallQuad(bx, by + 1, bx, by + 2, wallTop, wW2, wStroke);
    /* 벽 상단 하이라이트 */
    ctx.strokeStyle = zi===4 ? 'rgba(201,168,106,.55)' : 'rgba(255,255,255,.6)'; ctx.lineWidth = 1.2;
    var t1 = project(bx, by, wallTop), t2 = project(bx + 2, by, wallTop), t3 = project(bx, by + 2, wallTop);
    ctx.beginPath(); ctx.moveTo(t3.x, t3.y); ctx.lineTo(t1.x, t1.y); ctx.lineTo(t2.x, t2.y); ctx.stroke();

    /* M6.8.1 공정실 문 ↔ 복도 컨베이어 롤러 라인 (티어 색 롤러가 밖으로 흐른다) — M6.9.0 소프트회사는 프로젝트 루프라 컨베이어·박스 없음 */
    var tiR = tierIndex(zi, r), tierR = tierOf(zi, r);
    var bsR = z.unlocked ? zoneBeltSpeed(z) : 1;
    if(zi===0){drawConveyorLink(bx+1,by+1,dd.cx+.5,dd.cy+.5,tSec,bsR*(.8+tiR*.25),tierR.color);diag.corridorRender.roomBelts++;}
    /* 생산 중 박스가 문 쪽으로 흘러나오는 연출 */
    var at = null;
    if (!isSoft && r.active) { for (var ati = 0; ati < z.tokens.length; ati++) if (z.tokens[ati].id === r.active) { at = z.tokens[ati]; break; } }
    if (zi===0 && at && at.prog > 0.08) {
      var pr = Math.min(1, at.prog), ee = pr * pr * (3 - 2 * pr);
      var qx = (bx + 1) + (dd.cx + 0.5 - (bx + 1)) * (0.15 + 0.8 * ee);
      var qz = (by + 1) + (dd.cy + 0.5 - (by + 1)) * (0.15 + 0.8 * ee);
      var bp = project(qx, qz, 0.12); var scb = cam.ppu / 46;
      if(zi<3)drawTierBox(bp.x, bp.y, (5.0 + tiR * 0.8) * scb, tiR, tierR, tiR >= 2 ? 0.6 : 0.25, tSec);else {ctx.fillStyle=zi===3?'#a5b1e3':'#e9eddd';ctx.fillRect(bp.x-3*scb,bp.y-5*scb,7*scb,5*scb);}
    }

    /* 설비 3D 스프라이트 — 방 중심에 앵커 */
    var center = project(bx + 1, by + 1, 0);
    var key = animSprKey(def, r, tSec);
    var sw = tileW * 1.7;
    /* M6.8.4 — 순회 정비 중인 작업자·엔지니어가 문 앞에 있으면 로봇팔이 살짝 끄덕 반응 */
    var nod = 0;
    for (var ni = 0; ni < z.staff.length; ni++) { var ns = z.staff[ni]; if (ns.state === 'patrol' && ns.patrolRoom === r.uid) { nod = 1; break; } }
    var nodDy = nod ? -Math.abs(Math.sin(tSec * 6.2)) * 2.6 * (cam.ppu / 46) : 0;
    var sprY = center.y + tileH * 0.25 + nodDy;
    /* M6.8.8 소프트회사 — 3석 책상 아틀라스(베이스 + 자리별 빈자리 OFF / 착석 타이핑·모니터 ON) 우선. 로드 실패 시에만 기존 아틀라스 폴백. */
    var useSoft8 = isSoft && soft8Ready && soft8Img && SOFT8 && SOFT8.rooms && SOFT8.rooms[soft8TypeOf(def)];
    if (useSoft8) {
      drawSoft8Room(zi, z, r, def, center.x, sprY, sw, tSec, tileW, tileH);
    } else {
      if (!drawSpr(key, center.x, sprY, sw)) {
        /* 폴백: 2D 이모지 카드 (m67 drawBld2D67 폴백 계승) */
        ctx.fillStyle = 'rgba(0,0,0,.45)'; roundRect(center.x - 30, center.y - 46, 60, 46, 10); ctx.fill();
        ctx.font = '900 26px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#ffd35c'; ctx.fillText('⚙️', center.x, center.y - 23);
      }
      /* M6.8.6 소프트회사 — 화면(코드·터미널·빌드·그래프) + 타이핑 톡톡 + 생각 말풍선 오버레이 */
      if (isSoft) drawSoftRoom(zi, z, r, def, center.x, sprY, sw, tSec, tileW, tileH);
    }
    if(zi>=2&&z.unlocked)drawIndustryRoomWork(zi,z,r,center,tSec,tileW,tileH);
    /* 앞쪽 낮은 턱 (남쪽·동쪽) — 문 자리는 골드 도어로 */
    var lowFill = isSoft ? 'rgba(226,229,232,.95)' : 'rgba(180,172,156,.92)';
    var isDoorS = (r.doorSide === 'S'), isDoorE = (r.doorSide === 'E');
    /* 남쪽: (bx,by+2)-(bx+1,by+2), (bx+1,by+2)-(bx+2,by+2) */
    for (var sx = 0; sx < 2; sx++) {
      var dx0 = bx + sx, dx1 = bx + sx + 1, dyy = by + 2;
      var doorHere = isDoorS && Math.floor(dd.dx) === dx0;
      if(doorHere){wallQuad(dx0,dyy,dx0+.10,dyy,.32,lowFill,'rgba(20,24,40,.6)');wallQuad(dx1-.10,dyy,dx1,dyy,.32,lowFill,'rgba(20,24,40,.6)');laneLine(dx0+.10,dyy,dx1-.10,dyy,'#ddbc59',1.7);}else wallQuad(dx0,dyy,dx1,dyy,wallLow,lowFill,'rgba(20,24,40,.6)');
    }
    /* 동쪽: (bx+2,by)-(bx+2,by+1), (bx+2,by+1)-(bx+2,by+2) */
    for (var sy = 0; sy < 2; sy++) {
      var dy0 = by + sy, dy1 = by + sy + 1, dxx = bx + 2;
      var doorHere2 = isDoorE && Math.floor(dd.dy) === dy0;
      if(doorHere2){wallQuad(dxx,dy0,dxx,dy0+.10,.32,lowFill,'rgba(20,24,40,.6)');wallQuad(dxx,dy1-.10,dxx,dy1,.32,lowFill,'rgba(20,24,40,.6)');laneLine(dxx,dy0+.10,dxx,dy1-.10,'#ddbc59',1.7);}else wallQuad(dxx,dy0,dxx,dy1,wallLow,lowFill,'rgba(20,24,40,.6)');
    }
    /* 문 표시 (문틀 포인트) */
    var dpx = project(dd.dx + 0.5, dd.dy + 0.5, 0.05);
    ctx.fillStyle = 'rgba(255,211,92,.9)'; ctx.beginPath(); ctx.arc(dpx.x, dpx.y, Math.max(2, tileW * 0.045), 0, 6.283); ctx.fill();
    if (nod) {
      ctx.font = '900 11px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.globalAlpha = 0.6 + 0.4 * Math.sin(tSec * 6.2);
      ctx.fillStyle = '#8ff0a8'; ctx.fillText('🤖✓', dpx.x, dpx.y - 16 * (cam.ppu / 46));
      ctx.globalAlpha = 1;
    }

    /* M6.8.1 스파크 이펙트 — 로봇·엔지니어·무인라인이 붙을수록 빠르고 화려하게 (M6.8.8: 소프트실은 착석자가 있을 때만) */
    var spark = roomSparkLevel(zi, z, r);
    if (at && spark > 0.2 && (!isSoft || softSeatedCount(r) > 0)) {
      var nsp = Math.min(9, Math.round(spark * 4.5));
      var spdF = (0.9 + spark * 1.3) * (1 + tiR * 0.22);
      for (var sk = 0; sk < nsp; sk++) {
        var ph = ((tSec * spdF * 1.3 + sk * 0.317) % 1);
        var ang = sk * 2.399 + (r.bx + r.by);
        var rr0 = 0.18 + 0.34 * ph;
        var spp = project(bx + 1 + Math.cos(ang) * rr0, by + 1 + Math.sin(ang) * rr0, 0.35 + ph * 0.45);
        ctx.globalAlpha = (1 - ph) * 0.95;
        ctx.fillStyle = sk % 2 ? '#fff3a8' : tierR.color;
        ctx.beginPath(); ctx.arc(spp.x, spp.y, Math.max(1.1, (1.8 + spark) * (cam.ppu / 46) * (1 - ph * 0.5)), 0, 6.283); ctx.fill();
      }
      ctx.globalAlpha = 1;
    }
    /* 티어 교체·업그레이드 2초 연출: 링 + NEW/레벨업 배너 */
    if (r._fxAt) {
      var ageFx = nowMs() - r._fxAt;
      if (ageFx < TIER_FX_MS) {
        var uFx = ageFx / TIER_FX_MS;
        var cp = project(bx + 1, by + 1, 0.1);
        var fxc = r._fxColor || tierR.color;
        ctx.globalAlpha = 1 - uFx;
        ctx.strokeStyle = fxc; ctx.lineWidth = 3 * (1 - uFx) + 1;
        ctx.beginPath(); ctx.ellipse(cp.x, cp.y, (0.5 + 1.7 * uFx) * 2 * SQ * cam.ppu, (0.5 + 1.7 * uFx) * SQ * SEL * cam.ppu, 0, 0, 6.283); ctx.stroke();
        ctx.globalAlpha = 1;
      } else { r._fxAt = 0; }
    }
  }

  /* ======================================================================
   * 8b) M6.8.6 소프트회사 — 살아 움직이는 프로그래밍 연출 + 개발자 타이핑
   *   - SOFT 아틀라스(3D 오피스 3종 × 4프레임) 위에 Canvas 2D 로 화면 내용(코드 에디터·UI 와이어프레임·
   *     빌드 진행 바·터미널 로그·네트워크 토폴로지·AI 학습 그래프·뉴럴넷·데이터 매트릭스·아키텍처 보드)을
   *     meta.anchors 로 투영된 화면 사각형에 정확히 얹는다(실시간 WebGL 0).
   *   - 개발자/엔지니어/연구원은 4프레임 양손 타이핑(좌우 번갈아 들썩) + 가끔 손을 멈추고 생각(모니터 응시)
   *     → 키보드 '톡톡' 링·틱·글자 이펙트, 화면 미세 플래시.
   *   - 생각 말풍선(</> · 🐛→✅ · 🚀 · CPU …)은 구역 내 앞 4개 공정실만, 9.2초 주기 중 1.7초씩 슬롯을 어긋나게
   *     띄워 한 순간 최대 1개(구역 전체 과밀 0).
   *   - 저장 스키마(city.v1.*) 불변 · 새 localStorage 키 0.
   * ====================================================================== */
  var SOFT_ZONE = 1;
  var SOFT_ANIM = {
    soft_pc:    { seq: [0, 1, 0, 2, 1, 0, 2, 3], spd: 7.8 },
    soft_rack:  { seq: [0, 1, 0, 2, 1, 3, 2, 1], spd: 6.4 },
    soft_tower: { seq: [0, 1, 2, 1, 0, 3, 2, 1], spd: 7.0 }
  };
  var SOFT_SCENES = {
    soft_pc:    ['code', 'ui', 'build'],
    soft_rack:  ['term', 'build', 'net'],
    soft_tower: ['train', 'neural', 'matrix']
  };
  var SOFT_SUB_SCENES = {
    soft_pc:    ['term', 'build', 'net'],
    soft_rack:  ['code', 'matrix', 'term'],
    soft_tower: ['code', 'build', 'matrix']
  };
  var SOFT_SCENE_NAME = {
    code: '코드 에디터', ui: '앱 UI 와이어프레임', build: '빌드·테스트 진행 바', term: '터미널 로그',
    net: '네트워크 토폴로지', train: 'AI 학습 그래프', neural: '뉴럴네트워크', matrix: '데이터 매트릭스', arch: '아키텍처 다이어그램'
  };
  var SOFT_BUBBLES = {
    soft_pc:    ['</>', '🐛→✅', '🚀'],
    soft_rack:  ['CPU', '✅ OK', '⚡'],
    soft_tower: ['🧠', '📈', '💡']
  };
  var SOFT_BUBBLE_PERIOD = 9.2, SOFT_BUBBLE_DUR = 1.7, SOFT_BUBBLE_SLOT = 2.2;
  var softDrawn = 0, softFxScreens = 0, softFxType = 0, softFxBubble = 0, softFxBoost = 0, soft8Drawn = 0;
  /* ===================== M6.8.8 소프트회사 3석 책상 · 채용 착석 시스템 ===================== */
  var SOFT_SEATS = 3;
  var SEAT_MUL = [0.7, 1.0, 1.7, 2.3];      /* 착석 0·1·2·3명 처리량 배율 — 3명 = 230%(팀워크 +10% 포함) */
  var SEAT_TEAM_BONUS = 0.10;                /* 만석 팀워크 보너스(230% 안에 포함) */
  var SEAT_GAIN_TXT = ['지금 70% → 100%', '지금 100% → 170%', '지금 170% → 230%'];   /* M6.8.9 자리 채용 시 실제 전/후 처리 속도 */
  var SEAT_WALK_T = 1.4;                     /* 문 앞 → 착석까지 걸어오는 시간(초) — 2초 이내 */
  var SEAT_POWER_FLASH = 0.35;               /* 착석 순간 모니터 전원 ON 플래시(초) */
  var SEAT_HIRE_KIND = 'worker';             /* 기존 고용 5종 중 소프트 자리에 앉는 직원(작업자 = 개발자) */
  var SEAT_HIRE_COST = 8000;
  var SOFT8_ROOM = { soft_pc: 'app', soft_rack: 'srv', soft_tower: 'ai' };
  var seatFxAt = {};                         /* roomUid → 마지막 착석 완료 시각(연출용) */

  /* ======================================================================
   * 8d) M6.9.0 소프트회사(2구역) — 프로젝트 출시 루프 · 역할 · 직원 드래프트
   *   구역 생산 타입: 로봇공장(1)=box/truck 그대로 · 소프트회사(2)=project/release
   *   루프: 📝 기획 중 → 💻 개발 중(완성도%) → 🐛 버그 잡는 중 → ⭐ 출시 리뷰! → 📈 판매 중(연속 입금·미니 그래프)
   * ====================================================================== */
  var SOFT_STAT_KEYS = ['code', 'design', 'sound', 'idea'];
  var SOFT_STAT_ICON = { code: '💻', design: '🎨', sound: '🎵', idea: '💡' };
  var SOFT_STAT_NAME = { code: '코드', design: '디자인', sound: '사운드', idea: '아이디어' };
  var SOFT_STAT_FULL = 40;
  var SOFT_DEV_K = 16;               /* 공정실 처리율 합 × K = 완성도 %/초 (3석 처리량 배율 SEAT_MUL 그대로 반영) */
  var SOFT_PLAN_T = 2.0;
  var SOFT_REVIEW_T = 2.4;
  var SOFT_SALES_BASE_T = 18.0;      /* 판매 기간(초) — QA/마케팅 있으면 ×1.2 */
  var SOFT_SALES_TICK = 0.7;         /* 판매 입금 틱(초) — QA 있으면 조금 빨라짐 */
  var SOFT_BUG_TAP_BONUS = 300;      /* 플레이어가 직접 버그 탭 → 즉시 제거 + 소액 보너스(등급 배수) */
  function softServerCap(z){return whCapOf(z)+z.rooms.reduce(function(a,r){return a+(r.defId==='server'?10+4*((r.lv||1)-1):0);},0);}
  var SOFT_SERVER_CAP_UNIT = 60;     /* 서버 용량 1칸당 판매 틱당 수익 상한(원) */
  var SOFT_PROJ_BASE_TICK = 320;     /* 프로젝트 판매 틱 기본 수요 */
  var SOFT_REROLL_COST = 1000;       /* 드래프트 새로고침 소액(첫 1회 무료) */
  var SOFT_MARBLE_MAX = 12;          /* 화면 동시 개발 구슬 최대 12개(초과 시 병합) */
  var SOFT_MARBLE_T = 1.1;
  var SOFT_ROLES = {
    prog:   { id: 'prog',   name: '프로그래머', icon: '💻', color: '#22e4ff', primary: 'code',   stats: { code: 18, design: 3, sound: 1, idea: 5 }, desc: '코드 스탯 주력 · 완성도 가속' },
    design: { id: 'design', name: '디자이너',   icon: '🎨', color: '#ff6bd6', primary: 'design', stats: { code: 3, design: 18, sound: 3, idea: 5 }, desc: '디자인 스탯 주력 · 리뷰 그래픽 ↑' },
    sound:  { id: 'sound',  name: '사운드',     icon: '🎵', color: '#ffd35c', primary: 'sound',  stats: { code: 1, design: 5, sound: 18, idea: 3 }, desc: '사운드 스탯 주력 · 리뷰 사운드 ↑' },
    plan:   { id: 'plan',   name: '기획자',     icon: '💡', color: '#b388ff', primary: 'idea',   stats: { code: 2, design: 5, sound: 2, idea: 18 }, desc: '아이디어 스탯 주력 · 기획·히트작 ↑' },
    qa:     { id: 'qa',     name: 'QA/마케팅',  icon: '🛡️', color: '#7df0a8', primary: null,     stats: { code: 4, design: 4, sound: 4, idea: 4 }, desc: '버그 제거 ×2 · 판매 속도/기간 ↑' }
  };
  var SOFT_ROLE_ORDER = ['prog', 'design', 'sound', 'plan', 'qa'];
  var SOFT_GRADES = {
    normal:  { id: 'normal',  name: '일반',   mul: 1.0,  cost: 8000 },
    skilled: { id: 'skilled', name: '숙련',   mul: 1.35, cost: 14000 },
    ace:     { id: 'ace',     name: '에이스', mul: 1.8,  cost: 24000 }
  };
  var SOFT_GRADE_KEYS = ['normal', 'skilled', 'ace'];
  var SOFT_DRAFT_NAMES = [
    ['🐿️', '코딩 다람쥐'], ['🦊', '픽셀 여우'], ['🐱', '디버그 고양이'], ['🐰', '알고 토끼'], ['🐻', '루프 곰'],
    ['🐧', '프레임 펭귄'], ['🦦', '데이터 수달'], ['🐼', '빌드 판다'], ['🐹', '로그 햄스터'], ['🦉', '에디터 부엉이'],
    ['🦌', '렌더 사슴'], ['🦝', '서버 너구리'], ['🐸', '타입 개구리'], ['🐨', '스택 코알라'], ['🦁', '출시 사자']
  ];
  var SOFT_MARBLE_ROLE_SEEN = {};
  var softMarbleSpawned = 0, softMarbleMaxSeen = 0, softReviewPopSeen = 0, softHitSeen = 0, softBugTapped = 0, softSalesTicksSeen = 0;

  function zoneProdType(zi) { return (zi === SOFT_ZONE) ? 'project' : 'truck'; }
  function softHudNow() { try { renderHUD(); renderDock(); } catch (e) {} }
  function softRoleOf(s) { return (s && s.role && SOFT_ROLES[s.role]) ? SOFT_ROLES[s.role] : null; }
  function softBaseStats(roleId, gradeId) {
    var r = SOFT_ROLES[roleId] || SOFT_ROLES.prog, g = SOFT_GRADES[gradeId] || SOFT_GRADES.normal, o = {};
    for (var i = 0; i < SOFT_STAT_KEYS.length; i++) { var k = SOFT_STAT_KEYS[i]; o[k] = Math.round((r.stats[k] || 0) * g.mul); }
    return o;
  }
  function defaultRoleForKind(kind) { return kind === 'engineer' ? 'plan' : 'prog'; }
  function ensureStaffRole(s) {
    if (!s || !isSeatStaffKind(s.kind)) return;
    if (!s.role || !SOFT_ROLES[s.role]) s.role = defaultRoleForKind(s.kind);
    if (!s.grade || !SOFT_GRADES[s.grade]) s.grade = 'normal';
    if (!s.stats || typeof s.stats !== 'object') s.stats = softBaseStats(s.role, 'normal');
    else { for (var i = 0; i < SOFT_STAT_KEYS.length; i++) { var k = SOFT_STAT_KEYS[i]; s.stats[k] = Math.max(0, Number(s.stats[k]) || 0); } }
  }
  function softRoleCounts(z) {
    var c = { prog: 0, design: 0, sound: 0, plan: 0, qa: 0 };
    if (z && z.staff) for (var i = 0; i < z.staff.length; i++) {
      var s = z.staff[i]; if (!isSeatStaffKind(s.kind)) continue;
      ensureStaffRole(s); if (c[s.role] !== undefined) c[s.role]++;
    }
    return c;
  }
  function softSeatedStaff(z) {
    var out = [];
    if (!z || !z.rooms) return out;
    for (var k = 0; k < z.rooms.length; k++) {
      var r = z.rooms[k]; if (!isSoftDef(roomDef(SOFT_ZONE, r))) continue;
      var st = ensureSeats(r);
      for (var i = 0; i < st.length; i++) {
        if (st[i].st !== 'seated' || !st[i].uid) continue;
        var s = softStaffByUid(z, st[i].uid); if (!s) continue; ensureStaffRole(s);
        out.push({ room: r, seat: i, staff: s, seatObj: st[i] });
      }
    }
    return out;
  }
  function softQaCount(z) { var n = 0, arr = softSeatedStaff(z); for (var i = 0; i < arr.length; i++) if (arr[i].staff.role === 'qa') n++; return n; }
  function softAvgLv(z) {
    var n = 0, s = 0; if (!z || !z.rooms) return 1;
    for (var i = 0; i < z.rooms.length; i++) { if (!isSoftDef(roomDef(SOFT_ZONE, z.rooms[i]))) continue; n++; s += (Number(z.rooms[i].lv) || 1); }
    return n ? s / n : 1;
  }

  /* ---------- 프로젝트 상태 ---------- */
  function newSoftSales() { return { t: 0, dur: 0, tickT: 0, paidTicks: 0, maxTicks: 0, earned: 0, hist: [], lastTick: 0, demand: 0, cap: 0, interval: SOFT_SALES_TICK }; }
  function newSoftProjectCur(id, tier) {
    var T = tiersOf(SOFT_ZONE); tier = clamp(Math.round(Number(tier) || 0), 0, T.length - 1);
    return { id: id || 1, tier: tier, phase: 'plan', t: 0, dev: 0,
      stats: { code: 0, design: 0, sound: 0, idea: 0 },
      bugs: [], bugTotal: 0, bugT: 0, bugAcc: 0, bugTaps: 0, autoFixed: 0,
      scores: null, avg: 0, stars: 0, hit: false, balance: 0,
      sales: newSoftSales(), convertedLegacy: false };
  }
  function ensureProj(zi, z) {
    if (!z) return null;
    if (!z.proj || typeof z.proj !== 'object') {
      z.proj = { done: 0, hits: 0, best: 0, total: 0, seq: 1, tier: 0, cur: newSoftProjectCur(1, 0) };
    }
    var p = z.proj;
    p.done = Math.max(0, Math.floor(Number(p.done) || 0));
    p.hits = Math.max(0, Math.floor(Number(p.hits) || 0));
    p.best = Math.max(0, Number(p.best) || 0);
    p.total = Math.max(0, Number(p.total) || 0);
    p.seq = Math.max(1, Math.floor(Number(p.seq) || 1));
    p.tier = clamp(Math.round(Number(p.tier) || 0), 0, tiersOf(SOFT_ZONE).length - 1);
    if (!p.cur || typeof p.cur !== 'object') p.cur = newSoftProjectCur(p.seq, p.tier);
    var c = p.cur;
    c.id = Math.max(1, Math.floor(Number(c.id) || 1));
    c.tier = clamp(Math.round(Number(c.tier) || 0), 0, tiersOf(SOFT_ZONE).length - 1);
    if (['plan', 'dev', 'bug', 'review', 'sales'].indexOf(c.phase) < 0) c.phase = 'plan';
    c.t = Math.max(0, Number(c.t) || 0); c.dev = clamp(Number(c.dev) || 0, 0, 100);
    if (!c.stats || typeof c.stats !== 'object') c.stats = { code: 0, design: 0, sound: 0, idea: 0 };
    for (var i = 0; i < SOFT_STAT_KEYS.length; i++) { var k = SOFT_STAT_KEYS[i]; c.stats[k] = clamp(Number(c.stats[k]) || 0, 0, 100); }
    if (!Array.isArray(c.bugs)) c.bugs = [];
    c.bugTotal = Math.max(0, Math.floor(Number(c.bugTotal) || 0));
    c.bugT = Math.max(0, Number(c.bugT) || 0); c.bugAcc = Math.max(0, Number(c.bugAcc) || 0);
    c.bugTaps = Math.max(0, Math.floor(Number(c.bugTaps) || 0)); c.autoFixed = Math.max(0, Math.floor(Number(c.autoFixed) || 0));
    c.avg = Math.max(0, Number(c.avg) || 0); c.stars = Math.max(0, Number(c.stars) || 0);
    c.balance = clamp(Number(c.balance) || 0, 0, 1); c.hit = !!c.hit;
    if (!c.sales || typeof c.sales !== 'object') c.sales = newSoftSales();
    var sl = c.sales;
    sl.t = Math.max(0, Number(sl.t) || 0); sl.dur = Math.max(0, Number(sl.dur) || 0); sl.tickT = Math.max(0, Number(sl.tickT) || 0);
    sl.paidTicks = Math.max(0, Math.floor(Number(sl.paidTicks) || 0)); sl.maxTicks = Math.max(0, Math.floor(Number(sl.maxTicks) || 0));
    sl.earned = Math.max(0, Number(sl.earned) || 0); sl.lastTick = Math.max(0, Number(sl.lastTick) || 0);
    sl.demand = Math.max(0, Number(sl.demand) || 0); sl.cap = Math.max(0, Number(sl.cap) || 0);
    sl.interval = Math.max(0.2, Number(sl.interval) || SOFT_SALES_TICK);
    if (!Array.isArray(sl.hist)) sl.hist = [];
    sl.hist = sl.hist.slice(-24).map(function (v) { return Math.max(0, Math.round(Number(v) || 0)); });
    return p;
  }
  function serializeProj(z) {
    if (!z || !z.proj) return undefined;
    var p = z.proj, c = p.cur || {};
    var sl = c.sales || {};
    return { done: p.done || 0, hits: p.hits || 0, best: p.best || 0, total: p.total || 0, seq: p.seq || 1, tier: p.tier || 0,
      cur: { id: c.id || 1, tier: c.tier || 0, phase: c.phase || 'plan', t: c.t || 0, dev: c.dev || 0,
        stats: { code: (c.stats && c.stats.code) || 0, design: (c.stats && c.stats.design) || 0, sound: (c.stats && c.stats.sound) || 0, idea: (c.stats && c.stats.idea) || 0 },
        bugs: (c.bugs || []).map(function (b) { return { id: b.id || 0, slot: b.slot || 0 }; }),
        bugTotal: c.bugTotal || 0, bugT: c.bugT || 0, bugAcc: c.bugAcc || 0, bugTaps: c.bugTaps || 0, autoFixed: c.autoFixed || 0,
        scores: c.scores || null, avg: c.avg || 0, stars: c.stars || 0, hit: !!c.hit, balance: c.balance || 0,
        convertedLegacy: !!c.convertedLegacy,
        sales: { t: sl.t || 0, dur: sl.dur || 0, tickT: sl.tickT || 0, paidTicks: sl.paidTicks || 0, maxTicks: sl.maxTicks || 0,
          earned: sl.earned || 0, hist: (sl.hist || []).slice(-24), lastTick: sl.lastTick || 0, demand: sl.demand || 0, cap: sl.cap || 0, interval: sl.interval || SOFT_SALES_TICK } } };
  }
  /* 구 세이브(소프트 박스·트럭 진행) → 프로젝트 완성도(%) 1회 안전 변환 + 역할 자동 부여(유실 0). 이중 입금 0(창고 적재가치는 현금화하지 않음) */
  function normalizeSoftZone(zi, z, obj) {
    if (!z) return;
    if (!z.wh) z.wh = defaultWh();
    var hadLegacy = false, legacyPct = 0;
    if (!z.proj) {
      var oldWhN = z.wh ? (Number(z.wh.n) || 0) : 0;
      var oldTk = Array.isArray(z.tokens) ? z.tokens.length : 0;
      var tr0 = z.truck || {};
      var oldLd = Math.max(0, Number(tr0.ld) || 0);
      var trAct = (tr0.st === 'arrive' || tr0.st === 'load' || tr0.st === 'ready' || tr0.st === 'depart');
      if (oldWhN > 0 || oldTk > 0 || oldLd > 0 || trAct) {
        legacyPct = clamp(Math.round(oldWhN * 5 + oldTk * 3 + oldLd * 5 + (trAct ? 8 : 0)), 0, 95);
        hadLegacy = true;
      }
      z.proj = { done: 0, hits: 0, best: 0, total: 0, seq: 1, tier: 0, cur: newSoftProjectCur(1, 0) };
      if (hadLegacy && legacyPct > 0) {
        z.proj.cur.phase = 'dev'; z.proj.cur.dev = legacyPct; z.proj.cur.convertedLegacy = true;
        z.proj.seq = 1;
      }
      /* 진행 중 박스·트럭·창고 수치는 프로젝트 완성도로만 흡수 — 현금 재입금 없음(이중 입금 0) */
      z.tokens = []; z.wh.n = 0; z.wh.val = 0; z.truck = defaultTruck();
      if (hadLegacy && obj) obj.__softConverted = true;
      diag.softConverted = { legacyPct: legacyPct, hadLegacy: hadLegacy };
    }
    z.tokens = []; z.crew = [];
    if (!z.truck || typeof z.truck !== 'object') z.truck = defaultTruck();
    z.truck.st = 'idle'; z.truck.t = 0; z.truck.ld = 0; z.truck.val = 0;
    z.dust = null; z.dirtT = 0;
    ensureProj(zi, z);
    if (z.draft) z.draft = serializeDraft(z) || null;
    /* 구 착석 직원(worker/engineer) → 기본 역할·스탯 자동 부여(유실 0) */
    for (var i = 0; i < z.staff.length; i++) ensureStaffRole(z.staff[i]);
    for (var r = 0; r < z.rooms.length; r++) {
      var rm = z.rooms[r]; if (!isSoftDef(roomDef(zi, rm))) continue;
      var st = ensureSeats(rm);
      for (var q = 0; q < st.length; q++) {
        if (st[q].st === 'empty' || !st[q].uid) continue;
        var sf = softStaffByUid(z, st[q].uid);
        if (sf) { ensureStaffRole(sf); st[q].role = sf.role; }
      }
    }
  }

  /* ---------- 직원 드래프트 ---------- */
  function softOpenSeatList(z) {
    var out = []; if (!z || !z.rooms) return out;
    var rooms = routeOf(z);
    for (var k = 0; k < rooms.length; k++) {
      var r = rooms[k]; var def = roomDef(SOFT_ZONE, r); if (!isSoftDef(def)) continue;
      var st = ensureSeats(r);
      for (var i = 0; i < st.length; i++) if (st[i].st === 'empty') out.push({ roomUid: r.uid, idx: i, room: r, def: def });
    }
    return out;
  }
  function softDraftGenCands() {
    /* 역할 3종 서로 다르게(선택 재미) · 등급 일반/숙련/에이스 가중(에이스 ~12%) · 최소 1명은 숙련 이상 */
    var roles = SOFT_ROLE_ORDER.slice();
    for (var i = roles.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = roles[i]; roles[i] = roles[j]; roles[j] = t; }
    var picked = roles.slice(0, 3);
    var grades = [], anyUp = false;
    for (var k = 0; k < 3; k++) {
      var r = Math.random(); var g = r < 0.12 ? 'ace' : (r < 0.42 ? 'skilled' : 'normal');
      if (g !== 'normal') anyUp = true; grades.push(g);
    }
    if (!anyUp) grades[2] = 'skilled';
    var names = SOFT_DRAFT_NAMES.slice();
    var cands = [];
    for (var c = 0; c < 3; c++) {
      var roleId = picked[c], gid = grades[c];
      var ni = Math.floor(Math.random() * names.length); var nm = names.splice(ni, 1)[0];
      var rd = SOFT_ROLES[roleId], gd = SOFT_GRADES[gid];
      cands.push({ name: nm[1], emoji: nm[0], role: roleId, grade: gid, stats: softBaseStats(roleId, gid), cost: gd.cost });
    }
    return cands;
  }
  function newDraftState(z) {
    z.draftGen = (z.draftGen || 0) + 1;
    return { free: true, gen: 0, cands: softDraftGenCands() };
  }
  /* M6.9.1 — 후보 세 명/무료 사용 여부/리롤 회차를 기존 city.v1.state에 저장.
     원가·스탯은 정해진 카탈로그에서 재구성해 잘못된 저장 형태를 받아들이지 않는다. */
  function serializeDraft(z) {
    var d = z && z.draft;
    if (!d || !Array.isArray(d.cands) || d.cands.length !== 3 || typeof d.free !== 'boolean') return undefined;
    var used = {}, names = {}, list = [];
    for (var i = 0; i < d.cands.length; i++) {
      var c = d.cands[i]; if (!c || !SOFT_ROLES[c.role] || !SOFT_GRADES[c.grade] || used[c.role] || names[c.name]) return undefined;
      var nm = SOFT_DRAFT_NAMES.filter(function (n) { return n[1] === c.name && n[0] === c.emoji; })[0];
      if (!nm) return undefined;
      used[c.role] = 1; names[c.name] = 1;
      list.push({ name: nm[1], emoji: nm[0], role: c.role, grade: c.grade, stats: softBaseStats(c.role, c.grade), cost: SOFT_GRADES[c.grade].cost });
    }
    return { free: d.free, gen: Math.max(0, Math.floor(Number(d.gen) || 0)), cands: list };
  }
  function ensureDraft(z) {
    var normalized = serializeDraft(z);
    if (!normalized) z.draft = newDraftState(z);
    else z.draft = normalized;
    return z.draft;
  }
  function softTeamEstimate(z) {
    var cur = z.proj && z.proj.cur ? z.proj.cur : null;
    var est = { code: 0, design: 0, sound: 0, idea: 0 };
    var seated = softSeatedStaff(z), remain = cur ? clamp(1 - cur.dev / 100, 0, 1) : 1;
    if (cur && cur.phase !== 'plan' ) { for (var k = 0; k < 4; k++) { var key = SOFT_STAT_KEYS[k]; est[key] = cur.stats[key] || 0; } }
    else if (cur) { for (var k2 = 0; k2 < 4; k2++) { var key2 = SOFT_STAT_KEYS[k2]; est[key2] = cur.stats[key2] || 0; } }
    for (var i = 0; i < seated.length; i++) {
      var s = seated[i].staff; var stt = s.stats || softBaseStats(s.role, 'normal');
      var rlv = 1 + 0.1 * ((seated[i].room.lv || 1) - 1);
      for (var q = 0; q < 4; q++) { var kk = SOFT_STAT_KEYS[q]; est[kk] += (stt[kk] || 0) * rlv * remain; }
    }
    return est;
  }
  function softDraftTag(z, c) {
    var rd = SOFT_ROLES[c.role]; if (!rd) return '';
    if (c.role === 'qa') return '';
    var est = softTeamEstimate(z);
    var total = est.code + est.design + est.sound + est.idea;
    if (total <= 0.001) return '';
    var mn = Math.min(est.code, est.design, est.sound, est.idea);
    return (rd.primary && est[rd.primary] <= mn + 0.001) ? '✨ 부족 스탯 보완!' : '';
  }
  function softDraftView(z, pref) {
    var d = ensureDraft(z);
    var opens = softOpenSeatList(z);
    var tgt = null;
    if (pref && pref.roomUid && opens.length) {
      for (var i = 0; i < opens.length; i++) if (opens[i].roomUid === pref.roomUid && opens[i].idx === Number(pref.idx)) { tgt = opens[i]; break; }
    }
    if (!tgt && opens.length) tgt = opens[0];
    var before = 0, gain = '', roomName = '';
    if (tgt) { before = softSeatedCount(tgt.room)+softReservedCount(tgt.room); gain = SEAT_GAIN_TXT[clamp(before, 0, SOFT_SEATS - 1)]; roomName = tgt.def.name; }
    var cands = d.cands.map(function (c) {
      var rd = SOFT_ROLES[c.role], gd = SOFT_GRADES[c.grade];
      return { name: c.name, emoji: c.emoji, role: c.role, roleName: rd.name, roleIcon: rd.icon, roleColor: rd.color,
        grade: c.grade, gradeName: gd.name, stats: c.stats, cost: c.cost, primary: rd.primary,
        special: c.role === 'qa' ? '🛡️ 버그 제거 ×2 · 판매 속도/기간 ↑' : rd.desc,
        tag: softDraftTag(z, c), poor: state.cash < c.cost, short: state.cash < c.cost ? Math.ceil(c.cost - state.cash) : 0 };
    });
    return { freeReroll: !!d.free, rerollCost: SOFT_REROLL_COST, gen: d.gen || 0, cands: cands,
      openSeats: opens.length, full: opens.length === 0,
      target: tgt ? { roomUid: tgt.roomUid, idx: tgt.idx, roomName: roomName, before: before, gain: gain, gainShort: gain.replace('지금 ', '') } : null };
  }
  var softDraftPref = null;
  function openDraftModal(pref) {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked || zi !== SOFT_ZONE) return false;
    if (pref) softDraftPref = { roomUid: pref.roomUid, idx: pref.idx };
    var hadDraft = !!serializeDraft(z);
    var v = softDraftView(z, softDraftPref);
    if (!hadDraft && !holdSave && !saveNow()) { toast('저장 공간 오류 — 후보를 유지하려면 다시 시도해 주세요'); }
    var html = '<div class="draft-hero"><b>후보 3명 중 1명을 골라 영입하세요!</b>' +
      '<span>역할·등급·스탯을 비교하세요 · 선택 중 개발 타이머 일시정지 · 현재 잔액 ' + fmt(state.cash) + '원</span></div>';
    if (v.full) {
      html += '<div class="draft-full">🪑 자리 없음 — 사무실을 더 지어 주세요</div>' +
        '<div class="draft-short" style="text-align:center">이유: 자리 없음 — 사무실을 더 지어 주세요 (빈 책상 0개 · 새 공정실을 지으면 자리가 늘어나요)</div>';
    } else {
      html += '<div class="draft-target">🪑 빈 자리: <b>' + esc(v.target.roomName) + ' ' + (v.target.idx + 1) + '번 책상</b>' +
        ' · 예약 인원 포함, 전원 착석 시 <b>' + esc(v.target.gain) + '</b>' + (v.target.before === SOFT_SEATS - 1 ? ' · 🤝 만석 팀워크 +10%' : '') + '</div>';
    }
    html += '<div class="draft-list">';
    for (var i = 0; i < v.cands.length; i++) {
      var c = v.cands[i];
      var dis = v.full || c.poor;
      var cta = v.full ? '자리 없음' : (c.poor ? ('💰 ' + fmt(c.cost) + '원<small>' + fmt(c.short) + '원 부족</small>') : ('💰 ' + fmt(c.cost) + '원<small>영입</small>'));
      html += '<button class="draft-card grade-' + c.grade + (c.poor ? ' poor' : '') + '" type="button" data-act="draftHire" data-i="' + i + '"' + (dis ? ' disabled' : '') + '>' +
        '<span class="dc-role" style="--rc:' + c.roleColor + '">' + c.roleIcon + '</span>' +
        '<span class="dc-main">' +
          '<span class="dc-top"><b class="dc-name">' + c.emoji + ' ' + esc(c.name) + '</b>' +
            '<span class="dc-grade ' + c.grade + '">' + esc(c.gradeName) + '</span>' +
            '<span class="dc-roleName">' + c.roleIcon + ' ' + esc(c.roleName) + '</span></span>' +
          '<span class="dc-stats">💻 +' + c.stats.code + ' · 🎨 +' + c.stats.design + ' · 🎵 +' + c.stats.sound + ' · 💡 +' + c.stats.idea + '</span>' +
          '<span class="dc-special">' + esc(c.special) + '</span>' +
          (c.tag ? '<span class="dc-tag">' + esc(c.tag) + '</span>' : '') +
        '</span>' +
        '<span class="dc-cta">' + cta + '</span></button>';
    }
    html += '</div><div class="draft-foot">' +
      '<button class="btn-sub draft-reroll" type="button" data-act="draftReroll"' + (v.full ? ' disabled' : '') + '>' +
        '🎲 후보 새로고침 · ' + (v.freeReroll ? '무료 1회' : '💰 ' + fmt(SOFT_REROLL_COST) + '원') + '</button>' +
      '<div class="sheet-note">' + (v.full ? '자리를 먼저 늘려 주세요.' :
        '4스탯(💻 코드 · 🎨 디자인 · 🎵 사운드 · 💡 아이디어)이 고르게 찰수록 출시 리뷰 별점·🏆 히트작 확률이 크게 올라요. 🛡️ QA/마케팅은 버그 수정 ×2 · 판매 속도/기간 ↑') + '</div>' +
      '</div>';
    openSheet('🎯 직원 드래프트', html);
    return true;
  }
  function draftReroll() {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked || zi !== SOFT_ZONE) return false;
    if (softOpenSeatList(z).length === 0) { toast('🪑 자리 없음 — 사무실을 더 지어 주세요'); return false; }
    var d = ensureDraft(z), beforeDraft = serializeDraft(z), beforeCash = state.cash,beforeHold=holdSave;
    if (d.free) { d.free = false; }
    else {
      if (state.cash < SOFT_REROLL_COST) { toast('💰 잔액 부족 — ' + fmt(SOFT_REROLL_COST) + '원 필요'); return false; }
      state.cash -= SOFT_REROLL_COST;
    }
    userActed();
    d.cands = softDraftGenCands(); d.gen = (d.gen || 0) + 1;
    if (!saveNow()) { z.draft=beforeDraft;state.cash=beforeCash;holdSave=beforeHold;renderHUD();toast(saveFaultMsg()); return false; }
    sfx('tap'); renderHUD();
    openDraftModal(softDraftPref);
    return true;
  }
  function draftHire(i) {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked || zi !== SOFT_ZONE) return false;
    var d = ensureDraft(z); var c = d.cands[Number(i)]; if (!c) return false;
    var opens = softOpenSeatList(z);
    if (!opens.length) { toast('🪑 자리 없음 — 사무실을 더 지어 주세요'); return false; }
    var tgt = opens[0];
    if (softDraftPref) for (var k = 0; k < opens.length; k++) if (opens[k].roomUid === softDraftPref.roomUid && opens[k].idx === softDraftPref.idx) { tgt = opens[k]; break; }
    if (state.cash < c.cost) { toast('💰 잔액 부족 — ' + fmt(Math.ceil(c.cost - state.cash)) + '원 부족 (보유 ' + fmt(state.cash) + '원 · 필요 ' + fmt(c.cost) + '원)'); return false; }
    var beforeHold=holdSave;userActed();
    /* 단일 저장 커밋: 차감 + 자리 예약 + 직원 생성 + 새 후보 → saveNow() 1회. 실패 시 전부 롤백. */
    var beforeCash = state.cash, beforeSeq = state.seq, beforeDraft = serializeDraft(z);
    var beforeDraftGen = z.draftGen, beforeSeat = Object.assign({}, tgt.room.seats[tgt.idx]), beforeNews=newsSnapshot();
    state.cash -= c.cost;
    var dd = roomDoor(tgt.room);
    var s = addStaff(zi, 'worker', dd.cx, dd.cy);
    if (!s) { state.cash += c.cost; return false; }
    s.x = dd.cx + 0.5; s.y = dd.cy + 0.5; s.vx = 0; s.vy = 0;
    s.state = 'seatwalk'; s.roomUid = null; s.patrolRoom = null; s.seatT = 0;
    s.role = c.role; s.grade = c.grade; s.stats = { code: c.stats.code, design: c.stats.design, sound: c.stats.sound, idea: c.stats.idea };
    s.cname = c.name; s.cemoji = c.emoji;
    var seat = tgt.room.seats[tgt.idx];
    seat.st = 'reserved'; seat.uid = s.uid; seat.kind = 'worker'; seat.role = c.role; seat.t = 0; seat.flash = 0;
    var before = Math.max(0,softSeatedCount(tgt.room)+softReservedCount(tgt.room)-1);
    var gainTx = SEAT_GAIN_TXT[clamp(before, 0, SOFT_SEATS - 1)];
    var rd = SOFT_ROLES[c.role];
    z.draft = newDraftState(z);headline('hire-1',c.name+'의 첫 출근',SOFT_ROLES[c.role].name+' · 특기: '+SOFT_ROLES[c.role].desc);
    if (!saveNow()) {
      state.cash=beforeCash;state.seq=beforeSeq;holdSave=beforeHold;z.draft=beforeDraft; z.draftGen = beforeDraftGen;
      z.staff = z.staff.filter(function (q) { return q.uid !== s.uid; }); Object.assign(seat, beforeSeat);restoreNewsSnapshot(beforeNews);
      renderHUD();renderDock();toast(saveFaultMsg()); return false;
    }
    addFloatAt(dd.cx + 0.5, dd.cy + 0.5, '-' + fmt(c.cost) + '원', '#ff9a9a', zi, 1300);
    toast('🎯 ' + c.emoji + ' ' + c.name + ' ' + rd.icon + ' ' + rd.name + ' 영입! ' + tgt.def.name + ' ' + (tgt.idx + 1) + '번 자리 · 처리 속도 ' + gainTx.replace('지금 ', '') + ' (-' + fmt(c.cost) + '원)');
    sfx('hire');
    softDraftPref = null;
    closeSheet();
    renderHUD(); renderDock();
    return true;
  }

  /* ---------- 프로젝트 루프 시뮬레이션 ---------- */
  function softDevSpeed(zi, z, cur) {
    var sum = 0, rooms = z.rooms || [];
    for (var r = 0; r < rooms.length; r++) {
      var rm = rooms[r]; var def = roomDef(zi, rm); if (!isSoftDef(def)) continue;
      sum += roomRate(zi, z, rm);      /* (1/proc)·레벨·SEAT_MUL(0→0.7 · 1→1.0 · 2→1.7 · 3→2.3 팀워크 포함) */
    }
    var tier = cur ? cur.tier : 0;
    return sum * SOFT_DEV_K / (1 + 0.4 * tier);
  }
  function addDevProgress(zi, z, cur, dd) {
    var frac = dd / 100; if (frac <= 0) return;
    var seated = softSeatedStaff(z);
    for (var i = 0; i < seated.length; i++) {
      var it = seated[i]; var s = it.staff; ensureStaffRole(s);
      var st = s.stats, lv = 1 + 0.1 * ((it.room.lv || 1) - 1);
      for (var k = 0; k < SOFT_STAT_KEYS.length; k++) {
        var key = SOFT_STAT_KEYS[k];
        cur.stats[key] = clamp((cur.stats[key] || 0) + (st[key] || 0) * lv * frac, 0, 100);
      }
    }
  }
  function softHubWorld(z) { var d = z.dock || { x: 4, y: 6 }; return { x: d.x + 0.5, z: d.y + 0.5 }; }
  function spawnDevMarbles(zi, z, cur, dt) {
    var seated = softSeatedStaff(z); if (!seated.length) return;
    var hub = softHubWorld(z);
    for (var i = 0; i < seated.length; i++) {
      var it = seated[i]; var s = it.staff; var rd = softRoleOf(s); if (!rd) continue;
      s._marbT = (s._marbT || 0) + dt;
      if (s._marbT < 0.26) continue;
      s._marbT -= 0.26;
      var wp = softSeatWorldPos(it.room, it.seat);
      var cnt = 0, last = null;
      for (var m = 0; m < devMarbles.length; m++) if (devMarbles[m].zi === zi) { cnt++; if (!last || devMarbles[m].t0 >= last.t0) last = devMarbles[m]; }
      if (cnt >= SOFT_MARBLE_MAX) {
        /* 과밀/FPS 방지 — 새 구슬 대신 최근 구슬에 병합(크기 ↑) */
        if (last) { last.stack = Math.min(3, (last.stack || 1) + 0.35); last.t0 = nowMs(); }
        continue;
      }
      devMarbles.push({ zi: zi, x0: wp.x, z0: wp.y, tx: hub.x, tz: hub.z, t0: nowMs(), dur: SOFT_MARBLE_T,
        color: rd.color, icon: rd.icon, role: rd.id, stack: 1 });
      softMarbleSpawned++;
      SOFT_MARBLE_ROLE_SEEN[rd.id] = (SOFT_MARBLE_ROLE_SEEN[rd.id] || 0) + 1;
      if (cnt + 1 > softMarbleMaxSeen) softMarbleMaxSeen = cnt + 1;
    }
  }
  function softBugRate(z) {
    var n = softSeatedStaff(z).length;
    var qa = softQaCount(z);
    return (0.55 + 0.18 * n) * (qa > 0 ? 2 : 1);
  }
  function spawnMarbleBurst(zi, z, dur) {
    var seated = softSeatedStaff(z); if (!seated.length) return 0;
    var hub = softHubWorld(z); var seen = {}, k = 0;
    for (var i = 0; i < seated.length; i++) {
      var s = seated[i].staff; var rd = softRoleOf(s); if (!rd || seen[rd.id]) continue; seen[rd.id] = 1;
      var cnt = 0; for (var m = 0; m < devMarbles.length; m++) if (devMarbles[m].zi === zi) cnt++;
      if (cnt >= SOFT_MARBLE_MAX) break;
      var wp = softSeatWorldPos(seated[i].room, seated[i].seat);
      devMarbles.push({ zi: zi, x0: wp.x, z0: wp.y, tx: hub.x, tz: hub.z, t0: nowMs(), dur: dur || 1.5,
        color: rd.color, icon: rd.icon, role: rd.id, stack: 1 });
      softMarbleSpawned++; SOFT_MARBLE_ROLE_SEEN[rd.id] = (SOFT_MARBLE_ROLE_SEEN[rd.id] || 0) + 1;
      if (cnt + 1 > softMarbleMaxSeen) softMarbleMaxSeen = cnt + 1;
      k++;
    }
    return k;
  }
  function startBugPhase(zi, z, cur) {
    cur.phase = 'bug'; cur.t = 0; cur.bugT = 0; cur.bugAcc = 0; cur.bugTaps = 0; cur.autoFixed = 0;
    var n = 2 + Math.floor(Math.random() * 4);   /* 2~5개 */
    cur.bugTotal = n; cur.bugs = [];
    for (var i = 0; i < n; i++) cur.bugs.push({ id: i, slot: i });
    spawnMarbleBurst(zi, z, 1.8);   /* 완성 순간 역할 색 구슬이 한 번 더 팡팡 */
    var hub = softHubWorld(z);
    addFloatAt(hub.x, hub.z, '🐛 버그 ' + n + '개!', '#ff8a8a', zi, 1500);
    sfx('tap');
    saveNow(); softHudNow();
  }
  function computeSoftReview(z, cur) {
    var st = cur.stats;
    var mx = Math.max(st.code, st.design, st.sound, st.idea), mn = Math.min(st.code, st.design, st.sound, st.idea);
    var bal = mx > 0 ? clamp(1 - (mx - mn) / mx, 0, 1) : 0;
    var bB = 1 + 0.25 * bal;
    function sc(v) { return Math.round(clamp(1 + 9 * clamp(v / SOFT_STAT_FULL, 0, 1) * bB, 1, 10) * 10) / 10; }
    var scores = {
      plan: sc(st.idea * 0.75 + st.code * 0.15 + st.design * 0.10),
      gfx: sc(st.design * 0.80 + st.code * 0.20),
      sound: sc(st.sound * 0.85 + st.idea * 0.15),
      polish: sc(st.code * 0.35 + st.design * 0.25 + st.sound * 0.20 + st.idea * 0.20)
    };
    var avg = Math.round(((scores.plan + scores.gfx + scores.sound + scores.polish) / 4) * 10) / 10;
    cur.scores = scores; cur.avg = avg; cur.stars = Math.round((avg / 2) * 10) / 10; cur.balance = Math.round(bal * 100) / 100;
    cur.hit = (avg >= 7.5 && bal >= 0.55);
    return scores;
  }
  function startReviewPhase(zi, z, cur) {
    cur.phase = 'review'; cur.t = 0;
    computeSoftReview(z, cur);
    var p = z.proj;
    if (cur.hit){p.hits++;headline('soft-first-hit','첫 히트작 출시!', '역할을 조합한 팀이 ★'+cur.stars.toFixed(1)+' 리뷰를 받았어요.');}
    if (cur.stars > p.best) p.best = cur.stars;
    softReviewPopSeen++; if (cur.hit) softHitSeen++;
    var hub = softHubWorld(z);
    addFloatAt(hub.x, hub.z, '⭐ 출시 리뷰! ★' + cur.stars.toFixed(1) + (cur.hit ? ' 🏆 히트작!' : ''), cur.hit ? '#ffe066' : '#9fe8ff', zi, 2200);
    sfx('upgrade');
    saveNow(); softHudNow();
  }
  function softSalesDemand(z, cur) {
    var T = tiersOf(SOFT_ZONE); var t = T[clamp(cur.tier, 0, T.length - 1)];
    var lvF = 1 + 0.1 * (softAvgLv(z) - 1);
    var quality = 1 + ((cur.avg - 1) / 9) * 1.2;
    var hitMul = cur.hit ? (1.4 + 0.4 * cur.balance) : 1.0;
    var balMul = 1 + 0.12 * cur.balance;
    var qa = softQaCount(z);
    var qaMul = 1 + 0.12 * Math.min(2, qa);
    return SOFT_PROJ_BASE_TICK * t.mul * lvF * quality * hitMul * balMul * qaMul;
  }
  function startSalesPhase(zi, z, cur) {
    var qa = softQaCount(z);
    var s = newSoftSales();
    s.interval = SOFT_SALES_TICK / (qa > 0 ? 1.12 : 1);
    s.dur = SOFT_SALES_BASE_T * (qa > 0 ? 1.2 : 1);
    s.maxTicks = Math.max(1, Math.ceil(s.dur / s.interval));
    s.demand = softSalesDemand(z, cur);
    s.cap = softServerCap(z) * SOFT_SERVER_CAP_UNIT;
    cur.sales = s; cur.phase = 'sales'; cur.t = 0;
    if(state.cur===zi)toast('⭐ 출시 리뷰 ★' + cur.stars.toFixed(1) + (cur.hit ? ' 🏆 히트작!' : '') + ' — 판매 시작!');
    sfx('upgrade');
    saveNow(); softHudNow();
  }
  function softSalesTick(zi,z,cur){
    var s=cur.sales,idx=s.paidTicks;if(idx>=s.maxTicks)return true;s.cap=softServerCap(z)*SOFT_SERVER_CAP_UNIT;
    var curve=.65+.55*(idx/Math.max(1,s.maxTicks-1)),amt=Math.min(s.cap>0?s.cap:1e9,Math.max(1,Math.round(s.demand*curve)));
    var snap={cash:state.cash,earned:z.earned,se:s.earned,last:s.lastTick,paid:s.paidTicks,hist:s.hist.slice()};
    state.cash+=amt;z.earned+=amt;s.earned+=amt;s.lastTick=amt;s.paidTicks++;s.hist.push(Math.round(s.earned));if(s.hist.length>24)s.hist.shift();
    if(!saveNow()){state.cash=snap.cash;z.earned=snap.earned;s.earned=snap.se;s.lastTick=snap.last;s.paidTicks=snap.paid;s.hist=snap.hist;warnSave();return false;}
    softSalesTicksSeen++;var hub=softHubWorld(z);addFloatAt(hub.x+((idx%3)-1)*.22,hub.z+.1,'+'+fmt(amt)+'원','#ffe066',zi,1200);
    cashPulse={from:state.cash-amt,to:state.cash,t0:nowMs(),dur:500};sfx('coin');return true;
  }
  function finishSalesPhase(zi, z, cur) {
    var p = z.proj; var earn = cur.sales.earned || 0, stars = cur.stars, hit = cur.hit;
    p.done++; p.total += earn; if (stars > p.best) p.best = stars;
    z.shipped += 1;headline('soft-first-release','첫 소프트 프로젝트 출시','리뷰 ★'+stars.toFixed(1)+' · 판매 수익 '+fmt(earn)+'원');cityStoryLinks();
    p.seq = (p.seq || 1) + 1;
    p.cur = newSoftProjectCur(p.seq, p.tier);
    var hub = softHubWorld(z);
    addFloatAt(hub.x, hub.z, '🚀 프로젝트 완성! 누적 ' + fmt(earn) + '원', '#ffe066', zi, 2000);
    if(state.cur===zi)toast('🚀 프로젝트 완성! 누적 ' + fmt(earn) + '원' + (hit ? ' 🏆 히트작!' : ''));
    sfx('upgrade');
    saveNow(); softHudNow();
  }
  function softProjectHold(z){
    var p=z.proj,cur=p&&p.cur;
    if(!cur||(cur.phase!=='plan'&&cur.phase!=='dev'))return '';
    if(p.done===0&&softSeatedStaff(z).length===0)return '첫 팀원 착석 대기';
    var bg=$('sheetBg'),body=$('sheetBody');
    if(state.cur===SOFT_ZONE&&bg&&!bg.hidden&&body&&body.querySelector('.draft-hero'))return '인재 선택 중 · 개발 잠시 대기';
    return '';
  }
  function tickProject(zi, z, dt) {
    var p = ensureProj(zi, z); var cur = p.cur;
    if(softProjectHold(z))return;
    cur.t += dt;
    if (cur.phase === 'plan') {
      if (cur.t >= SOFT_PLAN_T) { cur.phase = 'dev'; cur.t = 0; softHudNow(); }
    } else if (cur.phase === 'dev') {
      var speed = softDevSpeed(zi, z, cur);
      if (speed > 0) {
        var before = cur.dev; var nv = Math.min(100, cur.dev + speed * dt); var dd = nv - before;
        if (dd > 0) { addDevProgress(zi, z, cur, dd); cur.dev = nv; spawnDevMarbles(zi, z, cur, dt); }
        if (cur.dev >= 100) startBugPhase(zi, z, cur);
      }
    } else if (cur.phase === 'bug') {
      var rate = softBugRate(z);
      cur.bugT += dt; cur.bugAcc = (cur.bugAcc || 0) + rate * dt;
      while (cur.bugAcc >= 1 && cur.bugs.length) {
        cur.bugAcc -= 1; cur.bugs.shift(); cur.autoFixed = (cur.autoFixed || 0) + 1;
      }
      if (!cur.bugs.length) startReviewPhase(zi, z, cur);
    } else if (cur.phase === 'review') {
      if (cur.t >= SOFT_REVIEW_T) startSalesPhase(zi, z, cur);
    } else if (cur.phase === 'sales') {
      var s = cur.sales; s.t += dt; s.tickT += dt;
      var safety = 0;
      while (cur.phase === 'sales' && s.tickT >= s.interval && s.paidTicks < s.maxTicks && safety < 4) {
        s.tickT -= s.interval; safety++; if(!softSalesTick(zi,z,cur)){s.tickT+=s.interval;s.t=Math.max(0,s.t-dt);return;}
      }
      if (cur.phase === 'sales' && (s.t >= s.dur || s.paidTicks >= s.maxTicks)) finishSalesPhase(zi, z, cur);
    }
  }
  /* 버그 탭 판정/제거 — 플레이어가 직접 탭하면 즉시 제거 + 소액 보너스 */
  function softBugPos(z, bug, idx) {
    var hub = softHubWorld(z);
    var p = project(hub.x, hub.z, 0.62);
    var offs = [[-64, -46], [58, -70], [-86, -10], [82, -20], [-22, -92]];
    var o = offs[(bug && bug.slot !== undefined ? bug.slot : idx) % offs.length];
    return { x: clamp(p.x + o[0], 26, Math.max(30, VW - 76)), y: clamp(p.y + o[1], 46, Math.max(50, VH - 64)) };
  }
  function hitBug(sx, sy) {
    if (!state || state.cur !== SOFT_ZONE) return -1;
    var z = activeZone(); if (!z || !z.unlocked || !z.proj || !z.proj.cur) return -1;
    var cur = z.proj.cur; if (cur.phase !== 'bug') return -1;
    for (var i = 0; i < cur.bugs.length; i++) {
      var p = softBugPos(z, cur.bugs[i], i);
      if (Math.hypot(sx - p.x, sy - p.y) <= 23) return i;
    }
    return -1;
  }
  function tapBug(i) {
    var zi = state.cur, z = activeZone(); if (zi !== SOFT_ZONE || !z || !z.proj) return false;
    var cur = z.proj.cur; if (cur.phase !== 'bug' || !cur.bugs[i]) return false;
    var actionSnap=beginAction();cur.bugs.splice(i,1);
    cur.bugTaps = (cur.bugTaps || 0) + 1;
    var bonus = SOFT_BUG_TAP_BONUS * (1 + (Number(cur.tier) || 0));
    state.cash += bonus;if(!commitAction(actionSnap))return false;softBugTapped++;cashPulse = { from: state.cash - bonus, to: state.cash, t0: nowMs(), dur: 450 };
    var hub = softHubWorld(z);
    addFloatAt(hub.x, hub.z, '🐛→✅ +' + fmt(bonus) + '원', '#8ff0a8', zi, 1400);
    sfx('coin');
    if (!cur.bugs.length) startReviewPhase(zi, z, cur);
    renderHUD();
    return true;
  }

  /* ---------- 프로젝트/서버 모달 ---------- */
  function softProjectName(z) {
    var cur = z.proj.cur, T = tiersOf(SOFT_ZONE), t = T[clamp(cur.tier, 0, T.length - 1)];
    return '🚀 v1.' + (z.proj.done || 0) + ' ' + t.name;
  }
  function setProjectTier(ti) {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked || zi !== SOFT_ZONE) return false;
    var T = tiersOf(SOFT_ZONE); ti = clamp(Math.round(Number(ti)), 0, T.length - 1); var t = T[ti];
    var p = ensureProj(zi, z);
    if (p.tier === ti && p.cur.tier === ti) { toast('이미 이 등급이에요'); return false; }
    if (t.cost > 0 && state.cash < t.cost) { toast('💰 잔액 부족 — ' + fmt(t.cost) + '원 필요'); return false; }
    var actionSnap=beginAction();
    if (t.cost > 0) state.cash -= t.cost;
    p.tier = ti;
    if (p.cur.phase === 'plan') p.cur.tier = ti;
    if(!commitAction(actionSnap))return false;
    addFloatAt(z.dock.x + 0.5, z.dock.y + 0.5, '✨ ' + t.name + ' ×' + t.mul.toFixed(1), '#9fe8ff', zi, 1700);
    toast('🔄 프로젝트 등급 → ' + t.glyph + ' ' + t.name + ' (×' + t.mul.toFixed(1) + ') ' + (p.cur.phase === 'plan' ? '적용!' : '다음 프로젝트부터 적용'));
    sfx('upgrade'); renderHUD(); openProjectModal();
    return true;
  }
  function openProjectModal() {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked || zi !== SOFT_ZONE) return;
    var p = ensureProj(zi, z), cur = p.cur, T = tiersOf(SOFT_ZONE), tcur = T[clamp(cur.tier, 0, T.length - 1)];
    var phaseName = { plan: '📝 기획 중', dev: '💻 개발 중', bug: '🐛 버그 잡는 중', review: '⭐ 출시 리뷰', sales: '📈 판매 중' }[cur.phase] || cur.phase;
    var html = '<div class="stat-grid">' +
      '<div class="stat-box"><b>현재 프로젝트</b><span>' + esc(softProjectName(z)) + '</span></div>' +
      '<div class="stat-box"><b>단계 · 완성도</b><span>' + phaseName + ' · ' + Math.floor(cur.dev) + '%</span></div>' +
      '<div class="stat-box"><b>완료 프로젝트</b><span>' + p.done + '개 · 🏆 히트 ' + p.hits + '</span></div>' +
      '<div class="stat-box"><b>최고 별점</b><span>★ ' + (p.best || 0).toFixed(1) + '</span></div>' +
      '<div class="stat-box"><b>누적 판매</b><span>+' + fmt(p.total) + '원</span></div>' +
      '<div class="stat-box"><b>🖥️ 서버 용량</b><span>Lv.' + z.wh.lv + ' / ' + WH_MAX_LV + ' · 틱당 ' + fmt(softServerCap(z) * SOFT_SERVER_CAP_UNIT) + '원</span></div>' +
      '</div>' +
      '<div class="pj-statline">' +
        '<div class="stat-box"><b>💻 코드</b><span>' + Math.floor(cur.stats.code) + '</span></div>' +
        '<div class="stat-box"><b>🎨 디자인</b><span>' + Math.floor(cur.stats.design) + '</span></div>' +
        '<div class="stat-box"><b>🎵 사운드</b><span>' + Math.floor(cur.stats.sound) + '</span></div>' +
        '<div class="stat-box"><b>💡 아이디어</b><span>' + Math.floor(cur.stats.idea) + '</span></div>' +
      '</div>' +
      '<div class="sheet-note">📝 기획 → 💻 개발(완성도) → 🐛 버그 수정 → ⭐ 출시 리뷰 → 📈 판매 그래프 입금. 역할(💻🎨🎵💡🛡️)이 고르게 찰수록 별점·히트작이 오르고, 🖥️ 서버 용량이 판매 틱당 수익 상한을 올려요.</div>' +
      '<div class="tier-sec">' +
      '<div class="tier-head"><b>🔄 프로젝트 등급</b><span class="tier-now" style="color:' + tcur.color + '">' + esc(tcur.glyph + ' ' + tcur.name) + ' ×' + tcur.mul.toFixed(1) + '</span></div>' +
      '<div class="tier-list">';
    for (var k = 0; k < T.length; k++) {
      var tt = T[k], on = (k === clamp(cur.tier, 0, T.length - 1)), poor = state.cash < tt.cost;
      html += '<button class="tier-card' + (on ? ' on' : '') + ((poor && !on) ? ' poor' : '') + '" type="button" data-act="projTier" data-tier="' + k + '"' + (on ? ' disabled' : '') + '>' +
        '<span class="tier-ico" style="--tc:' + tt.color + '">' + tt.glyph + '</span>' +
        '<span class="tier-main"><span class="tier-name">' + esc(tt.name) + ' <em>×' + tt.mul.toFixed(1) + '</em></span>' +
        '<span class="tier-sub">' + esc(tt.desc) + ' · 판매 수익 ×' + tt.mul.toFixed(1) + '</span></span>' +
        '<span class="tier-cta">' + (on ? '✅ 적용 중' : (tt.cost > 0 ? '💰 ' + fmt(tt.cost) : '무료')) + '</span></button>';
    }
    html += '</div></div>' +
      '<div class="btn-row"><button class="btn-main" type="button" data-act="whUp">' +
        (z.wh.lv >= WH_MAX_LV ? '🏆 서버 최대 용량' : '🖥️ 서버 용량 확장 · ' + fmt(whUpCost(z)) + '원') + '</button></div>';
    openSheet('🚀 프로젝트 — 반짝 소프트', html);
  }
  function openServerModal() {
    var zi = state.cur, z = activeZone(); if (!z || !z.unlocked || !z.wh) return;
    var wh = z.wh, cap = softServerCap(z), lv = wh.lv; var p = ensureProj(zi, z), cur = p.cur;
    var maxed = lv >= WH_MAX_LV, cost = whUpCost(z);
    var html = '<div class="stat-grid">' +
      '<div class="stat-box"><b>총 서버 용량</b><span>' + cap + '칸 · 중앙 '+whCapOf(z)+' + 시설 '+(cap-whCapOf(z))+'</span></div>' +
      '<div class="stat-box"><b>틱당 판매 상한</b><span>+' + fmt(cap * SOFT_SERVER_CAP_UNIT) + '원</span></div>' +
      '<div class="stat-box"><b>최근 입금 틱</b><span>+' + fmt(cur.sales.lastTick || 0) + '원</span></div>' +
      '<div class="stat-box"><b>프로젝트 판매 누적</b><span>+' + fmt(cur.sales.earned || 0) + '원</span></div>' +
      '</div>' +
      '<div class="sheet-note">소프트회사는 트럭 대신 판매 기간 동안 연속 입금 틱으로 수익이 들어와요. 🖥️ 서버 용량이 클수록 동시에 처리하는 판매(틱당 수익 상한)가 커져 고득점·히트작 프로젝트의 수익이 그대로 들어옵니다.</div>' +
      '<div class="btn-row"><button class="btn-main" type="button" data-act="whUp"' + (maxed ? ' disabled' : '') + '>' +
        (maxed ? '🏆 서버 최대 용량' : '🖥️ 중앙 서버 +' + WH_CAP_STEP + '칸 (' + fmt(cost) + '원)') + '</button><button class="btn-sub" data-act="openBuild">서버실 추가</button></div>';
    openSheet('🖥️ 서버 용량 — 반짝 소프트', html);
  }

  /* ---------- 소프트 하단 프로젝트 상태 바 ---------- */
  function drawPjGraph(hist, phase) {
    var cv = $('pjGraph'); if (!cv) return;
    var g = null; try { g = cv.getContext('2d'); } catch (e) { g = null; } if (!g) return;
    var W = cv.width, H = cv.height; g.clearRect(0, 0, W, H);
    if (!hist || !hist.length) {
      g.fillStyle = 'rgba(140,170,230,.25)';
      g.fillRect(8, H - 8, W - 16, 2);
      return;
    }
    var arr = hist.slice(-16); var mx = 0; for (var i = 0; i < arr.length; i++) if (arr[i] > mx) mx = arr[i];
    if (mx <= 0) mx = 1;
    var n = arr.length, slot = (W - 8) / 16, bw = Math.max(2, slot - 1.5);
    for (var k = 0; k < n; k++) {
      var v = arr[k] / mx; var bh = Math.max(2, (H - 6) * v);
      var x = 4 + (16 - n + k) * slot; var y = H - bh - 1;
      g.fillStyle = phase === 'sales' ? (k === n - 1 ? '#ffe066' : '#63e08a') : '#5aa7ff';
      g.fillRect(x, y, bw, bh);
    }
    g.strokeStyle = 'rgba(180,230,255,.45)'; g.lineWidth = 1; g.beginPath();
    for (var j = 0; j < n; j++) {
      var vv = arr[j] / mx; var xx = 4 + (16 - n + j) * slot + bw / 2; var yy = H - 1 - (H - 6) * vv;
      if (j === 0) g.moveTo(xx, yy); else g.lineTo(xx, yy);
    }
    g.stroke();
  }
  function pjPhaseInfo(z) {
    var p = z.proj; if (!p || !p.cur) return { ico: '📝', txt: '기획 중', amt: '', pct: 0, cls: 'plan' };
    var cur = p.cur; var st = cur.stats;
    if (!z.unlocked) return { ico: '🔒', txt: '구역 잠금 — 해금하면 프로젝트가 시작돼요', amt: '', pct: 0, cls: 'locked' };
    var held=softProjectHold(z);
    if(held)return {ico:'⏸',txt:held,amt:cur.phase==='dev'?Math.floor(cur.dev)+'%':'준비 중',pct:cur.phase==='dev'?Math.round(clamp(cur.dev,0,100)):0,cls:cur.phase};
    if (cur.phase === 'plan') {
      return { ico: '📝', txt: '기획 중', amt: '다음: 개발', pct: Math.round(clamp(cur.t / SOFT_PLAN_T, 0, 1) * 100), cls: 'plan' };
    }
    if (cur.phase === 'dev') {
      var sp = softDevSpeed(SOFT_ZONE, z, cur);
      return { ico: '💻', txt: '개발 중 · 완성도 ' + Math.floor(cur.dev) + '%', amt: '+' + sp.toFixed(1) + '%/초', pct: Math.round(clamp(cur.dev, 0, 100)), cls: 'dev' };
    }
    if (cur.phase === 'bug') {
      var tot = Math.max(1, cur.bugTotal || cur.bugs.length);
      var br = softBugRate(z);
      return { ico: '🐛', txt: '버그 잡는 중 · 남은 ' + cur.bugs.length + '개', amt: '자동 ' + br.toFixed(1) + '/초', pct: Math.round(clamp(1 - cur.bugs.length / tot, 0, 1) * 100), cls: 'bug' };
    }
    if (cur.phase === 'review') {
      return { ico: '⭐', txt: '출시 리뷰!', amt: cur.scores ? ('★ ' + cur.stars.toFixed(1)) : '', pct: Math.round(clamp(cur.t / SOFT_REVIEW_T, 0, 1) * 100), cls: 'review' + (cur.hit ? ' hit' : '') };
    }
    var s = cur.sales;
    var left = Math.max(0, (s.dur || 0) - (s.t || 0));
    return { ico: '📈', txt: '판매 중 · +' + fmt(s.lastTick || 0) + '원/틱', amt: '누적 +' + fmt(s.earned || 0) + '원' + (cur.hit ? ' 🏆' : ''),
      pct: Math.round(clamp((s.dur ? s.t / s.dur : 0), 0, 1) * 100), cls: 'sales' + (cur.hit ? ' hit' : '') };
  }
  function renderPJ() {
    if (!state) return;
    var zi = state.cur, z = activeZone(); var pj = $('pjBar'); if (!pj) return;
    var soft = (zi === SOFT_ZONE);
    pj.hidden = !soft; var whb = $('whBar'); if (whb) whb.hidden = soft;
    if (!soft) return;
    var sq=$('serverQuick');if(sq){sq.hidden=!z.unlocked;sq.textContent='🖥️ 서버 관리 · '+fmt(softServerCap(z)*SOFT_SERVER_CAP_UNIT)+'원/틱 상한';}
    var p = ensureProj(zi, z), cur = p.cur;
    var T = tiersOf(SOFT_ZONE), t = T[clamp(cur.tier, 0, T.length - 1)];
    var nameEl = $('pjName'), fill = $('pjFill'), pctEl = $('pjPct');
    if (nameEl) nameEl.textContent = z.unlocked ? ('🚀 v1.' + (p.done || 0) + ' ' + t.name) : '🔒 반짝 소프트';
    if (fill) fill.style.width = Math.round(clamp(cur.dev, 0, 100)) + '%';
    if (pctEl) pctEl.textContent = Math.round(clamp(cur.dev, 0, 100)) + '%';
    var map = [['pjChipCode', 'code'], ['pjChipDesign', 'design'], ['pjChipSound', 'sound'], ['pjChipIdea', 'idea']];
    for (var i = 0; i < map.length; i++) {
      var el = $(map[i][0]); if (!el) continue;
      var v = Math.floor(cur.stats[map[i][1]] || 0);
      el.innerHTML = SOFT_STAT_ICON[map[i][1]] + ' <b>' + v + '</b>';
      el.classList.toggle('full', v >= 39);
    }
    var ph = pjPhaseInfo(z);
    var phEl = $('pjPhase'), ico = $('pjPhaseIco'), txt = $('pjPhaseTxt'), amt = $('pjPhaseAmt'), bar = $('pjPhaseBar');
    if (phEl) phEl.className = 'pj-phase ' + ph.cls;
    if (ico) ico.textContent = ph.ico;
    if (txt) txt.textContent = ph.txt;
    if (amt) amt.textContent = ph.amt;
    if (bar) bar.style.width = ph.pct + '%';
    drawPjGraph(cur.sales.hist, cur.phase);
  }

  /* ---------- 소프트 전용 캔버스 연출: 출시 보드 허브 · 개발 구슬 · 버그 · 출시 리뷰 팝 · 판매 그래프 ---------- */
  function drawSoftHub(z, tSec, tileW, tileH) {
    try {
      var dk = z.dock; if (!dk) return;
      var x0 = dk.x + 0.08, x1 = dk.x + 0.92, z0 = dk.y + 0.08, z1 = dk.y + 0.92, H = 0.56;
      diamond(dk.x, dk.y, dk.x + 1, dk.y + 1, 0);
      ctx.fillStyle = 'rgba(122,168,255,.14)'; ctx.fill();
      ctx.strokeStyle = 'rgba(122,168,255,.85)'; ctx.lineWidth = 1.4; ctx.stroke();
      function fq(pts, fill, stroke) {
        ctx.beginPath(); ctx.moveTo(pts[0].x, pts[0].y); for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y); ctx.closePath();
        ctx.fillStyle = fill; ctx.fill();
        if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1; ctx.stroke(); }
      }
      var stc = 'rgba(10,18,40,.6)';
      fq([project(x1, z0, 0), project(x1, z1, 0), project(x1, z1, H), project(x1, z0, H)], '#2a3f6e', stc);
      fq([project(x0, z1, 0), project(x1, z1, 0), project(x1, z1, H), project(x0, z1, H)], '#34508a', stc);
      diamond(x0, z0, x1, z1, H); ctx.fillStyle = '#4268b4'; ctx.fill();
      ctx.strokeStyle = 'rgba(160,230,255,.85)'; ctx.lineWidth = 1.2; ctx.stroke();
      /* 남쪽 면 라이브 스크린 (프로젝트 출시 보드) */
      var q = [project(x0 + 0.10, z1, H * 0.82), project(x1 - 0.10, z1, H * 0.82), project(x1 - 0.10, z1, H * 0.24), project(x0 + 0.10, z1, H * 0.24)];
      ctx.beginPath(); ctx.moveTo(q[0].x, q[0].y); for (var k = 1; k < 4; k++) ctx.lineTo(q[k].x, q[k].y); ctx.closePath();
      ctx.fillStyle = 'rgba(5,12,28,.92)'; ctx.fill(); ctx.strokeStyle = 'rgba(120,220,255,.75)'; ctx.lineWidth = 1; ctx.stroke();
      function bq(u, v) {
        var ax = q[0].x + (q[1].x - q[0].x) * u, ay = q[0].y + (q[1].y - q[0].y) * u;
        var bx2 = q[3].x + (q[2].x - q[3].x) * u, by2 = q[3].y + (q[2].y - q[3].y) * u;
        return { x: ax + (bx2 - ax) * v, y: ay + (by2 - ay) * v };
      }
      var cur = z.proj && z.proj.cur ? z.proj.cur : null;
      var sc = cam.ppu / 46;
      var phIco = '📝', prog = 0, gl = '#22e4ff';
      if (cur) {
        if (cur.phase === 'plan') { phIco = '📝'; prog = clamp(cur.t / SOFT_PLAN_T, 0, 1); gl = '#b388ff'; }
        else if (cur.phase === 'dev') { phIco = '💻'; prog = cur.dev / 100; gl = '#22e4ff'; }
        else if (cur.phase === 'bug') { phIco = '🐛'; prog = 1 - cur.bugs.length / Math.max(1, cur.bugTotal); gl = '#ff6a6a'; }
        else if (cur.phase === 'review') { phIco = '⭐'; prog = clamp(cur.t / SOFT_REVIEW_T, 0, 1); gl = '#ffd35c'; }
        else { phIco = cur.hit ? '🏆' : '📈'; prog = cur.sales.dur ? clamp(cur.sales.t / cur.sales.dur, 0, 1) : 0; gl = cur.hit ? '#ffd35c' : '#63e08a'; }
      }
      var c0 = bq(0.5, 0.36);
      ctx.font = '900 ' + Math.max(8, Math.round(9 * sc)) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#eafcff'; ctx.fillText(phIco, c0.x, c0.y);
      /* 스크린 진행 바 */
      var b0 = bq(0.12, 0.82), b1 = bq(0.88, 0.82);
      ctx.strokeStyle = 'rgba(120,160,220,.45)'; ctx.lineWidth = Math.max(2, 3 * sc);
      ctx.beginPath(); ctx.moveTo(b0.x, b0.y); ctx.lineTo(b1.x, b1.y); ctx.stroke();
      ctx.strokeStyle = gl; ctx.lineWidth = Math.max(2, 3 * sc);
      var bm = bq(0.12 + 0.76 * clamp(prog, 0, 1), 0.82);
      ctx.beginPath(); ctx.moveTo(b0.x, b0.y); ctx.lineTo(bm.x, bm.y); ctx.stroke();
      /* 옥상 안테나 + 판매/리뷰 데이터 송출 파동 */
      var ant = project(dk.x + 0.5, dk.y + 0.5, H + 0.36);
      var ab = project(dk.x + 0.5, dk.y + 0.5, H);
      ctx.strokeStyle = '#bff4ff'; ctx.lineWidth = Math.max(1.2, 1.5 * sc);
      ctx.beginPath(); ctx.moveTo(ab.x, ab.y); ctx.lineTo(ant.x, ant.y); ctx.stroke();
      ctx.fillStyle = (cur && (cur.phase === 'sales' || cur.phase === 'review')) ? '#ffe066' : '#7f9bff';
      ctx.beginPath(); ctx.arc(ant.x, ant.y, Math.max(1.8, 2.4 * sc), 0, 6.283); ctx.fill();
      if (cur && (cur.phase === 'sales' || cur.phase === 'review')) {
        for (var wv = 0; wv < 2; wv++) {
          var uu = ((tSec * 1.1 + wv * 0.5) % 1);
          ctx.globalAlpha = (1 - uu) * 0.8; ctx.strokeStyle = cur.hit ? '#ffe066' : '#7fe8ff'; ctx.lineWidth = Math.max(1, 1.4 * sc);
          ctx.beginPath(); ctx.arc(ant.x, ant.y, (5 + 16 * uu) * sc, 0, 6.283); ctx.stroke();
        }
        ctx.globalAlpha = 1;
      }
      /* 허브 이름 탭 */
      var dp = project(dk.x + 0.5, dk.y + 0.5, 0);
      ctx.font = '900 ' + Math.max(9, 10 * cam.ppu / 46) + 'px Pretendard, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(8,12,24,.8)'; ctx.strokeText('🚀 출시', dp.x, dp.y + 2);
      ctx.fillStyle = '#9fe8ff'; ctx.fillText('🚀 출시', dp.x, dp.y + 2);
    } catch (e) {}
  }
  function softDrawChip(x, y, txt, col, sc, alpha) {
    ctx.save(); ctx.globalAlpha = alpha === undefined ? 1 : alpha;
    ctx.font = '900 ' + Math.max(9, Math.round(10 * sc)) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var tw = ctx.measureText(txt).width + 12 * sc;
    ctx.fillStyle = 'rgba(8,14,28,.92)'; roundRect(x - tw / 2, y - 9 * sc, tw, 18 * sc, 9 * sc); ctx.fill();
    ctx.strokeStyle = col; ctx.lineWidth = 1.1; roundRect(x - tw / 2 + 0.5, y - 9 * sc + 0.5, tw - 1, 18 * sc - 1, 9 * sc); ctx.stroke();
    ctx.fillStyle = col; ctx.fillText(txt, x, y + 0.5);
    ctx.restore();
  }
  function drawSoftProjectFx(zi, z, tSec) {
    try {
      if (!z.unlocked || !z.proj || !z.proj.cur) return;
      var cur = z.proj.cur, sc = cam.ppu / 46, now = nowMs();
      var hubW = softHubWorld(z); var hub = project(hubW.x, hubW.z, 0.62);
      /* 데이터 송출 파티클 (리뷰·판매 중) */
      if (cur.phase === 'sales' || cur.phase === 'review') {
        for (var k = 0; k < 12; k++) {
          var ph = ((tSec * 0.85 + k * 0.137) % 1);
          var px = hub.x + Math.sin(k * 2.1 + tSec * 1.2) * 18 * sc;
          var py = hub.y - 16 * sc - ph * 58 * sc;
          ctx.globalAlpha = (1 - ph) * 0.8;
          ctx.fillStyle = k % 3 === 0 ? '#ffe066' : (k % 3 === 1 ? '#7fe8ff' : '#c4a8ff');
          ctx.fillRect(px, py, 2.2 * sc, 5 * sc);
        }
        ctx.globalAlpha = 1;
      }
      /* 4색 개발 구슬 — 역할 색(💻 시안 · 🎨 핑크 · 🎵 노랑 · 💡 보라)이 프로젝트 게이지(허브)로 날아감 */
      for (var i = 0; i < devMarbles.length; i++) {
        var m = devMarbles[i]; if (m.zi !== zi) continue;
        var u = (now - m.t0) / (m.dur * 1000); if (u < 0 || u > 1) continue;
        var ue = u * u * (3 - 2 * u);
        var wx = m.x0 + (m.tx - m.x0) * ue, wz = m.z0 + (m.tz - m.z0) * ue;
        var h = 0.32 + Math.sin(Math.PI * u) * 0.92;
        var sp = project(wx, wz, h);
        var stk = m.stack || 1;
        var r = (5.6 + 1.9 * Math.min(3, stk)) * sc * (1 - 0.15 * u);
        /* 궤적 */
        var up2 = Math.max(0, u - 0.08);
        var sp2 = project(m.x0 + (m.tx - m.x0) * (up2 * up2 * (3 - 2 * up2)), m.z0 + (m.tz - m.z0) * (up2 * up2 * (3 - 2 * up2)), 0.32 + Math.sin(Math.PI * up2) * 0.92);
        ctx.globalAlpha = 0.35 * (1 - u); ctx.strokeStyle = m.color; ctx.lineWidth = Math.max(1.5, 2.4 * sc * (1 - u));
        ctx.beginPath(); ctx.moveTo(sp2.x, sp2.y); ctx.lineTo(sp.x, sp.y); ctx.stroke();
        ctx.globalAlpha = 0.98; ctx.fillStyle = m.color; ctx.shadowColor = m.color; ctx.shadowBlur = 14;
        ctx.beginPath(); ctx.arc(sp.x, sp.y, r, 0, 6.283); ctx.fill(); ctx.shadowBlur = 0;
        ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = Math.max(1, 1.2 * sc);
        ctx.beginPath(); ctx.arc(sp.x, sp.y, r, 0, 6.283); ctx.stroke();
        ctx.globalAlpha = 1;
        ctx.font = '900 ' + Math.max(8, Math.round(8.5 * sc + 2)) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#081020'; ctx.fillText(m.icon, sp.x, sp.y + 0.5);
      }
      /* 버그 — 빨간 버그 2~5개, 직접 탭하면 즉시 제거 + 보너스 */
      if (cur.phase === 'bug') {
        for (var bi = 0; bi < cur.bugs.length; bi++) {
          var b = cur.bugs[bi]; var bp = softBugPos(z, b, bi);
          var pulse = 0.78 + 0.22 * Math.sin(tSec * 9 + bi * 1.7);
          ctx.save(); ctx.globalAlpha = pulse;
          ctx.fillStyle = 'rgba(230,62,62,.92)'; ctx.strokeStyle = '#ffd0d0'; ctx.lineWidth = Math.max(1.6, 2 * sc);
          ctx.beginPath(); ctx.arc(bp.x, bp.y, 17 * sc, 0, 6.283); ctx.fill(); ctx.stroke();
          ctx.font = '900 ' + Math.round(16 * sc + 2) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('🐛', bp.x, bp.y + 1);
          ctx.restore();
        }
      }
      /* 출시 리뷰 팝 — 4개 평가 점수 + 평균 별점 (+🏆 히트작) */
      if (cur.phase === 'review' && cur.scores) {
        var ru = clamp(cur.t / SOFT_REVIEW_T, 0, 1);
        var pop = ru < 0.2 ? (0.55 + 2.25 * ru) : (ru > 0.86 ? Math.max(0.2, 1 - (ru - 0.86) / 0.14 * 0.8) : 1);
        var cxR = clamp(VW / 2, 120, VW - 70), cyR = clamp(VH * 0.30, 90, VH - 150);
        ctx.save(); ctx.translate(cxR, cyR); ctx.scale(pop, pop);
        var items = [['기획', cur.scores.plan, '#b388ff'], ['그래픽', cur.scores.gfx, '#ff6bd6'], ['사운드', cur.scores.sound, '#ffd35c'], ['완성도', cur.scores.polish, '#22e4ff']];
        for (var si = 0; si < 4; si++) {
          var ox = (si % 2 ? 1 : -1) * 58 * sc, oy = (si < 2 ? -1 : 1) * 20 * sc - 8 * sc;
          softDrawChip(ox, oy, items[si][0] + ' ' + items[si][1].toFixed(1), items[si][2], sc, 1);
        }
        ctx.font = '900 ' + Math.round(20 * sc) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(8,12,24,.85)';
        var starTxt = '★ ' + cur.stars.toFixed(1);
        ctx.strokeText(starTxt, 0, -48 * sc); ctx.fillStyle = cur.hit ? '#ffe066' : '#9fe8ff'; ctx.fillText(starTxt, 0, -48 * sc);
        if (cur.hit) {
          ctx.font = '900 ' + Math.round(13 * sc) + 'px Pretendard, sans-serif';
          var hitTxt = '🏆 히트작!'; var hw = ctx.measureText(hitTxt).width + 16 * sc;
          ctx.fillStyle = 'rgba(255,196,54,.96)'; roundRect(-hw / 2, 34 * sc, hw, 22 * sc, 11 * sc); ctx.fill();
          ctx.strokeStyle = '#7a3f00'; ctx.lineWidth = 1.5; roundRect(-hw / 2, 34 * sc, hw, 22 * sc, 11 * sc); ctx.stroke();
          ctx.fillStyle = '#3a1c00'; ctx.fillText(hitTxt, 0, 45 * sc);
        }
        ctx.restore();
      }
    } catch (e) {
      if (diag.errors.length < 12) diag.errors.push('projfx:' + String(e && e.message || e).slice(0, 120));
    }
  }
  var devMarbles = [];

  function soft8TypeOf(def) { return (def && SOFT8_ROOM[def.spr]) || null; }
  function isSoftDef(def) { return !!(def && SOFT8_ROOM[def.spr]); }
  function isSeatStaffKind(kind) { return kind === 'worker' || kind === 'engineer'; }
  function newSeatState() { return { st: 'empty', uid: null, kind: null, t: 0, flash: 0 }; }
  function ensureSeats(r) {
    if (!r) return null;
    if (!r.seats || !r.seats.length) r.seats = [];
    while (r.seats.length < SOFT_SEATS) r.seats.push(newSeatState());
    if (r.seats.length > SOFT_SEATS) r.seats.length = SOFT_SEATS;
    for (var i = 0; i < r.seats.length; i++) {
      var s = r.seats[i];
      if (!s || typeof s !== 'object') { r.seats[i] = newSeatState(); s = r.seats[i]; }
      if (s.st !== 'reserved' && s.st !== 'seated') s.st = 'empty';
      if (s.st === 'empty') { s.uid = null; s.kind = null; s.t = 0; s.flash = 0; }
      if (s.t === undefined || !isFinite(s.t)) s.t = s.st === 'seated' ? 1 : 0;
      if (s.flash === undefined || !isFinite(s.flash)) s.flash = 0;
    }
    return r.seats;
  }
  function softRoomSeats(r) { return (r && r.seats) ? r.seats : ensureSeats(r); }
  function softSeatedCount(r) { var n = 0, st = softRoomSeats(r); for (var i = 0; i < st.length; i++) if (st[i].st === 'seated') n++; return n; }
  function softReservedCount(r) { var n = 0, st = softRoomSeats(r); for (var i = 0; i < st.length; i++) if (st[i].st === 'reserved') n++; return n; }
  function softSeatOpen(r) { var st = softRoomSeats(r); for (var i = 0; i < st.length; i++) if (st[i].st === 'empty') return i; return -1; }
  function softSeatFull(r) { var st = softRoomSeats(r); for (var i = 0; i < st.length; i++) if (st[i].st === 'empty') return false; return true; }
  function softSeatMul(r) { return SEAT_MUL[clamp(softSeatedCount(r), 0, SOFT_SEATS)]; }
  function softSeatGainTxt(r) { var n = clamp(softSeatedCount(r)+softReservedCount(r), 0, SOFT_SEATS - 1); return SEAT_GAIN_TXT[n]; }
  function seatGainShort(n) { return SEAT_GAIN_TXT[clamp(n, 0, SOFT_SEATS - 1)].replace('지금 ', ''); }
  function softStaffByUid(z, uid) {
    if (!uid) return null;
    for (var i = 0; i < z.staff.length; i++) if (z.staff[i].uid === uid) return z.staff[i];
    return null;
  }
  /* 자리 pivot local(lx,lz) → 월드 타일 좌표(방 중심 기준) — 베이크 카메라(px)와 그리기 배율(sw=tileW*1.7)에서 유도 */
  function softSeatWorldPos(r, idx) {
    var def = roomDef(SOFT_ZONE, r); var type = soft8TypeOf(def);
    var rm = (SOFT8 && SOFT8.rooms && type) ? SOFT8.rooms[type] : null;
    var cx = r.bx + 1, cz = r.by + 1;
    if (!rm || !rm.seats || !rm.seats[idx]) return { x: cx, y: cz };
    var pxb = rm.px || 98;
    var A = 1.7 * pxb / 144, B = 1.7 * pxb * 0.5 / (144 * SEL);
    var lx = rm.seats[idx][0], lz = rm.seats[idx][1];
    return { x: cx + A * lx + B * lz, y: cz - A * lx + B * lz };
  }
  function softSeatClear(seat) { seat.st = 'empty'; seat.uid = null; seat.kind = null; seat.role = null; seat.t = 0; seat.flash = 0; }
  /* 기존 고용 직원(작업자·엔지니어)을 빈 자리에 순서대로 자동 배정 — 세이브 호환/일반 고용 통합. 최대 슬롯 초과분은 유실 없이 대기. */
  function autoSeatSoft(zi, z) {
    if (zi !== SOFT_ZONE || !z || !z.rooms || !z.unlocked) return 0;
    var used = {}, rooms = routeOf(z), k, i, j, st;
    for (k = 0; k < rooms.length; k++) {
      if (!isSoftDef(roomDef(zi, rooms[k]))) continue;
      st = ensureSeats(rooms[k]);
      for (i = 0; i < st.length; i++) if (st[i].st !== 'empty' && st[i].uid) used[st[i].uid] = 1;
    }
    var n = 0;
    for (k = 0; k < rooms.length; k++) {
      var r = rooms[k]; if (!isSoftDef(roomDef(zi, r))) continue;
      st = ensureSeats(r);
      for (i = 0; i < st.length; i++) {
        if (st[i].st !== 'empty') continue;
        for (j = 0; j < z.staff.length; j++) {
          var s = z.staff[j];
          if (!s || used[s.uid] || !isSeatStaffKind(s.kind)) continue;
          st[i].st = 'reserved'; st[i].uid = s.uid; st[i].kind = s.kind; st[i].t = 0; st[i].flash = 0;
          s.state = 'seatwalk'; s.roomUid = null; s.patrolRoom = null;
          var dd = roomDoor(r); s.x = dd.cx + 0.5; s.y = dd.cy + 0.5; s.vx = 0; s.vy = 0;
          used[s.uid] = 1; n++; break;
        }
      }
    }
    return n;
  }
  /* 착석 진행/유지 — reserved(걸어오는 중) → seated(착석·모니터 ON) · 유령 자리 정리 */
  function tickSeats(zi, z, dt) {
    if (zi !== SOFT_ZONE || !z || !z.rooms) return;
    /* M6.9.16 회의/방문 중 직원은 자리 로직에서 제외(걷는 중 자리 강제 복귀 방지) */
    var inMeeting = {};
    if (z.meeting && z.meeting.active) for (var mi = 0; mi < (z.meeting.crew || []).length; mi++) inMeeting[z.meeting.crew[mi]] = 1;
    for (var k = 0; k < z.rooms.length; k++) {
      var r = z.rooms[k]; var def = roomDef(zi, r); if (!isSoftDef(def)) continue;
      var st = ensureSeats(r);
      for (var i = 0; i < st.length; i++) {
        var seat = st[i];
        if (seat.st === 'reserved' && seat.uid && inMeeting[seat.uid]) { softSeatClear(seat); continue; }  /* 회의 참석 자리 해제 유지 */
        if (seat.st === 'reserved') {
          var s = softStaffByUid(z, seat.uid);
          if (!s) { softSeatClear(seat); continue; }
          seat.t = clamp((seat.t || 0) + dt / SEAT_WALK_T, 0, 1);
          var dd = roomDoor(r);
          var p0x = dd.cx + 0.5, p0y = dd.cy + 0.5, pw = softSeatWorldPos(r, i);
          var e = seat.t * seat.t * (3 - 2 * seat.t);
          s.state = 'seatwalk'; s.roomUid = null; s.patrolRoom = null; s.seatT = seat.t;
          var nx = p0x + (pw.x - p0x) * e, ny = p0y + (pw.y - p0y) * e;
          s.vx = nx - s.x; s.vy = ny - s.y;
          s.x = nx; s.y = ny; s.animT += dt;
          if (seat.t >= 1) {
            seat.st = 'seated'; seat.t = 1; seat.flash = 1;
            s.state = 'seated'; s.x = pw.x; s.y = pw.y; s.vx = 0; s.vy = 0;
            var before = softSeatedCount(r) - 1;
            var gainTx = seatGainShort(before);
            var fullNow = softSeatFull(r);
            addFloatAt(pw.x, pw.y - 0.15, '⚡ 처리 속도 ' + gainTx, '#9fe8ff', zi, 1900);
            r._fxAt = nowMs(); r._fxLabel = '⚡ 처리 속도 ' + gainTx + (fullNow ? ' · 🤝 팀워크 +10%' : ''); r._fxColor = '#9fe8ff';
            seatFxAt[r.uid] = nowMs();
            sfx('upgrade');
            if (state.cur === zi) toast('⚡ ' + def.name + ' 처리 속도 ' + gainTx + '!' + (fullNow ? ' 🤝 팀워크 +10% 보너스!' : ''));
          }
        } else if (seat.st === 'seated') {
          var s2 = softStaffByUid(z, seat.uid);
          if (!s2 || !isSeatStaffKind(s2.kind)) { softSeatClear(seat); continue; }
          var pp = softSeatWorldPos(r, i);
          s2.state = 'seated'; s2.roomUid = null; s2.patrolRoom = null; s2.x = pp.x; s2.y = pp.y; s2.vx = 0; s2.vy = 0;
          if (seat.flash > 0) seat.flash = Math.max(0, seat.flash - dt / SEAT_POWER_FLASH);
        }
      }
    }
    /* M6.9.16 — 회의 참석자(모임 상태)는 자동 재배정 대상에서 제외 */
    var mblock = {};
    if (z.meeting && z.meeting.active) for (var mj = 0; mj < (z.meeting.crew || []).length; mj++) mblock[z.meeting.crew[mj]] = 1;
    var savedSkip = mblock;
    var nAuto = (function () {
      var used = {}, rooms = routeOf(z), k, i, j, st, n = 0;
      for (k = 0; k < rooms.length; k++) {
        if (!isSoftDef(roomDef(zi, rooms[k]))) continue;
        st = ensureSeats(rooms[k]);
        for (i = 0; i < st.length; i++) if (st[i].st !== 'empty' && st[i].uid) used[st[i].uid] = 1;
      }
      for (k = 0; k < rooms.length; k++) {
        var r = rooms[k]; if (!isSoftDef(roomDef(zi, r))) continue;
        st = ensureSeats(r);
        for (i = 0; i < st.length; i++) {
          if (st[i].st !== 'empty') continue;
          for (j = 0; j < z.staff.length; j++) {
            var s = z.staff[j];
            if (!s || used[s.uid] || !isSeatStaffKind(s.kind)) continue;
            if (savedSkip[s.uid] || s.state === 'toMeeting' || s.state === 'toDesk' || s.state === 'toSide' || s.state === 'meeting') continue;
            st[i].st = 'reserved'; st[i].uid = s.uid; st[i].kind = s.kind; st[i].t = 0; st[i].flash = 0;
            s.state = 'seatwalk'; s.roomUid = null; s.patrolRoom = null;
            var dd = roomDoor(r); s.x = dd.cx + 0.5; s.y = dd.cy + 0.5; s.vx = 0; s.vy = 0;
            used[s.uid] = 1; n++; break;
          }
        }
      }
      return n;
    })();
    return nAuto;
  }
  /* M6.8.7 — 출고 직전 강약 연출: 트럭이 출고 준비(ready 0.55s)·출발(depart 1.85s)인 약 2.4초 동안
     서버실 LED·AI 연구실 학습 그래프·모든 소프트 화면이 살짝 더 선명하게 반짝인다(0..1 강도). 실시간 WebGL 0. */
  var SOFT_BOOST_WIN = 2.4;
  function softShipBoost(z) {
    var tr = z && z.truck; if (!tr) return 0;
    if (tr.st === 'ready') { var u = clamp((tr.t || 0) / TRUCK_READY_T, 0, 1); return 0.45 + 0.55 * u; }
    if (tr.st === 'depart') { var v = clamp(1 - (tr.t || 0) / TRUCK_DEPART_T, 0, 1); return clamp(v * 1.2, 0, 1); }
    return 0;
  }
  var softFrameInfo = null;
  var softHist = {};
  var softLastNow = 0;
  var freezeSim = false;

  function softPhase(r) {
    var s = String(r && r.uid || '') + '|' + (r ? r.bx : 0) + ',' + (r ? r.by : 0);
    var h = 2166136261;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; }
    return (h % 997) / 997;
  }
  function softTypingState(def, r, tSec) {
    var a = def && SOFT_ANIM[def.spr];
    if (!a) return null;
    var ph = softPhase(r);
    var spd = a.spd * (0.9 + (r.lv || 1) * 0.06);
    var cyc = tSec / 3.6 + ph * 4.7;
    var k = Math.floor(cyc), u = cyc - k;
    var pause = (k % 5 === 3) && (u < 0.46);          /* 가끔 손을 멈추고 모니터를 응시하며 생각 */
    var beat = tSec * spd + ph * 23.0;
    var step = Math.floor(beat);
    var fi = pause ? 0 : a.seq[step % a.seq.length];
    return { fi: fi, typing: !pause, pause: pause, beat: beat, step: step, hit: beat - step, ph: ph };
  }
  function softSceneOf(def, r, tSec) {
    var sc = SOFT_SCENES[def.spr] || SOFT_SCENES.soft_pc;
    var sub = SOFT_SUB_SCENES[def.spr] || SOFT_SUB_SCENES.soft_pc;
    var ph = softPhase(r);
    var mi = Math.floor(tSec / 4.4 + ph * 3.0 + (r.bx + r.by) * 0.13) % sc.length;
    if (mi < 0) mi += sc.length;
    return { main: sc[mi], sub: sub[mi], idx: mi };
  }
  function softBubbleState(def, r, tSec) {
    var ord = Math.max(1, Math.round(Number(r.order) || 1));
    if (ord > 4) return null;                         /* 과밀 방지 — 구역 내 앞 4개 공정실만 말풍선 */
    var slot = (ord - 1) % 4;
    var u = ((tSec % SOFT_BUBBLE_PERIOD) + SOFT_BUBBLE_PERIOD) % SOFT_BUBBLE_PERIOD;
    var t0 = slot * SOFT_BUBBLE_SLOT;
    if (u < t0 || u >= t0 + SOFT_BUBBLE_DUR) return null;
    var icons = SOFT_BUBBLES[def.spr] || SOFT_BUBBLES.soft_pc;
    var cyc = Math.floor(tSec / SOFT_BUBBLE_PERIOD);
    var idx = (cyc * 3 + ord * 2 + slot) % icons.length;
    if (idx < 0) idx += icons.length;
    var kk = (u - t0) / SOFT_BUBBLE_DUR;
    var pop = kk < 0.18 ? (kk / 0.18) : (kk > 0.82 ? Math.max(0, (1 - kk) / 0.18) : 1);
    return { icon: icons[idx], u: kk, pop: pop, slot: slot };
  }
  function softQuadPoints(q, T) {
    var out = [];
    for (var i = 0; i < q.length; i++) out.push({ x: T.left + q[i][0] * T.k, y: T.top + q[i][1] * T.k });
    return out;
  }
  function softRr(x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath();
  }
  function softH1(a, b, c) { var h = (a * 374761393 + b * 668265263 + (c || 0) * 1274126177) | 0; h = (h ^ (h >>> 13)) * 1103515245 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
  /* 화면 사각형(캔버스 4점) → 유닛 공간(0..100 × 0..100) 아핀 변환 + 클립 */
  function softScreenSetup(pts) {
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(pts[0].x, pts[0].y);
    for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y);
    ctx.closePath(); ctx.clip();
    var ax = (pts[1].x - pts[0].x) / 100, ay = (pts[1].y - pts[0].y) / 100;
    var bx = (pts[3].x - pts[0].x) / 100, by = (pts[3].y - pts[0].y) / 100;
    ctx.transform(ax, ay, bx, by, pts[0].x, pts[0].y);
  }
  function softBg() {
    var g = ctx.createLinearGradient(0, 0, 0, 100);
    g.addColorStop(0, '#0b2244'); g.addColorStop(0.55, '#071a34'); g.addColorStop(1, '#04101f');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 100, 100);
    ctx.fillStyle = 'rgba(140,190,255,.16)'; ctx.fillRect(0, 0, 100, 8);
    ctx.fillStyle = '#ff6b6b'; ctx.beginPath(); ctx.arc(4, 4, 1.5, 0, 6.283); ctx.fill();
    ctx.fillStyle = '#ffd35c'; ctx.beginPath(); ctx.arc(9, 4, 1.5, 0, 6.283); ctx.fill();
    ctx.fillStyle = '#4fe08a'; ctx.beginPath(); ctx.arc(14, 4, 1.5, 0, 6.283); ctx.fill();
  }
  /* ── 코드 에디터: 흐르는 컬러 코드 라인 + 활성 줄 + 깜빡이는 커서 ── */
  function softSceneCode(tSec, ph, st) {
    softBg();
    ctx.fillStyle = 'rgba(8,18,36,.85)'; ctx.fillRect(0, 8, 9, 92);
    ctx.fillStyle = 'rgba(140,180,240,.35)';
    for (var n = 0; n < 10; n++) ctx.fillRect(6, 12 + n * 9, 1.6, 1.6);
    var scroll = (st && st.typing) ? (tSec * 1.9 + ph * 31) : (tSec * 0.35 + ph * 31);
    var base = Math.floor(scroll), frac = scroll - base;
    var lineH = 8.6, y0 = 9.4 - frac * lineH;
    var cols = ['#22e4ff', '#39e07a', '#ffd35c', '#ff6bd6', '#cfe4ff', '#5a9bff'];
    for (var i = -1; i < 11; i++) {
      var ln = base + i; if (ln < 0) continue;
      var yy = y0 + (i + 1) * lineH;
      var indent = 11 + Math.floor(softH1(ln, 3, 1) * 3) * 4;
      var act = (i === 6);
      if (act) { ctx.fillStyle = 'rgba(90,170,255,.16)'; ctx.fillRect(9, yy - 0.8, 79, lineH - 1); }
      var x = indent, segs = 2 + Math.floor(softH1(ln, 5, 2) * 3);
      for (var s = 0; s < segs && x < 86; s++) {
        var w = 6 + softH1(ln, s, 7) * 17;
        if (x + w > 87) w = 87 - x;
        var ci = Math.floor(softH1(ln, s, 11) * cols.length);
        ctx.fillStyle = (s === 0 && ln % 2 === 0) ? '#ff6bd6' : cols[ci];
        softRr(x, yy + 1.4, w, 4.2, 1.6); ctx.fill();
        x += w + 3.2;
      }
      if (act) {
        var blinkOn = (st && st.typing) ? true : (Math.floor(tSec * 2) % 2 === 0);
        if (blinkOn) { ctx.fillStyle = '#eafcff'; ctx.fillRect(Math.min(85, x + 0.6), yy + 1.1, 2.4, 5.0); }
      }
    }
    ctx.fillStyle = 'rgba(140,190,255,.13)'; ctx.fillRect(90, 10, 8, 86);
    for (var m = 0; m < 9; m++) {
      ctx.fillStyle = m % 3 ? 'rgba(160,220,255,.5)' : 'rgba(255,150,220,.55)';
      ctx.fillRect(91, 12 + m * 9.3, 6, 2.4);
    }
  }
  /* ── 앱 UI 와이어프레임: 휴대폰 목업 · 리스트 · 토글 · 스피너 ── */
  function softSceneUi(tSec, ph, st) {
    softBg();
    ctx.strokeStyle = 'rgba(150,215,255,.9)'; ctx.lineWidth = 1.6;
    softRr(7, 12, 40, 77, 6); ctx.stroke();
    ctx.fillStyle = 'rgba(34,228,255,.22)'; softRr(9, 14, 36, 13, 4); ctx.fill();
    ctx.fillStyle = '#22e4ff'; softRr(12, 18, 16, 4.4, 2); ctx.fill();
    for (var i = 0; i < 4; i++) {
      var yy = 32 + i * 11;
      ctx.fillStyle = 'rgba(180,220,255,.16)'; softRr(11, yy, 32, 8.4, 2.4); ctx.fill();
      ctx.fillStyle = i % 2 ? '#39e07a' : '#5a9bff'; softRr(13, yy + 2.4, 10 + (i % 3) * 3, 3.4, 1.6); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.45)'; ctx.beginPath(); ctx.arc(39, yy + 4.2, 1.6, 0, 6.283); ctx.fill();
    }
    for (var n = 0; n < 4; n++) { ctx.fillStyle = n === 0 ? '#22e4ff' : 'rgba(160,200,240,.45)'; ctx.beginPath(); ctx.arc(16 + n * 9, 82.5, 1.9, 0, 6.283); ctx.fill(); }
    for (var t = 0; t < 3; t++) {
      var ty = 15 + t * 14, on = ((Math.floor(tSec * 1.2 + ph * 5 + t) % 3) === 0);
      ctx.fillStyle = 'rgba(180,220,255,.18)'; softRr(56, ty, 34, 9, 4.5); ctx.fill();
      ctx.fillStyle = on ? '#39e07a' : 'rgba(150,180,220,.5)'; softRr(on ? 78 : 58, ty + 1.5, 10, 6, 3); ctx.fill();
      ctx.fillStyle = 'rgba(200,230,255,.55)'; softRr(60, ty + 3, 12, 3, 1.5); ctx.fill();
    }
    var a0 = tSec * 5.2 + ph * 6;
    ctx.strokeStyle = '#ffd35c'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.arc(64, 66, 7.5, a0, a0 + 4.2); ctx.stroke();
    ctx.fillStyle = 'rgba(200,230,255,.5)'; softRr(76, 62, 16, 3.4, 1.6); ctx.fill(); softRr(76, 68, 11, 3.4, 1.6); ctx.fill();
    var sw = ['#22e4ff', '#39e07a', '#ffd35c', '#ff6bd6', '#5a9bff'];
    for (var c = 0; c < 5; c++) { ctx.fillStyle = sw[(c + Math.floor(tSec * 1.5 + ph * 3) + 25) % 5]; softRr(58 + c * 7, 80, 5, 5, 1.5); ctx.fill(); }
  }
  /* ── 빌드/테스트/배포 진행 바 + OK 스탬프 ── */
  function softSceneBuild(tSec, ph, st) {
    softBg();
    var rows = ['BUILD', 'TEST', 'DEPLOY'];
    var cols = ['#22e4ff', '#39e07a', '#ffd35c'];
    for (var i = 0; i < 3; i++) {
      var yy = 17 + i * 27;
      ctx.fillStyle = cols[i]; ctx.font = '900 10px "JetBrains Mono", monospace'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      ctx.fillText(rows[i], 7, yy);
      var p = ((tSec * (0.34 + i * 0.05) + ph * 2.1 + i * 0.29) % 1 + 1) % 1;
      ctx.fillStyle = 'rgba(150,190,240,.18)'; softRr(7, yy + 7, 86, 8, 4); ctx.fill();
      ctx.fillStyle = cols[i]; softRr(7, yy + 7, Math.max(4, 86 * p), 8, 4); ctx.fill();
      ctx.fillStyle = 'rgba(8,18,36,.55)';
      for (var sg = 1; sg < 8; sg++) ctx.fillRect(7 + sg * 10.75 - 0.5, yy + 8, 1, 6);
      if (p > 0.86) {
        ctx.fillStyle = '#eafcff'; ctx.font = '900 11px Pretendard, sans-serif'; ctx.textAlign = 'right';
        ctx.fillText('✓ OK', 93, yy + 12);
      } else {
        ctx.fillStyle = 'rgba(200,230,255,.65)'; ctx.font = '900 9px "JetBrains Mono", monospace'; ctx.textAlign = 'right';
        ctx.fillText(Math.round(p * 100) + '%', 93, yy + 12);
      }
    }
  }
  /* ── 터미널 로그: 흐르는 로그 라인 + 프롬프트 + 블록 커서 ── */
  function softSceneTerm(tSec, ph, st) {
    ctx.fillStyle = '#03140f'; ctx.fillRect(0, 0, 100, 100);
    var g = ctx.createLinearGradient(0, 0, 0, 100); g.addColorStop(0, 'rgba(10,60,40,.5)'); g.addColorStop(1, 'rgba(2,10,8,.2)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 100, 100);
    ctx.fillStyle = 'rgba(120,255,180,.14)'; ctx.fillRect(0, 0, 100, 8);
    ctx.fillStyle = '#39e07a'; ctx.font = '900 7px "JetBrains Mono", monospace'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillText('~/soft-dev — bash', 4, 4);
    var scroll = (st && st.typing) ? (tSec * 2.6 + ph * 13) : (tSec * 0.4 + ph * 13);
    var base = Math.floor(scroll), frac = scroll - base;
    var lineH = 9.4, y0 = 9 - frac * lineH;
    var cmds = ['$ npm run build', '$ git push origin main', '> vite build --watch', '$ pytest -q', '$ deploy --prod'];
    for (var i = -1; i < 11; i++) {
      var ln = base + i; if (ln < 0) continue;
      var yy = y0 + (i + 1) * lineH;
      var kind = softH1(ln, 4, 3);
      if (kind > 0.72) {
        ctx.fillStyle = '#7dffb0'; ctx.fillText(cmds[ln % cmds.length], 4, yy + 4);
      } else if (kind < 0.12) {
        ctx.fillStyle = '#ffd35c'; softRr(4, yy + 1.6, 4, 4, 1); ctx.fill();
        ctx.fillStyle = '#ffb64a'; softRr(11, yy + 2, 34 + softH1(ln, 1, 9) * 24, 3.4, 1.4); ctx.fill();
      } else if (kind < 0.24) {
        ctx.fillStyle = '#ff8a8a'; softRr(4, yy + 1.6, 3.4, 4, 1); ctx.fill();
        ctx.fillStyle = '#ff9f9f'; softRr(10, yy + 2, 26 + softH1(ln, 2, 5) * 30, 3.4, 1.4); ctx.fill();
      } else {
        ctx.fillStyle = kind > 0.46 ? '#39e07a' : '#22e4ff';
        softRr(4, yy + 2, 8, 3.4, 1.4); ctx.fill();
        ctx.fillStyle = 'rgba(190,255,225,.62)';
        softRr(15, yy + 2, 24 + softH1(ln, 3, 8) * 40, 3.4, 1.4); ctx.fill();
        if (softH1(ln, 6, 2) > 0.5) { ctx.fillStyle = 'rgba(140,220,255,.45)'; softRr(64, yy + 2, 14 + softH1(ln, 8, 1) * 16, 3.4, 1.4); ctx.fill(); }
      }
    }
    var by = 90;
    ctx.fillStyle = 'rgba(3,20,15,.92)'; ctx.fillRect(0, by - 4, 100, 14);
    ctx.fillStyle = '#39e07a'; ctx.font = '900 8px "JetBrains Mono", monospace'; ctx.fillText('$', 4, by + 3);
    var tw = 6 + softH1(Math.floor(tSec * 2.4), 5, 1) * 13;
    ctx.fillStyle = '#bfffd8'; softRr(11, by, tw, 4.2, 1.6); ctx.fill();
    if ((st && st.typing) || Math.floor(tSec * 2) % 2 === 0) { ctx.fillStyle = '#7dffb0'; ctx.fillRect(11 + tw + 1.5, by - 0.6, 2.6, 5.6); }
  }
  /* ── 네트워크 토폴로지: 노드 7 · 링크 10 · 흐르는 패킷 ── */
  function softSceneNet(tSec, ph) {
    softBg();
    var nodes = [[18, 24], [48, 16], [80, 26], [30, 62], [62, 58], [84, 78], [16, 82]];
    var edges = [[0, 1], [1, 2], [0, 3], [1, 4], [2, 4], [3, 4], [3, 6], [4, 5], [4, 6], [2, 5]];
    ctx.lineWidth = 1.2;
    for (var e = 0; e < edges.length; e++) {
      var a = nodes[edges[e][0]], b = nodes[edges[e][1]];
      ctx.strokeStyle = 'rgba(120,200,255,.42)';
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      var u = (tSec * (0.6 + (e % 3) * 0.22) + e * 0.37 + ph * 3) % 1;
      ctx.fillStyle = e % 2 ? '#39e07a' : '#ffd35c';
      ctx.beginPath(); ctx.arc(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 1.9, 0, 6.283); ctx.fill();
    }
    for (var n = 0; n < nodes.length; n++) {
      var p = nodes[n]; var pulse = 0.75 + 0.25 * Math.sin(tSec * 3.2 + n * 1.7 + ph * 6);
      var col = n === 1 ? '#ff6bd6' : (n === 4 ? '#22e4ff' : '#5a9bff');
      ctx.globalAlpha = 0.35 * pulse; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(p[0], p[1], 8.5, 0, 6.283); ctx.fill();
      ctx.globalAlpha = 1; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(p[0], p[1], 4.2, 0, 6.283); ctx.fill();
      ctx.fillStyle = '#eaf6ff'; ctx.beginPath(); ctx.arc(p[0], p[1], 1.7, 0, 6.283); ctx.fill();
    }
    ctx.fillStyle = 'rgba(190,230,255,.75)'; ctx.font = '900 7px "JetBrains Mono", monospace'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillText('NET · 7 nodes · 10 links', 4, 94);
  }
  /* ── AI 학습 그래프: 하강 손실 곡선 + 상승 정확도 + EPOCH (M6.8.7: boost>0 출고 직전 강약 연출) ── */
  function softSceneTrain(tSec, ph, boost, bp) {
    boost = boost || 0; bp = bp || 0;
    softBg();
    ctx.strokeStyle = 'rgba(120,170,240,.16)'; ctx.lineWidth = 0.8;
    for (var gx = 12; gx <= 92; gx += 16) { ctx.beginPath(); ctx.moveTo(gx, 16); ctx.lineTo(gx, 86); ctx.stroke(); }
    for (var gy = 16; gy <= 86; gy += 14) { ctx.beginPath(); ctx.moveTo(12, gy); ctx.lineTo(92, gy); ctx.stroke(); }
    ctx.strokeStyle = 'rgba(190,225,255,.75)'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(12, 16); ctx.lineTo(12, 86); ctx.lineTo(92, 86); ctx.stroke();
    ctx.fillStyle = '#ff6bd6'; ctx.font = '900 8px "JetBrains Mono", monospace'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillText('LOSS', 15, 21);
    ctx.fillStyle = '#22e4ff'; ctx.fillText('ACC', 42, 21);
    var prog = ((tSec * 0.11 + ph * 0.8) % 1 + 1) % 1;
    var N = 40, i;
    for (var pass = 0; pass < 2; pass++) {
      ctx.strokeStyle = pass ? '#22e4ff' : '#ff6bd6';
      ctx.lineWidth = 2.2; ctx.beginPath();
      var hx = 12, hy = 86;
      for (i = 0; i <= N; i++) {
        var u = i / N;
        var x = 12 + 78 * u;
        var y;
        if (pass === 0) y = 22 + 56 * Math.exp(-3.4 * u) + 5 * Math.sin(u * 21 + ph * 9) * (1 - u * 0.6);
        else y = 80 - 56 * (1 - Math.exp(-2.6 * u)) + 3.2 * Math.sin(u * 17 + ph * 5) * (1 - u * 0.5);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        if (u <= prog) { hx = x; hy = y; }
      }
      ctx.stroke();
      if (boost > 0.02) {
        /* M6.8.7 강약 연출 — 학습 곡선이 더 굵고 선명하게 반짝 */
        ctx.globalAlpha = 0.22 + 0.40 * boost * bp;
        ctx.strokeStyle = pass ? '#aef6ff' : '#ffb0ea';
        ctx.lineWidth = 3.0 + 1.0 * boost * bp;
        ctx.stroke();
        ctx.globalAlpha = 1;
      }
      ctx.fillStyle = pass ? '#8ff4ff' : '#ffb4ee'; ctx.beginPath(); ctx.arc(hx, hy, 2.6 + (boost > 0.02 ? 1.5 * boost * bp : 0), 0, 6.283); ctx.fill();
    }
    ctx.fillStyle = 'rgba(190,230,255,.8)'; ctx.font = '900 8px "JetBrains Mono", monospace'; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
    ctx.fillText('EPOCH ' + Math.floor(prog * 120 + 1), 92, 94);
  }
  /* ── 뉴럴네트워크: 4-4-3-2 레이어 노드 + 활성 펄스 (M6.8.7: boost>0 활성 펄스 강조) ── */
  function softSceneNeural(tSec, ph, boost, bp) {
    boost = boost || 0; bp = bp || 0;
    softBg();
    var layers = [[26, 50, 74], [20, 42, 62, 82], [34, 54, 74], [40, 66]];
    var lx = [16, 42, 68, 90];
    for (var l = 0; l < layers.length - 1; l++) {
      for (var a = 0; a < layers[l].length; a++) for (var b = 0; b < layers[l + 1].length; b++) {
        var ax = lx[l], ay = layers[l][a], bx = lx[l + 1], by = layers[l + 1][b];
        ctx.strokeStyle = 'rgba(130,200,255,.18)'; ctx.lineWidth = 0.8;
        ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
        if (softH1(l, a * 7 + b, 3) > 0.72) {
          var u = (tSec * 0.9 + softH1(l, a + b, 5) + ph * 2) % 1;
          ctx.fillStyle = (l % 2) ? '#ff6bd6' : '#22e4ff';
          ctx.beginPath(); ctx.arc(ax + (bx - ax) * u, ay + (by - ay) * u, 1.7, 0, 6.283); ctx.fill();
        }
      }
    }
    for (var L = 0; L < layers.length; L++) {
      for (var k = 0; k < layers[L].length; k++) {
        var yy = layers[L][k];
        var pulse = 0.65 + 0.35 * Math.sin(tSec * 4 + L * 1.1 + k * 0.8 + ph * 7);
        if (boost > 0.02) pulse = Math.min(1.6, pulse * (1 + 0.65 * boost * bp));
        ctx.globalAlpha = 0.35 * pulse; ctx.fillStyle = L === layers.length - 1 ? '#ffd35c' : '#22e4ff';
        ctx.beginPath(); ctx.arc(lx[L], yy, 6.5, 0, 6.283); ctx.fill(); ctx.globalAlpha = 1;
        ctx.fillStyle = L === layers.length - 1 ? '#ffe9a8' : '#bff4ff';
        ctx.beginPath(); ctx.arc(lx[L], yy, 3.1, 0, 6.283); ctx.fill();
      }
    }
    ctx.fillStyle = 'rgba(200,235,255,.85)'; ctx.font = '900 7px "JetBrains Mono", monospace'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillText('n.n · inference ' + Math.round((0.5 + 0.5 * Math.sin(tSec * 1.6 + ph)) * 100) + '%', 4, 94);
  }
  /* ── 데이터 매트릭스: 떨어지는 코드 열 ── */
  function softSceneMatrix(tSec, ph) {
    ctx.fillStyle = '#050a18'; ctx.fillRect(0, 0, 100, 100);
    var cols = 12;
    for (var c = 0; c < cols; c++) {
      var spd = 18 + softH1(c, 1, 7) * 34;
      var y = ((tSec * spd + c * 13.7 + ph * 60) % 120) - 20;
      var col = c % 3 === 0 ? '#ff6bd6' : (c % 3 === 1 ? '#22e4ff' : '#39e07a');
      for (var k = 0; k < 5; k++) {
        var yy = y - k * 7;
        if (yy < 6 || yy > 98) continue;
        ctx.globalAlpha = (5 - k) / 5 * 0.9; ctx.fillStyle = col;
        if (k === 0) { ctx.font = '900 8px "JetBrains Mono", monospace'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(String(Math.floor(softH1(c, k, Math.floor(tSec * 3)) * 10)), c * 8.3 + 4, yy); }
        else { softRr(c * 8.3 + 1.6, yy - 1.6, 5.2, 3.2, 1.2); ctx.fill(); }
      }
    }
    ctx.globalAlpha = 1;
  }
  /* ── 유리 화이트보드: 아키텍처 박스 + 흐르는 데이터 패킷 ── */
  function softSceneArch(tSec, ph) {
    ctx.fillStyle = 'rgba(8,26,52,.72)'; ctx.fillRect(0, 0, 100, 100);
    ctx.strokeStyle = 'rgba(120,200,255,.22)'; ctx.lineWidth = 1;
    for (var gx = 10; gx < 100; gx += 10) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, 100); ctx.stroke(); }
    for (var gy = 10; gy < 100; gy += 10) { ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(100, gy); ctx.stroke(); }
    var boxes = [[4, 10, 26, 22, '#22e4ff', 'APP'], [37, 10, 26, 22, '#39e07a', 'API'], [70, 10, 26, 22, '#ffd35c', 'DB'], [37, 64, 26, 22, '#ff6bd6', 'AI'], [70, 64, 26, 22, '#5a9bff', 'CDN']];
    var links = [[0, 1], [1, 2], [1, 3], [2, 4]];
    for (var l = 0; l < links.length; l++) {
      var a = boxes[links[l][0]], b = boxes[links[l][1]];
      var ax = a[0] + a[2] / 2, ay = a[1] + a[3] / 2, bx = b[0] + b[2] / 2, by = b[1] + b[3] / 2;
      ctx.strokeStyle = 'rgba(160,220,255,.65)'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
      var u = (tSec * 0.75 + l * 0.31 + ph * 2) % 1;
      ctx.fillStyle = '#eafcff'; ctx.beginPath(); ctx.arc(ax + (bx - ax) * u, ay + (by - ay) * u, 2.4, 0, 6.283); ctx.fill();
    }
    for (var i = 0; i < boxes.length; i++) {
      var bb = boxes[i];
      ctx.fillStyle = 'rgba(10,28,54,.85)'; softRr(bb[0], bb[1], bb[2], bb[3], 3); ctx.fill();
      ctx.strokeStyle = bb[4]; ctx.lineWidth = 1.8; softRr(bb[0], bb[1], bb[2], bb[3], 3); ctx.stroke();
      ctx.fillStyle = bb[4]; ctx.font = '900 9px "JetBrains Mono", monospace'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(bb[5], bb[0] + bb[2] / 2, bb[1] + bb[3] / 2);
    }
  }
  function softDrawScene(sceneId, tSec, ph, st, boost, bp) {
    if (sceneId === 'code') softSceneCode(tSec, ph, st);
    else if (sceneId === 'ui') softSceneUi(tSec, ph, st);
    else if (sceneId === 'build') softSceneBuild(tSec, ph, st);
    else if (sceneId === 'term') softSceneTerm(tSec, ph, st);
    else if (sceneId === 'net') softSceneNet(tSec, ph);
    else if (sceneId === 'train') softSceneTrain(tSec, ph, boost, bp);
    else if (sceneId === 'neural') softSceneNeural(tSec, ph, boost, bp);
    else if (sceneId === 'matrix') softSceneMatrix(tSec, ph);
    else softSceneArch(tSec, ph);
  }
  function softDrawBubble(x, y, bb, sc) {
    var pop = clamp(bb.pop, 0, 1);
    var bx = x + 12 * sc, by = y - 10 * sc;
    ctx.save();
    ctx.translate(bx, by); ctx.scale(0.7 + 0.3 * pop, 0.7 + 0.3 * pop);
    ctx.font = '900 ' + Math.round(9.5 * sc) + 'px Pretendard, sans-serif';
    var tw = Math.max(20 * sc, ctx.measureText(bb.icon).width + 10 * sc);
    ctx.globalAlpha = pop;
    ctx.fillStyle = 'rgba(10,20,40,.92)'; roundRect(-tw / 2, -9 * sc, tw, 17 * sc, 8 * sc); ctx.fill();
    ctx.strokeStyle = 'rgba(140,220,255,.9)'; ctx.lineWidth = 1.1; roundRect(-tw / 2 + 0.5, -9 * sc + 0.5, tw - 1, 17 * sc - 1, 8 * sc); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-3 * sc, 7.4 * sc); ctx.lineTo(0, 12.4 * sc); ctx.lineTo(3 * sc, 7.4 * sc); ctx.closePath();
    ctx.fillStyle = 'rgba(10,20,40,.92)'; ctx.fill();
    ctx.fillStyle = '#eafcff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(bb.icon, 0, 0.2);
    ctx.restore();
    ctx.globalAlpha = 1;
  }
  /* 소프트회사 공정실 위 Canvas 2D 오버레이 — 호출: drawRoom 의 3D 스프라이트 직후 */
  function drawSoftRoom(zi, z, r, def, cx, cy, sw, tSec, tileW, tileH) {
    if (zi !== SOFT_ZONE || !SOFT || !softReady || !softImg) return;
    var meta = SOFT.anchors && SOFT.anchors[def.spr]; if (!meta) return;
    try {
      var k = sw / (SOFT.designW || 144);
      var T = { left: cx - (SOFT.ax || 96) * k, top: cy - (SOFT.ay || 256) * k, k: k };
      var st = softTypingState(def, r, tSec);
      var ph = softPhase(r);
      var scene = softSceneOf(def, r, tSec);
      var sc = cam.ppu / 46;
      var boost = softShipBoost(z);
      var bp = boost > 0 ? (0.55 + 0.45 * Math.sin(tSec * 17 + ph * 9)) : 0;
      var flash = (st && st.typing && st.hit < 0.32) ? (1 - st.hit / 0.32) : 0;
      var info = { uid: r.uid, defId: r.defId, spr: def.spr, phase: +ph.toFixed(4), fi: st ? st.fi : -1,
                   typing: !!(st && st.typing), pause: !!(st && st.pause), step: st ? st.step : 0, hit: st ? +st.hit.toFixed(3) : 0,
                   boost: +boost.toFixed(3), boostPulse: +bp.toFixed(3),
                   sceneMain: scene.main, sceneMainName: SOFT_SCENE_NAME[scene.main] || scene.main,
                   sceneSub: scene.sub, sceneSubName: SOFT_SCENE_NAME[scene.sub] || scene.sub,
                   frameKey: st ? (st.fi === 0 ? def.spr : def.spr + '_' + st.fi) : def.spr,
                   bubble: false, bubbleIcon: null, screens: [] };
      var ids = ['board', 'main', 'sub'];
      for (var ii = 0; ii < ids.length; ii++) {
        var id = ids[ii]; var q = meta[id]; if (!q) continue;
        var pts = softQuadPoints(q, T);
        var r0 = pts[0], r1 = pts[1], r2 = pts[2], r3 = pts[3];
        var rect = { x0: Math.min(r0.x, r1.x, r2.x, r3.x), x1: Math.max(r0.x, r1.x, r2.x, r3.x),
                     y0: Math.min(r0.y, r1.y, r2.y, r3.y), y1: Math.max(r0.y, r1.y, r2.y, r3.y) };
        var sceneId = id === 'main' ? scene.main : (id === 'sub' ? scene.sub : 'arch');
        if (rect.x1 < -20 || rect.x0 > VW + 20 || rect.y1 < -20 || rect.y0 > VH + 20) continue;
        softScreenSetup(pts);
        softDrawScene(sceneId, tSec, ph, st, boost, bp);
        if (flash > 0) { ctx.fillStyle = 'rgba(170,240,255,' + (0.16 * flash).toFixed(3) + ')'; ctx.fillRect(0, 0, 100, 100); }
        if (boost > 0.02) {
          /* M6.8.7 출고 직전 강약 연출 — 화면이 살짝 더 선명하게 반짝(서버실 LED·AI 학습 그래프 강조) */
          var bw = (0.035 + 0.15 * boost * bp) * (def.spr === 'soft_pc' ? 0.7 : 1);
          ctx.fillStyle = 'rgba(190,245,255,' + bw.toFixed(3) + ')'; ctx.fillRect(0, 0, 100, 100);
          if (sceneId === 'term' || sceneId === 'net' || sceneId === 'build') {
            /* 서버 랙 LED 틱 — 상단 3개 인디케이터가 교대로 점멸 */
            var li = Math.floor(tSec * 14 + ph * 5) % 3;
            ctx.fillStyle = li === 0 ? '#7dffb0' : (li === 1 ? '#ffd35c' : '#ff6bd6');
            softRr(6 + li * 8, 1.4, 5.5, 3.2, 1.2); ctx.fill();
          }
        }
        ctx.fillStyle = 'rgba(0,0,0,.10)';
        for (var sl = 0; sl < 100; sl += 8) ctx.fillRect(0, sl, 100, 1.4);
        ctx.restore();
        softFxScreens++;
        info.screens.push({ id: id, scene: sceneId, sceneName: SOFT_SCENE_NAME[sceneId] || sceneId,
                            rect: { x0: +rect.x0.toFixed(1), y0: +rect.y0.toFixed(1), x1: +rect.x1.toFixed(1), y1: +rect.y1.toFixed(1) } });
      }
      /* 타이핑 '톡톡' 키 이펙트 */
      if (st && st.typing && meta.kbd) {
        var kp = meta.kbd[0];
        var kx = T.left + kp[0] * k, ky = T.top + kp[1] * k;
        var hand = st.step % 2;
        var hx = kx + (hand ? 1 : -1) * 5.5 * sc;
        if (st.hit < 0.45) {
          var u = st.hit / 0.45;
          ctx.globalAlpha = (1 - u) * 0.95;
          ctx.strokeStyle = '#bff2ff'; ctx.lineWidth = Math.max(1, 1.35 * sc);
          ctx.beginPath(); ctx.ellipse(hx, ky, (2.6 + 5.0 * u) * sc, (1.2 + 2.4 * u) * sc, 0, 0, 6.283); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(hx - 4 * sc, ky - (4 + 8 * u) * sc); ctx.lineTo(hx - 6.4 * sc, ky - (7 + 11 * u) * sc); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(hx + 4 * sc, ky - (4 + 8 * u) * sc); ctx.lineTo(hx + 6.4 * sc, ky - (7 + 11 * u) * sc); ctx.stroke();
          ctx.fillStyle = '#eafcff'; ctx.font = '900 ' + Math.round(8 * sc) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('톡', hx + (hand ? 3.5 : -3.5) * sc, ky - (12 + 9 * u) * sc);
          ctx.globalAlpha = 1;
        }
        softFxType++;
      }
      /* M6.8.7 출고 직전 강약 연출 — 서버실 LED·GPU 타워가 더 선명하게 트윙클 */
      if (boost > 0.02) {
        softFxBoost++;
        if (meta.main) {
          var mq = softQuadPoints(meta.main, T);
          for (var gi = 0; gi < 3; gi++) {
            var gu = 0.16 + gi * 0.34;
            var gpx = mq[0].x + (mq[1].x - mq[0].x) * gu + (mq[3].x - mq[0].x) * 0.06;
            var gpy = mq[0].y + (mq[1].y - mq[0].y) * gu + (mq[3].y - mq[0].y) * 0.06;
            var tw = 0.5 + 0.5 * Math.sin(tSec * (11 + gi * 2.3) + ph * 13 + gi * 1.7);
            var vis = tw * boost;
            if (vis < 0.30) continue;
            ctx.globalAlpha = Math.min(0.85, (vis - 0.30) * 1.8);
            var gl2 = (3.0 + 2.6 * vis) * sc;
            ctx.strokeStyle = '#eafcff'; ctx.lineWidth = Math.max(1, 1.0 * sc);
            ctx.beginPath(); ctx.moveTo(gpx - gl2, gpy); ctx.lineTo(gpx + gl2, gpy);
            ctx.moveTo(gpx, gpy - gl2); ctx.lineTo(gpx, gpy + gl2); ctx.stroke();
            ctx.fillStyle = '#bff4ff';
            ctx.beginPath(); ctx.arc(gpx, gpy, Math.max(1, 1.2 * sc), 0, 6.283); ctx.fill();
            ctx.globalAlpha = 1;
          }
        }
      }
      /* 생각 말풍선 (한 순간 구역 전체 최대 1개) */
      var bb = softBubbleState(def, r, tSec);
      if (bb && meta.head) {
        var hp = meta.head[0];
        var bx0 = T.left + hp[0] * k, by0 = T.top + hp[1] * k;
        softDrawBubble(bx0, by0, bb, sc);
        info.bubble = true; info.bubbleIcon = bb.icon;
        softFxBubble++;
      }
      var hist = softHist[r.uid] || (softHist[r.uid] = { frames: {}, scenes: {}, bubbles: {}, drawn: 0 });
      hist.frames[info.frameKey] = 1; hist.scenes[info.sceneMain] = 1; hist.scenes[info.sceneSub] = 1;
      if (info.bubble) hist.bubbles[info.bubbleIcon] = 1;
      hist.drawn++;
      if (softFrameInfo && softFrameInfo.rooms) softFrameInfo.rooms.push(info);
    } catch (e) {
      try { ctx.globalAlpha = 1; } catch (e2) {}
      if (diag.errors.length < 12) diag.errors.push('soft:' + String(e && e.message || e).slice(0, 120));
    }
  }

  /* =========================================================================
   * 8c) M6.8.8 소프트회사 3석 책상 렌더 — 베이스 + 자리별(빈자리 OFF / 착석 타이핑·모니터 ON)
   *   · 셀(192×320)을 베이스와 자리 모두 같은 프레임(frame px·uc)으로 베이크 → 같은 (cx, cy, sw)에 겹쳐 그리면 정렬.
   *   · 자리 i 는 자리0 셀을 x 방향으로 (seat[lx]-seat0[lx])*px 만큼 시프트해 그린다(local x = 화면 오른쪽 1:1).
   *   · 빈자리/출근 중 → 꺼진 모니터 셀(off) · 코드/생산 오버레이 0. 착석 → 타이핑 4프레임 + 메인/서브 모니터 ON.
   *   · M6.8.7 출고 직전 강약 연출(softShipBoost: ready+depart 2.4초)은 그대로(상시 점등 없음).
   * ========================================================================= */
  function soft8SeatTyping(def, r, i, tSec) {
    var a = def && SOFT_ANIM[def.spr]; if (!a) return null;
    var ss = String(r && r.uid || '') + '#' + i; var h = 2166136261;
    for (var q = 0; q < ss.length; q++) { h ^= ss.charCodeAt(q); h = (h * 16777619) >>> 0; }
    var ph = (h % 997) / 997;
    var spd = a.spd * (0.9 + (r.lv || 1) * 0.06);
    var cyc = tSec / 3.6 + ph * 4.7;
    var k = Math.floor(cyc), u = cyc - k;
    var pause = (k % 5 === 3) && (u < 0.46);
    var beat = tSec * spd + ph * 23.0;
    var step = Math.floor(beat);
    var fi = pause ? 0 : a.seq[step % a.seq.length];
    return { fi: fi, typing: !pause, pause: pause, beat: beat, step: step, hit: beat - step, ph: ph };
  }
  function soft8ShiftPx(rm, i) {
    var seats = (rm && rm.seats) || [];
    if (!seats[i] || !seats[0]) return 0;
    return (seats[i][0] - seats[0][0]) * (rm.px || 98);
  }
  function soft8AnchorPts(meta, T, dxCell, id) {
    var q = meta && meta[id]; if (!q) return null;
    var out = [];
    for (var i = 0; i < q.length; i++) out.push({ x: T.left + (q[i][0] + dxCell) * T.k, y: T.top + q[i][1] * T.k });
    return out;
  }
  function soft8QuadRect(pts) {
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (var i = 0; i < pts.length; i++) { x0 = Math.min(x0, pts[i].x); x1 = Math.max(x1, pts[i].x); y0 = Math.min(y0, pts[i].y); y1 = Math.max(y1, pts[i].y); }
    return { x0: x0, y0: y0, x1: x1, y1: y1 };
  }
  function rdcCol(stf) { try { var rd = softRoleOf(stf); return rd ? rd.color : '#8ff0a8'; } catch (e) { return '#8ff0a8'; } }
  function soft8SeatChip(x, y, txt, col, alpha) {
    var sc = cam.ppu / 46;
    ctx.save();
    ctx.globalAlpha = alpha === undefined ? 1 : alpha;
    ctx.font = '900 ' + Math.round(7.6 * sc + 0.5) + 'px Pretendard, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var tw = ctx.measureText(txt).width + 10 * sc;
    ctx.fillStyle = 'rgba(8,14,28,.88)'; roundRect(x - tw / 2, y - 7 * sc, tw, 13.5 * sc, 6.5 * sc); ctx.fill();
    ctx.strokeStyle = col; ctx.lineWidth = 1; roundRect(x - tw / 2 + 0.5, y - 7 * sc + 0.5, tw - 1, 13.5 * sc - 1, 6.5 * sc); ctx.stroke();
    ctx.fillStyle = col; ctx.fillText(txt, x, y + 0.3);
    ctx.restore();
  }
  function drawSoft8Room(zi, z, r, def, cx, cy, sw, tSec, tileW, tileH) {
    if (zi !== SOFT_ZONE || !SOFT8 || !soft8Ready || !soft8Img || !SOFT8.rooms) return;
    try {
      var type = soft8TypeOf(def); var rm = SOFT8.rooms[type]; if (!rm) return;
      var k = sw / (SOFT8.designW || 144);
      var T = { left: cx - (SOFT8.ax || 96) * k, top: cy - (SOFT8.ay || 256) * k, k: k };
      var sc = cam.ppu / 46;
      var boost = softShipBoost(z);
      var ph = softPhase(r);
      var bp = boost > 0 ? (0.55 + 0.45 * Math.sin(tSec * 17 + ph * 9)) : 0;
      var sts = ensureSeats(r);
      var A = SOFT8.anchors || {};
      var baseA = A[rm.base] || {};
      var onA = A[rm.on[0]] || {};
      var mainList = SOFT_SCENES[def.spr] || SOFT_SCENES.soft_pc;
      var subList = SOFT_SUB_SCENES[def.spr] || SOFT_SUB_SCENES.soft_pc;

      /* 1) 공정실 베이스 (바닥 + 벽면 설비) */
      if (drawSprFrom(SOFT8, soft8Img, rm.base, cx, cy, sw)) { sprDrawn++; soft8Drawn++; softDrawn++; sprSeen[rm.base] = (sprSeen[rm.base] || 0) + 1; }

      var allScreens = [], seatsInfo = [], firstSeat = null, nSeated = 0, nRes = 0;
      for (var i = 0; i < SOFT_SEATS; i++) {
        var seat = sts[i]; var dxCell = soft8ShiftPx(rm, i);
        var sInfo = { i: i, st: seat.st, uid: seat.uid || null, kind: seat.kind || null, fi: -1, frameKey: null,
                      typing: false, pause: false, hit: 0, flash: +(seat.flash || 0).toFixed(3), screens: [] };
        if (seat.st === 'seated') {
          var st = soft8SeatTyping(def, r, i, tSec);
          var key = st.fi === 0 ? rm.on[0] : (rm.on[st.fi] || rm.on[0]);
          if (drawSprFrom(SOFT8, soft8Img, key, cx + dxCell * k, cy, sw)) { sprDrawn++; soft8Drawn++; softDrawn++; sprSeen[key] = (sprSeen[key] || 0) + 1; }
          var flash = (st.typing && st.hit < 0.32) ? (1 - st.hit / 0.32) : 0;
          var mi = Math.floor(tSec / 4.4 + st.ph * 3.0 + (r.bx + r.by) * 0.13 + i * 0.37) % mainList.length; if (mi < 0) mi += mainList.length;
          var si2 = Math.floor(tSec / 4.4 + st.ph * 2.3 + (r.bx + r.by) * 0.13 + i * 0.53) % subList.length; if (si2 < 0) si2 += subList.length;
          var sceneMain = mainList[mi], sceneSub = subList[si2];
          var ids = ['main', 'sub'];
          for (var ii = 0; ii < 2; ii++) {
            var sid = ids[ii]; if (!onA[sid]) continue;
            var pts = soft8AnchorPts(onA, T, dxCell, sid);
            var rc = soft8QuadRect(pts);
            if (rc.x1 < -20 || rc.x0 > VW + 20 || rc.y1 < -20 || rc.y0 > VH + 20) continue;
            var sceneId = sid === 'main' ? sceneMain : sceneSub;
            softScreenSetup(pts);
            softDrawScene(sceneId, tSec, st.ph, st, boost, bp);
            if (flash > 0) { ctx.fillStyle = 'rgba(170,240,255,' + (0.16 * flash).toFixed(3) + ')'; ctx.fillRect(0, 0, 100, 100); }
            if (seat.flash > 0) { ctx.fillStyle = 'rgba(230,253,255,' + (0.86 * Math.min(1, seat.flash)).toFixed(3) + ')'; ctx.fillRect(0, 0, 100, 100); }
            if (boost > 0.02) {
              var bw = (0.035 + 0.15 * boost * bp) * (def.spr === 'soft_pc' ? 0.7 : 1);
              ctx.fillStyle = 'rgba(190,245,255,' + bw.toFixed(3) + ')'; ctx.fillRect(0, 0, 100, 100);
              if (sid === 'main' && (sceneId === 'term' || sceneId === 'net' || sceneId === 'build')) {
                var li = Math.floor(tSec * 14 + st.ph * 5) % 3;
                ctx.fillStyle = li === 0 ? '#7dffb0' : (li === 1 ? '#ffd35c' : '#ff6bd6');
                softRr(6 + li * 8, 1.4, 5.5, 3.2, 1.2); ctx.fill();
              }
            }
            ctx.fillStyle = 'rgba(0,0,0,.10)';
            for (var sl = 0; sl < 100; sl += 8) ctx.fillRect(0, sl, 100, 1.4);
            ctx.restore();
            softFxScreens++;
            var scr = { id: 'seat' + i + '_' + sid, seat: i, scene: sceneId,
                        sceneName: SOFT_SCENE_NAME[sceneId] || sceneId,
                        rect: { x0: +rc.x0.toFixed(1), y0: +rc.y0.toFixed(1), x1: +rc.x1.toFixed(1), y1: +rc.y1.toFixed(1) } };
            allScreens.push(scr); sInfo.screens.push(scr);
          }
          /* 타이핑 '톡톡' 키 이펙트 */
          if (st.typing && onA.kbd) {
            var kx = T.left + (onA.kbd[0][0] + dxCell) * k, ky = T.top + onA.kbd[0][1] * k;
            var hand = st.step % 2;
            var hx = kx + (hand ? 1 : -1) * 5.5 * sc;
            if (st.hit < 0.45) {
              var u = st.hit / 0.45;
              ctx.globalAlpha = (1 - u) * 0.95;
              ctx.strokeStyle = '#bff2ff'; ctx.lineWidth = Math.max(1, 1.35 * sc);
              ctx.beginPath(); ctx.ellipse(hx, ky, (2.6 + 5.0 * u) * sc, (1.2 + 2.4 * u) * sc, 0, 0, 6.283); ctx.stroke();
              ctx.beginPath(); ctx.moveTo(hx - 4 * sc, ky - (4 + 8 * u) * sc); ctx.lineTo(hx - 6.4 * sc, ky - (7 + 11 * u) * sc); ctx.stroke();
              ctx.beginPath(); ctx.moveTo(hx + 4 * sc, ky - (4 + 8 * u) * sc); ctx.lineTo(hx + 6.4 * sc, ky - (7 + 11 * u) * sc); ctx.stroke();
              ctx.fillStyle = '#eafcff'; ctx.font = '900 ' + Math.round(8 * sc) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
              ctx.fillText('톡', hx + (hand ? 3.5 : -3.5) * sc, ky - (12 + 9 * u) * sc);
              ctx.globalAlpha = 1;
            }
            softFxType++;
          }
          /* 착석 순간 모니터 전원 ON 플래시 링 */
          if (seat.flash > 0 && onA.main) {
            var mpts = soft8AnchorPts(onA, T, dxCell, 'main');
            var mc0 = soft8QuadRect(mpts); var mcx = (mc0.x0 + mc0.x1) / 2, mcy = (mc0.y0 + mc0.y1) / 2;
            var fu = 1 - Math.min(1, seat.flash);
            ctx.globalAlpha = Math.max(0, seat.flash) * 0.95;
            ctx.strokeStyle = '#bff4ff'; ctx.lineWidth = Math.max(1.2, 2.2 * sc * (1 - fu) + 0.8);
            ctx.beginPath(); ctx.ellipse(mcx, mcy, (mc0.x1 - mc0.x0) * (0.55 + 0.75 * fu), (mc0.y1 - mc0.y0) * (0.8 + 1.1 * fu), 0, 0, 6.283); ctx.stroke();
            ctx.fillStyle = 'rgba(210,250,255,' + (0.55 * Math.max(0, seat.flash)).toFixed(3) + ')'; roundRect(mc0.x0 - 2, mc0.y0 - 2, (mc0.x1 - mc0.x0) + 4, (mc0.y1 - mc0.y0) + 4, 2); ctx.fill();
            ctx.globalAlpha = 1;
          }
          sInfo.fi = st.fi; sInfo.frameKey = key; sInfo.typing = st.typing; sInfo.pause = st.pause; sInfo.hit = +st.hit.toFixed(3); sInfo.ph = +st.ph.toFixed(4);
          sInfo.sceneMain = sceneMain; sInfo.sceneSub = sceneSub;
          if (!firstSeat) firstSeat = { seat: i, info: sInfo, dxCell: dxCell, st: st, sceneMain: sceneMain, sceneSub: sceneSub, key: key };
          nSeated++;
        } else {
          /* 빈자리 · 출근 중 — 꺼진 모니터(off) 셀만. 코드/생산 애니메이션 0 */
          if (drawSprFrom(SOFT8, soft8Img, rm.off, cx + dxCell * k, cy, sw)) { sprDrawn++; soft8Drawn++; softDrawn++; sprSeen[rm.off] = (sprSeen[rm.off] || 0) + 1; }
          if (seat.st === 'reserved') nRes++;
        }
        seatsInfo.push(sInfo);
      }

      /* 2) 벽면 스크린(보드·상태 패널·홀로그램) — 착석 ≥1 일 때만 켜지고, 0명이면 꺼진 어두운 화면 */
      var wallScene = null;
      if (baseA.wall) {
        var wpts = soft8AnchorPts(baseA, T, 0, 'wall');
        var wrc = soft8QuadRect(wpts);
        if (!(wrc.x1 < -20 || wrc.x0 > VW + 20 || wrc.y1 < -20 || wrc.y0 > VH + 20)) {
          if (nSeated > 0) {
            var wi = Math.floor(tSec / 5.2 + ph * 2.3) % subList.length; if (wi < 0) wi += subList.length;
            wallScene = subList[wi];
            softScreenSetup(wpts);
            softDrawScene(wallScene, tSec, ph, firstSeat ? firstSeat.st : null, boost, bp);
            if (boost > 0.02) { ctx.fillStyle = 'rgba(190,245,255,' + (0.05 + 0.14 * boost * bp).toFixed(3) + ')'; ctx.fillRect(0, 0, 100, 100); }
            ctx.fillStyle = 'rgba(0,0,0,.10)'; for (var wl = 0; wl < 100; wl += 8) ctx.fillRect(0, wl, 100, 1.4);
            ctx.restore();
            softFxScreens++;
            var wscr = { id: 'wall', scene: wallScene, sceneName: SOFT_SCENE_NAME[wallScene] || wallScene,
                         rect: { x0: +wrc.x0.toFixed(1), y0: +wrc.y0.toFixed(1), x1: +wrc.x1.toFixed(1), y1: +wrc.y1.toFixed(1) } };
            allScreens.push(wscr);
          } else {
            ctx.save();
            ctx.beginPath(); ctx.moveTo(wpts[0].x, wpts[0].y); for (var wp = 1; wp < wpts.length; wp++) ctx.lineTo(wpts[wp].x, wpts[wp].y); ctx.closePath();
            ctx.fillStyle = 'rgba(4,8,16,.78)'; ctx.fill();
            ctx.strokeStyle = 'rgba(120,150,190,.28)'; ctx.lineWidth = 1; ctx.stroke();
            ctx.restore();
          }
        }
      }

      /* 3) M6.8.7 출고 직전 강약 연출 — ready+depart 2.4초에만(상시 점등 없음) */
      if (boost > 0.02 && nSeated > 0) {
        softFxBoost++;
        if (firstSeat && onA.main) {
          var mq = soft8AnchorPts(onA, T, firstSeat.dxCell, 'main');
          for (var gi = 0; gi < 3; gi++) {
            var gu = 0.16 + gi * 0.34;
            var gpx = mq[0].x + (mq[1].x - mq[0].x) * gu + (mq[3].x - mq[0].x) * 0.10;
            var gpy = mq[0].y + (mq[1].y - mq[0].y) * gu + (mq[3].y - mq[0].y) * 0.10;
            var tw = 0.5 + 0.5 * Math.sin(tSec * (11 + gi * 2.3) + ph * 13 + gi * 1.7);
            var vis = tw * boost;
            if (vis < 0.30) continue;
            ctx.globalAlpha = Math.min(0.85, (vis - 0.30) * 1.8);
            var gl2 = (3.0 + 2.6 * vis) * sc;
            ctx.strokeStyle = '#eafcff'; ctx.lineWidth = Math.max(1, 1.0 * sc);
            ctx.beginPath(); ctx.moveTo(gpx - gl2, gpy); ctx.lineTo(gpx + gl2, gpy);
            ctx.moveTo(gpx, gpy - gl2); ctx.lineTo(gpx, gpy + gl2); ctx.stroke();
            ctx.fillStyle = '#bff4ff'; ctx.beginPath(); ctx.arc(gpx, gpy, Math.max(1, 1.2 * sc), 0, 6.283); ctx.fill();
            ctx.globalAlpha = 1;
          }
        }
      }

      /* 4) 생각 말풍선 — 착석자가 있을 때만, 한 순간 구역 전체 최대 1개 */
      var bb = nSeated > 0 ? softBubbleState(def, r, tSec) : null;
      var bubbleDrawn = false;
      if (bb && firstSeat && onA.head) {
        var hp = onA.head[0];
        var bx0 = T.left + (hp[0] + firstSeat.dxCell) * k, by0 = T.top + hp[1] * k;
        softDrawBubble(bx0, by0, bb, sc);
        bubbleDrawn = true; softFxBubble++;
      }

      /* 5) 자리 상태 표시 — 착석 '개발 중' · 출근 중 ⏳ · 빈자리 은은한 ＋ */
      for (var li2 = 0; !watching && li2 < SOFT_SEATS; li2++) {
        var seat2 = sts[li2]; var dx2 = soft8ShiftPx(rm, li2);
        if (!onA.head) continue;
        var hx2 = T.left + (onA.head[0][0] + dx2) * k, hy2 = T.top + onA.head[0][1] * k;
        if (seat2.st === 'seated') {
          var stfC = softStaffByUid(z, seat2.uid); var ricoC = '';
          if (stfC) { ensureStaffRole(stfC); var rdC = softRoleOf(stfC); if (rdC) ricoC = rdC.icon + ' '; }
          soft8SeatChip(hx2, hy2 - 10 * sc, ricoC.trim() || '•', rdcCol(stfC), 0.86);
        } else if (seat2.st === 'reserved') {
          soft8SeatChip(hx2, hy2 - 10 * sc, '⏳', '#ffd35c', 0.72 + 0.28 * Math.sin(tSec * 8));
        } else {
          /* 빈자리 은은한 ＋ 표시 — 정적(애니메이션 없음: 빈 책상은 완전히 멈춘 상태) */
          ctx.save(); ctx.globalAlpha = 0.62;
          ctx.strokeStyle = 'rgba(150,215,255,.92)'; ctx.lineWidth = 1.2; ctx.setLineDash([2.5, 2]);
          ctx.beginPath(); ctx.arc(hx2, hy2 - 5 * sc, 7 * sc, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
          ctx.fillStyle = 'rgba(200,238,255,.96)'; ctx.font = '900 ' + Math.round(8.5 * sc) + 'px Pretendard, sans-serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('＋', hx2, hy2 - 5 * sc);
          ctx.restore();
        }
      }

      var info = { uid: r.uid, defId: r.defId, spr: def.spr, phase: +ph.toFixed(4),
        fi: firstSeat ? firstSeat.st.fi : -1, typing: firstSeat ? firstSeat.st.typing : false,
        pause: firstSeat ? firstSeat.st.pause : false, step: firstSeat ? firstSeat.st.step : 0,
        hit: firstSeat ? +firstSeat.st.hit.toFixed(3) : 0,
        boost: +boost.toFixed(3), boostPulse: +bp.toFixed(3),
        sceneMain: firstSeat ? firstSeat.sceneMain : null, sceneMainName: firstSeat ? (SOFT_SCENE_NAME[firstSeat.sceneMain] || firstSeat.sceneMain) : null,
        sceneSub: wallScene, sceneSubName: wallScene ? (SOFT_SCENE_NAME[wallScene] || wallScene) : null,
        frameKey: firstSeat ? firstSeat.key : null, bubble: bubbleDrawn, bubbleIcon: bubbleDrawn ? bb.icon : null,
        screens: allScreens, seats: seatsInfo, seated: nSeated, reserved: nRes,
        seatMul: +SEAT_MUL[clamp(nSeated, 0, SOFT_SEATS)].toFixed(2), teamwork: nSeated >= SOFT_SEATS, full: softSeatFull(r) };
      var hist = softHist[r.uid] || (softHist[r.uid] = { frames: {}, scenes: {}, bubbles: {}, drawn: 0 });
      if (info.frameKey) hist.frames[info.frameKey] = 1;
      if (info.sceneMain) hist.scenes[info.sceneMain] = 1;
      if (info.sceneSub) hist.scenes[info.sceneSub] = 1;
      if (info.bubble) hist.bubbles[info.bubbleIcon] = 1;
      hist.drawn++;
      if (softFrameInfo && softFrameInfo.rooms) softFrameInfo.rooms.push(info);
    } catch (e) {
      try { ctx.globalAlpha = 1; } catch (e2) {}
      if (diag.errors.length < 12) diag.errors.push('soft8:' + String(e && e.message || e).slice(0, 120));
    }
  }

  function drawRoomLabel(zi, z, r, tSec) {
    var def = roomDef(zi, r); if (!def) return;
    var dd = roomDoor(r);
    var qc = 0; for (var i = 0; i < z.tokens.length; i++) { var t = z.tokens[i]; if (t.roomUid === r.uid && t.state === 'queue') qc++; }
    /* 이름 칩은 호텔 이름 칩처럼 건물 옥상 위에 띄운다 (문 앞 작업자·로봇을 가리지 않게) */
    var ctr = project(r.bx + 1, r.by + 1, 0);
    var sw = 2 * SQ * cam.ppu * 1.7;
    var lp = { x: ctr.x, y: ctr.y - sw * 0.98 };
    ctx.font = '900 ' + clamp(9.0*cam.ppu/46,8.5,10.5) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var label = def.name + (r.tag ? ' ' + r.tag : '') + ' Lv.' + r.lv + (isSoftDef(def) && r.seats ? ' · '+softSeatedCount(r)+'/3'+(softSeatedCount(r)===3?' +10%':'') : '');
    var tw = ctx.measureText(label).width + 12;
    var ly = lp.y;
    ctx.fillStyle = 'rgba(10,16,32,.82)'; roundRect(lp.x - tw / 2, ly - 8, tw, 16, 8); ctx.fill();
    ctx.strokeStyle = hexA(ZONES[zi].color, 0.55); ctx.lineWidth = 1; roundRect(lp.x - tw / 2 + 0.5, ly - 7.5, tw - 1, 15, 8); ctx.stroke();
    ctx.fillStyle = '#e9efff'; ctx.fillText(label, lp.x, ly + 0.5);
    /* 대기열 병목 말풍선 (노랑 → 빨강) */
    if (qc > 0) {
      var bad = qc >= Q_BAD, warn = qc >= Q_WARN;
      var pulse = warn ? (0.6 + 0.4 * Math.sin(tSec * 8)) : 1;
      var by2 = lp.y - 22 - (warn ? 3 * Math.sin(tSec * 8) : 0);
      /* P2-3(#682 뮤즈): 캔버스 말풍선은 '대기 N건'으로, 하단 칩('병목 N건 · 보기')과 용어 분리 */
      var txt = (bad ? '😱 대기 ' : '⏳ 대기 ') + qc + '건';
      ctx.font = '900 11px Pretendard, sans-serif';
      var bw2 = ctx.measureText(txt).width + 14;
      ctx.globalAlpha = pulse;
      ctx.fillStyle = bad ? 'rgba(230,62,62,.95)' : (warn ? 'rgba(255,196,54,.95)' : 'rgba(16,24,44,.85)');
      roundRect(lp.x - bw2 / 2, by2 - 10, bw2, 20, 10); ctx.fill();
      ctx.strokeStyle = bad ? '#ffb3b3' : (warn ? '#7a5200' : 'rgba(160,185,235,.5)'); ctx.lineWidth = 1.2;
      roundRect(lp.x - bw2 / 2, by2 - 10, bw2, 20, 10); ctx.stroke();
      ctx.fillStyle = bad || warn ? '#2a1400' : '#dfe8ff';
      ctx.fillText(txt, lp.x, by2 + 0.5);
      ctx.globalAlpha = 1;
    }
  }

  /* ======================================================================
   * 9c) M6.8.4 살아있는 공장 — 트럭 · 3직군 · 청결 연출
   *     M6.8.5: 트럭은 출고 전용 도로(도크 서쪽 열) 위를 캐빈(+z) 방향 그대로 직진만 한다 — 진입·정차·출발 모두 같은 직선/같은 방향
   * ====================================================================== */
  function truckRenderPos(z, tr) {
    var rd = roadOf(z); if (!rd) return null;
    var cx = rd.cx, cz = TRUCK_PARK_Z, hop = 0, alpha = 1;
    if (tr.st === 'arrive') {
      /* 북단(TRUCK_ENTER_Z) → 정차 지점: +z 직진, 끝에서 감속 */
      var u = clamp(tr.t / serviceTime(state.cur,z,TRUCK_ARRIVE_T), 0, 1), e = 1 - Math.pow(1 - u, 2.4);
      cz = TRUCK_ENTER_Z + (TRUCK_PARK_Z - TRUCK_ENTER_Z) * e;
      if (u > 0.84) hop = Math.sin((u - 0.84) / 0.16 * Math.PI);
    } else if (tr.st === 'depart') {
      /* 정차 지점 → 남단(TRUCK_EXIT_Z): 같은 +z 직진 가감속, 화면 왼쪽 가장자리에서 페이드아웃 */
      var u2 = clamp(tr.t / serviceTime(state.cur,z,TRUCK_DEPART_T), 0, 1);
      cz = TRUCK_PARK_Z + (TRUCK_EXIT_Z - TRUCK_PARK_Z) * (u2 * u2 * (1.6 - 0.6 * u2));
    }
    var rp = { cx: cx, cz: cz, hop: hop, alpha: alpha };
    if (tr.st === 'depart') {
      /* 화면 왼쪽 가장자리 페이드 — 카메라·구역과 무관하게 "화면 밖으로 나가며 사라진다" (중심이 가장자리 24px 안쪽에 들면 점점 투명) */
      var ap0 = truckAnchor(rp); var sp0 = project(ap0.x, ap0.z, 0);
      rp.alpha = clamp((sp0.x - 24) / 30 + 1, 0, 1);
    }
    return rp;
  }
  /* 트럭 스프라이트 앵커(지면 피벗) — 몸체 중심에서 스프라이트 실측 오프셋만큼 보정 */
  function truckAnchor(rp) { return { x: rp.cx + TRUCK_AX * TRUCK_SCALE, z: rp.cz + TRUCK_AZ * TRUCK_SCALE }; }
  function laneLine(x1,y1,x2,y2,color,width){
    var a=project(x1,y1,.012),b=project(x2,y2,.012);ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
  }
  function drawHarborLane(z,tSec,tileW){
    var d=z.dock,rd=roadOf(z);if(!rd)return;var x=rd.cx,air=shippingMode(2,z)==='air';
    diamond(x-.55,0,x+.55,ROWS,0);
    ctx.fillStyle=air?'#373d43':'#17475d';ctx.fill();ctx.strokeStyle=air?'#b8bcb7':'rgba(105,206,246,.27)';ctx.lineWidth=1;ctx.stroke();
    if(air){
      if(materialReady){for(var ai=0;ai<ROWS;ai++){var aa=project(x-.53,ai,0),ab=project(x+.53,ai,0),ac=project(x-.53,ai+1,0),mat=floorMaterial(5,ai%3);ctx.save();ctx.transform((ab.x-aa.x)/96,(ab.y-aa.y)/96,(ac.x-aa.x)/96,(ac.y-aa.y)/96,aa.x,aa.y);ctx.drawImage(mat,0,0,96,96);ctx.restore();}}
      laneLine(x-.47,.05,x-.47,ROWS-.05,'#c7c9bc',1.4);
      laneLine(x+.47,.05,x+.47,ROWS-.05,'#c7c9bc',1.4);
      for(var i=0;i<ROWS;i++){laneLine(x,i+.12,x,i+.62,'#dedfd5',1.8);if(i%2===0){var a=project(x-.49,i+.1,0),b=project(x+.49,i+.1,0);ctx.fillStyle='#aedef3';ctx.fillRect(a.x-1,a.y-1,2,2);ctx.fillRect(b.x-1,b.y-1,2,2);}}
      var q=project(d.x-.08,d.y+.1,0);drawSpr('z345_cargo_dolly',q.x,q.y,tileW*.24);
    }else{
      for(var j=0;j<ROWS*3;j++){var yy=j/3;var w=.14+(.13*Math.sin(j*1.7+tSec*.65)),cx=x+.26*Math.sin(j*2.13);laneLine(cx-w,yy+.03,cx+w,yy+.09,'rgba(123,216,238,.17)',.8);}
      // Quay wall and mooring points.
      laneLine(x+.54,0,x+.54,ROWS,'#a8aaa1',2.6);
      var p=project(d.x-.12,d.y+.65,.04);drawSpr('z345_wharf',p.x,p.y,tileW*.85,.95);
      var r=project(d.x-.08,d.y+.1,0);drawSpr('z345_bollard',r.x,r.y,tileW*.18);
    }
  }
  function drawIndustryHub(zi,z,tSec,tileW,tileH){
    var d=z.dock,p=project(d.x+.5,d.y+.5,0);diamond(d.x,d.y,d.x+1,d.y+1,0);
    ctx.fillStyle=zi===2?'#4c6068':zi===3?'#31283f':'#6b7270';ctx.fill();ctx.strokeStyle=hexA(ZONES[zi].color,.7);ctx.stroke();
    var key=zi===2?'z345_cargo_dolly':zi===3?'z345_arcade_token':'bank_hall';
    drawSpr(key,p.x,p.y+tileH*.06,tileW*(zi===4?.87:.78));
    var side=project(d.x+.8,d.y+.05,0);
    drawSpr(zi===2?'z345_radar':zi===3?'z345_arcade_prize':'z345_bank_cctv',side.x,side.y,tileW*.29);
  }
  function drawIndustryActor(zi,z,tSec,tileW){
    var tr=z.truck,rp=truckRenderPos(z,tr);if(!tr||tr.st==='idle'||!rp)return;
    if(zi===3){var p=project(z.dock.x+.45,z.dock.y+.5,0);var u=clamp(tr.ld/(tr.cap||4),0,1);ctx.globalAlpha=.4+.5*u;ctx.fillStyle='#c1acff';ctx.shadowColor='#b690ff';ctx.shadowBlur=10;roundRect(p.x-7,p.y-20,14,5,2);ctx.fill();ctx.shadowBlur=0;ctx.globalAlpha=1;return;}
    var mode=shippingMode(zi,z),ap=truckAnchor(rp),p2=project(ap.x,ap.z,0);var sz=zi===4?tileW*.86:tileW*(mode==='air'?1.2:1.02);
    var rise=zi===2&&mode==='air'&&tr.st==='depart'?clamp(tr.t/serviceTime(zi,z,TRUCK_DEPART_T),0,1)*cam.ppu*.9:0;
    ctx.fillStyle='rgba(0,0,0,.26)';ctx.beginPath();ctx.ellipse(p2.x,p2.y,sz*.35,sz*.12,0,0,6.283);ctx.fill();
    drawSpr(zi===4?'z345_bank_car':mode==='air'?'z345_cargo_plane':'z345_barge',p2.x,p2.y-rise,sz,rp.alpha);
  }
  function drawIndustryOverlay(zi,z,tSec,tileW){
    var d=z.dock,tr=z.truck||defaultTruck(),wf=workflow(zi),p=project(d.x+.5,d.y+.5,0.9);
    var st=tr.st,txt=wf.unit+' '+z.wh.n+'/'+whCapOf(z),c='#b8d7d9';if(st==='load'){txt=(zi===2?'선적 ':zi===3?'이용 ':'정산 ')+(tr.ld||0)+'/'+(tr.cap||4);c='#7df0a8';}else if(st==='depart'&&tr.lastPay){txt='+'+fmt(tr.lastPay)+'원';c='#ffe099';}
    ctx.font='800 10px Pretendard,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';var w=ctx.measureText(txt).width+14,x=clamp(p.x-w/2,4,VW-w-4),y=clamp(p.y-17,36,VH-50);
    ctx.fillStyle='rgba(11,21,34,.88)';roundRect(x,y,w,17,7);ctx.fill();ctx.fillStyle=c;ctx.fillText(txt,x+w/2,y+8.5);
  }
  function drawIndustryRoomWork(zi,z,r,p,tSec,tileW,tileH){
    var inUse=!!r.active,fac=roomDef(zi,r);if(!fac)return;
    var color=zi===2?'#55e0c7':zi===3?'#decaff':'#f4d690',sc=cam.ppu/46;
    if(inUse){
      // Actual active work only: crane hook/load track, game screens, bank transaction light.
      var ph=(tSec*1.6+(r.order||0)*.2)%1;
      ctx.fillStyle=color;ctx.globalAlpha=.38+.5*Math.sin(ph*Math.PI);
      if(zi===2){var x=p.x+(ph-.5)*tileW*.45,y=p.y-tileH*.5;ctx.strokeStyle='#f0be4a';ctx.lineWidth=1.6*sc;ctx.beginPath();ctx.moveTo(x,y-10*sc);ctx.lineTo(x,y+6*sc);ctx.stroke();drawSpr('z345_cargo_dolly',x,y+tileH*.20,tileW*.27);}
      else {var w=tileW*.30;ctx.fillRect(p.x-w/2,p.y-tileH*.65,w,2*sc);ctx.fillStyle='rgba(222,243,255,.55)';ctx.fillRect(p.x-w/2,p.y-tileH*.60,w*ph,2*sc);var visit=project(r.bx+.74,r.by+1.38,0);ctx.globalAlpha=1;if(!drawHuman('office',5,8,visit.x,visit.y,27*sc))drawBusinessPerson(visit,23*sc,zi===3?'#a5b5d3':'#9a8c72',tSec,false,r.order||0);}
      ctx.globalAlpha=1;
    }
  }
  function drawTruck(z, tSec, tileW, zi) {
    if(zi>=2){drawIndustryActor(zi,z,tSec,tileW);return;}
    try {
      var tr = z.truck; if (!tr || tr.st === 'idle' || !z.dock) return;
      var rp = truckRenderPos(z, tr); if (!rp) return;
      var ap = truckAnchor(rp);
      var p = project(ap.x, ap.z, 0);
      var sc = cam.ppu / 46;
      /* 먼지 파티클 (출발 직후) — 트럭 뒤(−z = 화면 위쪽)로 피어오른다 */
      if (tr.st === 'depart' && tr.t < TRUCK_DEPART_T * 0.6) {
        var du = tr.t / (TRUCK_DEPART_T * 0.6);
        for (var k = 0; k < 7; k++) {
          var ph = (du + k * 0.13) % 1;
          var dpx = p.x + (8 + ph * 24) * sc, dpy = p.y - 2 * sc - ph * 11 * sc + (k % 3 - 1) * 4 * sc;
          ctx.globalAlpha = (1 - ph) * 0.55 * rp.alpha;
          ctx.fillStyle = '#c9c2b4';
          ctx.beginPath(); ctx.arc(dpx, dpy, (1.5 + ph * 3.4) * sc, 0, 6.283); ctx.fill();
        }
        ctx.globalAlpha = 1;
      }
      /* 그림자 — 차선 위 트럭 몸체 크기 */
      ctx.globalAlpha = 0.5 * rp.alpha;
      ctx.fillStyle = 'rgba(0,0,0,.5)';
      ctx.beginPath(); ctx.ellipse(p.x + 0.14 * cam.ppu, p.y + 1 * sc, tileW * 0.44, tileW * 0.17, 0, 0, 6.283); ctx.fill();
      ctx.globalAlpha = 1;
      drawSpr('truck', p.x, p.y - rp.hop * 0.14 * cam.ppu, tileW * TRUCK_SCALE, rp.alpha);
      /* 정차 튀는 링 (도착 직후) */
      if (tr.st === 'load' && tr.t < 0.3) {
        var tu = tr.t / 0.3;
        ctx.globalAlpha = 1 - tu; ctx.strokeStyle = '#8ff0c0'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.ellipse(p.x + 0.14 * cam.ppu, p.y + 1 * sc, tileW * (0.40 + tu * 0.34), tileW * (0.16 + tu * 0.14), 0, 0, 6.283); ctx.stroke();
        ctx.globalAlpha = 1;
      }
    } catch (e) {}
  }
  function drawTruckOverlay(z, tSec, zi) {
    try {
      var d = z.dock; if (!d) return;
      var tr = z.truck || defaultTruck();
      var sc = cam.ppu / 46;
      /* 출고 도크 신호등 (창고 북동쪽 기둥) — 대기 빨강 · 도착 주황 · 정차/상차 초록 */
      var lp = project(d.x + 1.02, d.y + 0.12, 0.66);
      ctx.strokeStyle = '#8e97a8'; ctx.lineWidth = Math.max(1.5, 2 * sc);
      ctx.beginPath(); ctx.moveTo(lp.x, lp.y + 12 * sc); ctx.lineTo(lp.x, lp.y); ctx.stroke();
      var sig = (tr.st === 'load' || tr.st === 'ready') ? '#2fe070' : (tr.st === 'arrive' ? '#ffab1a' : (tr.st === 'depart' ? '#2fe070' : '#ff5a5a'));
      var on = tr.st === 'load' ? (0.55 + 0.45 * Math.sin(tSec * 9)) : 1;
      ctx.fillStyle = 'rgba(12,18,32,.95)'; ctx.beginPath(); ctx.arc(lp.x, lp.y - 2 * sc, 5.4 * sc, 0, 6.283); ctx.fill();
      ctx.globalAlpha = on; ctx.fillStyle = sig; ctx.shadowColor = sig; ctx.shadowBlur = 8;
      ctx.beginPath(); ctx.arc(lp.x, lp.y - 2 * sc, 3.4 * sc, 0, 6.283); ctx.fill();
      ctx.shadowBlur = 0; ctx.globalAlpha = 1;

      /* 짐칸 적재 게이지 + 적재 수 (트럭 위) */
      if (tr.st !== 'idle') {
        var rp = truckRenderPos(z, tr); if (!rp) return;
        var ap0 = truckAnchor(rp);
        var gp = project(ap0.x, ap0.z, 0);
        var cap = tr.cap || TRUCK_CAP, ld = tr.ld || 0, frac = clamp(ld / cap, 0, 1);
        var gw = Math.max(40, 46 * sc), gh = 7;
        /* M6.8.5 — 작아진 트럭 스프라이트 위(머리 위)에 띄워 차체를 가리지 않는다 */
        var tTileW = 2 * SQ * cam.ppu, tSprTop = 132 * (tTileW * TRUCK_SCALE / 144);
        var gx = clamp(gp.x - gw / 2, 4, VW - gw - 4), gy = clamp(gp.y - tSprTop, 52, VH - 90);
        var gcol = frac >= 1 ? '#ffd35c' : '#63e08a';
        ctx.font = '900 10px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        var txt = '📦 ' + ld + '/' + cap;
        ctx.fillStyle = 'rgba(10,16,32,.88)'; roundRect(gx - 1, gy - 17, gw + 2, 16, 7); ctx.fill();
        ctx.fillStyle = '#bff2ff'; ctx.fillText(txt, gx + gw / 2, gy - 9.5);
        ctx.fillStyle = 'rgba(8,12,24,.9)'; roundRect(gx, gy, gw, gh, 3.5); ctx.fill();
        if (frac > 0) { ctx.fillStyle = gcol; roundRect(gx + 1, gy + 1, Math.max(2, (gw - 2) * frac), gh - 2, 2.5); ctx.fill(); }
        ctx.strokeStyle = 'rgba(255,255,255,.45)'; ctx.lineWidth = 1; roundRect(gx, gy, gw, gh, 3.5); ctx.stroke();

        /* '출고 준비 완료' 도장 쾅 */
        if (tr.st === 'ready') {
          var ru = clamp(tr.t / TRUCK_READY_T, 0, 1);
          var scl = ru < 0.35 ? (1.65 - 0.65 * (ru / 0.35)) : 1;
          var alpha = ru > 0.86 ? Math.max(0, 1 - (ru - 0.86) / 0.14) : 1;
          var sp2 = project(ap0.x, ap0.z, 0.35);
          ctx.save(); ctx.translate(clamp(sp2.x, 92, VW - 92), clamp(sp2.y - tSprTop - 16, 60, VH - 130));
          ctx.rotate(-0.13); ctx.scale(scl * 0.82, scl * 0.82); ctx.globalAlpha = alpha;
          ctx.font = '900 14px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          var stx = '출고 준비 완료';
          var stw = ctx.measureText(stx).width + 18;
          ctx.fillStyle = 'rgba(255,244,224,.95)'; roundRect(-stw / 2, -13, stw, 26, 6); ctx.fill();
          ctx.strokeStyle = '#d63a2a'; ctx.lineWidth = 3; roundRect(-stw / 2, -13, stw, 26, 6); ctx.stroke();
          ctx.fillStyle = '#d63a2a'; ctx.fillText(stx, 0, 1);
          ctx.restore(); ctx.globalAlpha = 1;
        }
      }
      /* ×N 콤보 배지 (연속 만재) */
      if ((tr.combo || 0) >= 2 && tr.comboAt) {
        var ca = (nowMs() - tr.comboAt) / 1000;
        if (ca >= 0 && ca < 2.4) {
          var pop = ca < 0.18 ? (0.6 + 2.4 * ca) : 1;
          var bp2 = project(d.x + 0.5, d.y + 0.55, 1.05);
          ctx.save(); ctx.translate(clamp(bp2.x, 46, VW - 46), clamp(bp2.y, 36, VH - 120)); ctx.scale(pop, pop);
          ctx.globalAlpha = ca > 2.0 ? Math.max(0, 1 - (ca - 2.0) / 0.4) : 1;
          ctx.font = '900 13px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          var ctxt = '×' + tr.combo + ' 콤보!';
          var ctw = ctx.measureText(ctxt).width + 16;
          ctx.fillStyle = 'rgba(255,180,40,.96)'; roundRect(-ctw / 2, -11, ctw, 22, 11); ctx.fill();
          ctx.strokeStyle = '#7a3f00'; ctx.lineWidth = 1.5; roundRect(-ctw / 2, -11, ctw, 22, 11); ctx.stroke();
          ctx.fillStyle = '#3a1c00'; ctx.fillText(ctxt, 0, 1);
          ctx.restore(); ctx.globalAlpha = 1;
        }
      }
    } catch (e) {}
  }
  function drawDockProps(z, tSec, tileW) {
    try {
      var d = z.dock; if (!d) return;
      var sc = cam.ppu / 46;
      var p1 = project(d.x + 0.5, d.y + 0.97, 0);
      drawSpr('dock_leveler', p1.x, p1.y, tileW * 0.85);
      var p2 = project(d.x + 0.98, d.y + 0.92, 0);
      drawSpr('crate_stack', p2.x, p2.y, tileW * 0.62);
      var r0 = z.rooms && z.rooms[0];
      if (r0) {
        var dd = roomDoor(r0);
        var p3 = project(dd.cx - 0.38, dd.cy - 0.38, 0);
        drawSpr('tool_chest', p3.x, p3.y, tileW * 0.40);
      }
    } catch (e) {}
  }
  function drawDustFloor(z, tSec, zi) {
    try {
      var dust = ensureDust(z);
      var sc = cam.ppu / 46;
      for (var i = 0; i < dust.length; i++) {
        var sp = dust[i]; if (!sp.dirty) continue;
        var p = project(sp.x, sp.y, 0.01);
        var wob = 1 + 0.06 * Math.sin(tSec * 2.4 + sp.seed);
        ctx.fillStyle = 'rgba(120,104,82,.62)';
        ctx.beginPath(); ctx.ellipse(p.x, p.y, 7 * sc * wob, 3.6 * sc * wob, 0, 0, 6.283); ctx.fill();
        ctx.fillStyle = 'rgba(162,146,120,.75)';
        ctx.beginPath(); ctx.ellipse(p.x - 3 * sc, p.y - 1.6 * sc, 3.2 * sc, 2 * sc, 0, 0, 6.283); ctx.fill();
        ctx.beginPath(); ctx.ellipse(p.x + 3.4 * sc, p.y - 0.6 * sc, 2.6 * sc, 1.8 * sc, 0, 0, 6.283); ctx.fill();
        ctx.font = '900 ' + Math.round(8 * sc + 4) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = 'rgba(210,196,168,.95)'; ctx.fillText('💨', p.x, p.y - 8 * sc);
      }
      /* 거품 자국 · 반짝이 · 먼지 퍼프 */
      var now = nowMs();
      for (var f = 0; f < foamList.length; f++) {
        var fo = foamList[f]; if (fo.zi !== undefined && fo.zi !== zi) continue;
        var u = (now - fo.t0) / fo.ttl; if (u < 0 || u > 1) continue;
        var fp = project(fo.x, fo.y, 0.02);
        if (fo.type === 'foam') {
          ctx.globalAlpha = (1 - u) * 0.75; ctx.strokeStyle = '#bff4ff'; ctx.lineWidth = 1.2;
          for (var b = 0; b < 3; b++) {
            ctx.beginPath(); ctx.arc(fp.x + (b - 1) * 5 * sc, fp.y - 2 * sc - u * 3 * sc, (2.4 + u * 2.2 + b * 0.6) * sc, 0, 6.283); ctx.stroke();
          }
          ctx.globalAlpha = 1;
        } else if (fo.type === 'spark') {
          ctx.globalAlpha = 1 - u; ctx.font = '900 ' + Math.round(11 * sc + 3) + 'px Pretendard, sans-serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#d8ffe9';
          ctx.fillText('✨', fp.x + (f % 3 - 1) * 7 * sc, fp.y - 8 * sc - u * 18 * sc);
          ctx.globalAlpha = 1;
        } else {
          ctx.globalAlpha = (1 - u) * 0.55; ctx.fillStyle = '#b7ad9c';
          ctx.beginPath(); ctx.arc(fp.x, fp.y - u * 8 * sc, (3 + u * 4) * sc, 0, 6.283); ctx.fill();
          ctx.globalAlpha = 1;
        }
      }
    } catch (e) {}
  }
  function drawCrew(c, z, tSec, zi) {
    try {
      var p = project(c.x,c.y,.025);
      var sc = cam.ppu / 46;
      var isCourier = c.kind === 'courier';
      var moving = Math.hypot(c.vx || 0, c.vy || 0) > 0.05 && (c.state !== 'wait' || true);
      /* 청소직원은 대걸레 카트를 끌고 다닌다 */
      if (!isCourier) {
        var cdirx = (c.vx || 0), cdiry = (c.vy || 0); var cl = Math.hypot(cdirx, cdiry) || 1;
        var cp = project(c.x - cdirx / cl * 0.36, c.y - cdiry / cl * 0.36, 0.04);
        ctx.fillStyle = 'rgba(0,0,0,.3)'; ctx.beginPath(); ctx.ellipse(cp.x, cp.y + 1, 10 * sc, 4 * sc, 0, 0, 6.283); ctx.fill();
        drawSpr('mop_cart', cp.x, cp.y, 22 * sc, 0.95);
      }
      /* 그림자 */
      ctx.fillStyle = 'rgba(0,0,0,.35)';
      ctx.beginPath(); ctx.ellipse(p.x, p.y + 2, 8 * sc, 4 * sc, 0, 0, 6.283); ctx.fill();
      var dir = (c.vx !== undefined && Math.hypot(c.vx, c.vy) > 0.01) ? aliveDirIndex(c.vx, c.vy) : (c.dir || 4);
      var fr, bob;
      if (isCourier) {
        if (c.carry) { fr = Math.floor((c.animT * 11) % 4); bob = -Math.abs(Math.sin(c.animT * 11)) * 2.2 * sc; }
        else { fr = Math.floor((c.animT * 9) % 4); bob = -Math.abs(Math.sin(c.animT * 9)) * 1.3 * sc; }
      } else {
        fr = Math.floor((c.animT * 7.5) % 4); bob = -Math.abs(Math.sin(c.animT * 8)) * 1.2 * sc;
      }
      var key = (isCourier ? 'wo' : 'wy') + '_' + dir + '_' + fr;
      var humanKind=isCourier?(zi>=3?(zi===4?'banker':'office'):'courier'):'cleaner';
      var hfr=isCourier&&zi<3&&c.carry?9+Math.floor(c.animT*9)%8:(moving?Math.floor(c.animT*8)%8:8),newHuman=drawHuman(humanKind,dir,hfr,p.x,p.y,34*sc);
      if(!newHuman&&zi>=3)drawBusinessPerson({x:p.x,y:p.y+bob},29*sc,isCourier?'#617f8a':'#668d83',tSec,moving,c.animT);
      else if(!newHuman&&!drawAlive(key,p.x,p.y+bob,29*sc)){
        ctx.fillStyle = isCourier ? '#4fc3e8' : '#63e08a';
        ctx.beginPath(); ctx.arc(p.x, p.y - 12 * sc, 5 * sc, 0, 6.283); ctx.fill();
      }
      /* 역할 색 표시 — 운송=시안 조끼 · 청소=민트 앞치마 */
      if(!newHuman){ctx.fillStyle=isCourier?'rgba(79,195,232,.62)':'rgba(99,224,138,.55)';ctx.beginPath();ctx.ellipse(p.x,p.y-8*sc+bob,4.2*sc,3.4*sc,0,0,6.283);ctx.fill();}
      if (isCourier) {
        if(!newHuman){ctx.fillStyle='rgba(79,195,232,.95)';ctx.beginPath();ctx.ellipse(p.x,p.y-20*sc+bob,4.6*sc,2.2*sc,0,0,6.283);ctx.fill();}   /* 시안 캡 */
        if (c.carry) {
          /* 들고 가는 박스 — 종종걸음에 맞춰 살짝 통통 */
          var dx = (c.vx || 0), dy = (c.vy || 0); var dl = Math.hypot(dx, dy) || 1;
          var fpos = project(c.x + dx / dl * 0.16, c.y + dy / dl * 0.16, 0.26);
          var bb = Math.abs(Math.sin(c.animT * 11)) * 1.6 * sc;
          if(zi<3)drawBoxIso(fpos.x, fpos.y - bb, 5.2 * sc, '#f0c070', '#c98a3e', '#9c6a2c');else{ctx.fillStyle='#e6eae5';ctx.fillRect(fpos.x-4*sc,fpos.y-bb-5*sc,8*sc,5*sc);ctx.fillStyle='#718994';ctx.fillRect(fpos.x-3*sc,fpos.y-bb-4*sc,5*sc,1*sc);}
          ctx.fillStyle = 'rgba(255,255,255,.5)'; ctx.fillRect(fpos.x - 3.4 * sc, fpos.y - 6.4 * sc - bb, 6.8 * sc, 1.2 * sc);
        }
      } else {
        /* 대걸레 — 바닥을 좌우로 쓸며 거품 */
        var sw = Math.sin(c.animT * 9) * 0.16;
        var hp = project(c.x + 0.22 + sw, c.y + 0.12, 0.02);
        ctx.strokeStyle = '#c9a06a'; ctx.lineWidth = Math.max(1.2, 1.8 * sc);
        ctx.beginPath(); ctx.moveTo(p.x + 4 * sc, p.y - 12 * sc + bob); ctx.lineTo(hp.x, hp.y); ctx.stroke();
        ctx.fillStyle = 'rgba(190,244,255,.85)';
        ctx.beginPath(); ctx.ellipse(hp.x, hp.y, 5.5 * sc, 2.6 * sc, 0, 0, 6.283); ctx.fill();
      }
    } catch (e) {}
  }
  function drawCleanChip(z, tSec) {
    try {
      var clean = Math.round(z.clean === undefined ? CLEAN_MAX : z.clean);
      var on = clean >= CLEAN_BUFF;
      var txt = on ? ('✨ 반짝 공장 · 상차 속도 +15%') : ('🧹 청결 ' + clean + '% · 청소하면 반짝!');
      ctx.font = '900 9.5px Pretendard, sans-serif'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      var tw = ctx.measureText(txt).width + 14;
      /* P2-1(#682 뮤즈): 구역 레일 탭(HTML, 상단 ~96px) 뒤에 가려지지 않게 안전 y 로 이동 */
      var y = watching ? 8 : 118;
      ctx.fillStyle = 'rgba(10,16,32,.82)'; roundRect(8, y, tw, 18, 9); ctx.fill();
      ctx.strokeStyle = on ? 'rgba(99,224,138,.85)' : 'rgba(170,180,200,.5)'; ctx.lineWidth = 1;
      roundRect(8.5, y + 0.5, tw - 1, 17, 9); ctx.stroke();
      var pulse = on ? (0.82 + 0.18 * Math.sin(tSec * 3)) : 1;
      ctx.globalAlpha = pulse;
      ctx.fillStyle = on ? '#c9ffdd' : '#c9d4e8';
      ctx.fillText(txt, 15, y + 9.5);
      ctx.globalAlpha = 1;
    } catch (e) {}
  }

  function drawStaff(s, z, tSec) {
    var k = STAFF_KINDS[s.kind]; if (!k) return;
    if (s.state === 'seated') return;   /* M6.8.8 착석 직원은 자리 스프라이트(타이핑)로 그려진다 */
    /* M6.9.16 회의 중 직원: 앉은 대신 회의실 좌석에 서서 표시(작은 말풍선은 drawOfficePlan 이 담당) */
    var p=project(s.x+(s._ox||0),s.y,.025);
    var sc = cam.ppu / 46;
    /* 그림자 */
    ctx.fillStyle = 'rgba(0,0,0,.35)';
    ctx.beginPath(); ctx.ellipse(p.x, p.y + 2, 8 * sc, 4 * sc, 0, 0, 6.283); ctx.fill();
    var wMoving = (s.state === 'work' && (s.wMode === 'go' || s.wMode === 'back'));
    var moving = s.state === 'move' || s.state === 'seatwalk' || wMoving || s.state === 'toMeeting' || s.state === 'toDesk' || s.state === 'toSide';
    var dir = 4;
    if (moving && s.vx !== undefined) dir = aliveDirIndex(s.vx, s.vy);
    else if ((s.state === 'work' || s.state === 'patrol')) dir = s.dir || 4;
    var fr = moving ? Math.floor((s.animT * 7.5) % 4) : (Math.floor(tSec * 3 + s.animT * 5) % 2 ? 2 : 0);
    var bob = moving ? -Math.abs(Math.sin(tSec * 7 + s.animT * 3)) * 1.5 * sc : 0;
    if (k.spr) {
      /* 미니로봇 — m67 dumpy 로봇 스프라이트 + 점멸등 */
      drawSpr(k.spr, p.x, p.y + bob, 33 * sc);
      var blink = (Math.floor(tSec * 5 + s.animT * 3) % 2) === 0;
      ctx.fillStyle = blink ? '#ffe066' : '#ff6a6a';
      ctx.beginPath(); ctx.arc(p.x + 6 * sc, p.y - 13 * sc + bob, 2.1 * sc, 0, 6.283); ctx.fill();
    } else if(drawHuman(state.cur===4?'banker':(state.cur===1||state.cur===3?'office':(s.kind==='engineer'?'engineer':'factory')),dir,moving?Math.floor(s.animT*8)%8:8,p.x,p.y,35*sc)){
      // Same human proportions + fabric/role-specific uniform, rendered in world direction.
    } else if(state.cur>=3){
      drawBusinessPerson({x:p.x,y:p.y+bob},30*sc,state.cur===3?'#596e9d':'#657b82',tSec,moving,s.animT);
    } else {
      var key = (s.kind === 'engineer' ? 'wo' : k.frame) + '_' + dir + '_' + fr;
      if (!drawAlive(key, p.x, p.y + bob, 30 * sc)) {
        /* 폴백 작업자 (아틀라스 미로드 시) */
        ctx.fillStyle = s.kind === 'engineer' ? '#ff9d5c' : '#ffd35c';
        ctx.beginPath(); ctx.arc(p.x, p.y - 12 * sc, 5 * sc, 0, 6.283); ctx.fill();
        ctx.fillStyle = '#2a3556'; ctx.fillRect(p.x - 4 * sc, p.y - 8 * sc, 8 * sc, 10 * sc);
      }
      if (s.kind === 'engineer') {
        ctx.font = '900 8px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#9fe8ff'; ctx.fillText('🔧', p.x, p.y - 26 * sc + bob);
      }
    }
    if (s.state === 'work') {
      /* 작업 중 표시 (반짝) — 자리 이동·정비 점검(wMode tap/go/back) 중에는 렌치 톡톡 */
      if (!k.spr && (s.wMode === 'tap' || s.wMode === 'go' || s.wMode === 'back')) {
        var tapW = Math.abs(Math.sin(tSec * 9 + s.animT * 4)) * 3.0 * sc;
        ctx.font = '900 ' + Math.round(10 * sc + 4) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('🔧', p.x + 8 * sc, p.y - 16 * sc - tapW);
        var wp = ((tSec * 2.2 + s.animT) % 1);
        if (wp < 0.45) {
          ctx.globalAlpha = 1 - wp / 0.45; ctx.fillStyle = '#fff3a8';
          ctx.beginPath(); ctx.arc(p.x + 8 * sc + Math.cos(wp * 9) * 5 * sc, p.y - 16 * sc - tapW + Math.sin(wp * 9) * 4 * sc, 1.6 * sc, 0, 6.283); ctx.fill();
          ctx.globalAlpha = 1;
        }
      } else {
        var sp = (tSec * 1.6 + s.animT) % 1;
        if (sp < 0.3) {
          ctx.globalAlpha = 1 - sp / 0.3;
          ctx.fillStyle = '#fff6b0';
          ctx.beginPath(); ctx.arc(p.x + 9 * sc, p.y - 16 * sc, 1.8 * sc, 0, 6.283); ctx.fill();
          ctx.globalAlpha = 1;
        }
      }
    } else if (s.state === 'patrol') {
      /* M6.8.4 순회 정비 — 렌치 톡톡 + 작은 스파크 + 체크 표시 */
      var tap = Math.abs(Math.sin(tSec * 9 + s.animT * 4)) * 3.2 * sc;
      ctx.font = '900 ' + Math.round(10 * sc + 4) + 'px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('🔧', p.x + (s.dir === 2 || s.dir === 3 ? 9 : -9) * sc, p.y - 15 * sc - tap);
      for (var pk = 0; pk < 3; pk++) {
        var pp2 = ((tSec * 2.4 + pk * 0.37 + s.animT) % 1);
        if (pp2 > 0.5) continue;
        ctx.globalAlpha = 1 - pp2 * 2;
        ctx.fillStyle = pk % 2 ? '#fff3a8' : '#9fe8ff';
        var sa = pk * 2.1 + tSec * 2;
        ctx.beginPath(); ctx.arc(p.x + (s.dir === 2 || s.dir === 3 ? 10 : -10) * sc + Math.cos(sa) * 5 * sc, p.y - 15 * sc - tap + Math.sin(sa) * 4 * sc, 1.5 * sc, 0, 6.283); ctx.fill();
        ctx.globalAlpha = 1;
      }
      var ck = (tSec * 0.85 + s.animT) % 1;
      if (ck < 0.34) {
        ctx.globalAlpha = 1 - ck / 0.34;
        ctx.fillStyle = '#8ff0a8'; ctx.font = '900 ' + Math.round(11 * sc + 3) + 'px Pretendard, sans-serif';
        ctx.fillText('✓', p.x + 11 * sc, p.y - 28 * sc - ck * 5 * sc);
        ctx.globalAlpha = 1;
      }
    }
  }

  function queuePosition(t,i){
    var col=i%3,row=Math.floor(i/3);return {x:t.x+(col-1)*.22,y:t.y+(row-.5)*.32};
  }
  function drawToken(t, qidx, sc, tSec) {
    var waiting=t.state==='queue'||t.state==='hold',q=waiting?queuePosition(t,qidx||0):t;
    var p=project(q.x,q.y,0.025);
    if(state.cur>=3){
      var k=cam.ppu/46,ox=0,oy=0;
      var next=t.path&&t.path[t.pi],walk=t.state==='move',di=next?aliveDirIndex(next[0]+.5-t.x,next[1]+.5-t.y):1;
      if(drawHuman('office',di,walk?Math.floor((tSec*8+(t.x+t.y))%8):8,p.x,p.y,26*k))return;
      var bob=t.state==='move'?-Math.abs(Math.sin(tSec*7+(t.x+t.y)*3))*1.4*k:0, color=state.cur===3?'#b6b2e4':'#829eb9';
      ctx.fillStyle='rgba(0,0,0,.32)';ctx.beginPath();ctx.ellipse(p.x+ox,p.y+oy,5*k,2.4*k,0,0,6.283);ctx.fill();
      // Real customer token, not a cargo box: head, jacket, swinging legs, ticket/transaction in hand.
      ctx.fillStyle='#2d3947';ctx.fillRect(p.x+ox-2.5*k,p.y+oy-7*k+bob,2*k,6*k);ctx.fillRect(p.x+ox+.5*k,p.y+oy-7*k-bob,2*k,6*k);
      ctx.fillStyle=color;roundRect(p.x+ox-4*k,p.y+oy-17*k+bob,8*k,10*k,2*k);ctx.fill();ctx.fillStyle='#e1bc99';ctx.beginPath();ctx.arc(p.x+ox,p.y+oy-20*k+bob,3.5*k,0,6.283);ctx.fill();
      ctx.fillStyle='#edf3f4';ctx.fillRect(p.x+ox+3*k,p.y+oy-13*k+bob,3.5*k,4*k);return;
    }
    var sc2 = cam.ppu / 46;
    var T = tiersOf(state.cur);
    var ti = clamp(Math.round(Number(t.tier) || 0), 0, T.length - 1);
    var tier = T[ti];
    var size = (5.2 + ti * 0.9) * sc2;
    var glow = ti >= 2 ? 0.55 : (ti === 1 ? 0.25 : 0);
    if (t.state === 'queue' || t.state === 'hold') {
      /* 문 앞·도크 앞에 쌓이는 대기 상자 — 병목이 보인다 */
      var ox=0,oy=0;
      ctx.fillStyle = 'rgba(0,0,0,.3)';
      ctx.beginPath(); ctx.ellipse(p.x + ox, p.y + oy + 2, 6 * sc2, 3 * sc2, 0, 0, 6.283); ctx.fill();
      drawTierBox(p.x + ox, p.y + oy, size, ti, tier, glow, tSec);
      return;
    }
    ctx.fillStyle = 'rgba(0,0,0,.3)';
    ctx.beginPath(); ctx.ellipse(p.x, p.y + 2, 6 * sc2, 3 * sc2, 0, 0, 6.283); ctx.fill();
    var bob = Math.abs(Math.sin(tSec * 9 + t.x * 3)) * 1.2 * sc2;
    if(state.cur===2){
      var nxt=t.path&&t.path[t.pi],dx=nxt?nxt[0]+.5-t.x:1,dz=nxt?nxt[1]+.5-t.y:0,ll=Math.hypot(dx,dz)||1;
      dx/=ll;dz/=ll;var sx=-dz,sz=dx;
      // Flat deck + 4 grounded rubber wheels; travel direction follows the actual path.
      var corners=[[-1,-1],[1,-1],[1,1],[-1,1]];
      for(var wi=0;wi<corners.length;wi++){
        var c=corners[wi],wp=project(t.x+dx*c[0]*.14+sx*c[1]*.12,t.y+dz*c[0]*.14+sz*c[1]*.12,.015);
        ctx.fillStyle='#202829';ctx.beginPath();ctx.ellipse(wp.x,wp.y+.7*sc2,2.4*sc2,1.55*sc2,0,0,6.283);ctx.fill();
      }
      var ap=project(t.x,t.y,.075);ctx.beginPath();
      for(var ci=0;ci<corners.length;ci++){var co=corners[ci],v=project(t.x+dx*co[0]*.19+sx*co[1]*.15,t.y+dz*co[0]*.19+sz*co[1]*.15,.075);if(ci===0)ctx.moveTo(v.x,v.y);else ctx.lineTo(v.x,v.y);}
      ctx.closePath();ctx.fillStyle='#d9b74f';ctx.fill();ctx.strokeStyle='#5e624b';ctx.lineWidth=.75;ctx.stroke();
      drawTierBox(ap.x,ap.y,size,ti,tier,glow,tSec);if(t.contract){ctx.fillStyle='#d7e9bb';ctx.fillRect(ap.x-size*.42,ap.y-size*.8,size*.84,1.5*sc2);}
      diag.corridorRender.carts++;return;
    }
    drawTierBox(p.x, p.y - bob, size, ti, tier, glow, tSec);
    if(t.contract){ctx.fillStyle='#d7e9bb';ctx.fillRect(p.x-size*.42,p.y-bob-size*.80,size*.84,1.5*sc2);}
  }

  function drawSlotsUnder(z, tSec) {
    var slots = getSlots();
    var pulse = 0.55 + 0.45 * Math.sin(tSec * 3.4);
    /* M6.9.16 — 사무/은행 구역은 파란 ＋ 복도 슬롯 숨김(오픈 플로어 평면) */
    var hideCorr = isOfficeZone(state.cur) || isBankZone(state.cur);
    /* 복도 연장 슬롯 (파란 ＋) */
    for (var i = 0; i < (hideCorr ? 0 : slots.corridorSlots.length); i++) {
      var s = slots.corridorSlots[i];
      diamond(s.x, s.y, s.x + 1, s.y + 1, 0);
      ctx.fillStyle = 'rgba(110,190,255,' + (0.08 + 0.06 * pulse) + ')'; ctx.fill();
      ctx.strokeStyle = 'rgba(120,200,255,' + (0.55 + 0.35 * pulse) + ')'; ctx.lineWidth = 1.4; ctx.setLineDash([4, 3]);
      diamond(s.x + 0.06, s.y + 0.06, s.x + 0.94, s.y + 0.94, 0); ctx.stroke(); ctx.setLineDash([]);
      var p = project(s.x + 0.5, s.y + 0.5, 0);
      ctx.fillStyle = 'rgba(190,230,255,.95)'; ctx.font = '900 ' + Math.max(11, 14 * cam.ppu / 46) + 'px Pretendard, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('＋', p.x, p.y);
    }
    /* 공정실 슬롯 점선 2×2 블록 */
    for (var r = 0; r < slots.roomSlots.length; r++) {
      var q = slots.roomSlots[r];
      diamond(q.bx, q.by, q.bx + 2, q.by + 2, 0);
      ctx.fillStyle = 'rgba(255,211,92,' + (0.07 + 0.05 * pulse) + ')'; ctx.fill();
      ctx.strokeStyle = 'rgba(255,211,92,' + (0.55 + 0.35 * pulse) + ')'; ctx.lineWidth = 1.6; ctx.setLineDash([6, 4]);
      diamond(q.bx + 0.05, q.by + 0.05, q.bx + 1.95, q.by + 1.95, 0); ctx.stroke(); ctx.setLineDash([]);
    }
  }
  function drawSlotsBadges(z, tSec) {
    var slots = getSlots();
    for (var r = 0; r < slots.roomSlots.length; r++) {
      var q = slots.roomSlots[r];
      var c = project(q.bx + 1, q.by + 1, 0);
      var rad = Math.max(10, 14 * cam.ppu / 46);
      ctx.fillStyle = 'rgba(38,30,10,.85)'; ctx.beginPath(); ctx.arc(c.x, c.y, rad, 0, 6.283); ctx.fill();
      ctx.strokeStyle = 'rgba(255,211,92,.95)'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.arc(c.x, c.y, rad, 0, 6.283); ctx.stroke();
      ctx.fillStyle = '#ffe08a'; ctx.font = '900 ' + Math.round(rad * 1.3) + 'px Pretendard, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('＋', c.x, c.y + 1);
    }
  }

  /* ======================================================================
   * 10) 입력 — 탭 (슬롯·방), 드래그 팬, 핀치 줌 (m3_view 제스처 계승)
   * ====================================================================== */
  var ptrs = {}, drag = null, pinch = null;

  function localXY(e) {
    var r = viewport.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  }
  function hitSlot(sx, sy) {
    var z = activeZone(); if (!z.unlocked) return null;
    var slots = getSlots();
    var rad = Math.max(20, cam.ppu * 0.52);
    var best = null, bd = rad;
    var hideCorr = isOfficeZone(state.cur) || isBankZone(state.cur);
    for (var i = 0; i < (hideCorr ? 0 : slots.corridorSlots.length); i++) {
      var s = slots.corridorSlots[i]; var p = project(s.x + 0.5, s.y + 0.5, 0);
      var d = Math.hypot(p.x - sx, p.y - sy); if (d < bd) { bd = d; best = { kind: 'corridor', slot: s }; }
    }
    for (var r = 0; r < slots.roomSlots.length; r++) {
      var q = slots.roomSlots[r]; var c = project(q.bx + 1, q.by + 1, 0);
      var d2 = Math.hypot(c.x - sx, c.y - sy); if (d2 < bd) { bd = d2; best = { kind: 'room', slot: q }; }
    }
    return best;
  }
  function hitRoom(sx, sy) {
    var z = activeZone(); if (!z.unlocked) return null;
    var tileW = 2 * SQ * cam.ppu, tileH = 2 * SQ * SEL * cam.ppu;
    var rooms = z.rooms.slice().sort(function (a, b) { return (b.bx + b.by) - (a.bx + a.by); });
    for (var i = 0; i < rooms.length; i++) {
      var r = rooms[i];
      var c = project(r.bx + 1, r.by + 1, 0);
      if (Math.abs(sx - c.x) <= tileW * 1.0 && sy <= c.y + tileH * 0.5 && sy >= c.y - tileH * 2.6) return r;
    }
    return null;
  }
  function hitDock(sx, sy) {
    var z = activeZone(); if (!z.unlocked || !z.dock) return false;
    var c = project(z.dock.x + 0.5, z.dock.y + 0.5, 0.2);
    var tileW = 2 * SQ * cam.ppu;
    return Math.abs(sx - c.x) <= tileW * 0.62 && sy <= c.y + tileW * 0.45 && sy >= c.y - tileW * 1.15;
  }
  /* M6.8.8 — 소프트 공정실 3석 자리 탭 판정(베이크 앵커 head 기준, 자리끼리 안 겹침) */
  function hitSeat(sx, sy) {
    var z = activeZone(); if (!z.unlocked || state.cur !== SOFT_ZONE) return null;
    if (!(soft8Ready && soft8Img && SOFT8 && SOFT8.rooms && SOFT8.anchors)) return null;
    var tileW = 2 * SQ * cam.ppu, tileH = 2 * SQ * SEL * cam.ppu, sw = tileW * 1.7, k = sw / (SOFT8.designW || 144);
    var rooms = z.rooms.slice().sort(function (a, b) { return (b.bx + b.by) - (a.bx + a.by); });
    var best = null, bd = 1e9;
    for (var ri = 0; ri < rooms.length; ri++) {
      var r = rooms[ri]; var def = roomDef(SOFT_ZONE, r); if (!isSoftDef(def)) continue;
      var rm = SOFT8.rooms[soft8TypeOf(def)]; if (!rm || !rm.seats) continue;
      var onA = SOFT8.anchors[rm.on[0]]; if (!onA || !onA.head) continue;
      var center = project(r.bx + 1, r.by + 1, 0);
      var T = { left: center.x - (SOFT8.ax || 96) * k, top: (center.y + tileH * 0.25) - (SOFT8.ay || 256) * k, k: k };
      for (var i = 0; i < SOFT_SEATS; i++) {
        var dxCell = soft8ShiftPx(rm, i);
        var hx = T.left + (onA.head[0][0] + dxCell) * k, hy = T.top + onA.head[0][1] * k;
        if (sx >= hx - 24 * k && sx <= hx + 24 * k && sy >= hy - 24 * k && sy <= hy + 52 * k) {
          var d = Math.abs(sx - hx) + Math.abs(sy - (hy + 14 * k)) * 0.1;
          if (d < bd) { bd = d; best = { uid: r.uid, idx: i }; }
        }
      }
    }
    return best;
  }
  function tapAt(sx, sy) {
    if(watching)return;
    if (!state) return;
    /* M6.9.0: 소프트회사 버그 직접 탭 → 즉시 제거 + 소액 보너스 */
    if (state.cur === SOFT_ZONE) { var hb = hitBug(sx, sy); if (hb >= 0) { tapBug(hb); return; } }
    /* M6.8.3: 설비 위 병목 배지/아이콘 탭 → 해결 가이드 카드 */
    var bk = hitBnBadge(sx, sy);
    if (bk) { openBnGuide(bk); return; }
    if (hitDock(sx, sy)) { sfx('tap'); openWhModal(); return; }
    var hs = hitSlot(sx, sy);
    if (hs) {
      if (hs.kind === 'corridor') extendCorridor(hs.slot.x, hs.slot.y);
      else { sfx('tap'); openBuildModal(hs.slot.key); }
      return;
    }
    /* M6.8.8: 빈 책상(자리) 원터치 탭 → 그 자리 채용 카드 */
    var hs8 = hitSeat(sx, sy);
    if (hs8) { sfx('tap'); openSeatModal(hs8.uid, hs8.idx); return; }
    var hr = hitRoom(sx, sy);
    if (hr) { sfx('tap'); openRoomModal(hr.uid); return; }
  }

  function pointerDown(e) {
    if (e.target && e.target !== viewport && e.target !== cvs) return;
    var p = localXY(e);
    ptrs[e.pointerId] = { x: p.x, y: p.y };
    try { if (viewport.setPointerCapture) viewport.setPointerCapture(e.pointerId); } catch (er) {}
    if (Object.keys(ptrs).length === 2) {
      var arr = Object.keys(ptrs).map(function (k) { return ptrs[k]; });
      var mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
      pinch = { d: Math.max(24, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y)), ppu: cam.ppuT, ground: unproject(mx, my) };
      drag = null; return;
    }
    if (Object.keys(ptrs).length > 2) return;
    drag = { sx: p.x, sy: p.y, lx: p.x, ly: p.y, dist: 0, moved: false };
  }
  function pointerMove(e) {
    var p = localXY(e); var cur = ptrs[e.pointerId]; if (!cur) return;
    var dx = p.x - cur.x, dy = p.y - cur.y; cur.x = p.x; cur.y = p.y;
    var ids = Object.keys(ptrs);
    if (ids.length === 2 && pinch) {
      var arr = ids.map(function (k) { return ptrs[k]; });
      var d = Math.max(1, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y));
      cam.ppuT = clamp(pinch.ppu * (d / pinch.d), PPU_MIN, PPU_MAX);
      cam.ppu += (cam.ppuT - cam.ppu) * 0.5;
      var mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
      var gnow = unproject(mx, my);
      if (gnow && pinch.ground) {
        cam.gx = clamp(cam.gx + (pinch.ground.x - gnow.x), -2, COLS + 2);
        cam.gz = clamp(cam.gz + (pinch.ground.z - gnow.z), -2, ROWS + 2);
        cam.tx = cam.gx; cam.tz = cam.gz;
      }
      return;
    }
    if (!drag) return;
    drag.dist += Math.hypot(dx, dy);
    if (drag.dist > 7) drag.moved = true;
    if (drag.moved) panByPixels(dx, dy);
  }
  function pointerUp(e) {
    var p = localXY(e);
    delete ptrs[e.pointerId];
    if (Object.keys(ptrs).length < 2) pinch = null;
    if (!drag) return;
    var d = drag; drag = null;
    if (!d.moved) tapAt(p.x, p.y);
  }
  function pointerCancel(e) { delete ptrs[e.pointerId]; if (Object.keys(ptrs).length < 2) pinch = null; drag = null; }
  function wheel(e) {
    if (e && e.preventDefault) e.preventDefault();
    cam.ppuT = clamp(cam.ppuT * Math.exp(-(e.deltaY || 0) * 0.0012), PPU_MIN, PPU_MAX);
  }

  /* ======================================================================
   * 11) 메인 루프 · 부트
   * ====================================================================== */
  var lastTs = 0, hudAt = 0, saveAt = 0, booted = false;
  function loop(ts) {
    if (!booted) return;
    if (!freezeSim) {
      var dt = lastTs ? Math.min(0.1, (ts - lastTs) / 1000) : 0.016;
      lastTs = ts;
      try { tick(dt); } catch (e) { diag.errors.push('tick:' + String(e && e.message || e).slice(0, 120)); }
      try { drawScene(ts); } catch (e2) { if (diag.errors.length < 8) diag.errors.push('draw:' + String(e2 && e2.message || e2).slice(0, 120)); }
      if (ts - hudAt > 250) {
        hudAt = ts;
        try { renderHUD(); renderDock(); } catch (e3) {}
        try { refreshBottlenecks(); } catch (e5) {}
      }
      if (!holdSave && ts - saveAt > 2500) { saveAt = ts; try { saveNow(); } catch (e4) {} }
    }
    requestAnimationFrame(loop);
  }

  function boot() {
    if (booted) return;
    cvs = $('cityCanvas'); viewport = $('viewport');
    if (!cvs || !viewport) return;
    viewport.style.touchAction = 'none';
    ctx = cvs.getContext('2d');
    if (!ctx) return;
    function resize() {
      var dpr = Math.min(2, window.devicePixelRatio || 1);
      var w = viewport.clientWidth || 384, h = viewport.clientHeight || 520;
      cvs.width = Math.max(1, Math.floor(w * dpr)); cvs.height = Math.max(1, Math.floor(h * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      VW = w; VH = h;
    }
    resize();
    window.addEventListener('resize', resize);
    ensureAtlas();
    ensureThumbCss();

    var loaded = loadState();
    if (loaded) { state = loaded; holdSave = false; } else { newGame(); }
    diag.loaded = !!loaded;
    if (loaded && loaded.__softConverted) { try { saveNow(true); } catch (eConv) {} }   /* 구 소프트 박스/트럭 → 프로젝트 완성도 1회 변환 저장 */

    renderRail(); renderHUD(); renderDock(); refreshBottlenecks();
    centerCamera();
    if (!state.zones[state.cur].unlocked) showLock(state.cur); else hideLock();

    /* 이벤트 바인딩 */
    $('bnChip').addEventListener('click', function () {
      var list = refreshBottlenecks(); if (!list.length) return;
      openBnGuide(list[0].key);
    });
    $('bnBg').addEventListener('click', function (e) {
      if (e.target === $('bnBg')) { closeBnGuide(); return; }
      var b = e.target && e.target.closest ? e.target.closest('[data-bnact]') : null; if (!b || b.disabled) return;
      var act = b.getAttribute('data-bnact');
      if (act === 'close') { closeBnGuide(); return; }
      if (act === 'next') {
        var list = refreshBottlenecks(); if (!list.length) return;
        bnGuide.idx = (bnGuide.idx + 1) % list.length; bnGuide.key = list[bnGuide.idx].key; bnGuide.lastName = list[bnGuide.idx].name; bnGuide.sig = ''; bnGuide.flash = null;
        focusBn(list[bnGuide.idx]); renderBnGuide(list, true); sfx('tap'); return;
      }
      /* 같은 병목·같은 버튼 연타(250ms 내)는 1회만 실행 — 실수 이중 구매/알림 도배 방지 */
      var tapSig = bnGuide.key + '|' + act + '|' + (b.getAttribute('data-kind') || '');
      var tn = nowMs();
      if (bnGuide.lastTapSig === tapSig && (tn - bnGuide.lastTapAt) < 250) return;
      bnGuide.lastTapSig = tapSig; bnGuide.lastTapAt = tn;
      /* 액션 직후 수치 변화 연출용 사전 스냅샷 */
      var curBn = bnFind(bnCache.list, bnGuide.key);
      var m0 = bnMetricOf(curBn);
      if (act === 'seatHire') {
        var ruid = b.getAttribute('data-uid');
        var zq = activeZone(); var rq = roomByUid(zq, ruid);
        var beforeS = rq ? softSeatedCount(rq) : 0;
        var openIdx = rq ? softSeatOpen(rq) : -1;
        var okS = (rq && openIdx >= 0) ? seatHire(ruid, openIdx, b.getAttribute('data-kind') || SEAT_HIRE_KIND) : false;
        if (okS) { try { tick(0.02); } catch (e) {} bnFeedback('🪑 개발자 채용! 처리 속도 ' + seatGainShort(beforeS) + ' · 착석 ' + beforeS + '→' + (beforeS + 1) + '/' + SOFT_SEATS + '명'); }
      } else if (act === 'hire') {
        var kind = b.getAttribute('data-kind');
        var okA = hire(kind);
        if (okA) {
          try { tick(0.02); } catch (e) {}
          var m1 = bnMetricOf(curBn);
          var nm = kind === 'worker' ? '👷 작업자' : (kind === 'robot' ? '🤖 로봇' : (kind === 'courier' ? '🚚 운송직원' : (kind === 'cleaner' ? '🧹 청소직원' : '🧑‍🔧 엔지니어')));
          var msg;
          if (kind === 'courier' || kind === 'cleaner') {
            var zc = activeZone(); var cc1 = courierCount(zc), cl1 = cleanerCount(zc);
            msg = nm + ' 고용! 운송 ' + (kind === 'courier' ? (cc1 - 1) + '→' + cc1 : cc1) + '명 · 청소 ' + (kind === 'cleaner' ? (cl1 - 1) + '→' + cl1 : cl1) + '명';
          } else if (m0 && m1 && typeof m0.rate === 'number' && typeof m1.rate === 'number') {
            msg = nm + ' 투입! 작업자 ' + m0.staff + '→' + m1.staff + '명 · ' + m0.rate.toFixed(2) + '→' + m1.rate.toFixed(2) + '건/초';
          } else msg = nm + ' 투입! 처리 속도 상승';
          bnFeedback(msg);
        }
      } else if (act === 'upgrade') {
        var okU = upgradeRoom(b.getAttribute('data-uid'), true);
        if (okU) {
          var m1u = bnMetricOf(curBn);
          bnFeedback('⬆️ 업그레이드! ' + (m0 ? m0.rate.toFixed(2) : '?') + '→' + (m1u ? m1u.rate.toFixed(2) : '?') + '건/초 (+22%)');
        }
      } else if (act === 'whUp') {
        var zU = activeZone(); var c0 = whCapOf(zU);
        if (upgradeWh(true)) bnFeedback('🏭 확장! ' + c0 + '→' + whCapOf(zU) + '칸 (+' + WH_CAP_STEP + '칸 여유)');
      } else if (act === 'whMax') {
        toast('🏆 창고가 이미 최대 용량이에요');
      }
      bnGuide.sig = '';
      refreshBottlenecks();
    });
    viewport.addEventListener('pointerdown', pointerDown);
    viewport.addEventListener('pointermove', pointerMove);
    viewport.addEventListener('pointerup', pointerUp);
    viewport.addEventListener('pointercancel', pointerCancel);
    viewport.addEventListener('wheel', wheel, { passive: false });
    $('zoomInBtn').addEventListener('click', function () { zoomStep(1.22); });
    $('watchBtn').addEventListener('click',function(){setWatch(!watching);});
    $('newsBtn').addEventListener('click',openNews);
    $('zoomOutBtn').addEventListener('click', function () { zoomStep(1 / 1.22); });
    $('centerBtn').addEventListener('click', function () { centerCamera(); });
    $('zoneRail').addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-zone]') : null;
      if (!b) return; sfx('tap'); switchZone(Number(b.getAttribute('data-zone')));
    });
    $('zoneLock').addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-act]') : null;
      if (!b) return;
      var act = b.getAttribute('data-act');
      if (act === 'unlock') unlockZone(Number(b.getAttribute('data-zone')));
      else if (act === 'backzone') switchZone(0);
    });
    $('sheetBg').addEventListener('click', function (e) { if (e.target === $('sheetBg')) closeSheet(); });
    $('sheetClose').addEventListener('click', closeSheet);
    $('sheetBody').addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-act]') : null;
      if (!b) return;
      var act = b.getAttribute('data-act');
      if (act === 'build') {
        if (buildRoom(curSlotKey, b.getAttribute('data-def'))) {
          /* P2-2(#682 뮤즈): 건설 후 같은 시트에서 다른 시설을 눌러도 '지을 수 없는 자리'가 뜨지 않게
             슬롯을 즉시 갱신 — 남은 슬롯이 있으면 시트를 새로 그리고, 없으면 닫는다. */
          var rest = getSlots().roomSlots;
          if (rest.length) openBuildModal(rest[0].key);
          else closeSheet();
        }
      } else if (act === 'upgrade') {
        upgradeRoom(b.getAttribute('data-uid'));
      } else if (act === 'hire') {
        if (hire(b.getAttribute('data-kind'))) openHireModal();
      } else if (act === 'seatHire') {
        if (seatHire(b.getAttribute('data-uid'), Number(b.getAttribute('data-seat')), b.getAttribute('data-kind'))) closeSheet();
      } else if (act === 'seatFire') {
        if (seatFire(b.getAttribute('data-uid'), Number(b.getAttribute('data-seat')))) closeSheet();
      } else if (act === 'draftHire') {
        draftHire(Number(b.getAttribute('data-i')));
      } else if (act === 'draftReroll') {
        draftReroll();
      } else if (act === 'projTier') {
        setProjectTier(Number(b.getAttribute('data-tier')));
      } else if (act === 'openDraft') {
        openDraftModal(softDraftPref);
      } else if (act === 'openHire') {
        openHireModal();
      } else if (act === 'tier') {
        switchTier(b.getAttribute('data-uid'), Number(b.getAttribute('data-tier')));
      } else if (act === 'whUp') {
        upgradeWh();
      } else if(act==='bankPolicy'){setBankPolicy(Number(b.getAttribute('data-policy')));}
      else if(act==='openBuild'){openNearestBuild();}
      else if(act==='extendNearest'){if(extendCorridor(Number(b.getAttribute('data-x')),Number(b.getAttribute('data-y'))))openNearestBuild();}
      else if (act === 'whHireCourier') {
        if (hire('courier')) openWhModal();
      }
    });
    $('hireBtn').addEventListener('click', function () { sfx('tap'); if (state.cur === SOFT_ZONE) openDraftModal(null); else openHireModal(); });
    $('serverQuick').addEventListener('click',openServerModal);
    $('buildBtn').addEventListener('click', function () { sfx('tap'); openNearestBuild(); });
    var whInfoEl = $('whInfo'); if (whInfoEl) whInfoEl.addEventListener('click', function () { sfx('tap'); openWhModal(); });
    var pjCardEl = $('pjCard'); if (pjCardEl) pjCardEl.addEventListener('click', function () { sfx('tap'); if (state.cur === SOFT_ZONE) openProjectModal(); });
    try { window.addEventListener('beforeunload', function () { saveNow(); }); } catch (e) {}
    try { document.addEventListener('visibilitychange', function () { if (document.hidden) saveNow(); }); } catch (e) {}

    booted = true;
    lastTs = 0;
    requestAnimationFrame(loop);

    /* QA/디버그 훅 */
    window.__CITY680__ = {
      build: BUILD, diag: diag,
      state: function () { return state; },
      slotList: function () {
        var s = getSlots();
        return { corridor: s.corridorSlots.map(function (q) { return { x: q.x, y: q.y }; }),
                 room: s.roomSlots.map(function (q) { return { key: q.key, bx: q.bx, by: q.by, side: q.side }; }) };
      },
      slotScreen: function (kind, i) {
        var s = getSlots(); var r = viewport.getBoundingClientRect();
        if (kind === 'corridor') { var q = s.corridorSlots[i]; if (!q) return null; var p = project(q.x + 0.5, q.y + 0.5, 0); return { x: r.left + p.x, y: r.top + p.y }; }
        var q2 = s.roomSlots[i]; if (!q2) return null; var p2 = project(q2.bx + 1, q2.by + 1, 0); return { x: r.left + p2.x, y: r.top + p2.y };
      },
      roomScreen: function (uid) {
        var z = activeZone(); var rm = roomByUid(z, uid); if (!rm) return null;
        var dd = roomDoor(rm); var r = viewport.getBoundingClientRect(); var p = project(dd.dx + 0.5, dd.dy + 0.5, 0);
        return { x: r.left + p.x, y: r.top + p.y };
      },
      networkInfo:function(){return networkProgress(state);},receiptInfo:function(){return Object.assign({active:Object.keys(incomeFloats).length},receiptDiag);},
      switchZone: switchZone, unlockZone: unlockZone, extendCorridor: extendCorridor, buildRoom: buildRoom,
      upgradeRoom: upgradeRoom, hire: hire, saveNow: saveNow,
      debugSetCash: function (v) { state.cash = v; renderHUD(); },
      tick: function (dt) { tick(dt); },
      centerCamera: centerCamera, setCam: function (o) { if (o.ppu) { cam.ppuT = cam.ppu = o.ppu; } if (o.gx !== undefined) { cam.gx = cam.tx = o.gx; } if (o.gz !== undefined) { cam.gz = cam.tz = o.gz; } },
      counters: function () { return { sprDrawn: sprDrawn, aliveDrawn: aliveDrawn, atlasReady: atlasReady, aliveReady: aliveReady, atlasErr: atlasErr, aliveErr: aliveErr,
        overlayReady: overlayReady, overlayErr: overlayErr, overlayDrawn: overlayDrawn,
        liveReady: liveReady, liveErr: liveErr, liveDrawn: liveDrawn,
        softReady: softReady, softErr: softErr, softDrawn: softDrawn,
        soft8Ready: soft8Ready, soft8Err: soft8Err, soft8Drawn: soft8Drawn,
        softFxScreens: softFxScreens, softFxType: softFxType, softFxBubble: softFxBubble, softFxBoost: softFxBoost }; },
      resetCounters: function () { sprDrawn = 0; aliveDrawn = 0; overlayDrawn = 0; liveDrawn = 0; softDrawn = 0; soft8Drawn = 0; roomsDrawn = 0;
        softFxScreens = 0; softFxType = 0; softFxBubble = 0; softFxBoost = 0; sprSeen = {}; },
      sprSeen: function () { var o = {}; for (var k in sprSeen) o[k] = sprSeen[k]; return o; },
      /* M6.8.2 QA: 구역 공정실별 스프라이트 키·애니메이션·오버레이 적용·프레임 완비 여부 */
      spriteMap: function (zi) {
        var zc = ZONES[zi === undefined ? state.cur : zi];
        return zc.facs.map(function (f) {
          var ovr = !!(OVERLAY && OVERLAY.sprites && sprRecOf(OVERLAY, f.spr));
          var fr = [], allFr = true;
          if (f.anim && IND_ANIM[f.anim]) {
            var sq = IND_ANIM[f.anim].seq, mx = 0;
            for (var i = 0; i < sq.length; i++) if (sq[i] > mx) mx = sq[i];
            for (var j = 1; j <= mx; j++) { var k2 = f.spr + '_' + j; fr.push(k2); if (!(OVERLAY && OVERLAY.sprites && OVERLAY.sprites[k2])) allFr = false; }
          }
          return { id: f.id, name: f.name, spr: f.spr, anim: f.anim || null, overlay: ovr, frames: fr, overlayAllFrames: ovr && allFr,
                   baseOverlayKey: !!(OVERLAY && OVERLAY.sprites && OVERLAY.sprites[f.spr]) };
        });
      },
      atlasInfo: function () {
        return { baseCount: (ATLAS && ATLAS.count) || 0, overlayCount: (OVERLAY && OVERLAY.count) || 0,
                 overlayModels: (OVERLAY && OVERLAY.models) || [], overlayKeys: (OVERLAY && OVERLAY.sprites) ? Object.keys(OVERLAY.sprites) : [],
                 overlayReady: overlayReady, overlayErr: overlayErr,
                 liveCount: (LIVE && LIVE.count) || 0, liveModels: (LIVE && LIVE.models) || [],
                 liveKeys: (LIVE && LIVE.sprites) ? Object.keys(LIVE.sprites) : [],
                 liveReady: liveReady, liveErr: liveErr,
                 softCount: (SOFT && SOFT.count) || 0, softModels: (SOFT && SOFT.models) || [], softKeys: (SOFT && SOFT.sprites) ? Object.keys(SOFT.sprites) : [],
                 softAnchors: (SOFT && SOFT.anchors) ? Object.keys(SOFT.anchors) : [], softReady: softReady, softErr: softErr,
                 soft8Count: (SOFT8 && SOFT8.count) || 0, soft8Keys: (SOFT8 && SOFT8.sprites) ? Object.keys(SOFT8.sprites) : [],
                 soft8Rooms: (SOFT8 && SOFT8.rooms) ? Object.keys(SOFT8.rooms) : [], soft8Ready: soft8Ready, soft8Err: soft8Err, industryCount:(INDUSTRY&&INDUSTRY.count)||0, industryModels:(INDUSTRY&&INDUSTRY.models)||[], industryReady:industryReady,industryErr:industryErr,industryDrawn:industryDrawn,materialReady:materialReady,materialDrawn:materialDrawn,groundBuilds:groundBuilds,groundCached:Object.keys(groundCache).length,humanReady:humanReady,humanDrawn:humanDrawn,humanCount:(HUMANS&&HUMANS.count)||0,roomsReady:roomsReady,roomsErr:roomsErr,roomsDrawn:roomsDrawn,roomsKeys:(ROOMS&&ROOMS.sprites)?Object.keys(ROOMS.sprites):[] };
      },
      stats: function () {
        var z = activeZone();
        return { cash: state.cash, cur: state.cur, rooms: z.rooms.length, corridor: z.corridor.length, staff: z.staff.length,
                 tokens: z.tokens.length, shipped: z.shipped, earned: z.earned, unlocked: state.zones.map(function (zz) { return zz.unlocked; }),
                 maxQueue: maxQueueOf(z), whN: z.wh.n, whVal: z.wh.val, whCap: whCapOf(z), whLv: z.wh.lv, belt: zoneBeltSpeed(z) };
      },
      /* M6.8.1 Factory 레퍼런스 훅 */
      tiers: function (zi) { return tiersOf(zi === undefined ? state.cur : zi).map(function (t) { return { name: t.name, mul: t.mul, cost: t.cost, color: t.color, glyph: t.glyph }; }); },
      switchTier: switchTier, upgradeWh: upgradeWh, openWhModal: openWhModal, openRoomModal: openRoomModal,
      whInfo: function () { var z = activeZone(); return { lv: z.wh.lv, n: z.wh.n, val: z.wh.val, cap: whCapOf(z), autoT: z.wh.autoT, upCost: whUpCost(z) }; },
      whScreen: function () { var z = activeZone(); if (!z.dock) return null; var r = viewport.getBoundingClientRect(); var p = project(z.dock.x + 0.5, z.dock.y + 0.5, 0.1); return { x: r.left + p.x, y: r.top + p.y }; },
      roomInfo: function (uid) {
        var zi = state.cur, z = activeZone(); var r = roomByUid(z, uid); if (!r) return null; var def = roomDef(zi, r); var t = tierOf(zi, r);
        return { uid: r.uid, lv: r.lv, tier: tierIndex(zi, r), tierName: t.name, tierMul: t.mul, tierColor: t.color, per: roomPer(zi, r, def), rate: roomRate(zi, z, r), defId: r.defId };
      },
      debugSpawnBurst: function (n) { var z = activeZone(); var rt = routeOf(z); if (!rt.length || !z.dock) return 0; var k = 0; for (var i = 0; i < (n || 1); i++) { if (z.tokens.length >= MAX_TOKENS) break; spawnToken(state.cur, z, rt[0]); k++; } return k; },
      truckCount: function () { return truckFx.length; },
      /* M6.8.3 병목 해결 가이드 QA 훅 */
      bottlenecks: function () {
        return refreshBottlenecks().map(function (b) {
          var c = {}; for (var k in b) c[k] = b[k]; c.actions = bnActionsOf(b); c.sub = bnSubOf(b); return c;
        });
      },
      bnChip: function () {
        var el = $('bnChip'); if (!el) return null;
        var r = el.getBoundingClientRect();
        return { hidden: !!el.hidden, text: el.innerText.replace(/\n/g, ' ').trim(), cls: el.className,
                 rect: { l: Math.round(r.left), t: Math.round(r.top), r: Math.round(r.right), b: Math.round(r.bottom) } };
      },
      bnGuideState: function () {
        var bg = $('bnBg'), card = $('bnCard');
        var cr = (card && bg && !bg.hidden) ? card.getBoundingClientRect() : null;
        var acts = [];
        if (cr) { var btns = card.querySelectorAll('[data-bnact]'); for (var i = 0; i < btns.length; i++) { var bb = btns[i]; acts.push({ act: bb.getAttribute('data-bnact'), kind: bb.getAttribute('data-kind'), uid: bb.getAttribute('data-uid'), disabled: !!bb.disabled, text: bb.innerText.replace(/\n/g, ' ').trim() }); } }
        return { open: !!(bnGuide.open && bg && !bg.hidden), key: bnGuide.key, idx: bnGuide.idx, total: bnCache.list.length, solved: bnGuide.solved,
                 name: bnGuide.lastName, cardClass: card ? card.className : '', title: card ? ((card.querySelector('.bn-ttl b') || {}).textContent || '') : '',
                 cause: card ? ((card.querySelector('.bn-cause') || {}).textContent || '') : '',
                 sub: card ? ((card.querySelector('.bn-sub') || {}).textContent || '') : '',
                 flash: card ? (((card.querySelector('.bn-flash') || {}).hidden ? '' : (card.querySelector('.bn-flash') || {}).textContent) || '') : '',
                 toast: (function () { var t = $('toast'); return (t && !t.hidden) ? t.textContent : ''; })(),
                 line: card ? ((card.querySelector('.bn-line') || {}).textContent || '') : '', lock: card ? ((card.querySelector('.bn-lock') || {}).textContent || '') : '',
                 acts: acts, rect: cr ? { l: Math.round(cr.left), t: Math.round(cr.top), r: Math.round(cr.right), b: Math.round(cr.bottom) } : null };
      },
      openBnGuide: openBnGuide, closeBnGuide: closeBnGuide,
      bnBadgeScreen: function (key) {
        var z = activeZone(); var list = bnCache.list; var bn = key ? bnFind(list, key) : list[0];
        if (!bn || !z) return null;
        var v0 = viewport.getBoundingClientRect();
        if (bn.kind === 'warehouse') {
          if (!z.dock) return null;
          var top = project(z.dock.x + 0.5, z.dock.y + 0.5, 0.6);
          return { x: v0.left + clamp(top.x, 62, VW - 62), y: v0.top + (top.y - 8) - 30 };
        }
        var rm = bn.roomUid ? roomByUid(z, bn.roomUid) : null; if (!rm) return null;
        var ctr = project(rm.bx + 1, rm.by + 1, 0); var sw = 2 * SQ * cam.ppu * 1.7;
        return { x: v0.left + ctr.x, y: v0.top + ctr.y - sw * 0.98 - 22 };
      },
      camInfo: function () { return { gx: cam.gx, gz: cam.gz, tx: cam.tx, tz: cam.tz, ppu: cam.ppu, ppuT: cam.ppuT }; },
      debugQueueBurst: function (n) {
        var zi = state.cur, z = activeZone(); var rt = routeOf(z); if (!rt.length) return 0;
        var rm = rt[0]; var dd = roomDoor(rm); var k = 0;
        for (var i = 0; i < (n || 1); i++) {
          if (z.tokens.length >= MAX_TOKENS) break;
          z.tokens.push({ id: 'tk' + (++tokenId), uid: 't' + (++state.seq), roomUid: rm.uid, state: 'queue', dest: 'room', prog: 0, paid: 0,
                          x: dd.cx + 0.5, y: dd.cy + 0.5, path: [], pi: 0, tier: tierIndex(zi, rm) });
          k++;
        }
        refreshBottlenecks();
        return k;
      },
      /* ===== M6.8.4 살아있는 공장 QA 훅 ===== */
      truckInfo: function () {
        var z = activeZone(); var tr = z.truck || defaultTruck(); var d = z.dock;
        var rp = truckRenderPos(z, tr);
        return { st: tr.st, t: tr.t, id: tr.id, shipmentId: tr.id, ld: tr.ld, val: tr.val, cap: tr.cap || TRUCK_CAP, combo: tr.combo, comboAt: tr.comboAt,
                 loadT: tr.loadT, waitT: tr.waitT, lastId: tr.lastId, lastPay: tr.lastPay, lastN: tr.lastN, settledId: tr.settledId,
                 lastSettle: lastSettle, autoT: z.wh.autoT,
                 pos: rp ? { x: rp.cx, y: rp.cz } : (d ? { x: d.x + 0.5, y: d.y + 1.55 } : null) };
      },
      /* M6.8.5 출고 전용 도로 QA 훅 — 차선 기하 · 현재 트럭 자세(풋프린트 포함) */
      roadInfo: function () {
        var z = activeZone(); var rd = roadOf(z); if (!rd) return null;
        return { x0: rd.x0, x1: rd.x1, cx: rd.cx, z0: rd.z0, z1: rd.z1, w: ROAD_W, hw: TRUCK_HW, hl: TRUCK_HL, scale: TRUCK_SCALE,
                 parkZ: TRUCK_PARK_Z, enterZ: TRUCK_ENTER_Z, exitZ: TRUCK_EXIT_Z, arriveT: TRUCK_ARRIVE_T, departT: TRUCK_DEPART_T };
      },
      truckPose: function () {
        var z = activeZone(); var tr = z.truck; if (!tr || !z.dock) return null;
        var rp = truckRenderPos(z, tr); if (!rp) return null;
        return { st: tr.st, t: tr.t, cx: rp.cx, cz: rp.cz, alpha: rp.alpha, hop: rp.hop,
                 x0: rp.cx - TRUCK_HW, x1: rp.cx + TRUCK_HW, z0: rp.cz - TRUCK_HL, z1: rp.cz + TRUCK_HL };
      },
      /* M6.8.5 카메라 구도 QA — 기본 화면(캔버스 좌표)에서 트럭 스프라이트와 도크 건물이 차지하는 사각형 */
      truckScreen: function () {
        var z = activeZone(); var tr = z.truck; if (!tr || !z.dock) return null;
        var rp = truckRenderPos(z, tr); if (!rp) return null;
        var ap = truckAnchor(rp); var p = project(ap.x, ap.z, 0);
        var k = (2 * SQ * cam.ppu) * TRUCK_SCALE / 144;
        return { x0: p.x - 80 * k, x1: p.x + 83 * k, y0: p.y - 116 * k, y1: p.y + 31 * k, cx: p.x, cy: p.y, alpha: rp.alpha, vw: VW, vh: VH, ppu: cam.ppu };
      },
      dockScreen: function () {
        var z = activeZone(); if (!z.dock) return null;
        var d = z.dock, pts = [[d.x + 0.06, d.y + 0.06, 0.6], [d.x + 0.94, d.y + 0.06, 0.6], [d.x + 0.94, d.y + 0.94, 0], [d.x + 0.06, d.y + 0.94, 0], [d.x + 0.94, d.y + 0.94, 0.52]];
        var xs = [], ys = [];
        for (var i = 0; i < pts.length; i++) { var p = project(pts[i][0], pts[i][1], pts[i][2]); xs.push(p.x); ys.push(p.y); }
        return { x0: Math.min.apply(null, xs), x1: Math.max.apply(null, xs), y0: Math.min.apply(null, ys), y1: Math.max.apply(null, ys), vw: VW, vh: VH };
      },
      crewInfo: function () {
        var z = activeZone();
        return (z.crew || []).map(function (c) { return { uid: c.uid, kind: c.kind, x: +c.x.toFixed(3), y: +c.y.toFixed(3), state: c.state, carry: !!c.carry, ci: c.ci }; });
      },
      actorsInfo: function () {
        var z = activeZone(); var out = [];
        for (var i = 0; i < z.staff.length; i++) { var s = z.staff[i]; out.push({ kind: s.kind, group: 'staff', x: +s.x.toFixed(3), y: +s.y.toFixed(3), state: s.state, patrolRoom: s.patrolRoom || null, wMode: s.wMode || null, wT: s.wT === undefined ? null : +s.wT.toFixed(2) }); }
        for (var j = 0; j < (z.crew || []).length; j++) { var c = z.crew[j]; out.push({ kind: c.kind, group: 'crew', x: +c.x.toFixed(3), y: +c.y.toFixed(3), state: c.state, carry: !!c.carry }); }
        return out;
      },
      cleanInfo: function () {
        var z = activeZone(); var dust = ensureDust(z);
        return { clean: Math.round(z.clean === undefined ? CLEAN_MAX : z.clean), buff: cleanBuffOn(z), buffMul: crewSpeedMul(z),
                 couriers: courierCount(z), cleaners: cleanerCount(z),
                 dust: dust.map(function (d) { return { x: +d.x.toFixed(2), y: +d.y.toFixed(2), dirty: !!d.dirty }; }) };
      },
      debugSetClean: function (v) { var z = activeZone(); z.clean = clamp(Number(v), 0, CLEAN_MAX); renderHUD(); return z.clean; },
      debugSetTruck: function (st, ld) { var z = activeZone(); var tr = z.truck || (z.truck = defaultTruck()); tr.st = st; tr.t = 0; tr.ld = clamp(Number(ld) || 0, 0, TRUCK_CAP); tr.val = Math.max(0, Number(tr.ld) * 450); return tr.st; },
      debugStartTruck: function () { return startTruck(state.cur, activeZone()); },
      debugSetAutoT: function (v) { var z = activeZone(); z.wh.autoT = Math.max(0.05, Number(v) || 0.05); return z.wh.autoT; },
      debugSetWh: function (n, val) { var z = activeZone(); z.wh.n = clamp(Math.round(n), 0, whCapOf(z)); z.wh.val = Math.max(0, Math.round(val || 0)); renderHUD(); },
      debugClearWh: function () { var z = activeZone(); z.wh.n = 0; z.wh.val = 0; if (z.truck) { z.truck.st = 'idle'; z.truck.t = 0; z.truck.ld = 0; z.truck.val = 0; } renderHUD(); return true; },
      debugTick: function (dt, n) {
        var d = Number(dt) || 0.05, c = Math.max(1, Math.round(Number(n) || 1));
        for (var i = 0; i < c; i++) tick(d);
        renderHUD();
        var list = refreshBottlenecks();
        return { cash: state.cash, whN: activeZone().wh.n, whVal: activeZone().wh.val, bn: list.length };
      },
      /* ===== M6.8.6 소프트회사 연출 QA 훅 ===== */
      softInfo: function () {
        var rooms = softFrameInfo ? softFrameInfo.rooms.slice() : [];
        var active = 0; for (var i = 0; i < rooms.length; i++) if (rooms[i].bubble) active++;
        return { tSec: softFrameInfo ? softFrameInfo.tSec : 0, softReady: softReady, softErr: softErr,
                 anims: Object.keys(SOFT_ANIM), scenes: SOFT_SCENES, subScenes: SOFT_SUB_SCENES, sceneNames: SOFT_SCENE_NAME,
                 bubbleRule: { period: SOFT_BUBBLE_PERIOD, dur: SOFT_BUBBLE_DUR, slot: SOFT_BUBBLE_SLOT, maxPerZone: 1 },
                 boostRule: { windowSec: SOFT_BOOST_WIN, readyT: TRUCK_READY_T, departT: TRUCK_DEPART_T, states: ['ready', 'depart'] },
                 bubblesActive: active, rooms: rooms,
                 seatRule: { seats: SOFT_SEATS, mul: SEAT_MUL.slice(), teamwork: SEAT_TEAM_BONUS, gainTxt: SEAT_GAIN_TXT.slice(), walkT: SEAT_WALK_T, flashT: SEAT_POWER_FLASH } };
      },
      softBoost: function () { var z = activeZone(); var tr = z.truck || null;
        return { boost: +softShipBoost(z).toFixed(3), st: tr ? tr.st : null, t: tr ? +(tr.t || 0).toFixed(3) : 0 };
      },
      softHistory: function () {
        var o = {}; for (var k in softHist) { var h = softHist[k]; o[k] = { frames: Object.keys(h.frames), scenes: Object.keys(h.scenes), bubbles: Object.keys(h.bubbles), drawn: h.drawn }; }
        return o;
      },
      resetSoftHistory: function () { softHist = {}; },
      renderAt: function (sec) { var tms = Number(sec) * 1000; softLastNow = tms; drawScene(tms); return window.__CITY680__.softInfo(); },
      debugFreeze: function (v) { freezeSim = !!v; return freezeSim; },
      softCfg: function () { return { zone: SOFT_ZONE, designW: (SOFT && SOFT.designW) || 144, ax: (SOFT && SOFT.ax) || 96, ay: (SOFT && SOFT.ay) || 256 }; },
      /* ===== M6.8.8 소프트 3석 책상 QA 훅 ===== */
      seatInfo: function () {
        return { seats: SOFT_SEATS, mul: SEAT_MUL.slice(), teamwork: SEAT_TEAM_BONUS, gainTxt: SEAT_GAIN_TXT.slice(),
                 walkT: SEAT_WALK_T, flashT: SEAT_POWER_FLASH, hireKind: SEAT_HIRE_KIND, hireCost: STAFF_KINDS[SEAT_HIRE_KIND].cost,
                 hireName: STAFF_KINDS[SEAT_HIRE_KIND].name, kinds: ['worker', 'engineer'] };
      },
      seatList: function (zi) {
        zi = (zi === undefined) ? state.cur : zi; var z0 = state.zones[zi]; if (!z0) return [];
        return z0.rooms.filter(function (r) { return isSoftDef(roomDef(zi, r)); }).map(function (r) {
          ensureSeats(r);
          return { uid: r.uid, defId: r.defId, bx: r.bx, by: r.by,
            seats: r.seats.map(function (s, i) { return { i: i, st: s.st, uid: s.uid || null, kind: s.kind || null, role: s.role || null, t: +(s.t || 0).toFixed(3), flash: +(s.flash || 0).toFixed(3) }; }),
            seated: softSeatedCount(r), reserved: softReservedCount(r), full: softSeatFull(r),
            mul: +SEAT_MUL[clamp(softSeatedCount(r), 0, SOFT_SEATS)].toFixed(3), rate: roomRate(zi, z0, r) };
        });
      },
      seatScreen: function (roomUid, idx) {
        var z0 = activeZone(); var r = roomByUid(z0, roomUid); if (!r) return null;
        var def = roomDef(state.cur, r); if (!isSoftDef(def) || !SOFT8 || !SOFT8.rooms) return null;
        var rm = SOFT8.rooms[soft8TypeOf(def)]; var onA = SOFT8.anchors && SOFT8.anchors[rm.on[0]]; if (!onA || !onA.head) return null;
        var tileW = 2 * SQ * cam.ppu, tileH = 2 * SQ * SEL * cam.ppu, sw = tileW * 1.7, k = sw / (SOFT8.designW || 144);
        var center = project(r.bx + 1, r.by + 1, 0);
        var T = { left: center.x - (SOFT8.ax || 96) * k, top: (center.y + tileH * 0.25) - (SOFT8.ay || 256) * k, k: k };
        var dxCell = soft8ShiftPx(rm, idx);
        var hx = T.left + (onA.head[0][0] + dxCell) * k, hy = T.top + onA.head[0][1] * k + 14 * k;
        var vr = viewport.getBoundingClientRect();
        return { x: vr.left + hx, y: vr.top + hy, localX: hx, localY: hy };
      },
      seatHire: seatHire, seatFire: seatFire, openSeatModal: openSeatModal,
      staffInfo: function () {
        var z = activeZone(); return (z.staff || []).map(function (s) {
          if (isSeatStaffKind(s.kind)) ensureStaffRole(s);
          var rd = softRoleOf(s);
          return { uid: s.uid, kind: s.kind, state: s.state, role: s.role || null, roleName: rd ? rd.name : null, grade: s.grade || null,
                   stats: s.stats || null, cname: s.cname || null, cemoji: s.cemoji || null, x: +s.x.toFixed(2), y: +s.y.toFixed(2) };
        });
      },
      seatBox: function (roomUid, idx) {
        var z0 = activeZone(); var r = roomByUid(z0, roomUid); if (!r) return null;
        var def = roomDef(state.cur, r); if (!isSoftDef(def) || !SOFT8 || !SOFT8.rooms) return null;
        var rm = SOFT8.rooms[soft8TypeOf(def)]; var onA = SOFT8.anchors && SOFT8.anchors[rm.on[0]]; if (!onA || !onA.head || !onA.kbd) return null;
        var tileW = 2 * SQ * cam.ppu, tileH = 2 * SQ * SEL * cam.ppu, sw = tileW * 1.7, k = sw / (SOFT8.designW || 144);
        var center = project(r.bx + 1, r.by + 1, 0);
        var T = { left: center.x - (SOFT8.ax || 96) * k, top: (center.y + tileH * 0.25) - (SOFT8.ay || 256) * k, k: k };
        var dxCell = soft8ShiftPx(rm, idx);
        var x0c = (onA.head[0][0] + dxCell) - 30, x1c = (onA.head[0][0] + dxCell) + 15;
        var y0c = onA.head[0][1] - 9, y1c = onA.kbd[0][1] + 7;
        return { x0: T.left + x0c * k, y0: T.top + y0c * k, x1: T.left + x1c * k, y1: T.top + y1c * k };
      },
      hitSeatAt: function (sx, sy) { return hitSeat(sx, sy); },
      worldToScreen: function (wx, wz, h) { var p = project(wx, wz, h || 0); return { x: p.x, y: p.y }; },
      seatRect: function (roomUid, idx, id) {
        var z0 = activeZone(); var r = roomByUid(z0, roomUid); if (!r) return null;
        var def = roomDef(state.cur, r); if (!isSoftDef(def) || !SOFT8 || !SOFT8.rooms) return null;
        var rm = SOFT8.rooms[soft8TypeOf(def)]; var A = (SOFT8.anchors && SOFT8.anchors[rm.on[0]]) || {}; var q = A[id || 'main']; if (!q) return null;
        var tileW = 2 * SQ * cam.ppu, tileH = 2 * SQ * SEL * cam.ppu, sw = tileW * 1.7, k = sw / (SOFT8.designW || 144);
        var center = project(r.bx + 1, r.by + 1, 0);
        var T = { left: center.x - (SOFT8.ax || 96) * k, top: (center.y + tileH * 0.25) - (SOFT8.ay || 256) * k, k: k };
        var dxCell = soft8ShiftPx(rm, idx);
        var xs = [], ys = [];
        for (var i = 0; i < q.length; i++) { xs.push(T.left + (q[i][0] + dxCell) * k); ys.push(T.top + q[i][1] * k); }
        return { x0: Math.min.apply(null, xs), y0: Math.min.apply(null, ys), x1: Math.max.apply(null, xs), y1: Math.max.apply(null, ys) };
      },
      /* ===== M6.9.0 소프트회사 프로젝트 루프 · 역할 · 직원 드래프트 QA 훅 ===== */
      zoneTypes: function () { var o = []; for (var i = 0; i < 5; i++) o.push(zoneProdType(i)); return o; },
      projInfo: function () {
        var zi = state.cur, z = activeZone(); if (!z || zi !== SOFT_ZONE) return { zi: zi, type: zoneProdType(zi), soft: false };
        var p = ensureProj(zi, z), cur = p.cur, T = tiersOf(SOFT_ZONE);
        var mb = 0; for (var i = 0; i < devMarbles.length; i++) if (devMarbles[i].zi === zi) mb++;
        return { zi: zi, type: zoneProdType(zi), soft: true, name: softProjectName(z), phase: cur.phase, t: cur.t, dev: cur.dev,
          tier: cur.tier, tierName: T[clamp(cur.tier, 0, T.length - 1)].name, tierMul: T[clamp(cur.tier, 0, T.length - 1)].mul,
          stats: { code: cur.stats.code, design: cur.stats.design, sound: cur.stats.sound, idea: cur.stats.idea },
          devSpeed: softDevSpeed(zi, z, cur), bugsLeft: cur.bugs.length, bugTotal: cur.bugTotal, bugRate: softBugRate(z),
          bugTaps: cur.bugTaps, autoFixed: cur.autoFixed, scores: cur.scores, avg: cur.avg, stars: cur.stars, hit: cur.hit, balance: cur.balance,
          sales: { t: cur.sales.t, dur: cur.sales.dur, tickT: cur.sales.tickT, paidTicks: cur.sales.paidTicks, maxTicks: cur.sales.maxTicks,
                   earned: cur.sales.earned, lastTick: cur.sales.lastTick, demand: cur.sales.demand, cap: cur.sales.cap, interval: cur.sales.interval,
                   hist: cur.sales.hist.slice() },
          done: p.done, hits: p.hits, best: p.best, total: p.total, seq: p.seq, convertedLegacy: !!cur.convertedLegacy,
          marbles: mb, marbleSpawned: softMarbleSpawned, marbleMaxSeen: softMarbleMaxSeen, marbleRoles: Object.keys(SOFT_MARBLE_ROLE_SEEN),
          marbleRoleSeen: (function () { var o = {}; for (var k in SOFT_MARBLE_ROLE_SEEN) o[k] = SOFT_MARBLE_ROLE_SEEN[k]; return o; })(),
          reviewPopSeen: softReviewPopSeen, hitSeen: softHitSeen, bugTappedSeen: softBugTapped, salesTicksSeen: softSalesTicksSeen,
          qa: softQaCount(z), roles: softRoleCounts(z),
          server: { lv: z.wh.lv, cap: softServerCap(z), tickCap: softServerCap(z) * SOFT_SERVER_CAP_UNIT, upCost: whUpCost(z) },
          legacyTruck: { tokens: z.tokens.length, crew: (z.crew || []).length, whN: z.wh.n, truckSt: z.truck ? z.truck.st : null } };
      },
      draftInfo: function () {
        var zi = state.cur, z = activeZone(); if (!z || !z.unlocked || zi !== SOFT_ZONE) return null;
        var v = softDraftView(z, softDraftPref);
        v.sheetOpen = !!(document.getElementById('sheetBg') && !document.getElementById('sheetBg').hidden);
        v.pref = softDraftPref; return v;
      },
      openDraftModal: openDraftModal, draftReroll: draftReroll, draftHire: draftHire,
      bugScreens: function () {
        var zi = state.cur, z = activeZone(); if (!z || zi !== SOFT_ZONE || !z.proj || !z.proj.cur) return [];
        var cur = z.proj.cur; if (cur.phase !== 'bug') return [];
        var vr = viewport.getBoundingClientRect(), out = [];
        for (var i = 0; i < cur.bugs.length; i++) {
          var p = softBugPos(z, cur.bugs[i], i);
          out.push({ i: i, x: vr.left + p.x, y: vr.top + p.y, localX: p.x, localY: p.y, slot: cur.bugs[i].slot });
        }
        return out;
      },
      tapBug: tapBug, hitBug: hitBug,
      openProjectModal: openProjectModal, openServerModal: openServerModal, setProjectTier: setProjectTier,
      debugProjReset: function () {
        var zi = state.cur, z = activeZone(); if (zi !== SOFT_ZONE) return null;
        var p = ensureProj(zi, z); p.seq = (p.seq || 1) + 1; p.cur = newSoftProjectCur(p.seq, p.tier);
        for (var i = devMarbles.length - 1; i >= 0; i--) if (devMarbles[i].zi === zi) devMarbles.splice(i, 1);
        saveNow(); renderHUD(); return window.__CITY680__.projInfo();
      },
      debugProjSet: function (o) {
        var zi = state.cur, z = activeZone(); if (zi !== SOFT_ZONE || !z) return null;
        var cur = ensureProj(zi, z).cur; o = o || {};
        if (o.stats) for (var k in o.stats) { if (cur.stats[k] !== undefined) cur.stats[k] = clamp(Number(o.stats[k]) || 0, 0, 100); }
        if (o.dev !== undefined) cur.dev = clamp(Number(o.dev) || 0, 0, 100);
        if (o.tier !== undefined) { cur.tier = clamp(Math.round(Number(o.tier)) || 0, 0, tiersOf(SOFT_ZONE).length - 1); z.proj.tier = cur.tier; }
        if (o.phase) {
          var ph = o.phase;
          if (ph === 'plan') { cur.phase = 'plan'; cur.t = 0; }
          else if (ph === 'dev') { cur.phase = 'dev'; cur.t = 0; }
          else if (ph === 'bug') { cur.phase = 'bug'; cur.t = 0; cur.bugT = 0; cur.bugAcc = 0; var n = clamp(Math.round(Number(o.bugs) || 4), 2, 5); cur.bugTotal = n; cur.bugs = []; for (var i = 0; i < n; i++) cur.bugs.push({ id: i, slot: i }); }
          else if (ph === 'review') { cur.phase = 'review'; cur.t = 0; computeSoftReview(z, cur); }
          else if (ph === 'sales') { if (!cur.scores) computeSoftReview(z, cur); startSalesPhase(zi, z, cur); }
        }
        renderHUD(); return window.__CITY680__.projInfo();
      },
      debugMarbleBurst: function (n) {
        var zi = state.cur, z = activeZone(); if (zi !== SOFT_ZONE) return 0;
        var hub = softHubWorld(z); var roles = SOFT_ROLE_ORDER; var k = 0;
        for (var i = 0; i < (n || 4); i++) {
          var rd = SOFT_ROLES[roles[i % roles.length]];
          devMarbles.push({ zi: zi, x0: hub.x + (i % 2 ? 1.3 : -1.3), z0: hub.z - 0.6 + (i % 3) * 0.6, tx: hub.x, tz: hub.z, t0: nowMs(), dur: SOFT_MARBLE_T, color: rd.color, icon: rd.icon, role: rd.id, stack: 1 });
          SOFT_MARBLE_ROLE_SEEN[rd.id] = (SOFT_MARBLE_ROLE_SEEN[rd.id] || 0) + 1; softMarbleSpawned++; k++;
        }
        return k;
      },
      softCountersReset: function () { softMarbleSpawned = 0; softMarbleMaxSeen = 0; SOFT_MARBLE_ROLE_SEEN = {}; softReviewPopSeen = 0; softHitSeen = 0; softBugTapped = 0; softSalesTicksSeen = 0; return true; },
      softMarbleCount: function () { var z = activeZone(), n = 0; for (var i = 0; i < devMarbles.length; i++) if (devMarbles[i].zi === state.cur) n++; return n; },
      marbleScreens: function () {
        var out = [], now = nowMs(), zi = state.cur; var vr = viewport.getBoundingClientRect();
        for (var i = 0; i < devMarbles.length; i++) {
          var m = devMarbles[i]; if (m.zi !== zi) continue; var u = (now - m.t0) / (m.dur * 1000);
          if (u < 0 || u > 1) continue; var ue = u * u * (3 - 2 * u);
          var wx = m.x0 + (m.tx - m.x0) * ue, wz = m.z0 + (m.tz - m.z0) * ue, h = 0.32 + Math.sin(Math.PI * u) * 0.92;
          var sp = project(wx, wz, h); out.push({ role: m.role, color: m.color, u: +u.toFixed(3), x: Math.round(vr.left + sp.x), y: Math.round(vr.top + sp.y), r: +((5.6 + 1.9 * Math.min(3, m.stack || 1)) * (cam.ppu / 46)).toFixed(1) });
        }
        return out;
      },
    };
    try { window.__CITY681__ = window.__CITY680__; } catch (e) {}
    try { diag.ready = true; } catch (e) {}
  }

  function maxQueueOf(z) {
    var q = {}, m = 0;
    for (var i = 0; i < z.tokens.length; i++) { var t = z.tokens[i]; if (t.state === 'queue' && t.roomUid) { q[t.roomUid] = (q[t.roomUid] || 0) + 1; if (q[t.roomUid] > m) m = q[t.roomUid]; } }
    return m;
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
