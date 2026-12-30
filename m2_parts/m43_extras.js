
  /* ==================================================================
   * M4.3 — 설치 UX 전면 개편 (동명님 2026-12-26 19:21 "이거 설치하기불편해" → "3가지다")
   *   ① 벽·구역 드래그 ↔ 지도 이동 완전 분리
   *       · 도구 활성(wall/door/demolish/floor:*\/zone:*\/item:*)에서 1손가락 = 100% 그리기/설치
   *         → 카메라 0px 잠금 + 실시간 반투명 고스트 + 칸 수·예상 비용
   *       · 2손가락 핀치/드래그 = 지도 확대·축소·이동 (손 뗄 필요 없이)
   *       · pan(선택) 모드: 1손가락 지도 이동 · 탭 선택 (기존 그대로)
   *       · 드래그 중 화면 밖으로 빼거나 '↩ 취소' → 안전 취소 (설치 0)
   *       · 상단 1줄 힌트: '그리기 중 · 두 손가락으로 이동'
   *   ② 가구 배치: 1탭 자동 회전 · 벽 스냅 · 연속 배치
   *       · 방향 있는 가구는 가장 가까운 벽/복도/입구에 등 붙이기 + 정면 회전(rot0=N,1=E,2=S,3=W)
   *       · 1~2칸 빗나가도 방 안 유효 빈 칸으로 자동 스냅
   *       · 배치 후 선택 유지(연속 배치) + ↻ 회전 · ✓ 완료
   *   ③ 방/시설 1탭 원샷 완성 프리셋 (구역+벽+바닥+문+필수 가구)
   *       · 구역 탭 '⚡ 원샷 시설' 카드 → 프리셋 11종 카드 → 최적 자리 자동 추천 + 파란 미리보기
   *       · '✅ 여기에 짓기 (N원)' 1탭 · 다른 빈 칸 탭 → 그 자리로 미리보기 이동
   *       · M4.1 자동 문 · 100% 환급 불변식 유지
   * ================================================================== */
  try { if (typeof window !== 'undefined') window.__M43_ACTIVE__ = true; } catch (eA43) {}

  var M43_PRESETS = [
    { key: 'room1', zone: 'room', name: '객실 1★', short: '객실 1★', emoji: '🛏️', w: 3, h: 3, floor: 'wood', items: ['bed_001'], sub: '간이 매트' },
    { key: 'room2', zone: 'room', name: '객실 2★', short: '객실 2★', emoji: '🛏️', w: 3, h: 3, floor: 'wood', items: ['bed_007'], sub: '원목 침대' },
    { key: 'room3', zone: 'room', name: '객실 3★', short: '객실 3★', emoji: '🛏️', w: 3, h: 3, floor: 'wood', items: ['bed_014'], sub: '헤드보드' },
    { key: 'restaurant', zone: 'restaurant', name: '레스토랑', short: '레스토랑', emoji: '🍽️', w: 4, h: 3, floor: 'wood', items: ['RES01', 'RES03'], sub: '테이블+주방' },
    { key: 'bar', zone: 'bar', name: '바', short: '바', emoji: '🍸', w: 4, h: 3, floor: 'wood', items: ['BAR01'], sub: '바카운터' },
    { key: 'spa', zone: 'spa', name: '스파', short: '스파', emoji: '♨️', w: 4, h: 3, floor: 'spa', items: ['SPA02'], sub: '족욕탕' },
    { key: 'gym', zone: 'gym', name: '헬스장', short: '헬스장', emoji: '🏋️', w: 4, h: 3, floor: 'wood', items: ['GYM02'], sub: '사이클' },
    { key: 'pool', zone: 'pool', name: '수영장', short: '수영장', emoji: '🏊', w: 4, h: 4, floor: 'spa', items: ['POL01'], sub: '파도풀' },
    { key: 'dance', zone: 'dance', name: '댄스 스테이지', short: '댄스', emoji: '🕺', w: 4, h: 4, floor: 'carpet', items: ['DAN02'], sub: '비트 플로어' },
    { key: 'backoffice', zone: 'backoffice', name: '백오피스', short: '백오피스', emoji: '🗂️', w: 3, h: 2, floor: 'wood', items: [], sub: '직원 휴게' },
    { key: 'corridor', zone: 'corridor', name: '복도', short: '복도', emoji: '🚪', w: 5, h: 2, floor: 'carpet', items: [], sub: '이동 +20%' }
  ];
  var M43_PRESET_BY_KEY = {};
  (function () { for (var i = 0; i < M43_PRESETS.length; i++) M43_PRESET_BY_KEY[M43_PRESETS[i].key] = M43_PRESETS[i]; })();

  var m43Stat = { strokes: 0, cellsPainted: 0, cellTaps: 0, itemPlaced: 0, presetsBuilt: 0, pinches: 0, cancels: 0 };
  var m43Last = { stroke: null, item: null, preset: null, pinch: null, tap: null };
  var m43Ptrs = new Map();
  var m43Pinch = null;
  var m43Stroke = null;
  var m43PresetDrag = null;
  var m43ItemDrag = null;
  var m43ItemOverride = null;
  var m43ItemSession = null;
  var m43LastTile = null;
  var m43Preset = null;
  var m43PresetListOpen = false;
  var m43BarSig = '';
  var m43HoverTile = null;

  /* ---------------- 기본 유틸 ---------------- */
  function m43InBounds(x, y) { return !!G && x >= 0 && y >= 0 && x < G.cols && y < G.rows; }
  function m43Esc(v) { return (typeof esc === 'function') ? esc(v) : String(v === null || v === undefined ? '' : v); }
  function m43View() { return (typeof view3d !== 'undefined' && view3d) ? view3d : null; }
  function m43LocalXY(e) {
    const r = viewport.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  }
  function m43Outside(p, margin) {
    const r = viewport.getBoundingClientRect();
    const m = margin || 14;
    return p.x < -m || p.y < -m || p.x > r.width + m || p.y > r.height + m;
  }
  function m43IgnoreTarget(e) {
    const tg = e && e.target;
    if (!tg || tg === viewport) return false;
    try { if (tg.id === 'm3Canvas' || tg.id === 'mapCanvas' || tg.tagName === 'CANVAS') return false; } catch (er) {}
    try { if (tg.closest) return !!tg.closest('button, .inspect-panel, .alert-strip, .guide-pill, .hire-hint, .toast, .ha3d-diag, #haDiagBadge, .m34-ctxbar, #m43Cancel'); } catch (er2) {}
    return false;
  }
  function m43IsPaintTool(t) { return t === 'wall' || t === 'door' || t === 'demolish' || t.indexOf('floor:') === 0; }
  function m43ToolMine() {
    try {
      if (m43Preset) return true;
      const t = tool;
      if (m43IsPaintTool(t)) return true;
      if (t.indexOf('zone:') === 0 || t.indexOf('item:') === 0) return true;
      return false;
    } catch (e) { return false; }
  }
  function m43SetGhost(g) { try { if (typeof window !== 'undefined') window.__M43_GHOST__ = g || null; } catch (e) {} }
  function m43VisibleEl(o) {
    try {
      if (!o || o.hidden) return false;
      const cs = getComputedStyle(o);
      if (cs.display === 'none' || cs.visibility === 'hidden') return false;
      const r = o.getBoundingClientRect();
      return r.width > 1 && r.height > 1;
    } catch (e) { return false; }
  }
  function m43PlaceCancel() {
    try {
      const el = document.getElementById('m43Cancel');
      if (!el || el.hidden) return;
      const vp = viewport.getBoundingClientRect();
      el.style.left = ''; el.style.top = ''; el.style.bottom = '';
      const r = el.getBoundingClientRect();
      const w = r.width, h = r.height;
      if (!w || vp.width < 40) return;
      const obs = [];
      ['guidePill', 'm34CtxBar', 'hireHint', 'alertStrip', 'inspectPanel'].forEach(function (id) {
        const o = document.getElementById(id);
        if (o && m43VisibleEl(o)) obs.push(o.getBoundingClientRect());
      });
      const to = document.getElementById('toast');
      if (to && to.classList && to.classList.contains('show')) obs.push(to.getBoundingClientRect());
      const st = document.querySelector('.side-tools');
      if (st && m43VisibleEl(st)) obs.push(st.getBoundingClientRect());
      const cands = [
        { left: 8, top: vp.height - 8 - h },
        { left: 8, top: 8 },
        { left: 8, top: vp.height - 8 - h - 36 },
        { left: Math.max(8, vp.width - w - 50), top: vp.height - 8 - h },
        { left: Math.max(8, vp.width - w - 50), top: 8 }
      ];
      for (let i = 0; i < cands.length; i++) {
        const c = cands[i];
        if (c.top < 0) continue;
        const a = { x0: vp.left + c.left, y0: vp.top + c.top, x1: vp.left + c.left + w, y1: vp.top + c.top + h };
        let hit = false;
        for (let j = 0; j < obs.length; j++) {
          const b = obs[j];
          if (a.x1 > b.left + 1 && a.x0 < b.right - 1 && a.y1 > b.top + 1 && a.y0 < b.bottom - 1) { hit = true; break; }
        }
        if (!hit) { el.style.left = c.left + 'px'; el.style.top = c.top + 'px'; el.style.bottom = 'auto'; return; }
      }
    } catch (e) {}
  }
  function m43ShowCancel(on) {
    try {
      const el = document.getElementById('m43Cancel');
      if (!el) return;
      if (el.hidden === !on) return;
      el.hidden = !on;
      if (on) m43PlaceCancel();
    } catch (e) {}
  }

  /* ---------------- ① 그리기 스트로크(벽·문·바닥·철거·구역) ---------------- */
  function m43StrokeCellKey(x, y) { return x + ',' + y; }
  function m43StrokeAdd(st, x, y) {
    if (!m43InBounds(x, y)) return;
    const k = m43StrokeCellKey(x, y);
    if (st.seen[k]) return;
    st.seen[k] = 1;
    st.cells.push([x, y]);
  }
  function m43StrokeTo(st, x, y) {
    if (!m43InBounds(x, y)) return;
    if (!st.last) { m43StrokeAdd(st, x, y); st.last = { x: x, y: y }; return; }
    const x0 = st.last.x, y0 = st.last.y;
    if (x0 === x && y0 === y) return;
    const dx = Math.abs(x - x0), dy = Math.abs(y - y0);
    const sx = x0 < x ? 1 : -1, sy = y0 < y ? 1 : -1;
    let err = dx - dy, cx = x0, cy = y0, guard = 0;
    while (guard++ < 200) {
      if (cx === x && cy === y) break;
      const e2 = 2 * err;
      if (e2 > -dy) { err -= dy; cx += sx; }
      if (e2 < dx) { err += dx; cy += sy; }
      m43StrokeAdd(st, cx, cy);
    }
    m43StrokeAdd(st, x, y);
    st.last = { x: x, y: y };
  }
  function m43InstRefund(inst) {
    const tx = String(inst.paidTxId || '');
    const basis = (inst.paidCost !== undefined && inst.paidCost !== null) ? inst.paidCost : ((tx.indexOf('tx_starter_') === 0 || tx.indexOf('tx_gift_') === 0) ? 0 : inst.paidPrice);
    return Math.floor(basis * DEMOLISH_REFUND);
  }
  function m43ZoneRectGhost(start, cur, toolId) {
    const x1 = Math.min(start.x, cur.x), y1 = Math.min(start.y, cur.y);
    const x2 = Math.max(start.x, cur.x), y2 = Math.max(start.y, cur.y);
    const zt = ZONE_TYPES[toolId.slice(5)];
    const w = x2 - x1 + 1, h = y2 - y1 + 1, area = w * h;
    let ok = !!zt, why = '';
    if (!zt) { why = '알 수 없는 구역'; }
    else if (area < zt.minCells) { ok = false; why = '최소 ' + zt.minCells + '칸'; }
    if (ok) {
      for (let y = y1; y <= y2 && ok; y++) for (let x = x1; x <= x2; x++) {
        if (!m43InBounds(x, y)) { ok = false; why = '부지 밖'; break; }
        const t = G.tiles[y][x];
        if (t.floor === 'road') { ok = false; why = '도로 위'; break; }
        if (ZONE_AT.has(key2(x, y))) { ok = false; why = '이미 구역'; break; }
      }
    }
    const cells = [];
    for (let y = y1; y <= y2; y++) for (let x = x1; x <= x2; x++) cells.push([x, y]);
    let cost = 0;
    if (ok && G.autoWall) {
      for (let y = y1 - 1; y <= y2 + 1; y++) for (let x = x1 - 1; x <= x2 + 1; x++) {
        if (x >= x1 && x <= x2 && y >= y1 && y <= y2) continue;
        if (!m43InBounds(x, y)) continue;
        const t = G.tiles[y][x];
        if (t.floor === 'road' || t.wall || t.door || INST_AT.has(key2(x, y))) continue;
        let nearDoor = false;
        for (let i = 0; i < DIRS.length; i++) { const nx = x + DIRS[i][0], ny = y + DIRS[i][1]; if (m43InBounds(nx, ny) && G.tiles[ny][nx].door) nearDoor = true; }
        if (!nearDoor) cost += WALL_COST;
      }
    }
    const label = (ok && zt ? (zt.emoji + ' ' + zt.name + ' ') : '❌ ') + w + '×' + h + ' · ' + area + '칸' +
      (ok && cost ? ' · 자동벽 ' + cost.toLocaleString() + '원' : '') + (!ok && why ? ' · ' + why : '');
    return { show: true, ok: ok, kind: 'zone', cells: cells, label: label };
  }
  function m43StrokeGhost() {
    const st = m43Stroke;
    if (!st || st.cancel) { m43SetGhost(null); return; }
    if (st.kind === 'zone') {
      if (!st.start || !st.cur) { m43SetGhost(null); return; }
      m43SetGhost(m43ZoneRectGhost(st.start, st.cur, st.tool));
      return;
    }
    const t = st.tool;
    const cells = st.cells.slice();
    if (!cells.length) { m43SetGhost(null); return; }
    let okCount = 0, cost = 0, refund = 0;
    for (let i = 0; i < cells.length; i++) {
      const c = cells[i]; const tt = G.tiles[c[1]][c[0]];
      if (t === 'demolish') {
        const inst = itemAt(c[0], c[1]);
        if (inst) { refund += m43InstRefund(inst); okCount++; }
        else if (tt.door) { refund += tt.pd ? Math.floor(DOOR_COST * DEMOLISH_REFUND) : 0; okCount++; }
        else if (tt.wall) { refund += tt.pw ? Math.floor(WALL_COST * DEMOLISH_REFUND) : 0; okCount++; }
        else if (tt.floor !== 'grass' && tt.floor !== 'road') { refund += tt.pf ? Math.floor(FLOORS[tt.floor].cost * DEMOLISH_REFUND) : 0; okCount++; }
      } else if (t === 'wall') {
        if (!tt.wall && !tt.door && tt.floor !== 'road' && !INST_AT.has(key2(c[0], c[1]))) { okCount++; cost += WALL_COST; }
      } else if (t === 'door') {
        if (!tt.door && tt.floor !== 'road' && !INST_AT.has(key2(c[0], c[1]))) { okCount++; cost += DOOR_COST; }
      } else if (t.indexOf('floor:') === 0) {
        const f = t.slice(6);
        if (FLOORS[f] && tt.floor !== f && tt.floor !== 'road') { okCount++; cost += FLOORS[f].cost; }
      }
    }
    const ok = okCount > 0;
    let label;
    if (t === 'demolish') label = '🔨 철거 ' + okCount + '칸 · 환급 ' + refund.toLocaleString() + '원';
    else if (t === 'wall') label = '🧱 벽 ' + okCount + '칸 · ' + cost.toLocaleString() + '원';
    else if (t === 'door') label = '🚪 문 ' + okCount + '칸 · ' + cost.toLocaleString() + '원';
    else { const ff = FLOORS[t.slice(6)]; label = (ff ? ff.emoji + ' ' + ff.name : '🎨 바닥') + ' ' + okCount + '칸 · ' + cost.toLocaleString() + '원'; }
    m43SetGhost({ show: true, ok: ok, kind: (t === 'demolish' ? 'demolish' : (t === 'wall' ? 'wall' : (t === 'door' ? 'door' : 'floor'))), cells: cells, label: label });
  }
  function m43CommitStroke(st) {
    if (!st || st.cancel) return;
    if (st.kind === 'zone') {
      if (!st.start || !st.cur) return;
      const zt = st.tool.slice(5);
      const z = paintZone(zt, st.start.x, st.start.y, st.cur.x, st.cur.y);
      if (z) { try { showToast('🟩 ' + z.name + ' 구역 지정'); } catch (e) {} }
      m43Stat.strokes++;
      m43Last.stroke = { tool: st.tool, kind: 'zone', x1: Math.min(st.start.x, st.cur.x), y1: Math.min(st.start.y, st.cur.y), x2: Math.max(st.start.x, st.cur.x), y2: Math.max(st.start.y, st.cur.y) };
      try { renderStrip(); } catch (e2) {}
      try { updateHud(); } catch (e3) {}
      return;
    }
    const cells = st.cells.slice();
    if (!cells.length) return;
    const before = (function () { try { return document.getElementById('toast').textContent; } catch (e) { return ''; } })();
    let n = 0, spent = 0, gained = 0;
    for (let i = 0; i < cells.length; i++) {
      const c = cells[i];
      const c0 = G.cash;
      let ok = false;
      try { ok = (st.tool === 'demolish') ? demolishTile(c[0], c[1]) : paintTile(c[0], c[1], st.tool); } catch (e4) { ok = false; }
      if (ok) {
        n++;
        if (st.tool === 'demolish') { if (G.cash > c0) gained += G.cash - c0; }
        else if (c0 > G.cash) spent += c0 - G.cash;
      }
    }
    if (n > 0) {
      m43Stat.strokes++; m43Stat.cellsPainted += n;
      if (cells.length < 2) m43Stat.cellTaps++;
      m43Last.stroke = { tool: st.tool, kind: 'paint', cells: n, spent: spent, gained: gained, start: st.start, last: st.last };
      try { AudioFX.play('place'); } catch (e5) {}
      try { updateHud(); } catch (e6) {}
      let after = ''; try { after = document.getElementById('toast').textContent; } catch (e7) {}
      if (cells.length >= 2 && after === before) {
        let msg;
        if (st.tool === 'demolish') msg = '🔨 ' + n + '칸 철거 · ' + gained.toLocaleString() + '원 환급';
        else if (st.tool === 'wall') msg = '🧱 벽 ' + n + '칸 세움 · ' + spent.toLocaleString() + '원';
        else if (st.tool === 'door') msg = '🚪 문 ' + n + '칸 달았어요 · ' + spent.toLocaleString() + '원';
        else { const ff = FLOORS[st.tool.slice(6)]; msg = (ff ? ff.emoji + ' ' + ff.name : '🎨 바닥') + ' ' + n + '칸 칠함 · ' + spent.toLocaleString() + '원'; }
        try { showToast(msg); } catch (e8) {}
      }
    }
  }

  /* ---------------- ② 가구 자동 회전 · 벽 스냅 ---------------- */
  function m43BackDir(rot) {
    const r = ((rot % 4) + 4) % 4;
    return r === 0 ? [0, -1] : (r === 1 ? [1, 0] : (r === 2 ? [0, 1] : [-1, 0]));
  }
  function m43EvalItem(def, rot, ox, oy, tapX, tapY, opt) {
    opt = opt || {};
    const cells = footprintWorld(def, rot, ox, oy);
    let zid = null, z = null;
    for (let i = 0; i < cells.length; i++) {
      const cx = cells[i][0], cy = cells[i][1];
      if (!m43InBounds(cx, cy)) return null;
      if (opt.rect) { if (cx < opt.rect.x1 || cx > opt.rect.x2 || cy < opt.rect.y1 || cy > opt.rect.y2) return null; }
      const tt = G.tiles[cy][cx];
      if (tt.wall || tt.door || tt.floor === 'road') return null;
      const kk = key2(cx, cy);
      if (INST_AT.has(kk)) return null;
      if (opt.blocked && opt.blocked[kk]) return null;
      const zz = zoneAt(cx, cy);
      if (def.allowedZones[0] !== '*' && !opt.noZone) {
        if (!zz || def.allowedZones.indexOf(zz.type) === -1) return null;
        if (zid === null) { zid = zz.id; z = zz; } else if (zz.id !== zid) return null;
      } else if (zz && zid === null) { zid = zz.id; z = zz; }
    }
    let dist = 0;
    if (tapX !== undefined && tapX !== null) {
      dist = 99;
      for (let i = 0; i < cells.length; i++) {
        const d0 = Math.abs(cells[i][0] - tapX) + Math.abs(cells[i][1] - tapY);
        if (d0 < dist) dist = d0;
      }
    }
    const bk = m43BackDir(rot);
    const front = [-bk[0], -bk[1]];
    let wallTouch = 0, corTouch = 0, bndTouch = 0, doorBlock = 0;
    for (let i = 0; i < cells.length; i++) {
      const cx = cells[i][0], cy = cells[i][1];
      const bx = cx + bk[0], by = cy + bk[1];
      if (opt.rect) {
        if (bx < opt.rect.x1 || bx > opt.rect.x2 || by < opt.rect.y1 || by > opt.rect.y2) wallTouch++;
      } else if (!m43InBounds(bx, by)) {
        wallTouch++;
      } else {
        const bt = G.tiles[by][bx];
        if (bt.wall || bt.door) wallTouch++;
        else {
          const bz = zoneAt(bx, by);
          if (bz && bz.type === 'corridor' && (!z || z.type !== 'corridor')) corTouch++;
          else if (bz && z && bz.id !== z.id) bndTouch++;
          else if (!bz && z) bndTouch++;
        }
      }
      for (let di = 0; di < DIRS.length; di++) {
        const nx = cx + DIRS[di][0], ny = cy + DIRS[di][1];
        if (m43InBounds(nx, ny) && G.tiles[ny][nx].door) { doorBlock++; break; }
      }
    }
    let attach = 3;
    if (wallTouch > 0) attach = 0; else if (corTouch > 0) attach = 1; else if (bndTouch > 0) attach = 2;
    let facing = 0;
    if (G.entry && !opt.rect) {
      let fdx = 0, bdx = 0;
      for (let i = 0; i < cells.length; i++) {
        const c = cells[i];
        fdx += Math.abs(c[0] + front[0] - G.entry.x) + Math.abs(c[1] + front[1] - G.entry.y);
        bdx += Math.abs(c[0] + bk[0] - G.entry.x) + Math.abs(c[1] + bk[1] - G.entry.y);
      }
      facing = (fdx < bdx) ? 0 : 1;
    }
    return { def: def, id: def.id, rot: rot, x: ox, y: oy, cells: cells, dist: dist, attach: attach, doorBlock: doorBlock, facing: facing,
      score: (opt.rect ? 0 : dist * 1000) + attach * 120 + doorBlock * 60 + facing * 10 + rot };
  }
  function m43PlaceReason(def, tx, ty) {
    const t = (m43InBounds(tx, ty)) ? G.tiles[ty][tx] : null;
    if (!t) return '부지 밖이에요';
    if (t.wall || t.door) return '벽·문 위에는 놓을 수 없어요';
    if (t.floor === 'road') return '도로 위에는 놓을 수 없어요';
    if (INST_AT.has(key2(tx, ty))) return '다른 가구가 있는 칸이에요';
    if (def.allowedZones[0] !== '*') {
      const z = zoneAt(tx, ty);
      const nm = (ZONE_TYPES[def.allowedZones[0]] ? ZONE_TYPES[def.allowedZones[0]].name : def.allowedZones[0]);
      if (!z) return nm + ' 구역 안에 놓아주세요';
      if (def.allowedZones.indexOf(z.type) === -1) return nm + ' 구역 안에 놓아주세요';
    }
    return '여기엔 놓을 빈 칸이 없어요';
  }
  function m43PlanItem(itemId, tapX, tapY, overrideRot) {
    const def = ITEM_BY_ID[itemId];
    if (!def) return null;
    if (def.unlockStage > cityStage()) return { ok: false, def: def, reason: '🔒 ' + def.unlockStage + '단계에 해금돼요' };
    const rots = [];
    if (overrideRot !== null && overrideRot !== undefined) rots.push(((overrideRot % 4) + 4) % 4);
    else if (def.rotatable) { rots.push(0); rots.push(1); rots.push(2); rots.push(3); }
    else rots.push(0);
    const R = 2;
    let best = null;
    for (let dx = -R; dx <= R; dx++) for (let dy = -R; dy <= R; dy++) {
      if (Math.abs(dx) + Math.abs(dy) > R) continue;
      const tx = tapX + dx, ty = tapY + dy;
      for (let ri = 0; ri < rots.length; ri++) {
        const ev = m43EvalItem(def, rots[ri], tx, ty, tapX, tapY, null);
        if (!ev) continue;
        if (!best || ev.score < best.score) best = ev;
      }
    }
    if (best) {
      best.ok = true;
      best.autoRot = (overrideRot === null || overrideRot === undefined);
      best.snapped = (best.dist || 0) > 0;
      best.label = (def.emoji || '🛋️') + ' ' + def.name + ' · ' + def.price.toLocaleString() + '원';
      return best;
    }
    return { ok: false, def: def, reason: m43PlaceReason(def, tapX, tapY) };
  }
  function m43UpdateItemGhost(tx, ty) {
    try {
      if (tool.indexOf('item:') !== 0 || m43Preset) { m43SetGhost(null); return; }
      const itemId = tool.slice(5);
      if (tx === null || tx === undefined) { m43SetGhost(null); try { window.__M43_ITEM_PLAN__ = null; } catch (e0) {} return; }
      m43HoverTile = { x: tx, y: ty };
      const plan = m43PlanItem(itemId, tx, ty, m43ItemOverride);
      try { window.__M43_ITEM_PLAN__ = plan; } catch (e1) {}
      if (plan && plan.ok) {
        if (plan.autoRot) { try { window.__M43_ITEM_LAST_ROT__ = plan.rot; } catch (e2) {} }
        m43SetGhost({ show: true, ok: true, kind: 'item', cells: plan.cells, label: plan.label + ' ↻' + plan.rot + (plan.snapped ? ' · 스냅' : ''), item: { id: itemId, x: plan.x, y: plan.y, rot: plan.rot } });
      } else {
        m43SetGhost({ show: true, ok: false, kind: 'item', cells: [[tx, ty]], label: '❌ ' + ((plan && plan.reason) || '놓을 수 없어요') });
      }
    } catch (e) { m43SetGhost(null); }
  }
  function m43CommitItem(tx, ty) {
    const itemId = (tool.indexOf('item:') === 0) ? tool.slice(5) : null;
    if (!itemId || !ITEM_BY_ID[itemId]) return null;
    const plan = m43PlanItem(itemId, tx, ty, m43ItemOverride);
    if (!plan || !plan.ok) {
      m43SetGhost(null);
      try { showToast('❌ ' + ((plan && plan.reason) || '여기엔 놓을 수 없어요')); } catch (e) {}
      return null;
    }
    const inst = tryPlaceItem(itemId, plan.x, plan.y, plan.rot);
    if (!inst) return null;
    m43Stat.itemPlaced++;
    const prev = (m43ItemSession && m43ItemSession.itemId === itemId) ? m43ItemSession.count : 0;
    m43ItemSession = { itemId: itemId, count: prev + 1 };
    m43Last.item = { itemId: itemId, x: plan.x, y: plan.y, rot: plan.rot, autoRot: !!plan.autoRot, snapDist: plan.dist, attach: plan.attach, count: m43ItemSession.count, uid: inst.uid };
    try { addFloat((plan.x + 0.5) * TILE, plan.y * TILE, '📐 주문!', '#3d7fd0'); } catch (e2) {}
    try { AudioFX.play('place'); } catch (e3) {}
    try { updateHud(); } catch (e4) {}
    m43UpdateBar();
    m43UpdateItemGhost(tx, ty);
    return m43Last.item;
  }
  function m43RotateItem() {
    let cur = m43ItemOverride;
    if (cur === null || cur === undefined) {
      let auto = null;
      try { auto = window.__M43_ITEM_LAST_ROT__; } catch (e0) {}
      cur = (auto !== null && auto !== undefined) ? auto : 0;
    }
    m43ItemOverride = (cur + 1) % 4;
    try { itemRot = m43ItemOverride; } catch (e1) {}
    if (m43HoverTile) m43UpdateItemGhost(m43HoverTile.x, m43HoverTile.y);
    try { renderStrip(); } catch (e2) {}
    m43UpdateBar();
  }
  function m43FinishItem() {
    const cnt = m43ItemSession ? m43ItemSession.count : 0;
    m43ItemSession = null; m43ItemOverride = null; m43HoverTile = null;
    m43SetGhost(null);
    try { tool = 'pan'; itemRot = 0; } catch (e0) {}
    try { renderStrip(); } catch (e1) {}
    try { updateHud(); } catch (e2) {}
    try { if (cnt > 0) showToast('✅ 배치 완료 · ' + cnt + '개 놓았어요'); else showToast('배치를 끝냈어요'); } catch (e3) {}
  }

  /* ---------------- ③ 원샷 시설 프리셋 ---------------- */
  function m43RectCells(r) {
    const out = [];
    for (let y = r.y1; y <= r.y2; y++) for (let x = r.x1; x <= r.x2; x++) out.push([x, y]);
    return out;
  }
  function m43InteriorConnected(rect, occ) {
    const cells = [];
    for (let y = rect.y1; y <= rect.y2; y++) for (let x = rect.x1; x <= rect.x2; x++) if (!occ[key2(x, y)]) cells.push([x, y]);
    if (!cells.length) return false;
    const seen = {};
    seen[key2(cells[0][0], cells[0][1])] = 1;
    const q = [cells[0]]; let n = 1;
    for (let qi = 0; qi < q.length; qi++) {
      const cx = q[qi][0], cy = q[qi][1];
      for (let di = 0; di < DIRS.length; di++) {
        const nx = cx + DIRS[di][0], ny = cy + DIRS[di][1];
        if (nx < rect.x1 || nx > rect.x2 || ny < rect.y1 || ny > rect.y2) continue;
        const k = key2(nx, ny);
        if (seen[k] || occ[k]) continue;
        seen[k] = 1; n++; q.push([nx, ny]);
      }
    }
    return n === cells.length;
  }
  /* M6.4 — 복도와 맞닿은 경계벽/안쪽 칸 목록 (복도 쪽 문 후보 · 중앙에 가까운 순) */
  function m43CorridorEntries(rect) {
    const out = [];
    const seen = {};
    if (!rect) return out;
    const cx = (rect.x1 + rect.x2 + 1) / 2, cy = (rect.y1 + rect.y2 + 1) / 2;
    for (let y = rect.y1 - 1; y <= rect.y2 + 1; y++) for (let x = rect.x1 - 1; x <= rect.x2 + 1; x++) {
      if (x >= rect.x1 && x <= rect.x2 && y >= rect.y1 && y <= rect.y2) continue;
      if (!m43InBounds(x, y)) continue;
      for (let di = 0; di < DIRS.length; di++) {
        const ix = x - DIRS[di][0], iy = y - DIRS[di][1];
        const ox = x + DIRS[di][0], oy = y + DIRS[di][1];
        if (ix < rect.x1 || ix > rect.x2 || iy < rect.y1 || iy > rect.y2) continue;
        if (ox >= rect.x1 && ox <= rect.x2 && oy >= rect.y1 && oy <= rect.y2) continue;
        if (!m43InBounds(ox, oy)) continue;
        const oz = zoneAt(ox, oy);
        if (!oz || oz.type !== 'corridor') continue;
        const kk = key2(x, y) + '|' + key2(ix, iy);
        if (seen[kk]) continue; seen[kk] = 1;
        out.push({ wx: x, wy: y, ix: ix, iy: iy, ox: ox, oy: oy, dist: Math.abs(x + 0.5 - cx) + Math.abs(y + 0.5 - cy) });
      }
    }
    out.sort(function (a, b) { return a.dist - b.dist; });
    return out;
  }
  function m43PresetLayout(p, rect, opts) {
    opts = opts || {};
    /* M6.4 — 복도 쪽 문 앞 칸은 가구가 막지 않게 자동으로 비워 둔다 (문=복도 인접 벽 최우선) */
    if (!opts.noAutoReserve && !opts.reserve && p && p.zone !== 'corridor') {
      const ce = m43CorridorEntries(rect);
      for (let ci = 0; ci < ce.length; ci++) {
        const rv = {}; rv[key2(ce[ci].ix, ce[ci].iy)] = 1;
        const l0 = m43PresetLayout(p, rect, { reserve: rv, noAutoReserve: true });
        if (l0 && l0.ok) return l0;
      }
    }
    const reserve = opts.reserve || null;
    const occ = {};
    const items = [];
    /* M6.4 — 프리셋에 고정 배치(layout: [[itemId, dx, dy, rot], ...])가 있으면 그 좌표를 그대로 쓴다.
       (레스토랑 홀·조리대 정렬, 4F 댄스홀·5F 스카이라운지의 깔끔한 대칭 배치)
       자리가 막혔거나 reserve(문 앞 칸)와 겹치면 null 을 돌려 자동 배치로 넘긴다. */
    if (p.layout && p.layout.length) {
      const occL = {};
      const itemsL = [];
      let okL = true;
      for (let li = 0; li < p.layout.length; li++) {
        const L = p.layout[li];
        const defL = ITEM_BY_ID[L[0]];
        if (!defL) { okL = false; break; }
        const oxL = rect.x1 + L[1], oyL = rect.y1 + L[2], rotL = L[3] || 0;
        const cellsL = footprintWorld(defL, rotL, oxL, oyL);
        for (let ci = 0; ci < cellsL.length; ci++) {
          const cx = cellsL[ci][0], cy = cellsL[ci][1];
          const kk = key2(cx, cy);
          if (cx < rect.x1 || cx > rect.x2 || cy < rect.y1 || cy > rect.y2) { okL = false; break; }
          if (!m43InBounds(cx, cy)) { okL = false; break; }
          const tt = G.tiles[cy][cx];
          if (tt.wall || tt.door || tt.floor === 'road') { okL = false; break; }
          if (INST_AT.has(kk) || occL[kk]) { okL = false; break; }
          if (reserve && reserve[kk]) { okL = false; break; }
        }
        if (!okL) break;
        for (let ci2 = 0; ci2 < cellsL.length; ci2++) occL[key2(cellsL[ci2][0], cellsL[ci2][1])] = 1;
        itemsL.push({ id: defL.id, x: oxL, y: oyL, rot: rotL, cells: cellsL });
      }
      if (okL && itemsL.length && m43InteriorConnected(rect, occL)) {
        return { ok: true, items: itemsL, occ: occL, fixed: true };
      }
    }
    const ids = p.items || [];
    for (let i = 0; i < ids.length; i++) {
      const def = ITEM_BY_ID[ids[i]];
      if (!def) return { ok: false, reason: '가구 정보를 찾을 수 없어요' };
      if (def.unlockStage > cityStage()) return { ok: false, reason: '🔒 ' + def.name + ' ' + def.unlockStage + '단계' };
      let best = null;
      const rots = def.rotatable ? [0, 1, 2, 3] : [0];
      for (let oy = rect.y1; oy <= rect.y2; oy++) for (let ox = rect.x1; ox <= rect.x2; ox++) {
        for (let ri = 0; ri < rots.length; ri++) {
          const ev = m43EvalItem(def, rots[ri], ox, oy, null, null, { rect: rect, blocked: occ, noZone: true });
          if (!ev) continue;
          if (reserve) { let hitR = false; for (let ci2 = 0; ci2 < ev.cells.length; ci2++) if (reserve[key2(ev.cells[ci2][0], ev.cells[ci2][1])]) { hitR = true; break; } if (hitR) continue; }
          const occ2 = {};
          for (let k in occ) occ2[k] = 1;
          for (let j = 0; j < ev.cells.length; j++) occ2[key2(ev.cells[j][0], ev.cells[j][1])] = 1;
          if (!m43InteriorConnected(rect, occ2)) continue;
          /* M6.6 [동명님 #14695·#14707] — 시설(식당·바·헬스장·댄스홀·스카이라운지·스파)은 벽향 1자 배치를 피한다:
             바닥 가구는 가운데로 모으고 이미 놓은 가구와의 밀집(인접)을 피해 통로·시선을 남긴다. */
          var facZoneSoft = (p.zone === 'restaurant' || p.zone === 'bar' || p.zone === 'gym' || p.zone === 'dancehall' || p.zone === 'skylounge' || p.zone === 'spa');
          if (facZoneSoft && def.placement !== 'wall' && def.placement !== 'ceiling') {
            var nb = 0, ccx = 0, ccy = 0;
            for (var ci3 = 0; ci3 < ev.cells.length; ci3++) {
              var cc = ev.cells[ci3]; ccx += cc[0] + 0.5; ccy += cc[1] + 0.5;
              for (var di3 = 0; di3 < DIRS.length; di3++) {
                if (occ[key2(cc[0] + DIRS[di3][0], cc[1] + DIRS[di3][1])]) nb++;
              }
            }
            ccx /= ev.cells.length; ccy /= ev.cells.length;
            var mx3 = (rect.x1 + rect.x2 + 1) / 2, my3 = (rect.y1 + rect.y2 + 1) / 2;
            var cdist3 = Math.abs(ccx - mx3) + Math.abs(ccy - my3);
            ev.score = nb * 35 + cdist3 * 14 + ev.rot * 0.4;
          } else {
            ev.score = ev.attach * 1000 + (ev.y - rect.y1) * 20 + (ev.x - rect.x1) * 2 + ev.rot;
          }
          if (!best || ev.score < best.score) best = ev;
        }
      }
      if (!best) return { ok: false, reason: '필수 가구 자리가 없어요' };
      for (let j = 0; j < best.cells.length; j++) occ[key2(best.cells[j][0], best.cells[j][1])] = 1;
      items.push({ id: def.id, x: best.x, y: best.y, rot: best.rot, cells: best.cells });
    }
    if (!m43InteriorConnected(rect, occ)) return { ok: false, reason: '가구가 통로를 막아요' };
    let free = 0;
    for (let y = rect.y1; y <= rect.y2; y++) for (let x = rect.x1; x <= rect.x2; x++) if (!occ[key2(x, y)]) free++;
    if (!free) return { ok: false, reason: '가구가 방을 꽉 채워요' };
    return { ok: true, items: items, occ: occ };
  }
  function m43SimReach(plannedWalls, occ) {
    const W = G.cols, H = G.rows;
    const seen = new Uint8Array(W * H);
    function simWalk(x, y) {
      if (x < 0 || y < 0 || x >= W || y >= H) return false;
      const k = key2(x, y);
      if (plannedWalls[k] || occ[k]) return false;
      const t = G.tiles[y][x];
      if (t.wall) return false;
      if (INST_AT.has(k)) return false;
      return true;
    }
    let sx = -1, sy = -1;
    const ex = (G.entry && G.entry.x) || 0, ey = (G.entry && G.entry.y) || 0;
    for (let r = 0; r <= 4 && sx < 0; r++) {
      for (let dy = -r; dy <= r && sx < 0; dy++) for (let dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        if (simWalk(ex + dx, ey + dy)) { sx = ex + dx; sy = ey + dy; break; }
      }
    }
    if (sx < 0) return seen;
    const q = [sy * W + sx]; seen[q[0]] = 1;
    for (let qi = 0; qi < q.length; qi++) {
      const cur = q[qi], cx = cur % W, cy = (cur - cx) / W;
      for (let di = 0; di < DIRS.length; di++) {
        const nx = cx + DIRS[di][0], ny = cy + DIRS[di][1];
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        const nk = ny * W + nx;
        if (seen[nk]) continue;
        if (!simWalk(nx, ny)) continue;
        seen[nk] = 1; q.push(nk);
      }
    }
    return seen;
  }
  function m43PickDoorCandidate(zoneType, rect, plannedWalls, occ, reach) {
    const seen = {};
    const walls = [];
    for (let y = rect.y1; y <= rect.y2; y++) for (let x = rect.x1; x <= rect.x2; x++) {
      for (let di = 0; di < DIRS.length; di++) {
        const nx = x + DIRS[di][0], ny = y + DIRS[di][1];
        if (nx >= rect.x1 && nx <= rect.x2 && ny >= rect.y1 && ny <= rect.y2) continue;
        const kk = nx + ',' + ny;
        if (seen[kk]) continue; seen[kk] = 1;
        if (!m43InBounds(nx, ny)) continue;
        const t = G.tiles[ny][nx];
        if (!t || t.door) continue;
        if (!(t.wall || plannedWalls[kk])) continue;
        walls.push({ x: nx, y: ny, ix: x, iy: y });
      }
    }
    let ref;
    if (zoneType === 'lobby') ref = { x: G.entry.x + 0.5, y: G.entry.y + 0.5 };
    else {
      ref = { x: G.entry.x + 0.5, y: G.entry.y + 0.5 };
      for (let i = 0; i < G.zones.length; i++) {
        const lz = G.zones[i];
        if (lz && lz.type === 'lobby') { ref = { x: (lz.x1 + lz.x2 + 1) / 2, y: (lz.y1 + lz.y2 + 1) / 2 }; break; }
      }
    }
    function simWalk(x, y) {
      if (x < 0 || y < 0 || x >= G.cols || y >= G.rows) return false;
      const kk = key2(x, y);
      if (plannedWalls[kk] || occ[kk]) return false;
      const t = G.tiles[y][x];
      if (t.wall) return false;
      if (INST_AT.has(kk)) return false;
      return true;
    }
    const cx = (rect.x1 + rect.x2 + 1) / 2, cy = (rect.y1 + rect.y2 + 1) / 2;
    let best = null;
    for (let i = 0; i < walls.length; i++) {
      const w = walls[i];
      const dx = w.x - w.ix, dy = w.y - w.iy;
      const ox = w.x + dx, oy = w.y + dy;
      if (!m43InBounds(ox, oy)) continue;
      if (!simWalk(w.ix, w.iy)) continue;
      if (!simWalk(ox, oy)) continue;
      const outerZ = zoneAt(ox, oy);
      let tier = 3;
      if (outerZ) {
        if (outerZ.type === 'corridor' && zoneType !== 'corridor') tier = 0;
        else if (outerZ.type === 'lobby') tier = 1;
        else tier = 2;
      }
      const reachable = !!reach[oy * G.cols + ox];
      const centerDist = Math.abs((w.x + 0.5) - cx) + Math.abs((w.y + 0.5) - cy);
      const entryDist = Math.abs((ox + 0.5) - ref.x) + Math.abs((oy + 0.5) - ref.y);
      let score = tier * 10000000;
      if (!reachable) score += 2000000;
      if (tier === 3) score += entryDist * 5000;
      score += centerDist * 100 + entryDist;
      if (!best || score < best.score) best = { x: w.x, y: w.y, ox: ox, oy: oy, tier: tier, score: score };
    }
    return best;
  }
  function m43PresetQuote(p, rect) {
    const out = { ok: false, reason: '', preset: p, rect: rect, floorCost: 0, wallCost: 0, furnCost: 0, doorNet: 0, total: 0,
      floorCells: [], newWalls: [], ring: [], hasDoor: false, door: null, items: [], occ: {} };
    if (!G || !p || !rect) { out.reason = '게임 상태 없음'; return out; }
    const zt = ZONE_TYPES[p.zone];
    if (!zt) { out.reason = '알 수 없는 구역'; return out; }
    if (zt.unlockStage > cityStage()) { out.reason = '🔒 ' + zt.unlockStage + '단계에 해금'; return out; }
    if (rect.x1 < 0 || rect.y1 < 0 || rect.x2 >= G.cols || rect.y2 >= G.rows) { out.reason = '부지 밖이에요'; return out; }
    for (let y = rect.y1; y <= rect.y2; y++) for (let x = rect.x1; x <= rect.x2; x++) {
      const t = G.tiles[y][x];
      if (t.wall || t.door) { out.reason = '벽·문이 있는 자리예요'; return out; }
      if (t.floor === 'road') { out.reason = '도로 위에는 지을 수 없어요'; return out; }
      if (INST_AT.has(key2(x, y))) { out.reason = '가구가 있는 자리예요'; return out; }
      if (ZONE_AT.has(key2(x, y))) { out.reason = '이미 구역이 있는 자리예요'; return out; }
    }
    const ring = [];
    const ringDoors = {};
    let ringDoorCount = 0;
    for (let y = rect.y1 - 1; y <= rect.y2 + 1; y++) for (let x = rect.x1 - 1; x <= rect.x2 + 1; x++) {
      if (x >= rect.x1 && x <= rect.x2 && y >= rect.y1 && y <= rect.y2) continue;
      if (!m43InBounds(x, y)) { out.reason = '부지 가장자리예요'; return out; }
      const t = G.tiles[y][x];
      if (t.floor === 'road') { out.reason = '도로가 붙어 있어요'; return out; }
      if (INST_AT.has(key2(x, y))) { out.reason = '둘레에 가구가 있어요'; return out; }
      if (ZONE_AT.has(key2(x, y))) { out.reason = '둘레에 다른 구역이 있어요'; return out; }
      ring.push([x, y]);
      if (t.door) { out.hasDoor = true; ringDoors[key2(x, y)] = 1; ringDoorCount++; }
    }
    out.ring = ring;
    /* M6.4 — 문은 복도와 맞닿은 벽 최우선: 복도 쪽 기존 문이 있으면 그 문을 쓰고,
       다른 방향(잔디·다른 구역) 문뿐이면 복도 쪽에 문을 새로 낸다 */
    const corrEntries = (p.zone !== 'corridor') ? m43CorridorEntries(rect) : [];
    let corrDoor = null;
    for (let cei = 0; cei < corrEntries.length; cei++) {
      if (ringDoors[key2(corrEntries[cei].wx, corrEntries[cei].wy)]) { corrDoor = corrEntries[cei]; break; }
    }
    if (corrEntries.length > 0) out.hasDoor = !!corrDoor;
    else out.hasDoor = ringDoorCount > 0;
    out.corrEntries = corrEntries;
    out.corrDoor = corrDoor;
    const F = FLOORS[p.floor];
    for (let y = rect.y1; y <= rect.y2; y++) for (let x = rect.x1; x <= rect.x2; x++) {
      if (G.tiles[y][x].floor !== p.floor) { out.floorCells.push([x, y]); out.floorCost += F.cost; }
    }
    for (let i = 0; i < ring.length; i++) {
      const c = ring[i]; const t = G.tiles[c[1]][c[0]];
      if (!t.wall && !t.door) out.newWalls.push(c);
    }
    out.wallCost = out.newWalls.length * WALL_COST;
    /* M6.4 — 복도 쪽 문 앞 칸을 비워 가구 배치 (문이 복도로 나오도록) */
    let layout = null;
    let reserveUsed = null;
    if (corrDoor) {
      const rv = {}; rv[key2(corrDoor.ix, corrDoor.iy)] = 1;
      layout = m43PresetLayout(p, rect, { reserve: rv, noAutoReserve: true });
      if (layout && layout.ok) reserveUsed = rv;
      else { out.hasDoor = false; corrDoor = null; out.corrDoor = null; layout = null; }
    }
    if (!layout) {
      if (corrEntries.length > 0) {
        for (let cj = 0; cj < corrEntries.length; cj++) {
          const rv2 = {}; rv2[key2(corrEntries[cj].ix, corrEntries[cj].iy)] = 1;
          const l2 = m43PresetLayout(p, rect, { reserve: rv2, noAutoReserve: true });
          if (l2 && l2.ok) { layout = l2; reserveUsed = rv2; out.corrDoor = corrEntries[cj]; break; }
        }
      }
      if (!layout) layout = m43PresetLayout(p, rect);
    }
    if (!layout.ok) { out.reason = layout.reason || '필수 가구를 놓을 자리가 없어요'; return out; }
    out.items = layout.items; out.occ = layout.occ || {}; out.reserveUsed = reserveUsed;
    for (let i = 0; i < layout.items.length; i++) out.furnCost += ITEM_BY_ID[layout.items[i].id].price;
    const occ = out.occ;
    const plannedWalls = {};
    for (let i = 0; i < out.newWalls.length; i++) plannedWalls[key2(out.newWalls[i][0], out.newWalls[i][1])] = 1;
    if (!out.hasDoor) {
      const reach = m43SimReach(plannedWalls, occ);
      const cand = m43PickDoorCandidate(p.zone, rect, plannedWalls, occ, reach);
      if (!cand) { out.reason = '문 달 자리가 없어요'; return out; }
      const ct = G.tiles[cand.y][cand.x];
      const isNew = !!plannedWalls[key2(cand.x, cand.y)];
      const willBePaid = isNew || (ct.wall && ct.pw);
      out.doorNet = DOOR_COST - (willBePaid ? Math.floor(WALL_COST * DEMOLISH_REFUND) : 0);
      out.door = { x: cand.x, y: cand.y, tier: cand.tier, willBePaid: willBePaid };
    } else {
      out.doorNet = 0; out.door = null;
    }
    if (!m43InteriorConnected(rect, occ)) { out.reason = '가구가 통로를 막아요'; return out; }
    out.total = out.floorCost + out.wallCost + out.furnCost + out.doorNet;
    out.ok = true;
    return out;
  }
  function m43PresetBestSpot(p) {
    const hubs = [];
    for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'corridor') hubs.push(G.zones[i]);
    if (!hubs.length) for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'lobby') hubs.push(G.zones[i]);
    if (!hubs.length) return null;
    let best = null;
    const seen = {};
    for (let hi = 0; hi < hubs.length; hi++) {
      const h = hubs[hi];
      for (let x1 = h.x1 - p.w - 1; x1 <= h.x2 + 2; x1++) for (let y1 = h.y1 - p.h - 1; y1 <= h.y2 + 2; y1++) {
        const rect = { x1: x1, y1: y1, x2: x1 + p.w - 1, y2: y1 + p.h - 1 };
        if (!(rect.x2 < h.x1 || rect.x1 > h.x2 || rect.y2 < h.y1 || rect.y1 > h.y2)) continue;
        const dx = rect.x1 > h.x2 ? rect.x1 - h.x2 : (h.x1 > rect.x2 ? h.x1 - rect.x2 : 0);
        const dy = rect.y1 > h.y2 ? rect.y1 - h.y2 : (h.y1 > rect.y2 ? h.y1 - rect.y2 : 0);
        if (Math.max(dx, dy) > 2) continue;
        const kk = rect.x1 + ',' + rect.y1;
        if (seen[kk]) continue; seen[kk] = 1;
        const q = m43PresetQuote(p, rect);
        if (!q.ok) continue;
        const hubBonus = (h.type === 'corridor' ? 0 : 2);
        const dc = Math.abs((rect.x1 + rect.x2 + 1) / 2 - (h.x1 + h.x2 + 1) / 2) + Math.abs((rect.y1 + rect.y2 + 1) / 2 - (h.y1 + h.y2 + 1) / 2);
        let doorDist = 0;
        if (q.door) doorDist = Math.abs(q.door.x - ((G.entry && G.entry.x) || 0)) + Math.abs(q.door.y - ((G.entry && G.entry.y) || 0));
        const tierScore = q.door ? q.door.tier * 100000 : 500000;
        /* M4.7 — 객실 추천 자리가 '복도 확장 자리'(기존 복도 끝 5칸 띠)를 막으면 큰 감점:
           추천 자리가 선점돼 다른 곳에 방을 지은 뒤 3/5 [복도 확장]이 막히던 엣지케이스 방지 */
        let blockPen = 0;
        if (p.zone === 'room') {
          for (let hz = 0; hz < G.zones.length; hz++) {
            const cz = G.zones[hz]; if (cz.type !== 'corridor') continue;
            const cw = cz.x2 - cz.x1 + 1, ch = cz.y2 - cz.y1 + 1;
            const strips = (cw >= ch)
              ? [{ x1: cz.x2 + 1, y1: cz.y1, x2: cz.x2 + 5, y2: cz.y2 }, { x1: cz.x1 - 5, y1: cz.y1, x2: cz.x1 - 1, y2: cz.y2 }]
              : [{ x1: cz.x1, y1: cz.y2 + 1, x2: cz.x2, y2: cz.y2 + 5 }, { x1: cz.x1, y1: cz.y1 - 5, x2: cz.x2, y2: cz.y1 - 1 }];
            for (let si = 0; si < strips.length; si++) {
              const sr = strips[si];
              if (sr.x1 < 0 || sr.y1 < 0 || sr.x2 >= G.cols || sr.y2 >= G.rows) continue;   /* 부지 밖 띠는 원래 확장 후보가 아님 */
              if (!(rect.x2 < sr.x1 || rect.x1 > sr.x2 || rect.y2 < sr.y1 || rect.y1 > sr.y2)) { blockPen += (typeof m52IsEcon === 'function' && m52IsEcon()) ? 420000 : 150000; break; }
            }
          }
        }
        const score = tierScore + blockPen + q.total * 20 + dc * 10 + doorDist + hubBonus * 1000;
        if (!best || score < best.score) best = { rect: rect, quote: q, score: score, hub: h.id };
      }
    }
    return best;
  }
  function m43PresetGhost() {
    if (!m43Preset) { m43SetGhost(null); return; }
    const p = m43Preset.preset, r = m43Preset.rect, q = m43Preset.quote;
    if (!r) { m43SetGhost(null); return; }
    const ok = !!(q && q.ok);
    let label;
    if (ok) label = p.emoji + ' ' + p.name + ' ' + p.w + '×' + p.h + ' · ' + q.total.toLocaleString() + '원';
    else label = '❌ ' + p.emoji + ' ' + p.name + ' ' + p.w + '×' + p.h + ' · ' + ((q && q.reason) || '빈 칸을 탭하세요');
    m43SetGhost({ show: true, ok: ok, kind: 'preset', cells: m43RectCells(r), label: label });
  }
  function m43StartPreset(key) {
    const p = M43_PRESET_BY_KEY[key];
    if (!p) return;
    const zt = ZONE_TYPES[p.zone];
    if (zt && zt.unlockStage > cityStage()) { try { showToast('🔒 ' + zt.name + '은(는) ' + zt.unlockStage + '단계에 해금돼요'); } catch (e) {} return; }
    m43PresetListOpen = false;
    let best = null;
    try { best = m43PresetBestSpot(p); } catch (e2) { best = null; }
    let rect = best ? best.rect : null, q = best ? best.quote : null;
    if (!rect) {
      const v = m43View();
      const cs = v && v.camState ? v.camState() : null;
      if (cs) {
        const cx = Math.round(cs.tx), cy = Math.round(cs.tz);
        const x1 = cx - Math.floor((p.w - 1) / 2), y1 = cy - Math.floor((p.h - 1) / 2);
        rect = { x1: x1, y1: y1, x2: x1 + p.w - 1, y2: y1 + p.h - 1 };
        q = m43PresetQuote(p, rect);
      }
    }
    m43Preset = { key: key, preset: p, rect: rect, quote: q, autoSpot: !!best };
    m43PresetGhost();
    m43UpdateBar();
    try { renderStrip(); } catch (e3) {}
    try { updateHud(); } catch (e4) {}
    try { if (best) showToast(p.emoji + ' ' + p.name + ' 자리를 추천했어요 · 다른 빈 칸을 탭하면 옮겨요'); else showToast(p.emoji + ' ' + p.name + ' — 지을 빈 칸을 탭하세요'); } catch (e5) {}
  }
  function m43PresetPick(tx, ty) {
    if (!m43Preset) return;
    const p = m43Preset.preset;
    const x1 = tx - Math.floor((p.w - 1) / 2), y1 = ty - Math.floor((p.h - 1) / 2);
    const rect = { x1: x1, y1: y1, x2: x1 + p.w - 1, y2: y1 + p.h - 1 };
    let q = null;
    try { q = m43PresetQuote(p, rect); } catch (e) { q = null; }
    m43Preset.rect = rect; m43Preset.quote = q; m43Preset.autoSpot = false;
    m43PresetGhost();
    m43UpdateBar();
    try { updateHud(); } catch (e2) {}
  }
  function m43CancelPreset(silent) {
    if (!m43Preset) return;
    m43Preset = null; m43PresetDrag = null;
    m43SetGhost(null);
    try { m43UpdateBar(); } catch (e) {}
    try { renderStrip(); } catch (e2) {}
    try { updateHud(); } catch (e3) {}
    if (!silent) { try { showToast('자리 고르기를 취소했어요'); } catch (e4) {} }
  }
  function m43ApplyPreset(p, rect) {
    const q = m43PresetQuote(p, rect);
    if (!q.ok) { try { showToast('❌ ' + (q.reason || '여기엔 지을 수 없어요')); } catch (e) {} return null; }
    if (G.cash < q.total) { try { showToast('코인이 부족해요 (' + p.name + ' ' + q.total.toLocaleString() + '원)'); } catch (e2) {} return null; }
    const undo = { cash: G.cash, capex: (G.daily.capex || 0), refunds: (G.daily.refunds || 0), txLen: G.paidTxIds.length, tiles: {} };
    function saveTile(x, y) {
      const kk = key2(x, y);
      if (undo.tiles[kk]) return;
      const t = G.tiles[y][x];
      undo.tiles[kk] = { x: x, y: y, floor: t.floor, wall: !!t.wall, door: !!t.door, pf: !!t.pf, pw: !!t.pw, pd: !!t.pd };
    }
    for (let i = 0; i < q.ring.length; i++) saveTile(q.ring[i][0], q.ring[i][1]);
    for (let y = rect.y1; y <= rect.y2; y++) for (let x = rect.x1; x <= rect.x2; x++) saveTile(x, y);
    const txId = 'tx_m43_' + (++G.seq);
    G.paidTxIds.push(txId);
    for (let i = 0; i < q.floorCells.length; i++) {
      const c = q.floorCells[i]; const t = G.tiles[c[1]][c[0]];
      t.floor = p.floor; t.pf = true;
    }
    for (let i = 0; i < q.newWalls.length; i++) {
      const c = q.newWalls[i]; const t = G.tiles[c[1]][c[0]];
      t.wall = true; t.door = false; t.pw = true; t.pd = false;
    }
    const addedUids = [];
    for (let i = 0; i < q.items.length; i++) {
      const it = q.items[i]; const def = ITEM_BY_ID[it.id];
      const inst = { uid: 'i_' + (++G.seq), itemId: it.id, x: it.x, y: it.y, rot: it.rot, state: 'ready',
        paidPrice: def.price, paidTxId: txId, paidCost: def.price, source: 'paid', reserved: [], progress: 1, broken: false };
      G.instances.push(inst); addedUids.push(inst.uid);
    }
    reindexInstances();
    const pre = q.floorCost + q.wallCost + q.furnCost;
    G.cash -= pre; G.daily.capex += pre;
    const aw0 = G.autoWall; G.autoWall = false;
    let z = null;
    try { z = paintZone(p.zone, rect.x1, rect.y1, rect.x2, rect.y2); } catch (eP) { z = null; }
    G.autoWall = aw0;
    let ok = !!z;
    if (ok) { try { refreshZones(); } catch (eR) {} if (z.status !== 'valid') ok = false; }
    if (!ok) {
      try {
        if (z) { try { eraseZone(z.id); } catch (eEZ) {} }
        for (let i = G.instances.length - 1; i >= 0; i--) { if (addedUids.indexOf(G.instances[i].uid) >= 0) G.instances.splice(i, 1); }
        reindexInstances();
        for (let kk in undo.tiles) { const sv = undo.tiles[kk]; const t = G.tiles[sv.y][sv.x]; t.floor = sv.floor; t.wall = sv.wall; t.door = sv.door; t.pf = sv.pf; t.pw = sv.pw; t.pd = sv.pd; }
        G.cash = undo.cash; G.daily.capex = undo.capex; G.daily.refunds = undo.refunds;
        if (G.paidTxIds.length > undo.txLen) G.paidTxIds.length = undo.txLen;
        bumpTopology(); saveState(true);
      } catch (eRb) {}
      try { showToast('❌ ' + p.name + ' 자리에 지을 수 없어요'); } catch (eT) {}
      return null;
    }
    m43Stat.presetsBuilt++;
    try { if (typeof window !== 'undefined' && window.__HA_M52_AFTER_APPLY__) window.__HA_M52_AFTER_APPLY__(z, q, p, rect); } catch (eM52a) {}
    const cashDelta = G.cash - undo.cash;
    m43Last.preset = { key: p.key, rect: rect, quoteTotal: q.total, cashDelta: cashDelta, zoneId: z.id, door: q.door, autoSpot: false };
    try { AudioFX.play('place'); } catch (eA) {}
    try { addFloat((rect.x1 + (rect.x2 - rect.x1 + 1) / 2) * TILE, rect.y1 * TILE, p.emoji + ' ' + p.name + ' 완성!', '#3d7fd0'); } catch (eF) {}
    try { saveState(true); } catch (eS) {}
    try { selected = { kind: 'zone', id: z.id }; updateInspector(); } catch (eI) {}
    try { updateHud(); } catch (eH) {}
    /* M6.3.2 [P2] — 완성 토스트 총액 통일: 식당은 설치비 + 합류 인력비(요리사 190 + 콩이 170) = 4,860원 기준 */
    let m632StaffAdd = 0;
    try {
      if (p.zone === 'restaurant' && typeof staffCount === 'function' && typeof hireCost === 'function') {
        if (staffCount('chef') < 1) m632StaffAdd += hireCost('chef');
        if (staffCount('server') < 1) m632StaffAdd += hireCost('server');
      }
    } catch (eSA32) {}
    const m632Total = q.total + m632StaffAdd;
    const m632TotTxt = m632Total.toLocaleString() + '원' + (m632StaffAdd > 0 ? (' (설치 ' + q.total.toLocaleString() + ' + 인력 ' + m632StaffAdd.toLocaleString() + ')') : '');
    try { setTimeout(function () { try { showToast('✅ ' + p.name + ' 완성! ' + m632TotTxt); } catch (e) {} }, 120); } catch (eST) {}
    return { zone: z, quote: q, cashDelta: cashDelta };
  }

  /* ---------------- 핀치(2손가락) 카메라 ---------------- */
  function m43StartPinch() {
    const arr = Array.from(m43Ptrs.values());
    if (arr.length < 2) return;
    const v = m43View();
    if (!v || !v.camState || !v.unproject) return;
    const d = Math.max(24, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y));
    const mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
    const cs = v.camState();
    m43Pinch = { d: d, ppuT: cs.ppuT, ground: v.unproject(mx, my), moved: false };
    m43Last.pinch = { d0: d, ppuT0: cs.ppuT, ppuT1: cs.ppuT, gx0: cs.gx, gz0: cs.gz };
  }
  function m43PinchMove() {
    const v = m43View();
    if (!v || !v.camState || !v.setCam || !m43Pinch) return;
    const arr = Array.from(m43Ptrs.values());
    if (arr.length < 2) return;
    const d = Math.max(1, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y));
    const mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
    v.setCam({ ppuT: m43Pinch.ppuT * (d / m43Pinch.d), snap: true });
    const gnow = v.unproject(mx, my);
    if (gnow && m43Pinch.ground) {
      const cs = v.camState();
      v.setCam({ gx: cs.gx + (m43Pinch.ground.x - gnow.x), gz: cs.gz + (m43Pinch.ground.z - gnow.z), snap: true });
    }
    const cs2 = v.camState();
    if (m43Last.pinch) { m43Last.pinch.ppuT1 = cs2.ppuT; m43Last.pinch.gx1 = cs2.gx; m43Last.pinch.gz1 = cs2.gz; }
    if (!m43Pinch.moved) { m43Pinch.moved = true; m43Stat.pinches++; }
  }

  /* ---------------- 포인터 래핑 (view3d 최외곽) ---------------- */
  function m43DropActive() {
    if (m43Stroke) { m43Stroke = null; m43Stat.cancels++; }
    if (m43ItemDrag) m43ItemDrag = null;
    if (m43PresetDrag) m43PresetDrag = null;
    m43SetGhost(null);
    m43ShowCancel(false);
  }
  function m43WrapView() {
    const v = m43View();
    if (!v || v.__m43Wrapped) return;
    const oDown = v.pointerDown, oMove = v.pointerMove, oUp = v.pointerUp, oCancel = v.pointerCancel, oLeave = v.pointerLeave;
    v.pointerDown = function (e) {
      try {
        if (!m43ToolMine()) return oDown.call(v, e);
        if (!e) return;
        if (m43IgnoreTarget(e)) return;
        const p = m43LocalXY(e);
        m43Ptrs.set(e.pointerId, { x: p.x, y: p.y });
        try { if (viewport.setPointerCapture) viewport.setPointerCapture(e.pointerId); } catch (er) {}
        if (m43Ptrs.size >= 2) {
          if (m43Ptrs.size === 2) { m43DropActive(); m43StartPinch(); }
          return;
        }
        const t = v.screenToTile(p.x, p.y);
        m43LastTile = t;
        if (m43Preset) {
          m43PresetDrag = { id: e.pointerId, sx: p.x, sy: p.y, lx: p.x, ly: p.y, moved: false };
          return;
        }
        if (tool.indexOf('item:') === 0) {
          m43ItemDrag = { id: e.pointerId, sx: p.x, sy: p.y, tile: t, moved: false, cancel: false };
          m43UpdateItemGhost(t ? t.x : null, t ? t.y : null);
          m43ShowCancel(true);
          return;
        }
        if (m43IsPaintTool(tool)) {
          m43Stroke = { kind: 'paint', tool: tool, id: e.pointerId, sx: p.x, sy: p.y, cells: [], seen: {}, last: null, start: t, cur: t, moved: false, cancel: false };
          if (t) m43StrokeTo(m43Stroke, t.x, t.y);
          m43StrokeGhost();
          m43ShowCancel(true);
          return;
        }
        if (tool.indexOf('zone:') === 0) {
          m43Stroke = { kind: 'zone', tool: tool, id: e.pointerId, sx: p.x, sy: p.y, start: t, cur: t, moved: false, cancel: false };
          m43StrokeGhost();
          m43ShowCancel(true);
          return;
        }
      } catch (err) { try { console.error('[M4.3] pointerDown', err); } catch (e2) {} }
    };
    v.pointerMove = function (e) {
      try {
        if (!m43ToolMine() && !m43Ptrs.size && !m43Pinch) return oMove.call(v, e);
        if (!e) return;
        const p = m43LocalXY(e);
        const cur = m43Ptrs.get(e.pointerId);
        if (!cur) {
          if (e.pointerType === 'mouse' && tool.indexOf('item:') === 0 && !m43Preset) {
            const hv = v.screenToTile(p.x, p.y);
            m43UpdateItemGhost(hv ? hv.x : null, hv ? hv.y : null);
          }
          return;
        }
        const dx = p.x - cur.x, dy = p.y - cur.y;
        cur.x = p.x; cur.y = p.y;
        if (m43Pinch) { m43PinchMove(); return; }
        if (m43Ptrs.size >= 2) return;
        const out = m43Outside(p, 14);
        if (m43PresetDrag && m43PresetDrag.id === e.pointerId) {
          if (Math.hypot(p.x - m43PresetDrag.sx, p.y - m43PresetDrag.sy) > 7) m43PresetDrag.moved = true;
          if (m43PresetDrag.moved && !out) { try { v.panByPixels(dx, dy); } catch (ep) {} }
          if (out) m43PresetDrag.moved = true;
          return;
        }
        if (m43ItemDrag && m43ItemDrag.id === e.pointerId) {
          if (Math.hypot(p.x - m43ItemDrag.sx, p.y - m43ItemDrag.sy) > 7) m43ItemDrag.moved = true;
          if (out) { if (!m43ItemDrag.cancel) { m43ItemDrag.cancel = true; m43Stat.cancels++; } m43SetGhost(null); m43ShowCancel(false); }
          else { m43ItemDrag.cancel = false; const t = v.screenToTile(p.x, p.y); m43ItemDrag.tile = t; m43UpdateItemGhost(t ? t.x : null, t ? t.y : null); m43ShowCancel(true); }
          return;
        }
        if (m43Stroke && m43Stroke.id === e.pointerId) {
          if (Math.hypot(p.x - m43Stroke.sx, p.y - m43Stroke.sy) > 6) m43Stroke.moved = true;
          if (out) { if (!m43Stroke.cancel) { m43Stroke.cancel = true; m43Stat.cancels++; } m43StrokeGhost(); m43ShowCancel(true); return; }
          if (m43Stroke.cancel) return;
          const t = v.screenToTile(p.x, p.y);
          if (!t) return;
          m43LastTile = t;
          if (m43Stroke.kind === 'zone') { m43Stroke.cur = t; m43StrokeGhost(); }
          else { m43StrokeTo(m43Stroke, t.x, t.y); m43Stroke.cur = t; m43StrokeGhost(); }
          return;
        }
      } catch (err2) { try { console.error('[M4.3] pointerMove', err2); } catch (e3) {} }
    };
    v.pointerUp = function (e) {
      try {
        const mine = m43ToolMine() || m43Stroke || m43ItemDrag || m43PresetDrag || m43Pinch || (e && m43Ptrs.has(e.pointerId));
        if (!mine) return oUp.call(v, e);
        if (!e) return;
        const p = m43LocalXY(e);
        m43Ptrs.delete(e.pointerId);
        if (m43Pinch) { if (m43Ptrs.size < 2) m43Pinch = null; return; }
        if (m43PresetDrag && m43PresetDrag.id === e.pointerId) {
          const d = m43PresetDrag; m43PresetDrag = null;
          if (!d.moved && !m43Outside(p, 14)) { const t = v.screenToTile(p.x, p.y); if (t) m43PresetPick(t.x, t.y); }
          return;
        }
        if (m43ItemDrag && m43ItemDrag.id === e.pointerId) {
          const d = m43ItemDrag; m43ItemDrag = null;
          m43ShowCancel(false);
          if (d.cancel) { m43SetGhost(null); return; }
          const t = (m43Outside(p, 14) ? null : v.screenToTile(p.x, p.y)) || d.tile;
          if (!t) { m43SetGhost(null); return; }
          m43CommitItem(t.x, t.y);
          return;
        }
        if (m43Stroke && m43Stroke.id === e.pointerId) {
          const st = m43Stroke;
          if (st.kind === 'zone') { const t = (!m43Outside(p, 14) ? v.screenToTile(p.x, p.y) : null) || st.cur || st.start; if (t) st.cur = t; }
          if (m43Outside(p, 14)) st.cancel = true;
          m43Stroke = null;
          m43ShowCancel(false);
          m43SetGhost(null);
          if (!st.cancel) m43CommitStroke(st);
          return;
        }
      } catch (err3) { try { console.error('[M4.3] pointerUp', err3); } catch (e4) {} }
    };
    v.pointerCancel = function (e) {
      try {
        if (!m43ToolMine() && !m43Ptrs.size && !m43Pinch) return oCancel.call(v, e);
        if (e) m43Ptrs.delete(e.pointerId);
        if (m43Ptrs.size < 2) m43Pinch = null;
        if (m43Stroke) { m43Stroke = null; m43Stat.cancels++; }
        if (m43ItemDrag) m43ItemDrag = null;
        if (m43PresetDrag) m43PresetDrag = null;
        m43SetGhost(null);
        m43ShowCancel(false);
      } catch (err4) {}
    };
    v.pointerLeave = function (e) {
      try {
        if (m43ToolMine()) {
          if (!m43Ptrs.size && e && e.pointerType === 'mouse' && tool.indexOf('item:') === 0) m43SetGhost(null);
          return;
        }
        return oLeave.call(v, e);
      } catch (err5) {}
    };
    v.__m43Wrapped = true;
  }

  /* ---------------- UI: 상단 힌트 칩 · 하단 액션 바 · 구역 탭 원샷 카드 ---------------- */
  function m43HintText() {
    try {
      if (!G) return '';
      if (m43Preset) return '🏨 자리 고르는 중 · 빈 칸을 탭';
      const t = tool;
      if (m43IsPaintTool(t) || t.indexOf('zone:') === 0 || t === 'm39:corridorline' || t === 'm39:roomnext') return '✏️ 그리기 중 · 두 손가락으로 이동';
      if (t.indexOf('item:') === 0) return '🛋️ 놓는 중 · 두 손가락으로 이동';
      return '';
    } catch (e) { return ''; }
  }
  function m43ApplyHint() {
    try {
      const el = document.getElementById('alertStrip');
      if (!el) return;
      let html = el.innerHTML || '';
      const MARK = '<!--m43h-->';
      const i = html.indexOf(MARK);
      if (i >= 0) html = html.slice(0, i);
      const txt = m43HintText();
      const next = txt ? (html + MARK + '<span class="alert-badge m43-hint-chip">' + m43Esc(txt) + '</span>') : html;
      if (next !== el.innerHTML) el.innerHTML = next;
    } catch (e) {}
  }
  function m43PresetCardHtml(p) {
    const zt = ZONE_TYPES[p.zone];
    const locked = zt && zt.unlockStage > cityStage();
    const sub = locked ? ('🔒 ' + zt.unlockStage + '단계') : (p.w + '×' + p.h + ' · ' + p.sub);
    return '<button type="button" class="m43-pcard' + (locked ? ' locked' : '') + '" data-m43preset="' + m43Esc(p.key) + '">' +
      '<span class="tool-emoji">' + p.emoji + '</span>' +
      '<span class="tool-name">' + m43Esc(p.short || p.name) + '</span>' +
      '<span class="tool-cost">' + m43Esc(sub) + '</span></button>';
  }
  function m43SyncStrip() {
    try {
      const strip = document.getElementById('toolStrip');
      if (!strip) return;
      if (mode !== 'zone' || !G) {
        m43PresetListOpen = false;
        if (m43Preset) m43CancelPreset(true);
        return;
      }
      if (m43PresetListOpen && tool.indexOf('zone:') !== 0) m43PresetListOpen = false;
      if (m43PresetListOpen) {
        let html = '';
        for (let i = 0; i < M43_PRESETS.length; i++) html += m43PresetCardHtml(M43_PRESETS[i]);
        html += '<button type="button" class="m43-pcard m43-pback" data-m43="oneshot-back"><span class="tool-emoji">🟩</span><span class="tool-name">구역으로</span><span class="tool-cost">돌아가기</span></button>';
        strip.dataset.cols = '4';
        if (strip.innerHTML !== html) strip.innerHTML = html;
      } else if ((strip.innerHTML || '').indexOf('data-m43="oneshot-open"') === -1) {
        strip.innerHTML = (strip.innerHTML || '') + '<button type="button" class="m43-pcard m43-pentry" data-m43="oneshot-open"><span class="tool-emoji">⚡</span><span class="tool-name">원샷 시설</span><span class="tool-cost">1탭 완성</span></button>';
      }
    } catch (e) {}
  }
  function m43UpdateBar() {
    try {
      const bar = document.getElementById('m43Bar');
      if (!bar) return;
      let html = '', on = false, itemOn = false;
      if (m43Preset) {
        on = true;
        const p = m43Preset.preset, q = m43Preset.quote;
        const ok = !!(q && q.ok);
        const cashOk = ok && G.cash >= q.total;
        let btnTxt = ok ? ('✅ 여기에 짓기 (' + q.total.toLocaleString() + '원)') : '✅ 여기에 짓기';
        if (ok && !cashOk) btnTxt = '💰 코인 부족 (' + q.total.toLocaleString() + '원)';
        const info = p.emoji + ' ' + p.name + (ok ? '' : (' · ' + ((q && q.reason) || '빈 칸을 탭하세요')));
        html = '<span class="m43-bar-info">' + m43Esc(info) + '</span>' +
          '<button type="button" class="m43-buildbtn" id="m43BuildBtn"' + ((!ok || !cashOk) ? ' disabled' : '') + '>' + m43Esc(btnTxt) + '</button>' +
          '<button type="button" class="m43-xbtn" id="m43BarX" aria-label="취소">✕</button>';
      } else if (tool.indexOf('item:') === 0 && ITEM_BY_ID[tool.slice(5)]) {
        on = true; itemOn = true;
        const d = ITEM_BY_ID[tool.slice(5)];
        const rotTxt = (m43ItemOverride === null || m43ItemOverride === undefined) ? '↻ 자동' : ('↻ 회전 ' + m43ItemOverride);
        html = '<span class="m43-bar-info">🛋️ ' + m43Esc(d.name) + ' · ' + d.price.toLocaleString() + '원</span>' +
          '<button type="button" class="m43-rotbtn2" id="m43RotBtn">' + m43Esc(rotTxt) + '</button>' +
          '<button type="button" class="m43-donebtn" id="m43DoneBtn">✓ 완료</button>';
      }
      try {
        const dock = bar.parentNode;
        if (dock && dock.classList) {
          dock.classList.toggle('m43-preset-on', !!m43Preset);
          dock.classList.toggle('m43-item-on', itemOn);
        }
      } catch (eD) {}
      const sig = on ? html : '';
      if (m43BarSig !== sig) { m43BarSig = sig; bar.innerHTML = html; }
      if (bar.hidden === on) bar.hidden = !on;
    } catch (e) {}
  }

  /* ---------------- 클릭 처리 ---------------- */
  try {
    document.addEventListener('click', function (e) {
      const tg = e && e.target;
      if (!tg || !tg.closest) return;
      try {
        if (tg.closest('#m43Cancel')) {
          if (m43Stroke) { m43Stroke.cancel = true; m43Stat.cancels++; }
          if (m43ItemDrag) m43ItemDrag.cancel = true;
          m43SetGhost(null); m43ShowCancel(false);
          return;
        }
        const bld = tg.closest('#m43BuildBtn');
        if (bld) {
          if (m43Preset && m43Preset.rect) {
            const p = m43Preset.preset, rect = m43Preset.rect;
            const res = m43ApplyPreset(p, rect);
            if (res) { m43Preset = null; m43SetGhost(null); m43UpdateBar(); try { renderStrip(); } catch (e1) {} try { updateHud(); } catch (e2) {} }
          }
          return;
        }
        if (tg.closest('#m43BarX')) { m43CancelPreset(false); return; }
        if (tg.closest('#m43RotBtn')) { m43RotateItem(); return; }
        if (tg.closest('#m43DoneBtn')) { m43FinishItem(); return; }
        const pre = tg.closest('[data-m43preset]');
        if (pre) { m43StartPreset(pre.dataset.m43preset); return; }
        const act = tg.closest('[data-m43]');
        if (act) {
          const a = act.dataset.m43;
          if (a === 'oneshot-open') { m43PresetListOpen = true; m43SyncStrip(); try { AudioFX.play('tap'); } catch (e3) {} return; }
          if (a === 'oneshot-back') { m43PresetListOpen = false; m43SyncStrip(); try { AudioFX.play('tap'); } catch (e4) {} return; }
        }
      } catch (eX) { try { console.error('[M4.3] click', eX); } catch (eY) {} }
    });
  } catch (eClick43) {}

  /* ---------------- 기존 흐름 훅 ---------------- */
  try {
    const __m43PrevHud = updateHud;
    updateHud = function () {
      __m43PrevHud();
      try { m43ApplyHint(); } catch (e1) {}
      try { m43UpdateBar(); } catch (e2) {}
      try { if (window.__HA_M42__ && window.__HA_M42__.layout) window.__HA_M42__.layout(); } catch (e3) {}
    };
  } catch (eHud43) {}
  try {
    const __m43PrevStrip = renderStrip;
    renderStrip = function () {
      __m43PrevStrip();
      try { m43SyncStrip(); } catch (e1) {}
      try { m43ApplyHint(); } catch (e2) {}
      try { m43UpdateBar(); } catch (e3) {}
      try { if (window.__HA_M42__ && window.__HA_M42__.layout) window.__HA_M42__.layout(); } catch (e4) {}
    };
  } catch (eStrip43) {}
  try {
    const __m43PrevHtc = handleToolClick;
    handleToolClick = function (id) {
      try {
        if (m43Preset) m43CancelPreset(true);
        if (m43PresetListOpen) m43PresetListOpen = false;
      } catch (e0) {}
      return __m43PrevHtc(id);
    };
  } catch (eHtc43) {}
  try {
    const rb = document.getElementById('rotBtn');
    if (rb && rb.addEventListener) rb.addEventListener('click', function () {
      try { m43ItemOverride = (typeof itemRot === 'number') ? itemRot : null; if (m43HoverTile) m43UpdateItemGhost(m43HoverTile.x, m43HoverTile.y); m43UpdateBar(); } catch (e) {}
    });
  } catch (eRot43) {}
  try {
    const H43 = window.__HA_M34_H__;
    if (H43 && typeof H43.bootAfter === 'function') {
      const __m43PrevBoot = H43.bootAfter;
      H43.bootAfter = function () {
        try { __m43PrevBoot(); } catch (e) {}
        try { m43WrapView(); } catch (e2) { try { console.error('[M4.3] wrap', e2); } catch (e3) {} }
        try { m43ApplyHint(); m43UpdateBar(); } catch (e4) {}
      };
    }
  } catch (eB43) {}

  /* ---------------- 테스트 · 진단 API ---------------- */
  try {
    window.__HA_M43__ = {
      presets: function () { return M43_PRESETS.map(function (p) { return { key: p.key, zone: p.zone, name: p.name, w: p.w, h: p.h, items: p.items.slice() }; }); },
      presetQuote: function (key, x1, y1) {
        const p = M43_PRESET_BY_KEY[key]; if (!p) return null;
        const rect = { x1: x1, y1: y1, x2: x1 + p.w - 1, y2: y1 + p.h - 1 };
        const q = m43PresetQuote(p, rect);
        return { ok: q.ok, reason: q.reason, total: q.total, floorCost: q.floorCost, wallCost: q.wallCost, furnCost: q.furnCost, doorNet: q.doorNet, door: q.door, items: q.items, rect: rect };
      },
      bestSpot: function (key) {
        const p = M43_PRESET_BY_KEY[key]; if (!p) return null;
        const b = m43PresetBestSpot(p);
        return b ? { rect: b.rect, total: b.quote.total, score: b.score, door: b.quote.door } : null;
      },
      startPreset: m43StartPreset,
      pickPresetTile: m43PresetPick,
      buildPreset: function () { return (m43Preset && m43Preset.rect) ? m43ApplyPreset(m43Preset.preset, m43Preset.rect) : null; },
      cancelPreset: function () { m43CancelPreset(true); },
      presetState: function () {
        return m43Preset ? { key: m43Preset.key, rect: m43Preset.rect, ok: !!(m43Preset.quote && m43Preset.quote.ok), total: m43Preset.quote ? m43Preset.quote.total : null, reason: m43Preset.quote ? m43Preset.quote.reason : '', autoSpot: !!m43Preset.autoSpot } : null;
      },
      openList: function () { m43PresetListOpen = true; m43SyncStrip(); return true; },
      closeList: function () { m43PresetListOpen = false; m43SyncStrip(); return true; },
      listOpen: function () { return m43PresetListOpen; },
      itemPlan: function (id, tx, ty, overrideRot) {
        const p = m43PlanItem(id, tx, ty, overrideRot === undefined ? null : overrideRot);
        return p ? { ok: !!p.ok, x: p.x, y: p.y, rot: p.rot, cells: p.cells || null, autoRot: !!p.autoRot, dist: p.dist, attach: p.attach, reason: p.reason || '' } : null;
      },
      itemGhost: function () { try { return window.__M43_ITEM_PLAN__ || null; } catch (e) { return null; } },
      placeItemAt: function (id, tx, ty) {
        try {
          const oldTool = tool; tool = 'item:' + id;
          const p = m43PlanItem(id, tx, ty, null);
          let r = null;
          if (p && p.ok) r = m43CommitItem(tx, ty);
          tool = oldTool;
          return r;
        } catch (e) { return null; }
      },
      rotateItem: m43RotateItem,
      finishItem: m43FinishItem,
      last: function () { return m43Last; },
      stats: function () { return Object.assign({}, m43Stat); },
      ghost: function () { try { return window.__M43_GHOST__ || null; } catch (e) { return null; } },
      plan: function () { return { x: m43LastTile ? m43LastTile.x : null, y: m43LastTile ? m43LastTile.y : null }; },
      hint: function () { return m43HintText(); },
      cam: function () { const v = m43View(); return v && v.camState ? v.camState() : null; },
      tileAt: function (sx, sy) { const v = m43View(); return v ? v.screenToTile(sx, sy) : null; }
    };
  } catch (eAPI43) {}
