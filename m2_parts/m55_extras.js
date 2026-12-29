
  /* ==================================================================
   * M5.5 — 복도 자동 연결 · 복도↔복도 경계 벽 자동 개방 패치
   *   (동명님 2026-12-27 셋톡 #402: "이거 봐봐 복도를 설치하면 연결이 되게해야지 벽이 사라지면서")
   *   ① 복도 세트(5×2)를 기존 복도 끝/옆 벽에 맞대어 놓으면
   *      · 복도↔복도 경계 벽(코너 포함 연결된 벽 열)만 자동 허용 (외벽·객실벽·문은 기존처럼 차단)
   *      · 미리보기: 열릴 벽 구간을 반투명 점선 하이라이트 + 상태 힌트
   *        '✨ 맞닿은 복도 벽이 자동으로 열려요'
   *      · 확정: 경계 벽 자동 철거(유료 벽 pw 는 DEMOLISH_REFUND 환급, 잔액 불변식 오차 0)
   *      · 뻥 뚫린 일자 / ㄱ자 / T자 복도 연결 · 연결 성공 토스트는 1회/쿨다운
   *   ② 방↔방 벽 · 건물 외벽은 절대 허물지 않음 · 복도↔방 경계는 M4.1 자동 문 규칙 유지
   *   ③ 자동 개방으로 이어진 복도를 철거하면 노출 경계에 벽을 안전 복원
   *      (복원 자리에 가구·사람이 있으면 덮어쓰지 않고 경고 안내 · 되돌리기 호환)
   * ================================================================== */
  try { if (typeof window !== 'undefined') window.__M55_ACTIVE__ = true; } catch (eM55A) {}

  var M55_TOAST_CD_MS = 4000;
  var M55_HINT = '✨ 맞닿은 복도 벽이 자동으로 열려요';
  var M55_DONE = '✨ 복도가 이어졌어요';
  var m55Stat = { quotes: 0, connectedQuotes: 0, connectedBuilds: 0, openCells: 0, openRefund: 0, restores: 0, restoreBlocked: 0, restoredNoRefund: 0, refundBlocked: 0, evacuated: 0, rerouted: 0, toasts: 0, toastSuppressed: 0, pathBlocked: 0, pruned: 0, rollbacks: 0,
    eraseRejected: 0, evacBlocked: 0, rerouteBlocked: 0, safeStops: 0, evacStuck: 0 };
  var m55Last = { quote: null, build: null, restore: null, precheck: null };
  var m55LastToast = null;
  var m55CtxPre = null;
  var m55Pending = null;

  function m55InB(x, y) { return !!G && x >= 0 && y >= 0 && x < G.cols && y < G.rows; }
  function m55Key(x, y) { return x + ',' + y; }
  function m55State() {
    if (!G) return { links: [] };
    if (!G.m55 || typeof G.m55 !== 'object') G.m55 = {};
    if (!G.m55.links || !Array.isArray(G.m55.links)) G.m55.links = [];
    return G.m55;
  }
  function m55Deep(o) { try { return JSON.parse(JSON.stringify(o)); } catch (e) { return null; } }
  /* M5.7 P0 — 복도 철거로 복원된 벽은 '영구 환급 불가(noRefund)' 표시를 함께 남긴다(pw=false + G.m55.restored).
     되돌리기·재연장·철거 반복에서도 환급 0원 보장(GPT #410 · 뮤즈 #411 무한 환급 루프 원천 차단). */
  function m55IsNoRefund(x, y) {
    try { return !!(G && G.m55 && G.m55.restored && G.m55.restored[m55Key(x, y)]); } catch (e) { return false; }
  }
  function m55SetNoRefund(x, y) {
    try { var st = m55State(); if (!st.restored || typeof st.restored !== 'object') st.restored = {}; st.restored[m55Key(x, y)] = 1; } catch (e) {}
  }
  function m55ClearNoRefund(x, y) {
    try { if (G && G.m55 && G.m55.restored && G.m55.restored[m55Key(x, y)]) { delete G.m55.restored[m55Key(x, y)]; } } catch (e) {}
  }

  function m55CorridorZoneAt(x, y) {
    try {
      if (!G || x < 0 || y < 0 || x >= G.cols || y >= G.rows) return null;
      var id = ZONE_AT.get(m55Key(x, y));
      if (!id) return null;
      var z = ZONE_BY_ID.get(id);
      return (z && z.type === 'corridor') ? z : null;
    } catch (e) { return null; }
  }

  /* ---------------- 1) 복도 세트 견적 (기존 m43PresetQuote 복도 전용 재구현) ---------------- */
  function m55CorridorQuote(p, rect) {
    m55Stat.quotes++;
    var out = { ok: false, reason: '', preset: p, rect: rect, floorCost: 0, wallCost: 0, furnCost: 0, doorNet: 0, total: 0,
      floorCells: [], newWalls: [], ring: [], hasDoor: false, door: null, items: [], occ: {},
      m55: true, m55Connected: false, m55OpenCells: [], m55OpenPairs: [], m55OldZones: [], m55OpenRefund: 0, m55SharedEdges: 0 };
    if (!G || !p || !rect) { out.reason = '게임 상태 없음'; return out; }
    var zt = ZONE_TYPES[p.zone];
    if (!zt) { out.reason = '알 수 없는 구역'; return out; }
    if (zt.unlockStage > cityStage()) { out.reason = '🔒 ' + zt.unlockStage + '단계에 해금'; return out; }
    if (rect.x1 < 0 || rect.y1 < 0 || rect.x2 >= G.cols || rect.y2 >= G.rows) { out.reason = '부지 밖이에요'; return out; }

    var pre = (m55CtxPre && m55CtxPre.cells) ? m55CtxPre.cells : null;
    var x, y, d;
    var floorDef = FLOORS[p.floor];
    var wallCells = [];
    for (y = rect.y1; y <= rect.y2; y++) for (x = rect.x1; x <= rect.x2; x++) {
      var t = G.tiles[y][x];
      if (!t) { out.reason = '부지 밖이에요'; return out; }
      if (t.floor === 'road') { out.reason = '도로 위에는 지을 수 없어요'; return out; }
      if (INST_AT.has(m55Key(x, y))) { out.reason = '가구가 있는 자리예요'; return out; }
      if (ZONE_AT.has(m55Key(x, y))) { out.reason = '이미 구역이 있는 자리예요'; return out; }
      if (t.floor !== p.floor) { out.floorCells.push([x, y]); out.floorCost += floorDef.cost; }
      var pk = m55Key(x, y);
      if (pre && pre[pk]) {
        var pc = pre[pk];
        out.m55OpenCells.push([x, y]);
        out.m55OpenPairs.push({ x: x, y: y, ax: pc.ax, ay: pc.ay, zoneId: pc.zoneId });
        out.m55OpenRefund += (pc.refund || 0);
        continue;
      }
      if (t.door) { out.reason = '벽·문이 있는 자리예요'; return out; }
      if (t.wall) wallCells.push([x, y]);
    }

    /* 복도↔복도 맞닿은 변(공유 변) */
    var oldZoneMap = {};
    var sharedEdges = [];
    for (y = rect.y1; y <= rect.y2; y++) for (x = rect.x1; x <= rect.x2; x++) {
      for (d = 0; d < 4; d++) {
        var nx = x + (d === 0 ? 1 : d === 1 ? -1 : 0), ny = y + (d === 2 ? 1 : d === 3 ? -1 : 0);
        var cz = m55CorridorZoneAt(nx, ny);
        if (cz) {
          oldZoneMap[cz.id] = cz;
          sharedEdges.push({ x: x, y: y, nx: nx, ny: ny, zid: cz.id });
        }
      }
    }
    out.m55SharedEdges = sharedEdges.length;
    for (var ozId in oldZoneMap) out.m55OldZones.push(ozId);
    var connected = sharedEdges.length > 0;
    out.m55Connected = connected;

    /* 사각형 안의 벽: 기존 복도와 맞닿은 경계 벽 성분(코너 체인 포함)만 자동 개방 허용 */
    if (wallCells.length) {
      var wallSet = {};
      for (var wi = 0; wi < wallCells.length; wi++) wallSet[m55Key(wallCells[wi][0], wallCells[wi][1])] = wallCells[wi];
      var visited = {}, seedZ = {}, bfs = [];
      for (var s = 0; s < wallCells.length; s++) {
        var wx = wallCells[s][0], wy = wallCells[s][1];
        for (d = 0; d < 4; d++) {
          var cnx = wx + (d === 0 ? 1 : d === 1 ? -1 : 0), cny = wy + (d === 2 ? 1 : d === 3 ? -1 : 0);
          var scz = m55CorridorZoneAt(cnx, cny);
          if (scz) {
            var sk = m55Key(wx, wy);
            if (!visited[sk]) { visited[sk] = 1; seedZ[sk] = scz.id; bfs.push([wx, wy]); }
            oldZoneMap[scz.id] = scz;
          }
        }
      }
      for (var bi = 0; bi < bfs.length; bi++) {
        var bx = bfs[bi][0], by = bfs[bi][1], bz = seedZ[m55Key(bx, by)];
        for (d = 0; d < 4; d++) {
          var bnx = bx + (d === 0 ? 1 : d === 1 ? -1 : 0), bny = by + (d === 2 ? 1 : d === 3 ? -1 : 0);
          var bk = m55Key(bnx, bny);
          if (wallSet[bk] && !visited[bk]) { visited[bk] = 1; seedZ[bk] = bz; bfs.push([bnx, bny]); }
        }
      }
      for (var ck in wallSet) {
        if (!visited[ck]) { out.reason = '벽·문이 있는 자리예요'; return out; }
      }
      if (bfs.length) {
        for (var oi = 0; oi < bfs.length; oi++) {
          var ox = bfs[oi][0], oy = bfs[oi][1];
          var ak = m55Key(ox, oy);
          var ax = null, ay = null, azid = null;
          for (d = 0; d < 4; d++) {
            var anx = ox + (d === 0 ? 1 : d === 1 ? -1 : 0), any = oy + (d === 2 ? 1 : d === 3 ? -1 : 0);
            var acz = m55CorridorZoneAt(anx, any);
            if (acz) { ax = anx; ay = any; azid = acz.id; oldZoneMap[acz.id] = acz; break; }
          }
          if (!azid) azid = seedZ[ak] || null;
          out.m55OpenCells.push([ox, oy]);
          out.m55OpenPairs.push({ x: ox, y: oy, ax: ax, ay: ay, zoneId: azid });
          var wt = G.tiles[oy][ox];
          if (wt && wt.wall && wt.pw && m55IsNoRefund(ox, oy)) m55Stat.refundBlocked++;
          if (wt && wt.wall && wt.pw && !m55IsNoRefund(ox, oy)) out.m55OpenRefund += Math.floor(WALL_COST * DEMOLISH_REFUND);
        }
        for (var ozId2 in oldZoneMap) if (out.m55OldZones.indexOf(ozId2) === -1) out.m55OldZones.push(ozId2);
      }
    }

    /* 둘레(ring) 검사: 다른 구역은 금지, 복도 구역은 '맞닿음(또는 연결된 경우 코너)'만 허용 */
    for (y = rect.y1 - 1; y <= rect.y2 + 1; y++) for (x = rect.x1 - 1; x <= rect.x2 + 1; x++) {
      if (x >= rect.x1 && x <= rect.x2 && y >= rect.y1 && y <= rect.y2) continue;
      if (!m55InB(x, y)) { out.reason = '부지 가장자리예요'; return out; }
      var rt = G.tiles[y][x];
      if (rt.floor === 'road') { out.reason = '도로가 붙어 있어요'; return out; }
      var rzid = ZONE_AT.get(m55Key(x, y));
      var edgeAdj = (x >= rect.x1 && x <= rect.x2 && (y === rect.y1 - 1 || y === rect.y2 + 1)) ||
                    (y >= rect.y1 && y <= rect.y2 && (x === rect.x1 - 1 || x === rect.x2 + 1));
      if (rzid) {
        var rz = ZONE_BY_ID.get(rzid);
        if (rz && rz.type === 'corridor' && (edgeAdj || connected)) { /* 복도 경계 허용 */ }
        else { out.reason = '둘레에 다른 구역이 있어요'; return out; }
      } else if (INST_AT.has(m55Key(x, y))) { out.reason = '둘레에 가구가 있어요'; return out; }
      out.ring.push([x, y]);
      if (rt.door) out.hasDoor = true;
    }

    /* 새로 세울 둘레 벽 */
    for (var ri = 0; ri < out.ring.length; ri++) {
      var rx = out.ring[ri][0], ry = out.ring[ri][1];
      var rtt = G.tiles[ry][rx];
      if (rtt.wall || rtt.door) continue;
      if (ZONE_AT.has(m55Key(rx, ry))) continue;   /* 기존 복도 구역 칸은 벽 안 세움 */
      out.newWalls.push([rx, ry]);
    }
    out.wallCost = out.newWalls.length * WALL_COST;

    /* 가구 배치 (복도 세트는 비어 있음 — 일반 경로 유지) */
    var layout = m43PresetLayout(p, rect);
    if (!layout.ok) { out.reason = layout.reason || '필수 가구를 놓을 자리가 없어요'; return out; }
    out.items = layout.items; out.occ = layout.occ || {};
    for (var fi = 0; fi < out.items.length; fi++) out.furnCost += ITEM_BY_ID[out.items[fi].id].price;

    /* 문 또는 복도 연결 */
    if (connected) {
      out.hasDoor = true; out.door = null; out.doorNet = 0;
    } else if (out.hasDoor) {
      out.doorNet = 0; out.door = null;
    } else {
      var plannedWalls = {};
      for (var pi = 0; pi < out.newWalls.length; pi++) plannedWalls[m55Key(out.newWalls[pi][0], out.newWalls[pi][1])] = 1;
      var reach = m43SimReach(plannedWalls, out.occ);
      var cand = m43PickDoorCandidate(p.zone, rect, plannedWalls, out.occ, reach);
      if (!cand) { out.reason = '문 달 자리가 없어요'; return out; }
      var ct = G.tiles[cand.y][cand.x];
      var isNew = !!plannedWalls[m55Key(cand.x, cand.y)];
      var willBePaid = isNew || (ct.wall && ct.pw);
      out.doorNet = DOOR_COST - (willBePaid ? Math.floor(WALL_COST * DEMOLISH_REFUND) : 0);
      out.door = { x: cand.x, y: cand.y, tier: cand.tier, willBePaid: willBePaid };
    }
    if (!m43InteriorConnected(rect, out.occ)) { out.reason = '가구가 통로를 막아요'; return out; }
    out.total = out.floorCost + out.wallCost + out.furnCost + out.doorNet - out.m55OpenRefund;
    out.ok = true;
    if (connected) m55Stat.connectedQuotes++;
    return out;
  }

  /* M5.3 동선 사전 검증에 복도 자동 개방(개방 칸 + 맞닿은 복도 경계를 가상 문으로) 반영 */
  function m55RunPathCheck(p, rect, q) {
    try {
      if (!q || !q.ok) return;
      var M53 = (typeof window !== 'undefined') ? window.__HA_M53__ : null;
      if (!M53 || typeof M53.evalChange !== 'function') return;
      var i;
      var ch = { walls: [], doors: [], addItems: [], addZone: { type: p.zone, x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2 } };
      for (i = 0; i < (q.newWalls || []).length; i++) ch.walls.push([q.newWalls[i][0], q.newWalls[i][1]]);
      if (q.door) ch.doors.push([q.door.x, q.door.y]);
      for (i = 0; i < (q.items || []).length; i++) ch.addItems.push({ itemId: q.items[i].id, x: q.items[i].x, y: q.items[i].y, rot: q.items[i].rot || 0, uid: 'pnew_m55_' + i });
      if (q.m55OpenCells && q.m55OpenCells.length) {
        ch.unwall = [];
        for (i = 0; i < q.m55OpenCells.length; i++) ch.unwall.push([q.m55OpenCells[i][0], q.m55OpenCells[i][1]]);
      }
      if (q.m55Connected) {
        var seenD = {};
        for (var y = rect.y1; y <= rect.y2; y++) for (var x = rect.x1; x <= rect.x2; x++) {
          for (var d = 0; d < 4; d++) {
            var nx = x + (d === 0 ? 1 : d === 1 ? -1 : 0), ny = y + (d === 2 ? 1 : d === 3 ? -1 : 0);
            var cz = m55CorridorZoneAt(nx, ny);
            if (!cz) continue;
            var kd = m55Key(nx, ny);
            if (seenD[kd]) continue; seenD[kd] = 1;
            ch.doors.push([nx, ny]);
          }
        }
      }
      var ev = M53.evalChange(ch);
      if (ev && !ev.ok) {
        q.pathBlock = ev;
        q.ok = false;
        q.reason = '🚫 ' + ev.label;
        m55Stat.pathBlocked++;
      }
    } catch (e) {}
  }

  var __m55OrigQuote = m43PresetQuote;
  m43PresetQuote = function (p, rect) {
    try {
      if (!p || p.zone !== 'corridor' || !rect) return __m55OrigQuote.apply(this, arguments);
      var q = m55CorridorQuote(p, rect);
      m55RunPathCheck(p, rect, q);
      try { m55Last.quote = m55QuoteSummary(q); } catch (e0) {}
      return q;
    } catch (e) {
      try { return __m55OrigQuote.apply(this, arguments); } catch (e2) { throw e2; }
    }
  };
  function m55QuoteSummary(q) {
    if (!q) return null;
    return { ok: !!q.ok, reason: q.reason || '', total: q.total, floorCost: q.floorCost, wallCost: q.wallCost, furnCost: q.furnCost, doorNet: q.doorNet,
      door: q.door, rect: q.rect, connected: !!q.m55Connected, openCells: (q.m55OpenCells || []).map(function (c) { return [c[0], c[1]]; }),
      openRefund: q.m55OpenRefund || 0, sharedEdges: q.m55SharedEdges || 0, oldZones: (q.m55OldZones || []).slice(),
      newWalls: (q.newWalls || []).map(function (c) { return [c[0], c[1]]; }), ring: (q.ring || []).map(function (c) { return [c[0], c[1]]; }),
      pathBlock: q.pathBlock || null };
  }

  /* ---------------- 2) 복도 세트 추천 자리: '맞닿아 이어지는 자리' 우선 ---------------- */
  function m55BestSpot(p) {
    if (!G) return null;
    var hubs = [], i;
    for (i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'corridor') hubs.push(G.zones[i]);
    if (!hubs.length) for (i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'lobby') hubs.push(G.zones[i]);
    if (!hubs.length) return null;
    var best = null, seen = {};
    for (var hi = 0; hi < hubs.length; hi++) {
      var h = hubs[hi];
      var hw = h.x2 - h.x1 + 1, hh = h.y2 - h.y1 + 1;
      for (var x1 = h.x1 - p.w - 1; x1 <= h.x2 + 2; x1++) for (var y1 = h.y1 - p.h - 1; y1 <= h.y2 + 2; y1++) {
        var rect = { x1: x1, y1: y1, x2: x1 + p.w - 1, y2: y1 + p.h - 1 };
        if (!(rect.x2 < h.x1 || rect.x1 > h.x2 || rect.y2 < h.y1 || rect.y1 > h.y2)) continue;
        var dx = rect.x1 > h.x2 ? rect.x1 - h.x2 : (h.x1 > rect.x2 ? h.x1 - rect.x2 : 0);
        var dy = rect.y1 > h.y2 ? rect.y1 - h.y2 : (h.y1 > rect.y2 ? h.y1 - rect.y2 : 0);
        if (Math.max(dx, dy) > 2) continue;
        var kk = x1 + ',' + y1;
        if (seen[kk]) continue; seen[kk] = 1;
        var q = null;
        try { q = m43PresetQuote(p, rect); } catch (eQ) { q = null; }
        if (!q || !q.ok) continue;
        var connected = !!q.m55Connected;
        var aligned = false;
        if (hw >= hh) aligned = (rect.y1 === h.y1 && rect.y2 === h.y2 && (rect.x1 === h.x2 + 1 || rect.x2 === h.x1 - 1));
        else aligned = (rect.x1 === h.x1 && rect.x2 === h.x2 && (rect.y1 === h.y2 + 1 || rect.y2 === h.y1 - 1));
        var dc = Math.abs((rect.x1 + rect.x2 + 1) / 2 - (h.x1 + h.x2 + 1) / 2) + Math.abs((rect.y1 + rect.y2 + 1) / 2 - (h.y1 + h.y2 + 1) / 2);
        var score = (connected ? 0 : 5000000) + (connected ? -Math.min(6, q.m55SharedEdges || 0) * 800 : 0) + (aligned ? -120000 : 0) +
          (q.door ? q.door.tier * 100000 : 0) + q.total * 20 + dc * 10 + (h.type === 'corridor' ? 0 : 2000);
        if (!best || score < best.score) best = { rect: rect, quote: q, score: score, hub: h.id };
      }
    }
    return best;
  }
  var __m55PrevBestSpot = m43PresetBestSpot;
  m43PresetBestSpot = function (p) {
    try { if (p && p.zone === 'corridor') return m55BestSpot(p); } catch (e) {}
    return __m55PrevBestSpot.apply(this, arguments);
  };

  /* ---------------- 3) 미리보기: 열릴 벽 하이라이트 + 상태 힌트 ---------------- */
  var __m55PrevPresetGhost = m43PresetGhost;
  m43PresetGhost = function () {
    __m55PrevPresetGhost.apply(this, arguments);
    try {
      if (!m43Preset) return;
      var ps = m43Preset, q = ps.quote;
      var g = (typeof window !== 'undefined') ? window.__M43_GHOST__ : null;
      if (!g || !g.show || !q || !q.ok || !q.m55Connected) return;
      g.openCells = (q.m55OpenCells || []).map(function (c) { return [c[0], c[1]]; });
      g.hint = M55_HINT;
      g.m55Connected = true;
      if (g.label && g.label.indexOf('벽 열림') === -1) g.label += ' · ✨ 벽 열림';
    } catch (e) {}
  };
  var __m55PrevHintText = m43HintText;
  m43HintText = function () {
    try {
      if (m43Preset && m43Preset.quote && m43Preset.quote.ok && m43Preset.quote.m55Connected) return M55_HINT;
    } catch (e) {}
    return __m55PrevHintText.apply(this, arguments);
  };
  var __m55PrevUpdateBar = m43UpdateBar;
  m43UpdateBar = function () {
    var r = __m55PrevUpdateBar.apply(this, arguments);
    try {
      if (m43Preset && m43Preset.quote && m43Preset.quote.ok && m43Preset.quote.m55Connected) {
        var bar = document.getElementById('m43Bar');
        var info = (bar && bar.querySelector) ? bar.querySelector('.m43-bar-info') : null;
        if (info) {
          var p = m43Preset.preset, q = m43Preset.quote;
          var txt = (p.emoji || '🚪') + ' ' + (p.short || p.name || '세트') + ' · ✨ 벽 자동 열림';
          if (info.textContent !== txt) info.textContent = txt;
        }
      }
    } catch (e) {}
    return r;
  };

  /* ---------------- 4) 확정 시 자동 개방 (m4.6 프리셋 적용 배치 스냅샷 안에서 실행) ---------------- */
  function m55RollbackPending() {
    if (!m55Pending) return;
    var pd = m55Pending; m55Pending = null;
    try {
      m55Stat.rollbacks++;
      for (var k in pd.cells) {
        var c = pd.cells[k]; var t = G.tiles[c.y][c.x];
        t.floor = c.t.floor; t.wall = c.t.wall; t.door = c.t.door; t.pw = c.t.pw; t.pd = c.t.pd; t.pf = c.t.pf;
      }
      G.cash = pd.pre.cash;
      G.daily.capex = pd.pre.capex;
      G.daily.refunds = pd.pre.refunds;
      if (G.paidTxIds && G.paidTxIds.length > pd.pre.txLen) G.paidTxIds.length = pd.pre.txLen;
    } catch (e) {}
  }
  try {
    window.__HA_M55_HOOK__ = {
      beforeApply: function (p, rect) {
        try {
          m55CtxPre = null; m55Pending = null;
          if (!G || !p || p.zone !== 'corridor' || !rect) return;
          var q = m55CorridorQuote(p, rect);
          if (!q || !q.ok || !q.m55Connected) return;
          var cells = {}, k;
          for (var i = 0; i < q.m55OpenPairs.length; i++) {
            var pr = q.m55OpenPairs[i];
            var t = G.tiles[pr.y][pr.x];
            if (!t) continue;
            var rf = (t.wall && t.pw && !m55IsNoRefund(pr.x, pr.y)) ? Math.floor(WALL_COST * DEMOLISH_REFUND) : 0;
            cells[m55Key(pr.x, pr.y)] = { x: pr.x, y: pr.y, ax: pr.ax, ay: pr.ay, zoneId: pr.zoneId, refund: rf,
              t: { floor: t.floor, wall: !!t.wall, door: !!t.door, pw: !!t.pw, pd: !!t.pd, pf: !!t.pf } };
          }
          m55Pending = { pre: { cash: G.cash, capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, txLen: (G.paidTxIds || []).length }, cells: cells, rect: rect, p: p };
          if (!q.m55OpenCells.length) return;
          m55CtxPre = { cells: cells, rect: { x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2 }, refund: q.m55OpenRefund || 0 };
          for (k in cells) {
            var c = cells[k]; var tt = G.tiles[c.y][c.x];
            if (tt.wall) {
              if (c.refund > 0) { G.cash += c.refund; G.daily.refunds = (G.daily.refunds || 0) + c.refund; }
              tt.wall = false; tt.door = false; tt.pw = false; tt.pd = false;
            }
          }
        } catch (e) {}
      }
    };
  } catch (eHook) {}

  function m55ConnectToast() {
    var now = Date.now();
    if (m55LastToast && (now - m55LastToast.at) < M55_TOAST_CD_MS) { m55Stat.toastSuppressed++; return false; }
    m55LastToast = { msg: M55_DONE + ' · 맞닿은 복도 벽이 자동으로 열렸어요', at: now };
    m55Stat.toasts++;
    try {
      setTimeout(function () {
        try {
          var t = document.getElementById('toast');
          var btn = (t && t.querySelector) ? t.querySelector('#m44UndoBtn') : null;
          if (btn) {
            /* 되돌리기 토스트 유지: 문구만 보강 */
            var sp = t.querySelector('.m44-toast-msg');
            if (sp && String(sp.textContent || '').indexOf('✨') === -1) sp.textContent = String(sp.textContent || '') + ' · ✨ 복도 이어짐';
            return;
          }
          if (typeof showToast === 'function') showToast(M55_DONE + ' · 맞닿은 복도 벽이 자동으로 열렸어요');
        } catch (e) {}
      }, 240);
    } catch (e2) {}
    return true;
  }

  function m55FinalizeApply(res, q0) {
    var pd = m55Pending; m55Pending = null;
    if (!pd || !res) return;
    var st = m55State();
    var newZid = res.zone ? res.zone.id : null;
    var oldList = (q0.m55OldZones || []).slice();
    var groups = {}, gi;
    for (gi = 0; gi < q0.m55OpenPairs.length; gi++) {
      var pr = q0.m55OpenPairs[gi];
      var zid = pr.zoneId || oldList[0] || null;
      if (!zid) continue;
      if (!groups[zid]) groups[zid] = [];
      groups[zid].push([pr.x, pr.y, (pr.ax === null || pr.ax === undefined) ? null : pr.ax, (pr.ay === null || pr.ay === undefined) ? null : pr.ay]);
    }
    if (newZid) {
      for (var az in groups) {
        st.links.push({ a: az, b: newZid, cells: groups[az], at: G.day || 1 });
      }
    }
    m55Stat.connectedBuilds++;
    m55Stat.openCells += q0.m55OpenCells.length;
    m55Stat.openRefund += q0.m55OpenRefund || 0;
    for (var ci = 0; ci < (q0.m55OpenCells || []).length; ci++) m55ClearNoRefund(q0.m55OpenCells[ci][0], q0.m55OpenCells[ci][1]);
    for (var nwi = 0; nwi < (q0.newWalls || []).length; nwi++) m55ClearNoRefund(q0.newWalls[nwi][0], q0.newWalls[nwi][1]);
    m55Last.build = { at: Date.now(), zoneId: newZid, rect: q0.rect, openCells: q0.m55OpenCells.map(function (c) { return [c[0], c[1]]; }),
      openRefund: q0.m55OpenRefund || 0, total: q0.total, sharedEdges: q0.m55SharedEdges, oldZones: oldList, links: groups };
    try { addFloat((q0.rect.x1 + (q0.rect.x2 - q0.rect.x1 + 1) / 2) * TILE, q0.rect.y1 * TILE, '✨ 복도 연결!', '#3d8fd0'); } catch (eF) {}
    m55ConnectToast();
  }

  var __m55PrevApplyPreset = m43ApplyPreset;
  m43ApplyPreset = function (p, rect) {
    var q0 = null;
    try {
      if (!G || !p || p.zone !== 'corridor' || !rect) return __m55PrevApplyPreset.apply(this, arguments);
      q0 = m43PresetQuote(p, rect);
      if (!q0 || !q0.ok || !q0.m55Connected) return __m55PrevApplyPreset.apply(this, arguments);
      if (G.cash < q0.total) {
        try { showToast('코인이 부족해요 (복도 세트 ' + q0.total.toLocaleString() + '원)'); } catch (eC) {}
        return null;
      }
    } catch (e0) {
      return __m55PrevApplyPreset.apply(this, arguments);
    }
    m55Pending = null; m55CtxPre = null;
    var res = null;
    try {
      res = __m55PrevApplyPreset.apply(this, arguments);
    } catch (e2) {
      try { m55CtxPre = null; } catch (e4) {}
      try { m55RollbackPending(); } catch (e3) {}
      throw e2;
    }
    try { m55CtxPre = null; } catch (e5) {}
    if (res) {
      try {
        /* 기본 적용은 개방 환급 전 잔액을 기준으로 cashDelta 를 계산하므로 순변화로 보정 */
        var m55rf = q0.m55OpenRefund || 0;
        if (m55rf && typeof res.cashDelta === 'number') res.cashDelta = res.cashDelta + m55rf;
        var lastP = (typeof window !== 'undefined' && window.__HA_M43__ && window.__HA_M43__.last) ? window.__HA_M43__.last().preset : null;
        if (lastP && res.zone && lastP.zoneId === res.zone.id && m55rf) lastP.cashDelta = lastP.cashDelta + m55rf;
      } catch (eFix) {}
      try { m55FinalizeApply(res, q0); } catch (e6) {}
    } else {
      try { m55RollbackPending(); } catch (e7) {}
    }
    return res;
  };

  /* ---------------- 5) 구역 검증: 복도↔복도 열린 경계를 연결로 인정 ---------------- */
  function m55ValidateCorridor(z, reach) {
    var zt = ZONE_TYPES[z.type];
    var reasons = [];
    var zid = z.id;
    var inZone = function (x, y) { return ZONE_AT.get(m55Key(x, y)) === zid; };
    var doors = new Set();
    for (var ci = 0; ci < z.cells.length; ci++) {
      var c = z.cells[ci];
      for (var di = 0; di < DIRS.length; di++) {
        var nx = c[0] + DIRS[di][0], ny = c[1] + DIRS[di][1];
        if (!inBounds(nx, ny) || inZone(nx, ny)) continue;
        var t = G.tiles[ny][nx];
        if (t.door) { doors.add(m55Key(nx, ny)); continue; }
        if (!t.wall) {
          var nid = ZONE_AT.get(m55Key(nx, ny));
          if (nid && nid !== zid) {
            var nz = ZONE_BY_ID.get(nid);
            if (nz && nz.type === 'corridor') doors.add(m55Key(nx, ny));   /* 열린 복도↔복도 경계 = 연결 */
          }
        }
      }
    }
    if (doors.size === 0) {
      reasons.push('no_door');
    } else {
      var W = G.cols;
      var openDoors = [];
      doors.forEach(function (k) {
        var pp = k.split(','); var x = Number(pp[0]), y = Number(pp[1]);
        if (reach && reach[y * W + x]) openDoors.push([x, y]);
      });
      if (openDoors.length === 0) {
        reasons.push('blocked_door');
      } else {
        var seen = new Set();
        var q = [];
        for (var oi = 0; oi < openDoors.length; oi++) {
          var dcell = openDoors[oi];
          for (var dd = 0; dd < DIRS.length; dd++) {
            var ax = dcell[0] + DIRS[dd][0], ay = dcell[1] + DIRS[dd][1];
            if (!inZone(ax, ay)) continue;
            var k = m55Key(ax, ay);
            if (seen.has(k) || !canWalk(ax, ay, null)) continue;
            seen.add(k); q.push([ax, ay]);
          }
        }
        for (var qi = 0; qi < q.length; qi++) {
          var cur = q[qi];
          for (var dd2 = 0; dd2 < DIRS.length; dd2++) {
            var bx = cur[0] + DIRS[dd2][0], by = cur[1] + DIRS[dd2][1];
            if (!inZone(bx, by)) continue;
            var k2 = m55Key(bx, by);
            if (seen.has(k2) || !canWalk(bx, by, null)) continue;
            seen.add(k2); q.push([bx, by]);
          }
        }
        var freeCount = 0, cut = false;
        for (var fj = 0; fj < z.cells.length; fj++) {
          var fc = z.cells[fj];
          if (!canWalk(fc[0], fc[1], null)) continue;
          freeCount++;
          if (!seen.has(m55Key(fc[0], fc[1]))) cut = true;
        }
        if (freeCount === 0 || cut) reasons.push('disconnected');
      }
    }
    for (var ti = 0; ti < zt.requiredTags.length; ti++) {
      if (!zoneHasTag(z, zt.requiredTags[ti])) { reasons.push('missing_furniture'); break; }
    }
    z.reasonCodes = reasons;
    z.status = reasons.length === 0 ? 'valid' : 'invalid';
  }
  var __m55OrigValidateZone = validateZone;
  validateZone = function (z, reach) {
    if (!z || z.type !== 'corridor') return __m55OrigValidateZone.apply(this, arguments);
    try { return m55ValidateCorridor(z, reach); } catch (e) { return __m55OrigValidateZone.apply(this, arguments); }
  };

  /* ---------------- 6) 복도 철거 시 노출 경계 벽 안전 복원 ---------------- */
  function m55PersonAt(x, y) {
    try {
      var i;
      if (G.guests) for (i = 0; i < G.guests.length; i++) { var g = G.guests[i]; if (g && Math.floor(g.x) === x && Math.floor(g.y) === y) return 'guest'; }
      if (G.staff) for (i = 0; i < G.staff.length; i++) { var s = G.staff[i]; if (s && Math.floor(s.x) === x && Math.floor(s.y) === y) return 'staff'; }
    } catch (e) {}
    return null;
  }
  function m55TryRestoreCell(x, y, out) {
    if (!m55InB(x, y)) return;
    var t = G.tiles[y][x];
    if (!t) return;
    if (t.wall || t.door) return;                 /* 이미 막혀 있음 */
    if (ZONE_AT.has(m55Key(x, y))) return;        /* 다른 구역이 차지 → 덮어쓰지 않음 */
    if (INST_AT.has(m55Key(x, y))) { out.blocked.push({ x: x, y: y, why: 'furniture' }); return; }
    var who = m55PersonAt(x, y);
    if (who) { out.blocked.push({ x: x, y: y, why: 'person' }); return; }
    t.wall = true; t.door = false; t.pw = false; t.pd = false;
    m55SetNoRefund(x, y);
    m55Stat.restoredNoRefund++;
    out.restored.push([x, y]);
  }
  /* M5.7 — 복도 철거로 구역이 사라질 때 그 안에 있던 손님·직원을 안전한 바깥 칸으로 대피시키고,
     복원된 벽을 지나는 예정 경로는 다시 찾는다(손님이 복도를 걷는 중 철거해도 고립·오류 0건).
     M5.7 (GPT #436 P0) — 대피칸은 '최종 배치(복원 벽 반영)' 기준으로 손님의 목적지·출구와
     BFS 로 실제 연결된 칸만 고른다. 연결된 대피칸이 없으면 복도 철거를 사전 거부한다. */
  function m55InsideRect(z, x, y) { return !!z && x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2; }
  function m55WalkFinal(x, y, actor, blocked, removedZid) {
    if (!m55InB(x, y)) return false;
    var k = m55Key(x, y);
    if (blocked && blocked[k]) return false;
    var t = G.tiles[y][x];
    if (!t) return false;
    if (t.wall && !t.door) return false;
    if (INST_AT.has(k)) return false;
    if (actor && actor.isGuest) {
      var zid = ZONE_AT.get(k);
      if (zid === removedZid) zid = null;
      if (zid) {
        var zz = ZONE_BY_ID.get(zid);
        if (zz && zz.type === 'room' && zz.id !== actor.zoneId) return false;
      }
    }
    return true;
  }
  function m55WalkNearFinal(x, y, actor, blocked, removedZid) {
    if (m55WalkFinal(x, y, actor, blocked, removedZid)) return { x: x, y: y };
    for (var r = 1; r <= 4; r++) {
      for (var dy = -r; dy <= r; dy++) for (var dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        if (m55WalkFinal(x + dx, y + dy, actor, blocked, removedZid)) return { x: x + dx, y: y + dy };
      }
    }
    return null;
  }
  function m55ReachFinal(tx, ty, actor, blocked, removedZid) {
    var seen = {};
    if (!m55InB(tx, ty)) return seen;
    var tk = m55Key(tx, ty);
    if (blocked && blocked[tk]) return seen;
    if (!m55WalkFinal(tx, ty, actor, blocked, removedZid)) return seen;
    var q = [[tx, ty]]; seen[tk] = 1;
    for (var qi = 0; qi < q.length; qi++) {
      var cx = q[qi][0], cy = q[qi][1];
      for (var di = 0; di < 4; di++) {
        var nx = cx + (di === 0 ? 1 : di === 1 ? -1 : 0), ny = cy + (di === 2 ? 1 : di === 3 ? -1 : 0);
        if (!m55InB(nx, ny)) continue;
        var nk = m55Key(nx, ny);
        if (seen[nk]) continue;
        if (!m55WalkFinal(nx, ny, actor, blocked, removedZid)) continue;
        seen[nk] = 1; q.push([nx, ny]);
      }
    }
    return seen;
  }
  function m55BfsFinal(sx, sy, tx, ty, actor, blocked, removedZid) {
    if (!m55InB(sx, sy) || !m55InB(tx, ty)) return null;
    if (blocked && (blocked[m55Key(sx, sy)] || blocked[m55Key(tx, ty)])) return null;
    if (sx === tx && sy === ty) return [];
    var W = G.cols, H = G.rows, N = W * H;
    var start = sy * W + sx, goal = ty * W + tx;
    var prev = new Int32Array(N); prev.fill(-1); prev[start] = start;
    var q = [start];
    for (var qi = 0; qi < q.length; qi++) {
      var cur = q[qi], cx = cur % W, cy = (cur - cx) / W;
      for (var di = 0; di < 4; di++) {
        var nx = cx + (di === 0 ? 1 : di === 1 ? -1 : 0), ny = cy + (di === 2 ? 1 : di === 3 ? -1 : 0);
        if (!m55InB(nx, ny)) continue;
        var nk = ny * W + nx; if (prev[nk] !== -1) continue;
        if (blocked && blocked[m55Key(nx, ny)]) continue;
        var isGoal = nk === goal;
        if (!isGoal && !m55WalkFinal(nx, ny, actor, blocked, removedZid)) continue;
        prev[nk] = cur;
        if (isGoal) {
          var path = []; var kk = goal;
          while (kk !== start) { var kx = kk % W, ky = (kk - kx) / W; path.push({ x: kx, y: ky }); kk = prev[kk]; }
          path.reverse(); return path;
        }
        q.push(nk);
      }
    }
    return null;
  }
  function m55GuestDest(g, z) {
    try {
      if (g && g.path && g.path.length) {
        var d = g.path[g.path.length - 1];
        if (d && !m55InsideRect(z, d.x, d.y) && m55InB(d.x, d.y)) return { x: d.x, y: d.y };
      }
    } catch (e) {}
    return null;
  }
  /* 목표(손님 목적지 우선, 없으면 출구) 기준 최종 배치 도달 집합 */
  function m55ReachForActor(actor, dest, blocked, removedZid) {
    var target = null;
    if (dest && !(blocked && blocked[m55Key(dest.x, dest.y)]) && m55WalkFinal(dest.x, dest.y, actor, blocked, removedZid)) target = dest;
    if (!target) {
      var en = m55WalkNearFinal(G.entry.x, G.entry.y, actor, blocked, removedZid);
      if (!en) return { reach: {}, target: null };
      target = en;
    }
    return { reach: m55ReachFinal(target.x, target.y, actor, blocked, removedZid), target: target };
  }
  function m55EvacCellFor(z, x0, y0, actor, reach, blocked, removedZid) {
    var best = null, bd = 1e9;
    for (var y = 0; y < G.rows; y++) for (var x = 0; x < G.cols; x++) {
      if (m55InsideRect(z, x, y)) continue;
      if (G.tiles[y][x].floor === 'road') continue;
      var k = m55Key(x, y);
      if (!reach[k]) continue;                       /* 최종 배치에서 목표와 BFS 로 연결된 칸만 */
      if (!m55WalkFinal(x, y, actor, blocked, removedZid)) continue;
      var zd = ZONE_AT.get(k);
      var d = Math.abs(x - x0) + Math.abs(y - y0);
      if (!zd || zd === removedZid) d += 1000;       /* 우선: 다른 통로·로비 등 구역 안 칸으로 */
      if (d < bd) { bd = d; best = { x: x, y: y }; }
    }
    return best;
  }
  /* 철거 전 복원 예정 벽(최종 배치) 계산 — m55OnZoneRemoved 와 같은 규칙 */
  function m55RestorePlan(zid) {
    var st = m55State(); var blocked = {}; var list = [];
    if (!st.links.length) return { blocked: blocked, list: list };
    var tryCell = function (cx, cy) {
      if (cx === null || cx === undefined || cy === null || cy === undefined) return;
      if (!m55InB(cx, cy)) return;
      var t = G.tiles[cy][cx]; if (!t) return;
      if (t.wall || t.door) return;                          /* 이미 막힘 */
      var zidHere = ZONE_AT.get(m55Key(cx, cy));
      if (zidHere && zidHere !== zid) return;                /* 다른 구역은 덮어쓰지 않음 */
      if (INST_AT.has(m55Key(cx, cy))) return;
      if (m55PersonAt(cx, cy)) return;                       /* 사람이 서 있으면 복원 스킵 */
      blocked[m55Key(cx, cy)] = 1;
      list.push([cx, cy]);
    };
    for (var i = 0; i < st.links.length; i++) {
      var L = st.links[i]; if (!L || !L.cells) continue;
      if (L.b === zid) {
        var az = zoneById(L.a);
        if (!az || az.type !== 'corridor') continue;
        for (var k = 0; k < L.cells.length; k++) tryCell(L.cells[k][0], L.cells[k][1]);
      } else if (L.a === zid) {
        var bz = zoneById(L.b);
        if (!bz || bz.type !== 'corridor') continue;
        var okLink = false;
        for (var c0 = 0; c0 < L.cells.length; c0++) { if (ZONE_AT.get(m55Key(L.cells[c0][0], L.cells[c0][1])) === L.b) { okLink = true; break; } }
        if (!okLink) continue;
        for (var c1 = 0; c1 < L.cells.length; c1++) tryCell(L.cells[c1][2], L.cells[c1][3]);
      }
    }
    return { blocked: blocked, list: list };
  }
  /* 철거 전 사전 검증: ⑴ 구역 안 사람마다 연결된 대피칸 ⑵ 복원 벽을 지나던 손님의 재계획 가능 여부 */
  function m55PrecheckErase(z, zid) {
    var res = { ok: true, reject: null, blocked: [], evac: [], reroute: [], who: null };
    if (!z || z.type !== 'corridor') return res;
    var plan = m55RestorePlan(zid);
    res.blocked = plan.list.map(function (c) { return [c[0], c[1]]; });
    if (!plan.list.length) return res;
    var blocked = plan.blocked;
    var i;
    if (G.guests) for (i = 0; i < G.guests.length; i++) {
      var g = G.guests[i]; if (!g) continue;
      var gx = Math.floor(g.x), gy = Math.floor(g.y);
      if (m55InsideRect(z, gx, gy)) {
        var dest = m55GuestDest(g, z);
        var rt = m55ReachForActor(g, dest, blocked, zid);
        var spot = m55EvacCellFor(z, gx, gy, g, rt.reach, blocked, zid);
        if (!spot) { res.ok = false; res.reject = 'no_evac'; res.who = { kind: 'guest', id: g.id, from: [gx, gy] }; return res; }
        res.evac.push({ who: 'guest', id: g.id, from: [gx, gy], to: [spot.x, spot.y] });
        continue;
      }
      if (!g.path || !g.path.length) continue;
      var hit = false;
      for (var pi = 0; pi < g.path.length; pi++) { if (blocked[g.path[pi].x + ',' + g.path[pi].y]) { hit = true; break; } }
      if (!hit) continue;
      var gd = g.path[g.path.length - 1];
      var np = null;
      try { np = m55BfsFinal(gx, gy, gd.x, gd.y, g, blocked, zid); } catch (eB) { np = null; }
      if (!np) { res.ok = false; res.reject = 'no_reroute'; res.who = { kind: 'guest', id: g.id, from: [gx, gy], to: [gd.x, gd.y] }; return res; }
      res.reroute.push({ who: 'guest', id: g.id, from: [gx, gy], to: [gd.x, gd.y] });
    }
    if (G.staff) for (i = 0; i < G.staff.length; i++) {
      var s = G.staff[i]; if (!s) continue;
      var sx = Math.floor(s.x), sy = Math.floor(s.y);
      if (!m55InsideRect(z, sx, sy)) continue;
      var sd = (s.path && s.path.length) ? s.path[s.path.length - 1] : null;
      if (sd && m55InsideRect(z, sd.x, sd.y)) sd = null;
      var sr = m55ReachForActor(null, sd, blocked, zid);
      var sp = m55EvacCellFor(z, sx, sy, null, sr.reach, blocked, zid);
      if (!sp) { res.ok = false; res.reject = 'no_evac'; res.who = { kind: 'staff', id: s.id, from: [sx, sy] }; return res; }
      res.evac.push({ who: 'staff', id: s.id, from: [sx, sy], to: [sp.x, sp.y] });
    }
    return res;
  }
  /* 재계획 BFS 가 실패했을 때: 벽을 통과하는 기존 경로를 지우고 출구로 재계획, 그것도 안 되면 안전 정지 */
  function m55GuestSafeStop(g, dest) {
    var ep = null;
    try { ep = (typeof pathToEntry === 'function') ? pathToEntry(g) : null; } catch (e0) { ep = null; }
    if (ep && ep.length) {
      g.path = ep; g.state = 'toExit';
      try { g.bubble = '↩ 돌아갈게요'; g.bubbleT = 2; } catch (e1) {}
      m55Stat.safeStops++;
      return 'exit';
    }
    g.path = []; g.state = 'stuck';
    try { g.bubble = '🚧 길이 막혔어요'; g.bubbleT = 3; } catch (e2) {}
    m55Stat.safeStops++;
    return 'stuck';
  }
  function m55EvacuateFromZone(z) {
    var moved = [];
    if (!z) return moved;
    var zid = z.id;
    try {
      if (G.guests) for (var i = 0; i < G.guests.length; i++) {
        var g = G.guests[i]; if (!g) continue;
        var gx = Math.floor(g.x), gy = Math.floor(g.y);
        if (!m55InsideRect(z, gx, gy)) continue;
        var dest = m55GuestDest(g, z);
        var rt = m55ReachForActor(g, dest, null, zid);
        var spot = m55EvacCellFor(z, gx, gy, g, rt.reach, null, zid);
        if (!spot) { m55Stat.evacStuck++; continue; }        /* 이동 불가: 고립 칸으로 순간이동시키지 않는다 */
        g.x = spot.x + 0.5; g.y = spot.y + 0.5;
        var np = null;
        if (dest) { try { np = bfsPath(spot.x, spot.y, dest.x, dest.y, g); } catch (e0) { np = null; } }
        if (np) g.path = np;
        else { m55GuestSafeStop(g, dest); }
        moved.push({ who: 'guest', id: g.id, from: [gx, gy], to: [spot.x, spot.y] });
      }
      if (G.staff) for (var j = 0; j < G.staff.length; j++) {
        var s = G.staff[j]; if (!s) continue;
        var sx = Math.floor(s.x), sy = Math.floor(s.y);
        if (!m55InsideRect(z, sx, sy)) continue;
        var sd = (s.path && s.path.length) ? s.path[s.path.length - 1] : null;
        if (sd && m55InsideRect(z, sd.x, sd.y)) sd = null;
        var sr = m55ReachForActor(null, sd, null, zid);
        var sp = m55EvacCellFor(z, sx, sy, null, sr.reach, null, zid);
        if (!sp) { m55Stat.evacStuck++; continue; }
        s.x = sp.x + 0.5; s.y = sp.y + 0.5;
        s.path = []; s.state = 'idle'; s.bubble = ''; s.bubbleT = 0;
        if (s.jobId) { try { var jj = jobById(s.jobId); if (jj) { jj.state = 'queued'; jj.assignedStaffId = null; } } catch (e1) {} s.jobId = null; }
        moved.push({ who: 'staff', id: s.id, from: [sx, sy], to: [sp.x, sp.y] });
      }
    } catch (e) {}
    return moved;
  }
  function m55RerouteCrossing(restSet) {
    var n = 0;
    try {
      if (G.guests) for (var i = 0; i < G.guests.length; i++) {
        var g = G.guests[i]; if (!g || !g.path || !g.path.length) continue;
        var hit = false;
        for (var pi = 0; pi < g.path.length; pi++) { if (restSet[g.path[pi].x + ',' + g.path[pi].y]) { hit = true; break; } }
        if (!hit) continue;
        var dest = g.path[g.path.length - 1];
        var np = null; try { np = bfsPath(Math.floor(g.x), Math.floor(g.y), dest.x, dest.y, g); } catch (e0) { np = null; }
        if (np) {   /* 방어: 새 경로에도 복원 벽 칸이 있으면 실패로 본다 */
          for (var ni = 0; ni < np.length; ni++) { if (restSet[np[ni].x + ',' + np[ni].y]) { np = null; break; } }
        }
        if (np) { g.path = np; n++; }
        else {
          /* M5.7 P0 — 재계획 BFS 실패 시 복원 벽을 통과하는 기존 경로를 절대 유지하지 않는다 */
          try { m55GuestSafeStop(g, dest); } catch (eS) { g.path = []; g.state = 'stuck'; }
          m55Stat.rerouteBlocked++;
          n++;
        }
      }
      if (G.staff) for (var j = 0; j < G.staff.length; j++) {
        var s = G.staff[j]; if (!s || !s.path || !s.path.length) continue;
        var hit2 = false;
        for (var pj = 0; pj < s.path.length; pj++) { if (restSet[s.path[pj].x + ',' + s.path[pj].y]) { hit2 = true; break; } }
        if (!hit2) continue;
        s.path = []; s.state = 'idle';
        if (s.jobId) { try { var jj = jobById(s.jobId); if (jj) { jj.state = 'queued'; jj.assignedStaffId = null; } } catch (e1) {} s.jobId = null; }
        n++;
      }
    } catch (e) {}
    return n;
  }
  function m55OnZoneRemoved(z, zid) {
    var st = m55State();
    if (!st.links.length) return;
    var out = { restored: [], blocked: [] }; var removedZone = z;
    var keep = [];
    for (var i = 0; i < st.links.length; i++) {
      var L = st.links[i];
      if (!L || !L.cells) continue;
      if (L.b === zid) {
        var az = zoneById(L.a);
        if (!az || az.type !== 'corridor') { m55Stat.pruned++; continue; }
        var o1 = { restored: [], blocked: [] };
        for (var k = 0; k < L.cells.length; k++) m55TryRestoreCell(L.cells[k][0], L.cells[k][1], o1);
        out.restored = out.restored.concat(o1.restored); out.blocked = out.blocked.concat(o1.blocked);
        if (o1.restored.length || o1.blocked.length) keep.push(L);   /* 되돌리기 대비 링크 유지 */
        continue;
      }
      if (L.a === zid) {
        var bz = zoneById(L.b);
        if (!bz || bz.type !== 'corridor') { m55Stat.pruned++; continue; }
        var okLink = false;
        for (var c0 = 0; c0 < L.cells.length; c0++) { if (ZONE_AT.get(m55Key(L.cells[c0][0], L.cells[c0][1])) === L.b) { okLink = true; break; } }
        if (!okLink) { m55Stat.pruned++; continue; }
        var o2 = { restored: [], blocked: [] };
        for (var c1 = 0; c1 < L.cells.length; c1++) {
          var ax = L.cells[c1][2], ay = L.cells[c1][3];
          if (ax === null || ax === undefined || ay === null || ay === undefined) continue;
          m55TryRestoreCell(ax, ay, o2);
        }
        out.restored = out.restored.concat(o2.restored); out.blocked = out.blocked.concat(o2.blocked);
        if (o2.restored.length || o2.blocked.length) keep.push(L);
        continue;
      }
      keep.push(L);
    }
    st.links = keep;
    var restSet = {};
    for (var ri = 0; ri < out.restored.length; ri++) restSet[out.restored[ri][0] + ',' + out.restored[ri][1]] = 1;
    var evacuated = [];
    if (out.restored.length && removedZone) {
      try { evacuated = m55EvacuateFromZone(removedZone); } catch (eEv) { evacuated = []; }
      if (evacuated.length) m55Stat.evacuated += evacuated.length;
      try { var rr = m55RerouteCrossing(restSet); if (rr) m55Stat.rerouted += rr; } catch (eRr) {}
    }
    if (out.restored.length || out.blocked.length) {
      m55Stat.restores += out.restored.length;
      m55Stat.restoreBlocked += out.blocked.length;
      m55Last.restore = { at: Date.now(), zoneId: zid, restored: out.restored.slice(), blocked: out.blocked.slice(), evacuated: evacuated.slice() };
      try { bumpTopology(); } catch (eB) {}
      try { saveState(true); } catch (eS) {}
      try {
        if (out.blocked.length) {
          showToast('⚠️ 복원 자리에 가구·사람이 있어 ' + out.blocked.length + '칸은 그대로 둬요' + (out.restored.length ? (' · 벽 ' + out.restored.length + '칸 복원') : ''));
        } else {
          showToast('🧱 복도 철거 · 노출된 경계에 벽 ' + out.restored.length + '칸 복원했어요');
        }
      } catch (eT) {}
    }
  }
  var __m55PrevEraseZone = eraseZone;
  eraseZone = function (zid) {
    var z = null;
    try { z = zoneById(zid); } catch (e0) {}
    try {
      if (z && z.type === 'corridor') {
        var pc = m55PrecheckErase(z, zid);
        m55Last.precheck = { at: Date.now(), zoneId: zid, ok: pc.ok, reject: pc.reject || '', blocked: pc.blocked.slice(), evac: pc.evac.slice(), who: pc.who || null };
        if (!pc.ok) {
          /* M5.7 P0 — 연결된 대피칸이 없거나 손님 재계획이 불가능하면 철거 자체를 사전 거부 */
          m55Stat.eraseRejected++;
          if (pc.reject === 'no_evac') m55Stat.evacBlocked++; else m55Stat.rerouteBlocked++;
          try { showToast(pc.reject === 'no_evac' ? '🚫 대피할 곳이 없어 복도는 철거할 수 없어요' : '🚫 손님이 지나갈 길이 막혀 복도는 철거할 수 없어요'); } catch (eT) {}
          return false;
        }
      }
    } catch (eP) {}
    var r = __m55PrevEraseZone.apply(this, arguments);
    if (r) { try { m55OnZoneRemoved(z, zid); } catch (e1) {} }
    return r;
  };

  /* ---------------- 7) 저장/복원: G.m55(연결 링크) 보존 ---------------- */
  try {
    var __m55PrevSnap = snapshot;
    snapshot = function () {
      var s = __m55PrevSnap.apply(this, arguments);
      try { if (G && s) s.m55 = G.m55 ? JSON.parse(JSON.stringify(G.m55)) : null; } catch (e0) {}
      return s;
    };
    var __m55PrevRestore = restoreSnap;
    restoreSnap = function (snap) {
      var ok = __m55PrevRestore.apply(this, arguments);
      try {
        if (ok) {
          G.m55 = (snap && snap.m55 && typeof snap.m55 === 'object') ? snap.m55 : {};
          if (!Array.isArray(G.m55.links)) G.m55.links = [];
        }
      } catch (e1) {}
      return ok;
    };
  } catch (eSnap55) {}

  /* M5.7 P0 — 복원 벽을 플레이어가 다시 유료로 지으면(벽 칠하기·철거) noRefund 표시를 해제 */
  try {
    var __m55PrevPaintTileNr = paintTile;
    paintTile = function (tx, ty, kind) {
      var r = __m55PrevPaintTileNr.apply(this, arguments);
      try { if (r && kind === 'wall') m55ClearNoRefund(tx, ty); } catch (e0) {}
      return r;
    };
    var __m55PrevDemolishTileNr = demolishTile;
    demolishTile = function (tx, ty) {
      var r = __m55PrevDemolishTileNr.apply(this, arguments);
      try { if (r) m55ClearNoRefund(tx, ty); } catch (e1) {}
      return r;
    };
  } catch (eNrWrap55) {}

  /* ---------------- 8) 테스트 · 진단 API ---------------- */
  try {
    window.__HA_M55__ = {
      build: 'M6.3.1',
      isNoRefund: function (x, y) { return m55IsNoRefund(x, y); },
      restoredCells: function () { try { return Object.keys((G.m55 && G.m55.restored) || {}).sort(); } catch (e) { return []; } },
      hint: M55_HINT,
      toastCooldownMs: M55_TOAST_CD_MS,
      quote: function (key, x1, y1) {
        var p = (typeof M43_PRESET_BY_KEY !== 'undefined') ? M43_PRESET_BY_KEY[key] : null;
        if (!p) return null;
        var rect = { x1: x1, y1: y1, x2: x1 + p.w - 1, y2: y1 + p.h - 1 };
        var q = m43PresetQuote(p, rect);
        return m55QuoteSummary(q);
      },
      quoteAt: function (rect) {
        var p = (typeof M43_PRESET_BY_KEY !== 'undefined') ? M43_PRESET_BY_KEY['corridor'] : null;
        if (!p) return null;
        var q = m43PresetQuote(p, rect);
        return m55QuoteSummary(q);
      },
      bestSpot: function () {
        var p = (typeof M43_PRESET_BY_KEY !== 'undefined') ? M43_PRESET_BY_KEY['corridor'] : null;
        if (!p) return null;
        var b = m55BestSpot(p);
        if (!b) return null;
        return { rect: b.rect, score: b.score, total: b.quote.total, connected: !!b.quote.m55Connected,
          openCells: (b.quote.m55OpenCells || []).map(function (c) { return [c[0], c[1]]; }),
          sharedEdges: b.quote.m55SharedEdges || 0, door: b.quote.door || null };
      },
      links: function () { try { return m55Deep(m55State().links) || []; } catch (e) { return []; } },
      state: function () { return Object.assign({}, m55Stat); },
      last: function () { return m55Deep(m55Last); },
      lastToast: function () { return m55LastToast ? { msg: m55LastToast.msg, at: m55LastToast.at } : null; },
      resetToast: function () { m55LastToast = null; return true; },
      resetStats: function () { for (var k in m55Stat) m55Stat[k] = 0; m55Last = { quote: null, build: null, restore: null, precheck: null }; m55LastToast = null; return true; },
      precheckErase: function (zid) { try { var z = zoneById(zid); return z ? m55PrecheckErase(z, zid) : null; } catch (e) { return null; } },
      rerouteCrossing: function (restSet) { return m55RerouteCrossing(restSet || {}); },
      reachFinal: function (tx, ty, asGuest, blocked) { try { return Object.keys(m55ReachFinal(tx, ty, asGuest ? { isGuest: true } : null, blocked || null, null)); } catch (e) { return []; } },
      path: function (sx, sy, tx, ty, asGuest) {
        try {
          var actor = asGuest ? { isGuest: true } : null;
          var pp = bfsPath(sx, sy, tx, ty, actor);
          if (!pp) return null;
          return pp.map(function (c) { return [c.x, c.y]; });
        } catch (e) { return null; }
      },
      canWalkAt: function (x, y, asGuest) { try { return canWalk(x, y, asGuest ? { isGuest: true } : null); } catch (e) { return false; } },
      zoneAt: function (x, y) { try { var z = zoneAt(x, y); return z ? { id: z.id, type: z.type, status: z.status, reasons: (z.reasonCodes || []).slice() } : null; } catch (e) { return null; } },
      corridorZones: function () {
        try { return G.zones.filter(function (z) { return z.type === 'corridor'; }).map(function (z) { return { id: z.id, name: z.name, r: [z.x1, z.y1, z.x2, z.y2], status: z.status, reasons: (z.reasonCodes || []).slice() }; }); } catch (e) { return []; }
      }
    };
  } catch (eAPI55) {}
