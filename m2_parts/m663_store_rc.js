/* =========================================================================
 * M6.6.3 — 「나홀로 호텔 키우기」 피클 스토어 출시 RC
 *   1) 1배속 고정 (동명님 #15452)
 *      · 상단 배속 버튼에서 2x/3x 완전 제거 → ⏸ / 1x 만 남김
 *      · 일반 경로(setSpeed · 버튼 클릭 · 저장 로드 복원 등)에서 speed > 1 은 항상 1 로 클램프
 *      · 헤드리스 QA 자동화 전용 헬퍼(window.__HA_QA_SPEED__)로만 2x/3x 시간 가속 가능
 *   2) 돈 모이면 즉시 뜨는 실시간 배너 (동명님 #15444)
 *      · "🎉 OO 지을 수 있어요!" + [바로 가기] + 띵동 SFX
 *      · 방 1~6(400원) · 중앙 복도 연장 · 레스토랑 · 바 · 헬스장 · 4F 댄스홀 · 5F 스카이라운지
 *        · 2F~5F 층 해금(3,000 / 5,000 / 8,000 / 12,000)
 *      · G.m663.notified 로 각 항목 1회 — 리로드·재수집 스팸 0 · 모달/코칭/#toast 와 겹침 0px
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.6.5';
  var M663 = {
    build: B,
    stats: { bannerShows: 0, bannerHides: 0, goClicks: 0, soundPlays: 0, blockedByOverlay: 0, conflictPauses: 0,
      speedClamps: 0, speedClicks: 0, qaSpeedSets: 0, notifiedMarks: 0, crossings: 0, errors: 0 },
    lastBanner: null, lastGo: null, lastSetSpeed: null, lastNotifyLog: [],
    queue: [], current: null, lastCash: null, skipEvalOnce: false, paused: false
  };

  /* =====================================================================
   * 1) 1배속 고정 — 2x/3x 완전 차단 + QA 전용 헬퍼 분리
   * ===================================================================== */
  var QA_SPEED = null; /* QA 자동화 전용 오버라이드 — 일반 유저 경로에서는 절대 설정되지 않는다 */

  function rawSpeed() { try { return (typeof speed === 'number' && isFinite(speed)) ? speed : 1; } catch (e) { return 1; } }
  function setRawSpeed(v) { try { speed = v; } catch (e) {} }
  /* 일반 사용자 경로(버튼·setSpeed·로드 복원)용 클램프: 1 초과는 항상 1 */
  function clampUserSpeed(n) {
    var v = Number(n);
    if (!isFinite(v) || v <= 0) return 0;
    return 1;
  }
  function syncSpeedButtons(v) {
    try {
      var bs = document.querySelectorAll('.speed-group .spd-btn');
      for (var i = 0; i < bs.length; i++) {
        var sp = Number(bs[i].getAttribute('data-spd'));
        if (sp === v) bs[i].classList.add('active'); else bs[i].classList.remove('active');
      }
    } catch (e) {}
  }
  function m663SetSpeed(n) {
    var v = clampUserSpeed(n);
    if (Number(n) > 1) M663.stats.speedClamps++;
    setRawSpeed(v);
    syncSpeedButtons(v);
    M663.lastSetSpeed = { in: n, out: v };
    return v;
  }
  function enforceSpeed() {
    var s = rawSpeed();
    if (!isFinite(s) || s > 1 || s < 0) {
      var v = (s > 1) ? 1 : 0;
      M663.stats.speedClamps++;
      setRawSpeed(v); syncSpeedButtons(v);
    }
    return rawSpeed();
  }
  /* 루프가 쓰는 실제 배속 — QA 오버라이드가 없으면 항상 1 이하 */
  function m663EffSpeed(raw) {
    if (QA_SPEED !== null) return QA_SPEED;
    var v = Number(raw);
    if (!isFinite(v)) return 1;
    if (v > 1) return 1;
    return v < 0 ? 0 : v;
  }
  /* 헤드리스 QA 자동화 전용: window.__HA_QA_SPEED__(3) → 3배속 시간 가속, (null) → 해제 */
  function m663QaSpeed(n) {
    if (arguments.length === 0) return { qa: QA_SPEED, eff: m663EffSpeed(rawSpeed()), speed: rawSpeed(), userSpeed: clampUserSpeed(rawSpeed()) };
    if (n === null || n === undefined || n === false || n === 'off' || n === 'clear') {
      QA_SPEED = null;
      return { qa: null, eff: m663EffSpeed(rawSpeed()) };
    }
    var v = Number(n);
    if (!isFinite(v) || v < 0) v = 0;
    if (v > 3) v = 3;
    QA_SPEED = v; M663.stats.qaSpeedSets++;
    return { qa: QA_SPEED, eff: m663EffSpeed(rawSpeed()) };
  }
  window.__HA_M663_EFF__ = m663EffSpeed;
  window.__HA_QA_SPEED__ = m663QaSpeed;
  window.setSpeed = m663SetSpeed; /* 일반 API — 1 초과는 항상 1 로 클램프 */

  function bindSpeedUi() {
    try {
      var sg = document.querySelector('.speed-group'); if (!sg || sg._m663bound) return;
      sg._m663bound = true;
      sg.addEventListener('click', function (ev) {
        try {
          var t = ev && ev.target; var b = (t && t.closest) ? t.closest('.spd-btn') : null;
          if (!b) return;
          var sp = Number(b.getAttribute('data-spd'));
          M663.stats.speedClicks++;
          var v = clampUserSpeed(sp);
          if (sp > 1) M663.stats.speedClamps++;
          setRawSpeed(v); syncSpeedButtons(v);
        } catch (e) {}
      });
      /* 방어: 실수로 2x/3x 버튼이 다시 붙어도 클릭으로 2배속 진입 불가 */
      var bs = sg.querySelectorAll('.spd-btn');
      for (var i = 0; i < bs.length; i++) {
        var sp0 = Number(bs[i].getAttribute('data-spd'));
        if (sp0 > 1 && bs[i].parentNode) bs[i].parentNode.removeChild(bs[i]);
      }
    } catch (e) {}
  }

  /* ---------- 저장 · 복원 래핑: G.m663(notified) + 저장 배속 복원 클램프 ---------- */
  function norm663(o) {
    var s = { v: 1, notified: {}, speed: 1 };
    if (o && typeof o === 'object') {
      if (o.notified && typeof o.notified === 'object') {
        for (var k in o.notified) if (Object.prototype.hasOwnProperty.call(o.notified, k) && o.notified[k]) s.notified[k] = 1;
      }
      if (typeof o.speed === 'number' && o.speed <= 1 && o.speed >= 0) s.speed = o.speed;
    }
    return s;
  }
  function ensure663() {
    try {
      if (typeof G === 'undefined' || !G) return null;
      if (!G.m663 || typeof G.m663 !== 'object') G.m663 = { v: 1, notified: {}, speed: 1 };
      if (!G.m663.notified || typeof G.m663.notified !== 'object') G.m663.notified = {};
      return G.m663;
    } catch (e) { return null; }
  }
  try {
    var __m663PrevSnap = snapshot;
    snapshot = function () {
      var s = __m663PrevSnap.apply(this, arguments);
      try {
        if (s) {
          var g = ensure663();
          s.m663 = { v: 1, notified: g ? JSON.parse(JSON.stringify(g.notified || {})) : {}, speed: clampUserSpeed(rawSpeed()) };
        }
      } catch (e0) {}
      return s;
    };
    var __m663PrevRestore = restoreSnap;
    restoreSnap = function (snapArg) {
      var ok = __m663PrevRestore.apply(this, arguments);
      try {
        if (ok && typeof G !== 'undefined' && G) {
          G.m663 = norm663(snapArg && snapArg.m663);
          /* 로드 복원 시 저장된 배속이 2x/3x 여도 항상 1 이하로 클램프 */
          var raw = null;
          if (snapArg && typeof snapArg.speed === 'number') raw = snapArg.speed;
          else if (snapArg && snapArg.m663 && typeof snapArg.m663.speed === 'number') raw = snapArg.m663.speed;
          if (raw !== null) {
            if (raw > 1) M663.stats.speedClamps++;
            var v = clampUserSpeed(raw);
            setRawSpeed(v); syncSpeedButtons(v);
          } else { enforceSpeed(); }
          m663ResetRunState(true);
        }
      } catch (e1) { M663.stats.errors++; }
      return ok;
    };
  } catch (eSR) {}

  function m663ResetRunState(skipEval) {
    try { ensure663(); } catch (e) {}
    M663.lastCash = cashNow();
    M663.queue = [];
    M663.current = null;
    M663.paused = false;
    try { var el = document.getElementById(AFF_ID); if (el) { el.classList.remove('show'); el.hidden = true; } } catch (e2) {}
    clearTimeout(M663._hideT);
    M663.skipEvalOnce = !!skipEval;
  }
  /* 새 게임들 → 배너 큐 초기화 · 시작 잔액은 알림 기준으로 삼지 않음 */
  try {
    var __m663NewGosh = newGoshiwonGame;
    newGoshiwonGame = function () { var r = __m663NewGosh.apply(this, arguments); try { m663ResetRunState(true); } catch (e) {} return r; };
    var __m663NewGame = newGame;
    newGame = function () { var r = __m663NewGame.apply(this, arguments); try { m663ResetRunState(true); } catch (e2) {} return r; };
    var __m663NewEmpty = newEmptyGame;
    newEmptyGame = function () { var r = __m663NewEmpty.apply(this, arguments); try { m663ResetRunState(true); } catch (e3) {} return r; };
  } catch (eNG) {}

  /* =====================================================================
   * 2) 돈 모이면 즉시 뜨는 "🎉 OO 지을 수 있어요!" 실시간 배너
   * ===================================================================== */
  var AFF_ID = 'm663Afford';
  var AFF_SHOW_MS = 4600;
  var AFF_GAP_MS = 420;
  var M663_ROOM_MAX = 6;
  var M663_ROOM_COST = 400;
  var M663_FLOOR_COSTS = [0, 3000, 5000, 8000, 12000];
  var M663_FAC = [
    { kind: 'restaurant', floor: 1, cost: 4500, label: '레스토랑', title: '레스토랑 지을 수 있어요!' },
    { kind: 'bar', floor: 1, cost: 8000, label: '바', title: '바 지을 수 있어요!' },
    { kind: 'gym', floor: 2, cost: 15000, label: '헬스장', title: '헬스장 지을 수 있어요!' },
    { kind: 'dancehall', floor: 3, cost: 6000, label: '몽글 댄스홀', title: '댄스홀 지을 수 있어요!' },
    { kind: 'skylounge', floor: 4, cost: 9000, label: '스카이라운지', title: '스카이라운지 지을 수 있어요!' }
  ];

  function cashNow() { try { return (typeof G !== 'undefined' && G && typeof G.cash === 'number') ? G.cash : 0; } catch (e) { return 0; } }
  function floorInfoList() { try { if (window.__HA_M61__ && typeof __HA_M61__.floors === 'function') return __HA_M61__.floors() || []; } catch (e) {} return null; }
  function floorUnlocked(f) {
    var fl = floorInfoList(); if (fl && fl[f]) return !!fl[f].unlocked;
    try { if (window.__HA_M61__ && typeof __HA_M61__.floor === 'function') { var o = __HA_M61__.floor(f); if (o) return !!o.unlocked; } } catch (e) {}
    return f === 0;
  }
  function floorCost(f) {
    try { if (window.__HA_M61__ && typeof __HA_M61__.unlockCost === 'function') { var c = __HA_M61__.unlockCost(f); if (c > 0) return c; } } catch (e) {}
    return M663_FLOOR_COSTS[f] || 0;
  }
  function allZones663() {
    try {
      var M = window.__HA_M61__ && window.__HA_M61__.__M;
      if (M) {
        if (M.zoneAll && typeof M.zoneAll.forEach === 'function') { var out = []; M.zoneAll.forEach(function (z) { if (z) out.push(z); }); return out; }
        if (M.floors) {
          var o2 = [];
          for (var f = 0; f < M.floors.length; f++) { var fl = M.floors[f]; if (fl && fl.zones) for (var i = 0; i < fl.zones.length; i++) if (fl.zones[i]) o2.push(fl.zones[i]); }
          return o2;
        }
      }
    } catch (e) {}
    try { if (typeof G !== 'undefined' && G && G.zones) return G.zones.slice(); } catch (e2) {}
    return [];
  }
  function corridorExtCost() {
    var val = null;
    try {
      if (window.__HA_M63__ && typeof __HA_M63__.corridorExtList === 'function') {
        var l = __HA_M63__.corridorExtList() || [];
        for (var i = 0; i < l.length; i++) {
          var q = l[i]; if (!q || !q.ok) continue;
          if (typeof q.cost === 'number' && (val === null || q.cost < val)) val = q.cost;
        }
      }
    } catch (e) {}
    return val;
  }
  function isNotified(id) { var g = ensure663(); return !!(g && g.notified && g.notified[id]); }
  function markNotified(id) {
    var g = ensure663(); if (!g) return;
    if (!g.notified[id]) { g.notified[id] = 1; M663.stats.notifiedMarks++; }
  }

  /* 핵심 목표 — 아직 미보유/미해금인 "다음" 목표만 */
  function collectTargets() {
    var out = [];
    var zs = allZones663();
    var rooms = 0, types = {};
    for (var i = 0; i < zs.length; i++) {
      var z = zs[i]; if (!z) continue;
      types[z.type] = 1;
      if (z.type === 'room') rooms++;
    }
    /* 방 1~6 — 지금 지을 수 있는 다음 방 1개 (400원 = 가장 저렴한 객실 패키지) */
    if (rooms < M663_ROOM_MAX) {
      var rn = rooms + 1;
      var rid = 'room' + rn;
      if (!isNotified(rid)) out.push({ id: rid, kind: 'room', label: '방 ' + rn, title: '방 ' + rn + ' 지을 수 있어요!', cost: M663_ROOM_COST, floor: 0 });
    }
    /* 중앙 복도 연장 — 현재 층에 연장 후보가 있을 때 (동적 비용) */
    if (!isNotified('corridor_ext')) {
      var cec = corridorExtCost();
      if (cec !== null) out.push({ id: 'corridor_ext', kind: 'corridor_ext', label: '중앙 복도 연장', title: '중앙 복도 연장할 수 있어요!', cost: cec, floor: 0 });
    }
    /* 다음 층 해금 (2F~5F 순차) */
    var nextFloor = -1;
    for (var f = 1; f <= 4; f++) { if (!floorUnlocked(f)) { nextFloor = f; break; } }
    if (nextFloor > 0) {
      var fid = 'floor' + (nextFloor + 1);
      if (!isNotified(fid)) out.push({ id: fid, kind: 'floor', label: (nextFloor + 1) + 'F', title: (nextFloor + 1) + 'F 해금할 수 있어요!', cost: floorCost(nextFloor), floor: nextFloor });
    }
    /* 시설 — 레스토랑 → 바 → 헬스장 → 댄스홀 → 스카이라운지 */
    for (var fi = 0; fi < M663_FAC.length; fi++) {
      var F = M663_FAC[fi];
      if (types[F.kind]) continue;
      if (!floorUnlocked(F.floor)) continue;
      if (F.kind === 'bar' && !types.restaurant) continue;
      var tid = 'fac_' + F.kind;
      if (isNotified(tid)) continue;
      out.push({ id: tid, kind: 'facility', facility: F.kind, label: F.label, title: F.title, cost: F.cost, floor: F.floor });
    }
    return out;
  }

  /* ---------- 배너 DOM ---------- */
  function injectStyle663() {
    try {
      if (document.getElementById('m663Style')) return;
      var st = document.createElement('style'); st.id = 'm663Style';
      st.textContent = '' +
        '.m663-afford{position:absolute;left:50%;top:62px;transform:translateX(-50%) translateY(-4px);z-index:24;display:flex;align-items:center;gap:6px;' +
        'max-width:calc(100% - 104px);box-sizing:border-box;padding:4px 5px 4px 11px;border-radius:999px;' +
        'background:linear-gradient(180deg,#fff8e6,#ffe7bd);border:1.5px solid #f0b14e;' +
        'box-shadow:0 4px 14px rgba(140,80,20,.22), inset 0 1px 0 rgba(255,255,255,.75);' +
        'pointer-events:none;opacity:0;transition:opacity .18s ease, transform .18s ease;white-space:nowrap;}' +
        '.m663-afford.show{opacity:1;transform:translateX(-50%) translateY(0);}' +
        '.m663-afford[hidden]{display:none;}' +
        '.m663-afford .m663-msg{font-size:11px;font-weight:900;color:#6b3d06;letter-spacing:-.01em;overflow:hidden;text-overflow:ellipsis;min-width:0;}' +
        '.m663-afford .m663-go{pointer-events:auto;flex:0 0 auto;border:none;border-radius:999px;min-height:28px;padding:0 10px;font-family:inherit;font-size:10.5px;font-weight:900;color:#fff;' +
        'background:linear-gradient(180deg,#f6a53a,#e8862a);box-shadow:0 2px 0 #b86a16;cursor:pointer;white-space:nowrap;}' +
        '.m663-afford .m663-go:active{transform:scale(.95);}' +
        'body.m663-1x .speed-group{padding:2px 3px;gap:3px;}' +
        'body.m663-1x .speed-group .spd-btn{min-width:36px;min-height:26px;padding:3px 6px;}' +
        '@media (max-height:520px){body.m663-1x .speed-group{padding:1px;gap:2px;}body.m663-1x .speed-group .spd-btn{min-width:26px;min-height:22px;padding:2px 5px;font-size:10px;}}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) {}
  }
  function ensureAfford() {
    try {
      var el = document.getElementById(AFF_ID);
      if (el) return el;
      var vp = document.getElementById('viewport'); if (!vp) return null;
      el = document.createElement('div');
      el.id = AFF_ID; el.className = 'm663-afford'; el.hidden = true;
      el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite');
      el.innerHTML = '<span class="m663-msg"></span><button type="button" class="m663-go" id="m663AffordGo">바로 가기</button>';
      vp.appendChild(el);
      var btn = el.querySelector('.m663-go');
      if (btn) btn.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e) {} try { affordGo(); } catch (e2) {} });
      return el;
    } catch (e) { return null; }
  }
  function bannerBlockedByOverlay() {
    try {
      var sels = ['#modalBg.show', '#m34Intro:not([hidden])', '#itemSheetBg:not([hidden])', '#m34Monthly:not([hidden])', '#m34Idea:not([hidden])',
        '#haDiagModal:not([hidden])', '#m49Opening:not([hidden])', '.sheet-bg:not([hidden])', '#m61FloorModal:not([hidden])',
        '#m664PreviewModal:not([hidden])'];
      for (var i = 0; i < sels.length; i++) { if (document.querySelector(sels[i])) return true; }
      if (window.__HA_M34__ && typeof __HA_M34__.isIntroOpen === 'function' && __HA_M34__.isIntroOpen()) return true;
    } catch (e) {}
    return false;
  }
  /* 배너가 다른 조작 버튼(모달·결정 카드·컨텍스트 바·로드맵 알약 등)을 가리지 않게 충돌 검사 */
  function m663ConflictNode(r) {
    try {
      var nodes = document.querySelectorAll('button, a[href], input, select, textarea, [role="button"], .inspect-panel, .guide-pill, .hire-hint, .m34-ctxbar, .m63-slotbar, .m43-bar, .m52-setbar, .m63-moremenu, .m601-roadmap');
      for (var i = 0; i < nodes.length; i++) {
        var n = nodes[i]; if (!n) continue;
        if (n.closest && n.closest('#m663Afford')) continue;
        if (n.hidden) continue;
        var cs = null; try { cs = getComputedStyle(n); } catch (eCs) { cs = null; }
        if (cs && (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity || '1') < 0.05)) continue;
        var b = n.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue;
        if (b.right <= r.left + 1 || b.left >= r.right - 1 || b.bottom <= r.top + 1 || b.top >= r.bottom - 1) continue;
        return n;
      }
    } catch (e) {}
    return null;
  }
  /* 상단 배치 — HUD·목표 알약·미션 칩·알림 스트립·#toast·리뷰 카드·코칭 카드와 겹침 0px
     · 다른 조작 버튼(모달·결정 카드·컨텍스트 바·로드맵 알약 등)과 겹치면 false → 잠시 숨김(paused) */
  function placeAfford() {
    var el = document.getElementById(AFF_ID); if (!el || el.hidden) return true;
    var vp = document.getElementById('viewport'); if (!vp) return true;
    var vpr = vp.getBoundingClientRect();
    var topPx = 4;
    var ids = ['m62Hud', 'm62GoalChip', 'm66MissionChip', 'alertStrip', 'toast', 'm62ReviewCard', 'm66Coach', 'm66TalentToast'];
    for (var i = 0; i < ids.length; i++) {
      var o = document.getElementById(ids[i]); if (!o || o === el || o.hidden) continue;
      var cs = null; try { cs = getComputedStyle(o); } catch (eCs) {}
      if (cs && (cs.display === 'none' || cs.visibility === 'hidden')) continue;
      if (ids[i] === 'toast' && !o.classList.contains('show')) continue;
      var r = o.getBoundingClientRect();
      if (r.width < 2 || r.height < 2) continue;
      if (r.bottom <= vpr.top || r.top >= vpr.bottom) continue;
      var b = Math.round(r.bottom - vpr.top) + 4;
      if (b > topPx) topPx = b;
    }
    var v = topPx + 'px';
    if (el.style.top !== v) el.style.top = v;
    M663.lastPlaced = { top: topPx, vpTop: Math.round(vpr.top) };
    try {
      var br = el.getBoundingClientRect();
      if (br.width < 2 || br.height < 2) return true;
      var hit = m663ConflictNode(br);
      if (hit) { M663.lastConflict = 'hit:' + (hit.id || hit.className || hit.tagName); return false; }
      M663.lastConflict = null;
    } catch (e2) {}
    return true;
  }
  function pauseBanner(reason) {
    if (M663.paused) return;
    M663.paused = true;
    M663.pauseReason = reason || 'overlay';
    clearTimeout(M663._hideT);
    var el = document.getElementById(AFF_ID);
    if (el) { try { el.classList.remove('show'); } catch (e0) {} el.hidden = true; }
    if (reason === 'conflict') M663.stats.conflictPauses++; else M663.stats.blockedByOverlay++;
  }
  function resumeBanner() {
    var el = document.getElementById(AFF_ID); if (!el) { M663.paused = false; return; }
    el.hidden = false;
    if (!placeAfford()) { el.hidden = true; return; }
    M663.paused = false;
    try { requestAnimationFrame(function () { try { el.classList.add('show'); } catch (e) {} }); } catch (e2) { try { el.classList.add('show'); } catch (e3) {} }
    clearTimeout(M663._hideT);
    M663._hideT = setTimeout(function () { hideBanner(false); }, AFF_SHOW_MS);
  }

  function showBanner(t) {
    var el = ensureAfford(); if (!el) return;
    M663.current = t;
    var msgEl = el.querySelector('.m663-msg');
    if (msgEl) msgEl.textContent = '🎉 ' + t.title;
    el.setAttribute('data-target', t.id);
    el.hidden = false;
    if (!placeAfford()) {
      try { el.classList.remove('show'); } catch (e0) {}
      el.hidden = true;
      M663.paused = true; M663.pauseReason = 'conflict'; M663.stats.conflictPauses++;
    }
    try { if (!M663.paused) requestAnimationFrame(function () { try { if (M663.current && !M663.paused) el.classList.add('show'); } catch (e) {} }); } catch (e2) { try { if (!M663.paused) el.classList.add('show'); } catch (e3) {} }
    M663.stats.bannerShows++;
    M663.lastBanner = { id: t.id, title: t.title, cost: t.cost, kind: t.kind, at: Date.now() };
    try {
      if (typeof AudioFX !== 'undefined' && AudioFX.play) {
        AudioFX.play('ding'); M663.stats.soundPlays++;
        try { if (AudioFX.state) { var _stA = AudioFX.state(); var _ls = _stA && ((_stA.stats && _stA.stats.last) || _stA.last); if (_ls) M663.lastSound = _ls; } } catch (eAS) {}
      }
    } catch (eA) {}
    clearTimeout(M663._hideT);
    M663._hideT = setTimeout(function () { hideBanner(false); }, AFF_SHOW_MS);
  }
  function hideBanner(immediate) {
    clearTimeout(M663._hideT);
    M663.paused = false;
    var el = document.getElementById(AFF_ID);
    if (!el || el.hidden) { M663.current = null; if (immediate) setTimeout(function () { try { pumpBanner(); } catch (e0) {} }, 0); return; }
    try { el.classList.remove('show'); } catch (e) {}
    M663.stats.bannerHides++;
    M663.current = null;
    if (immediate) {
      el.hidden = true;
      setTimeout(function () { try { pumpBanner(); } catch (e1) {} }, 0);
      return;
    }
    setTimeout(function () {
      try { if (!M663.current) el.hidden = true; } catch (e) {}
      setTimeout(function () { try { pumpBanner(); } catch (e2) {} }, AFF_GAP_MS);
    }, 200);
  }
  function pumpBanner() {
    if (M663.current) return;
    if (!M663.queue.length) return;
    if (bannerBlockedByOverlay()) { M663.stats.blockedByOverlay++; return; }
    var t = M663.queue.shift();
    showBanner(t);
  }
  function enqueueBanner(t) {
    if (!t || isNotified(t.id)) return false;
    markNotified(t.id);
    var copy = JSON.parse(JSON.stringify(t));
    copy.at = Date.now();
    M663.queue.push(copy);
    M663.lastNotifyLog.push({ id: copy.id, cost: copy.cost, at: copy.at });
    if (M663.lastNotifyLog.length > 30) M663.lastNotifyLog.shift();
    try { if (typeof saveState === 'function') saveState(true); } catch (e) {}
    pumpBanner();
    return true;
  }

  function evaluateCash(cur) {
    if (typeof G === 'undefined' || !G) return [];
    if (M663._evalBusy) return [];
    M663._evalBusy = true;
    try {
      var targets = collectTargets();
      var hit = [];
      for (var i = 0; i < targets.length; i++) {
        var t = targets[i];
        if (isNotified(t.id)) continue;
        if (t.cost > 0 && cur + 0.0001 >= t.cost) hit.push(t);
      }
      for (var j = 0; j < hit.length; j++) enqueueBanner(hit[j]);
      if (hit.length) M663.stats.crossings++;
      return hit;
    } catch (e) { M663.stats.errors++; return []; }
    finally { M663._evalBusy = false; }
  }

  /* ---------- [바로 가기] — 해당 층 이동 또는 [시설]/[+ 방] 열기 (돈 소비 없음) ---------- */
  function activeSlots663() { try { if (window.__HA_M63__ && typeof __HA_M63__.slots === 'function') return __HA_M63__.slots(true) || []; } catch (e) {} return []; }
  function findSlotByKind(kind) {
    var ss = activeSlots663(); var best = null;
    for (var i = 0; i < ss.length; i++) {
      var s = ss[i]; if (!s || s.planned || s.kind !== kind) continue;
      if (s.state === 'ready') return s;
      if (!best) best = s;
    }
    return best;
  }
  function switchFloor663(f) {
    try { if (window.__HA_M61__ && typeof __HA_M61__.active === 'function' && __HA_M61__.active() === f) return true; } catch (e0) {}
    try { if (window.__HA_M61__ && typeof __HA_M61__.switchFloor === 'function') { __HA_M61__.switchFloor(f); return true; } } catch (e1) {}
    return false;
  }
  function affordGo() {
    var t = M663.current; if (!t) return null;
    M663.stats.goClicks++;
    var res = { id: t.id, kind: t.kind, ok: false, action: '' };
    try {
      if (t.kind === 'floor') {
        res.action = 'floorCard';
        try { if (window.__HA_M61__ && typeof __HA_M61__.switchFloor === 'function') __HA_M61__.switchFloor(t.floor); } catch (eF) {}
        res.ok = true;
      } else if (t.kind === 'facility') {
        res.action = 'facilitySlot';
        switchFloor663(t.floor);
        var sf = findSlotByKind(t.facility);
        if (sf && window.__HA_M63__ && typeof __HA_M63__.openSlotCard === 'function') { __HA_M63__.openSlotCard(sf.id); res.ok = true; res.slot = sf.id; }
        if (!res.ok) {
          try { if (window.__HA_M63__ && typeof __HA_M63__.openFacilityChooser === 'function') { __HA_M63__.openFacilityChooser(); res.ok = true; res.action = 'facilityChooser'; } } catch (eC) {}
        }
      } else if (t.kind === 'room') {
        res.action = 'roomSlot';
        var sr = findSlotByKind('room');
        if (sr && window.__HA_M63__ && typeof __HA_M63__.openSlotCard === 'function') { __HA_M63__.openSlotCard(sr.id); res.ok = true; res.slot = sr.id; }
        if (!res.ok) {
          try { switchFloor663(0); sr = findSlotByKind('room'); if (sr && window.__HA_M63__ && typeof __HA_M63__.openSlotCard === 'function') { __HA_M63__.openSlotCard(sr.id); res.ok = true; res.slot = sr.id; } } catch (eR) {}
        }
        if (!res.ok) { try { if (typeof showToast === 'function') showToast('🛏️ 방 자리가 없어요 — 복도를 먼저 늘려 주세요'); } catch (eT) {} }
      } else if (t.kind === 'corridor_ext') {
        res.action = 'corridorExtSlot';
        var se = findSlotByKind('corridor_ext');
        if (se && window.__HA_M63__ && typeof __HA_M63__.openSlotCard === 'function') { __HA_M63__.openSlotCard(se.id); res.ok = true; res.slot = se.id; }
        if (!res.ok) {
          try { switchFloor663(0); se = findSlotByKind('corridor_ext'); if (se && window.__HA_M63__ && typeof __HA_M63__.openSlotCard === 'function') { __HA_M63__.openSlotCard(se.id); res.ok = true; res.slot = se.id; } } catch (eE) {}
        }
        if (!res.ok) { try { if (typeof showToast === 'function') showToast('🚪 지금은 복도를 늘릴 자리가 없어요'); } catch (eT2) {} }
      }
    } catch (e) { M663.stats.errors++; }
    M663.lastGo = { id: t.id, at: Date.now(), ok: res.ok, action: res.action, slot: res.slot || null };
    hideBanner(true);
    return res;
  }

  function stateSig663() {
    try {
      var M = window.__HA_M61__ && window.__HA_M61__.__M;
      var zc = -1;
      if (M && M.zoneAll) {
        if (typeof M.zoneAll.size === 'number') zc = M.zoneAll.size;
        else if (typeof M.zoneAll.forEach === 'function') { zc = 0; M.zoneAll.forEach(function () { zc++; }); }
      }
      var fl = floorInfoList() || [];
      var ub = 0; for (var i = 0; i < fl.length; i++) if (fl[i] && fl[i].unlocked) ub |= (1 << i);
      return zc + '|' + ub;
    } catch (e) { return 'x'; }
  }

  /* ---------- 틱 (250ms) ---------- */
  function tick663() {
    try {
      if (document.hidden) return;
      enforceSpeed();
      var cur = cashNow();
      var sig = stateSig663();
      if (M663.lastCash === null) M663.lastCash = cur;
      if (M663.skipEvalOnce) { M663.skipEvalOnce = false; M663.lastCash = cur; M663.lastSig = sig; }
      else if (cur !== M663.lastCash || sig !== M663.lastSig) {
        M663.lastCash = cur; M663.lastSig = sig;
        evaluateCash(cur);
      }
      /* 모달·인트로 등 오버레이나 다른 버튼과 겹치면 배너를 잠시 숨기고(타이머 정지), 해소되면 이어서 표시 */
      if (M663.current) {
        if (bannerBlockedByOverlay()) {
          pauseBanner('overlay');
        } else if (M663.paused) {
          resumeBanner();
        } else if (!placeAfford()) {
          pauseBanner('conflict');
        }
      }
      if (!M663.current && M663.queue.length && !bannerBlockedByOverlay()) pumpBanner();
    } catch (e) { M663.stats.errors++; }
  }

  function recheckAfford() {
    if (!M663.current) return;
    if (bannerBlockedByOverlay()) { pauseBanner('overlay'); return; }
    if (M663.paused) return;
    if (!placeAfford()) pauseBanner('conflict');
  }
  function bindObservers663() {
    try {
      var t = document.getElementById('toast');
      if (t && typeof MutationObserver !== 'undefined' && !bindObservers663._tmo) {
        var mo = new MutationObserver(function () { try { recheckAfford(); } catch (e) {} try { requestAnimationFrame(function () { try { recheckAfford(); } catch (e2) {} }); } catch (eR) {} });
        mo.observe(t, { attributes: true, attributeFilter: ['class', 'style'], childList: true, subtree: true, characterData: true });
        bindObservers663._tmo = mo;
      }
      ['m62Hud', 'm66Coach', 'm62ReviewCard', 'm66MissionChip'].forEach(function (id) {
        var e = document.getElementById(id); if (!e || typeof MutationObserver === 'undefined') return;
        try {
          var m2 = new MutationObserver(function () { try { recheckAfford(); } catch (e2) {} });
          m2.observe(e, { attributes: true, attributeFilter: ['class', 'style', 'hidden'], childList: true, subtree: true });
        } catch (e3) {}
      });
    } catch (e0) {}
  }

  /* ---------- 부트 ---------- */
  function boot663() {
    try { injectStyle663(); } catch (e0) {}
    try { document.body.classList.add('m663-1x'); } catch (e1) {}
    try {
      /* 2x/3x 버튼은 빌드 단계에서 HTML 자체에서 제거됨 — 혹시 남아 있으면 DOM 에서도 제거 */
      var bs = document.querySelectorAll('.speed-group .spd-btn');
      for (var i = bs.length - 1; i >= 0; i--) {
        if (Number(bs[i].getAttribute('data-spd')) > 1 && bs[i].parentNode) bs[i].parentNode.removeChild(bs[i]);
      }
    } catch (e2) {}
    try { bindSpeedUi(); } catch (e3) {}
    try { enforceSpeed(); syncSpeedButtons(rawSpeed()); } catch (e4) {}
    try { ensureAfford(); } catch (e5) {}
    try { bindObservers663(); } catch (e6) {}
    try { ensure663(); } catch (e7) {}
    try { M663.lastCash = cashNow(); M663.skipEvalOnce = true; } catch (e8) {}
    try { setInterval(tick663, 250); } catch (e9) {}
  }
  try { if (document.readyState !== 'loading') setTimeout(boot663, 230); else document.addEventListener('DOMContentLoaded', function () { setTimeout(boot663, 230); }); } catch (eB) {}

  /* __HA.setSpeed 일반 API 부착 (window.__HA 는 이 스크립트 뒤에 만들어진다) */
  try {
    var _attachHa = setInterval(function () {
      try {
        if (window.__HA && typeof window.__HA === 'object' && window.__HA.setSpeed !== m663SetSpeed) {
          window.__HA.setSpeed = m663SetSpeed;
          clearInterval(_attachHa);
        }
      } catch (e) {}
    }, 120);
  } catch (eAtt) {}

  /* =====================================================================
   * 3) 공개 API
   * ===================================================================== */
  window.__HA_M663__ = {
    build: B,
    stats: function () { return JSON.parse(JSON.stringify(M663.stats)); },
    resetStats: function () { for (var k in M663.stats) M663.stats[k] = 0; M663.lastBanner = null; M663.lastGo = null; M663.lastNotifyLog = []; return true; },
    speed: rawSpeed,
    effSpeed: function () { return m663EffSpeed(rawSpeed()); },
    setSpeed: m663SetSpeed,
    enforceSpeed: enforceSpeed,
    qaSpeed: m663QaSpeed,
    targets: function () { return JSON.parse(JSON.stringify(collectTargets())); },
    notified: function () { var g = ensure663(); return g ? JSON.parse(JSON.stringify(g.notified || {})) : {}; },
    queue: function () { return M663.queue.length; },
    current: function () { return M663.current ? JSON.parse(JSON.stringify(M663.current)) : null; },
    lastBanner: function () { return M663.lastBanner ? JSON.parse(JSON.stringify(M663.lastBanner)) : null; },
    lastGo: function () { return M663.lastGo ? JSON.parse(JSON.stringify(M663.lastGo)) : null; },
    lastPlaced: function () { return M663.lastPlaced ? JSON.parse(JSON.stringify(M663.lastPlaced)) : null; },
    lastConflict: function () { return M663.lastConflict || null; },
    lastSound: function () { return M663.lastSound ? JSON.parse(JSON.stringify(M663.lastSound)) : null; },
    notifyLog: function () { return JSON.parse(JSON.stringify(M663.lastNotifyLog)); },
    evaluate: function () { return evaluateCash(cashNow()).map(function (t) { return t.id; }); },
    dismiss: function () { hideBanner(true); return true; },
    resetRun: function () { m663ResetRunState(true); return true; },
    place: placeAfford,
    blocked: bannerBlockedByOverlay,
    _M: M663
  };
})();
