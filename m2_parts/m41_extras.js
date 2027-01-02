
  /* ==================================================================
   * M4.1 — 문 자동 설치(Auto-Door) · 문 도구 자동 스냅
   *   (UI 블록 안에서만 실행 — verify_m1 헤드리스에는 영향 없음)
   *   ① 구역 지정·벽 건설·원터치 완성으로 구역 경계가 닫히는 순간,
   *      문이 하나도 없는 구역에 가장 적절한 경계 벽 1곳을 골라 문을 자동으로 설치(기본 ON)
   *      우선순위: ① 복도와 맞닿은 벽 → ② 로비와 맞닿은 벽 → ③ 입구(로비/도로) 방향
   *              → ④ 구역 중앙에 가깝고 양옆 통로가 가구에 막히지 않은 벽
   *      · 이미 문이 1개 이상 있는 구역은 건드리지 않음
   *      · 유료 벽(pw)이 문으로 바뀌면 벽값 100% 환급 후 문값 차감 (잔액 불변식)
   *      · 토스트 '🚪 문이 알맞은 자리에 자동으로 달렸어요!' (3초 쿨다운)
   *   ② 수동 '문' 도구: 가구가 막은 칸·벽을 탭하면 가까운 적절한 벽으로 자동 스냅(유료 벽 환급 동일)
   * ================================================================== */
  const M41_TOAST_COOLDOWN_MS = 3000;
  const M41_SNAP_RADIUS = 3;
  let m41ToastAt = 0;
  let m41Busy = false;
  let m41LastToast = null;
  const m41Stat = { scans: 0, autoDoors: 0, snapDoors: 0, skippedBlocked: 0, skippedCash: 0, toasts: 0, doorRefunds: 0 };

  /* ---------------- 1) 구역 경계 분석 ---------------- */
  function m41ZoneInfo(z, zid) {
    const res = { closed: true, doors: 0, walls: [], open: 0, edges: 0 };
    if (!z || !z.cells || !z.cells.length) { res.closed = false; return res; }
    const seen = {};
    for (let ci = 0; ci < z.cells.length; ci++) {
      const c = z.cells[ci];
      for (let di = 0; di < DIRS.length; di++) {
        const dx = DIRS[di][0], dy = DIRS[di][1];
        const nx = c[0] + dx, ny = c[1] + dy;
        if (ZONE_AT.get(key2(nx, ny)) === zid) continue;   /* 같은 구역 내부 */
        res.edges++;
        if (!inBounds(nx, ny)) continue;                    /* 부지 끝 = 막힌 면 */
        const k = nx + ',' + ny;
        if (seen[k]) continue;
        seen[k] = 1;
        const t = G.tiles[ny][nx];
        if (!t) continue;
        if (t.door) { res.doors++; continue; }
        if (t.wall) { res.walls.push({ x: nx, y: ny, ix: c[0], iy: c[1] }); continue; }
        res.open++;
        res.closed = false;
      }
    }
    if (res.edges === 0) res.closed = false;
    return res;
  }

  /* ---------------- 2) 후보 벽 점수 (① 복도 ② 로비 ③ 입구 방향 ④ 중앙·통로) ---------------- */
  function m41EntryRef(z) {
    const e = G.entry || { x: 0, y: 0 };
    const entryPt = { x: e.x + 0.5, y: e.y + 0.5 };
    if (z && z.type === 'lobby') return entryPt;          /* 로비 자신은 입구 길(도로) 방향 */
    for (let i = 0; i < G.zones.length; i++) {
      const lz = G.zones[i];
      if (lz && lz.type === 'lobby' && (!z || lz.id !== z.id)) return { x: (lz.x1 + lz.x2 + 1) / 2, y: (lz.y1 + lz.y2 + 1) / 2 };
    }
    return entryPt;
  }
  function m41EvalWall(z, w, reach, ref) {
    if (!w) return null;
    const dx = w.x - w.ix, dy = w.y - w.iy;      /* 구역 안쪽 → 벽 방향 */
    const ox = w.x + dx, oy = w.y + dy;          /* 벽 바깥쪽(문을 지나 나가는 칸) */
    if (!inBounds(ox, oy)) return null;
    const t = G.tiles[w.y][w.x];
    if (!t || !t.wall || t.door) return null;
    if (!canWalk(w.ix, w.iy, null)) return null; /* 방 안쪽 통로가 가구에 막힘 */
    if (!canWalk(ox, oy, null)) return null;     /* 바깥쪽 통로가 가구·벽에 막힘 */
    const outerZ = zoneAt(ox, oy);
    let tier = 3;
    if (outerZ && outerZ.id !== z.id) {
      /* ① 복도와 맞닿은 벽 최우선 (복도 구역 자신은 제외) ② 로비와 맞닿은 벽 ③ 그 밖의 구역 */
      if (outerZ.type === 'corridor' && z.type !== 'corridor') tier = 0;
      else if (outerZ.type === 'lobby') tier = 1;
      else tier = 2;
    }
    const reachable = !!(reach && reach[oy * G.cols + ox]);
    const cx = (z.x1 + z.x2 + 1) / 2, cy = (z.y1 + z.y2 + 1) / 2;
    const centerDist = Math.abs((w.x + 0.5) - cx) + Math.abs((w.y + 0.5) - cy);
    const rf = ref || m41EntryRef(z);
    const entryDist = Math.abs((ox + 0.5) - rf.x) + Math.abs((oy + 0.5) - rf.y);
    let score = tier * 10000000;
    if (!reachable) score += 2000000;
    if (tier === 3) score += entryDist * 5000;
    score += centerDist * 100;
    score += entryDist;
    return { x: w.x, y: w.y, ix: w.ix, iy: w.iy, ox: ox, oy: oy, tier: tier, reachable: reachable, centerDist: centerDist, entryDist: entryDist, score: score };
  }
  function m41EdgeForZone(z, x, y) {
    for (let di = 0; di < DIRS.length; di++) {
      const ix = x + DIRS[di][0], iy = y + DIRS[di][1];
      if (ix >= z.x1 && ix <= z.x2 && iy >= z.y1 && iy <= z.y2) return { x: x, y: y, ix: ix, iy: iy };
    }
    return null;
  }
  function m41WallAdjacentZones(x, y) {
    const out = [];
    if (!G || !G.zones) return out;
    for (let i = 0; i < G.zones.length; i++) {
      const z = G.zones[i];
      if (x >= z.x1 - 1 && x <= z.x2 + 1 && y >= z.y1 - 1 && y <= z.y2 + 1) {
        if (m41EdgeForZone(z, x, y)) out.push(z);
      }
    }
    return out;
  }
  function m41PickWall(z, reach) {
    const info = m41ZoneInfo(z, z.id);
    if (!info.closed || info.doors > 0 || !info.walls.length) return null;
    let best = null;
    for (let i = 0; i < info.walls.length; i++) {
      const ev = m41EvalWall(z, info.walls[i], reach);
      if (!ev) continue;
      if (!best || ev.score < best.score) best = ev;
    }
    return best;
  }

  /* ---------------- 3) 문 설치(환급·차감 1곳) ---------------- */
  function m41DoorCostAt(t) {
    const refund = (t && t.wall && t.pw) ? Math.floor(WALL_COST * DEMOLISH_REFUND) : 0;
    return { refund: refund, net: DOOR_COST - refund };
  }
  function m41ApplyDoor(cell) {
    if (!cell || !inBounds(cell.x, cell.y)) return null;
    const t = G.tiles[cell.y][cell.x];
    if (!t || !t.wall || t.door) return null;
    const cc = m41DoorCostAt(t);
    if (G.cash < cc.net) return null;
    if (cc.refund) { G.cash += cc.refund; G.daily.refunds += cc.refund; m41Stat.doorRefunds += cc.refund; }
    G.cash -= DOOR_COST; G.daily.capex += DOOR_COST;
    t.wall = false; t.door = true; t.pd = true; t.pw = false;
    return { x: cell.x, y: cell.y, refund: cc.refund, cost: cc.net };
  }
  function m41ShowToast(msg) {
    const now = Date.now();
    if (now - m41ToastAt < M41_TOAST_COOLDOWN_MS) return false;
    m41ToastAt = now;
    m41Stat.toasts++;
    const text = msg || '🚪 문이 알맞은 자리에 자동으로 달렸어요!';
    m41LastToast = { msg: text, at: now };
    try {
      if (typeof setTimeout === 'function') setTimeout(function () { try { showToast(text); } catch (e) {} }, 40);
      else showToast(text);
    } catch (e2) {}
    return true;
  }

  /* ---------------- 4) 자동 문 스캔 (경계가 닫히는 순간) ---------------- */
  function m41AfterTopology() {
    if (m41Busy) return 0;
    if (!G || !G.zones || !G.zones.length) return 0;
    if (typeof computeReach !== 'function' || typeof canWalk !== 'function') return 0;
    m41Busy = true;
    let added = 0, err = null;
    try {
      m41Stat.scans++;
      let reach = null, reachDone = false;
      function getReach() { if (!reachDone) { reachDone = true; try { reach = computeReach(null); } catch (eR) { reach = null; } } return reach; }
      const placed = [];
      for (let i = 0; i < G.zones.length; i++) {
        const z = G.zones[i];
        if (!z || !z.cells) continue;
        const info = m41ZoneInfo(z, z.id);
        if (!info.closed) { z._m41c = 0; continue; }
        if (info.doors > 0) { z._m41c = 1; continue; }
        if (z._m41c === 1) continue;                 /* 이미 닫혀 있던 구역 — 문이 사라졌다고 또 달지 않음 */
        const pick = m41PickWall(z, getReach());
        if (!pick) { m41Stat.skippedBlocked++; continue; }   /* 가구가 전부 막음 → 나중에 비워지면 다시 시도 */
        const t = G.tiles[pick.y][pick.x];
        const cc = m41DoorCostAt(t);
        if (G.cash < cc.net) { m41Stat.skippedCash++; continue; }
        const r = m41ApplyDoor(pick);
        if (!r) continue;
        z._m41c = 1;
        added++;
        m41Stat.autoDoors++;
        placed.push({ zoneId: z.id, zoneName: z.name, zoneType: z.type, x: r.x, y: r.y, refund: r.refund, cost: r.cost, tier: pick.tier });
      }
      if (added > 0) {
        try { __m41RawBump(); } catch (eB) {}          /* 문 → 구역 상태 갱신 */
        try { saveState(true); } catch (eS) {}
        try { if (typeof updateInspector === 'function') updateInspector(); } catch (eI) {}
        try { if (typeof updateHud === 'function') updateHud(); } catch (eH) {}
        try { AudioFX.play('place'); } catch (eA) {}
        m41ShowToast();
        try { window.__HA_M41_LAST__ = placed; } catch (eL) {}
      }
      return added;
    } catch (e) { err = e; return added; }
    finally {
      m41Busy = false;
      if (err) { try { console.error('[M4.1] auto door failed', err); } catch (e2) {} }
    }
  }

  /* ---------------- 5) 수동 문 도구: 막힌 자리 → 가까운 적절한 벽으로 스냅 ---------------- */
  function m41SnapDoor(tx, ty, zones) {
    if (!G || !G.zones || !G.zones.length) return null;
    let zs = zones;
    if (!zs || !zs.length) {
      const z0 = zoneAt(tx, ty);
      if (z0) zs = [z0];
    }
    if (!zs || !zs.length) {
      zs = [];
      for (let i = 0; i < G.zones.length; i++) {
        const z = G.zones[i];
        const info = m41ZoneInfo(z, z.id);
        for (let k = 0; k < info.walls.length; k++) {
          const w = info.walls[k];
          if (Math.abs(w.x - tx) + Math.abs(w.y - ty) <= M41_SNAP_RADIUS) { zs.push(z); break; }
        }
      }
    }
    if (!zs.length) return null;
    let reach = null;
    try { reach = computeReach(null); } catch (eR) { reach = null; }
    let best = null;
    for (let i = 0; i < zs.length; i++) {
      const z = zs[i];
      const info = m41ZoneInfo(z, z.id);
      for (let k = 0; k < info.walls.length; k++) {
        const w = info.walls[k];
        const dist = Math.abs(w.x - tx) + Math.abs(w.y - ty);
        if (dist > M41_SNAP_RADIUS) continue;
        const ev = m41EvalWall(z, w, reach);
        if (!ev) continue;
        const sc = ev.tier * 10000000 + dist * 10000 + ev.centerDist * 100 + ev.entryDist;
        if (!best || sc < best.snapScore) { best = ev; best.zoneId = z.id; best.zoneName = z.name; best.dist = dist; best.snapScore = sc; }
      }
    }
    if (!best) return null;
    const r = m41ApplyDoor(best);
    if (!r) return null;
    m41Stat.snapDoors++;
    try { bumpTopology(); } catch (e1) {}
    try { saveState(true); } catch (e2) {}
    try { AudioFX.play('place'); } catch (e3) {}
    try { showToast('🚪 가구에 막힌 자리 대신 옆 벽에 문을 달았어요!'); } catch (e4) {}
    try { if (typeof updateInspector === 'function') updateInspector(); } catch (e5) {}
    try { if (typeof updateHud === 'function') updateHud(); } catch (e6) {}
    const out = { x: r.x, y: r.y, zoneId: best.zoneId, zoneName: best.zoneName, dist: best.dist, refund: r.refund, cost: r.cost, tier: best.tier };
    try { window.__HA_M41_LAST_SNAP__ = out; } catch (e7) {}
    return out;
  }

  /* ---------------- 6) 훅: bumpTopology → 자동 문 스캔 / paintTile('door') → 스냅 ---------------- */
  const __m41RawBump = bumpTopology;
  bumpTopology = function () {
    __m41RawBump();
    if (m41Busy) return;
    try { m41AfterTopology(); } catch (e) {}
  };
  const __m41PrevPaintTile = paintTile;
  paintTile = function (tx, ty, kind) {
    if (kind !== 'door') return __m41PrevPaintTile(tx, ty, kind);
    if (!G || !G.tiles || !inBounds(tx, ty)) return __m41PrevPaintTile(tx, ty, kind);
    const t = G.tiles[ty][tx];
    if (!t) return __m41PrevPaintTile(tx, ty, kind);
    if (t.door || t.floor === 'road') return __m41PrevPaintTile(tx, ty, kind);   /* 원래 규칙대로 실패 */
    if (t.wall) {
      /* 구역 경계 벽인데 양옆 통로가 가구에 막혔으면 → 가까운 적절한 벽으로 자동 스냅 */
      const az = m41WallAdjacentZones(tx, ty);
      if (az.length) {
        let reach = null;
        try { reach = computeReach(null); } catch (eR) { reach = null; }
        let ok = false;
        for (let i = 0; i < az.length; i++) {
          const edge = m41EdgeForZone(az[i], tx, ty);
          if (edge && m41EvalWall(az[i], edge, reach)) { ok = true; break; }
        }
        if (!ok) {
          const sn = m41SnapDoor(tx, ty, az);
          if (sn) return true;
        }
      }
      return __m41PrevPaintTile(tx, ty, kind);
    }
    /* 벽이 아닌 칸(가구·바닥) → 원래 규칙 시도 후, 막혀 있으면 옆 벽으로 스냅 */
    let r = false;
    try { r = __m41PrevPaintTile(tx, ty, kind); } catch (e0) { r = false; }
    if (r) return true;
    const snap = m41SnapDoor(tx, ty, null);
    if (snap) return true;
    return false;
  };

  /* ---------------- 7) 부트 스냅샷: 저장된 호텔은 불러올 때 돈을 쓰지 않는다 ---------------- */
  function m41BootInit() {
    try {
      if (!G || !G.zones) return;
      for (let i = 0; i < G.zones.length; i++) {
        const z = G.zones[i];
        const info = m41ZoneInfo(z, z.id);
        /* M6.7.15 — 문이 없이 닫혀 있는 구역(문 누락 세이브)은 '처리됨'으로 표시하지 않는다 → 부팅 후 자동 문 복구 대상 */
        z._m41c = (info.closed && info.doors > 0) ? 1 : 0;
      }
    } catch (e) {}
  }
  try {
    const H41 = window.__HA_M34_H__;
    if (H41 && typeof H41.bootAfter === 'function') {
      const __m41PrevBoot = H41.bootAfter;
      H41.bootAfter = function () {
        try { __m41PrevBoot(); } catch (e) {}
        try { m41BootInit(); } catch (e2) {}
      };
    }
  } catch (eB41) {}

  /* ---------------- 8) 테스트 · 진단 API ---------------- */
  try {
    window.__HA_M41__ = {
      zoneInfo: function (zid) { const z = zoneById(zid); if (!z) return null; const info = m41ZoneInfo(z, z.id); return { closed: info.closed, doors: info.doors, walls: info.walls.length, open: info.open, seenClosed: !!z._m41c }; },
      evalWall: function (zid, x, y) { const z = zoneById(zid); if (!z) return null; const edge = m41EdgeForZone(z, x, y); if (!edge) return null; let reach = null; try { reach = computeReach(null); } catch (e) {} return m41EvalWall(z, edge, reach); },
      pickWall: function (zid) { const z = zoneById(zid); if (!z) return null; let reach = null; try { reach = computeReach(null); } catch (e) {} return m41PickWall(z, reach); },
      scan: function () { try { return m41AfterTopology(); } catch (e) { return -1; } },
      snap: function (x, y) { try { return m41SnapDoor(x, y, null); } catch (e) { return null; } },
      bootSnapshot: m41BootInit,
      stats: function () { return Object.assign({}, m41Stat); },
      lastToast: function () { return m41LastToast ? { msg: m41LastToast.msg, at: m41LastToast.at } : null; },
      resetToast: function () { m41ToastAt = 0; m41LastToast = null; },
      toastCooldownMs: M41_TOAST_COOLDOWN_MS,
      snapRadius: M41_SNAP_RADIUS
    };
  } catch (eAPI41) {}
