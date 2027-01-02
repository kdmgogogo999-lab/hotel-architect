/* =========================================================================
 * M6.7.15 — ♨️ 귀여운 3D 스파 테라피스트 (스파 전담 동물 수인 직원 · 크림 카피바라)
 *   · M6.7.15 [기획 #20808 "근데 스파는 직원없어?" · #20824 "응 넣어줘 귀여운애로3d로 모션자연스러운애로 해줘"]
 *   · 역할 등록(ROLE_INFO/M655_*)은 m64_quests_and_topfloors.js · 프레임 아틀라스는 m6715_spa_therapist.webp
 *   · 걷기 2프레임 + 스파 케어 6프레임(수건·대야 건네기) · 서기 1프레임 × 8방향
 *   · 손님이 스파 이용을 마치면: 수익 +20% · 만족도 소폭(+4) · 가장 가까운 테라피스트가
 *      살금살금 다가가 케어 모션 + 은은한 스팀/하트 이펙트를 보여주고 자기 자리로 돌아온다.
 *   · 문 없는 미완성 구역(기존 세이브) 자동 출입문 복구: repairDoorlessAll (모든 층 · 1회 부팅 점검)
 *   · 새 저장 키 0 · 브라우저 저장소 미사용 · city_v2 무접촉
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  var ROLE = 'spatherapist';
  var B = 'M6.7.15';
  var SEL = Math.sin(42 * Math.PI / 180);
  var M = window.__HA_M6715__ = window.__HA_M6715__ || {};
  M.build = B;
  M.role = ROLE;
  M.stats = M.stats || { careStarts: 0, careDone: 0, bonusPays: 0, bonusTotal: 0, repairs: 0, repairRuns: 0, errors: 0 };
  var ST = M.stats;
  M.care = M.care || {};
  M.lastBonus = null;
  M.lastCare = null;
  M.lastRepair = null;
  M.frames = {};
  M.fxFrames = 0;

  function gNow() { try { return (typeof G !== 'undefined' && G) ? G : null; } catch (e) { return null; } }
  function m61() { try { return window.__HA_M61__ ? window.__HA_M61__ : null; } catch (e) { return null; } }
  function toast(msg) { try { if (typeof showToast === 'function') showToast(msg); else if (typeof toast === 'function') toast(msg); } catch (e) {} }
  function key2(x, y) { return x + ',' + y; }
  function r1(n) { return Math.round(n * 100) / 100; }
  function floorOfZone(z) { return (z && typeof z.floorId === 'number') ? (z.floorId | 0) : 0; }
  function floorOfStaff(s) { return (s && typeof s.floor === 'number') ? (s.floor | 0) : 0; }
  function tilesOf(f) { try { var m = m61(); var fl = m && m.__M && m.__M.floors && m.__M.floors[f]; return fl ? fl.tiles : null; } catch (e) { return null; } }
  function staffList() { var g = gNow(); return (g && g.staff) ? g.staff : []; }
  function staffById(id) { var l = staffList(); for (var i = 0; i < l.length; i++) if (l[i] && l[i].id === id) return l[i]; return null; }
  function therapists(floor) {
    var out = [], l = staffList();
    for (var i = 0; i < l.length; i++) {
      var s = l[i]; if (!s || s.role !== ROLE) continue;
      if (floor !== undefined && floor !== null && floorOfStaff(s) !== (floor | 0)) continue;
      out.push(s);
    }
    return out;
  }
  function allZones() {
    var out = [], m = m61();
    try {
      if (m && m.__M && m.__M.floors) {
        for (var f = 0; f < 5; f++) {
          var fl = m.__M.floors[f]; if (!fl || !fl.zones) continue;
          for (var i = 0; i < fl.zones.length; i++) if (fl.zones[i]) out.push(fl.zones[i]);
        }
        return out;
      }
    } catch (e) {}
    var g = gNow(); if (g && g.zones) for (var j = 0; j < g.zones.length; j++) out.push(g.zones[j]);
    return out;
  }
  function spaZones() { var zs = allZones(), out = []; for (var i = 0; i < zs.length; i++) if (zs[i].type === 'spa') out.push(zs[i]); return out; }
  function validSpaZones() { var zs = spaZones(), out = []; for (var i = 0; i < zs.length; i++) if (zs[i].status === 'valid') out.push(zs[i]); return out; }

  /* ---------- 스프라이트 방향(8방향) — m3_view CHAR_DIR_VEC 와 같은 식 ---------- */
  var DIRV = [];
  (function () { for (var d = 0; d < 8; d++) { var a = d * Math.PI / 4; var vx = Math.sin(a) - Math.cos(a), vy = (Math.sin(a) + Math.cos(a)) * SEL; var l = Math.hypot(vx, vy) || 1; DIRV.push({ x: vx / l, y: vy / l }); } })();
  function faceDirTo(fromX, fromY, toX, toY) {
    try {
      var dx = (toX - fromX), dz = (toY - fromY);
      var sx = dx - dz, sy = (dx + dz) * SEL;
      var l = Math.hypot(sx, sy); if (l < 1e-6) return null;
      var ux = sx / l, uy = sy / l, best = 0, bs = -2;
      for (var d = 0; d < 8; d++) { var sc = DIRV[d].x * ux + DIRV[d].y * uy; if (sc > bs) { bs = sc; best = d; } }
      return best;
    } catch (e) { return null; }
  }

  /* ---------- 케어 스팟(손님 옆 빈 칸 · canWalkAt 통과) + 경로 ---------- */
  function walkAt(f, x, y) { try { var m = m61(); return !!(m && m.canWalkAt && m.canWalkAt(f, x, y, null)); } catch (e) { return false; } }
  function floorPath(f, sx, sy, tx, ty) {
    try {
      var m = m61(); if (!m || !m.path) return null;
      var p = m.path(f, sx, sy, f, tx, ty, null);
      if (!p) return null;
      var out = [];
      for (var i = 0; i < p.length; i++) {
        if (!p[i]) continue;
        if (p[i].x === sx && p[i].y === sy) continue;
        out.push({ x: p[i].x, y: p[i].y });
      }
      return out;
    } catch (e) { return null; }
  }
  function findCareSpot(z, g, s) {
    var f = floorOfZone(z), gx = Math.round(g.x), gy = Math.round(g.y);
    var cands = [[gx + 1, gy], [gx - 1, gy], [gx, gy + 1], [gx, gy - 1], [gx + 1, gy + 1], [gx - 1, gy - 1], [gx + 1, gy - 1], [gx - 1, gy + 1]];
    var sx = Math.round(s.x), sy = Math.round(s.y);
    var best = null, bestScore = 1e9;
    for (var i = 0; i < cands.length; i++) {
      var cx = cands[i][0], cy = cands[i][1];
      if (cx < z.x1 || cx > z.x2 || cy < z.y1 || cy > z.y2) continue;
      if (cx === gx && cy === gy) continue;
      if (!walkAt(f, cx, cy)) continue;
      var p = floorPath(f, sx, sy, cx, cy);
      if (p === null) continue;
      var sc = p.length + (i < 4 ? 0 : 3);
      if (sc < bestScore && p.length <= 6) { bestScore = sc; best = { x: cx, y: cy, path: p }; }
    }
    return best;
  }

  /* ---------- 케어 시작 ---------- */
  function startCare(z, g, s) {
    try {
      if (!z || !s) return null;
      if (M.care[s.id]) return M.care[s.id];
      var f = floorOfZone(z);
      var home = { x: s.x, y: s.y };
      var spot = g ? findCareSpot(z, g, s) : null;
      var rec = { sid: s.id, zid: z.id, gid: g ? g.id : null, f: f, age: 0, phase: 'care', t: 0, dur: 2.4,
        home: home, spot: spot ? { x: spot.x, y: spot.y } : { x: home.x, y: home.y }, path: [],
        faceDir: g ? faceDirTo(s.x, s.y, g.x, g.y) : null, t0: Date.now() };
      if (spot && spot.path && spot.path.length) {
        rec.phase = 'to';
        s.path = spot.path.slice();
        s.state = 'idle';
      }
      M.care[s.id] = rec;
      ST.careStarts++;
      M.lastCare = { at: Date.now(), sid: s.id, zid: z.id, gid: rec.gid, phase: rec.phase, spot: rec.spot, home: rec.home };
      return rec;
    } catch (e) { ST.errors++; return null; }
  }
  function endCare(id, s) {
    var rec = M.care[id]; if (!rec) return;
    try {
      if (s) { s.path = []; s.x = rec.home.x; s.y = rec.home.y; s.jobId = null; s.state = 'idle'; }
    } catch (e) {}
    delete M.care[id];
    ST.careDone++;
  }
  function tickCare(dt) {
    var g = gNow(); if (!g) return;
    var ids = Object.keys(M.care);
    for (var i = 0; i < ids.length; i++) {
      var rec = M.care[ids[i]]; if (!rec) continue;
      var s = staffById(ids[i]);
      if (!s) { delete M.care[ids[i]]; continue; }
      rec.age += dt;
      if (rec.age > 12) { endCare(ids[i], s); continue; }
      if (rec.phase === 'to') {
        if (s.path && s.path.length) moveEntity(s, dt, 2.6);
        if (!s.path || !s.path.length) { rec.phase = 'care'; rec.t = 0; s.x = rec.spot.x; s.y = rec.spot.y; }
      } else if (rec.phase === 'care') {
        rec.t += dt;
        if (rec.t >= rec.dur) {
          var f = rec.f, sx = Math.round(s.x), sy = Math.round(s.y), hx = Math.round(rec.home.x), hy = Math.round(rec.home.y);
          var back = floorPath(f, sx, sy, hx, hy);
          if (back && back.length) { rec.phase = 'back'; s.path = back.slice(); }
          else if (back && back.length === 0) { endCare(ids[i], s); }
          else { endCare(ids[i], s); }
        }
      } else if (rec.phase === 'back') {
        if (s.path && s.path.length) moveEntity(s, dt, 2.6);
        if (!s.path || !s.path.length) { s.x = rec.home.x; s.y = rec.home.y; endCare(ids[i], s); }
      }
    }
  }

  /* ---------- 스파 이용 완료 훅: +20% 수익 · 만족도 +4 · 케어 모션 ---------- */
  function pickTherapist(f, g) {
    var list = therapists(f);
    if (!list.length) return null;
    /* 노는(케어 중 아닌) 테라피스트 우선 · 손님과 가까운 순 · 모두 케어 중이면 가장 가까운 직원이 보너스만 챙긴다 */
    var best = null, bs = 1e9, any = null, as = 1e9;
    for (var i = 0; i < list.length; i++) {
      var s = list[i];
      var d = g ? (Math.abs(s.x - g.x) + Math.abs(s.y - g.y)) : 0;
      if (d < as) { as = d; any = s; }
      if (M.care[s.id]) continue;
      if (d < bs) { bs = d; best = s; }
    }
    return best || any;
  }
  function onSpaTherapistUse(g, z, inst, fee) {
    try {
      if (!z || z.type !== 'spa') return false;
      var f = floorOfZone(z);
      var th = pickTherapist(f, g);
      if (!th) return false;
      if (z.status !== 'valid') return false;
      var bonus = Math.max(1, Math.round((Number(fee) || 0) * 0.20));
      if (typeof addRevenue === 'function') addRevenue('spa', bonus);
      else { var G0 = gNow(); if (G0) { G0.cash += bonus; if (G0.daily && G0.daily.rev) G0.daily.rev.spa = (G0.daily.rev.spa || 0) + bonus; if (G0.stats) G0.stats.totalRevenue = (G0.stats.totalRevenue || 0) + bonus; } }
      if (g) {
        g.satisfaction = Math.min(100, (g.satisfaction || 0) + 4);
        g.paid = (g.paid || 0) + bonus;
        try { if (typeof addFloat === 'function') addFloat((g.x + 0.5) * TILE, g.y * TILE, '♨️ 스파 테라피스트 케어 +' + bonus + '원', '#2f9e7f'); } catch (eF) {}
      }
      ST.bonusPays++; ST.bonusTotal += bonus;
      M.lastBonus = { at: Date.now(), type: 'spa', role: ROLE, fee: Number(fee) || 0, bonus: bonus, sat: 4, gid: g ? g.id : null, sid: th.id };
      try { if (window.__HA_M64__ && typeof __HA_M64__.pushEmote === 'function') __HA_M64__.pushEmote('staff', th.id, '💖', 1.8); } catch (eE) {}
      startCare(z, g, th);
      /* 스파 청결 유지(상주 효과 · 과하지 않게 소폭) */
      try { if (typeof z.clean === 'number') z.clean = Math.min(100, z.clean + 2); } catch (eC) {}
      return true;
    } catch (e) { ST.errors++; return false; }
  }
  /* __HA_M64__.onServiceUse 래핑 — build_m3 가 스파 이용 완료 시 호출한다 */
  function hookServiceUse() {
    try {
      var api = window.__HA_M64__; if (!api || api.__m6715Hooked) return false;
      var orig = api.onServiceUse;
      if (typeof orig !== 'function') return false;
      api.onServiceUse = function (g, z, inst, fee) {
        try { orig.apply(this, arguments); } catch (e0) { ST.errors++; }
        try { onSpaTherapistUse(g, z, inst, fee); } catch (e1) { ST.errors++; }
      };
      api.__m6715Hooked = true;
      return true;
    } catch (e) { ST.errors++; return false; }
  }

  /* ---------- 뷰 프레임 훅 (m3_view 가 블릿 직전에 호출) ---------- */
  function frameFor(o, t) {
    try {
      if (!o || o.kind !== 'staff' || o.role !== ROLE) return null;
      var dir = o.dir | 0; if (dir < 0 || dir > 7) dir = 0;
      var rec = M.care[o.id];
      var k;
      if (rec && rec.phase === 'care') {
        var fi = Math.floor((rec.t / rec.dur) * 6); if (fi < 0) fi = 0; if (fi > 5) fi = 5;
        var fd = (typeof rec.faceDir === 'number') ? rec.faceDir : dir;
        k = 'spt:' + fd + ':c' + fi;
      } else if (o.moving) {
        var ph = (typeof o.phase === 'number') ? o.phase : (t * 8);
        var wi = Math.abs(Math.floor(ph / 1.55)) % 2;
        k = 'spt:' + dir + ':w' + wi;
      } else {
        k = 'spt:' + dir;
      }
      M.frames[k] = (M.frames[k] || 0) + 1;
      return k;
    } catch (e) { ST.errors++; return null; }
  }
  window.__HA_M6715_FRAME__ = frameFor;

  /* ---------- 은은한 스팀/하트 이펙트 (m3_view → __HA_M51_DRAW__.char 래핑) ---------- */
  function drawSpaFx(a) {
    try {
      var o = a.o, ctx = a.ctx, ppu = a.cam.ppu, t = a.t || 0, sx = a.sx, sy = a.sy;
      if (!ctx || !ppu) return;
      var rec = M.care[o.id];
      M.fxFrames++;
      var active = !!(rec && rec.phase === 'care');
      /* 케어 중: 부드러운 스팀 3줄 + 하트 1개 · 평소: 아주 옅은 스팀 1줄 */
      var n = active ? 3 : 1;
      ctx.save();
      for (var i = 0; i < n; i++) {
        var ph = (t * 0.55 + i * 0.33) % 1;
        var px = sx + (Math.sin(t * 1.7 + i * 2.1) * 0.10 + (i - 1) * 0.10) * ppu;
        var py = sy - (0.56 + ph * 0.42) * ppu;
        var rad = (0.050 + 0.060 * ph) * ppu;
        ctx.globalAlpha = (1 - ph) * (active ? 0.42 : 0.20);
        ctx.fillStyle = '#ffffff';
        ctx.beginPath(); ctx.arc(px, py, rad, 0, Math.PI * 2); ctx.fill();
      }
      if (active) {
        var hp = (t * 0.75) % 1;
        ctx.globalAlpha = (1 - hp) * 0.9;
        ctx.font = Math.round(0.20 * ppu) + 'px serif';
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('💗', sx + Math.sin(t * 2.2) * 0.16 * ppu, sy - (0.72 + hp * 0.45) * ppu);
      }
      ctx.restore();
    } catch (e) { ST.errors++; }
  }
  function hookDraw() {
    try {
      var D = window.__HA_M51_DRAW__;
      if (!D || typeof D.char !== 'function' || D.__m6715Char) return false;
      var orig = D.char;
      D.char = function (a) {
        var r;
        try { r = orig.apply(this, arguments); } catch (e0) {}
        try { if (a && a.o && a.o.kind === 'staff' && a.o.role === ROLE) drawSpaFx(a); } catch (e1) { ST.errors++; }
        return r;
      };
      D.__m6715Char = true;
      return true;
    } catch (e) { return false; }
  }

  /* ---------- 문 없는 구역 자동 출입문 복구 (모든 층) ---------- */
  function zoneDoorCount(z) {
    var n = 0; var g = gNow(); if (!g || !g.tiles) return n;
    for (var y = z.y1 - 1; y <= z.y2 + 1; y++) for (var x = z.x1 - 1; x <= z.x2 + 1; x++) {
      if (x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2) continue;
      if (x < 0 || y < 0 || x >= g.cols || y >= g.rows) continue;
      var t = g.tiles[y] && g.tiles[y][x];
      if (t && t.door) n++;
    }
    return n;
  }
  function countDoorsAll() {
    var n = 0, m = m61();
    try {
      if (m && m.__M && m.__M.floors) for (var f = 0; f < 5; f++) {
        var fl = m.__M.floors[f]; if (!fl || !fl.tiles) continue;
        for (var y = 0; y < fl.tiles.length; y++) { var row = fl.tiles[y]; if (!row) continue; for (var x = 0; x < row.length; x++) if (row[x] && row[x].door) n++; }
      }
    } catch (e) {}
    return n;
  }
  function repairDoorlessAll(opts) {
    opts = opts || {};
    var out = { added: 0, floors: [], left: 0 };
    try {
      var m = m61(); if (!m || !m.ready || !m.ready()) return 0;
      ST.repairRuns++;
      var prev = (m.activeFloor ? m.activeFloor() : 0);
      var beforeDoors = countDoorsAll();
      for (var f = 0; f < 5; f++) {
        var inf = m.floor(f); if (!inf || !inf.unlocked) continue;
        try { m.useFloor(f); } catch (e0) { continue; }
        var g = gNow(); if (!g || !g.zones) continue;
        try { if (typeof refreshZones === 'function') refreshZones(); } catch (eR0) {}
        /* 1) 닫힌 구역: m41 자동 문 스캔 (문 없는 구역만) */
        try { if (window.__HA_M41__ && typeof __HA_M41__.scan === 'function') __HA_M41__.scan(); } catch (e1) {}
        /* 2) 복도와 맞닿은 문 없는 구역: m39 자동 문 (열린 경계·벽 아닌 자리도 안전하게) */
        try {
          var corz = [];
          for (var zi = 0; zi < g.zones.length; zi++) if (g.zones[zi] && g.zones[zi].type === 'corridor') corz.push(g.zones[zi]);
          for (var ci = 0; ci < corz.length; ci++) {
            var need = false;
            for (var zj = 0; zj < g.zones.length; zj++) {
              var zz = g.zones[zj]; if (!zz || zz.type === 'corridor') continue;
              if (zoneDoorCount(zz) === 0 && ((zz.reasonCodes || []).indexOf('no_door') !== -1 || zz.status !== 'valid')) { need = true; break; }
            }
            if (!need) continue;
            try { if (window.__HA_M39__ && __HA_M39__.doorQuote && __HA_M39__.autoDoors) {
              var dq = __HA_M39__.doorQuote(corz[ci].id);
              if (dq && dq.spots && dq.spots.length) __HA_M39__.autoDoors(corz[ci].id, true);
            } } catch (e2) {}
          }
        } catch (e3) {}
        try { if (typeof refreshZones === 'function') refreshZones(); } catch (e4) {}
        /* 결과 집계 */
        var fixedHere = 0, leftHere = 0;
        for (var zk = 0; zk < g.zones.length; zk++) {
          var zc = g.zones[zk]; if (!zc || zc.type === 'corridor') continue;
          if ((zc.reasonCodes || []).indexOf('no_door') !== -1 && zoneDoorCount(zc) === 0) leftHere++;
        }
        for (var zl = 0; zl < g.zones.length; zl++) {
          var zd = g.zones[zl]; if (!zd || zd.type === 'corridor') continue;
          if (zoneDoorCount(zd) > 0) fixedHere++;
        }
        if (leftHere || fixedHere) out.floors.push({ f: f, doorless: leftHere });
        out.left += leftHere;
      }
      try { m.useFloor(prev); } catch (e5) {}
      try { if (m.refreshAll) m.refreshAll(); } catch (e6) {}
      var gained = 0;
      try {
        var gl = m.floor(prev); if (gl && typeof m.railSync === 'function') m.railSync();
      } catch (e7) {}
      /* 전체 문 수 델타 = 실제 새로 달린 문 수 */
      try { gained = Math.max(0, countDoorsAll() - beforeDoors); } catch (e8) {}
      out.added = gained;
      if (gained > 0) { ST.repairs += gained; try { if (typeof saveState === 'function') saveState(true); } catch (e9) {} }
      M.lastRepair = { at: Date.now(), added: gained, left: out.left, floors: out.floors, total: ST.repairs, silent: !!opts.silent };
      if (!opts.silent && gained > 0) toast('🚪 문 없던 구역 ' + gained + '곳에 출입문을 자동으로 달았어요!');
      return gained;
    } catch (e) { ST.errors++; return 0; }
  }

  /* ---------- simulate 래핑: 케어 이동/모션 틱 ---------- */
  try {
    var __m6715PrevSim = simulate;
    simulate = function (dt) {
      var r = __m6715PrevSim.apply(this, arguments);
      try { var d = (typeof dt === 'number' && isFinite(dt)) ? dt : 0; if (d > 0) tickCare(Math.min(0.25, d)); } catch (e) { ST.errors++; }
      return r;
    };
  } catch (eSim) { ST.errors++; }

  /* ---------- 부팅/층 이동 시 문 없는 구역 자동 복구 + 훅 연결 ---------- */
  function boot6715() {
    try { hookServiceUse(); } catch (e0) {}
    try { hookDraw(); } catch (e1) {}
    try { if (!M._hookedSwitch) { var m = m61(); if (m && typeof m.switchFloor === 'function') { var osw = m.switchFloor; m.switchFloor = function () { var r = osw.apply(this, arguments); try { setTimeout(function () { try { repairDoorlessAll({ silent: true }); } catch (e) {} }, 80); } catch (e2) {} return r; }; M._hookedSwitch = true; } } } catch (e3) {}
    try { repairDoorlessAll({ silent: false }); } catch (e4) {}
  }
  try { setTimeout(boot6715, 900); } catch (eB1) {}
  try { setTimeout(function () { try { hookServiceUse(); hookDraw(); var g = gNow(); if (g && !g.__m6715r && M.lastRepair === null) repairDoorlessAll({ silent: false }); } catch (e) {} }, 2400); } catch (eB2) {}
  /* 주기 점검(가벼움): 훅이 늦게 생겼을 때 보강 */
  try { setInterval(function () { try { if (document.hidden) return; hookServiceUse(); hookDraw(); } catch (e) {} }, 1500); } catch (eIV) {}

  /* ---------- 공개 API ---------- */
  M.tick = tickCare;
  M.frameFor = frameFor;
  M.startCare = startCare;
  M.onServiceUse = onSpaTherapistUse;
  M.repairDoorlessAll = repairDoorlessAll;
  M.therapists = function () { return therapists().map(function (s) { return { id: s.id, x: r1(s.x), y: r1(s.y), floor: floorOfStaff(s), caring: !!M.care[s.id] }; }); };
  M.careAll = function () { var o = {}; for (var k in M.care) o[k] = { phase: M.care[k].phase, t: r1(M.care[k].t), dur: M.care[k].dur, spot: M.care[k].spot, home: M.care[k].home, faceDir: M.care[k].faceDir, pathLen: (M.care[k].path || []).length }; return o; };
  M.careState = function (id) { return M.care[id] ? M.careAll()[id] : null; };
  M.framesSeen = function () { var a = []; for (var k in M.frames) if (M.frames[k] > 0) a.push(k); a.sort(); return a; };
  M.resetFrames = function () { M.frames = {}; return true; };
  M.spaZones = function () { return spaZones().map(function (z) { return { id: z.id, status: z.status, floor: floorOfZone(z), x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 }; }); };
  M.getStats = function () { return JSON.parse(JSON.stringify(ST)); };
  M.resetStats = function () { ST.careStarts = 0; ST.careDone = 0; ST.bonusPays = 0; ST.bonusTotal = 0; ST.repairRuns = 0; ST.errors = 0; M.lastBonus = null; M.lastCare = null; return true; };
})();
