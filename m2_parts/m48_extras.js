
  /* ==================================================================
   * M4.9 — 단골 손님 재방문 인사 (뮤즈 #357 ③: '나를 기억한다' 신호 1종)
   *   · 같은 손님 ID(kindId)가 같은 호텔에서 2번째 체크인하면 짧은 말풍선 3종 중 1개
   *   · 호텔(slot)별 방문 횟수는 별도 경량 키(ha_m48_vis_<slotId>)에만 기록
   *     → 호텔 저장(ha_v4_slot_*)은 전혀 건드리지 않는다 (저장 오염 0)
   *   · 문구는 1문장 22자 이내 · 전역 쿨다운(기본 6초) · 손님당 1회
   *   · 체크인 직후 객실 말풍선(2초)이 사라진 뒤 이어서 표시
   * ================================================================== */
  var M48_GREETINGS = [
    '💛 또 왔어요! 지난번 방 좋았어요',
    '😊 단골이에요! 다시 만나 반가워요',
    '🏨 여기 좋아서 또 오고 싶었어요'
  ];
  var M48_VIS_PREFIX = 'ha_m48_vis_';
  var M48_VIS_MAX_KINDS = 24;
  var m48CooldownMs = 6000;
  var m48LastGreetAt = 0;
  var m48LastGreeting = null;
  var m48GreetShown = 0;
  var m48GreetSkippedCooldown = 0;
  var m48MemVisits = {};

  function m48SlotId() {
    try {
      var M = window.__HA_M34__;
      if (M && M.activeSlot) { var s = M.activeSlot(); if (s && s.id) return String(s.id); }
    } catch (e) {}
    return '_default';
  }
  function m48LoadVisits(slotId) {
    slotId = slotId || m48SlotId();
    if (m48MemVisits[slotId]) return m48MemVisits[slotId];
    var rec = null;
    try { var raw = storageGet(M48_VIS_PREFIX + slotId); if (raw) rec = JSON.parse(raw); } catch (e) { rec = null; }
    if (!rec || typeof rec !== 'object' || !rec.c || typeof rec.c !== 'object') rec = { v: 1, c: {}, total: 0 };
    if (typeof rec.total !== 'number') rec.total = 0;
    m48MemVisits[slotId] = rec;
    return rec;
  }
  function m48SaveVisits(slotId, rec) {
    try {
      var keys = Object.keys(rec.c);
      if (keys.length > M48_VIS_MAX_KINDS) {
        keys.sort(function (a, b) { return (rec.c[b] || 0) - (rec.c[a] || 0); });
        var c2 = {};
        for (var i = 0; i < M48_VIS_MAX_KINDS; i++) c2[keys[i]] = rec.c[keys[i]];
        rec.c = c2;
      }
      rec.updatedAt = Date.now();
      rec.pk = (rec.pk || 0) + 1;
      return storageSet(M48_VIS_PREFIX + slotId, JSON.stringify(rec));
    } catch (e) { return false; }
  }
  function m48PickGreeting(kindId, visitNo) {
    var n = M48_GREETINGS.length;
    var idx = (Math.abs(Number(kindId) || 0) * 7 + (Number(visitNo) || 1) * 3) % n;
    return M48_GREETINGS[idx];
  }
  /* 체크인 1회 기록: 2번째 방문부터 인사 예약 (반환: 이번이 재방문이면 true) */
  function m48NoteCheckin(g) {
    if (!g) return false;
    var kindId = (g.kindId !== undefined && g.kindId !== null) ? String(g.kindId) : (g.kind && g.kind.id !== undefined ? String(g.kind.id) : '');
    if (!kindId) return false;
    var slotId = m48SlotId();
    var rec = m48LoadVisits(slotId);
    var prev = Number(rec.c[kindId] || 0);
    var next = Math.min(9999, prev + 1);
    rec.c[kindId] = next;
    rec.total = (rec.total || 0) + 1;
    m48SaveVisits(slotId, rec);
    if (prev < 1) return false;              // 첫 방문은 인사 없음
    if (g._m48Greeted) return false;         // 손님당 1회
    var now = Date.now();
    if (m48CooldownMs > 0 && m48LastGreetAt && (now - m48LastGreetAt) < m48CooldownMs) { m48GreetSkippedCooldown++; return false; }
    m48LastGreetAt = now;
    g._m48Greeted = true;
    g._m48Greet = m48PickGreeting(kindId, next);
    g._m48GreetT = 2.1;                      // 체크인 객실 말풍선(2초) 뒤에 이어서
    m48LastGreeting = { kindId: kindId, visit: next, text: g._m48Greet, at: now, guestId: g.id || null };
    return true;
  }
  /* 프레임 틱: 예약된 인사를 말풍선으로 표시 */
  function m48GreetTick(g, dt) {
    if (!g || !(g._m48GreetT > 0)) return;
    g._m48GreetT -= (dt || 0.016);
    if (g._m48GreetT <= 0) {
      if (g._m48Greet && g.state !== 'toExit') {
        g.bubble = g._m48Greet; g.bubbleT = 3.0;
        m48GreetShown++;
        m48LastGreeting = { kindId: String(g.kindId), visit: Number((m48LoadVisits(m48SlotId()).c[String(g.kindId)] || 0)), text: g._m48Greet, at: Date.now(), guestId: g.id || null, shown: true };
      }
      g._m48Greet = ''; g._m48GreetT = 0;
    }
  }

  /* ---------------- 훅 연결 (m34Hook 체인 래핑) ---------------- */
  (function m48InstallHooks() {
    try {
      var H = window.__HA_M34_H__;
      if (!H) return;
      if (typeof H.checkinDone === 'function') {
        var prevCheckin = H.checkinDone;
        H.checkinDone = function (g) {
          var r = prevCheckin.apply(null, arguments);
          try { m48NoteCheckin(g); } catch (e0) {}
          return r;
        };
      }
      if (typeof H.guestTick === 'function') {
        var prevTick = H.guestTick;
        H.guestTick = function (g, dt) {
          var r = prevTick.apply(null, arguments);
          try { m48GreetTick(g, dt); } catch (e1) {}
          return r;
        };
      }
      if (typeof H.bootAfter === 'function') {
        var prevBoot = H.bootAfter;
        H.bootAfter = function () {
          var r = prevBoot.apply(null, arguments);
          try { if (window.__HA_M46__) window.__HA_M46__.copyVersion = 'M6.5.4'; } catch (e2) {}
          return r;
        };
      }
    } catch (eH48) {}
  })();

  try {
    window.__HA_M48__ = {
      build: 'M6.5.4',
      greetings: M48_GREETINGS.slice(),
      visKey: function (slotId) { return M48_VIS_PREFIX + (slotId || m48SlotId()); },
      slotId: m48SlotId,
      counts: function (slotId) { return JSON.parse(JSON.stringify(m48LoadVisits(slotId || m48SlotId()).c)); },
      visit: function (slotId, kindId) { var c = m48LoadVisits(slotId || m48SlotId()).c; return Number(c[String(kindId)] || 0); },
      resetVisits: function (slotId) {
        slotId = slotId || m48SlotId();
        delete m48MemVisits[slotId];
        try { localStorage.removeItem(M48_VIS_PREFIX + slotId); } catch (e) {}
        return true;
      },
      setCooldown: function (ms) { m48CooldownMs = Math.max(0, Number(ms) || 0); return m48CooldownMs; },
      cooldown: function () { return m48CooldownMs; },
      resetCooldown: function () { m48LastGreetAt = 0; return true; },
      lastGreeting: function () { return m48LastGreeting ? JSON.parse(JSON.stringify(m48LastGreeting)) : null; },
      stats: function () { return { shown: m48GreetShown, skippedCooldown: m48GreetSkippedCooldown }; },
      noteCheckin: m48NoteCheckin,
      tick: m48GreetTick,
      pickGreeting: m48PickGreeting,
      maxLen: function () { var m = 0; for (var i = 0; i < M48_GREETINGS.length; i++) if (M48_GREETINGS[i].length > m) m = M48_GREETINGS[i].length; return m; }
    };
  } catch (eAPI48) {}
  try { if (window.__HA_M46__) window.__HA_M46__.copyVersion = 'M6.5.4'; } catch (eV48) {}
