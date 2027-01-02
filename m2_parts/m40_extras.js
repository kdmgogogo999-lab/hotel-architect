
  /* ==================================================================
   * M4.0 — 초간단 쉬운 모드 · 오프라인 방치 수익 · 단계별 UI 해금
   *   (UI 블록 안에서만 실행 — verify_m1 헤드리스에는 영향 없음)
   *   ① 쉬운 모드(기본 ON): 하단 큰 원터치 4버튼
   *      ＋ 방 붙이기 · ⬆ 객실 업그레이드 · ＋ 복도 확장 · 👷 직원
   *      + 🛠️ 직접 꾸미기 → 기존 5탭 자유 건축 모드 (돌아오기 🪄)
   *   ② 오프라인 방치 수익: 마지막 저장 뒤 5분 이상 → 최대 8시간 캡 → 🌙 수령 팝업
   *      (이중 수령 가드 · lastSeenAt 즉시 갱신 · 슬롯별 원장)
   *   ③ 단계별 UI 해금: 1단계 핵심 버튼만 → 2단계+ ✨ 새 시설 · ⭐ 리뷰
   *      → 3단계+ 🤝 인재 시장 · ✈️ 지점 이적
   * ================================================================== */
  const M40_MAX_HOURS = 8;
  const M40_MIN_MS = 5 * 60 * 1000;
  const M40_RATE_PER_DAY = 6;          /* 1시간 = 게임 30일 × 20% 가동률 */
  const M40_OFF_KEY = 'ha_m40_off_';
  const M40_MODE_KEY = 'ha_m40_mode';
  let m40EasyOn = true;
  let m40BootDone = false;
  let m40EasySig = '';
  let m40QuoteKey = '';
  let m40QuoteCache = null;
  let m40OffTries = 0;
  const m40Stat = { rooms: 0, upgrades: 0, corridorExt: 0, corridorNew: 0, staffOpens: 0, hires: 0, offlineShown: 0, offlineClaimed: 0, claims: 0, toggles: 0 };

  function m40IsIntroOpen() {
    try { return !!(window.__HA_M34__ && window.__HA_M34__.isIntroOpen && window.__HA_M34__.isIntroOpen()); } catch (e) { return false; }
  }
  function m40Body() { try { return (typeof document !== 'undefined' && document.body) ? document.body : null; } catch (e) { return null; } }

  /* ---------------- 1) 쉬운 모드 / 직접 꾸미기 토글 ---------------- */
  function m40ApplyEasyUi() {
    try {
      const dock = (typeof document !== 'undefined' && document.querySelector) ? document.querySelector('.dock') : null;
      if (dock && dock.classList) dock.classList.toggle('m40-easy-on', !!m40EasyOn);
      const bd = m40Body();
      if (bd && bd.classList) bd.classList.toggle('m40-easy', !!m40EasyOn);
    } catch (e) {}
    try {
      const bar = document.getElementById('m40Easy');
      if (bar) bar.hidden = !m40EasyOn;
    } catch (e2) {}
  }
  function m40EnsureBackBtn() {
    try {
      if (document.getElementById('m40EasyBack')) return;
      const tabs = document.getElementById('modeTabs');
      if (!tabs || !tabs.appendChild || !document.createElement) return;
      const b = document.createElement('button');
      b.type = 'button';
      b.id = 'm40EasyBack';
      b.className = 'm40-backbtn';
      b.setAttribute('data-m40', 'easyback');
      b.title = '쉬운 모드로 돌아가기';
      b.textContent = '🪄';
      tabs.appendChild(b);
    } catch (e) {}
  }
  function m40SetEasy(on, silent) {
    m40EasyOn = !!on;
    m40Stat.toggles++;
    try { storageSet(M40_MODE_KEY, m40EasyOn ? 'easy' : 'free'); } catch (e0) {}
    m40ApplyEasyUi();
    if (m40EasyOn) {
      try { tool = 'pan'; dragStartTile = null; dragCurTile = null; } catch (e1) {}
      try { selected = null; inspectorOpen = false; inspectPanel.classList.remove('show'); } catch (e2) {}
    } else {
      try { renderStrip(); } catch (e3) {}
    }
    m40EasySig = ''; m40QuoteKey = '';
    try { updateHud(); } catch (e4) {}
    /* M6.3.3 — 쉬운/자유 모드 전환 즉시 관리인 안내 말풍선 재배치(110ms 스로틀 대기로 화면 밖 배치되는 것 방지) */
    try { if (window.__HA_M46__ && typeof window.__HA_M46__.refresh === 'function') window.__HA_M46__.refresh(); } catch (e46r) {}
    if (!silent) {
      try { AudioFX.play('tap'); } catch (e5) {}
      showToast(m40EasyOn ? '🪄 쉬운 모드 ON — 큰 버튼 하나로 뚝딱!' : '🛠️ 직접 꾸미기 — 5탭으로 자유롭게 건축해요!');
    }
  }

  /* ---------------- 2) 쉬운 모드 원터치 액션 ---------------- */
  function m40Anchor() {
    for (let i = 0; i < G.zones.length; i++) {
      const z = G.zones[i];
      if (z.type === 'lobby') return { x: (z.x1 + z.x2 + 1) / 2, y: (z.y1 + z.y2 + 1) / 2 };
    }
    return { x: (G.entry ? G.entry.x : G.cols / 2) + 0.5, y: (G.entry ? G.entry.y : G.rows / 2) - 0.5 };
  }

  /* 2-1) ＋ 방 붙이기 — 복도(없으면 로비) 옆 최적 자리에 3×3 객실 + 문 + 간이 매트 */
  function m40TutorialRoomQuote() {
    try {
      if (!window.__HA_M32__ || !window.__HA_M32__.rec) return null;
      const rec = window.__HA_M32__.rec;
      if (!rec || !rec.door) return null;
      const d = rec.door;
      let side = null;
      if (m39CorridorAt(d.x, d.y + 1)) side = 'up';
      else if (m39CorridorAt(d.x, d.y - 1)) side = 'down';
      else if (m39CorridorAt(d.x + 1, d.y)) side = 'left';
      else if (m39CorridorAt(d.x - 1, d.y)) side = 'right';
      if (!side) return null;
      const q = m39RoomQuote({ x1: rec.x1, y1: rec.y1, x2: rec.x2, y2: rec.y2, door: rec.door, side: side });
      if (!q || !q.ok) return null;
      q.tutorial = true; q.score = -1e9;
      return q;
    } catch (e) { return null; }
  }
  function m40FindRoomSpot() {
    if (!G) return null;
    const tq = m40TutorialRoomQuote();
    if (tq) return tq;   /* 빛나는 자리(튜토리얼 방 자리)가 아직 비어 있으면 가장 먼저 */
    const hubs = [];
    for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'corridor') hubs.push(G.zones[i]);
    if (!hubs.length) for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'lobby') hubs.push(G.zones[i]);
    if (!hubs.length) return null;
    const an = m40Anchor();
    const sides = ['up', 'right', 'down', 'left'];
    const seen = {};
    let best = null, bestScore = 1e9;
    for (let hi = 0; hi < hubs.length; hi++) {
      const hz = hubs[hi];
      for (let tx = hz.x1 - 3; tx <= hz.x2 + 3; tx++) {
        for (let ty = hz.y1 - 3; ty <= hz.y2 + 3; ty++) {
          for (let si = 0; si < sides.length; si++) {
            const rect = m39RoomRectFor(hz, tx, ty, sides[si]);
            if (!rect) continue;
            const k = rect.x1 + ',' + rect.y1 + ',' + rect.x2 + ',' + rect.y2 + ':' + rect.side + ':' + rect.door.x + ',' + rect.door.y;
            if (seen[k]) continue; seen[k] = 1;
            let q = null;
            try { q = m39RoomQuote(rect); } catch (eQ) { q = null; }
            if (!q || !q.ok) continue;
            q.hubId = hz.id; q.hubType = hz.type;
            q.score = Math.abs(q.door.x - an.x) + Math.abs(q.door.y - an.y) + q.cost / 400;
            if (q.score < bestScore) { bestScore = q.score; best = q; }
          }
        }
      }
    }
    return best;
  }
  function m40PlaceRoomQuote(q) {
    if (!q || !q.ok) { showToast('🛏️ ' + ((q && q.reason) || '여기에 방을 붙일 수 없어요')); return null; }
    if (G.cash < q.cost) { showToast('코인이 부족해요 (방 붙이기 ' + q.cost.toLocaleString() + '원)'); return null; }
    const gross = q.floorCost + q.wallCost + q.doorCost + q.bedCost;
    const refund = q.doorRefund || 0;
    G.cash -= gross; G.daily.capex += gross;
    if (refund) { G.cash += refund; G.daily.refunds += refund; }
    for (let i = 0; i < q.floorCells.length; i++) { const c = q.floorCells[i]; const t = G.tiles[c[1]][c[0]]; t.floor = 'wood'; t.pf = true; }
    for (let i = 0; i < q.wallCells.length; i++) { const c = q.wallCells[i]; const t = G.tiles[c[1]][c[0]]; t.wall = true; t.door = false; t.pw = true; t.pd = false; }
    const dt = G.tiles[q.door.y][q.door.x];
    if (!dt.door) { dt.wall = false; dt.door = true; dt.pd = true; dt.pw = false; }
    const aw0 = G.autoWall; G.autoWall = false;
    let z = null;
    try { z = paintZone('room', q.x1, q.y1, q.x2, q.y2); } catch (eP) { z = null; }
    G.autoWall = aw0;
    if (!z) { G.cash += gross - refund; G.daily.capex -= gross; if (refund) G.daily.refunds -= refund; showToast('방을 붙일 수 없어요'); return null; }
    const bedDef = ITEM_BY_ID['bed_001'];
    const txId = 'tx_m40_' + (++G.seq);
    G.paidTxIds.push(txId);
    const bedSide = (q.side === 'left' || q.side === 'right');
    const bedX = bedSide ? (q.x1 + 1) : q.x1, bedY = bedSide ? q.y1 : (q.y1 + 1), bedRot = bedSide ? 0 : 1;
    const inst = { uid: 'i_' + (++G.seq), itemId: 'bed_001', x: bedX, y: bedY, rot: bedRot, state: 'pending_build', paidPrice: bedDef.price, paidTxId: txId, paidCost: bedDef.price, source: 'paid', reserved: [], progress: 0, broken: false };
    G.instances.push(inst); reindexInstances();
    enqueueJob('build', inst.uid, z.id, { paidTxId: txId });
    bumpTopology(); saveState(true);
    try { AudioFX.play('place'); } catch (e0) {}
    try { addFloat((q.x1 + 1.5) * TILE, q.y1 * TILE, '🛏️ 새 방!', '#3d7fd0'); } catch (eF) {}
    showToast('🛏️ 3×3 객실 완성! 바닥+벽+문+침대 · ' + q.cost.toLocaleString() + '원');
    try { updateHud(); } catch (e2) {}
    return { zone: z, cost: q.cost, inst: inst, door: q.door, x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, side: q.side };
  }
  function m40EasyAddRoom() {
    if (!G) return null;
    const q = m40FindRoomSpot();
    if (!q) { showToast('🛏️ 방을 붙일 자리가 없어요 — 먼저 ＋ 복도 확장!'); return null; }
    if (G.cash < q.cost) { showToast('코인이 부족해요 (방 붙이기 ' + q.cost.toLocaleString() + '원)'); return null; }
    const r = m40PlaceRoomQuote(q);
    if (r) { m40Stat.rooms++; m40QuoteKey = ''; m40EasySig = ''; try { updateHud(); } catch (e) {} }
    return r;
  }

  /* 2-2) ⬆ 객실 업그레이드 — 가장 낮은 등급 객실의 침대를 다음 ★로 (기존 5★ 계보) */
  function m40RoomBeds() {
    const out = [];
    if (!G) return out;
    for (let i = 0; i < G.zones.length; i++) {
      const z = G.zones[i];
      if (z.type !== 'room') continue;
      for (let j = 0; j < G.instances.length; j++) {
        const it = G.instances[j];
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        if (m34SlotOfItem(it.itemId) !== 'bed') continue;
        out.push({ zone: z, inst: it });
        break;
      }
    }
    return out;
  }
  function m40UpgradeState() {
    const beds = m40RoomBeds();
    let best = null, lockedBest = null, maxed = 0;
    for (let i = 0; i < beds.length; i++) {
      const it = beds[i].inst;
      let info = null;
      try { info = m34UpgradeInfo(it); } catch (e) { info = null; }
      if (!info) { maxed++; continue; }
      const curTier = (ITEM_BY_ID[it.itemId] || {}).tier || 1;
      const locked = info.next.unlockStage > cityStage();
      const cand = { zone: beds[i].zone, inst: it, info: info, curTier: curTier, locked: locked, priceDiff: info.priceDiff };
      if (locked) { if (!lockedBest || curTier < lockedBest.curTier) lockedBest = cand; continue; }
      if (!best || curTier < best.curTier) best = cand;
    }
    if (best) return best;
    if (lockedBest) return lockedBest;
    return { none: true, maxed: maxed, beds: beds.length };
  }
  function m40FindUpgradeSpot(z, inst, nextDef) {
    for (let y = z.y1; y <= z.y2; y++) for (let x = z.x1; x <= z.x2; x++) {
      for (let r = 0; r < 4; r++) {
        const cells = footprintWorld(nextDef, r, x, y);
        let ok = true;
        for (let i = 0; i < cells.length; i++) {
          const c = cells[i];
          if (c[0] < z.x1 || c[0] > z.x2 || c[1] < z.y1 || c[1] > z.y2) { ok = false; break; }
          const t = G.tiles[c[1]][c[0]];
          if (t.wall || t.door || t.floor === 'road') { ok = false; break; }
          const uidHere = INST_AT.get(key2(c[0], c[1]));
          if (uidHere && uidHere !== inst.uid) { ok = false; break; }
        }
        if (ok) return { x: x, y: y, rot: r };
      }
    }
    return null;
  }
  function m40EasyUpgrade() {
    if (!G) return null;
    const cand = m40UpgradeState();
    if (!cand || cand.none) { showToast('⬆ 업그레이드할 침대가 없어요 — 먼저 [+ 방]!'); return null; }
    if (cand.locked) { showToast('🔒 ' + cand.info.next.name + '은(는) ' + cand.info.next.unlockStage + '단계에 해금돼요'); return null; }
    if (G.cash < cand.priceDiff) { showToast('코인이 부족해요 (객실 업그레이드 차액 ' + cand.priceDiff.toLocaleString() + '원)'); return null; }
    const inst = cand.inst;
    let moved = false;
    try { if (!m34CanFit(inst, cand.info.next)) moved = true; } catch (eC) { moved = true; }
    if (moved) {
      const spot = m40FindUpgradeSpot(cand.zone, inst, cand.info.next);
      if (!spot) { showToast('자리가 부족해요 — 방 안에 다른 가구가 많아요'); return null; }
      inst.x = spot.x; inst.y = spot.y; inst.rot = spot.rot;
    }
    const r = m34UpgradeInst(inst);
    if (r) { m40Stat.upgrades++; m40QuoteKey = ''; m40EasySig = ''; try { updateHud(); } catch (e) {} }
    return r;
  }

  /* 2-3) ＋ 복도 확장 — 기존 복도 구역을 길이 방향으로 5칸 연장 (없으면 로비 옆에 새 복도 5×2) */
  function m40RectTouchesZone(rc, z) {
    for (let i = 0; i < z.cells.length; i++) {
      const c = z.cells[i];
      if (c[0] >= rc.x1 && c[0] <= rc.x2 && c[1] >= rc.y1 && c[1] <= rc.y2) return true;
      const dx = c[0] < rc.x1 ? rc.x1 - c[0] : (c[0] > rc.x2 ? c[0] - rc.x2 : 0);
      const dy = c[1] < rc.y1 ? rc.y1 - c[1] : (c[1] > rc.y2 ? c[1] - rc.y2 : 0);
      if (dx + dy <= 1) return true;
    }
    return false;
  }
  function m40CorridorExtQuote(z, c) {
    const q = { ok: false, reason: '', x1: c.x1, y1: c.y1, x2: c.x2, y2: c.y2, dir: c.dir, zoneId: z.id, horiz: (c.dir === 'left' || c.dir === 'right'), cells: [], wallCells: [], floorCost: 0, wallCost: 0, refund: 0, cost: 0 };
    for (let y = c.y1; y <= c.y2; y++) for (let x = c.x1; x <= c.x2; x++) {
      if (!inBounds(x, y)) { q.reason = '부지 밖이에요'; return q; }
      const t = G.tiles[y][x];
      if (t.floor === 'road') { q.reason = '도로예요'; return q; }
      if (t.door) { q.reason = '문이 있어요'; return q; }
      if (t.wall && t.pw) q.refund += Math.floor(WALL_COST * DEMOLISH_REFUND);   /* 내가 지은 벽은 허물고 환급 */
      if (INST_AT.has(key2(x, y))) { q.reason = '가구가 있어요'; return q; }
      if (ZONE_AT.has(key2(x, y))) { q.reason = '이미 구역이 있어요'; return q; }
      q.cells.push([x, y]);
      if (!(t.floor === 'carpet' && t.pf)) q.floorCost += FLOORS.carpet.cost;
    }
    const inNew = function (x, y) { return x >= c.x1 && x <= c.x2 && y >= c.y1 && y <= c.y2; };
    const inOld = function (x, y) { return ZONE_AT.get(key2(x, y)) === z.id; };
    for (let y = c.y1 - 1; y <= c.y2 + 1; y++) for (let x = c.x1 - 1; x <= c.x2 + 1; x++) {
      if (inNew(x, y)) continue;
      if (!inBounds(x, y)) continue;
      if (inOld(x, y)) continue;
      const t = G.tiles[y][x];
      if (t.floor === 'road') continue;
      if (t.wall || t.door) continue;
      if (INST_AT.has(key2(x, y))) continue;
      if (ZONE_AT.has(key2(x, y))) continue;
      q.wallCells.push([x, y]);
    }
    q.wallCost = q.wallCells.length * WALL_COST;
    q.cost = q.floorCost + q.wallCost - q.refund;
    q.ok = true;
    return q;
  }
  function m40CorridorExtList() {
    const out = [];
    if (!G) return out;
    const an = m40Anchor();
    for (let i = 0; i < G.zones.length; i++) {
      const z = G.zones[i];
      if (z.type !== 'corridor') continue;
      const w = z.x2 - z.x1 + 1, h = z.y2 - z.y1 + 1;
      const cand = [];
      if (w >= h) {
        cand.push({ dir: 'right', x1: z.x2 + 1, y1: z.y1, x2: z.x2 + 5, y2: z.y2 });
        cand.push({ dir: 'left', x1: z.x1 - 5, y1: z.y1, x2: z.x1 - 1, y2: z.y2 });
      } else {
        cand.push({ dir: 'down', x1: z.x1, y1: z.y2 + 1, x2: z.x2, y2: z.y2 + 5 });
        cand.push({ dir: 'up', x1: z.x1, y1: z.y1 - 5, x2: z.x2, y2: z.y1 - 1 });
      }
      for (let ci = 0; ci < cand.length; ci++) {
        const q = m40CorridorExtQuote(z, cand[ci]);
        if (!q.ok) continue;
        const cx = (q.x1 + q.x2 + 1) / 2, cy = (q.y1 + q.y2 + 1) / 2;
        q.score = Math.abs(cx - an.x) + Math.abs(cy - an.y) + q.cost / 600;
        q.corridorName = z.name;
        out.push(q);
      }
    }
    out.sort(function (a, b) { return a.score - b.score; });
    return out;
  }
  function m40ApplyCorridorExt(q) {
    if (!q || !q.ok) return null;
    if (G.cash < q.cost) { showToast('코인이 부족해요 (복도 확장 ' + q.cost.toLocaleString() + '원)'); return null; }
    const z = zoneById(q.zoneId);
    if (!z) return null;
    const gross = q.floorCost + q.wallCost;
    G.cash -= gross; G.daily.capex += gross;
    if (q.refund) { G.cash += q.refund; G.daily.refunds += q.refund; }
    for (let i = 0; i < q.cells.length; i++) { const c = q.cells[i]; const t = G.tiles[c[1]][c[0]]; if (t.wall) { t.wall = false; t.pw = false; } if (!(t.floor === 'carpet' && t.pf)) { t.floor = 'carpet'; t.pf = true; } }
    for (let i = 0; i < q.wallCells.length; i++) { const c = q.wallCells[i]; const t = G.tiles[c[1]][c[0]]; t.wall = true; t.door = false; t.pw = true; t.pd = false; }
    z.x1 = Math.min(z.x1, q.x1); z.y1 = Math.min(z.y1, q.y1); z.x2 = Math.max(z.x2, q.x2); z.y2 = Math.max(z.y2, q.y2);
    z.cells = [];
    for (let y = z.y1; y <= z.y2; y++) for (let x = z.x1; x <= z.x2; x++) z.cells.push([x, y]);
    z.area = z.cells.length;
    reindexZones(); bumpTopology(); saveState(true);
    m40Stat.corridorExt++;
    try { AudioFX.play('place'); } catch (e0) {}
    try { addFloat((q.x1 + 2.5) * TILE, q.y1 * TILE, '🚪 복도 확장!', '#9a8667'); } catch (eF) {}
    /* M6.6.2 P2-6 [GPT #576] — 실제 신규 방 pill 이 있을 때만 '방을 붙일 수 있어요' 안내 */
    var __roomN662 = 0;
    try { if (window.__HA_M662__ && typeof window.__HA_M662__.roomSlotsReady === 'function') __roomN662 = window.__HA_M662__.roomSlotsReady(); } catch (eR662) {}
    try { if (window.__HA_M662__ && typeof window.__HA_M662__.noteExtToast === 'function') window.__HA_M662__.noteExtToast(__roomN662, q.cost, 'm40'); } catch (eN662) {}
    showToast('🚪 복도 +5칸 확장!' + (__roomN662 > 0 ? ' 이제 이 옆에 방을 붙일 수 있어요' : '') + ' · ' + q.cost.toLocaleString() + '원');
    try { updateHud(); } catch (e2) {}
    return { zoneId: z.id, cost: q.cost, dir: q.dir, x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, walls: q.wallCells.length };
  }
  function m40CorridorLineSpots(hubs) {
    const out = [];
    const an = m40Anchor();
    const seen = {};
    for (let hi = 0; hi < hubs.length; hi++) {
      const hz = hubs[hi];
      for (let y = hz.y1 - 3; y <= hz.y2 + 1; y++) {
        for (let x = hz.x1 - 5; x <= hz.x2 + 1; x++) {
          const rects = [{ x1: x, y1: y, x2: x + 4, y2: y + 1, horiz: true }, { x1: x, y1: y, x2: x + 1, y2: y + 4, horiz: false }];
          for (let ri = 0; ri < 2; ri++) {
            const rc = rects[ri];
            const k = rc.x1 + ',' + rc.y1 + ',' + rc.x2 + ',' + rc.y2;
            if (seen[k]) continue; seen[k] = 1;
            const adj = m40CorridorDoorCheck(rc);
            if (!adj.ok) continue;
            let q = null;
            try { q = m39CorridorLineQuote(rc); } catch (eQ) { q = null; }
            if (!q || !q.ok) continue;
            q.horiz = rc.horiz; q.hubId = hz.id; q.hubType = hz.type;
            /* 문 자동 연결 비용을 m39DoorQuote와 같은 계산으로 미리 포함 */
            let dq = { spots: [], cost: 0 };
            try {
              const tmp = { id: '__m40tmpzone', type: 'corridor', x1: rc.x1, y1: rc.y1, x2: rc.x2, y2: rc.y2, cells: [] };
              for (let yy = rc.y1; yy <= rc.y2; yy++) for (let xx = rc.x1; xx <= rc.x2; xx++) tmp.cells.push([xx, yy]);
              dq = m39DoorQuote(tmp);
            } catch (eD) { dq = { spots: [], cost: 0 }; }
            q.doorAdd = dq.spots.length;
            q.cost += dq.cost || 0;
            const cx = (rc.x1 + rc.x2 + 1) / 2, cy = (rc.y1 + rc.y2 + 1) / 2;
            q.score = Math.abs(cx - an.x) + Math.abs(cy - an.y) + q.cost / 600;
            out.push(q);
          }
        }
      }
    }
    out.sort(function (a, b) { return a.score - b.score; });
    return out;
  }
  /* 새 복도 5×2 둘레 타일이 방/로비/시설과 문으로 이어질 수 있는지 (한 칸 벽 틈 포함) */
  function m40CorridorDoorCheck(rc) {
    const res = { ok: false, door: false };
    for (let y = rc.y1; y <= rc.y2; y++) for (let x = rc.x1; x <= rc.x2; x++) {
      for (let d = 0; d < DIRS.length; d++) {
        const dx = DIRS[d][0], dy = DIRS[d][1];
        const tx = x + dx, ty = y + dy;
        if (tx >= rc.x1 && tx <= rc.x2 && ty >= rc.y1 && ty <= rc.y2) continue;
        if (!inBounds(tx, ty)) continue;
        const t = G.tiles[ty][tx];
        if (t.door) { res.ok = true; res.door = true; continue; }
        if (t.floor === 'road') continue;
        if (INST_AT.has(key2(tx, ty))) continue;
        const ux = tx + dx, uy = ty + dy;
        if (!inBounds(ux, uy)) continue;
        const uid = ZONE_AT.get(key2(ux, uy));
        if (!uid) continue;
        const uz = ZONE_BY_ID.get(uid);
        if (!uz || M39_ADJ_TYPES.indexOf(uz.type) === -1) continue;
        if (!canWalk(ux, uy, null)) continue;
        res.ok = true;
      }
    }
    return res;
  }
  function m40FirstCorridorLineQuote() {
    if (!G) return null;
    const hubs = [];
    for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'lobby') hubs.push(G.zones[i]);
    if (!hubs.length) { for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'corridor') hubs.push(G.zones[i]); }
    const sp = m40CorridorLineSpots(hubs);
    return sp.length ? sp[0] : null;
  }
  function m40QuietInspect() {
    try { selected = null; inspectorOpen = false; inspectPanel.classList.remove('show'); } catch (e) {}
  }
  function m40EasyExpandCorridor() {
    if (!G) return null;
    const exts = m40CorridorExtList();
    if (exts.length) {
      const r = m40ApplyCorridorExt(exts[0]);
      if (r) { m40QuoteKey = ''; m40EasySig = ''; try { updateHud(); } catch (e) {} }
      return r;
    }
    const cs = [], lobbies = [];
    for (let i = 0; i < G.zones.length; i++) { const z = G.zones[i]; if (z.type === 'corridor') cs.push(z); else if (z.type === 'lobby') lobbies.push(z); }
    const hubs = lobbies.length ? lobbies : cs;
    const spots = m40CorridorLineSpots(hubs);
    if (!spots.length) { showToast('🚪 복도를 더 늘릴 자리가 없어요 — 🛠️ 직접 꾸미기에서 놓아보세요'); return null; }
    const q = spots[0];
    if (G.cash < q.cost) { showToast('코인이 부족해요 (복도 5×2 ' + q.cost.toLocaleString() + '원)'); return null; }
    const r = m39PlaceCorridorLine(q.x1, q.y1, q.horiz ? q.x2 : q.x1, q.horiz ? q.y1 : q.y2, true);
    if (r) { m40Stat.corridorNew++; m40QuoteKey = ''; m40EasySig = ''; if (m40EasyOn) m40QuietInspect(); try { updateHud(); } catch (e) {} }
    return r;
  }

  /* 2-4) 👷 직원 — 빠른 고용/구인광고 1탭 진입 */
  function m40OpenStaffQuick() {
    if (!G) return;
    m40Stat.staffOpens++;
    const stage = cityStage();
    /* M6.6 [동명님 #14663] — 직원 창 상단 탭 바: [빠른 고용] | [🤝 인재 시장] (3단계 전에는 🔒 · 클릭 시 안내) */
    const tabs = '<div class="m66-staff-tabs" role="tablist" aria-label="직원 창 탭">' +
      '<button type="button" role="tab" aria-selected="true" class="m66-stab active" data-m66stab="quick">빠른 고용</button>' +
      '<button type="button" role="tab" aria-selected="false" class="m66-stab' + (stage >= 3 ? '' : ' locked') + '" data-m66stab="talent">' +
        (stage >= 3 ? '🤝 인재 시장' : '🤝 인재 시장 <span class="m66-stab-lock">🔒</span>') + '</button>' +
      '</div>';
    let html = tabs + '<p class="m40-sq-lead">누르면 바로 출근해요 · 지금 <b>' + G.staff.length + '명</b> 근무 중</p><div class="m40-sq-list">';
    /* M6.6.1 [동명님 #14492] 전담 직원 4종(바텐더·헬스장 관리·DJ·라운지 매니저)도 시설이 있으면 고용 목록에 노출 */
    const hireRoles = (window.__HA_M64__ && typeof window.__HA_M64__.hireRoles === 'function') ? window.__HA_M64__.hireRoles() : STAFF_ROLES;
    for (let i = 0; i < hireRoles.length; i++) {
      const r = hireRoles[i];
      const info = ROLE_INFO[r]; if (!info) continue;
      const cnt = staffCount(r);
      const cost = hireCost(r);
      const short = (typeof M33_STAFF_SHORT !== 'undefined' && M33_STAFF_SHORT[r]) || info.name;
      html += '<div class="m40-sq-row"><span class="m40-sq-ico">' + info.emoji + '</span>' +
        '<span class="m40-sq-main"><b>' + esc(short) + '</b> <small>' + cnt + '명 · ' + esc(info.desc || '') + '</small></span>' +
        '<button type="button" class="m40-sq-hire' + (G.cash < cost ? ' short' : '') + '" data-m40hire="' + r + '">' + cost.toLocaleString() + '원</button></div>';
    }
    /* M6.6 [동명님 #14678] — 시설 미보유 전담 직원 4종은 숨기지 않고 🔒 잠김 미리보기 카드로 표시 (data-m40hire 없음 → 고용 불가) */
    try {
      const m64api = window.__HA_M64__;
      if (m64api && typeof m64api.facilityRoleVisible === 'function') {
        const lockDefs = [
          { role: 'bartender', name: '바텐더', fac: '바' },
          { role: 'gymkeeper', name: '헬스장 관리', fac: '헬스장' },
          { role: 'spatherapist', name: '스파 테라피스트', fac: '스파' },
          { role: 'dj', name: 'DJ 호스트', fac: '댄스홀' },
          { role: 'loungemgr', name: '라운지 매니저', fac: '스카이라운지' }
        ];
        for (let li = 0; li < lockDefs.length; li++) {
          const ld = lockDefs[li];
          if (m64api.facilityRoleVisible(ld.role)) continue;
          html += '<div class="m40-sq-row m66-lock-row locked" data-m66locked="' + ld.role + '">' +
            '<span class="m40-sq-ico">🔒</span>' +
            '<span class="m66-lock-main"><span class="m66-lock-name">' + ld.name + '</span>' +
            '<span class="m66-lock-sub">' + ld.fac + ' 완공 시 열림</span></span></div>';
        }
      }
    } catch (eLock) {}
    html += '</div><div class="m40-sq-extra">';
    html += '<button type="button" class="m40-sq-extra-btn" data-m40staff="recruit">📣 구인광고 <small>블라인드 3명 · 경력직</small></button>';
    if (stage >= 3) html += '<button type="button" class="m40-sq-extra-btn" data-m40staff="fa">🤝 인재 시장 <small>경력직 스카우트</small></button>';
    html += '</div>';
    html += '<p class="m40-sq-note">' + (stage >= 3 ? '🤝 인재 시장에서 경력직을 스카우트할 수 있어요.' : '3단계가 되면 🤝 인재 시장이 열려요.') + ' 📣 구인광고는 매일 새 후보 3명이 와요.</p>';
    openModal('👷 직원 빠른 고용', html);
  }

  /* 2-5) ✨ 새 시설 (2단계+) — 단계별 구역 해금 안내 */
  function m40OpenFacilities() {
    const stage = cityStage();
    const types = ['restaurant', 'bar', 'pool', 'dance', 'spa', 'gym'];
    let html = '<p class="m40-fac-lead">단계가 오르면 새 시설이 열려요 · 지금 <b>' + stage + '단계</b></p><div class="m40-fac-list">';
    for (let i = 0; i < types.length; i++) {
      const t = types[i]; const zt = ZONE_TYPES[t];
      if (!zt) continue;
      const locked = zt.unlockStage > stage;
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
  }
  function m40StartZone(t) {
    const zt = ZONE_TYPES[t];
    if (!zt) return;
    if (zt.unlockStage > cityStage()) { showToast('🔒 ' + zt.name + '은(는) ' + zt.unlockStage + '단계에 해금돼요'); return; }
    try { closeModal(); } catch (e0) {}
    m40SetEasy(false, true);
    try { setMode('zone'); tool = 'zone:' + t; renderStrip(); updateHud(); } catch (e1) {}
    showToast('🟩 ' + zt.name + ' 구역을 칠할 자리를 드래그하세요! (🛋️ 필요한 가구는 가구 탭에서)');
  }

  /* ---------------- 3) 오프라인 방치 수익 (최대 8시간 캡 · 이중 수령 가드) ---------------- */
  function m40OffSlotId() {
    try { const s = m34ActiveSlot(); return (s && s.id) ? s.id : null; } catch (e) { return null; }
  }
  function m40OffKey(id) { return M40_OFF_KEY + id; }
  function m40OffRead(id) {
    try {
      const raw = storageGet(m40OffKey(id));
      if (!raw) return null;
      const o = JSON.parse(raw);
      if (!o || typeof o !== 'object') return null;
      return o;
    } catch (e) { return null; }
  }
  function m40OffWrite(id, rec) { try { storageSet(m40OffKey(id), JSON.stringify(rec)); } catch (e) {} }
  function m40OfflineRooms() {
    let n = 0, sum = 0;
    try {
      /* M6.3.3 [GPT #528 P2] — 다층 호텔 방치수익은 지금 보는 층이 아니라 해금된 전 층(1F~5F)의
       * 정상(valid) 객실을 합산한다 (1F/5F 어느 화면에서 봐도 동일 값) */
      let floors = null;
      try {
        if (window.__HA_M61__ && typeof window.__HA_M61__.ready === 'function' && window.__HA_M61__.ready() && window.__HA_M61__.__M) floors = window.__HA_M61__.__M.floors;
      } catch (eF) { floors = null; }
      if (floors && floors.length) {
        for (let f = 0; f < floors.length; f++) {
          const fl = floors[f]; if (!fl) continue;
          if (f > 0 && !fl.unlocked) continue;
          const zs = fl.zones || [];
          for (let i = 0; i < zs.length; i++) {
            const z = zs[i];
            if (!z || z.type !== 'room' || z.status !== 'valid') continue;
            n++; sum += roomRate(z);
          }
        }
        return { n: n, sum: sum };
      }
      for (let i = 0; i < G.zones.length; i++) {
        const z = G.zones[i];
        if (z.type !== 'room' || z.status !== 'valid') continue;
        n++; sum += roomRate(z);
      }
    } catch (e) {}
    return { n: n, sum: sum };
  }
  function m40OfflineHourly() {
    const rr = m40OfflineRooms();
    let rep = 3;
    try { rep = repStars(); } catch (e) { rep = 3; }
    const mult = 1 + clamp((rep - 3) * 0.05, 0, 0.25);
    return Math.round(rr.sum * M40_RATE_PER_DAY * mult);
  }
  function m40OfflineCalc(elapsedMs) {
    const cap = M40_MAX_HOURS * 3600 * 1000;
    const el = Math.max(0, elapsedMs || 0);
    const capped = Math.min(el, cap);
    const hourly = m40OfflineHourly();
    let amt = Math.floor(hourly * capped / 3600000);
    if (capped >= M40_MIN_MS && amt < 1 && hourly > 0) amt = 1;
    return { amt: amt, elapsedMs: el, cappedMs: capped, cappedOut: el > cap, hourly: hourly, rooms: m40OfflineRooms().n };
  }
  function m40OfflineBootCheck() {
    try {
      const id = m40OffSlotId(); if (!id) return null;
      let rec = m40OffRead(id);
      const now = Date.now();
      if (!rec) {
        let base = now;
        try { const s = m34ActiveSlot(); base = (s && (s.updatedAt || s.createdAt)) || now; } catch (e0) {}
        rec = { v: 1, lastSeenAt: base, pending: 0, pendingAt: 0 };
        m40OffWrite(id, rec);
      }
      if (rec.pending > 0) return rec;
      const elapsed = now - (rec.lastSeenAt || now);
      if (elapsed < M40_MIN_MS) return rec;
      const calc = m40OfflineCalc(elapsed);
      rec.lastSeenAt = now;
      if (calc.amt > 0) {
        rec.pending = calc.amt; rec.pendingAt = now;
        rec.pendingElapsed = calc.cappedMs; rec.pendingHourly = calc.hourly; rec.pendingRooms = calc.rooms; rec.pendingCap = calc.cappedOut;
      }
      m40OffWrite(id, rec);
      return rec;
    } catch (e) { return null; }
  }
  function m40FmtDur(ms) {
    const m = Math.floor((ms || 0) / 60000), h = Math.floor(m / 60), mm = m % 60;
    if (h > 0) return h + '시간' + (mm ? ' ' + mm + '분' : '');
    return mm + '분';
  }
  function m40OfflinePopup(rec) {
    if (!rec || !(rec.pending > 0)) return false;
    const amt = Math.floor(rec.pending);
    const el = rec.pendingElapsed || 0;
    let html = '<div class="m40-off" id="m40OfflinePopup">';
    html += '<div class="m40-off-emoji">🌙</div>';
    html += '<div class="m40-off-title">쉬는 동안 호텔이 <b>' + amt.toLocaleString() + '원</b> 벌었어요!</div>';
    html += '<div class="m40-off-sub">' + m40FmtDur(el) + ' 동안 쉬었어요 · 객실 ' + (rec.pendingRooms || 0) + '실 · 시간당 ' + (rec.pendingHourly || 0).toLocaleString() + '원' + (rec.pendingCap ? ' · 최대 8시간' : '') + '</div>';
    html += '<div class="m40-off-tip">🛏️ 객실을 더 붙이거나 업그레이드하면 쉬는 동안 버는 돈도 커져요!</div>';
    html += '<div class="m40-off-btns"><button type="button" class="m40-off-claim" id="m40OffClaim">💰 수익 받기</button><button type="button" class="m40-off-later" id="m40OffLater">나중에 받기</button></div>';
    html += '</div>';
    openModal('🌙 오프라인 방치 수익', html, function (body) {
      if (!body || !body.querySelector) return;
      const c = body.querySelector('#m40OffClaim');
      if (c && c.addEventListener) c.addEventListener('click', function () { m40ClaimOffline(); });
      const l = body.querySelector('#m40OffLater');
      if (l && l.addEventListener) l.addEventListener('click', function () { try { closeModal(); } catch (e) {} });
    });
    m40Stat.offlineShown++;
    try { AudioFX.play('ding'); } catch (eA) {}
    return true;
  }
  function m40ClaimOffline() {
    try {
      const id = m40OffSlotId(); if (!id) return 0;
      const rec = m40OffRead(id);
      if (!rec || !(rec.pending > 0)) { showToast('🌙 받을 오프라인 수익이 없어요'); return 0; }
      const amt = Math.floor(rec.pending);
      /* 이중 수령 가드: 원장에서 먼저 차감·잠금 후 지급 */
      rec.pending = 0; rec.pendingAt = 0; rec.lastSeenAt = Date.now();
      rec.claimedTotal = (rec.claimedTotal || 0) + amt;
      m40OffWrite(id, rec);
      G.cash += amt;
      try { G.stats.totalRevenue = (G.stats.totalRevenue || 0) + amt; G.stats.offlineEarned = (G.stats.offlineEarned || 0) + amt; } catch (e0) {}
      m40Stat.offlineClaimed += amt; m40Stat.claims++;
      try { closeModal(); } catch (e1) {}
      try { AudioFX.play('fanfare'); } catch (e2) {}
      try { addFloat((G.entry.x + 0.5) * TILE, (G.entry.y - 2) * TILE, '💰 +' + amt.toLocaleString(), '#d9931c'); } catch (eF) {}
      showToast('💰 오프라인 수익 ' + amt.toLocaleString() + '원을 받았어요!');
      try { saveState(true); } catch (e3) {}
      try { updateHud(); } catch (e4) {}
      return amt;
    } catch (e) { return 0; }
  }
  function m40OfflineAfterEnter(tries) {
    tries = (typeof tries === 'number') ? tries : 0;
    try {
      if (m40IsIntroOpen()) return false;
      const id = m40OffSlotId(); if (!id) return false;
      const rec = m40OffRead(id);
      if (!rec || !(rec.pending > 0)) return false;
      const mb = document.getElementById('modalBg');
      if (mb && mb.classList && mb.classList.contains('show')) {
        if (tries < 5) setTimeout(function () { m40OfflineAfterEnter(tries + 1); }, 600);
        return false;
      }
      return m40OfflinePopup(rec);
    } catch (e) { return false; }
  }
  function m40SimulateOffline(seconds) {
    try {
      const id = m40OffSlotId(); if (!id) return null;
      let rec = m40OffRead(id);
      const now = Date.now();
      if (!rec) rec = { v: 1, lastSeenAt: now, pending: 0, pendingAt: 0 };
      rec.lastSeenAt = now - Math.max(0, seconds || 0) * 1000;
      rec.pending = 0; rec.pendingAt = 0;
      m40OffWrite(id, rec);
      return rec;
    } catch (e) { return null; }
  }
  function m40OfflineForceCheck() {
    const rec = m40OfflineBootCheck();
    m40OfflineAfterEnter();
    return rec;
  }
  /* 테스트용: 2시간 방치 상태를 원장에 먼저 기록(리로드 후에도 유지) */
  function m40PrepareOffline(seconds) {
    m40SimulateOffline(seconds);
    return m40OfflineBootCheck();
  }

  /* ---------------- 4) 쉬운 모드 바 렌더 (HUD 갱신마다 시그니처 비교) ---------------- */
  function m40EasyState() {
    /* M6.2.2 — 열려 있으나 복도·슬롯이 없는 빈 상층이면 최소 랜딩(연결 복도·계단 코어)을 먼저 보장 */
    try { if (m40EasyOn && window.__HA_M61__ && typeof __HA_M61__.ensureLanding === 'function' && __HA_M61__.active() >= 1) __HA_M61__.ensureLanding(__HA_M61__.active()); } catch (eLand40) {}
    const key = [cityStage(), Math.round(G.cash), G.zones.length, G.instances.length, (G.goals.completed || 0), G.staff.length].join('|');
    if (key === m40QuoteKey && m40QuoteCache) return m40QuoteCache;
    const st = { room: m40FindRoomSpot(), up: m40UpgradeState(), cor: null, corIsNew: false, staffN: G.staff.length };
    const exts = m40CorridorExtList();
    if (exts.length) st.cor = exts[0];
    else if (!m39HasCorridor()) { const cl = m40FirstCorridorLineQuote(); if (cl) { st.cor = cl; st.corIsNew = true; } }
    m40QuoteKey = key; m40QuoteCache = st;
    return st;
  }
  function m40EasyHtml(st) {
    const cash = G.cash, stage = cityStage();
    let validRooms = 0;
    for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'room' && G.zones[i].status === 'valid') validRooms++;
    const roomAvail = !!(st.room && cash >= st.room.cost);
    const corAvail = !!(st.cor && cash >= st.cor.cost);
    const upAvail = !!(st.up && !st.up.none && !st.up.locked && cash >= st.up.priceDiff);
    let primary = 'room';
    if (validRooms < 3) primary = roomAvail ? 'room' : (corAvail ? 'cor' : (upAvail ? 'up' : 'room'));
    else primary = upAvail ? 'up' : (roomAvail ? 'room' : (corAvail ? 'cor' : 'room'));
    let h = '<div class="m40-easy-row">';
    /* ＋ 방 붙이기 */
    {
      const q = st.room;
      let cls = 'm40-ebtn' + (primary === 'room' ? ' primary' : ''), sub = '';
      if (!q) { cls += ' locked'; sub = m39HasCorridor() ? '자리 없음' : '복도 먼저!'; }
      else { sub = q.cost.toLocaleString() + '원'; if (cash < q.cost) cls += ' short'; }
      h += '<button type="button" class="' + cls + '" data-m40="room"><span class="m40-e-ico">＋</span><span class="m40-e-name">방 붙이기</span><span class="m40-e-sub">' + sub + '</span></button>';
    }
    /* ⬆ 객실 업그레이드 */
    {
      let cls = 'm40-ebtn' + (primary === 'up' ? ' primary' : ''), sub = '';
      if (!st.up || st.up.none) { cls += ' locked'; sub = st.up && st.up.beds ? '최고 등급 ✓' : '객실 없음'; }
      else if (st.up.locked) { cls += ' locked'; sub = '🔒 ' + st.up.info.next.unlockStage + '단계'; }
      else { sub = st.up.info.next.tier + '★ · 차액 ' + st.up.priceDiff.toLocaleString() + '원'; if (cash < st.up.priceDiff) cls += ' short'; }
      h += '<button type="button" class="' + cls + '" data-m40="up"><span class="m40-e-ico">⬆</span><span class="m40-e-name">객실 업그레이드</span><span class="m40-e-sub">' + sub + '</span></button>';
    }
    /* ＋ 복도 확장 */
    {
      let cls = 'm40-ebtn' + (primary === 'cor' ? ' primary' : ''), sub = '';
      if (!st.cor) { cls += ' locked'; sub = '자리 없음'; }
      else { sub = st.cor.cost.toLocaleString() + '원'; if (cash < st.cor.cost) cls += ' short'; }
      h += '<button type="button" class="' + cls + '" data-m40="cor"><span class="m40-e-ico">＋</span><span class="m40-e-name">복도 확장</span><span class="m40-e-sub">' + sub + '</span></button>';
    }
    /* 👷 직원 */
    h += '<button type="button" class="m40-ebtn" data-m40="staff"><span class="m40-e-ico">👷</span><span class="m40-e-name">직원</span><span class="m40-e-sub">' + st.staffN + '명 근무 중</span></button>';
    h += '</div>';
    let f = '<div class="m40-easy-foot">';
    if (stage >= 2) {
      f += '<button type="button" class="m40-chip" data-m40="fac">✨ 새 시설</button>';
      f += '<button type="button" class="m40-chip" data-m40="rev">⭐ 리뷰</button>';
    } else {
      f += '<span class="m40-easy-tip">💡 버튼 하나로 뚝딱! 직접 만지려면 →</span>';
    }
    if (stage >= 3) {
      f += '<button type="button" class="m40-chip badge" data-m40="fa" title="인재 시장 — 경력직 인재 영입">🤝 인재</button>';
      f += '<button type="button" class="m40-chip" data-m40="branch">✈️ 지점</button>';
    }
    f += '<button type="button" class="m40-chip edit" data-m40="edit">🛠️ 직접 꾸미기</button>';
    f += '</div>';
    return h + f;
  }
  function m40SyncEasyBar() {
    try {
      const bar = document.getElementById('m40Easy');
      if (!bar) return;
      if (!m40EasyOn) { if (!bar.hidden) bar.hidden = true; return; }
      const st = m40EasyState();
      const sig = [cityStage(), Math.round(G.cash), G.zones.length, G.instances.length,
        st.room ? (st.room.cost + ',' + st.room.x1 + ',' + st.room.y1) : '-',
        (st.up && !st.up.none) ? ((st.up.locked ? 'L' : 'U') + st.up.inst.itemId + ':' + st.up.priceDiff) : 'N',
        st.cor ? (st.cor.cost + ',' + st.cor.x1 + ',' + st.cor.y1) : '-',
        G.staff.length].join('|');
      if (sig === m40EasySig && !bar.hidden) return;
      m40EasySig = sig;
      bar.innerHTML = m40EasyHtml(st);
      bar.hidden = false;
    } catch (e) {}
  }
  function m40OnHud() { try { m40SyncEasyBar(); } catch (e) {} }

  /* ---------------- 5) 훅 연결 ---------------- */
  /* 5-1) setMode → 자유 건축 모드 전환 (부트의 최초 setMode('build') 제외) */
  try {
    const __m40PrevSetMode = setMode;
    setMode = function (m) {
      try { if (m40BootDone && m40EasyOn) m40SetEasy(false, true); } catch (e0) {}
      return __m40PrevSetMode(m);
    };
  } catch (eSM40) {}

  /* 5-2) updateHud 훅 */
  try {
    const __m40PrevHud = updateHud;
    updateHud = function () { __m40PrevHud(); try { m40OnHud(); } catch (e) {} };
  } catch (eHU40) {}

  /* 5-3) saveState 훅 — 실제 저장이 성공했을 때만 lastSeenAt = Date.now() (M6.7.12: 저장 폭주 시 마지막 저장 시각 키 쓰기 폭주 방지 · 최소 5초 간격) */
  let m40OffLastWriteAt = 0;
  try {
    const __m40PrevSave = saveState;
    saveState = function (force) {
      const r = __m40PrevSave(force);
      try {
        if (r === true) {
          const id = m40OffSlotId();
          const now = Date.now();
          if (id && (force || now - m40OffLastWriteAt >= 5000)) {
            m40OffLastWriteAt = now;
            const rec = m40OffRead(id);
            if (rec) { rec.lastSeenAt = now; m40OffWrite(id, rec); }
            else m40OffWrite(id, { v: 1, lastSeenAt: now, pending: 0, pendingAt: 0 });
          }
        }
      } catch (e) {}
      return r;
    };
  } catch (eS40) {}

  /* 5-4) bootAfter 훅 */
  function m40BootInit() {
    let mv = null;
    try { mv = storageGet(M40_MODE_KEY); } catch (e0) {}
    m40EasyOn = (mv !== 'free');
    try { m40EnsureBackBtn(); } catch (e1) {}
    try { m40ApplyEasyUi(); } catch (e2) {}
    m40BootDone = true;
    try { m40OfflineBootCheck(); } catch (e3) {}
    m40EasySig = ''; m40QuoteKey = '';
    try { updateHud(); } catch (e4) {}
    try {
      setTimeout(function () {
        try { if (!m40IsIntroOpen()) m40OfflineAfterEnter(); } catch (e5) {}
      }, 700);
    } catch (e6) {}
  }
  try {
    const H40 = window.__HA_M34_H__;
    if (H40 && typeof H40.bootAfter === 'function') {
      const __m40PrevBoot = H40.bootAfter;
      H40.bootAfter = function () {
        try { __m40PrevBoot(); } catch (e) {}
        try { m40BootInit(); } catch (e2) {}
      };
    }
  } catch (eB40) {}

  /* 5-5) 인트로 '슬롯 시작/이어하기 · 새 호텔' · 슬롯 전환 감지 (문서 클릭 위임) */
  document.addEventListener('click', function (e) {
    const tg = e && e.target;
    if (!tg || !tg.closest) return;
    /* M6.6.1 — 카드 우측 직접 버튼(시작하기/이어하기): 즉시 열어 오프라인 수익 팝업을 퀘스트 팝업보다 먼저 표시 */
    if (tg.closest('[data-go]')) {
      try { m40OfflineBootCheck(); m40EasySig = ''; m40QuoteKey = ''; m40OfflineAfterEnter(); } catch (eGo) {}
      return;
    }
    /* 인트로: 새 호텔 시작하기 → 새 슬롯은 오프라인 원장만 초기화(팝업 없음) */
    if (tg.closest('#m34StartBtn')) {
      try { m40OfflineBootCheck(); m40EasySig = ''; m40QuoteKey = ''; m40OfflineAfterEnter(); } catch (eSt) {}
      return;
    }
    /* 인트로: 슬롯 전환/새 호텔 → 그 슬롯의 오프라인 원장 확인 */
    if (tg.closest('[data-slot]')) { setTimeout(function () { try { m40OfflineBootCheck(); m40EasySig = ''; m40QuoteKey = ''; } catch (e1) {} }, 60); }

    /* 쉬운 모드 버튼 */
    const btn = tg.closest('[data-m40]');
    if (btn) {
      const act = btn.dataset.m40;
      if (act === 'room') m40EasyAddRoom();
      else if (act === 'up') m40EasyUpgrade();
      else if (act === 'cor') m40EasyExpandCorridor();
      else if (act === 'staff') m40OpenStaffQuick();
      else if (act === 'edit') m40SetEasy(false);
      else if (act === 'easyback') m40SetEasy(true);
      else if (act === 'fac') m40OpenFacilities();
      else if (act === 'rev') { try { closeModal(); openReviewsModal(); } catch (e1) {} }
      else if (act === 'fa') { try { if (window.__HA_M38__ && window.__HA_M38__.openFA) window.__HA_M38__.openFA(); } catch (e2) {} }
      else if (act === 'branch') { try { if (window.__HA_M38__ && window.__HA_M38__.openBranch) window.__HA_M38__.openBranch(); } catch (e3) {} }
      return;
    }
    /* 직원 빠른 고용 모달 */
    const hb = tg.closest('[data-m40hire]');
    if (hb) {
      const role = hb.dataset.m40hire;
      const s = hireStaff(role);
      if (s) { m40Stat.hires++; try { AudioFX.play('ding'); } catch (e4) {} }
      try { updateHud(); } catch (e5) {}
      try { m40OpenStaffQuick(); } catch (e6) {}
      return;
    }
    const sb = tg.closest('[data-m40staff]');
    if (sb) {
      const k = sb.dataset.m40staff;
      if (k === 'recruit') { try { if (window.__HA_M37__ && window.__HA_M37__.openRecruit) window.__HA_M37__.openRecruit(); } catch (e7) {} }
      else if (k === 'fa') { try { if (window.__HA_M38__ && window.__HA_M38__.openFA) window.__HA_M38__.openFA(); } catch (e8) {} }
      return;
    }
    /* 새 시설 짓기 → 자유 건축 구역 탭으로 */
    const zb = tg.closest('[data-m40zone]');
    if (zb) { m40StartZone(zb.dataset.m40zone); return; }
  });

  /* 5-6) __HA_M34__.enterGame 래핑 (테스트/코드에서 직접 호출할 때도 오프라인 팝업) */
  try {
    const M40M34 = window.__HA_M34__;
    if (M40M34 && typeof M40M34.enterGame === 'function') {
      const __m40PrevEnter = M40M34.enterGame;
      M40M34.enterGame = function () {
        const r = __m40PrevEnter.apply(this, arguments);
        try { m40OfflineAfterEnter(); } catch (e) {}
        return r;
      };
    }
  } catch (eEG40) {}

  /* ---------------- 6) 테스트 · 진단 API ---------------- */
  try {
    window.__HA_M40__ = {
      isEasy: function () { return m40EasyOn; },
      setEasy: function (on) { m40SetEasy(!!on, true); return m40EasyOn; },
      stage: function () { return cityStage(); },
      quoteRoom: function () { return m40FindRoomSpot(); },
      addRoom: function () { return m40EasyAddRoom(); },
      upgradeState: function () { return m40UpgradeState(); },
      upgrade: function () { return m40EasyUpgrade(); },
      corridorQuote: function () { const l = m40CorridorExtList(); if (l.length) return l[0]; if (!m39HasCorridor()) { const cl = m40FirstCorridorLineQuote(); if (cl) { cl.corIsNew = true; return cl; } } return null; },
      corridorLineSpots: function () { const lb = []; for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'lobby') lb.push(G.zones[i]); return m40CorridorLineSpots(lb); },
      expandCorridor: function () { return m40EasyExpandCorridor(); },
      openStaff: m40OpenStaffQuick,
      openFacilities: m40OpenFacilities,
      startZone: m40StartZone,
      offlineHourly: m40OfflineHourly,
      offlineCalc: m40OfflineCalc,
      offlineState: function () { const id = m40OffSlotId(); return id ? m40OffRead(id) : null; },
      bootCheck: m40OfflineBootCheck,
      simulateOffline: m40SimulateOffline,
      prepareOffline: m40PrepareOffline,
      checkOffline: m40OfflineForceCheck,
      claimOffline: m40ClaimOffline,
      showOffline: function () { return m40OfflineAfterEnter(); },
      stats: function () { return Object.assign({}, m40Stat); }
    };
  } catch (eAPI40) {}
