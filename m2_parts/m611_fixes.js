
  /* ==================================================================
   * M6.1.1 — GPT #484 P0(층간 식당 유령 서비스) + P1 5건 + 뮤즈 #483 P1 3건
   *   A. m51 식당·바 등 서비스 전 경로에 floorId+zoneId+instUid 강제:
   *      chooseService(같은 층 우선) · 착석 경로(seatPath) · 도착층/대상 검증 ·
   *      주문/서빙/결제 전 검증 · 로드 시 유령 상태 정리
   *   B1. 미완공 엘리베이터 고객 탑승 차단(시공 인력만 임시 허용) — m61 transits.ready
   *   B2. elevTrips/trips 실제 도착 1회당 +1 — m61ElevTick
   *   B3. 층 레일 44px 최소 유지 + 우측 6px 여백 — m61RailFit/CSS
   *   B4. 5F 완공 로드맵 문구 · 상층 빈 층 안내 문구 분리 — m611UpdateRoadmapCopy / m3_view
   *   B5. dirty 청소 중 missing_furniture 잔재 제거 — m602 전 층 + 캔버스 배지
   *   C1. 검사창 열림 시 엘리베이터 배지 왼쪽 모서리로(z-index 아래)
   *   C2. 계절 배너·토스트·알약 겹침 0px — m611FixTopOverlays
   *   C3. 'N층 여는 비용' 용어 + 비용 글자 크기/대비 — m61ShowFloorCard/CSS
   * ================================================================== */
  var m611Win = (typeof window !== 'undefined');
  var m611Dom = m611Win && (typeof document !== 'undefined');
  var M611 = {
    stats: { seatPaths: 0, reroutes: 0, ghostBlocked: 0, ghostLoadClean: 0, ghostServeBlocked: 0, missingClean: 0, overlayFixes: 0, pathReused: 0, pathRecomputed: 0 },
    lastSeatPath: null, lastGhost: null
  };
  function m611Stat(k, extra) { try { M611.stats[k] = (M611.stats[k] || 0) + 1; if (extra) M611.stats['last_' + k] = extra; } catch (e) {} }
  function m611Now() { try { return (typeof G !== 'undefined' && G && typeof G.gameTime === 'number') ? G.gameTime : 0; } catch (e) { return 0; } }

  /* ---------------- 1) 층 인식 경로: 좌석 슬롯 경로 · 전 층 도달성 ---------------- */
  function m611SeatPath(fromF, gx, gy, inst, seatIdx, actor) {
    try {
      if (!inst) return null;
      var toF = (typeof inst.floorId === 'number') ? (inst.floorId | 0) : 0;
      var ff = (typeof fromF === 'number') ? (fromF | 0) : 0;
      var st = m61WalkableNearF(ff, Math.round(gx), Math.round(gy), actor);
      if (!st) return null;
      var acc = instAccess(inst).filter(function (c) { return m61CanWalk(toF, c[0], c[1], actor); });
      if (!acc.length) return null;
      var n = acc.length, k0 = (((seatIdx | 0) % n) + n) % n;
      for (var k = 0; k < n; k++) {
        var c = acc[(k0 + k) % n];
        var p = m61FindPath(ff, st.x, st.y, toF, c[0], c[1], actor);
        if (p) {
          M611.stats.seatPaths++;
          M611.lastSeatPath = { fromF: ff, toF: toF, uid: inst.uid, seat: seatIdx | 0, len: p.length, crossesFloor: p.some(function (s) { return typeof s.f === 'number'; }), at: m611Now() };
          return { path: p, stand: { x: c[0], y: c[1] }, fromF: ff, toF: toF };
        }
      }
    } catch (e) {}
    return null;
  }

  var m611ReachCache = { key: '', maps: null };
  function m611ReachMaps() {
    try {
      if (!M61.ready) return null;
      var W = G.cols, H = G.rows, N = W * H;
      var sig = String(G.repRev || 0) + '|' + W + 'x' + H + '|' + M61.floors.map(function (fl) { return fl && fl.unlocked ? 1 : 0; }).join('') + '|' +
        M61.transits.map(function (a) { return a.map(function (t) { return (t.ok ? 1 : 0) + (t.ready ? 2 : 0) + (t.access ? t.access.length : 0); }).join('-'); }).join(';');
      if (m611ReachCache.key === sig && m611ReachCache.maps) return m611ReachCache.maps;
      var maps = []; for (var f0 = 0; f0 < 5; f0++) maps.push(new Uint8Array(N));
      var st0 = m61WalkableNearF(0, G.entry.x, G.entry.y, null);
      if (!st0) { m611ReachCache = { key: sig, maps: maps }; return maps; }
      var seen = new Uint8Array(5 * N), q = [st0.y * W + st0.x]; seen[q[0]] = 1;
      for (var qi = 0; qi < q.length; qi++) {
        var cur = q[qi], f = Math.floor(cur / N), rem = cur - f * N, cx = rem % W, cy = (rem - cx) / W;
        for (var di = 0; di < 4; di++) {
          var nx = cx + DIRS[di][0], ny = cy + DIRS[di][1];
          if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
          var nk = f * N + ny * W + nx; if (seen[nk]) continue;
          if (!m61CanWalk(f, nx, ny, null)) continue;
          seen[nk] = 1; q.push(nk);
        }
        var trs = M61.transits[f] || [];
        for (var ti = 0; ti < trs.length; ti++) {
          var tr = trs[ti]; if (!m61CanUseTransit(tr, null)) continue;
          var isAcc = false;
          for (var ai = 0; ai < tr.access.length; ai++) if (tr.access[ai][0] === cx && tr.access[ai][1] === cy) { isAcc = true; break; }
          if (!isAcc) continue;
          for (var dv = -1; dv <= 1; dv += 2) {
            var f2 = f + dv; if (f2 < 0 || f2 > 4) continue;
            if (!M61.floors[f2] || !M61.floors[f2].unlocked) continue;
            var trs2 = M61.transits[f2] || [];
            for (var tj = 0; tj < trs2.length; tj++) {
              var tr2 = trs2[tj]; if (!m61CanUseTransit(tr2, null)) continue;
              for (var aj = 0; aj < tr2.access.length; aj++) {
                var ax = tr2.access[aj][0], ay = tr2.access[aj][1];
                if (!m61CanWalk(f2, ax, ay, null)) continue;
                var nk2 = f2 * N + ay * W + ax; if (seen[nk2]) continue;
                seen[nk2] = 1; q.push(nk2);
              }
            }
          }
        }
      }
      for (var f3 = 0; f3 < 5; f3++) for (var i3 = 0; i3 < N; i3++) maps[f3][i3] = seen[f3 * N + i3];
      m611ReachCache = { key: sig, maps: maps };
      return maps;
    } catch (e) { return null; }
  }
  function m611ReachAt(f, x, y) {
    try {
      var maps = m611ReachMaps(); if (!maps) return false;
      var ff = (typeof f === 'number') ? (f | 0) : (M61.ctx | 0);
      if (!maps[ff] || x < 0 || y < 0 || x >= G.cols || y >= G.rows) return false;
      return !!maps[ff][y * G.cols + x];
    } catch (e) { return false; }
  }

  /* ---------------- 2) 손님 액터의 층 우선(floorId) 강제 ---------------- */
  var __m611PrevWalkableNear = walkableNear;
  walkableNear = function (x, y, actor) {
    if (M61.ready && actor && actor.isGuest && typeof actor.floor === 'number') return m61WalkableNearF(actor.floor | 0, x, y, actor);
    return __m611PrevWalkableNear.apply(this, arguments);
  };
  canWalk = function (x, y, actor) {
    if (!M61.ready) return false;
    var f = M61.ctx | 0;
    if (actor && actor.isGuest) {
      if (typeof actor.floor === 'number') f = actor.floor | 0;
      else if (actor.zoneId) { var z = M61.zoneAll.get(actor.zoneId); if (z) f = z.floorId | 0; }
    } else if (M61.tgtF != null) f = M61.tgtF | 0;
    return m61CanWalk(f, x, y, actor);
  };
  bfsPath = function (sx, sy, tx, ty, actor) {
    if (!M61.ready) return null;
    if (!inBounds(sx, sy) || !inBounds(tx, ty)) return null;
    var fromF = M61.ctx | 0;
    if (actor && actor.isGuest && typeof actor.floor === 'number') fromF = actor.floor | 0;
    var toF = fromF;
    if (M61.tgtF != null) toF = M61.tgtF | 0;
    else if (actor && actor.isGuest && actor.zoneId) { var az = M61.zoneAll.get(actor.zoneId); if (az) toF = az.floorId | 0; }
    if (sx === tx && sy === ty) return (toF === fromF) ? [] : m61DijkstraMulti(fromF, sx, sy, toF, tx, ty, actor);
    if (toF === fromF) {
      if (M61.floors[fromF] && !M61.floors[fromF].unlocked) return null;
      return m61DijkstraFloor(fromF, sx, sy, tx, ty, actor);
    }
    return m61DijkstraMulti(fromF, sx, sy, toF, tx, ty, actor);
  };

  /* 체크인: 손님이 서 있는 층(1F 프런트)에서 방 경로를 계산하도록 ctx 고정 */
  var __m611PrevGuestCheckin = guestCheckin;
  guestCheckin = function (g) {
    if (!M61.ready || !g) return __m611PrevGuestCheckin.apply(this, arguments);
    var prev = M61.ctx | 0;
    var gf = (typeof g.floor === 'number') ? g.floor | 0 : 0;
    if (M61.ctx !== gf) m61UseFloor(gf);
    try { return __m611PrevGuestCheckin.apply(this, arguments); }
    finally { try { if (M61.ctx !== prev && M61.floors[prev]) m61UseFloor(prev); } catch (ePrev) {} }
  };

  /* ---------------- 3) 서비스 상태 안전망: 다른 층 유령 서빙·결제 차단 ---------------- */
  var __m611PrevServeDone = serveDone;
  serveDone = function (j) {
    try {
      if (j && j.m51) return __m611PrevServeDone.apply(this, arguments);   /* m51 요리·픽업·서빙 작업은 m51ServeNow 가 검증·결제 */
      var g = G.guests.find(function (x) { return x.id === j.guestId; });
      var inst = instByUid(j.targetUid);
      var z = j.zoneId ? zoneById(j.zoneId) : (inst ? ((__HA_M61__ && __HA_M61__.anyZoneAtInst) ? __HA_M61__.anyZoneAtInst(inst) : null) : null);
      if (g && inst) {
        var tf = (typeof inst.floorId === 'number') ? (inst.floorId | 0) : 0;
        if ((g.floor | 0) !== tf || (g.serviceUid && g.serviceUid !== inst.uid) || (g.serviceZoneId && z && g.serviceZoneId !== z.id)) {
          m611Stat('ghostServeBlocked', { gid: g.id, gfloor: g.floor | 0, instFloor: tf, uid: inst.uid, zid: z ? z.id : null });
          M611.lastGhost = { kind: 'serveDone', gid: g.id, gfloor: g.floor | 0, instFloor: tf, at: m611Now() };
          return;
        }
      }
    } catch (e) {}
    return __m611PrevServeDone.apply(this, arguments);
  };

  function m611ValidateServiceStates() {
    if (!M61.ready || typeof G === 'undefined' || !G || !G.guests) return 0;
    var fixed = 0;
    for (var i = 0; i < G.guests.length; i++) {
      var g = G.guests[i]; if (!g) continue;
      if (g.m51) continue;   /* m51 식당 루프는 m51Tick 내부 검증 */
      if (g.serviceType === 'restaurant') continue;   /* m51 편입 직전(toService) 레스토랑은 m51Begin 이 층 검증 */
      var st = g.state;
      if (st !== 'waitServe' && st !== 'using' && st !== 'toService') continue;
      if (!g.serviceUid && !g.serviceZoneId) continue;
      var inst = g.serviceUid ? instByUid(g.serviceUid) : null;
      var z = g.serviceZoneId ? zoneById(g.serviceZoneId) : null;
      var tf = inst ? ((typeof inst.floorId === 'number') ? (inst.floorId | 0) : 0) : (z ? ((typeof z.floorId === 'number') ? (z.floorId | 0) : 0) : -1);
      if (!inst || !z || tf < 0) {
        try { finishServiceUse(g); } catch (e0) {}
        try { startExit(g); } catch (e1) {}
        fixed++; m611Stat('ghostBlocked', { gid: g.id, kind: 'noTarget', state: st });
        continue;
      }
      if (st === 'toService') {
        if ((g.floor | 0) !== tf) {
          /* M6.1.2 — 층간 바·식당 이동 중 매 틱 경로 재계산 금지: 목표(serviceUid/zone)·층·토폴로지가 그대로면
           * 이미 계산된 상층행 경로를 재사용한다 (목표 변경 · 블록(repRev) · 층 이동 완료 시에만 재계산). */
          var sig = String(g.serviceUid || '') + '|' + String(g.serviceZoneId || '') + '|' + (g.floor | 0) + '|' + (G.repRev || 0);
          if (g.path && g.path.length && g.m612PathSig === sig) {
            m611Stat('pathReused');
            continue;
          }
          var r = null;
          try { r = m61FindPathToInst(g.floor | 0, g.x, g.y, inst, g); } catch (eR) { r = null; }
          m611Stat('pathRecomputed');
          if (r && r.path) { g.path = r.path; g.m612PathSig = sig; fixed++; m611Stat('reroutes', { gid: g.id, from: g.floor | 0, to: tf }); }
          else { try { finishServiceUse(g); } catch (e2) {} try { startExit(g); } catch (e3) {} fixed++; m611Stat('ghostBlocked', { gid: g.id, kind: 'noPath', state: st }); }
        }
      } else if ((g.floor | 0) !== tf) {
        /* 다른 층에서 waitServe/using = 유령 서비스 → 좌석 반납·결제 없이 정리 */
        try { finishServiceUse(g); } catch (e4) {}
        try { startExit(g); } catch (e5) {}
        fixed++; m611Stat('ghostBlocked', { gid: g.id, kind: 'wrongFloor', state: st, gfloor: g.floor | 0, targetFloor: tf });
        M611.lastGhost = { kind: 'serviceState', gid: g.id, state: st, gfloor: g.floor | 0, targetFloor: tf, at: m611Now() };
      }
    }
    return fixed;
  }

  function m611CleanupGhostsOnLoad() {
    if (!M61.ready || typeof G === 'undefined' || !G || !G.guests) return 0;
    var n = 0;
    for (var i = 0; i < G.guests.length; i++) {
      var g = G.guests[i]; if (!g) continue;
      if (typeof g.floor !== 'number') g.floor = 0;
      if (g.state === 'm51' || g.m51) continue;   /* m51Tick·m51Begin 이 층 검증으로 재경로/취소 */
      if (g.serviceUid && (g.state === 'waitServe' || g.state === 'using' || g.state === 'toService')) {
        var inst = instByUid(g.serviceUid); var z = g.serviceZoneId ? zoneById(g.serviceZoneId) : null;
        var tf = inst ? ((typeof inst.floorId === 'number') ? (inst.floorId | 0) : 0) : (z ? ((typeof z.floorId === 'number') ? (z.floorId | 0) : 0) : -1);
        if (!inst || !z || tf < 0 || (g.state !== 'toService' && (g.floor | 0) !== tf)) {
          try { finishServiceUse(g); } catch (e0) {}
          try { startExit(g); } catch (e1) {}
          n++; m611Stat('ghostLoadClean', { gid: g.id, gfloor: g.floor | 0, targetFloor: tf, state: g.state });
        }
      }
    }
    return n;
  }
  var __m611PrevRestoreSnap = restoreSnap;
  restoreSnap = function (snap) {
    var r = __m611PrevRestoreSnap.apply(this, arguments);
    try { if (r && M61.ready) { m611CleanupGhostsOnLoad(); m611SyncRoomStatusAll(); } } catch (e0) {}
    return r;
  };

  /* ---------------- 4) dirty 청소 중 missing_furniture 잔재 제거(전 층) ---------------- */
  function m611SyncRoomStatusAll() {
    try {
      if (!M61.ready || typeof G === 'undefined' || !G) return 0;
      var fixed = 0;
      var list = [];
      try { M61.zoneAll.forEach(function (z) { list.push(z); }); } catch (e0) { list = G.zones || []; }
      for (var i = 0; i < list.length; i++) {
        var z = list[i]; if (!z || z.type !== 'room') continue;
        var cj = 0;
        try {
          if (typeof window !== 'undefined' && window.__HA_M602__ && __HA_M602__.zoneCleanJobs) cj = __HA_M602__.zoneCleanJobs(z.id).length;
        } catch (e1) {}
        var rcs = z.reasonCodes || [];
        if (cj > 0 && rcs.indexOf('missing_furniture') !== -1) {
          z.reasonCodes = rcs.filter(function (r) { return r !== 'missing_furniture'; });
          if (!z.reasonCodes.length) { z.status = 'valid'; z.m602SoftCleaning = true; }
          fixed++; m611Stat('missingClean', { zid: z.id, jobs: cj, at: m611Now() });
        }
      }
      return fixed;
    } catch (e) { return 0; }
  }

  /* ---------------- 5) 매 틱 updateGuests 래핑(검증 + ctx 복원) ---------------- */
  var __m611PrevUpdateGuests = updateGuests;
  updateGuests = function (dt) {
    var r = __m611PrevUpdateGuests.apply(this, arguments);
    try { m611ValidateServiceStates(); } catch (e0) {}
    try { if (M61.ready && (M61.ctx | 0) !== (M61.active | 0)) m61UseFloor(M61.active | 0); } catch (e1) {}
    return r;
  };

  /* ---------------- 6) 오버레이 겹침 정리: 계절 배너 ↔ 알약 ↔ 토스트 ---------------- */
  var m611OverlayScheduled = false;
  function m611FixTopOverlays() {
    try {
      if (!m611Dom) return;
      var vp = document.getElementById('viewport'); if (!vp) return;
      var vr = vp.getBoundingClientRect();
      var alert = document.getElementById('alertStrip');
      var alertBottom = -1;
      if (alert && alert.children && alert.children.length) {
        var csA = getComputedStyle(alert);
        if (csA.display !== 'none' && csA.visibility !== 'hidden') {
          var ar = alert.getBoundingClientRect();
          if (ar.height > 1 && ar.width > 1) alertBottom = ar.bottom;
        }
      }
      var toast = document.getElementById('toast');
      var toastRect = null;
      if (toast && toast.classList && toast.classList.contains('show')) {
        var tr0 = toast.getBoundingClientRect();
        if (tr0.height > 1 && tr0.width > 1) toastRect = tr0;
      }
      var banner = document.getElementById('m59SeasonBanner');
      if (banner && !banner.hidden) {
        var csB = getComputedStyle(banner);
        if (csB.display !== 'none' && csB.visibility !== 'hidden') {
          var topRel = 30;
          if (alertBottom > 0) topRel = Math.max(topRel, Math.round(alertBottom - vr.top + 6));
          /* 토스트가 열려 있고 배너와 가로로 겹치면 토스트 아래로 */
          if (toastRect) {
            var br0 = banner.getBoundingClientRect();
            var horiz = Math.min(br0.right, toastRect.right) - Math.max(br0.left, toastRect.left);
            if (horiz > 1) {
              var wantT = Math.ceil(toastRect.bottom - vr.top + 4);
              if (topRel < wantT && (vr.top + topRel + br0.height) > toastRect.top) topRel = wantT;
            }
          }
          if (banner.style.top !== topRel + 'px') banner.style.top = topRel + 'px';
          M611.stats.overlayFixes++;
        }
      }
    } catch (e) {}
  }
  function m611ScheduleOverlay() {
    if (m611OverlayScheduled) return;
    m611OverlayScheduled = true;
    try {
      requestAnimationFrame(function () { m611OverlayScheduled = false; try { m611FixTopOverlays(); } catch (e) {} });
    } catch (e2) { m611OverlayScheduled = false; }
  }

  /* ---------------- 7) 엘리베이터 배지: 검사창 열리면 왼쪽 모서리(z-index 아래) ---------------- */
  var __m611PrevElevBadge = m61UpdateElevBadge;
  m61UpdateElevBadge = function () {
    try { __m611PrevElevBadge.apply(this, arguments); } catch (e0) {}
    try { m611AdjustElevBadge(); } catch (e1) {}
  };
  function m611AdjustElevBadge() {
    try {
      if (!m611Dom) return;
      var b = document.getElementById('m61ElevBadge'); if (!b) return;
      var corner = false;
      var ip = document.getElementById('inspectPanel');
      if (ip && ip.classList && ip.classList.contains('show')) {
        var cs = getComputedStyle(ip);
        if (cs.display !== 'none' && cs.visibility !== 'hidden') corner = true;
      }
      if (corner !== b.classList.contains('m611-corner')) b.classList.toggle('m611-corner', corner);
    } catch (e) {}
  }

  /* ---------------- 8) 로드맵 문구: 5F 완공 시 '5F 완공! · 자유 확장 중' ---------------- */
  function m611UpdateRoadmapCopy() {
    try {
      if (!M61.ready) return;
      var fl4 = M61.floors[4];
      if (!fl4 || !fl4.unlocked) return;
      var el = document.getElementById('m601RoadmapText');
      if (el) {
        var txt = el.textContent || '';
        if (txt.indexOf('1F→5F') !== -1) {
          var stars = 3; try { stars = (typeof repStars === 'function') ? repStars() : 3; } catch (e1) {}
          stars = Math.round(stars * 10) / 10;
          var target = stars < 4.5 ? 4.5 : 5.0;
          el.textContent = '⭐' + stars.toFixed(1) + '→' + target.toFixed(1) + ' · 🏆 5F 완공! · 자유 확장 중';
        }
      }
      var rp = document.getElementById('m601RoadmapPill');
      if (rp && rp.title && rp.title.indexOf('1F → 5F 예정') !== -1) rp.title = rp.title.replace('층수 1F → 5F 예정 (M6.1)', '5F 완공! · 자유 확장 중');
    } catch (e) {}
  }

  /* ---------------- 9) updateHud 래핑(가장 바깥) ---------------- */
  var __m611PrevUpdateHud = updateHud;
  updateHud = function () {
    var r = __m611PrevUpdateHud.apply(this, arguments);
    try { m611UpdateRoadmapCopy(); } catch (e0) {}
    try { m611SyncRoomStatusAll(); } catch (e1) {}
    try { m611FixTopOverlays(); } catch (e2) {}
    try { m611AdjustElevBadge(); } catch (e3) {}
    return r;
  };
  try {
    if (typeof showToast === 'function') {
      var __m611PrevShowToast = showToast;
      showToast = function () { var r = __m611PrevShowToast.apply(this, arguments); try { m611FixTopOverlays(); m611ScheduleOverlay(); } catch (e) {} return r; };
    }
  } catch (eST) {}

  /* ---------------- 10) 공개 API (M6.1.1) ---------------- */
  try {
    if (m611Win) {
      try { if (window.__HA_M61__) { window.__HA_M61__.seatPath = m611SeatPath; window.__HA_M61__.reachAt = m611ReachAt; } } catch (eA0) {}
      window.__HA_M611__ = {
        build: 'M6.3.1',
        stats: function () { return JSON.parse(JSON.stringify(M611.stats)); },
        lastSeatPath: function () { return M611.lastSeatPath ? JSON.parse(JSON.stringify(M611.lastSeatPath)) : null; },
        lastGhost: function () { return M611.lastGhost ? JSON.parse(JSON.stringify(M611.lastGhost)) : null; },
        bump: function (k, extra) { m611Stat(k, extra); },
        pingElev: function (text) { try { var E = M61.elev; var now = m611Now(); E.display = { text: text || '▼3F', floor: 2, kind: 'move', at: now, until: now + 5.0 }; try { m61UpdateElevBadge(); } catch (e0) {} return true; } catch (e) { return false; } },
        seatPath: m611SeatPath,
        reachAt: m611ReachAt,
        fixTopOverlays: m611FixTopOverlays,
        syncRoomStatusAll: m611SyncRoomStatusAll,
        validateServices: m611ValidateServiceStates,
        cleanupGhosts: m611CleanupGhostsOnLoad,
        elevReadyAt: m61ElevReadyAt,
        resetStats: function () { M611.stats = { seatPaths: 0, reroutes: 0, ghostBlocked: 0, ghostLoadClean: 0, ghostServeBlocked: 0, missingClean: 0, overlayFixes: 0, pathReused: 0, pathRecomputed: 0 }; return true; },
        badgeVsInspect: function () {
          var out = { badgeHidden: true, badge: null, inspect: null, overlap: 0, corner: false };
          try {
            var b = document.getElementById('m61ElevBadge'); var ip = document.getElementById('inspectPanel');
            var bOn = b && !b.hidden && getComputedStyle(b).display !== 'none';
            var iOn = ip && ip.classList.contains('show') && getComputedStyle(ip).display !== 'none';
            out.badgeHidden = !bOn;
            if (bOn) { var br = b.getBoundingClientRect(); out.badge = { x: Math.round(br.left), y: Math.round(br.top), w: Math.round(br.width), h: Math.round(br.height), z: getComputedStyle(b).zIndex }; out.corner = b.classList.contains('m611-corner'); }
            if (iOn) { var ir = ip.getBoundingClientRect(); out.inspect = { x: Math.round(ir.left), y: Math.round(ir.top), w: Math.round(ir.width), h: Math.round(ir.height) };
              var head = ip.querySelector('.ip-head') || ip; var hr = head.getBoundingClientRect();
              out.inspectHead = { x: Math.round(hr.left), y: Math.round(hr.top), w: Math.round(hr.width), h: Math.round(hr.height), text: (hr.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 40) };
              if (bOn && out.badge) { var bo = { x: out.badge.x, y: out.badge.y, r: out.badge.x + out.badge.w, b: out.badge.y + out.badge.h };
                var ho = { x: out.inspectHead.x, y: out.inspectHead.y, r: out.inspectHead.x + out.inspectHead.w, b: out.inspectHead.y + out.inspectHead.h };
                out.overlap = Math.max(0, Math.min(bo.r, ho.r) - Math.max(bo.x, ho.x)) * Math.max(0, Math.min(bo.b, ho.b) - Math.max(bo.y, ho.y));
                out.overlapPanel = Math.round(Math.max(0, Math.min(bo.r, ir.right) - Math.max(bo.x, ir.left)) * Math.max(0, Math.min(bo.b, ir.bottom) - Math.max(bo.y, ir.top)));
              }
            }
          } catch (e) {}
          return out;
        },
        overlayState: function () {
          var out = { banner: null, alert: null, toast: null, overlaps: [] };
          try {
            var rct = function (el) { if (!el || el.hidden) return null; var cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') return null; var r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return null; return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right), bottom: Math.round(r.bottom) }; };
            var b = document.getElementById('m59SeasonBanner'); out.banner = rct(b);
            var a = document.getElementById('alertStrip'); out.alert = (a && a.children && a.children.length) ? rct(a) : null;
            var t = document.getElementById('toast'); out.toast = (t && t.classList.contains('show')) ? rct(t) : null;
            var list = [['banner', out.banner], ['alert', out.alert], ['toast', out.toast]];
            for (var i = 0; i < list.length; i++) for (var j = i + 1; j < list.length; j++) {
              var A = list[i][1], B = list[j][1]; if (!A || !B) continue;
              var ox = Math.min(A.right, B.right) - Math.max(A.x, B.x), oy = Math.min(A.bottom, B.bottom) - Math.max(A.y, B.y);
              if (ox > 0 && oy > 0) out.overlaps.push({ a: list[i][0], b: list[j][0], area: ox * oy, ox: ox, oy: oy });
            }
          } catch (e) {}
          return out;
        }
      };
    }
  } catch (eAPI611) {}

  /* ---------------- 11) DOM 초기화: 관찰자 ---------------- */
  if (m611Dom) {
    try {
      var m611Init = function () {
        try {
          ['toast', 'alertStrip', 'm59SeasonBanner', 'inspectPanel'].forEach(function (id) {
            var el = document.getElementById(id); if (!el) return;
            if (window.MutationObserver) new MutationObserver(function () { try { m611ScheduleOverlay(); m611AdjustElevBadge(); } catch (e) {} }).observe(el, { attributes: true, childList: true, subtree: true, attributeFilter: ['class', 'style', 'hidden'] });
          });
          try { var ip2 = document.getElementById('inspectPanel'); if (ip2 && window.MutationObserver) new MutationObserver(function () { try { m611AdjustElevBadge(); if (window.__HA_M61__ && __HA_M61__.railSync) __HA_M61__.railSync(); } catch (e) {} }).observe(ip2, { attributes: true, attributeFilter: ['class', 'style'] }); } catch (eIP) {}
        } catch (e0) {}
        try { if (M61.ready) { m611UpdateRoadmapCopy(); m611FixTopOverlays(); } } catch (e1) {}
        try { setInterval(function () { try { m611FixTopOverlays(); m611AdjustElevBadge(); } catch (e2) {} }, 200); } catch (e3) {}
      };
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', m611Init); else m611Init();
      try { setTimeout(m611Init, 140); } catch (eT) {}
    } catch (eInit611) {}
  }
