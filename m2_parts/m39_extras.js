
  /* ==================================================================
   * M3.9 — 호텔 복도 시스템 · 원터치 복도/방 확장 · 문 자동 연결
   *   (UI 블록 안에서만 실행 — verify_m1 헤드리스에는 영향 없음)
   *   ① 🚪 복도(corridor) 구역: 카펫 바닥 · 이동 속도 +20% · 복도 우선 길찾기
   *   ② 🚪 문 자동 달기: 복도와 맞닿은 방/로비 벽에 문이 없으면 원터치
   *   ③ 원터치 템플릿: 복도 1줄(5×2) · 복도 옆 3×3 객실+문 자동
   * ================================================================== */
  const M39_CORR_LEN = 5;
  const M39_CORR_WID = 2;
  const M39_ADJ_TYPES = ['room', 'lobby', 'restaurant', 'bar', 'spa', 'gym', 'pool', 'dance', 'backoffice'];
  const M39_SPEED_BUFF = 1.2;
  const m39Stats = { corridorSteps: 0, guestBuff: 0, staffBuff: 0, preferPaths: 0, doorsAdded: 0, linesPlaced: 0, roomsPlaced: 0 };

  if (ZONE_TYPES && !ZONE_TYPES.corridor) {
    ZONE_TYPES.corridor = {
      name: '복도', emoji: '🚪', color: '#9a8667', minCells: 2, unlockStage: 1,
      requiredTags: [], hint: '손님·직원 이동 +20% · 방과 방을 잇는 길'
    };
  }
  try { m37ZoneOrder = function () { return ['room', 'lobby', 'corridor', 'restaurant', 'bar', 'spa', 'gym', 'backoffice', 'pool', 'dance']; }; } catch (eZO39) {}

  function m39CorridorAt(x, y) {
    try { const z = zoneAt(x, y); return (z && z.type === 'corridor') ? z : null; } catch (e) { return null; }
  }
  function m39HasCorridor() {
    if (!G || !G.zones) return false;
    for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'corridor') return true;
    return false;
  }
  function m39SpeedFactor(x, y) { return m39CorridorAt(x, y) ? M39_SPEED_BUFF : 1; }
  function m39ToolIsMine() {
    try { return tool === 'm39:corridorline' || tool === 'm39:roomnext'; } catch (e) { return false; }
  }

  /* ---------------- 1) 복도 위 이동 속도 +20% (손님·직원 공통) ---------------- */
  const __m39OrigMoveEntity = moveEntity;
  moveEntity = function (e, dt, spd) {
    let f = 1;
    try {
      if (e && e.path && e.path.length) {
        const z = m39CorridorAt(Math.round(e.x), Math.round(e.y));
        if (z) {
          f = M39_SPEED_BUFF;
          m39Stats.corridorSteps++;
          if (e.isGuest) m39Stats.guestBuff++; else m39Stats.staffBuff++;
        }
      }
    } catch (err) {}
    try { e.m39Corr = f !== 1; } catch (e2) {}
    return __m39OrigMoveEntity(e, dt, spd * f);
  };

  /* ---------------- 2) 복도 우선 길찾기 (객실 지름길 대신 복도 동선) ---------------- */
  const __m39OrigBfsPath = bfsPath;
  function m39TileCost(x, y) {
    try {
      const id = ZONE_AT.get(key2(x, y));
      if (id) {
        const z = ZONE_BY_ID.get(id);
        if (z) {
          if (z.type === 'corridor') return 1;
          if (z.type === 'room') return 4;
          return 2;
        }
      }
    } catch (e) {}
    return 2;
  }
  bfsPath = function (sx, sy, tx, ty, actor) {
    if (!inBounds(sx, sy) || !inBounds(tx, ty)) return null;
    if (sx === tx && sy === ty) return [];
    if (!m39HasCorridor()) return __m39OrigBfsPath(sx, sy, tx, ty, actor);
    const W = G.cols, H = G.rows, N = W * H;
    const start = sy * W + sx, goal = ty * W + tx;
    const dist = new Float64Array(N); dist.fill(Infinity);
    const prev = new Int32Array(N); prev.fill(-1);
    const hD = [], hN = [];
    function hpush(d, n) {
      let i = hD.length; hD.push(d); hN.push(n);
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (hD[p] <= hD[i]) break;
        let td = hD[p]; hD[p] = hD[i]; hD[i] = td;
        let tn = hN[p]; hN[p] = hN[i]; hN[i] = tn;
        i = p;
      }
    }
    function hpop() {
      const d0 = hD[0], n0 = hN[0];
      const ld = hD.pop(), ln = hN.pop();
      if (hD.length) {
        hD[0] = ld; hN[0] = ln;
        let i = 0;
        for (;;) {
          const l = i * 2 + 1, r = l + 1;
          let m = i;
          if (l < hD.length && hD[l] < hD[m]) m = l;
          if (r < hD.length && hD[r] < hD[m]) m = r;
          if (m === i) break;
          let td = hD[m]; hD[m] = hD[i]; hD[i] = td;
          let tn = hN[m]; hN[m] = hN[i]; hN[i] = tn;
          i = m;
        }
      }
      return [d0, n0];
    }
    dist[start] = 0; prev[start] = start;
    hpush(0, start);
    while (hD.length) {
      const top = hpop();
      const cur = top[1];
      if (top[0] > dist[cur]) continue;
      if (cur === goal) break;
      const cx = cur % W, cy = (cur - cx) / W;
      for (let di = 0; di < DIRS.length; di++) {
        const nx = cx + DIRS[di][0], ny = cy + DIRS[di][1];
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        const nk = ny * W + nx;
        const isGoal = nk === goal;
        if (!isGoal && !canWalk(nx, ny, actor)) continue;
        const nd = dist[cur] + m39TileCost(nx, ny);
        if (nd < dist[nk]) {
          dist[nk] = nd; prev[nk] = cur;
          hpush(nd, nk);
        }
      }
    }
    if (dist[goal] === Infinity) return null;
    const path = [];
    let k = goal;
    while (k !== start) { const kx = k % W, ky = (k - kx) / W; path.push({ x: kx, y: ky }); k = prev[k]; }
    path.reverse();
    m39Stats.preferPaths++;
    return path;
  };

  /* ---------------- 3) 복도 구역 칠하기 → 잔디는 호텔 카펫 바닥 자동 (유료 · 100% 환급) ---------------- */
  const __m39PrevPaintZone = paintZone;
  paintZone = function (type, ax, ay, bx, by) {
    if (type !== 'corridor') return __m39PrevPaintZone(type, ax, ay, bx, by);
    const zt = ZONE_TYPES.corridor;
    if (!zt) return null;
    if (zt.unlockStage > cityStage()) { showToast('🔒 복도 구역은 ' + zt.unlockStage + '단계에 해금됩니다'); return null; }
    const x1 = Math.min(ax, bx), x2 = Math.max(ax, bx), y1 = Math.min(ay, by), y2 = Math.max(ay, by);
    let needCarpet = 0;
    for (let y = y1; y <= y2; y++) for (let x = x1; x <= x2; x++) {
      if (!inBounds(x, y)) { showToast('부지 밖이에요'); return null; }
      if (G.tiles[y][x].floor === 'road') { showToast('도로 위에는 구역을 칠할 수 없어요'); return null; }
      if (ZONE_AT.has(key2(x, y))) { showToast('이미 구역이 있는 칸이에요'); return null; }
      if (G.tiles[y][x].floor === 'grass') needCarpet++;
    }
    const area = (x2 - x1 + 1) * (y2 - y1 + 1);
    if (area < zt.minCells) { showToast('구역이 너무 작아요 (최소 ' + zt.minCells + '칸)'); return null; }
    const carpetCost = needCarpet * FLOORS.carpet.cost;
    if (G.cash < carpetCost) { showToast('코인이 부족해요 (복도 카펫 바닥 ' + carpetCost.toLocaleString() + '원)'); return null; }
    const z = __m39PrevPaintZone(type, ax, ay, bx, by);
    if (!z) return null;
    if (needCarpet > 0) {
      G.cash -= carpetCost; G.daily.capex += carpetCost;
      for (let y = y1; y <= y2; y++) for (let x = x1; x <= x2; x++) {
        const t = G.tiles[y][x];
        if (t.floor === 'grass') { t.floor = 'carpet'; t.pf = true; }
      }
      showToast('🚪 복도 구역 · 카펫 바닥 ' + needCarpet + '칸 (' + carpetCost.toLocaleString() + '원)');
      try { saveState(true); } catch (eS) {}
      try { updateHud(); } catch (eH) {}
    }
    return z;
  };

  /* ---------------- 4) 문 자동 연결 도우미 (복도 ↔ 인접 방/로비/시설) ---------------- */
  function m39DoorQuote(z) {
    const out = { spots: [], connected: [], blocked: [], cost: 0, gross: 0, refund: 0 };
    if (!z || z.type !== 'corridor' || !z.cells) return out;
    const pairs = {};
    for (let ci = 0; ci < z.cells.length; ci++) {
      const c = z.cells[ci];
      for (let di = 0; di < DIRS.length; di++) {
        const dx = DIRS[di][0], dy = DIRS[di][1];
        const tx = c[0] + dx, ty = c[1] + dy;
        if (!inBounds(tx, ty)) continue;
        const tid = ZONE_AT.get(key2(tx, ty));
        if (tid === z.id) continue;
        const tz = tid ? ZONE_BY_ID.get(tid) : null;
        if (tz) {
          if (tz.type === 'corridor') continue;
          if (M39_ADJ_TYPES.indexOf(tz.type) !== -1) {
            const p0 = pairs[tz.id] || (pairs[tz.id] = { zone: tz, door: false, open: false, spots: [] });
            p0.open = true;
          }
          continue;
        }
        // 경계 타일 t → 같은 방향으로 한 칸 더 가면 다른 구역이 있어야 '방과 맞닿은 벽'이다
        const ux = tx + dx, uy = ty + dy;
        if (!inBounds(ux, uy)) continue;
        const uid = ZONE_AT.get(key2(ux, uy));
        if (!uid || uid === z.id) continue;
        const uz = ZONE_BY_ID.get(uid);
        if (!uz || M39_ADJ_TYPES.indexOf(uz.type) === -1) continue;
        const p = pairs[uz.id] || (pairs[uz.id] = { zone: uz, door: false, open: false, spots: [] });
        const t = G.tiles[ty][tx];
        if (t.door) { p.door = true; continue; }
        if (t.floor === 'road') continue;
        if (INST_AT.has(key2(tx, ty))) continue;
        if (!canWalk(ux, uy, null)) continue;   // 그 방 안의 문 앞 칸이 걸어갈 수 있는 칸이어야 함
        p.spots.push({ x: tx, y: ty, wall: !!t.wall, wallPaid: !!(t.wall && t.pw), zoneId: uz.id, zoneName: uz.name, zoneType: uz.type });
      }
    }
    const ids = Object.keys(pairs);
    for (let i = 0; i < ids.length; i++) {
      const p = pairs[ids[i]];
      if (p.door || p.open) { out.connected.push({ zoneId: p.zone.id, name: p.zone.name, type: p.zone.type }); continue; }
      const seen = {}, uniq = [];
      for (let k = 0; k < p.spots.length; k++) {
        const s = p.spots[k];
        const key = s.x + ',' + s.y;
        if (!seen[key]) { seen[key] = 1; uniq.push(s); }
      }
      if (!uniq.length) { out.blocked.push({ zoneId: p.zone.id, name: p.zone.name, type: p.zone.type }); continue; }
      // 입구와 가까운 자리 우선 (m34PickDoorCell 과 같은 취향)
      uniq.sort(function (a, b) {
        return (Math.abs(a.x - G.entry.x) + Math.abs(a.y - (G.entry.y - 3))) - (Math.abs(b.x - G.entry.x) + Math.abs(b.y - (G.entry.y - 3)));
      });
      const s = uniq[0];
      s.wallPaidRefund = s.wallPaid ? Math.floor(WALL_COST * DEMOLISH_REFUND) : 0;
      s.cost = DOOR_COST - s.wallPaidRefund;
      out.spots.push(s);
      out.gross += DOOR_COST;
      out.refund += s.wallPaidRefund;
      out.cost += s.cost;
    }
    return out;
  }

  function m39AutoDoors(z, silent) {
    if (!z || z.type !== 'corridor') return { ok: false, added: 0, reason: 'not_corridor' };
    const q = m39DoorQuote(z);
    if (!q.spots.length) {
      if (!silent) showToast(q.connected.length ? '✅ 복도와 이은 방의 문은 이미 있어요' : '🚪 복도 옆에 문으로 이을 방이 없어요');
      return { ok: false, added: 0, reason: q.connected.length ? 'already_connected' : 'no_rooms' };
    }
    if (G.cash < q.cost) {
      if (!silent) showToast('코인이 부족해요 (문 자동 달기 ' + q.cost.toLocaleString() + '원)');
      return { ok: false, added: 0, reason: 'no_cash', cost: q.cost };
    }
    const spots = [];
    for (let i = 0; i < q.spots.length; i++) {
      const s = q.spots[i];
      const t = G.tiles[s.y][s.x];
      if (s.wallPaidRefund) { G.cash += s.wallPaidRefund; G.daily.refunds += s.wallPaidRefund; }
      t.wall = false; t.door = true; t.pd = true; t.pw = false;
      G.cash -= DOOR_COST; G.daily.capex += DOOR_COST;
      spots.push({ x: s.x, y: s.y, zoneId: s.zoneId, zoneName: s.zoneName });
    }
    m39Stats.doorsAdded += q.spots.length;
    bumpTopology(); saveState(true);
    try { AudioFX.play('place'); } catch (e0) {}
    if (!silent) {
      showToast('🚪 문 자동 연결! ' + q.spots.length + '곳 · ' + q.cost.toLocaleString() + '원');
      try { updateInspector(); } catch (e1) {}
    }
    try { updateHud(); } catch (e2) {}
    return { ok: true, added: q.spots.length, cost: q.cost, gross: q.gross, refund: q.refund, spots: spots };
  }

  /* ---------------- 5) 원터치 템플릿: 복도 1줄 놓기 (5×2 · 바닥+외벽) ---------------- */
  function m39CorridorRect(sx, sy, cx, cy, moved) {
    let horiz = true, dir = 1;
    if (moved && cx !== null && cx !== undefined && cy !== null && cy !== undefined) {
      const dx = cx - sx, dy = cy - sy;
      if (Math.abs(dy) > Math.abs(dx)) { horiz = false; dir = dy < 0 ? -1 : 1; }
      else { horiz = true; dir = dx < 0 ? -1 : 1; }
    }
    if (horiz) {
      const x1 = dir >= 0 ? sx : sx - M39_CORR_LEN + 1;
      return { x1: x1, y1: sy, x2: x1 + M39_CORR_LEN - 1, y2: sy + M39_CORR_WID - 1, horiz: true };
    }
    const y1 = dir >= 0 ? sy : sy - M39_CORR_LEN + 1;
    return { x1: sx, y1: y1, x2: sx + M39_CORR_WID - 1, y2: y1 + M39_CORR_LEN - 1, horiz: false };
  }

  function m39CorridorLineQuote(rect) {
    const q = { ok: false, reason: '', x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2, horiz: !!rect.horiz, floorCells: [], wallCells: [], floorCost: 0, wallCost: 0, cost: 0, cells: 0 };
    if (!inBounds(rect.x1, rect.y1) || !inBounds(rect.x2, rect.y2)) { q.reason = '부지 밖이에요'; return q; }
    for (let y = rect.y1; y <= rect.y2; y++) for (let x = rect.x1; x <= rect.x2; x++) {
      const t = G.tiles[y][x];
      if (t.floor === 'road') { q.reason = '도로 위에는 복도를 놓을 수 없어요'; return q; }
      if (t.wall || t.door) { q.reason = '벽·문이 있는 자리예요'; return q; }
      if (INST_AT.has(key2(x, y))) { q.reason = '가구가 있는 자리예요'; return q; }
      if (ZONE_AT.has(key2(x, y))) { q.reason = '이미 구역이 있는 자리예요'; return q; }
      if (t.floor === 'grass') q.floorCells.push([x, y]);
      q.cells++;
    }
    for (let y = rect.y1 - 1; y <= rect.y2 + 1; y++) for (let x = rect.x1 - 1; x <= rect.x2 + 1; x++) {
      if (x >= rect.x1 && x <= rect.x2 && y >= rect.y1 && y <= rect.y2) continue;
      if (!inBounds(x, y)) continue;
      const t = G.tiles[y][x];
      if (t.floor === 'road') continue;
      if (t.wall || t.door) continue;
      if (INST_AT.has(key2(x, y))) continue;
      if (ZONE_AT.has(key2(x, y))) continue;
      q.wallCells.push([x, y]);
    }
    q.floorCost = q.floorCells.length * FLOORS.carpet.cost;
    q.wallCost = q.wallCells.length * WALL_COST;
    q.cost = q.floorCost + q.wallCost;
    q.ok = true;
    return q;
  }

  function m39PlaceCorridorLine(sx, sy, cx, cy, moved) {
    if (!G) return null;
    const rect = m39CorridorRect(sx, sy, cx, cy, moved);
    const q = m39CorridorLineQuote(rect);
    if (!q.ok) { showToast('🚪 ' + q.reason); return null; }
    if (G.cash < q.cost) { showToast('코인이 부족해요 (복도 5×2 ' + q.cost.toLocaleString() + '원)'); return null; }
    G.cash -= q.cost; G.daily.capex += q.cost;
    for (let i = 0; i < q.floorCells.length; i++) { const c = q.floorCells[i]; const t = G.tiles[c[1]][c[0]]; t.floor = 'carpet'; t.pf = true; }
    for (let i = 0; i < q.wallCells.length; i++) { const c = q.wallCells[i]; const t = G.tiles[c[1]][c[0]]; t.wall = true; t.door = false; t.pw = true; t.pd = false; }
    const aw0 = G.autoWall; G.autoWall = false;
    const z = __m39PrevPaintZone('corridor', rect.x1, rect.y1, rect.x2, rect.y2);
    G.autoWall = aw0;
    if (!z) { G.cash += q.cost; G.daily.capex -= q.cost; showToast('복도를 놓을 수 없어요'); return null; }
    let doorDone = 0;
    try {
      const dq = m39DoorQuote(z);
      if (dq.spots.length && G.cash >= dq.cost) { const r = m39AutoDoors(z, true); if (r && r.ok) doorDone = r.added; }
    } catch (eD) {}
    m39Stats.linesPlaced++;
    bumpTopology(); saveState(true);
    try { AudioFX.play('place'); } catch (e0) {}
    try { selected = { kind: 'zone', id: z.id }; if (!inspectorOpen) { inspectorOpen = true; inspectPanel.classList.add('show'); } updateInspector(); } catch (e1) {}
    showToast('🚪 복도 5×2 완성! 바닥+외벽 ' + (q.floorCells.length + q.wallCells.length) + '칸 · ' + q.cost.toLocaleString() + '원' + (doorDone ? ' · 문 ' + doorDone + '개 자동 연결' : ''));
    try { updateHud(); } catch (e2) {}
    return { zone: z, cost: q.cost, doors: doorDone, wallCells: q.wallCells.length, floorCells: q.floorCells.length };
  }

  /* ---------------- 6) 원터치 템플릿: 복도 옆 방 붙이기 (3×3 객실 + 문 자동) ---------------- */
  function m39FindCorridorFor(tx, ty) {
    let best = null, bestD = 1e9;
    for (let i = 0; i < G.zones.length; i++) {
      const z = G.zones[i];
      if (z.type !== 'corridor') continue;
      const dx = tx < z.x1 ? z.x1 - tx : (tx > z.x2 ? tx - z.x2 : 0);
      const dy = ty < z.y1 ? z.y1 - ty : (ty > z.y2 ? ty - z.y2 : 0);
      const d = dx + dy;
      if (d < bestD) { bestD = d; best = z; }
    }
    return { zone: best, dist: bestD };
  }
  function m39SideOf(z, tx, ty) {
    if (ty < z.y1) return 'up';
    if (ty > z.y2) return 'down';
    if (tx < z.x1) return 'left';
    if (tx > z.x2) return 'right';
    return null;
  }
  function m39RoomRectFor(z, tx, ty, side) {
    let x1, y1, x2, y2, door;
    if (side === 'up' || side === 'down') {
      x1 = clamp(clamp(tx - 1, z.x1 - 2, z.x2), 0, G.cols - 3); x2 = x1 + 2;
      if (side === 'up') { y2 = z.y1 - 2; y1 = y2 - 2; } else { y1 = z.y2 + 2; y2 = y1 + 2; }
      const lo = Math.max(x1, z.x1), hi = Math.min(x2, z.x2);
      if (hi < lo) return null;
      const dxs = clamp(Math.floor((lo + hi) / 2), lo, hi);
      door = { x: dxs, y: side === 'up' ? z.y1 - 1 : z.y2 + 1 };
    } else {
      y1 = clamp(clamp(ty - 1, z.y1 - 2, z.y2), 0, G.rows - 3); y2 = y1 + 2;
      if (side === 'left') { x2 = z.x1 - 2; x1 = x2 - 2; } else { x1 = z.x2 + 2; x2 = x1 + 2; }
      const lo = Math.max(y1, z.y1), hi = Math.min(y2, z.y2);
      if (hi < lo) return null;
      const dys = clamp(Math.floor((lo + hi) / 2), lo, hi);
      door = { x: side === 'left' ? z.x1 - 1 : z.x2 + 1, y: dys };
    }
    return { x1: x1, y1: y1, x2: x2, y2: y2, door: door, side: side };
  }
  function m39RoomQuote(rect) {
    const q = { ok: false, reason: '', x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2, door: rect.door, side: rect.side, floorCells: [], wallCells: [], floorCost: 0, wallCost: 0, doorCost: 0, doorRefund: 0, bedCost: 0, cost: 0 };
    if (!inBounds(rect.x1, rect.y1) || !inBounds(rect.x2, rect.y2)) { q.reason = '부지 밖이에요'; return q; }
    if (!rect.door || !inBounds(rect.door.x, rect.door.y)) { q.reason = '문 자리가 부지 밖이에요'; return q; }
    for (let y = rect.y1; y <= rect.y2; y++) for (let x = rect.x1; x <= rect.x2; x++) {
      const t = G.tiles[y][x];
      if (t.floor === 'road') { q.reason = '도로 위에는 방을 지을 수 없어요'; return q; }
      if (t.wall || t.door) { q.reason = '벽·문이 있는 자리예요'; return q; }
      if (INST_AT.has(key2(x, y))) { q.reason = '가구가 있는 자리예요'; return q; }
      if (ZONE_AT.has(key2(x, y))) { q.reason = '이미 구역이 있는 자리예요'; return q; }
      if (t.floor === 'grass') q.floorCells.push([x, y]);
    }
    const dt = G.tiles[rect.door.y][rect.door.x];
    if (dt.floor === 'road') { q.reason = '도로 위에는 문을 달 수 없어요'; return q; }
    if (INST_AT.has(key2(rect.door.x, rect.door.y))) { q.reason = '문 자리에 가구가 있어요'; return q; }
    if (!dt.door) {
      q.doorCost = DOOR_COST;
      if (dt.wall && dt.pw) q.doorRefund = Math.floor(WALL_COST * DEMOLISH_REFUND);
    }
    for (let y = rect.y1 - 1; y <= rect.y2 + 1; y++) for (let x = rect.x1 - 1; x <= rect.x2 + 1; x++) {
      if (x >= rect.x1 && x <= rect.x2 && y >= rect.y1 && y <= rect.y2) continue;
      if (x === rect.door.x && y === rect.door.y) continue;
      if (!inBounds(x, y)) { q.reason = '부지 가장자리에는 방을 지을 수 없어요'; return q; }
      const t = G.tiles[y][x];
      if (t.floor === 'road') continue;
      if (t.wall || t.door) continue;
      if (INST_AT.has(key2(x, y))) continue;
      if (ZONE_AT.has(key2(x, y))) continue;
      q.wallCells.push([x, y]);
    }
    const bedDef = ITEM_BY_ID['bed_001'];
    q.bedCost = bedDef ? bedDef.price : 0;
    q.floorCost = q.floorCells.length * FLOORS.wood.cost;
    q.wallCost = q.wallCells.length * WALL_COST;
    q.cost = q.floorCost + q.wallCost + q.doorCost + q.bedCost - q.doorRefund;
    q.ok = true;
    return q;
  }
  function m39RoomNextQuote(tx, ty) {
    const out = { ok: false, reason: '', tx: tx, ty: ty };
    if (!G) { out.reason = 'no game'; return out; }
    // 가까운 복도부터 전부 시도 (바로 옆 복도가 막혀 있으면 그다음 복도 옆에 붙인다)
    const cands = [];
    for (let i = 0; i < G.zones.length; i++) {
      const z = G.zones[i];
      if (z.type !== 'corridor') continue;
      const dx = tx < z.x1 ? z.x1 - tx : (tx > z.x2 ? tx - z.x2 : 0);
      const dy = ty < z.y1 ? z.y1 - ty : (ty > z.y2 ? ty - z.y2 : 0);
      cands.push({ z: z, d: dx + dy });
    }
    if (!cands.length) { out.reason = '먼저 복도를 놓아주세요'; return out; }
    cands.sort(function (a, b) { return a.d - b.d; });
    let firstReason = '';
    for (let ci = 0; ci < cands.length; ci++) {
      const z = cands[ci].z;
      const s = m39SideOf(z, tx, ty);
      const sides = s ? [s] : ['up', 'right', 'down', 'left'];
      for (let si = 0; si < sides.length; si++) {
        const rect = m39RoomRectFor(z, tx, ty, sides[si]);
        if (!rect) continue;
        const q = m39RoomQuote(rect);
        q.corridorId = z.id; q.corridorName = z.name;
        if (q.ok) return q;
        if (!firstReason) firstReason = q.reason;
      }
    }
    out.reason = firstReason || '복도 옆에 3×3 자리가 없어요';
    return out;
  }
  function m39PlaceRoomNext(tx, ty) {
    const q = m39RoomNextQuote(tx, ty);
    if (!q.ok) { showToast('🛏️ ' + (q.reason || '여기에 방을 붙일 수 없어요')); return null; }
    if (G.cash < q.cost) { showToast('코인이 부족해요 (복도 옆 3×3 객실 ' + q.cost.toLocaleString() + '원)'); return null; }
    const gross = q.floorCost + q.wallCost + q.doorCost + q.bedCost;
    const refund = q.doorRefund || 0;
    G.cash -= gross; G.daily.capex += gross;
    if (refund) { G.cash += refund; G.daily.refunds += refund; }
    for (let i = 0; i < q.floorCells.length; i++) { const c = q.floorCells[i]; const t = G.tiles[c[1]][c[0]]; t.floor = 'wood'; t.pf = true; }
    for (let i = 0; i < q.wallCells.length; i++) { const c = q.wallCells[i]; const t = G.tiles[c[1]][c[0]]; t.wall = true; t.door = false; t.pw = true; t.pd = false; }
    const dt = G.tiles[q.door.y][q.door.x];
    if (!dt.door) { dt.wall = false; dt.door = true; dt.pd = true; dt.pw = false; }
    const aw0 = G.autoWall; G.autoWall = false;
    const z = __m39PrevPaintZone('room', q.x1, q.y1, q.x2, q.y2);
    G.autoWall = aw0;
    if (!z) { G.cash += gross - refund; G.daily.capex -= gross; if (refund) G.daily.refunds -= refund; showToast('방을 붙일 수 없어요'); return null; }
    const bedDef = ITEM_BY_ID['bed_001'];
    const txId = 'tx_m39_' + (++G.seq);
    G.paidTxIds.push(txId);
    // 침대는 문 앞 칸을 막지 않게: 위·아래 문이면 가로(2×1) 중앙 줄 왼쪽, 좌우 문이면 세로(1×2) 윗줄 가운데
    const bedSide = (q.side === 'left' || q.side === 'right');
    const bedX = bedSide ? (q.x1 + 1) : q.x1, bedY = bedSide ? q.y1 : (q.y1 + 1), bedRot = bedSide ? 0 : 1;
    const inst = { uid: 'i_' + (++G.seq), itemId: 'bed_001', x: bedX, y: bedY, rot: bedRot, state: 'pending_build', paidPrice: bedDef.price, paidTxId: txId, paidCost: bedDef.price, source: 'paid', reserved: [], progress: 0, broken: false };
    G.instances.push(inst); reindexInstances();
    enqueueJob('build', inst.uid, z.id, { paidTxId: txId });
    bumpTopology(); saveState(true);
    m39Stats.roomsPlaced++;
    try { AudioFX.play('place'); } catch (e0) {}
    try { addFloat((q.x1 + 1.5) * TILE, q.y1 * TILE, '🛏️ 복도 옆 방!', '#3d7fd0'); } catch (eF) {}
    try { selected = { kind: 'zone', id: z.id }; if (!inspectorOpen) { inspectorOpen = true; inspectPanel.classList.add('show'); } updateInspector(); } catch (e1) {}
    showToast('🛏️ 복도 옆 3×3 고시원 방! 바닥+벽+문+간이 매트 · ' + q.cost.toLocaleString() + '원');
    try { updateHud(); } catch (e2) {}
    return { zone: z, cost: q.cost, inst: inst, door: q.door };
  }

  /* ---------------- 7) 복도 구역 점검 패널 · 컨텍스트 바 ---------------- */
  function m39CorridorInspectorHtml(z) {
    let html = '<div class="ip-sec"><h4>🚪 복도 — 이동 속도 +20%</h4>';
    html += '<div class="m39-ip-note">손님·직원이 복도 타일 위를 걸으면 <b>이동 속도 +20%</b>. 객실을 가로지르는 지름길 대신 복도로 다녀요.</div>';
    let q = null;
    try { q = m39DoorQuote(z); } catch (e) { q = null; }
    if (q) {
      if (q.connected.length) html += '<div class="m39-ip-rooms">🚪 문 연결됨: ' + q.connected.map(function (c) { return esc(c.name); }).join(' · ') + '</div>';
      if (q.spots.length) {
        html += '<div class="m39-ip-warn">문이 없는 옆 방 ' + q.spots.length + '곳: ' + q.spots.map(function (s) { return esc(s.zoneName); }).join(' · ') + '</div>';
        html += '<button class="sub-btn m39-ip-btn" type="button" data-m39doors="' + esc(z.id) + '">🚪 문 자동 달기 (' + q.spots.length + '곳 · ' + q.cost.toLocaleString() + '원)</button>';
      }
      if (!q.spots.length && !q.connected.length) html += '<div class="m39-ip-note">복도 옆에 방·로비를 이어 붙이면 여기서 <b>🚪 문 자동 달기</b>를 누를 수 있어요.</div>';
    }
    html += '<div class="m39-ip-note">구역 탭의 <b>🛏️ 복도 옆 방 붙이기</b>로 3×3 객실(+문 자동)을 바로 이어 붙일 수 있어요.</div></div>';
    return html;
  }
  try {
    const H39 = window.__HA_M34_H__;
    if (H39 && typeof H39.zoneInspectorHtml === 'function') {
      const prevZoneInsp39 = H39.zoneInspectorHtml;
      H39.zoneInspectorHtml = function (z) {
        let out = '';
        try { out = prevZoneInsp39(z) || ''; } catch (e) {}
        if (z && z.type === 'corridor') { try { out += m39CorridorInspectorHtml(z); } catch (e2) {} }
        return out;
      };
    }
  } catch (eH39) {}

  if (typeof m34UpdateCtxBar === 'function') {
    const __m39PrevCtxBar = m34UpdateCtxBar;
    m34UpdateCtxBar = function () {
      try {
        if (selected && selected.kind === 'zone') {
          const z = zoneById(selected.id);
          if (z && z.type === 'corridor') {
            const bar = document.getElementById('m34CtxBar');
            if (bar) {
              const q = m39DoorQuote(z);
              const aw = m34AutoWallQuote(z);
              const sig = 'm39c:' + z.id + '|' + q.spots.length + '|' + q.cost + '|' + aw.changes + '|' + aw.cost + '|' + Math.round(G.cash);
              if (bar.dataset.m39sig !== sig) {
                bar.dataset.m39sig = sig;
                let html = '';
                if (q.spots.length) html += '<button class="m34-ctx-btn" type="button" data-m39doors="' + esc(z.id) + '">🚪 문 자동 달기 ' + q.spots.length + '곳 <small>' + q.cost.toLocaleString() + '원</small></button>';
                else if (q.connected.length) html += '<button class="m34-ctx-btn" type="button" disabled>✅ 옆 방 문 연결됨</button>';
                html += '<button class="m34-ctx-btn alt" type="button" data-act="autozone" data-zone="' + esc(z.id) + '">' + (aw.changes ? ('🧱 벽+문 자동 완성 <small>' + aw.cost.toLocaleString() + '원</small>') : '✅ 벽·문 완성됨') + '</button>';
                bar.innerHTML = html; bar.hidden = false;
              } else if (bar.hidden) bar.hidden = false;
              return;
            }
          }
        }
        const bar = document.getElementById('m34CtxBar');
        if (bar && bar.dataset && bar.dataset.m39sig) {
          delete bar.dataset.m39sig; bar.innerHTML = ''; bar.hidden = true;
          try { m34CtxSig = ''; } catch (eS) {}
        }
      } catch (e0) {}
      __m39PrevCtxBar();
    };
  }

  document.addEventListener('click', function (e) {
    const tg = e && e.target;
    if (!tg || !tg.closest) return;
    const btn = tg.closest('[data-m39doors]');
    if (!btn) return;
    const z = zoneById(btn.dataset.m39doors);
    if (z) {
      m39AutoDoors(z);
      try { updateInspector(); updateHud(); } catch (e2) {}
    }
  });
  document.addEventListener('click', function (e) {
    const tg = e && e.target;
    if (!tg || !tg.closest) return;
    const btn = tg.closest('[data-m39q]');
    if (!btn) return;
    const act = btn.dataset.m39q;
    if (act === 'doors') {
      const z = m39BestCorridorForDoors();
      if (!z) { showToast('먼저 복도 구역을 놓아주세요'); return; }
      const r = m39AutoDoors(z);
      try { updateInspector(); updateHud(); } catch (e2) {}
      try { window.__HA_M39_LAST_DOORS__ = r; } catch (e3) {}
    } else if (act === 'qline') {
      m39SetTool('m39:corridorline');
    } else if (act === 'qroom') {
      m39SetTool('m39:roomnext');
    }
  });
  function m39SetTool(t) {
    const cur = (typeof tool !== 'undefined') ? tool : '';
    if (cur === t) {
      tool = 'pan';
      showToast(t === 'm39:corridorline' ? '🚪 복도 1줄 도구 OFF' : '🛏️ 복도 옆 방 도구 OFF');
    } else {
      tool = t;
      showToast(t === 'm39:corridorline' ? '🚪 빈 땅을 가로로 드래그하거나 탭 → 5×2 복도 완성! (세로로 드래그하면 세로 복도)' : '🛏️ 복도 옆 빈 땅을 탭 → 3×3 객실 + 문 자동!');
    }
    try { AudioFX.play('tap'); } catch (e) {}
    try { renderStrip(); updateHud(); } catch (e2) {}
    m39UpdatePreviewForDrag();
  }

  /* ---------------- 8) 구역 탭 '쉬운 복도 건축' 빠른 바 ---------------- */
  function m39CorridorZones() {
    const out = [];
    for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'corridor') out.push(G.zones[i]);
    return out;
  }
  function m39BestCorridorForDoors() {
    try {
      if (selected && selected.kind === 'zone') { const z = zoneById(selected.id); if (z && z.type === 'corridor') return z; }
    } catch (e) {}
    let best = null, bestN = 0;
    for (let i = 0; i < G.zones.length; i++) {
      const z = G.zones[i];
      if (z.type !== 'corridor') continue;
      const q = m39DoorQuote(z);
      if (q.spots.length > bestN) { bestN = q.spots.length; best = z; }
    }
    if (best) return best;
    const cs = m39CorridorZones();
    return cs.length ? cs[0] : null;
  }
  function m39SyncQuickBar() {
    const bar = document.getElementById('m39Quick');
    if (!bar) return;
    const show = (mode === 'zone' && G && !m34IntroOpen);
    if (!show) { if (!bar.hidden) bar.hidden = true; bar.dataset.sig = ''; return; }
    const bz = m39BestCorridorForDoors();
    let dq = null;
    try { if (bz) dq = m39DoorQuote(bz); } catch (e) {}
    const doorSub = bz ? (dq && dq.spots.length ? (dq.spots.length + '곳 · ' + dq.cost.toLocaleString() + '원') : (dq && dq.connected.length ? '연결됨 ✓' : '이을 방 없음')) : '복도 없음';
    const sig = tool + '|' + Math.round(G.cash) + '|' + G.zones.length + '|' + doorSub;
    if (bar.dataset.sig === sig && !bar.hidden) return;
    bar.dataset.sig = sig;
    let html = '';
    html += '<button type="button" class="m39-qbtn' + (tool === 'm39:corridorline' ? ' active' : '') + '" data-m39q="qline">🚪 복도 1줄 놓기<small>5×2 · 바닥+외벽 · 문 자동</small></button>';
    html += '<button type="button" class="m39-qbtn' + (tool === 'm39:roomnext' ? ' active' : '') + '" data-m39q="qroom">🛏️ 복도 옆 방 붙이기<small>3×3 객실 + 문 자동</small></button>';
    html += '<button type="button" class="m39-qbtn" data-m39q="doors">🚪 문 자동 달기<small>' + esc(doorSub) + '</small></button>';
    bar.innerHTML = html;
    bar.hidden = false;
  }

  /* ---------------- 9) 뷰 포인터 래핑 + 미리보기 ---------------- */
  let m39Ptrs = new Map();
  let m39Drag = null;
  let m39Hover = null;
  function m39SetPreview(pv) {
    try { window.__M39_PREVIEW__ = pv || null; } catch (e) {}
  }
  function m39UpdatePreviewForDrag() {
    if (!m39ToolIsMine()) { m39SetPreview(null); return; }
    try {
      if (tool === 'm39:corridorline') {
        const st = (m39Drag && m39Drag.start) || m39Hover;
        if (!st) { m39SetPreview(null); return; }
        const mv = !!(m39Drag && m39Drag.moved);
        const cur = mv ? m39Drag.cur : null;
        const rect = m39CorridorRect(st.x, st.y, cur ? cur.x : null, cur ? cur.y : null, mv);
        const q = m39CorridorLineQuote(rect);
        m39SetPreview({ show: true, ok: q.ok, x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2, label: q.ok ? ('🚪 복도 ' + q.cells + '칸 · ' + q.cost.toLocaleString() + '원') : ('❌ ' + q.reason) });
      } else if (tool === 'm39:roomnext') {
        const h = (m39Drag && (m39Drag.cur || m39Drag.start)) || m39Hover;
        if (!h) { m39SetPreview(null); return; }
        const q = m39RoomNextQuote(h.x, h.y);
        if (q.ok) m39SetPreview({ show: true, ok: true, x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, label: '🛏️ 3×3 객실+문 · ' + q.cost.toLocaleString() + '원' });
        else if (q.x1 !== undefined && q.x1 !== null) m39SetPreview({ show: true, ok: false, x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, label: '❌ ' + (q.reason || '') });
        else m39SetPreview(null);
      } else m39SetPreview(null);
    } catch (e) { m39SetPreview(null); }
  }
  function m39IgnoreTarget(e) {
    const tg = e && e.target;
    if (!tg || tg === viewport) return false;
    try { if (tg.closest) return !!tg.closest('button, .inspect-panel, .alert-strip, .guide-pill, .hire-hint, .toast, .ha3d-diag, #haDiagBadge, .m34-ctxbar'); } catch (er) {}
    return false;
  }
  function m39ViewLocal(e) {
    const r = viewport.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  }
  function m39WrapView() {
    if (!view3d || view3d.__m39Wrapped) return;
    const v = view3d;
    const oDown = v.pointerDown, oMove = v.pointerMove, oUp = v.pointerUp, oCancel = v.pointerCancel, oLeave = v.pointerLeave;
    v.pointerDown = function (e) {
      if (!m39ToolIsMine()) return oDown.call(v, e);
      if (m39IgnoreTarget(e)) return;
      const p = m39ViewLocal(e);
      m39Ptrs.set(e.pointerId, p);
      try { if (viewport.setPointerCapture) viewport.setPointerCapture(e.pointerId); } catch (er) {}
      if (m39Ptrs.size > 1) { m39Ptrs.clear(); m39Drag = null; m39SetPreview(null); return; }
      m39Drag = { id: e.pointerId, sx: p.x, sy: p.y, moved: false, start: v.screenToTile(p.x, p.y), cur: null };
      m39Drag.cur = m39Drag.start;
      m39UpdatePreviewForDrag();
    };
    v.pointerMove = function (e) {
      if (!m39ToolIsMine()) return oMove.call(v, e);
      const cur = m39Ptrs.get(e.pointerId);
      if (!cur) {
        if (e.pointerType === 'mouse') { const q = m39ViewLocal(e); m39Hover = v.screenToTile(q.x, q.y); m39UpdatePreviewForDrag(); }
        return;
      }
      const q = m39ViewLocal(e);
      cur.x = q.x; cur.y = q.y;
      if (m39Drag && m39Drag.id === e.pointerId) {
        if (Math.hypot(cur.x - m39Drag.sx, cur.y - m39Drag.sy) > 7) m39Drag.moved = true;
        m39Drag.cur = v.screenToTile(cur.x, cur.y);
        m39UpdatePreviewForDrag();
      }
    };
    v.pointerUp = function (e) {
      if (!m39ToolIsMine()) return oUp.call(v, e);
      m39Ptrs.delete(e.pointerId);
      const d = m39Drag; m39Drag = null;
      if (!d || d.id !== e.pointerId) return;
      const q = m39ViewLocal(e);
      const tt = v.screenToTile(q.x, q.y) || d.cur || d.start;
      if (!tt) return;
      try {
        if (tool === 'm39:corridorline') m39PlaceCorridorLine(d.start.x, d.start.y, tt.x, tt.y, d.moved);
        else if (tool === 'm39:roomnext') m39PlaceRoomNext(tt.x, tt.y);
      } catch (eP) { try { console.error('[M3.9] place failed', eP); } catch (e3) {} }
      m39Hover = tt;
      m39UpdatePreviewForDrag();
      try { updateHud(); } catch (e2) {}
    };
    v.pointerCancel = function (e) {
      if (!m39ToolIsMine()) return oCancel.call(v, e);
      m39Ptrs.delete(e.pointerId); m39Drag = null; m39SetPreview(null);
    };
    v.pointerLeave = function (e) {
      if (!m39ToolIsMine()) return oLeave.call(v, e);
      if (!m39Ptrs.size) { m39Hover = null; m39SetPreview(null); }
    };
    v.__m39Wrapped = true;
  }
  try {
    const H39b = window.__HA_M34_H__;
    if (H39b && typeof H39b.bootAfter === 'function') {
      const prevBoot39 = H39b.bootAfter;
      H39b.bootAfter = function () { try { prevBoot39(); } catch (e) {} try { m39WrapView(); } catch (e2) {} try { m39SyncQuickBar(); } catch (e3) {} };
    }
  } catch (eB39) {}

  /* ---------------- 10) HUD / renderStrip 훅 ---------------- */
  function m39OnHud() {
    try { m39SyncQuickBar(); } catch (e) {}
    try { if (m39ToolIsMine()) m39UpdatePreviewForDrag(); else m39SetPreview(null); } catch (e2) {}
  }
  try {
    const __m39PrevHud = updateHud;
    updateHud = function () { __m39PrevHud(); try { m39OnHud(); } catch (e) {} };
  } catch (eHU) {}
  try {
    const __m39PrevStrip = renderStrip;
    renderStrip = function () { __m39PrevStrip(); try { m39SyncQuickBar(); } catch (e) {} };
  } catch (eRS) {}

  /* ---------------- 11) 테스트 · 진단 API ---------------- */
  try {
    window.__HA_M39__ = {
      corridorAt: function (x, y) { const z = m39CorridorAt(x, y); return z ? { id: z.id, name: z.name, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, status: z.status } : null; },
      speedAt: function (x, y) { return m39SpeedFactor(x, y); },
      corridorZones: function () { return m39CorridorZones().map(function (z) { return { id: z.id, name: z.name, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, status: z.status, reasons: (z.reasonCodes || []).slice() }; }); },
      doorQuote: function (zid) { const z = zoneById(zid); return z ? m39DoorQuote(z) : null; },
      autoDoors: function (zid) { const z = zoneById(zid); return z ? m39AutoDoors(z) : null; },
      bestCorridorForDoors: function () { const z = m39BestCorridorForDoors(); return z ? z.id : null; },
      corridorRect: m39CorridorRect,
      lineQuote: function (sx, sy, cx, cy, moved) { return m39CorridorLineQuote(m39CorridorRect(sx, sy, cx, cy, moved)); },
      placeCorridorLine: function (sx, sy, cx, cy, moved) { return m39PlaceCorridorLine(sx, sy, cx, cy, moved); },
      roomNextQuote: m39RoomNextQuote,
      placeRoomNext: function (tx, ty) { return m39PlaceRoomNext(tx, ty); },
      tool: function () { return tool; },
      setTool: function (t) { m39SetTool(t); },
      stats: function () { return Object.assign({}, m39Stats); },
      tileCost: m39TileCost
    };
  } catch (eAPI) {}
