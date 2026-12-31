
  /* ==================================================================
   * M6.2 — 조작 단순화(패키지 3탭) · 미구현 시설 완전 숨김 · 도파민(몽글타임·단골·폴라로이드) · 카운터만 시작
   *   A. #491 방 만들기 3탭 끝내기 — 테마 패키지 3종(포근 내추럴 / 허니 우드 / 클라우드 화이트)
   *      · 빈 방 자리(+방 붙이기 / 구역 객실 카드) → 패키지 카드 3종 → 1탭 선택 → 바닥·벽·문·필수 가구 일괄 + 즉시 영업
   *      · 개별 가구·바닥은 '직접 꾸미기'(선택형)로 격리 · 기존 방 검사창 '패키지 교체' 1탭
   *   B. #494 미구현 시설 완전 숨김 — 단일 화이트리스트 M62_VERIFIED_FACILITIES
   *      · 수영장(pool)·댄스 스테이지(dance)는 탭·목록·목표·알림·툴팁·토스트·리뷰·구인광고·계절패널 전수 숨김
   *   C. #497 도파민 — ✨ 몽글타임(만족 5연속 → 20초 팁 ×2.0) · 👑 단골(최대 8명, 재방문 +25% 팁 1회)
   *      · 📸 몽글 폴라로이드(6종 순간, n/6 앨범) · 30초 첫 보상 루프(칭찬 리뷰 카드 + 다음 목표 딱 1개)
   *   D. 카운터만 시작(신규 게임 전용) — 카운터(프런트)만 있는 아담한 시작 → 첫 방 패키지 개설
   *      → active 60~120초(기본 90초) 휴식 뒤 첫 계절 미션 등장 · 첫 방 완성 전 손님 도착·영업 손실 차단
   *   · 기존 저장 호텔은 무변경(신규 전용은 G.m62.counterStart 뿐) · 배포 131/131 저장값은 바이트 동일 보존
   * ================================================================== */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;

    var M62_BUILD = 'M6.2.3';

    /* ---------------- 0) 상수 ---------------- */
    /* B. 실제 설치·이용·결제·재로드가 검증된 시설만 노출(화이트리스트) */
    /* M6.4 — 4F 몽글 댄스홀 · 5F 구름 위 스카이라운지 실제 구현(해당 층 해금 후에만 노출) */
    var M62_VERIFIED_FACILITIES = ['room', 'lobby', 'corridor', 'restaurant', 'bar', 'spa', 'gym', 'backoffice', 'dancehall', 'skylounge'];
    var M62_HIDDEN_FACILITIES = ['pool', 'dance'];
    var M62_HIDDEN_ZONE_LABEL = { pool: '수영장', dance: '댄스 스테이지' };

    var M62_PACKAGES = {
      natural: { key: 'natural', emoji: '🌿', name: '포근 내추럴', tag: '기본·가성비 · 추천', badge: '추천', price: 400, floor: 'wood',
        items: ['bed_001', 'room_009', 'room_011', 'room_005', 'room_002', 'room_004'],
        comp: '바닥 원목 마루 + 벽·문 + 침대·협탁·조명 등 6종', rate: 150, rateMult: 1.0, tipMult: 1.0, incomeTxt: '약 150원/박' },
      honey: { key: 'honey', emoji: '🍯', name: '허니 우드', tag: '아늑함 · 팁 소폭 ↑', badge: '아늑', price: 800, floor: 'wood',
        items: ['bed_001', 'room_007', 'room_010', 'room_011', 'room_017', 'room_005'],
        comp: '바닥 원목 마루 + 벽·문 + 원목 옷장·무드등 포함 6종', rate: 150, rateMult: 1.0, tipMult: 1.15, incomeTxt: '약 150원/박 · 팁 +15%' },
      cloud: { key: 'cloud', emoji: '☁️', name: '클라우드 화이트', tag: '프리미엄 · 객실료 소폭 ↑', badge: '프리미엄', price: 1400, floor: 'marble',
        items: ['bed_001', 'room_010', 'room_014', 'room_015', 'room_011', 'room_005'],
        comp: '바닥 대리석 + 벽·문 + 화장대·미니냉장고 포함 6종', rate: 190, rateMult: 1.25, tipMult: 1.0, incomeTxt: '약 190원/박' }
    };
    var M62_PKG_ORDER = ['natural', 'honey', 'cloud'];

    var M62_FEVER_STREAK = 5;
    var M62_FEVER_SEC = 20;
    var M62_FEVER_MULT = 2.0;
    var M62_REG_MAX = 8;
    var M62_REG_BONUS_PCT = 0.25;
    var M62_REG_CHANCE = 0.5;
    var M62_REST_MIN = 60;
    var M62_REST_MAX = 120;
    var M62_REST_DEFAULT = 90;
    var M62_MISSION_TARGET = 3;
    var M62_MISSION_REWARD = 150;   /* M6.2.2 — 계절 사건 퀘스트(+150원)와 통일 */

    /* M6.2.2 — P1-1 허니 우드 팁 +15% 실적용 · P1-4 진짜 연속(불만족 리셋 + 시간창) */
    var M62_HONEY_TIP_MULT = 1.15;
    var M62_MEAL_MIN_SAT = 60;
    var M62_STREAK_WINDOW = 240;
    /* M6.2.2 — 프레임 드랍 허용 상한: ≤1초 갭은 실제 경과로 인정, >1초(백그라운드·탭 전환)는 250ms만 인정 */
    var M62_FRAME_GAP_MAX = 1000;
    var M62_FRAME_GAP_CLAMP = 250;
    var M62_SWAP_POLICY = '다운그레이드 차액은 환급 없이 재업그레이드에 그대로 써요 · 올릴 땐 이미 낸 금액을 빼고 차액만 결제';

    var M62_POLAROIDS = [
      { key: 'firstCheckin', emoji: '🏨', title: '첫 손님 체크인', hint: '첫 손님을 맞이하면' },
      { key: 'firstCouple', emoji: '💕', title: '첫 커플 숙박', hint: '퀸·트윈 침대에 커플이 묵으면' },
      { key: 'firstBar', emoji: '🍸', title: '첫 바 손님', hint: '바에서 첫 한 잔을 대접하면' },
      { key: 'firstMongleTime', emoji: '✨', title: '첫 몽글타임', hint: '만족 5연속으로 몽글타임이 터지면' },
      { key: 'floor2', emoji: '🏢', title: '2층 해금', hint: '2층을 열면' },
      { key: 'firstRegular', emoji: '👑', title: '첫 단골 재방문', hint: '단골 손님이 다시 오면' }
    ];

    var m62Stat = { feverStarts: 0, regularSeeds: 0, polaroidSnaps: 0, packagesOpened: 0, mealPayments: 0, svcImmediate: 0, svcScanned: 0, landings: 0, panelCloses: 0 };
    var m62SvcSeen = {};
    function m62SeedSvcSeen() {
      try {
        m62SvcSeen = {};
        if (typeof G !== 'undefined' && G && G.guests) {
          for (var i = 0; i < G.guests.length; i++) {
            var g = G.guests[i]; if (g && g.id) m62SvcSeen[g.id] = (g.svcOk || []).length;
          }
        }
      } catch (e) {}
    }
    function m62ResetTransient() { m62SeedSvcSeen(); m62LastSimMs = 0; }

    /* ---------------- 0-b) GPT ① 첫 미션 실제 활성 wall-clock 타이머 ----------------
     * restRemainingMs 를 시뮬레이션 틱 사이의 실제 경과(performance.now)로만 차감한다.
     * 시뮬레이션이 멈춰(일시정지·타이틀·오프닝) 있으면 simulate 자체가 안 돌아서 누적 0,
     * 백그라운드 복귀·렉로 인한 큰 갭(>250ms)은 제외 — 배속(1x/2x/3x)과 무관하게 실제 60~120초. */
    var m62LastSimMs = 0;
    function m62RestRemainMs() { var s = m62Ensure(); return s ? Math.max(0, Number(s.restRemainingMs) || 0) : 0; }
    function m62RestPending() {
      try { var s = m62Ensure(); return !!(s && s.counterStart && s.firstRoomDone && !s.missionShown && (Number(s.restRemainingMs) || 0) > 0); } catch (e) { return false; }
    }
    function m62SeasonQuestHidden() {
      try { var s = m62Ensure(); if (!s || !s.counterStart) return false; return !s.firstRoomDone || !s.missionShown || (Number(s.restRemainingMs) || 0) > 0; } catch (e) { return false; }
    }
    function m62ApplyRestElapsed(ms) {
      var s = m62Ensure(); if (!s || !G) return;
      if (!s.counterStart || !s.firstRoomDone || s.missionShown) return;
      if (!(s.restRemainingMs > 0)) return;
      s.restRemainingMs = Math.max(0, Math.round((s.restRemainingMs - ms) * 10) / 10);
      if (s.restRemainingMs <= 0) { s.restRemainingMs = 0; try { m62MissionTick(); } catch (e0) {} }
    }
    /* M6.2.2 — 프레임 드랍(>250ms)이어도 ≤1초 갭은 실제 경과로 그대로 반영해 90초 타이머가 늘어지지 않게 한다.
       백그라운드 복귀 같은 큰 갭(>1초)은 250ms 만 인정해 타이머가 건너뛰지 않게 한다. */
    function m62ApplyFrameGap(d) {
      d = Number(d) || 0;
      if (d <= 0) return 0;
      var used = (d <= M62_FRAME_GAP_MAX) ? d : M62_FRAME_GAP_CLAMP;
      m62ApplyRestElapsed(used);
      return used;
    }
    function m62OnSimFrame() {
      try {
        var now = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
        if (m62LastSimMs > 0) {
          var d = now - m62LastSimMs;
          if (d > 0) m62ApplyFrameGap(d);
        }
        m62LastSimMs = now;
      } catch (e) {}
    }
    function m62AdvanceActiveMs(ms) { m62ApplyRestElapsed(Math.max(0, Number(ms) || 0)); return m62RestRemainMs(); }
    /* 기존 계절 사건 퀘스트(m601) — 첫 방 휴식 종료 전에는 스폰·배너를 숨긴다 */
    try {
      if (typeof m601QuestTick === 'function') {
        var __m62PrevQuestTick = m601QuestTick;
        m601QuestTick = function () {
          try {
            if (m62SeasonQuestHidden()) {
              /* 휴식 중에는 계절 사건 퀘스트 손님을 새로 스폰하지 않는다(이미 있는 퀘스트 손님의 완료 판정은 허용) */
              var qs0 = (typeof m601QuestState === 'function') ? m601QuestState() : null;
              var qc0 = qs0 && qs0.current;
              if (!qc0 || !qc0.spawned || !qc0.guestId) return null;
            }
          } catch (e0) {}
          return __m62PrevQuestTick.apply(this, arguments);
        };
        try { if (window.__HA_M601__) window.__HA_M601__.questTick = m601QuestTick; } catch (eAPIQT) {}
      }
    } catch (eQT62) {}

    function m62Json(v) { try { return JSON.parse(JSON.stringify(v)); } catch (e) { return null; } }
    function m62Num(n) { try { return Math.round(Number(n) || 0).toLocaleString(); } catch (e) { return String(Math.round(Number(n) || 0)); } }
    function m62Toast(msg) { try { showToast(msg); } catch (e) {} }
    function m62Float(tx, ty, text, color) { try { addFloat((tx + 0.5) * TILE, ty * TILE, text, color || '#d9931c'); } catch (e) {} }
    function m62Sound(kind) { try { if (typeof AudioFX !== 'undefined' && AudioFX.play) AudioFX.play(kind); } catch (e) {} }
    function m62Now() { try { return (typeof G !== 'undefined' && G && typeof G.gameTime === 'number') ? G.gameTime : 0; } catch (e) { return 0; } }
    function m62Day() { try { return (typeof G !== 'undefined' && G) ? (G.day || 1) : 1; } catch (e) { return 1; } }
    function m62SaveSoon() { try { saveState(true); } catch (e) {} }

    /* ---------------- 1) 상태 ---------------- */
    function m62DefaultState() {
      return {
        v: 1, counterStart: false, firstRoomDone: false, firstRoomDoneAt: 0, restUntil: 0, restRemainingMs: 0, firstRoomZoneId: null,
        missionShown: false, missionShownAt: 0, missionDone: false, missionBaseCheckins: 0, missionRewardPaid: false, missionSeason: null,
        streak: 0, maxStreak: 0, lastSatAt: 0, feverUntil: 0, feverCount: 0, feverWasOn: false, feverEnds: 0,
        pkg: {}, regulars: [], regularNow: {}, regularTipPaid: {},
        polaroids: [], polaroidDays: {},
        stats: { satisfied: 0, feverTips: 0, honeyTips: 0, regularTips: 0, packagesBuilt: 0, swaps: 0, missionsDone: 0, regularVisits: 0 }
      };
    }
    function m62Normalize(src) {
      var d = m62DefaultState();
      if (!src || typeof src !== 'object') return d;
      var o = d;
      var keys = ['counterStart', 'firstRoomDone', 'firstRoomDoneAt', 'restUntil', 'restRemainingMs', 'firstRoomZoneId', 'missionShown', 'missionShownAt', 'missionDone', 'missionBaseCheckins', 'missionRewardPaid', 'missionSeason', 'streak', 'maxStreak', 'lastSatAt', 'feverUntil', 'feverCount', 'feverWasOn', 'feverEnds'];
      for (var i = 0; i < keys.length; i++) { var k = keys[i]; if (src[k] !== undefined && src[k] !== null) o[k] = src[k]; }
      if (src.pkg && typeof src.pkg === 'object') o.pkg = m62Json(src.pkg) || {};
      if (Array.isArray(src.regulars)) o.regulars = m62Json(src.regulars).slice(0, M62_REG_MAX);
      if (src.regularNow && typeof src.regularNow === 'object') o.regularNow = m62Json(src.regularNow) || {};
      if (src.regularTipPaid && typeof src.regularTipPaid === 'object') o.regularTipPaid = m62Json(src.regularTipPaid) || {};
      if (Array.isArray(src.polaroids)) o.polaroids = src.polaroids.filter(function (k) { return m62PolaroidDef(k); });
      if (src.polaroidDays && typeof src.polaroidDays === 'object') o.polaroidDays = m62Json(src.polaroidDays) || {};
      if (src.stats && typeof src.stats === 'object') { for (var sk in d.stats) if (src.stats[sk] !== undefined) o.stats[sk] = src.stats[sk]; }
      return o;
    }
    function m62Ensure() {
      if (typeof G === 'undefined' || !G) return null;
      if (!G.m62 || typeof G.m62 !== 'object') { G.m62 = m62DefaultState(); return G.m62; }
      var s = G.m62;
      if (!s.pkg || typeof s.pkg !== 'object') s.pkg = {};
      if (!Array.isArray(s.regulars)) s.regulars = [];
      if (!s.regularNow || typeof s.regularNow !== 'object') s.regularNow = {};
      if (!s.regularTipPaid || typeof s.regularTipPaid !== 'object') s.regularTipPaid = {};
      if (!Array.isArray(s.polaroids)) s.polaroids = [];
      if (!s.polaroidDays || typeof s.polaroidDays !== 'object') s.polaroidDays = {};
      if (!s.stats || typeof s.stats !== 'object') s.stats = m62DefaultState().stats;
      if (s.stats.honeyTips === undefined) s.stats.honeyTips = 0;
      return s;
    }
    function m62PolaroidDef(key) { for (var i = 0; i < M62_POLAROIDS.length; i++) if (M62_POLAROIDS[i].key === key) return M62_POLAROIDS[i]; return null; }

    /* 스냅샷 저장/복원 — 기존 저장 호텔(snap.m62 없음)은 counterStart=false 로 무변경 */
    try {
      var __m62PrevSnapshot = snapshot;
      snapshot = function () {
        var s = __m62PrevSnapshot.apply(this, arguments);
        try { if (G) { m62Ensure(); s.m62 = m62Json(G.m62); } } catch (e0) {}
        return s;
      };
      var __m62PrevRestore = restoreSnap;
      restoreSnap = function (snapArg) {
        var ok = __m62PrevRestore.apply(this, arguments);
        try {
          if (ok && typeof G !== 'undefined' && G) {
            var hasM62 = !!(snapArg && snapArg.m62 && typeof snapArg.m62 === 'object');
            /* P1-2: snap.m62 없는 구 세이브를 같은 세션에 로드하면 이전 호텔의 몽글타임·단골·폴라로이드·미션 상태까지
               G.m62 전체를 깨끗한 기본 상태(counterStart=false · feverUntil=0 · streak=0 · regulars=[] · polaroids=[] · restUntil=0)로 교체 */
            G.m62 = hasM62 ? m62Normalize(snapArg.m62) : m62DefaultState();
            /* M6.2.0 세이브 호환: restRemainingMs 없는 진행 중 휴식은 남은 게임시간으로 1회 환산 */
            if (hasM62 && snapArg.m62.restRemainingMs === undefined && G.m62.counterStart && G.m62.firstRoomDone && !G.m62.missionShown) {
              var leftSec = Number(snapArg.m62.restUntil || 0) - Number(G.gameTime || 0);
              G.m62.restRemainingMs = Math.max(0, Math.min(M62_REST_MAX * 1000, leftSec * 1000));
            }
            m62ResetTransient();
            m62SeedSvcSeen();
          }
        } catch (e1) {}
        return ok;
      };
    } catch (eSnap62) {}

    /* ---------------- 2) 시설 화이트리스트(B. #494) ---------------- */
    function m62FacilityVerified(t) { return M62_VERIFIED_FACILITIES.indexOf(t) !== -1; }
    function m62ItemVisible(d) {
      if (!d) return false;
      if (M62_HIDDEN_FACILITIES.indexOf(d.categoryId) !== -1) return false;
      if (d.m37Facility && M62_HIDDEN_FACILITIES.indexOf(d.m37Facility) !== -1) return false;
      /* P2 — allowedZones 전체 배열 검사(첫 원소만 보던 구멍 차단) */
      if (d.allowedZones && d.allowedZones.length && d.allowedZones.indexOf('*') === -1) {
        for (var az = 0; az < d.allowedZones.length; az++) {
          if (!m62FacilityVerified(d.allowedZones[az])) return false;
        }
      }
      if (d.zoneTags) { for (var i = 0; i < d.zoneTags.length; i++) { if (d.zoneTags[i] === 'pool_core' || d.zoneTags[i] === 'dance_core') return false; } }
      /* M6.4 — 새로 구현한 시설(dancehall/skylounge) 아이템은 해당 층(4F/5F) 해금 후에만 노출 (미구현 pool/dance 는 위에서 계속 차단) */
      if (d.zone === 'dancehall' || d.zone === 'skylounge') {
        try { return !!(window.__HA_M64__ && __HA_M64__.facilityUnlocked && __HA_M64__.facilityUnlocked(d.zone)); } catch (eM64iv) { return false; }
      }
      /* P2 — 아이템 이름·설명·존 표기까지 검사해 수영장/댄스 누수 0건 */
      var hay = String(d.id || '') + ' ' + String(d.name || '') + ' ' + String(d.desc || '') + ' ' + String(d.zone || '') + ' ' + String(d.categoryId || '');
      if (/수영장|수영|파도풀|인피니티풀|풀장|댄스|미러볼|비트\s*플로어|DJ\s*몽글|pool|dance/i.test(hay)) return false;
      return true;
    }
    function m62ScrubText(txt) {
      if (!txt) return txt;
      var out = String(txt);
      out = out.replace(/수영장(?:\s*[×x]\s*1\.15)?(?:\s*·\s*)?/g, '');
      out = out.replace(/댄스 스테이지(?:\s*[×x]\s*1\.15)?(?:\s*·\s*)?/g, '');
      out = out.replace(/→\s*·/g, '→').replace(/·\s*·/g, '·').replace(/^\s*·\s*|\s*·\s*$/g, '');
      return out;
    }

    /* 2-1) 구역 탭 순서: 화이트리스트만 */
    try { m37ZoneOrder = function () { return M62_VERIFIED_FACILITIES.slice(); }; } catch (eZO62) {}

    /* 2-2) 완성형 세트 프리셋 목록에서 미구현 시설(pool/dance) 제거 */
    try {
      if (typeof M43_PRESETS !== 'undefined' && M43_PRESETS) {
        for (var pi = M43_PRESETS.length - 1; pi >= 0; pi--) {
          if (!m62FacilityVerified(M43_PRESETS[pi].zone)) { try { delete M43_PRESET_BY_KEY[M43_PRESETS[pi].key]; } catch (eP0) {} M43_PRESETS.splice(pi, 1); }
        }
      }
      if (typeof M46_BY_KEY !== 'undefined' && M46_BY_KEY) {
        for (var mk in M46_BY_KEY) { if (!m62FacilityVerified(M46_BY_KEY[mk].zone)) { try { delete M46_BY_KEY[mk]; } catch (eP1) {} } }
      }
      if (typeof M46_PRESETS !== 'undefined' && M46_PRESETS) {
        for (var mi = M46_PRESETS.length - 1; mi >= 0; mi--) {
          if (!m62FacilityVerified(M46_PRESETS[mi].zone)) M46_PRESETS.splice(mi, 1);
        }
      }
    } catch (ePr62) {}

    /* 2-3) 전체 가구 시트: 카테고리 칩·아이템 목록에서 미구현 시설 숨김 */
    try {
      if (typeof ZONE_CATS !== 'undefined' && ZONE_CATS && ZONE_CATS.splice) {
        for (var ci = ZONE_CATS.length - 1; ci >= 0; ci--) { if (M62_HIDDEN_FACILITIES.indexOf(ZONE_CATS[ci]) !== -1) ZONE_CATS.splice(ci, 1); }
      }
    } catch (eZC62) {}
    try {
      m33SheetCats = function () {
        return [['all', '전체'], ['bed', '침대'], ['room', '객실'], ['lobby', '로비'], ['restaurant', '레스토랑'], ['bar', '바'], ['spa', '스파'], ['gym', '헬스장'], ['common', '공용'], ['monthly', '월간']];
      };
      m33RenderSheet = function () {
        var chips = document.getElementById('itemSheetChips');
        var grid = document.getElementById('itemSheetGrid');
        if (itemFilter && M62_HIDDEN_FACILITIES.indexOf(itemFilter) !== -1) { try { itemFilter = 'all'; } catch (eF0) {} }
        if (chips) {
          chips.innerHTML = m33SheetCats().map(function (c) {
            return '<button class="chip' + (itemFilter === c[0] ? ' active' : '') + '" data-filter="' + c[0] + '" type="button">' + esc(c[1]) + '</button>';
          }).join('');
        }
        var items = CATALOG.filter(function (d) { return (itemFilter === 'all' || d.categoryId === itemFilter) && m62ItemVisible(d); });
        if (grid) {
          grid.innerHTML = items.map(function (d) {
            var locked = (d.unlockStage > cityStage()) || (typeof m34ItemLocked === 'function' && m34ItemLocked(d));
            var sel = tool === 'item:' + d.id;
            var costTxt = (typeof m34SheetCost === 'function') ? m34SheetCost(d) : (d.price.toLocaleString() + '원 · ★' + d.tier);
            var metaTxt = (typeof m34SheetMeta === 'function') ? m34SheetMeta(d, locked) : (locked ? '🔒 ' + d.unlockStage + '단계 해금' : fpSizeLabel(d) + ' · ' + d.unlockStage + '단계');
            return '<button class="sheet-card' + (sel ? ' active' : '') + (locked ? ' locked' : '') + '" data-tool="item:' + esc(d.id) + '" type="button">' +
              '<span class="sc-emoji">' + d.emoji + '</span>' +
              '<span class="sc-name">' + esc(d.name) + '</span>' +
              '<span class="sc-cost">' + costTxt + '</span>' +
              '<span class="sc-meta">' + metaTxt + '</span></button>';
          }).join('');
        }
        var title = document.getElementById('itemSheetTitle');
        if (title) title.textContent = '🛋️ 전체 가구 ' + items.length + '종';
      };
    } catch (eM33f) {}

    /* 2-4) ✨ 새 시설 모달: 미구현 시설 제외 */
    try {
      m40OpenFacilities = function () {
        var stage = cityStage();
        var types = ['restaurant', 'bar', 'spa', 'gym'];
        /* M6.4 — 4F/5F 해금 시에만 새 시설 추가 노출 (잠긴 층·새 게임에서는 기존 4종 그대로) */
        try {
          if (window.__HA_M61__ && typeof window.__HA_M61__.floor === 'function') {
            var m64f3 = window.__HA_M61__.floor(3), m64f4 = window.__HA_M61__.floor(4);
            if (m64f3 && m64f3.unlocked) types.push('dancehall');
            if (m64f4 && m64f4.unlocked) types.push('skylounge');
          }
        } catch (eM64fn) {}
        /* M6.3.2 [P2] — 헤더 단계 표기 ↔ 3F 헬스장 조기 해금·보는 층 정합 안내 */
        var m632note = '';
        try { if (window.__HA_M632__ && __HA_M632__.facilityStageNote) m632note = __HA_M632__.facilityStageNote(); } catch (eSn32) { m632note = ''; }
        var html = '<p class="m40-fac-lead">단계가 오르면 새 시설이 열려요 · 지금 <b>' + stage + '단계</b>' + (m632note ? (' <span class="m632-fac-note" style="font-weight:800;color:#6b4a20">' + esc(m632note) + '</span>') : '') + '</p><div class="m40-fac-list">';
        for (var i = 0; i < types.length; i++) {
          var t = types[i]; var zt = ZONE_TYPES[t];
          if (!zt || !m62FacilityVerified(t)) continue;
          var locked = zt.unlockStage > stage;
          html += '<div class="m40-fac-row' + (locked ? ' locked' : '') + '">' +
            '<span class="m40-fac-ico">' + zt.emoji + '</span>' +
            '<span class="m40-fac-main"><b>' + esc(zt.name) + '</b>' + (locked ? ' <span class="m40-fac-lock">🔒 ' + zt.unlockStage + '단계</span>' : '') + '<small>' + esc(zt.hint || '') + '</small></span>' +
            (locked ? '<button type="button" class="m40-fac-btn locked" disabled>' + zt.unlockStage + '단계</button>' : '<button type="button" class="m40-fac-btn" data-m40zone="' + esc(t) + '">🛠️ 짓기</button>') +
            '</div>';
        }
        html += '</div>';
        html += '<p class="m40-sq-note">⭐ 리뷰 확장: 손님이 시설의 불만·칭찬을 리뷰로 남겨요. <b>⭐ 리뷰</b> 버튼에서 확인할 수 있어요.</p>';
        html += '<div class="m40-sq-extra"><button type="button" class="m40-sq-extra-btn" data-m40="edit">🛠️ 직접 꾸미기로 전체 보기</button></div>';
        openModal('✨ 새 시설 — 단계별 해금', html);
      };
    } catch (eM40f) {}

    /* 2-5) 시설 리뷰 계산/모달/다음 목표: 미구현 시설 제외 (내부 시설 완공 보상 로직은 유지) */
    try {
      var __m62PrevReviewAfter = (window.__HA_M34_H__ && window.__HA_M34_H__.reviewAfter) || null;
      window.__HA_M34_H__.reviewAfter = function (review, g) {
        var beforeLen = (G && G.reviews) ? G.reviews.length : 0;
        var beforeTotal = (G && G.stats) ? (G.stats.reviewsTotal || 0) : 0;
        var repBefore = (G && G.rep) ? m62Json(G.rep) : null;
        var ret;
        try { ret = __m62PrevReviewAfter ? __m62PrevReviewAfter.apply(this, arguments) : undefined; } catch (e0) {}
        try {
          if (G && G.reviews && G.reviews.length > beforeLen) {
            var added = G.reviews.slice(beforeLen);
            var hiddenAdded = false;
            for (var i = 0; i < added.length; i++) { if (added[i] && added[i].kind === 'facility' && M62_HIDDEN_FACILITIES.indexOf(added[i].facility) !== -1) { hiddenAdded = true; break; } }
            if (hiddenAdded) {
              G.reviews.length = beforeLen;
              if (G.stats) G.stats.reviewsTotal = beforeTotal;
              if (repBefore) G.rep = repBefore;
            }
          }
          if (review && !review.kind) {
            if ((review.stars || 0) >= 4) m62OnSatisfiedCheckout(review, g);
            else m62BreakStreak('checkout');   /* P1-4 — 불만족 체크아웃(<4★) 연속 즉시 리셋 */
          }
        } catch (e1) {}
        return ret;
      };
    } catch (eRA62) {}

    try {
      m37ReviewsModalHtml = function () {
        var facs = [];
        for (var i = 0; i < M37_FACS.length; i++) { if (M62_HIDDEN_FACILITIES.indexOf(M37_FACS[i].key) === -1 && m62FacilityVerified(M37_FACS[i].zone)) facs.push(M37_FACS[i]); }
        var builtN = 0;
        for (var bi = 0; bi < facs.length; bi++) if (m37FacBuilt(facs[bi].key)) builtN++;
        var html = '';
        html += '<div class="m37-rv-summary">🏆 시설 보너스: 방문 속도 +' + (builtN * 10) + '% · 수용 인원 +' + Math.min(2, Math.floor(builtN / 2)) + ' · 지은 시설 ' + builtN + '/' + facs.length + '</div>';
        html += '<div class="m37-fac-list">';
        for (var fi = 0; fi < facs.length; fi++) {
          var f = facs[fi];
          var built = m37FacBuilt(f.key);
          var unlocked = m37FacUnlocked(f);
          if (built) {
            html += '<div class="m37-fac-row good" data-fac="' + f.key + '"><span class="m37-fac-emoji">' + f.emoji + '</span>' +
              '<div class="m37-fac-main"><b>' + esc(f.name) + ' <span class="m37-fac-ok">✓ 운영 중 · 방문 +10%</span></b>' +
              '<small>“' + esc(f.praise[fi % f.praise.length]) + '”</small></div></div>';
          } else if (unlocked) {
            var bad = m37FacComplainCount(f.key);
            html += '<div class="m37-fac-row bad" data-fac="' + f.key + '"><span class="m37-fac-emoji">' + f.emoji + '</span>' +
              '<div class="m37-fac-main"><b>' + esc(f.name) + ' <span class="m37-fac-miss">부족 · 손님 불만' + (bad ? ' ' + bad + '건' : '') + '</span></b>' +
              '<small>“' + esc(f.complain[fi % f.complain.length]) + '”</small>' +
              '<small class="m37-fac-hint">필요: ' + esc(f.hint) + '</small></div>' +
              '<button class="m37-build-btn" type="button" data-build="' + f.key + '">🔨 바로 짓기</button></div>';
          } else {
            var zt = ZONE_TYPES[f.zone];
            html += '<div class="m37-fac-row locked" data-fac="' + f.key + '"><span class="m37-fac-emoji">' + f.emoji + '</span>' +
              '<div class="m37-fac-main"><b>' + esc(f.name) + ' <span class="m37-fac-miss">🔒 ' + (zt ? zt.unlockStage : '?') + '단계 해금</span></b>' +
              '<small>단계를 올리면 이 시설을 지어 손님 리뷰를 바꿀 수 있어요.</small></div></div>';
          }
        }
        html += '</div>';
        var list = (G.reviews || []).slice().reverse().filter(function (rv) { return !(rv && rv.kind === 'facility' && M62_HIDDEN_FACILITIES.indexOf(rv.facility) !== -1); }).slice(0, 30);
        html += '<div class="section-title" style="margin-top:8px">체크아웃 리뷰 ' + (G.stats.reviewsTotal || 0) + '개</div>';
        if (!list.length) html += '<p>아직 리뷰가 없어요. 손님이 체크아웃하면 리뷰가 쌓입니다.</p>';
        else {
          html += list.map(function (rv) {
            var badge = '';
            if (rv.kind === 'facility') {
              var cls = rv.mood === 'good' ? 'good' : 'bad';
              badge = '<span class="m37-rev-fac ' + cls + '">' + (rv.facilityEmoji || '🏨') + ' ' + esc(rv.facilityName || '시설') + ' ' + (rv.mood === 'good' ? (rv.converted ? '✓ 칭찬 전환' : '칭찬') : '불만') + '</span>';
            }
            var buildBtn = '';
            if (rv.kind === 'facility' && rv.mood === 'bad' && !rv.converted) {
              var ff = m37FacByKey(rv.facility);
              if (ff && M62_HIDDEN_FACILITIES.indexOf(ff.key) === -1 && !m37FacBuilt(ff.key) && m37FacUnlocked(ff)) buildBtn = '<button class="m37-build-btn sm" type="button" data-build="' + ff.key + '">🔨 바로 짓기</button>';
            }
            var zid = rv.zoneId || '';
            return '<div class="list-row rev-row" data-zone="' + esc(zid) + '"><div class="grow"><strong>' + '★'.repeat(rv.stars) + ' ' + esc(rv.guest) + '</strong>' + badge +
              ' <small>· ' + rv.day + '일차 · ' + esc(rv.zoneName) + '</small><br><small>' + esc(rv.text) + '</small><br>' +
              '<small>청결 ' + rv.factors.clean + ' · 대기 ' + rv.factors.wait + ' · 등급 ' + rv.factors.grade + ' · 친절 ' + rv.factors.kind + ' · 가격 ' + rv.factors.price + '</small></div>' +
              buildBtn + '<span style="font-size:10px;color:var(--muted)">→ 이동</span></div>';
          }).join('');
        }
        return html;
      };
    } catch (eRM62) {}

    try {
      m37ReviewCardSub = function () {
        try {
          var total = (G.stats && G.stats.reviewsTotal) || 0;
          var bad = 0;
          for (var i = 0; i < G.reviews.length; i++) { var r = G.reviews[i]; if (r.kind === 'facility' && r.mood === 'bad' && !r.converted && M62_HIDDEN_FACILITIES.indexOf(r.facility) === -1) bad++; }
          return total + '개' + (bad ? ' · 불만 ' + bad : '');
        } catch (e) { return ((G && G.stats && G.stats.reviewsTotal) || 0) + '개'; }
      };
    } catch (eRC62) {}
    try {
      m37NextReviewGoal = function () {
        try {
          var latest = null;
          for (var i = G.reviews.length - 1; i >= 0; i--) {
            var r = G.reviews[i];
            if (r.kind === 'facility' && r.mood === 'bad' && !r.converted) {
              if (M62_HIDDEN_FACILITIES.indexOf(r.facility) !== -1) continue;
              latest = r; break;
            }
          }
          if (!latest) return null;
          var f = m37FacByKey(latest.facility);
          if (!f || M62_HIDDEN_FACILITIES.indexOf(f.key) !== -1 || m37FacBuilt(f.key) || !m37FacUnlocked(f)) return null;
          return { key: 'm37review:' + f.key + ':' + G.reviews.length, msg: '⭐ 리뷰 해결: ' + f.name + ' 짓기', btn: f.emoji + ' 바로 짓기', run: function () { m37JumpFacility(f.key); } };
        } catch (e) { return null; }
      };
    } catch (eNG62) {}

    /* 2-6) 구인광고에서 '수영장 안전요원' 광고 제거 (수영장 시설 미구현) */
    try {
      if (typeof M37_ADS !== 'undefined' && M37_ADS && M37_ADS.length) {
        for (var ai = M37_ADS.length - 1; ai >= 0; ai--) {
          if (M37_ADS[ai] && /수영장/.test(String(M37_ADS[ai].job || ''))) M37_ADS.splice(ai, 1);
        }
      }
    } catch (eAds62) {}

    /* 2-7) 4계절 패널의 테마 시설 문구에서 미구현 시설 문구 제거 */
    try {
      if (window.__HA_M59__ && typeof window.__HA_M59__.panelHtml === 'function') {
        var __m62PrevPanelHtml = window.__HA_M59__.panelHtml;
        window.__HA_M59__.panelHtml = function () { try { return m62ScrubText(__m62PrevPanelHtml.apply(this, arguments)); } catch (e) { return ''; } };
      }
      if (window.__HA_M59__ && typeof window.__HA_M59__.openPanel === 'function') {
        var __m62PrevOpenPanel = window.__HA_M59__.openPanel;
        window.__HA_M59__.openPanel = function () {
          var r = __m62PrevOpenPanel.apply(this, arguments);
          try {
            var body = document.getElementById('modalBody');
            if (body) {
              var w = document.createTreeWalker(body, NodeFilter.SHOW_TEXT, null);
              var list = []; while (w.nextNode()) list.push(w.currentNode);
              for (var i = 0; i < list.length; i++) {
                var t = list[i].nodeValue;
                if (t && (t.indexOf('수영장') !== -1 || t.indexOf('댄스') !== -1)) list[i].nodeValue = m62ScrubText(t);
              }
            }
          } catch (e0) {}
          return r;
        };
      }
    } catch (eM5962) {}

    /* ---------------- 3) A. 방 만들기 3탭 — 테마 패키지 ---------------- */
    function m62PkgPreset(key) {
      var P = M62_PACKAGES[key];
      if (!P) return null;
      return { key: 'pkg_' + key, m62pkg: key, zone: 'room', name: P.emoji + ' ' + P.name, short: P.name, emoji: P.emoji,
        w: 4, h: 4, floor: P.floor, items: P.items.slice(), sub: P.tag };
    }
    function m62PkgRate(zone) {
      try {
        if (!zone || zone.type !== 'room') return null;
        var s = m62Ensure();
        var key = s && s.pkg ? s.pkg[zone.id] : null;
        if (!key || !M62_PACKAGES[key]) return null;
        return M62_PACKAGES[key].rate;
      } catch (e) { return null; }
    }
    try {
      var __m62PrevRoomRate = roomRate;
      roomRate = function (zone) {
        try {
          var pr = m62PkgRate(zone);
          if (pr !== null) return pr;
        } catch (e0) {}
        return __m62PrevRoomRate.apply(this, arguments);
      };
    } catch (eRR62) {}

    /* 견적: 패키지는 고정 패키지 가격 */
    try {
      var __m62PrevPresetQuote = m43PresetQuote;
      m43PresetQuote = function (p, rect) {
        var q = __m62PrevPresetQuote.apply(this, arguments);
        try {
          if (q && p && p.m62pkg && q.ok && M62_PACKAGES[p.m62pkg]) q.total = M62_PACKAGES[p.m62pkg].price;
        } catch (e0) {}
        return q;
      };
    } catch (eQ62) {}

    /* 패키지 적용 직후: 고정가 정산 + paidCost 분배 + 세트/테마 기록 */
    function m62AfterApplyPreset(z, q, p, rect) {
      try {
        var P = M62_PACKAGES[p.m62pkg]; if (!P || !z || !q) return;
        var s = m62Ensure(); if (!s) return;
        var T = P.price;
        var m41Add = 0;
        try {
          var m41L = window.__HA_M41_LAST__ || [];
          for (var mi = 0; mi < m41L.length; mi++) {
            if (m41L[mi] && m41L[mi].zoneId === z.id) {
              m41Add += (m41L[mi].cost || 0);
              var dd = G.tiles[m41L[mi].y] && G.tiles[m41L[mi].y][m41L[mi].x];
              if (dd && dd.door) { dd.pd = false; dd.pw = false; }
            }
          }
        } catch (eM41) {}
        var preCharged = (q.floorCost || 0) + (q.wallCost || 0) + (q.furnCost || 0) + m41Add;
        var fixDelta = preCharged - T;
        if (fixDelta !== 0) { G.cash += fixDelta; G.daily.capex = Math.max(0, (G.daily.capex || 0) - fixDelta); }
        var txId = G.paidTxIds && G.paidTxIds.length ? G.paidTxIds[G.paidTxIds.length - 1] : '';
        var insts = [];
        for (var i = 0; i < G.instances.length; i++) { if (G.instances[i].paidTxId === txId) insts.push(G.instances[i]); }
        for (var fc = 0; fc < (q.floorCells || []).length; fc++) { var c = q.floorCells[fc]; var tt = G.tiles[c[1]][c[0]]; if (tt) tt.pf = false; }
        for (var wc = 0; wc < (q.newWalls || []).length; wc++) { var c2 = q.newWalls[wc]; var tw = G.tiles[c2[1]][c2[0]]; if (tw) { tw.pw = false; tw.pd = false; } }
        if (q.door) { var dt = G.tiles[q.door.y] && G.tiles[q.door.y][q.door.x]; if (dt && dt.door) { dt.pd = false; dt.pw = false; } }
        var wsum = 0;
        for (var j = 0; j < insts.length; j++) { var def = ITEM_BY_ID[insts[j].itemId]; wsum += (def && def.price) || 0; }
        var left = T, uids = [];
        for (var k = 0; k < insts.length; k++) {
          var def2 = ITEM_BY_ID[insts[k].itemId];
          var share = (k === insts.length - 1) ? Math.max(0, left) : Math.floor(T * ((def2 && def2.price) || 0) / Math.max(1, wsum));
          insts[k].paidCost = share;
          insts[k].m62pkg = p.m62pkg;
          insts[k].m52set = 'pkg_' + p.m62pkg;
          left -= share; uids.push(insts[k].uid);
        }
        s.pkg[z.id] = p.m62pkg;
        s.stats.packagesBuilt = (s.stats.packagesBuilt || 0) + 1;
        try {
          if (!G.m52sets) G.m52sets = {};
          G.m52sets[z.id] = { key: 'pkg_' + p.m62pkg, name: P.name, emoji: P.emoji, total: T, natural: q.total || T,
            itemUids: uids, rect: { x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2 },
            floorCells: (q.floorCells || []).map(function (c) { return [c[0], c[1]]; }),
            ringCells: (q.newWalls || []).map(function (c) { return [c[0], c[1]]; }),
            doorCell: q.door ? [q.door.x, q.door.y] : null, at: (G.day || 1) };
          var ks = Object.keys(G.m52sets);
          if (ks.length > 60) { ks.sort(function (a, b) { return (G.m52sets[a].at || 0) - (G.m52sets[b].at || 0); }); for (var d = 0; d < ks.length - 60; d++) delete G.m52sets[ks[d]]; }
        } catch (eM52) {}
      } catch (e0) {}
    }
    try {
      var __m62PrevAfterApply = window.__HA_M52_AFTER_APPLY__ || null;
      window.__HA_M52_AFTER_APPLY__ = function (z, q, p, rect) {
        try {
          if (p && p.m62pkg) { m62AfterApplyPreset(z, q, p, rect); return; }
          if (__m62PrevAfterApply) __m62PrevAfterApply.apply(this, arguments);
        } catch (e) {}
      };
    } catch (eAA62) {}

    function m62EnsureLandingHere() {
      try {
        if (window.__HA_M61__ && typeof __HA_M61__.ensureLanding === 'function') {
          var af = __HA_M61__.active ? (__HA_M61__.active() | 0) : 0;
          if (af >= 1) {
            var lr = __HA_M61__.ensureLanding(af);
            if (lr) m62Stat.landings = (m62Stat.landings || 0) + 1;
            return lr;
          }
          /* M6.2.3 — 빈 1F 에 상층이 열려 있는 레거시/강제 상태여도 랜딩 복도+계단 100% 보장 */
          try { if (typeof __HA_M61__.ensureEmptyFirstFloorLanding === 'function') __HA_M61__.ensureEmptyFirstFloorLanding(); } catch (eEL) {}
        }
      } catch (e) {}
      return null;
    }
    /* M6.2.2 P2 — 방 패키지 완성/교체 직후 설치 패널을 자동으로 닫아 월드·진행칩·말풍선을 가리지 않게 */
    function m62CloseInstallPanel() {
      try { selected = null; } catch (e0) {}
      try { inspectorOpen = false; } catch (e1) {}
      try { var ip = document.getElementById('inspectPanel'); if (ip && ip.classList) ip.classList.remove('show'); } catch (e2) {}
      m62Stat.panelCloses = (m62Stat.panelCloses || 0) + 1;
    }

    function m62BuildPackage(key, forcedRect) {
      var P = M62_PACKAGES[key]; if (!P) return null;
      var s = m62Ensure(); if (!s || !G) return null;
      var p = m62PkgPreset(key); if (!p) return null;
      try { m62EnsureLandingHere(); } catch (eLandB) {}
      var best = null;
      try { best = forcedRect ? { rect: forcedRect } : m43PresetBestSpot(p); } catch (e) { best = null; }
      if (!best || !best.rect) { m62Toast('🛏️ 방을 지을 자리가 없어요 — 🛠️ 직접 꾸미기로 자리를 비워 주세요'); return null; }
      var rect = best.rect;
      var q = null;
      try { q = m43PresetQuote(p, rect); } catch (e2) { q = null; }
      if (!q || !q.ok) { m62Toast('❌ ' + ((q && q.reason) || '여기엔 지을 수 없어요')); return null; }
      if (G.cash < P.price) { m62Toast('💰 코인이 부족해요 — ' + P.emoji + ' ' + P.name + ' ' + m62Num(P.price) + '원 (지금 ' + m62Num(G.cash) + '원)'); return null; }
      /* M6.2.3 [GPT #509 P1①] — 표기 가격(P.price) 단일 잔고 기준.
       * 내부 원가(q.floorCost+wallCost+furnCost+doorNet)가 표기 가격보다 커서 결제 도중 잔고가 부족해지면
       * m41 자동 문이 건너뛰어져 '이미 구역 / 자리에 지을 수 없어요'로 실패하던 불일치 제거:
       * 원가−표기가 차액을 잠시 선지급(브리지)해 두고, 고정가 정산(m62AfterApplyPreset) 뒤 회수한다.
       * 최종 차감 = 항상 P.price (399 차단 / 400 성공·잔액 0 / 619 성공·잔액 219 / 900 성공·잔액 500). */
      var m62rawPre = (q.floorCost || 0) + (q.wallCost || 0) + (q.furnCost || 0) + (q.doorNet || 0);
      var m62bridge = Math.max(0, Math.round((m62rawPre - P.price) * 100) / 100);
      if (m62bridge > 0) { try { window.__HA_M62_BRIDGE__ = m62bridge; } catch (eBr0) {} G.cash = Math.round((G.cash + m62bridge) * 100) / 100; }
      var res = null;
      try { res = m43ApplyPreset(p, rect); } catch (e3) { res = null; }
      if (m62bridge > 0) {
        try { window.__HA_M62_BRIDGE__ = 0; } catch (eBr1) {}
        G.cash = Math.round((G.cash - m62bridge) * 100) / 100;
        try { m62Stat.bridgeRefunded = Math.round(((m62Stat.bridgeRefunded || 0) + m62bridge) * 100) / 100; } catch (eBr2) {}
      }
      if (!res || !res.zone) return null;
      try { if (s.pkg[res.zone.id] !== key) s.pkg[res.zone.id] = key; } catch (e4) {}
      try {
        if (s.counterStart && !s.firstRoomDone) m62CompleteFirstRoom(res.zone);
      } catch (e5) {}
      try { if (typeof m43Preset !== 'undefined' && m43Preset) m43CancelPreset(true); } catch (e6b) {}
      try { if (window.__HA_M61__ && __HA_M61__.refreshAll) __HA_M61__.refreshAll(); } catch (e6) {}
      try { m62CloseInstallPanel(); } catch (eCp) {}
      try { m62ScheduleTidyAfterPackage(); } catch (eTd) {}
      try { saveState(true); } catch (e7) {}
      try { m62SyncUi(); } catch (e8) {}
      return res;
    }

    /* ---------------- M6.2.3 P2② — 패키지 완성/교체 후 3초 뒤 자동 정리 ----------------
     * 완성 토스트(되돌리기 토스트 포함) · 불필요한 검사 칩(점검 패널/컨텍스트 칩) · 하단 임시 테마 바(m52SetBar)가
     * 3~4초 뒤에도 화면 아래를 계속 차지하지 않게 자동으로 닫거나 접는다. */
    var M62_TIDY_MS = 3200;
    var m62TidyTimer = null;
    function m62TidyAfterPackage() {
      var did = { toast: false, panel: false, setBar: false, ctxBar: false, m43Bar: false };
      try {
        var t = document.getElementById('toast');
        if (t && t.classList && (t.classList.contains('show') || t.classList.contains('m44-has-undo'))) {
          t.classList.remove('show'); t.classList.remove('m44-has-undo');
          try { t.removeAttribute('data-m44-undo'); } catch (e0) {}
          try { var ub = t.querySelector('#m44UndoBtn'); if (ub && ub.parentNode) ub.parentNode.removeChild(ub); } catch (e1) {}
          did.toast = true;
        }
      } catch (e2) {}
      try {
        var ip = document.getElementById('inspectPanel');
        if (ip && ip.classList && ip.classList.contains('show')) { m62CloseInstallPanel(); did.panel = true; }
        else { try { selected = null; inspectorOpen = false; } catch (eS0) {} }
      } catch (e3) {}
      try {
        var sb = document.getElementById('m52SetBar');
        if (sb && !sb.hidden) { sb.hidden = true; did.setBar = true; }
        try { if (window.__HA_M52__ && __HA_M52__.setMode) __HA_M52__.setMode('root'); } catch (eM52m) {}
      } catch (e4) {}
      try {
        var cb = document.getElementById('m34CtxBar');
        if (cb && !cb.hidden) { cb.hidden = true; did.ctxBar = true; }
      } catch (e5) {}
      try {
        var b43 = document.getElementById('m43Bar');
        if (b43 && !b43.hidden && (typeof m43Preset === 'undefined' || !m43Preset)) { b43.hidden = true; did.m43Bar = true; }
      } catch (e6) {}
      try { if (typeof updateHud === 'function') updateHud(); } catch (e7) {}
      m62Stat.tidyRuns = (m62Stat.tidyRuns || 0) + 1;
      m62Stat.tidyLast = did;
      m62Stat.tidyAt = (typeof performance !== 'undefined' && performance.now) ? Math.round(performance.now()) : Date.now();
      return did;
    }
    function m62ScheduleTidyAfterPackage() {
      try { if (m62TidyTimer) clearTimeout(m62TidyTimer); } catch (e0) {}
      m62TidyTimer = setTimeout(function () { m62TidyTimer = null; try { m62TidyAfterPackage(); } catch (e) {} }, M62_TIDY_MS);
      m62Stat.tidyScheduled = (m62Stat.tidyScheduled || 0) + 1;
    }

    /* P1-3 — 패키지 교체: 사전 검증(배치·문 위치) → 추가 가구 확인/환급 → paidCost 실제 지불 기준 분배 → 같은 테마 차단 */
    function m62RefundOf(inst) {
      try {
        if (window.__HA_M44__ && window.__HA_M44__.refundOf) { var r0 = window.__HA_M44__.refundOf(inst); if (typeof r0 === 'number') return r0; }
      } catch (e0) {}
      try {
        var tx = String(inst && inst.paidTxId || '');
        var basis = (inst && inst.paidCost !== undefined && inst.paidCost !== null) ? inst.paidCost : ((tx.indexOf('tx_starter_') === 0 || tx.indexOf('tx_gift_') === 0) ? 0 : (inst.paidPrice || 0));
        return Math.floor((basis || 0) * DEMOLISH_REFUND);
      } catch (e1) { return 0; }
    }
    function m62BoundaryCells(z) {
      var out = [];
      for (var y = z.y1 - 1; y <= z.y2 + 1; y++) for (var x = z.x1 - 1; x <= z.x2 + 1; x++) {
        if (x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2) continue;
        if (!inBounds(x, y)) continue;
        var t = G.tiles[y][x];
        if (t && (t.wall || t.door)) out.push([x, y, t.door ? 1 : 0]);
      }
      return out;
    }
    /* 사전 검증 — 새 테마 배치의 방 안 통로 연결 + 문 위치(기존 문 우선 → 벽 후보) + 외부 도달 가능 여부를
       결제·교체 실행 전에 시뮬레이션. 실패 시 차감·변경·성공 토스트 0건. */
    function m62PrecheckSwap(z, layout) {
      try {
        var occ = {};
        for (var i = 0; i < layout.items.length; i++) {
          var cs = layout.items[i].cells || [];
          for (var j = 0; j < cs.length; j++) occ[cs[j][0] + ',' + cs[j][1]] = 1;
        }
        var freeM = [];
        for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) if (!occ[x + ',' + y]) freeM.push([x, y]);
        if (!freeM.length) return { ok: false, reason: 'free0' };
        var bound = m62BoundaryCells(z);
        var doors = [], walls = [];
        for (var bi = 0; bi < bound.length; bi++) { if (bound[bi][2]) doors.push(bound[bi]); else walls.push(bound[bi]); }
        /* M6.4 — 문 후보 우선순위: ① 복도와 직교 인접한 기존 문 → ② 복도와 직교 인접한 벽 → ③ 기타 기존 문 → ④ 기타 외부 도달 벽 */
        var m64DoorRank = function (c, isDoor) {
          try {
            var bx = c[0], by = c[1];
            var dz = [[1, 0], [-1, 0], [0, 1], [0, -1]];
            for (var di = 0; di < 4; di++) {
              var zx = bx + dz[di][0], zy = by + dz[di][1];
              if (zx < z.x1 || zx > z.x2 || zy < z.y1 || zy > z.y2) continue;
              var ox = bx - dz[di][0], oy = by - dz[di][1];
              if (ox >= z.x1 && ox <= z.x2 && oy >= z.y1 && oy <= z.y2) continue;
              var oz = null; try { oz = zoneAt(ox, oy); } catch (eZ) { oz = null; }
              if (oz && oz.type === 'corridor') return isDoor ? 0 : 1;
            }
          } catch (eR) {}
          return isDoor ? 2 : 3;
        };
        var allCands = doors.concat(walls);
        allCands.sort(function (a, b) { return m64DoorRank(a, !!a[2]) - m64DoorRank(b, !!b[2]); });
        var cands = allCands;
        var reach = null;
        try { reach = computeReach(null); } catch (er) { reach = null; }
        var W = G.cols;
        var dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
        /* 문이 외부에서 도달 가능한가: 기존 문은 reach 그대로, 벽 후보는 문으로 열면 바깥 4방향 중 하나가 reach 가능하면 OK */
        var outsideOk = function (cx, cy) {
          if (!reach) return true;
          if (reach[cy * W + cx]) return true;
          for (var oi = 0; oi < 4; oi++) {
            var ox = cx + dirs[oi][0], oy = cy + dirs[oi][1];
            if (ox >= z.x1 && ox <= z.x2 && oy >= z.y1 && oy <= z.y2) continue;
            if (!inBounds(ox, oy)) continue;
            if (reach[oy * W + ox]) return true;
          }
          return false;
        };
        var works = function (cx, cy) {
          if (!outsideOk(cx, cy)) return false;
          var adj = [];
          for (var di = 0; di < 4; di++) {
            var nx = cx + dirs[di][0], ny = cy + dirs[di][1];
            if (nx < z.x1 || nx > z.x2 || ny < z.y1 || ny > z.y2) continue;
            if (!occ[nx + ',' + ny]) adj.push([nx, ny]);
          }
          if (!adj.length) return false;
          var seen = {}, q = adj.slice(), cnt = 0;
          while (q.length) {
            var cur = q.pop(); var kk = cur[0] + ',' + cur[1];
            if (seen[kk]) continue; seen[kk] = 1; cnt++;
            for (var d2 = 0; d2 < 4; d2++) {
              var ax = cur[0] + dirs[d2][0], ay = cur[1] + dirs[d2][1];
              if (ax < z.x1 || ax > z.x2 || ay < z.y1 || ay > z.y2) continue;
              if (occ[ax + ',' + ay] || seen[ax + ',' + ay]) continue;
              q.push([ax, ay]);
            }
          }
          return cnt === freeM.length;
        };
        for (var ci = 0; ci < cands.length; ci++) {
          if (works(cands[ci][0], cands[ci][1])) return { ok: true, door: [cands[ci][0], cands[ci][1]], existingDoor: !!cands[ci][2], wallCount: walls.length };
        }
        return { ok: false, reason: 'no_door' };
      } catch (e) { return { ok: false, reason: 'err' }; }
    }

    /* M6.2.2 — 이 방에 지금까지 실제로 지불한 기준액(누적 지불 크레딧).
       다운그레이드에도 환급하지 않고 이 기준액을 보존해 재업그레이드 때 차액만 결제(이중 과금 0). */
    function m62ZonePaidBasis(z, oldKey) {
      try {
        if (z && G && G.m52sets && G.m52sets[z.id]) {
          var rec = G.m52sets[z.id];
          if (Number(rec.total) > 0 && String(rec.key || '').indexOf('pkg_') === 0) return Number(rec.total);
        }
        if (oldKey && M62_PACKAGES[oldKey]) return M62_PACKAGES[oldKey].price;
      } catch (e) {}
      return 0;
    }
    function m62SwapQuote(z, newKey) {
      var P = M62_PACKAGES[newKey];
      var s = m62Ensure();
      var oldKey = (s && z) ? (s.pkg[z.id] || null) : null;
      if (!z || !P) return { ok: false, reason: 'bad' };
      var curPaid = m62ZonePaidBasis(z, oldKey);
      var diff = Math.max(0, P.price - curPaid);
      var refund = 0;   /* 다운그레이드 환급 없음 — 크레딧 보존 */
      var newBasis = Math.max(curPaid, P.price);
      return { ok: true, zoneId: z.id, fromKey: oldKey, toKey: newKey, same: oldKey === newKey,
        curPaid: curPaid, price: P.price, diff: diff, refund: refund, newBasis: newBasis, policy: M62_SWAP_POLICY };
    }

    var m62PendingSwap = null;
    function m62SwapConfirm(z, newKey, extraN, extraRefund, diff, curPaid) {
      var P = M62_PACKAGES[newKey]; if (!P) return;
      m62PendingSwap = { zoneId: z.id, key: newKey };
      var html = '<div class="m62-pm">' +
        '<p class="m62-pm-lead">🪑 이 방에 패키지 외 <b>직접 추가한 가구 ' + extraN + '개</b>가 있어요.</p>' +
        '<p class="m62-pm-comp">교체하면 추가 가구는 <b>환급 +' + m62Num(extraRefund) + '원</b>하고 ' + P.emoji + ' ' + esc(P.name) + '(으)로 새 단장해요.' +
        (diff > 0 ? ' (추가 결제 ' + m62Num(diff) + '원)' : (' (추가 결제 0원' + (P.price < (curPaid || 0) ? ' · 환급 없음' : '') + ')')) + '</p>' +
        '<p class="m62-pm-policy">💡 ' + esc(M62_SWAP_POLICY) + '.</p>' +
        '<div class="m62-pm-foot">' +
        '<button type="button" class="m62-pm-go m62-confirm-btn" data-m62swapconfirm="1">🔄 교체하기</button>' +
        '<button type="button" class="m62-pm-direct" data-m62swapcancel="1">취소</button>' +
        '</div></div>';
      openModal('🔄 테마 교체 — 추가 가구 확인', html, function (body) {
        try {
          var okb = body.querySelector('[data-m62swapconfirm]');
          if (okb) okb.addEventListener('click', function (ev) {
            try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
            var pend = m62PendingSwap; m62PendingSwap = null;
            if (!pend) return;
            var res = m62SwapPackage(pend.zoneId, pend.key, { confirmed: true });
            if (res && res.zone) { try { closeModal(); } catch (e1) {} }
          });
          var cb = body.querySelector('[data-m62swapcancel]');
          if (cb) cb.addEventListener('click', function (ev) {
            try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
            m62PendingSwap = null;
            try { closeModal(); } catch (e1) {}
          });
        } catch (eB) {}
      });
      m62Sound('tap');
    }

    function m62SwapPackage(zoneId, newKey, opts) {
      opts = opts || {};
      var P = M62_PACKAGES[newKey]; if (!P) return null;
      var s = m62Ensure(); if (!s || !G) return null;
      var z = null; try { z = zoneById(zoneId); } catch (e) { z = null; }
      if (!z || z.type !== 'room') return null;
      var oldKey = s.pkg[z.id] || null;
      /* 같은 테마 재선택 차단 — 차액 0 무료 재생성·철거 환급 반복 악용 차단 */
      if (oldKey === newKey) { m62Toast('🍯 이미 이 테마로 꾸며져 있어요 — 다른 테마를 골라 주세요'); return null; }
      /* 손님이 묵거나 가구가 사용 중이면 교체 불가 */
      try {
        for (var gi = 0; gi < G.guests.length; gi++) {
          var g = G.guests[gi];
          if (g && (g.stayZoneId === z.id || (g.zoneId === z.id && g.hadRoom)) && g.state !== 'toExit' && g.state !== 'exit') { m62Toast('🛏️ 손님이 묵고 있는 방은 체크아웃 후 교체할 수 있어요'); return null; }
        }
        for (var ii = 0; ii < G.instances.length; ii++) {
          var it0 = G.instances[ii];
          if (it0.x >= z.x1 && it0.x <= z.x2 && it0.y >= z.y1 && it0.y <= z.y2 && (it0.state === 'in_use' || (it0.reserved && it0.reserved.length))) { m62Toast('🛏️ 사용 중인 방은 체크아웃 후 교체할 수 있어요'); return null; }
        }
      } catch (e0) {}
      var curPaid = m62ZonePaidBasis(z, oldKey);
      var diff = Math.max(0, P.price - curPaid);
      var newBasis = Math.max(curPaid, P.price);
      if (G.cash < diff) { m62Toast('💰 코인이 부족해요 — 교체 차액 ' + m62Num(diff) + '원 (지금 ' + m62Num(G.cash) + '원)'); return null; }
      var rect = { x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 };
      var p = m62PkgPreset(newKey);
      p.w = rect.x2 - rect.x1 + 1; p.h = rect.y2 - rect.y1 + 1;
      var layout = null;
      try { layout = m43PresetLayout(p, rect); } catch (e1) { layout = null; }
      if (!layout || !layout.ok) { m62Toast('❌ 이 방 크기에는 ' + P.name + ' 배치가 어려워요' + (layout && layout.reason ? ' — ' + layout.reason : '')); return null; }
      /* 사전 검증: 문 위치·통로 연결 — 실패 시 결제·교체 실행 자체를 하지 않는다 */
      var pre = m62PrecheckSwap(z, layout);
      if (!pre.ok) { m62Toast('❌ 문 위치·통로를 맞출 수 없어 교체를 멈췄어요 (차감 0원)'); return null; }
      /* 패키지 외 직접 추가한 가구 감지(있으면 확인 안내 + 환급 후 진행) */
      var rec0 = (G.m52sets && G.m52sets[z.id]) ? G.m52sets[z.id] : null;
      var pkgUids = {};
      if (rec0 && rec0.itemUids) for (var pu = 0; pu < rec0.itemUids.length; pu++) pkgUids[rec0.itemUids[pu]] = 1;
      var extras = [];
      for (var ii2 = 0; ii2 < G.instances.length; ii2++) {
        var it2 = G.instances[ii2];
        if (it2.x >= z.x1 && it2.x <= z.x2 && it2.y >= z.y1 && it2.y <= z.y2) {
          var isPkg = !!pkgUids[it2.uid] || (!!oldKey && it2.m62pkg === oldKey);
          if (!isPkg) extras.push(it2);
        }
      }
      var extraRefund = 0;
      for (var ex = 0; ex < extras.length; ex++) extraRefund += m62RefundOf(extras[ex]);
      extraRefund = Math.round(extraRefund * 100) / 100;
      if (extras.length && !opts.confirmed) {
        m62SwapConfirm(z, newKey, extras.length, extraRefund, diff, curPaid);
        return { needConfirm: true, zone: z, key: newKey, extras: extras.length, extraRefund: extraRefund, diff: diff, paidBasisBefore: curPaid };
      }
      /* 되돌리기용 백업(사후 검증 실패 시 차감·변경 0) */
      var bk = null;
      try {
        bk = { cash: G.cash, capex: (G.daily && G.daily.capex) || 0, refunds: (G.daily && G.daily.refunds) || 0,
          seq: G.seq, paidTxLen: (G.paidTxIds || []).length,
          insts: G.instances.map(function (x) { return JSON.parse(JSON.stringify(x)); }),
          jobs: G.jobs.map(function (x) { return JSON.parse(JSON.stringify(x)); }),
          hasPkg: Object.prototype.hasOwnProperty.call(s.pkg, z.id), pkg: s.pkg[z.id],
          swaps: s.stats.swaps || 0,
          rec: (G.m52sets && G.m52sets[z.id]) ? JSON.parse(JSON.stringify(G.m52sets[z.id])) : null,
          tiles: [] };
        for (var ty = z.y1 - 1; ty <= z.y2 + 1; ty++) for (var tx = z.x1 - 1; tx <= z.x2 + 1; tx++) {
          if (!inBounds(tx, ty)) continue;
          var tt0 = G.tiles[ty][tx]; bk.tiles.push({ x: tx, y: ty, floor: tt0.floor, wall: !!tt0.wall, door: !!tt0.door, pf: !!tt0.pf, pw: !!tt0.pw, pd: !!tt0.pd });
        }
      } catch (eBk) { bk = null; }
      /* 이전 가구·작업 제거 */
      try {
        var oldUids = {};
        for (var i = G.instances.length - 1; i >= 0; i--) {
          var it = G.instances[i];
          if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2) { oldUids[it.uid] = 1; G.instances.splice(i, 1); }
        }
        for (var ji = G.jobs.length - 1; ji >= 0; ji--) {
          var j = G.jobs[ji];
          if (j && (oldUids[j.targetUid] || j.zoneId === z.id)) {
            G.jobs.splice(ji, 1);
            for (var si = 0; si < G.staff.length; si++) if (G.staff[si].jobId === j.id) { G.staff[si].jobId = null; G.staff[si].state = 'idle'; G.staff[si].path = []; }
          }
        }
        /* 바닥 교체 */
        for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) { var t = G.tiles[y][x]; if (t && t.floor !== 'road') { t.floor = P.floor; t.pf = false; } }
        /* 새 가구 배치 — paidCost 는 실제 누적 지불 기준액(maxPaidTier 보존)을 카탈로그 가격 비율로 분배(원가 덮어쓰기 금지) */
        var txId = 'tx_m62swap_' + (++G.seq);
        G.paidTxIds.push(txId);
        var totalBasis = newBasis;
        var wsum2 = 0;
        for (var wi = 0; wi < layout.items.length; wi++) { var wd = ITEM_BY_ID[layout.items[wi].id]; wsum2 += (wd && wd.price) || 0; }
        var left2 = totalBasis, uids = [];
        for (var li = 0; li < layout.items.length; li++) {
          var li0 = layout.items[li]; var def = ITEM_BY_ID[li0.id];
          var share = (li === layout.items.length - 1) ? Math.max(0, left2) : Math.floor(totalBasis * ((def && def.price) || 0) / Math.max(1, wsum2));
          left2 -= share;
          var inst = { uid: 'i_' + (++G.seq), itemId: li0.id, x: li0.x, y: li0.y, rot: li0.rot, state: 'ready',
            paidPrice: def ? def.price : 0, paidTxId: txId, paidCost: share, source: 'paid', reserved: [], progress: 1, broken: false, m62pkg: newKey, m52set: 'pkg_' + newKey };
          G.instances.push(inst); uids.push(inst.uid);
        }
        if (diff > 0) { G.cash -= diff; G.daily.capex += diff; }
        if (extras.length && extraRefund > 0) { G.cash += extraRefund; G.daily.refunds = (G.daily.refunds || 0) + extraRefund; }
        /* 문 위치: 사전 검증에서 고른 위치로 이동(이미 문이면 유지) */
        try {
          var dcell = pre.door;
          var dt0 = dcell ? (G.tiles[dcell[1]] && G.tiles[dcell[1]][dcell[0]]) : null;
          if (dcell && dt0 && !dt0.door) {
            var boundNow = m62BoundaryCells(z);
            for (var bd = 0; bd < boundNow.length; bd++) { var bt = G.tiles[boundNow[bd][1]][boundNow[bd][0]]; if (bt && bt.door) { bt.door = false; bt.wall = true; } }
            dt0.wall = false; dt0.door = true;
          }
        } catch (eDoor) {}
        s.pkg[z.id] = newKey;
        s.stats.swaps = (s.stats.swaps || 0) + 1;
        if (!G.m52sets) G.m52sets = {};
        var fc2 = []; for (var fy = z.y1; fy <= z.y2; fy++) for (var fx = z.x1; fx <= z.x2; fx++) fc2.push([fx, fy]);
        G.m52sets[z.id] = { key: 'pkg_' + newKey, name: P.name, emoji: P.emoji, total: totalBasis, natural: totalBasis, itemUids: uids,
          rect: { x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 }, floorCells: fc2, ringCells: [], doorCell: pre.door ? [pre.door[0], pre.door[1]] : null, at: (G.day || 1) };
        reindexInstances();
        try { refreshZones(); } catch (eR) {}
        /* 사후 검증 실패 시 전부 되돌림 */
        if (z.status !== 'valid' && bk) {
          G.cash = bk.cash; if (G.daily) { G.daily.capex = bk.capex; G.daily.refunds = bk.refunds; }
          G.seq = bk.seq; if (G.paidTxIds) G.paidTxIds.length = bk.paidTxLen;
          G.instances = bk.insts; G.jobs = bk.jobs;
          if (bk.hasPkg) s.pkg[z.id] = bk.pkg; else delete s.pkg[z.id];
          s.stats.swaps = bk.swaps;
          if (G.m52sets) { if (bk.rec) G.m52sets[z.id] = bk.rec; else delete G.m52sets[z.id]; }
          for (var bi3 = 0; bi3 < bk.tiles.length; bi3++) { var st3 = bk.tiles[bi3]; var bt3 = G.tiles[st3.y][st3.x]; bt3.floor = st3.floor; bt3.wall = st3.wall; bt3.door = st3.door; bt3.pf = st3.pf; bt3.pw = st3.pw; bt3.pd = st3.pd; }
          reindexInstances(); try { refreshZones(); } catch (eR3) {}
          try { if (window.__HA_M61__ && __HA_M61__.refreshAll) __HA_M61__.refreshAll(); } catch (eR4) {}
          m62Toast('❌ 교체 후 방이 유효하지 않아 되돌렸어요 (차감 0원)');
          return null;
        }
        try { if (window.__HA_M61__ && __HA_M61__.refreshAll) __HA_M61__.refreshAll(); } catch (eR2) {}
        try { updateInspector(); } catch (eI) {}
        try { updateHud(); } catch (eH) {}
        saveState(true);
        m62Toast('🔄 ' + P.emoji + ' ' + P.name + ' 테마로 교체 완료!' + (diff > 0 ? (' (추가 결제 ' + m62Num(diff) + '원)') : (P.price < curPaid ? ' (추가 결제 0원 · 환급 없음)' : ' (추가 결제 0원)')) + (extras.length ? (' · 추가 가구 ' + extras.length + '개 환급 +' + m62Num(extraRefund) + '원') : ''));
        try { m62Float((z.x1 + z.x2) / 2, z.y1, '🔄 ' + P.name + ' 완성!', '#3d7fd0'); } catch (eF) {}
        m62Sound('place');
        try { m62CloseInstallPanel(); } catch (eCP) {}
        try { m62ScheduleTidyAfterPackage(); } catch (eTdS) {}
        m62SyncUi();
        return { zone: z, key: newKey, diff: diff, refund: 0, paidBasisBefore: curPaid, price: P.price, paidTotal: totalBasis, extras: extras.length, extraRefund: extraRefund, door: pre.door, paidCostSum: totalBasis };
      } catch (e2) { return null; }
    }
    /* 패키지 모달 */
    var m62PkgModalCtx = null;
    function m62OpenPackageModal(mode, zoneId) {
      if (typeof openModal !== 'function') return false;
      var s = m62Ensure(); if (!s) return false;
      try { m62EnsureLandingHere(); } catch (eL) {}
      m62Stat.packagesOpened++;
      try { if (typeof m43Preset !== 'undefined' && m43Preset) m43CancelPreset(true); } catch (eP) {}
      m62PkgModalCtx = { mode: mode || 'new', zoneId: zoneId || null };
      var isSwap = m62PkgModalCtx.mode === 'swap';
      var curKey = isSwap && s.pkg[zoneId] ? s.pkg[zoneId] : null;
      var swapZone = (isSwap && zoneId) ? zoneById(zoneId) : null;
      var paidBase = isSwap ? m62ZonePaidBasis(swapZone, curKey) : 0;
      var html = '<div class="m62-pm">';
      html += '<p class="m62-pm-lead">' + (isSwap ? '🔄 테마 하나만 누르면 바닥·벽·가구가 한 번에 새 단장! (1탭)' : '🌿 테마 하나만 고르면 바닥·벽·가구가 한 번에 완성! (2탭)') + '</p>';
      html += '<div class="m62-pm-list">';
      for (var i = 0; i < M62_PKG_ORDER.length; i++) {
        var k = M62_PKG_ORDER[i]; var P = M62_PACKAGES[k];
        var cur = curKey === k;
        var diff = 0;
        if (isSwap) diff = Math.max(0, P.price - paidBase);
        var lineHtml;
        if (cur) lineHtml = '현재 적용 중';
        else if (isSwap) {
          lineHtml = '<b>' + m62Num(P.price) + '원</b> · ' + (diff > 0 ? ('추가 결제 <b>' + m62Num(diff) + '원</b>') : (P.price < paidBase ? '추가 결제 0원 · 환급 없음' : '추가 결제 0원'));
        } else lineHtml = '<b>' + m62Num(P.price) + '원</b>';
        html += '<button type="button" class="m62-pm-card' + (cur ? ' cur' : '') + '" data-m62pkg="' + k + '"' + (cur ? ' disabled aria-disabled="true" data-m62cur="1"' : '') + '>' +
          '<span class="m62-pm-emoji">' + P.emoji + '</span>' +
          '<span class="m62-pm-main">' +
            /* M6.5 [동명님 #13993 · 뮤즈 #542] 테마 카드 결론형 — "따뜻한 우드 · 1,200원" 핵심 한 줄 + 보너스 태그, 상세는 접힘 */
            '<span class="m62-pm-name">' + esc(P.name) + ' · ' + lineHtml + ' <span class="m62-pm-badge">' + esc(P.badge) + '</span></span>' +
            '<span class="m62-pm-tag">' + esc(P.tag) + '</span>' +
            '<details class="m62-pm-det"><summary>보유 잔액 · 구성 · 예상 수익</summary>' +
              '<span class="m62-pm-bal" data-m62bal="' + k + '">' + (function () {
                if (cur) return '보유 ' + m62Num(G.cash) + '원';
                var after = Math.round((G.cash - (isSwap ? diff : P.price)) * 100) / 100;
                return '보유 ' + m62Num(G.cash) + '원 → 완성 후 ' + m62Num(after) + '원' + (after < 0 ? ' · 부족 ' + m62Num(-after) + '원' : '');
              })() + '</span>' +
              '<span class="m62-pm-comp">구성: ' + esc(P.comp) + '</span>' +
              '<span class="m62-pm-inc">예상 1박 수익: <b>' + esc(P.incomeTxt) + '</b></span>' +
            '</details>' +
          '</span>' +
          '<span class="m62-pm-go">' + (cur ? '✓ 적용 중' : '고르기 ›') + '</span>' +
        '</button>';
      }
      html += '</div>';
      if (isSwap) {
        html += '<p class="m62-pm-policy">💡 이미 낸 금액 ' + m62Num(paidBase) + '원은 그대로 인정돼요 — ' + esc(M62_SWAP_POLICY) + '.</p>';
      } else {
        html += '<p class="m62-pm-policy">💡 테마 가격에 바닥·벽·문·필수 가구가 모두 포함돼요.</p>';
      }
      html += '<div class="m62-pm-foot"><button type="button" class="m62-pm-direct" data-m62direct="1">🛠️ 직접 꾸미기 — 바닥·가구 하나씩 놓기</button></div>';
      html += '</div>';
      var title = isSwap ? '🔄 테마 교체' : '🛏️ 방 만들기 — 테마 3종';
      openModal(title, html, function (body) {
        try {
          var cards = body.querySelectorAll('[data-m62pkg]');
          for (var ci = 0; ci < cards.length; ci++) {
            cards[ci].addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              if (this.disabled || this.getAttribute('data-m62cur')) return;
              var key = this.getAttribute('data-m62pkg');
              var ctx = m62PkgModalCtx || { mode: 'new' };
              var ok = false;
              if (ctx.mode === 'swap' && ctx.zoneId) ok = !!m62SwapPackage(ctx.zoneId, key);
              else if (m62PkgModalCtx && m62PkgModalCtx._m63Handled) ok = true;
              /* M6.4 — 간편 모드에서는 추천 슬롯 밖 자유 배치(m62BuildPackage)로 새지 않는다 (잔디 틈·복도 반대 문 방지) */
              else if (window.__HA_M63__ && __HA_M63__.isSimple && __HA_M63__.isSimple() && window.__HA_M63_CHOOSE_PKG__) { ok = !!window.__HA_M63_CHOOSE_PKG__(key); if (ok) { try { closeModal(); } catch (e63) {} } }
              else if (window.__HA_M63_CHOOSE_PKG__ && window.__HA_M63_CHOOSE_PKG__(key)) { ok = true; try { closeModal(); } catch (e63) {} }
              else ok = !!m62BuildPackage(key);
              if (ok && !(ok && ok.needConfirm)) { try { closeModal(); } catch (e1) {} }
            });
          }
          var db = body.querySelector('[data-m62direct]');
          if (db) db.addEventListener('click', function (ev) {
            try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
            var ctx = m62PkgModalCtx || { mode: 'new' };
            try { closeModal(); } catch (e1) {}
            if (ctx.mode === 'swap') { m62Toast('🛠️ 직접 꾸미기에서 가구를 하나씩 바꿔 보세요'); return; }
            try { m40SetEasy(false, true); } catch (e2) {}
            try { setMode('zone'); tool = 'zone:room'; renderStrip(); updateHud(); } catch (e3) {}
            m62Toast('🛠️ 직접 꾸미기 — 바닥·벽·가구를 하나씩 놓아요');
          });
        } catch (eB) {}
      });
      m62Sound('tap');
      return true;
    }

    /* 빈 방 자리(+방 붙이기 / 구역 객실 카드) 클릭 가로채기 → 패키지 3종 카드 */
    try {
      window.addEventListener('click', function (e) {
        try {
          var t = e && e.target;
          if (!t || !t.closest) return;
          if (t.closest('#m62PkgModal') || t.closest('.modal-bg')) return;
          var roomBtn = t.closest('#m40Easy [data-m40="room"]');
          if (roomBtn) {
            e.preventDefault(); e.stopPropagation(); if (e.stopImmediatePropagation) e.stopImmediatePropagation();
            /* M6.3.1 [P1-1] — 간단 모드 신규 1F(복도 없음)에서는 중앙 복도 우선 모달을 먼저 연다 */
            try { if (window.__HA_M63__ && __HA_M63__.onRoomButton && __HA_M63__.onRoomButton()) return; } catch (eRf) {}
            m62OpenPackageModal('new', null); return;
          }
          var zr = t.closest('.tool-card[data-tool="zone:room"]');
          if (zr) {
            e.preventDefault(); e.stopPropagation(); if (e.stopImmediatePropagation) e.stopImmediatePropagation();
            m62OpenPackageModal('new', null); return;
          }
          /* M6.2.3 [GPT #509 P2③] — 객실 업그레이드 도크 오터치 방지: 1탭 즉시 차감 대신 대상·차액 확인 모달 */
          var upBtn = t.closest('#m40Easy [data-m40="up"]');
          if (upBtn) {
            e.preventDefault(); e.stopPropagation(); if (e.stopImmediatePropagation) e.stopImmediatePropagation();
            m62OpenUpgradeConfirm(); return;
          }
        } catch (e0) {}
      }, true);
    } catch (eCap62) {}

    /* 검사창: 패키지 교체 1탭 버튼을 헤더(.ip-head)에 컴팩트 삽입 — 패널 높이 변화 0(레이아웃 겹침 0) */
    try {
      var __m62PrevUpdateInspector = updateInspector;
      updateInspector = function () {
        __m62PrevUpdateInspector.apply(this, arguments);
        try {
          var head = document.querySelector('#inspectPanel .ip-head');
          if (!head) return;
          var old = head.querySelector('#m62SwapBtn');
          if (old) old.parentNode.removeChild(old);
          if (!selected || selected.kind !== 'zone') return;
          var z = zoneById(selected.id);
          if (!z || z.type !== 'room') return;
          var s = m62Ensure();
          var pkKey = s && s.pkg ? s.pkg[z.id] : null;
          var pk = pkKey && M62_PACKAGES[pkKey] ? M62_PACKAGES[pkKey] : null;
          var btn = document.createElement('button');
          btn.type = 'button'; btn.id = 'm62SwapBtn'; btn.className = 'm62-hd-swap';
          btn.textContent = '🔄 테마 교체';
          btn.title = '테마 교체 — 현재 ' + (pk ? pk.emoji + ' ' + pk.name : '직접 꾸민 방') + ' · 눌러서 1탭 교체';
          btn.setAttribute('aria-label', '테마 교체 — 현재 테마 ' + (pk ? pk.name : '직접 꾸민 방'));
          btn.addEventListener('click', function (ev) {
            try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
            m62OpenPackageModal('swap', z.id);
          });
          var closeBtn = head.querySelector('#inspectClose');
          if (closeBtn) head.insertBefore(btn, closeBtn); else head.appendChild(btn);
        } catch (e0) {}
      };
    } catch (eUI62) {}

    /* ---------------- 4) D. 카운터만 시작 (신규 게임 전용) ---------------- */
    function m62IsCounterHold() {
      try { var s = m62Ensure(); return !!(s && s.counterStart && !s.firstRoomDone); } catch (e) { return false; }
    }

    function m62BuildCounterStart() {
      if (typeof G === 'undefined' || !G) return false;
      /* M6.3.1 [동명님 #13468] — 첫 시작 부지 확장: 26×16 → 36×22 (가로 +10 · 세로 +6).
         기존 청사진 좌표(중앙 복도 4..19,7..8 · 방 1~4 y2..5 · 로비 6..9,10..12)와 2~5F 좌표는 그대로 두고
         오른쪽(x 23..35)과 아래쪽(y 14..20) 여유 땅을 넓혔다. 방 개수 제한은 없다. */
      var cols = 36, rows = 22;
      G.cols = cols; G.rows = rows; G.entry = { x: 7, y: rows - 1 }; G.expandCount = 0;
      G.seq = 0; G.zones.length = 0; G.instances.length = 0; G.jobs.length = 0; G.guests.length = 0; G.staff.length = 0; G.reviews.length = 0;
      G.hireCounts = { reception: 0, cleaner: 0, builder: 0, repair: 0, server: 0, chef: 0 };
      G.stats = initialStats();
      G.daily = emptyDaily(1); G.lastReport = null; G.history = [];
      G.paidTxIds = [];
      G.gameTime = 0; G.day = 1;
      /* 타일(배열 객체 유지 — m61 floors[0] 참조 공유) */
      G.tiles.length = 0;
      for (var y = 0; y < rows; y++) {
        var row = [];
        for (var x = 0; x < cols; x++) row.push({ floor: y === rows - 1 ? 'road' : 'grass', wall: false, door: false });
        G.tiles.push(row);
      }
      var putFloor = function (x1, y1, x2, y2, f) { for (var yy = y1; yy <= y2; yy++) for (var xx = x1; xx <= x2; xx++) if (inBounds(xx, yy)) G.tiles[yy][xx].floor = f; };
      var putWall = function (x, y) { if (inBounds(x, y)) { var t = G.tiles[y][x]; t.wall = true; t.door = false; } };
      var putDoor = function (x, y) { if (inBounds(x, y)) { var t = G.tiles[y][x]; t.wall = false; t.door = true; } };
      /* 아담한 로비(대리석 4×3) + 카운터(프런트)만 — 위쪽 3공간·왼쪽 완성 공간 없음 */
      putFloor(6, 10, 9, 12, 'marble');
      for (var wx = 5; wx <= 10; wx++) { putWall(wx, 9); putWall(wx, 13); }
      for (var wy = 10; wy <= 12; wy++) { putWall(5, wy); putWall(10, wy); }
      putDoor(7, 13);
      /* M6.3.1 — 확장 부지 정문 길: 로비 문(7,13) ↔ 도로(맨 아래 줄)까지 대리석 산책로 3칸 폭 */
      putFloor(6, 14, 8, rows - 2, 'marble');
      var z = { id: 'z_' + (++G.seq), type: 'lobby', name: '로비 1', x1: 6, y1: 10, x2: 9, y2: 12, clean: 100, status: 'invalid', reasonCodes: [], grade: 1, comfort: 0, area: 0, amenityTags: [], cells: [] };
      for (var zy = 10; zy <= 12; zy++) for (var zx = 6; zx <= 9; zx++) z.cells.push([zx, zy]);
      z.area = z.cells.length;
      G.zones.push(z);
      /* 카운터(프런트데스크) 하나만 */
      var def = ITEM_BY_ID['LOB01'];
      var uid = 'i_' + (++G.seq);
      var txId = 'tx_starter_c_' + G.seq;
      G.paidTxIds.push(txId);
      G.instances.push({ uid: uid, itemId: 'LOB01', x: 8, y: 11, rot: 0, state: 'ready', paidPrice: def.price, paidTxId: txId, paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false });
      /* 기본 직원: 접수 1 + 청소 1 */
      var roles = ['reception', 'cleaner'];
      for (var ri = 0; ri < roles.length; ri++) {
        var role = roles[ri];
        var st = createStaff(role, { skill: 3, silent: true });
        if (st) {
          if (role === 'reception') { st.x = 8; st.y = 10; } else { st.x = 7; st.y = 12; }
          G.hireCounts[role] = 1;
        }
      }
      /* 시작 상태: 카운터만 시작 · 첫 방 완성 전 */
      G.startMode = 'goshiwon'; G.tutDone = false;
      G.m52econ = true; G.m52sets = {};
      G.m46 = { skipped: false, folded: false, upgraded: false, serverGift: false, done: false, celebrated: false };
      G.m62 = m62DefaultState();
      G.m62.counterStart = true; G.m62.firstRoomDone = false; G.m62.firstRoomDoneAt = 0; G.m62.restUntil = 0; G.m62.restRemainingMs = 0;
      G.spawnT = 60; G.blockedDirty = true; G.nextBlockedRetry = 0;
      G.cash = 3000; try { START_CASH = 3000; } catch (eSC) {}
      reindexZones(); reindexInstances();
      try { refreshZones(); } catch (eRZ) {}
      try { if (window.__HA_M61__ && __HA_M61__.refreshAll) __HA_M61__.refreshAll(); } catch (eR61) {}
      try { if (window.__HA_M61__ && __HA_M61__.railSync) __HA_M61__.railSync(); } catch (eR61b) {}
      try { if (typeof centerCamera === 'function') centerCamera(); } catch (eCam) {}
      try { updateHud(); } catch (eH) {}
      return true;
    }
    try {
      var __m62PrevNewGosh = newGoshiwonGame;
      newGoshiwonGame = function () {
        var r = __m62PrevNewGosh.apply(this, arguments);
        try { m62BuildCounterStart(); } catch (e) {}
        return (typeof G !== 'undefined' && G) ? G : r;
      };
    } catch (eNG62) {}

    function m62CompleteFirstRoom(z) {
      var s = m62Ensure(); if (!s) return;
      if (s.firstRoomDone) return;
      s.firstRoomDone = true;
      s.firstRoomDoneAt = G.gameTime || 0;
      s.restUntil = (G.gameTime || 0) + M62_REST_DEFAULT;
      s.restRemainingMs = M62_REST_DEFAULT * 1000;   /* GPT ① — 실제 활성 wall-clock 90초(배속 무관) */
      s.firstRoomZoneId = z ? z.id : null;
      try { G.tutDone = true; } catch (e0) {}
      try { if (G.m46) { G.m46.skipped = true; G.m46.done = true; G.m46.celebrated = true; } } catch (e1) {}
      try { G.spawnT = Math.min(G.spawnT === undefined ? 1.6 : G.spawnT, 1.6); if (G.spawnT > 1.6) G.spawnT = 1.6; } catch (e2) {}
      m62Toast('🛏️ 첫 방 완성! 잠깐 숨을 고르고 있어요 — 곧 첫 계절 미션이 도착해요');
      m62Sound('fanfare');
      try { if (G && G.m62) m62SaveSoon(); } catch (e3) {}
      m62SyncUi();
    }

    /* 첫 방 완성 전: 손님 도착 차단 */
    try {
      var __m62PrevSpawnGuest = spawnGuest;
      spawnGuest = function () {
        try { if (m62IsCounterHold()) { if (G && G.spawnT > 0) G.spawnT = Math.max(G.spawnT, 5); return null; } } catch (e0) {}
        var g = __m62PrevSpawnGuest.apply(this, arguments);
        try { if (g) m62MaybeRegular(g); } catch (e1) {}
        return g;
      };
    } catch (eSG62) {}

    /* 첫 방 완성 전: 일일 정산 영업 손실(인건비·유지비·전력) 차감 0 */
    try {
      var __m62PrevRollDay = rollDay;
      rollDay = function () {
        var rep = __m62PrevRollDay.apply(this, arguments);
        try {
          if (m62IsCounterHold() && rep) {
            var back = (rep.wages || 0) + (rep.maint || 0) + (rep.power || 0);
            if (back > 0) {
              G.cash += back;
              rep.expTotal = 0; rep.wages = 0; rep.maint = 0; rep.power = 0;
              rep.net = Math.round(((rep.revTotal || 0) - 0) * 10) / 10;
              rep.cash = Math.round(G.cash);
              rep.m62Free = true;
              if (G.lastReport !== rep) G.lastReport = rep;
              if (G.history && G.history.length && G.history[G.history.length - 1] !== rep) G.history[G.history.length - 1] = rep;
              m62SaveSoon();
            }
          }
        } catch (e0) {}
        return rep;
      };
    } catch (eRD62) {}

    /* 첫 계절 미션 (카운터만 시작 호텔 전용 · 첫 방 완성 후 active 60~120초 휴식 뒤 등장) */
    function m62SeasonInfo() {
      try { if (window.__HA_M59__ && __HA_M59__.current) { var c = __HA_M59__.current(); if (c) return c; } } catch (e) {}
      return { key: 'spring', name: '봄', emoji: '🌸' };
    }
    function m62MissionTitle(sn) {
      sn = sn || m62SeasonInfo();
      return (sn.emoji || '🌸') + ' ' + (sn.name || '봄') + ' 미션 · 손님 ' + M62_MISSION_TARGET + '명 맞이하기';
    }
    function m62MissionProgress() {
      var s = m62Ensure(); if (!s) return 0;
      return Math.max(0, ((G.stats && G.stats.checkins) || 0) - (s.missionBaseCheckins || 0));
    }
    function m62MissionTick() {
      var s = m62Ensure(); if (!s) return;
      if (!s.counterStart || !s.firstRoomDone) return;
      if (!s.missionShown) {
        /* GPT ① — 배속(1x/2x/3x)과 무관한 실제 경과 시간(restRemainingMs)이 0이 되면 첫 미션 등장 */
        if ((s.restRemainingMs || 0) <= 0) {
          s.missionShown = true; s.missionShownAt = G.gameTime || 0; s.missionDone = false;
          s.missionBaseCheckins = (G.stats && G.stats.checkins) || 0;
          var sn = m62SeasonInfo(); s.missionSeason = sn ? sn.key : null;
          m62Toast('🎯 첫 계절 미션이 도착했어요! ' + m62MissionTitle(sn));
          m62Sound('fanfare');
          m62SaveSoon(); m62SyncUi();
        }
        return;
      }
      if (!s.missionDone && m62MissionProgress() >= M62_MISSION_TARGET) m62CompleteMission();
    }
    function m62CompleteMission() {
      var s = m62Ensure(); if (!s || s.missionDone) return;
      s.missionDone = true; s.stats.missionsDone = (s.stats.missionsDone || 0) + 1;
      if (!s.missionRewardPaid) {
        s.missionRewardPaid = true;
        try { G.cash += M62_MISSION_REWARD; G.daily.rev.other = (G.daily.rev.other || 0) + M62_MISSION_REWARD; } catch (e) {}
      }
      var sn = m62SeasonInfo();
      m62Toast('🎉 ' + ((sn.emoji || '🌸')) + ' ' + ((sn.name || '봄')) + ' 미션 완료! 보너스 +' + M62_MISSION_REWARD + '원');
      m62Sound('fanfare');
      /* M6.2.3 P2③ — 미션 완료 즉시 다음 목표로 교체: 기존 '다음 목표' 알약을 닫고(목표 칩 단일 표시)
       * m62 목표 칩을 안전한 다음 진행 목표로 지금 바로 갱신한다. */
      try { var gp = document.getElementById('guidePill'); if (gp && gp.classList) gp.classList.remove('show'); } catch (eGp) {}
      try {
        var gc = document.getElementById('m62GoalChip');
        if (gc) { gc.textContent = '🎯 ' + m62NextGoal(); gc.style.display = 'block'; }
      } catch (eGc) {}
      m62SaveSoon(); m62SyncUi();
    }

    /* m46/몽실 튜토리얼: 카운터만 시작 호텔은 '첫 방 패키지' 1단계만 안내 */
    try {
      var __m62PrevM46StepInfo = m46StepInfo;
      m46StepInfo = function () {
        try {
          var s = m62Ensure();
          if (s && s.counterStart && !s.firstRoomDone) {
            if (G && !G.tutDone) return { n: 1, key: 'm62room' };
            return null;
          }
        } catch (e0) {}
        return __m62PrevM46StepInfo.apply(this, arguments);
      };
      var __m62PrevM46SolveTarget = m46SolveTarget;
      m46SolveTarget = function (info) {
        try {
          if (info && info.key === 'm62room') {
            /* M6.2.3 [동명님 Android P1②] — 첫 방 튜토리얼은 쉬운 모드 ＋ 방 붙이기 버튼을 정확히 가리킨다.
             * 이전에 '직접 꾸미기' 모드를 저장해 둔 기기에서 '구역' 탭을 가리키던 불일치 제거. */
            var easyOn = (typeof m40EasyOn !== 'undefined') ? m40EasyOn : false;
            if (!easyOn) { try { if (m62EnsureFirstRoomEasy()) easyOn = true; } catch (eEF) {} }
            if (m46FindVisible('#m40Easy [data-m40="room"]')) return { sel: '#m40Easy [data-m40="room"]', label: '' };
            if (m46FindVisible('#m46ActBtn')) return { sel: '#m46ActBtn', label: '🛏️ 첫 방', act: 'room1' };
            return { sel: null, label: '' };
          }
        } catch (e0) {}
        return __m62PrevM46SolveTarget.apply(this, arguments);
      };
      var __m62PrevM46StepText = m46StepText;
      m46StepText = function (info) {
        try {
          if (info && info.key === 'm62room') {
            /* M6.3.1 — 문구 통일: ＋ 방 붙이기 → [+ 방] (첫 탭은 중앙 복도, 이어서 테마 선택) */
            return '1/1 · [+ 방] → 중앙 복도 → 마음에 드는 테마를 고르면 첫 방이 뚝딱 완성돼요! 🛏️';
          }
        } catch (e0) {}
        return __m62PrevM46StepText.apply(this, arguments);
      };
    } catch (eM4662) {}
    try {
      if (window.__HA_M49__ && typeof window.__HA_M49__.decorateModel === 'function') {
        var __m62PrevDecorate = window.__HA_M49__.decorateModel;
        window.__HA_M49__.decorateModel = function (model) {
          var m = __m62PrevDecorate.apply(this, arguments);
          try {
            if (m && m.mode === 'tutorial' && m.key === 'm62room') {
              m.text = '첫 단골손님이 오늘 밤 방을 꼭 예약하고 싶대요!\n[+ 방]으로 중앙 복도 → 테마를 고르면 첫 방이 완성돼요.';
              m.tip = '👉 [+ 방] → 중앙 복도 → 테마 하나만 고르면 첫 방 완성!';
              m.mood = 'welcome';
            }
          } catch (e0) {}
          return m;
        };
      }
    } catch (eM4962) {}
    /* m32 빛나는 자리 튜토리얼은 카운터만 시작 호텔에서 사용하지 않음 */
    try {
      var __m62PrevG32Step = g32TutorialStep;
      g32TutorialStep = function () {
        try { var s = m62Ensure(); if (s && s.counterStart) return null; } catch (e0) {}
        return __m62PrevG32Step.apply(this, arguments);
      };
      var __m62PrevUpdGoshi = updateGoshiwonTutorial;
      updateGoshiwonTutorial = function () {
        try {
          var s = m62Ensure();
          if (s && s.counterStart) {
            var pill = document.getElementById('guidePill');
            if (pill) pill.classList.remove('show');
            return;
          }
        } catch (e0) {}
        return __m62PrevUpdGoshi.apply(this, arguments);
      };
    } catch (eG3262) {}

    /* ---------------- 5) C. 몽글타임(피버) ---------------- */
    function m62FeverActive() {
      try { var s = m62Ensure(); return !!(s && G && (G.gameTime || 0) < (s.feverUntil || 0) && (s.feverUntil || 0) > 0); } catch (e) { return false; }
    }
    function m62FeverRemain() {
      try { var s = m62Ensure(); if (!s || !G) return 0; var r = (s.feverUntil || 0) - (G.gameTime || 0); return r > 0 ? Math.round(r * 10) / 10 : 0; } catch (e) { return 0; }
    }
    function m62NoteSatisfied(kind) {
      var s = m62Ensure(); if (!s || !G) return;
      if (m62FeverActive()) return; /* 피버 중 연속 카운트는 잠금(중복 발동 0) */
      var now = m62Now();
      /* P1-4 — 진짜 연속: 마지막 만족 이벤트에서 M62_STREAK_WINDOW 초(게임시간)가 지났으면 연속 초기화 */
      if ((s.streak || 0) > 0 && s.lastSatAt && (now - s.lastSatAt) > M62_STREAK_WINDOW) s.streak = 0;
      s.stats.satisfied = (s.stats.satisfied || 0) + 1;
      s.streak = Math.min(99, (s.streak || 0) + 1);
      s.lastSatAt = now;
      if (s.streak > (s.maxStreak || 0)) s.maxStreak = s.streak;
      if (s.streak >= M62_FEVER_STREAK) m62StartFever(kind);
      m62SyncUi();
    }
    /* P1-4 — 불만족 체크아웃(<4★) 등 부정 이벤트 시 연속 즉시 리셋 */
    function m62BreakStreak(reason) {
      var s = m62Ensure(); if (!s) return;
      var had = s.streak || 0;
      if (!had) return;
      s.streak = 0; s.lastSatAt = 0;
      m62Stat.streakBreaks = (m62Stat.streakBreaks || 0) + 1;
      if (had >= 2) m62Toast('💔 불만족 리뷰 — 몽글타임 연속이 끊겼어요');
      m62SyncUi();
    }
    function m62StartFever(kind) {
      var s = m62Ensure(); if (!s || !G) return;
      s.streak = 0; s.lastSatAt = 0;
      s.feverUntil = (G.gameTime || 0) + M62_FEVER_SEC;
      s.feverWasOn = true;
      s.feverCount = (s.feverCount || 0) + 1;
      m62Stat.feverStarts++;
      m62Polaroid('firstMongleTime');
      m62Toast('✨ 몽글타임! ' + M62_FEVER_SEC + '초 동안 모든 팁 ×' + M62_FEVER_MULT.toFixed(1) + ' ✨');
      m62Sound('fanfare');
      try {
        for (var i = 0; i < G.staff.length; i++) {
          var st = G.staff[i];
          if (st && (st.role === 'server' || st.nick === '콩이')) { st.bubble = '✨ 몽글몽글 신나요! ♪'; st.bubbleT = 3.2; }
        }
      } catch (e0) {}
      try { m62ShowFeverFx(); } catch (e1) {}
      try { m62SaveSoon(); } catch (e2) {}
      m62SyncUi();
    }
    function m62EndFeverIfNeeded() {
      var s = m62Ensure(); if (!s || !G) return;
      if (s.feverWasOn && (G.gameTime || 0) >= (s.feverUntil || 0)) {
        s.feverWasOn = false; s.feverEnds = (s.feverEnds || 0) + 1;
        m62Toast('✨ 몽글타임 종료 — 평소 팁으로 돌아왔어요');
        m62SaveSoon();
        try { m62SyncUi(); } catch (eS) {}
      }
    }

    /* P1-1 — 허니 우드 패키지 방에서 나오는 팁 ×1.15 (단골 +25% · 몽글타임 ×2.0 과 곱으로 일관 적용) */
    function m62ZoneHoneyMult(zoneId) {
      try {
        var s = m62Ensure();
        if (!s || !zoneId) return 1;
        return (s.pkg && s.pkg[zoneId] === 'honey') ? M62_HONEY_TIP_MULT : 1;
      } catch (e) { return 1; }
    }
    function m62GuestHoneyMult(g) {
      try {
        if (!g) return 1;
        var zid = g.stayZoneId || g.zoneId || null;
        return zid ? m62ZoneHoneyMult(zid) : 1;
      } catch (e) { return 1; }
    }
    function m62JobHoneyMult(worker, j) {
      try {
        if (!j) return 1;
        if (j.kind === 'serve' && j.guestId) {
          for (var i = 0; i < G.guests.length; i++) if (G.guests[i] && G.guests[i].id === j.guestId) return m62GuestHoneyMult(G.guests[i]);
          return 1;
        }
        if (j.zoneId) return m62ZoneHoneyMult(j.zoneId);
        return 1;
      } catch (e) { return 1; }
    }
    /* 팁 배수 추가분(허니 ×1.15 · 몽글타임 ×2.0)을 한 곳에서 계산해 지급 — 체크인/서빙/청소/수리/바 팁 공용 */
    function m62ApplyTipBonus(worker, delta, honeyMult) {
      delta = Math.round((delta || 0) * 100) / 100;
      if (!(delta > 0)) return 0;
      var s = m62Ensure(); if (!s) return 0;
      honeyMult = honeyMult || 1;
      var feverMult = m62FeverActive() ? M62_FEVER_MULT : 1;
      if (honeyMult <= 1 && feverMult <= 1) return 0;
      var afterHoney = Math.round(delta * honeyMult * 100) / 100;
      var honeyExtra = Math.round((afterHoney - delta) * 100) / 100;
      var finalAmt = Math.round(afterHoney * feverMult * 100) / 100;
      var totalExtra = Math.round((finalAmt - delta) * 100) / 100;
      if (totalExtra <= 0) return 0;
      if (worker) worker.tips = Math.round(((worker.tips || 0) + totalExtra) * 100) / 100;
      G.cash = Math.round((G.cash + totalExtra) * 100) / 100;
      if (G.daily && G.daily.rev) G.daily.rev.other = Math.round(((G.daily.rev.other || 0) + totalExtra) * 100) / 100;
      if (honeyExtra > 0) s.stats.honeyTips = Math.round(((s.stats.honeyTips || 0) + honeyExtra) * 100) / 100;
      var feverExtra = Math.round((totalExtra - honeyExtra) * 100) / 100;
      if (feverExtra > 0) s.stats.feverTips = Math.round(((s.stats.feverTips || 0) + feverExtra) * 100) / 100;
      try {
        var fl;
        if (feverMult > 1 && honeyMult > 1) fl = '✨🍯 몽글타임 ×2 · 팁 +' + totalExtra + '원';
        else if (feverMult > 1) fl = '✨ 몽글타임 ×2 · 팁 +' + totalExtra + '원';
        else fl = '🍯 허니 우드 ×1.15 · 팁 +' + totalExtra + '원';
        if (worker) addFloat((worker.x + 0.5) * TILE, worker.y * TILE - 12, fl, '#e8a13a');
      } catch (e0) {}
      return totalExtra;
    }

    /* 만족 체크아웃: 4★+ → 몽글타임 카운트 + 단골 등록 + 칭찬 리뷰 카드 / <4★ → 연속 리셋 */
    function m62OnSatisfiedCheckout(review, g) {
      try {
        m62NoteSatisfied('checkout');
        m62ShowReviewCard(review);
        if (g && (review.stars || 0) >= 4) m62AddRegular(g);
      } catch (e) {}
    }
    /* 식당·바 매출: 매출 시점이 아니라 손님의 유료 이용(svcOk) 증가 + 만족(체감 만족도 ≥ M62_MEAL_MIN_SAT)을
       틱에서 확인해 1회만 카운트 (불만족 이용은 streak 0) */
    try {
      var __m62PrevAddRevenue = addRevenue;
      addRevenue = function (src, amt) {
        var ret = __m62PrevAddRevenue.apply(this, arguments);
        try { if ((src === 'restaurant' || src === 'bar') && amt > 0) m62Stat.mealPayments = (m62Stat.mealPayments || 0) + 1; } catch (e0) {}
        return ret;
      };
    } catch (eAR62) {}
    /* M6.2.2 (뮤즈 #505 P2) — svcOk 완료 시점의 만족도를 즉시 기록하는 단일 경로.
       요리(식당)는 m51ServeNow → 가는 곳에서 직접 콜백, 바는 아래 serveDone 래퍼가 호출.
       틱 스캔은 안전망으로 남기고, 같은 svcOk 증가는 m62SvcSeen 로 중복 0. */
    function m62SvcDone(g, src, sat) {
      try {
        if (!g || !g.id) return false;
        var ok = g.svcOk || [];
        var seen = (m62SvcSeen[g.id] === undefined) ? 0 : m62SvcSeen[g.id];
        if (ok.length <= seen) return false;
        if (!m62Ensure()) return false;
        m62Stat.svcImmediate = (m62Stat.svcImmediate || 0) + (ok.length - seen);
        for (var k = seen; k < ok.length; k++) {
          var sk = ok[k];
          if (sk === 'bar') m62Polaroid('firstBar');
          if ((sk === 'restaurant' || sk === 'bar') && (sat === undefined ? (g.satisfaction || 0) : sat) >= M62_MEAL_MIN_SAT) m62NoteSatisfied('meal');
        }
        m62SvcSeen[g.id] = ok.length;
        return true;
      } catch (e) { return false; }
    }
    try { window.__m62SvcDone = m62SvcDone; } catch (eSvcEx) {}
    try {
      if (typeof serveDone === 'function') {
        var __m62PrevServeDone = serveDone;
        serveDone = function (j) {
          var g0 = null, len0 = 0;
          try {
            if (j && j.guestId != null) {
              for (var gi0 = 0; gi0 < G.guests.length; gi0++) if (G.guests[gi0] && G.guests[gi0].id === j.guestId) { g0 = G.guests[gi0]; break; }
              if (g0) len0 = (g0.svcOk || []).length;
            }
          } catch (e0) {}
          var ret = __m62PrevServeDone.apply(this, arguments);
          try {
            if (g0 && (g0.svcOk || []).length > len0) m62SvcDone(g0, g0.svcOk[g0.svcOk.length - 1], g0.satisfaction);
          } catch (e1) {}
          return ret;
        };
      }
    } catch (eSD62) {}
    function m62ScanGuestServices() {
      try {
        var live = {};
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i]; if (!g || !g.id) continue;
          live[g.id] = 1;
          var ok = g.svcOk || [];
          if (m62SvcSeen[g.id] === undefined) { m62SvcSeen[g.id] = ok.length; continue; }
          if (ok.length > m62SvcSeen[g.id]) {
            m62Stat.svcScanned = (m62Stat.svcScanned || 0) + (ok.length - m62SvcSeen[g.id]);
            m62SvcDone(g, ok[ok.length - 1], g.satisfaction);
          } else if (ok.length < m62SvcSeen[g.id]) m62SvcSeen[g.id] = ok.length;
        }
        for (var gid in m62SvcSeen) if (!live[gid]) delete m62SvcSeen[gid];
      } catch (e0) {}
    }

    /* 팁 ×2.0(몽글타임) + ×1.15(허니 우드) — 직원 성공 팁(서빙·청소·수리) */
    try {
      if (window.__HA_M34_H__ && window.__HA_M34_H__.staffWorkReward) {
        var __m62PrevWorkReward = window.__HA_M34_H__.staffWorkReward;
        window.__HA_M34_H__.staffWorkReward = function (worker, j) {
          var bTips = worker ? (worker.tips || 0) : 0;
          var ret = __m62PrevWorkReward.apply(this, arguments);
          try {
            if (worker && j) {
              var delta = Math.round(((worker.tips || 0) - bTips) * 100) / 100;
              if (delta > 0) m62ApplyTipBonus(worker, delta, m62JobHoneyMult(worker, j));
            }
          } catch (e0) {}
          return ret;
        };
      }
    } catch (eWR62) {}
    try {
      if (window.__HA_M34_H__ && window.__HA_M34_H__.checkinDone) {
        var __m62PrevCheckinDone = window.__HA_M34_H__.checkinDone;
        window.__HA_M34_H__.checkinDone = function (g) {
          var bMap = {};
          try { for (var i = 0; i < G.staff.length; i++) { var st = G.staff[i]; if (st) bMap[st.id] = st.tips || 0; } } catch (e0) {}
          var ret = __m62PrevCheckinDone.apply(this, arguments);
          try {
            var s0 = m62Ensure();
            var hm = m62GuestHoneyMult(g);
            var feverMult = m62FeverActive() ? M62_FEVER_MULT : 1;
            var totalDelta = 0, recStaff2 = null;
            for (var j = 0; j < G.staff.length; j++) {
              var s2 = G.staff[j]; if (!s2) continue;
              var delta = Math.round(((s2.tips || 0) - (bMap[s2.id] || 0)) * 100) / 100;
              if (delta > 0) {
                totalDelta = Math.round((totalDelta + delta) * 100) / 100;
                if (!recStaff2 || s2.role === 'reception') recStaff2 = s2;
              }
            }
            /* GPT ② — 실제 팁 거래(체크인 팁이 실제로 지급된 성공 체크인)만 기준: 미결제/대기 손님 보너스 0 */
            if (totalDelta > 0 && recStaff2 && s0) {
              var honeyTip = Math.round(totalDelta * hm * 100) / 100;
              var honeyExtra = Math.round((honeyTip - totalDelta) * 100) / 100;
              var regBonus = 0;
              var paidOk = !!(g && g.state === 'toRoom' && g.hadRoom && (g.stayZoneId || g.zoneId));
              if (paidOk && m62IsRegularGuest(g) && !s0.regularTipPaid[g.id]) {
                regBonus = Math.round(honeyTip * M62_REG_BONUS_PCT * 100) / 100;
                s0.regularTipPaid[g.id] = true;
                s0.stats.regularTips = Math.round(((s0.stats.regularTips || 0) + regBonus) * 100) / 100;
                s0.stats.regularVisits = (s0.stats.regularVisits || 0) + 1;
                m62LastRegularTip = { guestId: g.id, kindId: g.kindId, base: totalDelta, actualTip: honeyTip, bonus: regBonus, pct: M62_REG_BONUS_PCT,
                  honeyMult: hm, feverMult: feverMult, day: G.day || 1, at: G.gameTime || 0 };
                try { g.bubble = '👑 단골이라니! 또 와줘서 고마워요 ♥'; g.bubbleT = 3; } catch (e2) {}
                m62Polaroid('firstRegular');
                /* M6.6.1 [뮤즈 #547 P2] 미세 단골 팁(+1원)은 숫자 대신 반가운 인사로 */
                if (honeyTip >= 5) m62Toast('👑 단골 팁 +' + honeyTip + '원!');
                else m62Toast('👑 단골 손님! 또 찾아와 줘서 고마워요 ♥');
                m62Sound('fanfare');
              }
              var preFever = Math.round((honeyTip + regBonus) * 100) / 100;
              var finalAmt = Math.round(preFever * feverMult * 100) / 100;
              var totalExtra = Math.round((finalAmt - totalDelta) * 100) / 100;
              if (totalExtra > 0) {
                recStaff2.tips = Math.round(((recStaff2.tips || 0) + totalExtra) * 100) / 100;
                G.cash = Math.round((G.cash + totalExtra) * 100) / 100;
                if (G.daily && G.daily.rev) G.daily.rev.other = Math.round(((G.daily.rev.other || 0) + totalExtra) * 100) / 100;
                if (honeyExtra > 0) s0.stats.honeyTips = Math.round(((s0.stats.honeyTips || 0) + honeyExtra) * 100) / 100;
                var feverExtra = Math.round((totalExtra - honeyExtra - regBonus) * 100) / 100;
                if (feverExtra > 0) s0.stats.feverTips = Math.round(((s0.stats.feverTips || 0) + feverExtra) * 100) / 100;
                try {
                  var fl2;
                  if (regBonus) { fl2 = '👑 단골 +' + regBonus + '원'; if (feverMult > 1) fl2 = '✨ ' + fl2 + ' ×2'; if (hm > 1) fl2 = '🍯 ' + fl2; }
                  else if (feverMult > 1) fl2 = '✨ 몽글타임 ×2 · 팁 +' + totalExtra + '원';
                  else fl2 = '🍯 허니 우드 ×1.15 · 팁 +' + totalExtra + '원';
                  addFloat((recStaff2.x + 0.5) * TILE, recStaff2.y * TILE - 12, fl2, '#e8a13a');
                } catch (eF) {}
              }
            }
          } catch (e1) {}
          try { if (g) m62Polaroid('firstCheckin'); } catch (e2) {}
          return ret;
        };
      }
    } catch (eCD62) {}
    /* ---------------- 6) 단골 손님 ---------------- */
    function m62AddRegular(g) {
      var s = m62Ensure(); if (!s || !g) return;
      var kindId = g.kindId;
      if (kindId === undefined || kindId === null || (g.kind && g.kind.isCritic)) return;
      var found = null;
      for (var i = 0; i < s.regulars.length; i++) if (s.regulars[i].kindId === kindId) { found = s.regulars[i]; break; }
      if (found) { found.day = G.day || 1; found.at = G.gameTime || 0; return; }
      s.regulars.push({ kindId: kindId, name: (g.kind ? (g.kind.code + ' ' + g.kind.name) : String(kindId)), day: G.day || 1, at: G.gameTime || 0 });
      if (s.regulars.length > M62_REG_MAX) s.regulars.shift();
    }
    function m62MaybeRegular(g) {
      var s = m62Ensure(); if (!s || !g || !s.regulars.length) return;
      try {
        if (g.kind && g.kind.isCritic) return;
        if (rng() > M62_REG_CHANCE) return;
        var reg = s.regulars[Math.floor(Math.random() * s.regulars.length) % s.regulars.length];
        if (!reg) return;
        var kind = null;
        for (var i = 0; i < GUEST_ROSTER.length; i++) if (GUEST_ROSTER[i].id === reg.kindId) { kind = GUEST_ROSTER[i]; break; }
        if (!kind || kind.isCritic) return;
        g.kindId = kind.id; g.kind = kind;
        g.patience = 7 + kind.tier * 2 + rnd(0, 3);
        g.bubble = '👑 단골 손님이에요! 또 왔어요 ♥'; g.bubbleT = 2.8;
        s.regularNow[g.id] = kind.id;
        s.stat = s.stat || {};
      } catch (e) {}
    }
    function m62IsRegularGuest(g) {
      try { var s = m62Ensure(); return !!(s && g && s.regularNow && s.regularNow[g.id] !== undefined); } catch (e) { return false; }
    }
    var m62LastRegularTip = null;
    /* GPT ② — 단골 +25% 는 숙박료(roomRate)가 아니라 '실제 지급된 체크인 팁'의 25%로만 1회 지급 (checkinDone 래퍼 안에서 계산) */

    /* ---------------- 7) 몽글 폴라로이드 ---------------- */
    function m62Polaroid(key) {
      var s = m62Ensure(); if (!s) return false;
      var def = m62PolaroidDef(key); if (!def) return false;
      if (s.polaroids.indexOf(key) !== -1) return false;
      s.polaroids.push(key);
      /* P2 — 조회 당일이 아닌 실제 획득 게임일·시각을 저장 */
      if (!s.polaroidDays || typeof s.polaroidDays !== 'object') s.polaroidDays = {};
      s.polaroidDays[key] = { day: G.day || 1, at: G.gameTime || 0 };
      m62Stat.polaroidSnaps++;
      m62Toast('📸 폴라로이드 ' + s.polaroids.length + '/6 — ' + def.title + ' 저장!');
      m62Sound('ding');
      m62SaveSoon(); m62SyncUi();
      return true;
    }
    function m62Floor2Unlocked() {
      try {
        if (window.__HA_M61__ && __HA_M61__.floors) { var fl = __HA_M61__.floors(); if (fl && fl[1] && fl[1].unlocked) return true; }
      } catch (e) {}
      try { if (G.m61 && G.m61.unlocked && G.m61.unlocked[1]) return true; } catch (e2) {}
      return false;
    }
    function m62AlbumHtml() {
      var s = m62Ensure(); var got = s ? s.polaroids.slice() : [];
      var days = (s && s.polaroidDays) ? s.polaroidDays : {};
      var html = '<div class="m62-album"><p class="m62-album-lead">📸 몽글 폴라로이드 앨범 <b>' + got.length + '/6</b> — 특별한 순간을 한 장씩 모아요!</p><div class="m62-album-grid">';
      for (var i = 0; i < M62_POLAROIDS.length; i++) {
        var d = M62_POLAROIDS[i]; var has = got.indexOf(d.key) !== -1;
        var pd = days[d.key];
        var dateTxt = has ? (pd && pd.day ? ('📅 ' + pd.day + '일차 획득') : '📅 이전에 획득') : esc(d.hint);
        html += '<div class="m62-pol' + (has ? ' has' : '') + '">' +
          '<div class="m62-pol-photo">' + (has ? d.emoji : '❔') + '</div>' +
          '<div class="m62-pol-title">' + (has ? esc(d.title) : '???') + '</div>' +
          '<div class="m62-pol-hint">' + dateTxt + '</div>' +
          '</div>';
      }
      html += '</div><p class="m62-album-foot">모은 사진은 저장·재로드해도 그대로 남아 있어요 ✨</p></div>';
      return html;
    }
    function m62OpenAlbum() { try { openModal('📸 몽글 폴라로이드 앨범', m62AlbumHtml()); } catch (e) { m62Toast('📸 앨범을 열 수 없어요'); } }

    /* ---------------- 8) 리뷰 카드 + 다음 목표 1개 ---------------- */
    var m62ReviewCardTimer = null;
    function m62ShowReviewCard(review) {
      try {
        /* M6.3.1 [P2] — 점검 패널·모달이 열려 있으면 리뷰 팝업을 띄우지 않는다 (패널을 덮지 않음) */
        try { if (window.__HA_M63__ && __HA_M63__.reviewCardBlocked && __HA_M63__.reviewCardBlocked()) return; } catch (eRb) {}
        var el = document.getElementById('m62ReviewCard');
        if (!el) return;
        var stars = Math.max(1, Math.min(5, review.stars || 5));
        el.innerHTML = '<span class="m62-rc-emoji">💬</span><span class="m62-rc-main"><b>' + '★'.repeat(stars) + '</b> “' + esc(review.text || '최고였어요!') + '”<small> — ' + esc(review.guest || '손님') + '</small></span>';
        el.hidden = false;
        if (el.classList) el.classList.add('show');
        if (m62ReviewCardTimer) clearTimeout(m62ReviewCardTimer);
        m62ReviewCardTimer = setTimeout(function () { try { var e2 = document.getElementById('m62ReviewCard'); if (e2) { e2.hidden = true; e2.classList.remove('show'); } } catch (e) {} }, 3800);
      } catch (e) {}
    }
    /* GPT ④ — 목표 집계는 표시층(activeFloor)이 아니라 전층(floors[0..4])의 해금된 층 전체 기준 */
    function m62AllFloorZones() {
      try {
        if (typeof M61 !== 'undefined' && M61 && M61.ready && M61.floors && M61.floors.length) {
          var out = [];
          for (var f = 0; f < M61.floors.length; f++) {
            var fl = M61.floors[f]; if (!fl) continue;
            if (f > 0 && !fl.unlocked) continue;
            var zs = fl.zones || [];
            for (var i = 0; i < zs.length; i++) if (zs[i]) out.push(zs[i]);
          }
          if (out.length) return out;
        }
      } catch (e) {}
      return (typeof G !== 'undefined' && G && G.zones) ? G.zones : [];
    }
    function m62NextGoal() {
      /* M6.4 — 시설 유도 퀘스트가 진행 중이면 퀘스트 칩 문구를 최우선으로 보여준다 */
      try { if (window.__HA_M64__ && typeof window.__HA_M64__.goalText === 'function') { var m64g = window.__HA_M64__.goalText(); if (m64g) return m64g; } } catch (eM64g) {}
      try {
        var s = m62Ensure();
        if (s && s.counterStart && !s.firstRoomDone) {
          /* M6.3.1 [P1-1] — 신규 1F 는 중앙 복도 청사진 우선: 복도가 없으면 [+ 방] 첫 탭이 복도 설치 */
          try { if (window.__HA_M63__ && __HA_M63__.needsCorridorFirst && __HA_M63__.needsCorridorFirst()) return '🚪 중앙 복도 먼저 놓기 — [+ 방] 1,515원'; } catch (eCf) {}
          return '🛏️ 첫 방 만들기 — [+ 방] 400원~';
        }
        if (s && s.counterStart && s.firstRoomDone && !s.missionShown) {
          /* M6.3.1 [P2] — 쉬는 안내는 실제 휴식 타이머가 남아 있고 아직 방이 1개일 때만.
             방을 더 지었거나 타이머가 끝나면 바로 다음 행동을 안내한다(‘잠시 쉬어가요’ 장기 잔존 0). */
          if ((s.restRemainingMs || 0) > 0) {
            var rmRest = 0, flRest = 0;
            try { for (var ri0 = 0; ri0 < G.zones.length; ri0++) if (G.zones[ri0] && G.zones[ri0].type === 'room') rmRest++; } catch (eRm0) {}
            try { flRest = (window.__HA_M61__ && __HA_M61__.active) ? (__HA_M61__.active() | 0) : 0; } catch (eRm1) {}
            if (flRest === 0 && rmRest <= 1) return '🌿 잠시 쉬어가요 — 곧 첫 계절 미션이 도착해요';
          }
        }
        if (s && s.counterStart && s.missionShown && !s.missionDone) return m62MissionTitle(m62SeasonInfo());
        var zAll = m62AllFloorZones();
        /* M6.2.2 — 존재하는 전체 객실(고장 포함)과 고장 객실을 구분: 고장 ≥1 이면 '방 2개 만들기' 회귀 없이 수리 목표 최우선 */
        var roomsAll = 0, roomsBroken = 0;
        for (var i = 0; i < zAll.length; i++) {
          var zr = zAll[i]; if (!zr || zr.type !== 'room') continue;
          roomsAll++;
          var st = null;
          try { st = (window.__HA_M602__ && __HA_M602__.roomStatus) ? __HA_M602__.roomStatus(zr) : null; } catch (eSt) { st = null; }
          var isBroken = false;
          if (st) isBroken = !!(st.brokenBed || st.status === 'broken');
          else {
            try {
              var nb = 0, hb = false, hu = false;
              var flr = (typeof M61 !== 'undefined' && M61 && M61.floors) ? M61.floors[zr.floorId | 0] : null;
              var instL = flr ? flr.instances : (G.instances || []);
              for (var bi2 = 0; bi2 < instL.length; bi2++) {
                var it2 = instL[bi2]; if (!it2) continue;
                if (it2.x < zr.x1 || it2.x > zr.x2 || it2.y < zr.y1 || it2.y > zr.y2) continue;
                var dd2 = ITEM_BY_ID[it2.itemId]; if (!dd2 || !dd2.zoneTags || dd2.zoneTags.indexOf('bed') === -1) continue;
                nb++;
                if (it2.state === 'broken') hb = true;
                if (it2.state === 'ready' || it2.state === 'in_use' || it2.state === 'dirty') hu = true;
              }
              isBroken = (nb > 0 && hb && !hu);
            } catch (eBk2) {}
          }
          if (isBroken) roomsBroken++;
        }
        if (roomsAll < 1) return '🛏️ 방 만들기 — [+ 방]';
        if (roomsBroken > 0) return '🔧 고장난 객실 수리 — 수리공 고용·원터치 수리';
        if (roomsAll < 2) return '🛏️ 방 2개 만들기 — [+ 방]';
        if (((G.stats && G.stats.checkins) || 0) < 3) return '🧳 손님 3명 맞이하기 (' + ((G.stats && G.stats.checkins) || 0) + '/3)';
        /* M6.3.1 — 청사진 1F: 방 3실을 채웠으면 방 4는 영업 수익(400원)으로 열도록 안내 (방 4실 이후는 제한 없음) */
        if (s && s.counterStart) {
          try {
            var r1f = 0, hasCor = false;
            for (var ri2 = 0; ri2 < zAll.length; ri2++) {
              var zr2 = zAll[ri2]; if (!zr2) continue;
              var fid2 = (typeof zr2.floorId === 'number') ? zr2.floorId : 0;
              if (fid2 !== 0) continue;
              if (zr2.type === 'room') r1f++;
              if (zr2.type === 'corridor') hasCor = true;
            }
            if (hasCor && r1f === 3) {
              /* M6.3.2 [P2] — 1F 전용 '방 4 만들기' 목표는 1F 를 볼 때만. 상층(2F·3F…)을 보고 있으면 그 층의 다음 할 일을 안내(층 정합) */
              try {
                if (window.__HA_M632__ && __HA_M632__.floorQuest) {
                  var fq32 = __HA_M632__.floorQuest();
                  if (fq32) return fq32;
                }
              } catch (eFq32) {}
              if (G.cash < 400) return '🛏️ 방 4 만들기 — 영업 수익으로 400원 모으기 (보유 ' + Math.floor(G.cash).toLocaleString() + '원)';
              return '🛏️ 방 4 만들기 — [+ 방] 400원';
            }
          } catch (eR4) {}
        }
        var rest = 0; for (var j = 0; j < zAll.length; j++) if (zAll[j].type === 'restaurant' && zAll[j].status === 'valid') rest++;
        if (rest < 1) return '🍽️ 레스토랑 — ✨ 새 시설 · 3객실·인력 비용';
        /* M6.3 [GPT #515 P2] — 식당을 지었어도 조리사·콩이(서빙)가 0명이면 2F 목표로 넘어가지 않는다 */
        var chefN = 0, srvN = 0;
        for (var sj = 0; sj < (G.staff || []).length; sj++) { var stf = G.staff[sj]; if (!stf) continue; if (stf.role === 'chef') chefN++; else if (stf.role === 'server') srvN++; }
        if (chefN < 1 || srvN < 1) return '👨‍🍳 레스토랑 인력 고용 — 요리사 190원 · 콩이 170원';
        if (!m62Floor2Unlocked()) return '🏢 2층 열기';
        /* M6.6.5 [P2] — 5F 완공 후에도 실제 남은 목표 조건(스파 짓기·평판 4.5★·남은 시설 수 등)을 결론형 한 줄로 안내 */
        try { if (typeof m665GoalChipHint === 'function') { var hint665 = m665GoalChipHint(); if (hint665) return hint665; } } catch (eH665) {}
        return '⭐ 손님 만족 리뷰 모으기';
      } catch (e) { return '🛏️ 방 만들기'; }
    }

    /* ---------------- 9) UI (HUD · 미션 · 피버 FX · 리뷰 카드) ---------------- */
    function m62InjectCss() {
      try {
        if (document.getElementById('m62Style')) return;
        var st = document.createElement('style');
        st.id = 'm62Style';
        st.textContent = `
#m62Hud { position:absolute; left:6px; top:6px; z-index:22; display:flex; flex-wrap:wrap; gap:4px; max-width:246px; pointer-events:none; }
#m62Hud .m62-chip { pointer-events:auto; display:inline-flex; align-items:center; gap:3px; min-height:26px; padding:2px 8px; border-radius:999px; border:1.4px solid #e6c48a; background:rgba(255,252,244,.95); color:#5a3d18; font-size:10.5px; font-weight:800; box-shadow:0 3px 8px rgba(90,60,20,.16); cursor:pointer; white-space:nowrap; }
#m62Hud .m62-chip.m62-on { background:linear-gradient(180deg,#fff3c4,#ffd9e6); border-color:#f0a53a; animation:m62Pulse .7s ease-in-out infinite alternate; }
#m62Hud .m62-dots { display:inline-flex; gap:1.5px; }
#m62Hud .m62-dots i { width:5px; height:5px; border-radius:50%; background:#e6d2b0; display:inline-block; }
#m62Hud .m62-dots i.on { background:#f0a53a; }
#m62Hud .m62-goal { pointer-events:none; display:block; width:100%; font-size:10px; font-weight:800; color:#6b4a20; background:rgba(255,250,236,.92); border:1px solid #ecd6a8; border-radius:10px; padding:2px 7px; box-shadow:0 2px 6px rgba(90,60,20,.10); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:246px; }
#m62Mission { position:absolute; left:50%; bottom:44px; transform:translateX(-50%); z-index:21; display:flex; align-items:center; gap:6px; max-width:calc(100% - 24px); padding:5px 11px; border-radius:999px; background:linear-gradient(135deg,#fff8ea,#ffe9f2); border:1.6px solid #e8a94a; box-shadow:0 5px 14px rgba(90,60,20,.22); font-size:10.5px; font-weight:800; color:#5a3d18; white-space:nowrap; }
#m62Mission[hidden] { display:none; }
#m62Mission .m62-m-prog { background:#fff; border:1px solid #e6c48a; border-radius:999px; padding:0 6px; font-size:10px; }
#m62Mission.m62-done { border-color:#63b36b; background:linear-gradient(135deg,#eefceb,#e6fbf2); }
#m62ReviewCard { position:absolute; left:50%; top:60px; transform:translateX(-50%); z-index:26; display:flex; align-items:center; gap:6px; max-width:300px; padding:6px 11px; border-radius:14px; background:rgba(255,255,255,.97); border:1.6px solid #f0b76a; box-shadow:0 6px 16px rgba(90,60,20,.22); color:#4a3320; font-size:11px; font-weight:800; pointer-events:none; }
#m62ReviewCard[hidden] { display:none; }
#m62ReviewCard .m62-rc-emoji { font-size:16px; }
#m62ReviewCard .m62-rc-main { min-width:0; overflow-wrap:anywhere; line-height:1.3; }
#m62ReviewCard .m62-rc-main b { color:#d98a1c; }
#m62ReviewCard small { color:#7a6048; font-weight:700; }
#m62FeverFx { position:absolute; inset:0; z-index:23; pointer-events:none; overflow:hidden; border-radius:14px; }
#m62FeverFx[hidden] { display:none; }
#m62FeverFx .m62-fx-glow { position:absolute; inset:0; box-shadow:inset 0 0 46px 12px rgba(255,196,110,.62), inset 0 0 96px 30px rgba(255,150,190,.34); animation:m62Glow .85s ease-in-out infinite alternate; border-radius:14px; }
#m62FeverFx .m62-fx-banner { position:absolute; top:92px; left:50%; transform:translateX(-50%); background:linear-gradient(135deg,#fff6d8,#ffe3ef); border:2px solid #f0a53a; border-radius:999px; padding:6px 14px; font-weight:900; color:#8a4b12; font-size:13px; box-shadow:0 6px 18px rgba(180,110,40,.3); white-space:nowrap; }
#m62FeverFx .m62-fx-particle { position:absolute; bottom:-12px; font-size:17px; opacity:0; animation:m62Rise linear infinite; }
@keyframes m62Rise { 0% { transform:translateY(0) scale(.8) rotate(-8deg); opacity:0; } 12% { opacity:.95; } 100% { transform:translateY(-680px) scale(1.18) rotate(10deg); opacity:0; } }
@keyframes m62Glow { from { opacity:.62; } to { opacity:1; } }
@keyframes m62Pulse { from { box-shadow:0 0 0 0 rgba(240,165,58,.45); } to { box-shadow:0 0 0 5px rgba(240,165,58,.12); } }
.m62-pm-lead { margin:0 0 8px; font-size:11.5px; font-weight:800; color:#6b4a20; line-height:1.35; }
.m62-pm-list { display:flex; flex-direction:column; gap:7px; }
.m62-pm-card { display:flex; align-items:center; gap:8px; width:100%; text-align:left; border:1.6px solid #ecd2a4; background:#fffaf0; border-radius:14px; padding:7px 9px; cursor:pointer; color:#4a3320; }
.m62-pm-card.cur { border-color:#f0a53a; background:#fff4d9; }
.m62-pm-card.cur, .m62-pm-card:disabled { cursor:default; opacity:.85; }
.m62-confirm-btn { border:1.4px solid #f0a53a; border-radius:999px; padding:5px 12px; background:#fff4d9; cursor:pointer; margin-right:6px; }
.m62-pm-emoji { font-size:24px; flex-shrink:0; }
.m62-pm-main { flex:1; min-width:0; display:flex; flex-direction:column; gap:1px; }
.m62-pm-name { font-size:13px; font-weight:900; color:#4a2f14; }
.m62-pm-badge { font-size:9.5px; font-weight:800; background:#ffe0ec; color:#a04468; border-radius:999px; padding:1px 6px; margin-left:3px; }
.m62-pm-tag { font-size:10px; font-weight:800; color:#8a5a20; }
.m62-pm-line { font-size:11px; font-weight:800; color:#2f7d4f; }
.m62-pm-comp { font-size:10px; font-weight:700; color:#6b5540; line-height:1.3; }
.m62-pm-inc { font-size:10.5px; font-weight:800; color:#a05a10; }
.m62-pm-bal { font-size:10px; font-weight:800; color:#5b6b7a; }
.m62-pm-policy { margin:7px 0 0; font-size:9.5px; font-weight:700; color:#7a6048; line-height:1.35; }
.m62-pm-go { flex-shrink:0; font-size:11px; font-weight:900; color:#a6761f; }
.m62-pm-foot { margin-top:9px; display:flex; justify-content:center; }
.m62-pm-direct { border:1.4px solid #d9c39a; background:#fbf5e8; color:#6b4a20; font-size:10.5px; font-weight:800; border-radius:999px; padding:5px 12px; cursor:pointer; }
.m62-hd-swap { margin-left:auto; margin-right:2px; border:1.2px solid #e6c48a; background:#fffaf0; border-radius:999px; font-size:10px; font-weight:800; color:#5a3d18; padding:2px 8px; min-height:24px; cursor:pointer; white-space:nowrap; }
.m62-ip-extra { margin-top:5px; }
.m62-ip-pkg { font-size:11px; font-weight:800; color:#6b4a20; margin-bottom:3px; }
.m62-swap-btn { width:100%; }
.m62-album-lead { margin:0 0 8px; font-size:12px; font-weight:800; color:#6b4a20; }
.m62-album-grid { display:grid; grid-template-columns:repeat(2, 1fr); gap:8px; }
.m62-pol { background:#fffdf8; border:1.5px solid #e6d5b8; border-radius:10px; padding:6px; text-align:center; box-shadow:0 3px 8px rgba(90,60,20,.10); }
.m62-pol.has { border-color:#f0b76a; background:#fffaf0; }
.m62-pol-photo { font-size:26px; line-height:1.25; }
.m62-pol-title { font-size:11px; font-weight:900; color:#4a3320; }
.m62-pol-hint { font-size:9.5px; font-weight:700; color:#7a6048; line-height:1.25; }
.m62-album-foot { margin:8px 0 0; font-size:10px; font-weight:700; color:#7a6048; text-align:center; }
.m62-upc-lead, .m62-fg-lead { margin:0 0 8px; font-size:11.5px; font-weight:800; color:#6b4a20; line-height:1.35; }
.m62-upc-row, .m62-fg-row { display:flex; justify-content:space-between; gap:8px; padding:5px 0; border-bottom:1px dotted #e6d5b8; font-size:11px; font-weight:700; color:#6b5540; }
.m62-upc-row b, .m62-fg-row b { color:#4a2f14; font-weight:900; text-align:right; }
.m62-upc-acts, .m62-fg-acts { display:flex; gap:6px; justify-content:flex-end; margin-top:10px; flex-wrap:wrap; }
.m62-upc-ok, .m62-fg-ok { border:none; border-radius:999px; padding:8px 14px; background:#f0a53a; color:#fff; font-size:11.5px; font-weight:900; cursor:pointer; }
.m62-upc-no, .m62-fg-no, .m62-fg-card { border:1.4px solid #d9c39a; border-radius:999px; padding:8px 12px; background:#fbf5e8; color:#6b4a20; font-size:11px; font-weight:800; cursor:pointer; }
.m62-fg-warn { margin:6px 0 0; font-size:10.5px; font-weight:800; color:#a94438; line-height:1.35; }
`;
        (document.head || document.documentElement).appendChild(st);
      } catch (e) {}
    }
    function m62InitDom() {
      m62InjectCss();
      try {
        var vp = document.getElementById('viewport');
        if (!vp) return;
        if (!document.getElementById('m62Hud')) {
          var hud = document.createElement('div');
          hud.id = 'm62Hud';
          hud.innerHTML =
            '<button type="button" class="m62-chip" id="m62FeverChip" title="몽글타임 — 만족 5번 채우면 팁 2배!" aria-label="몽글타임 게이지 0/5 — 만족 5번 채우면 팁 2배"><span>✨</span><span class="m62-dots" id="m62FeverDots"><i></i><i></i><i></i><i></i><i></i></span><span id="m62FeverTxt">0/5</span></button>' +
            '<button type="button" class="m62-chip" id="m62AlbumBtn" title="추억 앨범 — 특별한 순간 모아보기" aria-label="추억 앨범 0/6"><span>📸</span><span id="m62AlbumN">0/6</span></button>' +
            '<button type="button" class="m62-chip" id="m62RegChip" title="단골 손님 — 다시 오면 팁 +25%" aria-label="단골 손님 0명"><span>👑</span><span id="m62RegN">0</span></button>' +
            '<span class="m62-goal" id="m62GoalChip">🎯 다음 목표</span>';
          vp.appendChild(hud);
          var fb = hud.querySelector('#m62FeverChip');
          if (fb) fb.addEventListener('click', function (e) { try { e.preventDefault(); e.stopPropagation(); } catch (e0) {} var s = m62Ensure(); if (m62FeverActive()) m62Toast('✨ 몽글타임 진행 중! 남은 시간 ' + Math.ceil(m62FeverRemain()) + '초 · 모든 팁 ×2.0'); else m62Toast('✨ 몽글타임 ' + ((s && s.streak) || 0) + '/' + M62_FEVER_STREAK + ' — 만족 체크아웃·식사 5연속이면 발동!'); });
          var ab = hud.querySelector('#m62AlbumBtn');
          if (ab) ab.addEventListener('click', function (e) { try { e.preventDefault(); e.stopPropagation(); } catch (e0) {} m62OpenAlbum(); });
          var rb = hud.querySelector('#m62RegChip');
          if (rb) rb.addEventListener('click', function (e) {
            try { e.preventDefault(); e.stopPropagation(); } catch (e0) {}
            var s = m62Ensure(); var names = [];
            if (s && s.regulars) for (var i = 0; i < s.regulars.length; i++) names.push('👑 ' + s.regulars[i].name);
            m62Toast(s && s.regulars.length ? ('👑 단골 ' + s.regulars.length + '/' + M62_REG_MAX + '명 · ' + names.slice(0, 3).join(' · ')) : ('👑 아직 단골이 없어요 — 만족(4★ 이상) 체크아웃 손님이 단골이 돼요!'));
          });
        }
        if (!document.getElementById('m62FeverFx')) {
          var fx = document.createElement('div');
          fx.id = 'm62FeverFx'; fx.hidden = true;
          var parts = '';
          var glyphs = ['♥', '♪', '✨', '💛', '♡', '🎵', '✨', '💗', '♪', '♥', '🎶', '✨', '💛', '♡'];
          for (var i = 0; i < glyphs.length; i++) {
            var left = Math.round((i * 7.3 + 3) % 96);
            var dur = (2.6 + (i % 5) * 0.45).toFixed(2);
            var delay = ((i % 7) * 0.35).toFixed(2);
            parts += '<span class="m62-fx-particle" style="left:' + left + '%;animation-duration:' + dur + 's;animation-delay:' + delay + 's;color:' + (i % 2 ? '#ff9dbb' : '#f2b23c') + ';">' + glyphs[i] + '</span>';
          }
          fx.innerHTML = '<div class="m62-fx-glow"></div>' + parts + '<div class="m62-fx-banner">✨ 몽글타임! 모든 팁 ×2.0 ✨</div>';
          vp.appendChild(fx);
        }
        if (!document.getElementById('m62Mission')) {
          var ms = document.createElement('div');
          ms.id = 'm62Mission'; ms.hidden = true;
          ms.innerHTML = '<span class="m62-m-emoji" id="m62MissionEmoji">🌸</span><span class="m62-m-text" id="m62MissionText"></span><span class="m62-m-prog" id="m62MissionProg">0/3</span>';
          vp.appendChild(ms);
        }
        if (!document.getElementById('m62ReviewCard')) {
          var rc = document.createElement('div');
          rc.id = 'm62ReviewCard'; rc.hidden = true;
          vp.appendChild(rc);
        }
      } catch (e) {}
    }
    function m62FitHud() {
      try {
        var hud = document.getElementById('m62Hud'); if (!hud) return;
        var vp = document.getElementById('viewport'); if (!vp) return;
        var vpr = vp.getBoundingClientRect();
        var top = 6;
        var al = document.getElementById('alertStrip');
        if (al && al.children && al.children.length) { var ar = al.getBoundingClientRect(); if (ar.height > 1) top = Math.max(top, ar.bottom - vpr.top + 5); }
        var sb = document.getElementById('m59SeasonBanner');
        if (sb && !sb.hidden) { var sr = sb.getBoundingClientRect(); if (sr.height > 2 && sr.left < 260) top = Math.max(top, sr.bottom - vpr.top + 5); }
        /* M6.2.2: 휴식 중 계절 퀘스트 배지 숨김으로 알림 스트립이 사라질 때 구역 토글과 겹치지 않도록 */
        var zt = document.getElementById('m46ZoneToggle');
        if (zt && !zt.hidden) { var zr = zt.getBoundingClientRect(); if (zr.height > 2 && zr.width > 2) top = Math.max(top, zr.bottom - vpr.top + 5); }
        /* M6.2.3 [동명님 P1] — 상단 HUD 위아래 덜컥임 방지: 알림 스트립 높이에 맞춰 바로 내리되 같은 값이면 style 미변경.
         * (깜빡임의 원인이던 계절 퀘스트 칩 추가/삭제 반복은 m601AppendAlertChips 멱등 + __HA_M62_QUEST_HIDDEN__ 로 제거) */
        top = Math.round(top);
        var useTop = top;
        var cur = hud.style.top;
        if (cur !== useTop + 'px') hud.style.top = useTop + 'px';
      } catch (e) {}
    }
    function m62SyncUi() {
      try {
        m62InitDom();
        var s = m62Ensure(); if (!s) return;
        /* M6.2.3 — 첫 방 튜토리얼('m62room')에 들어선 순간 1회만 쉬운 모드로 맞춘다(저장된 '직접 꾸미기' 모드 무시).
         * 매 틱 강제하면 사용자가 직접 끈 쉬운 모드를 되돌리므로 엣지 트리거로 1회만. */
        try {
          var si0 = (typeof m46StepInfo === 'function') ? m46StepInfo() : null;
          var sk0 = (si0 && si0.key) ? si0.key : '';
          if (sk0 === 'm62room' && m62LastGuideStepKey !== 'm62room') m62EnsureFirstRoomEasy();
          m62LastGuideStepKey = sk0;
        } catch (eEf) {}
        var active = m62FeverActive();
        var fc = document.getElementById('m62FeverChip');
        if (fc) { if (fc.classList) fc.classList.toggle('m62-on', active); }
        var dots = document.getElementById('m62FeverDots');
        if (dots) {
          var n = active ? M62_FEVER_STREAK : Math.min(M62_FEVER_STREAK, s.streak || 0);
          var ch = dots.children;
          for (var i = 0; i < ch.length; i++) { if (ch[i].classList) ch[i].classList.toggle('on', i < n); }
        }
        var ft = document.getElementById('m62FeverTxt');
        if (ft) ft.textContent = active ? ('×2.0 · ' + Math.max(1, Math.ceil(m62FeverRemain())) + 's') : ((s.streak || 0) + '/' + M62_FEVER_STREAK);
        var an = document.getElementById('m62AlbumN');
        if (an) an.textContent = (s.polaroids ? s.polaroids.length : 0) + '/6';
        var rn = document.getElementById('m62RegN');
        if (rn) rn.textContent = String((s.regulars || []).length);
        var gc = document.getElementById('m62GoalChip');
        if (gc) {
          var gpEl = document.getElementById('guidePill');
          var gpShow = !!(gpEl && gpEl.classList && gpEl.classList.contains('show'));
          var missionFocus = !!(s.counterStart && s.firstRoomDone && s.missionShown && !s.missionDone);
          gc.textContent = '🎯 ' + m62NextGoal();
          gc.style.display = (gpShow || missionFocus) ? 'none' : 'block';
        }
        var fx = document.getElementById('m62FeverFx');
        if (fx) fx.hidden = !active;
        var ms = document.getElementById('m62Mission');
        if (ms) {
          var show = !!(s.counterStart && s.firstRoomDone && s.missionShown && (!s.missionDone || (s.missionDone && (G.gameTime - (s.missionShownAt || 0)) < 999999)));
          if (s.missionDone) show = false;
          ms.hidden = !show;
          if (show) {
            var sn = m62SeasonInfo();
            var em = document.getElementById('m62MissionEmoji'); if (em) em.textContent = '';
            var tx = document.getElementById('m62MissionText'); if (tx) tx.textContent = m62MissionTitle(sn);
            var pg = document.getElementById('m62MissionProg'); if (pg) pg.textContent = Math.min(M62_MISSION_TARGET, m62MissionProgress()) + '/' + M62_MISSION_TARGET;
          }
        }
        m62FitHud();
        /* GPT ① — 첫 방 휴식 종료 전에는 기존 계절 사건 퀘스트 배지/배너를 숨긴다 */
        try {
          var stripQ = document.getElementById('alertStrip');
          if (stripQ && m62SeasonQuestHidden()) {
            var qch = stripQ.querySelectorAll('.m601-quest-chip');
            for (var qi = 0; qi < qch.length; qi++) qch[qi].parentNode.removeChild(qch[qi]);
          }
        } catch (eQC) {}
        /* 토스트가 알림 스트립과 겹치면(짧은 화면·늦게 뜬 알림) 바로 아래로 내려 겹침 0 */
        try {
          var tEl = document.getElementById('toast'), aEl = document.getElementById('alertStrip');
          if (tEl && tEl.classList && tEl.classList.contains('show') && aEl && aEl.children && aEl.children.length) {
            var tr = tEl.getBoundingClientRect(), ar = aEl.getBoundingClientRect();
            if (ar.height > 1 && tr.height > 1 && tr.top < ar.bottom - 1 && tr.bottom > ar.top + 1) {
              var vr2 = (document.getElementById('viewport') || document.body).getBoundingClientRect();
              tEl.style.top = Math.round(ar.bottom - vr2.top + 4) + 'px';
            }
          }
        } catch (eTg) {}
      } catch (e) {}
    }
    try {
      var __m62PrevUpdateHud = updateHud;
      updateHud = function () { var r = __m62PrevUpdateHud.apply(this, arguments); try { m62SyncUi(); } catch (e) {} return r; };
    } catch (eUH62) {}

    /* ---------------- 10) 시뮬레이션 틱 훅 ---------------- */
    function m62Tick(dt) {
      try {
        var s = m62Ensure(); if (!s || !G || HEADLESS) return;
        if (s.counterStart && !s.firstRoomDone) {
          var vr = null;
          var zsAll = m62AllFloorZones();
          for (var i = 0; i < zsAll.length; i++) { if (zsAll[i] && zsAll[i].type === 'room' && zsAll[i].status === 'valid') { vr = zsAll[i]; break; } }
          if (vr) m62CompleteFirstRoom(vr);
          else if ((G.spawnT || 0) > 0 && (G.spawnT || 0) < 5 && !G.guests.length) G.spawnT = 5;
        }
        m62EndFeverIfNeeded();
        m62MissionTick();
        /* P1-4 — 연속 시간창(M62_STREAK_WINDOW) 초과 시 연속 초기화 */
        if ((s.streak || 0) > 0 && s.lastSatAt && (m62Now() - s.lastSatAt) > M62_STREAK_WINDOW) { s.streak = 0; s.lastSatAt = 0; m62SyncUi(); }
        /* P1-4 — 식당·바 만족 이용(svcOk 증가 + 만족도 ≥ M62_MEAL_MIN_SAT)만 1회 카운트 */
        m62ScanGuestServices();
        if (((G.stats && G.stats.barServed) || 0) > 0) m62Polaroid('firstBar');
        if (m62Floor2Unlocked()) m62Polaroid('floor2');
        try {
          if (window.__HA_M60__) {
            if (window.__HA_M60__.lastBed && __HA_M60__.lastBed()) m62Polaroid('firstCouple');
            else if (window.__HA_M60__.bookings) {
              var bks = __HA_M60__.bookings();
              for (var k in bks) { if (bks[k] && (bks[k].state === 'STAY' || bks[k].state === 'CHECKOUT' || bks[k].state === 'READY')) { m62Polaroid('firstCouple'); break; } }
            }
          }
        } catch (eMc) {}
        /* 화면 밖으로 나간 손님의 단골 임시 표시 정리 */
        for (var gid in s.regularNow) {
          var found = false;
          for (var gi = 0; gi < G.guests.length; gi++) if (G.guests[gi] && G.guests[gi].id === gid) { found = true; break; }
          if (!found) { delete s.regularNow[gid]; delete s.regularTipPaid[gid]; }
        }
      } catch (e0) {}
    }
    try {
      var __m62PrevSimulate = simulate;
      simulate = function (dt) {
        try { m62OnSimFrame(); } catch (eSF) {}
        __m62PrevSimulate.apply(this, arguments);
        try { m62Tick(dt); } catch (e0) {}
      };
    } catch (eSim62) {}

    /* 단골 이름표 (캔버스 오버레이 훅) — 왕관/하트 이름표 */
    try {
      var __m62PrevM51Draw = (typeof window !== 'undefined') ? window.__HA_M51_DRAW__ : null;
      if (__m62PrevM51Draw && !__m62PrevM51Draw.__m62wrapped) {
        var __m62DrawWrap = {
          item: function (a) { try { if (__m62PrevM51Draw.item) __m62PrevM51Draw.item(a); } catch (e0) {} },
          char: function (a) { try { if (__m62PrevM51Draw.char) __m62PrevM51Draw.char(a); } catch (e0) {} },
          overlay: function (a) {
            try { if (__m62PrevM51Draw.overlay) __m62PrevM51Draw.overlay(a); } catch (e0) {}
            try { m62DrawRegularPlates(a); } catch (e1) {}
          }
        };
        __m62DrawWrap.__m62wrapped = true;
        window.__HA_M51_DRAW__ = __m62DrawWrap;
      }
    } catch (eDr62) {}
    function m62DrawRegularPlates(a) {
      try {
        var s = m62Ensure(); if (!s || !s.regularNow) return;
        var keys = Object.keys(s.regularNow); if (!keys.length) return;
        var ctx = a.ctx, project = a.project, cam = a.cam;
        var actF = 0; try { if (window.__HA_M61__ && __HA_M61__.active) actF = __HA_M61__.active() | 0; } catch (e0) {}
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i];
          if (!g || s.regularNow[g.id] === undefined) continue;
          if (((g.floor | 0) || 0) !== actF) continue;
          if (g.state === 'toExit' || g.state === 'exit') continue;
          var p = project(g.x + 0.5, 1.18, g.y + 0.5);
          if (!p || p.x < -40 || p.x > a.W + 40 || p.y < -30 || p.y > a.H + 30) continue;
          var txt = '👑 단골 ♥';
          var fs = Math.max(9.5, Math.min(12, 11 * (cam.ppu / 44)));
          ctx.save();
          ctx.font = '800 ' + fs.toFixed(1) + 'px sans-serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          var tw = ctx.measureText(txt).width + 10, th = fs + 7;
          var x = Math.round(p.x - tw / 2), y = Math.round(p.y - th - 2);
          ctx.fillStyle = 'rgba(255,246,214,0.96)';
          ctx.strokeStyle = '#e8a13a'; ctx.lineWidth = 1.4;
          if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(x, y, tw, th, th / 2); ctx.fill(); ctx.stroke(); } else { ctx.fillRect(x, y, tw, th); ctx.strokeRect(x, y, tw, th); }
          ctx.fillStyle = '#8a4b12';
          ctx.fillText(txt, Math.round(p.x), Math.round(y + th / 2 + 0.5));
          ctx.restore();
        }
      } catch (e) {}
    }

    /* 카운터만 시작: 첫 방 전 튜토리얼 · 휴식 · 첫 계절 미션 동안에는 기존 '다음 목표' 알약 숨김 (단일 초점)
     * M6.2.3 P2③ — 첫 계절 미션 완료 뒤에도 옛 '다음 목표' 알약 대신 m62 목표 칩(즉시 갱신된 다음 목표)을 단일 표시 */
    try {
      if (typeof updateGuidePill === 'function') {
        var __m62PrevUpdateGuidePill = updateGuidePill;
        updateGuidePill = function () {
          var r = __m62PrevUpdateGuidePill.apply(this, arguments);
          try {
            var s = m62Ensure(); var pill = document.getElementById('guidePill');
            if (pill && s && s.counterStart) {
              if (!s.firstRoomDone) pill.classList.remove('show');
              else if (!s.missionShown || (s.missionShown && !s.missionDone)) pill.classList.remove('show');
              else if (s.missionShown && s.missionDone) pill.classList.remove('show');
            }
          } catch (e0) {}
          return r;
        };
      }
    } catch (eGP62) {}

    /* ---------------- 10-b) M6.2.3 — Android 튜토리얼 P1 2건 · GPT #509 P1②/P2③ ---------------- */
    /* 첫 방 만들기 튜토리얼 단계에서는 쉬운 모드 ＋ 방 붙이기 버튼이 보이는 상태를 유지.
       (예전에 '직접 꾸미기' 모드를 저장해 둔 기기에서 구역 탭 고스트를 가리키는 불일치 방지) */
    var m62LastGuideStepKey = '';
    function m62EnsureFirstRoomEasy() {
      try {
        /* M6.3 — 사용자가 ⋯ → 고급 꾸미기(advanced)를 고른 상태면 간단 모드로 강제 롤백하지 않는다 */
        try { if (window.__HA_M63__ && window.__HA_M63__.uxMode && window.__HA_M63__.uxMode() === 'advanced') return false; } catch (eM63a) {}
        var s = m62Ensure(); if (!s || !s.counterStart || s.firstRoomDone) return false;
        if (typeof m40EasyOn !== 'undefined' && m40EasyOn) return false;
        if (typeof m40SetEasy === 'function') { m40SetEasy(true, true); m62Stat.easyForced = (m62Stat.easyForced || 0) + 1; return true; }
        try { if (window.__HA_M40__ && __HA_M40__.setEasy) { __HA_M40__.setEasy(true); m62Stat.easyForced = (m62Stat.easyForced || 0) + 1; return true; } } catch (e1) {}
      } catch (e) {}
      return false;
    }

    /* M6.2.3 [GPT #509 P2③] — 객실 업그레이드 도크 오터치 방지: 대상·차액 확인 모달 */
    function m62OpenUpgradeConfirm() {
      try {
        if (typeof openModal !== 'function') return false;
        var st = null; try { st = (window.__HA_M40__ && __HA_M40__.upgradeState) ? __HA_M40__.upgradeState() : null; } catch (e0) { st = null; }
        if (!st || st.none) { m62Toast('⬆ 업그레이드할 침대가 없어요 — 먼저 [+ 방]!'); return false; }
        if (st.locked) { m62Toast('🔒 ' + st.info.next.name + '은(는) ' + st.info.next.unlockStage + '단계에 해금돼요'); return false; }
        if (G.cash < st.priceDiff) { m62Toast('💰 코인이 부족해요 — 객실 업그레이드 차액 ' + m62Num(st.priceDiff) + '원 (지금 ' + m62Num(G.cash) + '원)'); return false; }
        var curDef = (typeof ITEM_BY_ID !== 'undefined' && ITEM_BY_ID[st.inst.itemId]) ? ITEM_BY_ID[st.inst.itemId] : null;
        var nextDef = st.info && st.info.next ? st.info.next : null;
        var zname = st.zone ? (st.zone.name || '객실') : '객실';
        var diff = Math.round(st.priceDiff);
        var html = '<div class="m62-upc">' +
          '<p class="m62-upc-lead">잘못 누르면 바로 차감되니, 대상과 차액을 먼저 확인해요.</p>' +
          '<div class="m62-upc-row"><span>대상</span><b>🛏️ ' + esc(zname) + ' · ' + esc(curDef ? curDef.name : '침대') + ' → ' + esc(nextDef ? nextDef.name : '다음 침대') + '</b></div>' +
          '<div class="m62-upc-row"><span>차액</span><b>' + m62Num(diff) + '원</b></div>' +
          '<div class="m62-upc-row"><span>보유 → 업그레이드 후</span><b>' + m62Num(G.cash) + '원 → ' + m62Num(Math.round((G.cash - diff) * 100) / 100) + '원</b></div>' +
          '<div class="m62-upc-acts"><button type="button" class="m62-upc-ok" data-m62upconfirm="1">⬆ 업그레이드 (' + m62Num(diff) + '원)</button>' +
          '<button type="button" class="m62-upc-no" data-m62upcancel="1">취소</button></div></div>';
        openModal('⬆ 객실 업그레이드 — 확인', html, function (body) {
          try {
            var ok = body.querySelector('[data-m62upconfirm]');
            if (ok) ok.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              try { closeModal(); } catch (e1) {}
              var r = null; try { r = (window.__HA_M40__ && __HA_M40__.upgrade) ? __HA_M40__.upgrade() : null; } catch (e2) { r = null; }
              if (r) { m62Stat.upgradeConfirms = (m62Stat.upgradeConfirms || 0) + 1; }
              try { m62SyncUi(); } catch (e3) {}
            });
            var no = body.querySelector('[data-m62upcancel]');
            if (no) no.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              m62Stat.upgradeCancels = (m62Stat.upgradeCancels || 0) + 1;
              try { closeModal(); } catch (e1) {}
            });
          } catch (eB) {}
        });
        m62Stat.upgradeConfirmOpened = (m62Stat.upgradeConfirmOpened || 0) + 1;
        return true;
      } catch (e) { return false; }
    }

    /* M6.2.3 [GPT #509 P1②] — 시설(식당 등) 안내 모달: 고스트 겹쳐 놓기 없이 총 설치비 + 조리/서빙 인력 비용을 미리 안내 */
    function m62FacilityGuideInfo(zoneType) {
      var out = { zone: zoneType || 'restaurant', label: '식당', title: '🍽️ 레스토랑', best: false, total: 0, presetName: '레스토랑 세트 6×3',
        staff: [], staffTotal: 0, installTxt: '', staffTxt: '', cash: 0, canAfford: false };
      try {
        out.cash = G ? (G.cash || 0) : 0;
        if (zoneType === 'restaurant') {
          var bs = null; try { bs = (window.__HA_M46__ && __HA_M46__.bestAny) ? __HA_M46__.bestAny('restaurant') : null; } catch (eB) { bs = null; }
          if (bs && bs.quote && typeof bs.quote.total === 'number' && bs.quote.total > 0) { out.best = true; out.total = bs.quote.total; }
          if (!out.total) { try { out.total = (typeof M54 !== 'undefined' && null) ? 0 : 0; } catch (eT) {} }
          if (!out.total) out.total = 4500;   /* M5.2 경제 기준 레스토랑 세트 가격 */
          var chefCost = 190, serverCost = 170;
          try { if (typeof hireCost === 'function') { chefCost = hireCost('chef'); serverCost = hireCost('server'); } } catch (eH) {}
          if (staffCountSafe('chef') >= 1) out.staff.push({ role: 'chef', name: '요리사', cost: 0, have: true });
          else out.staff.push({ role: 'chef', name: '요리사', cost: chefCost, have: false });
          if (staffCountSafe('server') >= 1) out.staff.push({ role: 'server', name: '콩이(서빙)', cost: 0, have: true });
          else out.staff.push({ role: 'server', name: '콩이(서빙)', cost: serverCost, have: false });
        } else {
          var zt = (typeof ZONE_TYPES !== 'undefined') ? ZONE_TYPES[zoneType] : null;
          out.title = zt ? (zt.emoji + ' ' + zt.name) : zoneType;
          out.presetName = zt ? zt.name : zoneType;
          out.total = 0;
        }
      } catch (e0) {}
      for (var i = 0; i < out.staff.length; i++) out.staffTotal += out.staff[i].cost || 0;
      out.grandTotal = out.total + out.staffTotal;
      out.short = Math.max(0, out.grandTotal - out.cash);
      out.canAfford = out.cash >= out.grandTotal;
      out.grandTxt = (out.staff.length ? ('설치 ' + m62Num(out.total) + '원 + 인력 ' + m62Num(out.staffTotal) + '원 = 최소 ' + m62Num(out.grandTotal) + '원') : ('총 설치비 ' + m62Num(out.total) + '원'));
      out.installTxt = '총 설치비 ' + m62Num(out.total) + '원'; 
      if (out.staff.length) {
        var parts = []; for (var j = 0; j < out.staff.length; j++) parts.push(out.staff[j].name + (out.staff[j].have ? ' (이미 있음)' : ' ' + m62Num(out.staff[j].cost) + '원'));
        out.staffTxt = '조리·서빙 인력 ' + parts.join(' · ') + (out.staffTotal ? (' (합계 ' + m62Num(out.staffTotal) + '원)') : ' (추가 비용 0원)');
      }
      return out;
    }
    function staffCountSafe(role) {
      try { if (G && G.staff) { var n = 0; for (var i = 0; i < G.staff.length; i++) if (G.staff[i] && G.staff[i].role === role) n++; return n; } } catch (e) {}
      return 0;
    }
    function m62OpenFacilityGuide(zoneType) {
      try {
        if (typeof openModal !== 'function') return false;
        zoneType = zoneType || 'restaurant';
        var inf = m62FacilityGuideInfo(zoneType);
        try { selected = null; inspectorOpen = false; var ip0 = document.getElementById('inspectPanel'); if (ip0 && ip0.classList) ip0.classList.remove('show'); } catch (eSel) {}
        var html = '<div class="m62-fg">' +
          '<p class="m62-fg-lead">실제 자리에 세트를 놓기 전에 비용을 먼저 확인해요.</p>' +
          '<div class="m62-fg-row"><span>시설</span><b>' + m62Esc(inf.title) + ' · ' + m62Esc(inf.presetName) + '</b></div>' +
          '<div class="m62-fg-row"><span>설치비</span><b>' + m62Esc(inf.installTxt) + '</b></div>' +
          '<div class="m62-fg-row"><span>인력</span><b>' + m62Esc(inf.staffTxt || '추가 인력 없음') + '</b></div>' +
          '<div class="m62-fg-row"><span>총액</span><b>' + m62Esc(inf.grandTxt || inf.installTxt) + '</b></div>' +
          '<div class="m62-fg-row"><span>보유</span><b>' + m62Num(inf.cash) + '원' + (inf.short > 0 ? (' · 부족 ' + m62Num(inf.short) + '원') : '') + '</b></div>' +
          (inf.best ? '' : '<p class="m62-fg-warn">지금은 자동 설치 자리가 부족해요 — 빈 칸을 비우거나 🛠️ 직접 꾸미기로 공간을 먼저 만들어요.</p>') +
          '<div class="m62-fg-acts">' +
          (inf.best ? '<button type="button" class="m62-fg-ok" data-m62fgset="1">🍽️ 세트 놓기</button>' : '') +
          '<button type="button" class="m62-fg-card" data-m62fgfac="1">✨ 새 시설 카드 열기</button>' +
          '<button type="button" class="m62-fg-no" data-m62fgclose="1">닫기</button></div></div>';
        openModal(m62Esc(inf.title) + ' — 식당 짓기 안내', html, function (body) {
          try {
            var setB = body.querySelector('[data-m62fgset]');
            if (setB) setB.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              try { closeModal(); } catch (e1) {}
              try { if (window.__HA_M62__ && __HA_M62__.startFacilitySet) __HA_M62__.startFacilitySet(zoneType); } catch (e2) {}
            });
            var facB = body.querySelector('[data-m62fgfac]');
            if (facB) facB.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              try { closeModal(); } catch (e1) {}
              try { if (window.__HA_M40__ && __HA_M40__.openFacilities) __HA_M40__.openFacilities(); } catch (e2) {}
            });
            var clB = body.querySelector('[data-m62fgclose]');
            if (clB) clB.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              try { closeModal(); } catch (e1) {}
            });
          } catch (eB) {}
        });
        m62Stat.facilityGuides = (m62Stat.facilityGuides || 0) + 1;
        return true;
      } catch (e) { return false; }
    }
    function m62Esc(v) { try { return (typeof esc === 'function') ? esc(v) : String(v == null ? '' : v); } catch (e) { return String(v == null ? '' : v); } }
    function m62StartFacilitySet(zoneType) {
      try {
        var key = (zoneType === 'restaurant') ? 'restaurant' : zoneType;
        if (window.__HA_M46__ && __HA_M46__.startPreset) { __HA_M46__.startPreset(key); return true; }
        if (typeof m43StartPreset === 'function') { m43StartPreset(key); return true; }
      } catch (e) {}
      return false;
    }

    /* ---------------- 11) 호환: 회귀 테스트용 즉시 방 시드(무료 · 옛 1방 스타터와 같은 4×3 최소 객실) ---------------- */
    function m62CompatSeedRoom() {
      try {
        var s = m62Ensure(); if (!s || !G) return null;
        var cash0 = G.cash;
        var capex0 = (G.daily && G.daily.capex) || 0;
        var refunds0 = (G.daily && G.daily.refunds) || 0;
        var tx0 = G.paidTxIds ? G.paidTxIds.length : 0;
        var z = paintZone('room', 2, 3, 5, 5);
        if (!z) return null;
        for (var wx = 1; wx <= 6; wx++) { paintTile(wx, 2, 'wall'); paintTile(wx, 6, 'wall'); }
        for (var wy = 3; wy <= 5; wy++) { paintTile(1, wy, 'wall'); paintTile(6, wy, 'wall'); }
        paintTile(4, 6, 'door');
        var bed = tryPlaceItem('bed_001', 2, 3, 0);
        if (bed) { bed.state = 'ready'; bed.progress = 1; }
        for (var i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i] && G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
        G.cash = cash0;
        if (G.daily) { G.daily.capex = capex0; G.daily.refunds = refunds0; }
        if (G.paidTxIds && G.paidTxIds.length > tx0) G.paidTxIds.length = tx0;
        try { refreshZones(); } catch (eR) {}
        s.firstRoomDone = true; s.firstRoomDoneAt = G.gameTime || 0;
        if (!s.restUntil) s.restUntil = (G.gameTime || 0) + M62_REST_DEFAULT;
        if (!s.restRemainingMs) s.restRemainingMs = M62_REST_DEFAULT * 1000;
        try { G.tutDone = true; } catch (e0) {}
        return { zone: z };
      } catch (e) { return m62CompatSeedRoomPkg(); }
    }
    function m62CompatSeedRoomPkg() {
      try {
        var s = m62Ensure(); if (!s || !G) return null;
        var p = m62PkgPreset('natural');
        var best = null; try { best = m43PresetBestSpot(p); } catch (e) { best = null; }
        if (!best || !best.rect) return null;
        var q = m43PresetQuote(p, best.rect);
        if (!q || !q.ok) return null;
        var cashKeep = G.cash;
        var res = m43ApplyPreset(p, best.rect);
        G.cash = cashKeep;
        if (!res || !res.zone) return null;
        s.firstRoomDone = true; s.firstRoomDoneAt = (G.gameTime || 0);
        if (!s.restUntil) s.restUntil = (G.gameTime || 0) + M62_REST_DEFAULT;
        if (!s.restRemainingMs) s.restRemainingMs = M62_REST_DEFAULT * 1000;
        try { G.tutDone = true; } catch (e0) {}
        return res;
      } catch (e) { return null; }
    }

    /* ---------------- 12) 공개 API ---------------- */
    function m62MissionInfo() {
      var s = m62Ensure();
      var sn = m62SeasonInfo();
      return {
        counterStart: !!(s && s.counterStart),
        firstRoomDone: !!(s && s.firstRoomDone),
        firstRoomDoneAt: s ? (s.firstRoomDoneAt || 0) : 0,
        restUntil: s ? (s.restUntil || 0) : 0,
        restRemainingMs: m62RestRemainMs(),
        restMin: M62_REST_MIN, restMax: M62_REST_MAX, restDefault: M62_REST_DEFAULT,
        restRemain: s && s.firstRoomDone && !s.missionShown ? Math.round(m62RestRemainMs() / 100) / 10 : 0,
        restPending: m62RestPending(),
        shown: !!(s && s.missionShown), done: !!(s && s.missionDone),
        visible: !!(s && s.counterStart && s.firstRoomDone && s.missionShown && !s.missionDone),
        title: s && s.counterStart ? m62MissionTitle(sn) : '',
        season: sn ? sn.key : null, target: M62_MISSION_TARGET,
        progress: s && s.missionShown ? Math.min(M62_MISSION_TARGET, m62MissionProgress()) : 0,
        reward: M62_MISSION_REWARD
      };
    }

    try {
      window.__HA_M62__ = {
        build: 'M6.2.3',
        verifiedFacilities: M62_VERIFIED_FACILITIES.slice(),
        hiddenFacilities: M62_HIDDEN_FACILITIES.slice(),
        packages: function () { return m62Json(M62_PACKAGES); },
        packageOrder: M62_PKG_ORDER.slice(),
        polaroidDefs: function () { return m62Json(M62_POLAROIDS); },
        state: function () { return m62Json(m62Ensure()) || {}; },
        openPackages: function (mode, zoneId) { return m62OpenPackageModal(mode || 'new', zoneId || null); },
        choosePackage: function (key) { return m62BuildPackage(key); },
        buildPackageAt: function (key, rect) { return m62BuildPackage(key, rect); },
        quotePackageAt: function (key, rect) {
          try {
            var P = M62_PACKAGES[key]; if (!P) return { ok: false, reason: 'bad' };
            var p = m62PkgPreset(key); var q = m43PresetQuote(p, rect);
            return q && q.ok ? { ok: true, total: q.total, door: q.door || null } : { ok: false, reason: (q && q.reason) || '자리 없음' };
          } catch (e) { return { ok: false, reason: 'err' }; }
        },
        packagesUsed: function () { return M62_PKG_ORDER.slice(); },
        swapPackage: function (zoneId, key, opts) { return m62SwapPackage(zoneId, key, opts); },
        precheckSwap: function (zoneId, key) {
          try {
            var z = zoneById(zoneId); var P = M62_PACKAGES[key]; if (!z || !P) return { ok: false, reason: 'bad' };
            var rect = { x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 };
            var p = m62PkgPreset(key); p.w = rect.x2 - rect.x1 + 1; p.h = rect.y2 - rect.y1 + 1;
            var layout = m43PresetLayout(p, rect);
            if (!layout || !layout.ok) return { ok: false, reason: (layout && layout.reason) || 'layout' };
            var pre = m62PrecheckSwap(z, layout);
            return { ok: !!pre.ok, door: pre.door || null, reason: pre.reason || '' };
          } catch (e) { return { ok: false, reason: 'err' }; }
        },
        tipInfo: function (zoneId) { return { honeyMult: m62ZoneHoneyMult(zoneId), honeyTipMult: M62_HONEY_TIP_MULT, feverActive: m62FeverActive(), feverMult: M62_FEVER_MULT, mealMinSat: M62_MEAL_MIN_SAT, streakWindow: M62_STREAK_WINDOW }; },
        polaroidDays: function () { var s = m62Ensure(); return s ? m62Json(s.polaroidDays) : {}; },
        itemVisible: function (d) { return m62ItemVisible(d); },
        scanServices: function () { m62ScanGuestServices(); return true; },
        restRemainingMs: m62RestRemainMs,
        restPending: m62RestPending,
        advanceActiveMs: m62AdvanceActiveMs,
        seasonQuestHidden: m62SeasonQuestHidden,
        allFloorZones: function () { return m62AllFloorZones().map(function (z) { return { id: z.id, type: z.type, status: z.status }; }); },
        packageOf: function (zoneId) { var s = m62Ensure(); var k = s && s.pkg ? s.pkg[zoneId] : null; return k && M62_PACKAGES[k] ? { key: k, name: M62_PACKAGES[k].name, emoji: M62_PACKAGES[k].emoji, price: M62_PACKAGES[k].price } : null; },
        compatSeedRoom: m62CompatSeedRoom,
        noteSatisfied: function (kind) { m62NoteSatisfied(kind || 'debug'); return true; },
        svcDone: function (g, src, sat) { return m62SvcDone(g, src, sat); },
        swapQuote: function (zoneId, key) { try { var z = zoneById(zoneId); return m62SwapQuote(z, key); } catch (e) { return { ok: false, reason: 'err' }; } },
        paidBasis: function (zoneId) { try { var z = zoneById(zoneId); var s = m62Ensure(); return z ? m62ZonePaidBasis(z, s && s.pkg ? s.pkg[z.id] : null) : 0; } catch (e) { return 0; } },
        frameGap: function (ms) { return m62ApplyFrameGap(ms); },
        policy: function () { return M62_SWAP_POLICY; },
        closeInstallPanel: function () { m62CloseInstallPanel(); return true; },
        tidyAfterPackage: m62TidyAfterPackage,
        tidyNow: function () { return m62TidyAfterPackage(); },
        tidyMs: function () { return M62_TIDY_MS; },
        upgradeConfirm: m62OpenUpgradeConfirm,
        openFacilityGuide: m62OpenFacilityGuide,
        facilityGuideInfo: m62FacilityGuideInfo,
        startFacilitySet: m62StartFacilitySet,
        ensureFirstRoomEasy: m62EnsureFirstRoomEasy,
        legacyEmptyLanding: function () { try { return window.__HA_M61__ && __HA_M61__.ensureEmptyFirstFloorLanding ? __HA_M61__.ensureEmptyFirstFloorLanding() : null; } catch (e) { return null; } },
        fever: function () { var s = m62Ensure(); return { active: m62FeverActive(), until: s ? s.feverUntil : 0, remain: m62FeverRemain(), count: s ? s.feverCount : 0, streak: s ? s.streak : 0, maxStreak: s ? s.maxStreak : 0, wasOn: s ? !!s.feverWasOn : false, streakNeed: M62_FEVER_STREAK, sec: M62_FEVER_SEC, mult: M62_FEVER_MULT }; },
        regulars: function () { var s = m62Ensure(); return s ? m62Json(s.regulars) : []; },
        regularNow: function () { var s = m62Ensure(); return s ? m62Json(s.regularNow) : {}; },
        lastRegularTip: function () { return m62LastRegularTip ? m62Json(m62LastRegularTip) : null; },
        polaroids: function () { var s = m62Ensure(); return s ? s.polaroids.slice() : []; },
        openAlbum: m62OpenAlbum,
        albumHtml: m62AlbumHtml,
        mission: m62MissionInfo,
        nextGoal: m62NextGoal,
        stats: function () { return m62Json(m62Stat) || {}; },
        _debug: function () { return { active: m62FeverActive(), now: m62Now(), pkgModal: m62PkgModalCtx, stat: m62Stat }; }
      };
      try { if (window.__HA_M613__) window.__HA_M613__.build = M62_BUILD; } catch (eB613) {}
      try { if (window.__HA_M612__) window.__HA_M612__.build = M62_BUILD; } catch (eB612) {}
      try { if (window.__HA_M611__) window.__HA_M611__.build = M62_BUILD; } catch (eB611) {}
      try { if (window.__HA_M61__) window.__HA_M61__.build = M62_BUILD; } catch (eB61) {}
      try { if (window.__HA_M60__) window.__HA_M60__.build = M62_BUILD; } catch (eB60) {}
      try { if (window.__HA_M59__) window.__HA_M59__.build = M62_BUILD; } catch (eB59) {}
      try { if (window.__HA_M51__) window.__HA_M51__.build = M62_BUILD; } catch (eB51) {}
    } catch (eAPI62) {}

    /* 초기화 */
    try { if (typeof window !== 'undefined') window.__HA_M62_QUEST_HIDDEN__ = function () { try { return m62SeasonQuestHidden(); } catch (e) { return false; } }; } catch (eQH) {}
    try {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', m62InitDom); else m62InitDom();
      setTimeout(function () { try { m62InitDom(); m62SyncUi(); } catch (e) {} }, 150);
      setInterval(function () { try { m62SyncUi(); } catch (e) {} }, 120);
    } catch (eInit62) {}
  })();
