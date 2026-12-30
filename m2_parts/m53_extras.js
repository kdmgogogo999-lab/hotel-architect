
  /* ==================================================================
   * M5.3 — 배치 전 동선 막힘 사전 차단 · 객실 등급별 가구 제한 ·
   *        우측 땅 확장 버튼 · 첫 손님 컷신 튜토리얼
   *   (동명님 2026-12-27 15:19 "가구설치할때 동선막힐거같으면 그냥 처음부터
   *    동선때문에 설치가안된다고해줘" · 16:18 객실 등급 제한 · 16:20 땅 확장 버튼 ·
   *    셋톡 #386 첫 손님 컷신 / 뮤즈 #384·#392 · GPT #385·#394)
   *   - 기존 사용자 저장값(이미 지어진 방·가구·코인)은 그대로 보존한다.
   *     (이미 놓인 상위 등급 가구는 강제 철거 0 · 새로 놓기/업글에만 규칙 적용)
   * ================================================================== */
  try { if (typeof window !== 'undefined') window.__M53_ACTIVE__ = true; } catch (eM53A) {}

  /* ================================================================
   * 0) 공통 유틸 · 통계
   * ================================================================ */
  function m53Ms() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); } catch (e) { return Date.now(); } }
  function m53Num(n) { return Math.round(n).toLocaleString(); }
  function m53Esc(v) { return (typeof esc === 'function') ? esc(v) : String(v === null || v === undefined ? '' : v); }
  function m53InB(x, y) { return !!G && x >= 0 && y >= 0 && x < G.cols && y < G.rows; }

  var m53Stat = { blockedDoor: 0, blockedPath: 0, blockedUse: 0, blockedGrade: 0, blockedWall: 0, blockedPreset: 0, blockedMove: 0, blockedRot: 0, blockedUpgrade: 0, previews: 0, savesBlocked: 0, cutStarts: 0, cutSkips: 0, cutDone: 0, cutTaps: 0, cutDupes: 0, cutConverts: 0 };
  var m53LastBlock = null;
  var m53LastGhost = null;
  var m53SaveCalls = 0;
  try {
    var __m53SaveState = saveState;
    saveState = function (force) { m53SaveCalls++; return __m53SaveState.apply(this, arguments); };
  } catch (eS53) {}
  function m53BumpSave() { try { saveState(true); } catch (e) {} }

  /* ================================================================
   * 1) 배치 전 동선 막힘 사전 검증 엔진 (Pre-Placement BFS Validator)
   *    - 원구역 해제 + 새 배치를 임시 맵 사본에 "동시에" 적용 후 BFS 도달성 검사
   *    - 대각선 모서리 통과 금지 (4방향 BFS — 본편 canWalk 와 동일 규칙)
   *    - 3대 차단: ① 문 앞(앞뒤 접근 셀) ② 복도/구역 연결 단절 ③ 핵심 가구 사용점 0개
   *    - 기존 막힘이 있는 구버전 호텔은 '추가 고립/악화'일 때만 차단, 복구 배치는 허용
   * ================================================================ */
  var M53_CORE_TAGS = ['bed', 'front', 'table', 'cook', 'barcounter', 'spa_core', 'gym_equip'];
  var M53_LABEL = { door: '문 앞 막힘', path: '길 끊김', use: '사용할 길 없음' };
  var M53_TOAST = {
    door: '문 앞이 막혀 손님이 못 들어와요. 한 칸만 비워주세요!',
    path: '여기 놓으면 길이 끊겨요. 복도는 살짝 열어둘게요!',
    use: '이 가구를 쓰러 갈 길이 없어져요. 앞쪽 한 칸만 비워주세요!'
  };
  function m53DefCore(def) {
    if (!def || !def.zoneTags) return false;
    for (var i = 0; i < M53_CORE_TAGS.length; i++) if (def.zoneTags.indexOf(M53_CORE_TAGS[i]) !== -1) return true;
    return false;
  }

  /* 임시 맵 사본: 벽·문·점유(가구)·구역 + 후보 변경(해제/배치/벽/문)을 한 번에 적용 */
  function m53Ctx(change) {
    change = change || null;
    var W = G.cols, H = G.rows, N = W * H;
    var wall = new Uint8Array(N), door = new Uint8Array(N);
    for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) {
      var t = G.tiles[y][x]; var i = y * W + x;
      wall[i] = t.wall ? 1 : 0; door[i] = t.door ? 1 : 0;
    }
    var occ = new Set();
    var insts = [];
    var removeUid = change && change.removeUid ? change.removeUid : null;
    for (var k = 0; k < G.instances.length; k++) {
      var it = G.instances[k];
      if (removeUid && it.uid === removeUid) continue;
      var def = ITEM_BY_ID[it.itemId]; if (!def) continue;
      var cells = footprintWorld(def, it.rot || 0, it.x, it.y);
      for (var c = 0; c < cells.length; c++) occ.add(cells[c][1] * W + cells[c][0]);
      insts.push({ uid: it.uid, itemId: it.itemId, x: it.x, y: it.y, rot: it.rot || 0, cells: cells, core: m53DefCore(def), isNew: false });
    }
    if (change && change.virtual) for (var vi = 0; vi < change.virtual.length; vi++) {
      var v = change.virtual[vi]; var vdef = ITEM_BY_ID[v.itemId]; if (!vdef) continue;
      var vc = footprintWorld(vdef, v.rot || 0, v.x, v.y);
      for (var c2 = 0; c2 < vc.length; c2++) occ.add(vc[c2][1] * W + vc[c2][0]);
      insts.push({ uid: v.uid || ('virt_' + vi), itemId: v.itemId, x: v.x, y: v.y, rot: v.rot || 0, cells: vc, core: m53DefCore(vdef), isNew: !!v.isNew });
    }
    if (change && change.addItems) for (var ai = 0; ai < change.addItems.length; ai++) {
      var a = change.addItems[ai]; var adef = ITEM_BY_ID[a.itemId]; if (!adef) continue;
      var ac = footprintWorld(adef, a.rot || 0, a.x, a.y);
      for (var c3 = 0; c3 < ac.length; c3++) occ.add(ac[c3][1] * W + ac[c3][0]);
      insts.push({ uid: a.uid || ('new_' + ai), itemId: a.itemId, x: a.x, y: a.y, rot: a.rot || 0, cells: ac, core: m53DefCore(adef), isNew: true });
    }
    if (change && change.walls) for (var wi = 0; wi < change.walls.length; wi++) {
      var wc = change.walls[wi]; if (wc[0] < 0 || wc[1] < 0 || wc[0] >= W || wc[1] >= H) continue;
      var wix = wc[1] * W + wc[0]; wall[wix] = 1; door[wix] = 0;
    }
    if (change && change.doors) for (var di = 0; di < change.doors.length; di++) {
      var dc = change.doors[di]; if (dc[0] < 0 || dc[1] < 0 || dc[0] >= W || dc[1] >= H) continue;
      var dix = dc[1] * W + dc[0]; wall[dix] = 0; door[dix] = 1;
    }
    if (change && change.unwall) for (var ui = 0; ui < change.unwall.length; ui++) {
      var uc = change.unwall[ui]; if (uc[0] < 0 || uc[1] < 0 || uc[0] >= W || uc[1] >= H) continue;
      var uix = uc[1] * W + uc[0]; wall[uix] = 0; door[uix] = 0;
    }
    var zones = [];
    for (var zi = 0; zi < G.zones.length; zi++) { var z = G.zones[zi]; zones.push({ id: z.id, type: z.type, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, isNew: false }); }
    if (change && change.addZone) zones.push({ id: '__m53new', type: change.addZone.type, x1: change.addZone.x1, y1: change.addZone.y1, x2: change.addZone.x2, y2: change.addZone.y2, isNew: true });
    var ctx = { W: W, H: H, N: N, wall: wall, door: door, occ: occ, insts: insts, zones: zones, reach: null };
    ctx.reach = m53ReachOf(ctx);
    return ctx;
  }

  function m53WalkOf(ctx, x, y) {
    if (x < 0 || y < 0 || x >= ctx.W || y >= ctx.H) return false;
    var i = y * ctx.W + x;
    if (ctx.wall[i] && !ctx.door[i]) return false;
    if (ctx.occ.has(i)) return false;
    return true;
  }

  function m53ReachOf(ctx) {
    var W = ctx.W, H = ctx.H;
    var reach = new Uint8Array(ctx.N);
    var sx = -1, sy = -1;
    var ex = (G.entry && G.entry.x) || 0, ey = (G.entry && G.entry.y) || 0;
    for (var r = 0; r <= 4 && sx < 0; r++) {
      for (var dy = -r; dy <= r && sx < 0; dy++) for (var dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        if (m53WalkOf(ctx, ex + dx, ey + dy)) { sx = ex + dx; sy = ey + dy; break; }
      }
    }
    if (sx < 0) return reach;
    var q = [sy * W + sx]; reach[q[0]] = 1;
    /* M6.3 [P0/P1] 상층(2F+)에서는 1F 입구 좌표(같은 좌표의 상층 잔디)만으로 BFS 하면 계단·엘리베이터로 들어온
       복도·방쪽 도달 영역이 빠져 '복도에 붙은 정상 방'까지 '🚫 문 앞 막힘'으로 막혔다.
       → 현재 층의 사용 가능한 수직 이동(계단·엘리베이터) 접근칸을 시드로 추가해 다층 도달성을 반영한다. */
    try {
      var _M = (typeof window !== 'undefined' && window.__HA_M61__) ? (window.__HA_M61__.__M || null) : null;
      if (_M && _M.ready && (_M.ctx | 0) !== 0) {
        var _trs = _M.transits[_M.ctx | 0] || [];
        for (var _ti = 0; _ti < _trs.length; _ti++) {
          var _tr = _trs[_ti];
          if (!_tr || _tr.ok === false) continue;
          var _acc = _tr.access || [];
          for (var _ai = 0; _ai < _acc.length; _ai++) {
            var _ax = _acc[_ai][0], _ay = _acc[_ai][1];
            if (!m53WalkOf(ctx, _ax, _ay)) continue;
            var _ai2 = _ay * W + _ax;
            if (reach[_ai2]) continue;
            reach[_ai2] = 1; q.push(_ai2);
          }
        }
      }
    } catch (eM53s) {}
    for (var qi = 0; qi < q.length; qi++) {
      var cur = q[qi], cx = cur % W, cy = (cur - cx) / W;
      for (var d = 0; d < 4; d++) {
        var nx = cx + (d === 0 ? 1 : d === 1 ? -1 : 0), ny = cy + (d === 2 ? 1 : d === 3 ? -1 : 0);
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        var ni = ny * W + nx; if (reach[ni]) continue;
        if (!m53WalkOf(ctx, nx, ny)) continue;
        reach[ni] = 1; q.push(ni);
      }
    }
    return reach;
  }

  function m53DoorStats(ctx) {
    var out = [], W = ctx.W, H = ctx.H;
    for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) {
      var i = y * W + x; if (!ctx.door[i]) continue;
      var cnt = 0, total = 0;
      for (var d = 0; d < 4; d++) {
        var nx = x + (d === 0 ? 1 : d === 1 ? -1 : 0), ny = y + (d === 2 ? 1 : d === 3 ? -1 : 0);
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        var ni = ny * W + nx;
        if (ctx.wall[ni] && !ctx.door[ni]) continue;
        if (ctx.occ.has(ni)) continue;
        total++;
        if (ctx.reach[ni]) cnt++;
      }
      out.push({ x: x, y: y, k: x + ',' + y, cnt: cnt, total: total, reach: !!ctx.reach[i] });
    }
    return out;
  }

  function m53ZoneStats(ctx) {
    var W = ctx.W, H = ctx.H, out = [];
    for (var zi = 0; zi < ctx.zones.length; zi++) {
      var z = ctx.zones[zi];
      var openDoors = [], openSeen = {};
      for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) {
        for (var d = 0; d < 4; d++) {
          var nx = x + (d === 0 ? 1 : d === 1 ? -1 : 0), ny = y + (d === 2 ? 1 : d === 3 ? -1 : 0);
          if (nx >= z.x1 && nx <= z.x2 && ny >= z.y1 && ny <= z.y2) continue;
          if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
          var ni = ny * W + nx;
          if (ctx.door[ni] && ctx.reach[ni] && !openSeen[ni]) { openSeen[ni] = 1; openDoors.push(ni); }
        }
      }
      var seen = new Set(), q = [], freeCount = 0, reachFree = 0;
      for (var yy = z.y1; yy <= z.y2; yy++) for (var xx = z.x1; xx <= z.x2; xx++) {
        if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
        var ii = yy * W + xx;
        if ((ctx.wall[ii] && !ctx.door[ii]) || ctx.occ.has(ii)) continue;
        freeCount++;
        if (ctx.reach[ii]) reachFree++;
      }
      for (var oi = 0; oi < openDoors.length; oi++) {
        var di = openDoors[oi], dx = di % W, dy = (di - dx) / W;
        for (var d2 = 0; d2 < 4; d2++) {
          var ax = dx + (d2 === 0 ? 1 : d2 === 1 ? -1 : 0), ay = dy + (d2 === 2 ? 1 : d2 === 3 ? -1 : 0);
          if (ax < z.x1 || ax > z.x2 || ay < z.y1 || ay > z.y2) continue;
          var ai = ay * W + ax;
          if (seen.has(ai)) continue;
          if ((ctx.wall[ai] && !ctx.door[ai]) || ctx.occ.has(ai)) continue;
          seen.add(ai); q.push(ai);
        }
      }
      for (var qi = 0; qi < q.length; qi++) {
        var cur = q[qi], cx = cur % W, cy = (cur - cx) / W;
        for (var d3 = 0; d3 < 4; d3++) {
          var bx = cx + (d3 === 0 ? 1 : d3 === 1 ? -1 : 0), by = cy + (d3 === 2 ? 1 : d3 === 3 ? -1 : 0);
          if (bx < z.x1 || bx > z.x2 || by < z.y1 || by > z.y2) continue;
          var bi = by * W + bx; if (seen.has(bi)) continue;
          if ((ctx.wall[bi] && !ctx.door[bi]) || ctx.occ.has(bi)) continue;
          seen.add(bi); q.push(bi);
        }
      }
      var reachable = openDoors.length > 0;
      var cut = (freeCount === 0) || (seen.size < freeCount);
      out.push({ id: z.id, type: z.type, isNew: z.isNew, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, doors: openDoors.length, freeCount: freeCount, reachFree: reachFree, cut: cut, ok: reachable && !cut, reachable: reachable });
    }
    return out;
  }

  /* 핵심 가구 '사용점': 발자국 4방향 인접 칸 중 걸어서 닿을 수 있는 칸 수 */
  function m53AccessCount(cells, ctx) {
    var W = ctx.W, H = ctx.H, own = {}, cnt = 0, seen = {};
    for (var i = 0; i < cells.length; i++) own[cells[i][1] * W + cells[i][0]] = 1;
    for (var j = 0; j < cells.length; j++) {
      var x = cells[j][0], y = cells[j][1];
      for (var d = 0; d < 4; d++) {
        var nx = x + (d === 0 ? 1 : d === 1 ? -1 : 0), ny = y + (d === 2 ? 1 : d === 3 ? -1 : 0);
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        var ni = ny * W + nx;
        if (own[ni] || seen[ni]) continue;
        seen[ni] = 1;
        if (ctx.wall[ni] && !ctx.door[ni]) continue;
        if (ctx.occ.has(ni)) continue;
        if (ctx.reach[ni]) cnt++;
      }
    }
    return cnt;
  }

  /* 배치 전후 비교 평가: { ok, reason:'door'|'path'|'use', label, toast, ... } */
  function m53Eval(change) {
    try {
      if (typeof G === 'undefined' || !G || !G.tiles) return { ok: true };
      var before = m53Ctx(null);
      var after = m53Ctx(change);
      var i;
      /* ① 문 앞(앞뒤 접근 셀) 봉쇄 */
      var bD = m53DoorStats(before), aD = m53DoorStats(after);
      var bMap = {};
      for (i = 0; i < bD.length; i++) bMap[bD[i].k] = bD[i];
      for (i = 0; i < aD.length; i++) {
        var a = aD[i], b = bMap[a.k];
        var badDoor = false;
        if (!b) badDoor = (a.cnt < 2);                           /* 새로 생긴 문: 양쪽 접근 칸 필요 */
        else badDoor = (a.cnt < b.cnt && a.cnt < 2);             /* 기존 문: 막히거나 더 악화될 때만 */
        if (badDoor) {
          return { ok: false, reason: 'door', label: M53_LABEL.door, toast: M53_TOAST.door,
                   cells: [[a.x, a.y]], door: { x: a.x, y: a.y }, before: b ? b.cnt : null, after: a.cnt };
        }
      }
      /* ② 복도·구역 연결 단절 */
      var bZ = m53ZoneStats(before), aZ = m53ZoneStats(after);
      var bZMap = {};
      for (i = 0; i < bZ.length; i++) bZMap[bZ[i].id] = bZ[i];
      for (i = 0; i < aZ.length; i++) {
        var az = aZ[i], bz = bZMap[az.id] || null;
        var badZ = false;
        if (!bz) badZ = !az.ok;
        else if (bz.ok && !az.ok) badZ = true;
        else if (bz.reachable && az.reachFree === 0 && bz.reachFree > 0) badZ = true;
        if (badZ) {
          return { ok: false, reason: 'path', label: M53_LABEL.path, toast: M53_TOAST.path,
                   zoneId: az.id, zoneType: az.type, rect: [az.x1, az.y1, az.x2, az.y2] };
        }
      }
      /* ③ 핵심 가구 사용점 0개 */
      var bInst = {}, aInst = {};
      for (i = 0; i < before.insts.length; i++) bInst[before.insts[i].uid] = before.insts[i];
      for (i = 0; i < after.insts.length; i++) aInst[after.insts[i].uid] = after.insts[i];
      for (i = 0; i < after.insts.length; i++) {
        var ai2 = after.insts[i];
        if (!ai2.core) continue;
        var bi2 = bInst[ai2.uid] || null;
        if (bi2) {
          var bAcc = m53AccessCount(bi2.cells, before);
          var aAcc = m53AccessCount(ai2.cells, after);
          if (bAcc > 0 && aAcc === 0) {
            return { ok: false, reason: 'use', label: M53_LABEL.use, toast: M53_TOAST.use, cells: ai2.cells, uid: ai2.uid, itemId: ai2.itemId };
          }
        } else if (ai2.isNew && !(change && change.addZone)) {
          /* 새 구역 프리셋(세트)은 구역 자체 연결성(위 ②)으로 검증 — 완성형 세트 배치는 통과 */
          var acc0 = m53AccessCount(ai2.cells, after);
          if (acc0 === 0) {
            return { ok: false, reason: 'use', label: M53_LABEL.use, toast: M53_TOAST.use, cells: ai2.cells, uid: ai2.uid, itemId: ai2.itemId };
          }
        }
      }
      return { ok: true };
    } catch (e) {
      try { window.__HA_M53_ERR__ = String(e && e.stack || e); } catch (e2) {}
      return { ok: true };
    }
  }

  function m53Block(ev, info) {
    try {
      var key = ev.reason === 'door' ? 'blockedDoor' : ev.reason === 'path' ? 'blockedPath' : 'blockedUse';
      m53Stat[key]++;
      m53LastBlock = { reason: ev.reason, label: ev.label, toast: ev.toast, info: info || null, at: m53Ms(), seq: (m53LastBlock ? m53LastBlock.seq + 1 : 1) };
      if (info && info.src === 'wall') m53Stat.blockedWall++;
      if (info && info.src === 'preset') m53Stat.blockedPreset++;
      if (info && info.src === 'move') m53Stat.blockedMove++;
      if (info && info.src === 'rot') m53Stat.blockedRot++;
      if (info && info.src === 'upgrade') m53Stat.blockedUpgrade++;
      if (typeof showToast === 'function') showToast('🚫 ' + ev.toast);
    } catch (e0) {}
    return ev;
  }

  /* ================================================================
   * 2) 배치 진입점 래핑 — tryPlaceItem · 벽 · 프리셋 · 업그레이드 · 이동 · 회전
   * ================================================================ */
  function m53ItemPrecheckOk(itemId, ox, oy, rot) {
    var def = ITEM_BY_ID[itemId]; if (!def || !G) return false;
    if (def.unlockStage > cityStage()) return false;
    var fp = footprintWorld(def, rot || 0, ox, oy);
    for (var i = 0; i < fp.length; i++) {
      var c = fp[i];
      if (!inBounds(c[0], c[1])) return false;
      var t = G.tiles[c[1]][c[0]];
      if (t.wall || t.door) return false;
      if (t.floor === 'road') return false;
      if (INST_AT.has(key2(c[0], c[1]))) return false;
    }
    var zone = zoneAt(ox, oy);
    if (def.allowedZones[0] !== '*') { if (!zone || def.allowedZones.indexOf(zone.type) === -1) return false; }
    if (G.cash < def.price) return false;
    return true;
  }

  try {
    var __m53TryPlaceItem = tryPlaceItem;
    tryPlaceItem = function (itemId, ox, oy, rot) {
      try {
        var def = ITEM_BY_ID[itemId];
        if (def && m53ItemPrecheckOk(itemId, ox, oy, rot)) {
          var z = zoneAt(ox, oy);
          if (z && z.type === 'room' && def.tier > m53RoomGrade(z)) {
            m53GradeBlock(z, def, ox, oy);
            return null;
          }
          var r = m53Eval({ addItems: [{ itemId: itemId, x: ox, y: oy, rot: rot || 0, uid: '__m53new' }] });
          if (!r.ok) { m53Block(r, { itemId: itemId, x: ox, y: oy, rot: rot || 0, src: 'place' }); return null; }
        }
      } catch (e0) {}
      return __m53TryPlaceItem.apply(this, arguments);
    };
  } catch (eTP53) {}

  try {
    var __m53PaintTile = paintTile;
    paintTile = function (tx, ty, kind) {
      try {
        if (kind === 'wall' && typeof G !== 'undefined' && G && m53InB(tx, ty)) {
          var t = G.tiles[ty][tx];
          if (!t.wall && !t.door && !INST_AT.has(key2(tx, ty)) && t.floor !== 'road' && G.cash >= WALL_COST) {
            var r = m53Eval({ walls: [[tx, ty]] });
            if (!r.ok) { m53Block(r, { kind: 'wall', x: tx, y: ty, src: 'wall' }); return false; }
          }
        }
      } catch (e0) {}
      return __m53PaintTile.apply(this, arguments);
    };
  } catch (ePT53) {}

  /* 프리셋(세트) 설치 한 덩어리를 임시 맵에 동시에 적용해 평가 */
  function m53PresetChange(q, rect, zoneType) {
    var ch = { walls: [], doors: [], addItems: [], addZone: { type: zoneType, x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2 } };
    var i;
    for (i = 0; i < (q.newWalls || []).length; i++) ch.walls.push([q.newWalls[i][0], q.newWalls[i][1]]);
    if (q.door) ch.doors.push([q.door.x, q.door.y]);
    for (i = 0; i < (q.items || []).length; i++) {
      var it = q.items[i];
      ch.addItems.push({ itemId: it.id, x: it.x, y: it.y, rot: it.rot || 0, uid: 'pnew_' + i });
    }
    return ch;
  }

  try {
    var __m53PresetQuote = m43PresetQuote;
    m43PresetQuote = function (p, rect) {
      var q = __m53PresetQuote.apply(this, arguments);
      try {
        if (q && q.ok && p && rect && !q.pathBlock) {
          var ev = m53Eval(m53PresetChange(q, rect, p.zone));
          if (!ev.ok) {
            q.pathBlock = ev;
            q.ok = false;
            q.reason = '🚫 ' + ev.label;
            if (ev.reason === 'path' && ev.zoneId === '__m53new') { /* 새 구역 자체가 끊김 */ }
          }
        }
      } catch (e0) {}
      return q;
    };
  } catch (ePQ53) {}

  try {
    var __m53PresetGhost = m43PresetGhost;
    m43PresetGhost = function () {
      try {
        var ps = m43Preset;
        if (ps && ps.quote && ps.quote.pathBlock && ps.rect) {
          var pb = ps.quote.pathBlock, pp = ps.preset;
          var cells = m43RectCells(ps.rect);
          m53LastGhost = { ok: false, reason: pb.reason, label: pb.label, cells: cells, preset: pp ? pp.key : null, at: m53Ms() };
          m43SetGhost({ show: true, ok: false, kind: 'preset', cells: cells,
            label: '🚫 ' + pb.label + ' · ' + (pp ? (pp.emoji + ' ' + pp.name + ' ' + pp.w + '×' + pp.h) : '') });
          return;
        }
      } catch (e0) {}
      return __m53PresetGhost.apply(this, arguments);
    };
  } catch (ePG53) {}

  try {
    var __m53ApplyPreset = m43ApplyPreset;
    m43ApplyPreset = function (p, rect) {
      try {
        if (typeof G !== 'undefined' && G && p && rect) {
          var q = m43PresetQuote(p, rect);
          if (q && q.pathBlock) {
            m53Block(q.pathBlock, { src: 'preset', preset: p.key, rect: [rect.x1, rect.y1, rect.x2, rect.y2] });
            return null;
          }
        }
      } catch (e0) {}
      return __m53ApplyPreset.apply(this, arguments);
    };
  } catch (eAP53) {}

  /* 업그레이드: 실제로 방 등급이 오르는 침대 계보는 허용 (한 계단 위까지), 그 외 상위 등급 점프는 차단 */
  try {
    var __m53UpgradeInst = m34UpgradeInst;
    m34UpgradeInst = function (inst) {
      try {
        if (inst && typeof G !== 'undefined' && G) {
          var info = null; try { info = m34UpgradeInfo(inst); } catch (eI) {}
          if (info && info.next) {
            var z = zoneAt(inst.x, inst.y);
            if (z && z.type === 'room') {
              var g = m53RoomGrade(z);
              if (info.next.tier > g + 1) {
                m53Stat.blockedGrade++;
                m53LastBlock = { reason: 'grade', label: '객실 ' + info.next.tier + '★부터', info: { src: 'upgrade', uid: inst.uid, room: g, need: info.next.tier }, at: m53Ms() };
                m53GradeToast(z, info.next);
                return null;
              }
              if (m53CanFitNext(inst, info.next)) {
                var ch = { removeUid: inst.uid, addItems: [{ itemId: info.next.id, x: inst.x, y: inst.y, rot: inst.rot || 0, uid: inst.uid }] };
                var ev = m53Eval(ch);
                if (!ev.ok) { m53Block(ev, { src: 'upgrade', uid: inst.uid }); return null; }
              }
            } else {
              var ev2 = m53Eval({ removeUid: inst.uid, addItems: [{ itemId: info.next.id, x: inst.x, y: inst.y, rot: inst.rot || 0, uid: inst.uid }] });
              if (!ev2.ok) { m53Block(ev2, { src: 'upgrade', uid: inst.uid }); return null; }
            }
          }
        }
      } catch (e0) {}
      return __m53UpgradeInst.apply(this, arguments);
    };
  } catch (eUP53) {}
  function m53CanFitNext(inst, nextDef) {
    try {
      var cells = footprintWorld(nextDef, inst.rot || 0, inst.x, inst.y);
      var z = zoneAt(inst.x, inst.y);
      for (var i = 0; i < cells.length; i++) {
        var c = cells[i];
        if (!inBounds(c[0], c[1])) return false;
        var t = G.tiles[c[1]][c[0]];
        if (t.wall || t.door || t.floor === 'road') return false;
        var uidHere = INST_AT.get(key2(c[0], c[1]));
        if (uidHere && uidHere !== inst.uid) return false;
        if (z && zoneAt(c[0], c[1]) !== z) return false;
      }
      return true;
    } catch (e) { return false; }
  }

  /* 가구 옮기기(2갈래 바): m52MoveItem 은 이동 중 인스턴스를 G.instances 에서 잠시 뺀다 */
  try {
    var __m53MoveValid = m52MoveValid;
    m52MoveValid = function (mv, tx, ty) {
      var why = __m53MoveValid.apply(this, arguments);
      if (why) return why;
      try {
        if (mv && mv.def && typeof G !== 'undefined' && G) {
          var r = m53Eval({ virtual: [{ itemId: mv.def.id, x: tx, y: ty, rot: mv.rot || 0, uid: 'mv53' }] });
          if (!r.ok) {
            m53Stat.blockedMove++; m53LastBlock = { reason: r.reason, label: r.label, info: { src: 'move' }, at: m53Ms(), seq: (m53LastBlock ? m53LastBlock.seq + 1 : 1) };
            return '🚫 ' + r.toast;
          }
        }
      } catch (e0) {}
      return '';
    };
  } catch (eMV53) {}

  try {
    var __m53ItemRotate = m52ItemRotate;
    m52ItemRotate = function () {
      try {
        var sel = (typeof selected !== 'undefined') ? selected : null;
        var inst = (sel && sel.kind === 'inst') ? instByUid(sel.id) : null;
        if (inst) {
          var def = ITEM_BY_ID[inst.itemId];
          if (def && (def.rotatable || def.placement === 'floor')) {
            /* 회전 후보 중 동선을 막지 않는 첫 각도가 있으면 그 각도로 바로 회전 */
            for (var r = 1; r <= 3; r++) {
              var nr = ((inst.rot || 0) + r) % 4;
              var fp = footprintWorld(def, nr, inst.x, inst.y); var ok = true;
              for (var i = 0; i < fp.length; i++) {
                var c = fp[i];
                if (!inBounds(c[0], c[1])) { ok = false; break; }
                var t = G.tiles[c[1]][c[0]];
                if (t.wall || t.door || t.floor === 'road') { ok = false; break; }
                var uidHere = INST_AT.get(key2(c[0], c[1]));
                if (uidHere && uidHere !== inst.uid) { ok = false; break; }
              }
              if (!ok) continue;
              var ev = m53Eval({ removeUid: inst.uid, addItems: [{ itemId: inst.itemId, x: inst.x, y: inst.y, rot: nr, uid: inst.uid }] });
              if (!ev.ok) { m53Block(ev, { src: 'rot', uid: inst.uid }); showToast('🚫 ' + ev.toast); return false; }
              /* 첫 유효 각도에서 정지 (기존 m52 동작과 동일: 1칸씩 회전) */
              break;
            }
          }
        }
      } catch (e0) {}
      return __m53ItemRotate.apply(this, arguments);
    };
  } catch (eRT53) {}

  /* 가구 목록/미리보기용 동선·등급 검사 */
  var m53PrevCache = { sig: '', out: null };
  function m53PreviewCheck(itemId, rot, x, y) {
    try {
      var def = ITEM_BY_ID[itemId]; if (!def || typeof G === 'undefined' || !G) return { ok: true };
      var sig = [itemId, rot || 0, x, y, G.repRev || 0, G.instances.length, G.zones.length, G.cash >= def.price ? 1 : 0].join('|');
      if (m53PrevCache.sig === sig && m53PrevCache.out) return m53PrevCache.out;
      var out = { ok: true };
      if (m53ItemPrecheckOk(itemId, x, y, rot)) {
        var z = zoneAt(x, y);
        if (z && z.type === 'room' && def.tier > m53RoomGrade(z)) {
          out = { ok: false, reason: 'grade', label: '🔒 객실 ' + def.tier + '★부터', tier: def.tier, zoneId: z.id };
        } else {
          var r = m53Eval({ addItems: [{ itemId: itemId, x: x, y: y, rot: rot || 0, uid: '__m53prev' }] });
          if (!r.ok) out = { ok: false, reason: r.reason, label: '🚫 ' + r.label, toast: r.toast, cells: r.cells || null };
        }
      }
      m53PrevCache = { sig: sig, out: out };
      m53Stat.previews++;
      if (!out.ok) m53LastGhost = { ok: false, reason: out.reason, label: out.label, cells: out.cells || null, at: m53Ms() };
      return out;
    } catch (e) { return { ok: true }; }
  }

  /* M4.3 가구 미리보기 고스트(m43UpdateItemGhost)에도 빨간 고스트 + 🚫/🔒 라벨 적용 */
  try {
    var __m53UpdateItemGhost = m43UpdateItemGhost;
    m43UpdateItemGhost = function (tx, ty) {
      __m53UpdateItemGhost.apply(this, arguments);
      try {
        if (typeof tool !== 'undefined' && tool.indexOf('item:') === 0 && !m43Preset && tx !== null && tx !== undefined) {
          var g = window.__M43_GHOST__;
          if (g && g.show && g.ok && g.item) {
            var pc = m53PreviewCheck(g.item.id, g.item.rot || 0, g.item.x, g.item.y);
            if (pc && !pc.ok) {
              var d = ITEM_BY_ID[g.item.id];
              var lbl = pc.label + ' · ' + (d ? d.name : '');
              m43SetGhost({ show: true, ok: false, kind: 'item', cells: g.cells, label: lbl, item: g.item, m53: pc.reason });
              m53LastGhost = { ok: false, reason: pc.reason, label: pc.label, cells: g.cells, at: m53Ms() };
            }
          }
        }
      } catch (e0) {}
    };
  } catch (eUG53) {}

  /* ================================================================
   * 3) 객실 등급(★)별 가구 설치 제한
   *    - 객실 내 가구는 현재 객실 등급 이하만 신규 배치 (1★→1★ … 5★→1~5★)
   *    - 기존 저장값에 이미 놓인 고등급 가구는 그대로 유지 (강제 철거 0)
   *    - 공용 구역(로비·복도·식당 등)은 기존 규칙 유지
   * ================================================================ */
  function m53RoomGrade(zone) { return Math.max(1, Math.min(5, (zone && zone.grade) || 1)); }
  var m53GradeHint = null;

  function m53EnsureGradeDom() {
    try {
      if (document.getElementById('m53GradeLock')) return;
      var vp = document.getElementById('viewport'); if (!vp) return;
      var b = document.createElement('button');
      b.id = 'm53GradeLock'; b.type = 'button'; b.className = 'm53-gradelock-btn'; b.hidden = true;
      b.setAttribute('data-m53', 'upgrade');
      b.textContent = '⬆️ 방 업그레이드';
      vp.appendChild(b);
      b.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
        try { if (m53GradeHint) m53RunRoomUpgrade(m53GradeHint.zoneId); } catch (e1) {}
      });
    } catch (e) {}
  }
  function m53ShowGradeShortcut(zoneId) {
    try {
      m53EnsureGradeDom();
      var b = document.getElementById('m53GradeLock'); if (!b) return;
      m53GradeHint = { zoneId: zoneId, until: m53Ms() + 4500, shownAt: m53Ms() };
      b.hidden = false; b.classList.add('show');
      m53PositionGradeShortcut();
    } catch (e) {}
  }
  /* 다른 위젯과 겹치지 않게: ① 하단 위젯 위로 쌓기 → ② 안 되면 좌상단 → ③ 둘 다 막히면 숨김 */
  function m53GradeObstacles() {
    var out = [], ids = ['toast', 'guidePill', 'm34CtxBar', 'hireHint', 'inspectPanel', 'm46Bubble', 'm43Bar', 'm52SetBar', 'alertStrip', 'm62Hud'];
    for (var i = 0; i < ids.length; i++) {
      var el = document.getElementById(ids[i]); if (!el || el.hidden) continue;
      var cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity || '1') === 0) continue;
      if (ids[i] === 'toast' && !(el.classList && el.classList.contains('show'))) continue;
      if (ids[i] === 'guidePill' && !(el.classList && el.classList.contains('show'))) continue;
      if (ids[i] === 'hireHint' && !(el.classList && el.classList.contains('show'))) continue;
      if (ids[i] === 'm46Bubble' && el.hidden) continue;
      var r = el.getBoundingClientRect();
      if (r.width < 2 || r.height < 2) continue;
      out.push({ id: ids[i], x0: r.left, y0: r.top, x1: r.right, y1: r.bottom });
    }
    try {
      var st = document.querySelector('.side-tools');
      if (st) { var sr = st.getBoundingClientRect(); if (sr.width > 2) out.push({ id: 'sideTools', x0: sr.left - 2, y0: sr.top, x1: sr.right, y1: sr.bottom }); }
    } catch (e0) {}
    return out;
  }
  function m53RectHitsAny(r, obs) {
    for (var i = 0; i < obs.length; i++) {
      var o = obs[i];
      if (r.x1 - 2 <= o.x0 || r.x0 + 2 >= o.x1 || r.y1 - 2 <= o.y0 || r.y0 + 2 >= o.y1) continue;
      return o.id;
    }
    return null;
  }
  function m53PositionGradeShortcut() {
    try {
      var b = document.getElementById('m53GradeLock'); if (!b || b.hidden) return;
      var sbg = document.getElementById('itemSheetBg');
      if (sbg && !sbg.hidden) { b.hidden = true; b.classList.remove('show'); return; }
      var vp = document.getElementById('viewport'); if (!vp) return;
      var vr = vp.getBoundingClientRect();
      var obs = m53GradeObstacles();
      if (!m53GradeHint) return;
      if (m53GradeHint.w === undefined) { b.style.left = '50%'; b.style.bottom = '10px'; b.style.top = ''; b.style.transform = 'translateX(-50%)'; m53GradeHint.w = Math.ceil(b.getBoundingClientRect().width); m53GradeHint.h = Math.ceil(b.getBoundingClientRect().height); }
      var bw = m53GradeHint.w || 130, bh = m53GradeHint.h || 38;
      /* 후보 위치들 (하단 가운데 스택 → 좌상단 → 좌측/가운데 상단 스캔) */
      var cands = [{ a: 'c', b: 10 }, { a: 'c', b: 4 }];
      var i, o;
      for (i = 0; i < obs.length; i++) { o = obs[i]; if (o.x1 < vr.left + vr.width / 2 - bw / 2 - 4 || o.x0 > vr.left + vr.width / 2 + bw / 2 + 4) continue; var cb = (vr.bottom - o.y0) + 6; if (cb + bh <= vr.height) cands.push({ a: 'c', b: cb }); }
      cands.sort(function (x, y) { return (x.b || 0) - (y.b || 0); });
      cands.push({ a: 'l', t: 8 });
      for (var ty = 8; ty + bh + 2 <= vr.height; ty += 44) { cands.push({ a: 'l', t: ty }); cands.push({ a: 'c', t: ty }); }
      var picked = null;
      for (i = 0; i < cands.length; i++) {
        var cd = cands[i];
        if (cd.a === 'c') { b.style.left = '50%'; b.style.transform = 'translateX(-50%)'; var cxm = vr.left + vr.width / 2; var qx0 = cxm - bw / 2, qx1 = cxm + bw / 2; }
        else { b.style.left = '8px'; b.style.transform = 'none'; var qx0b = vr.left + 8, qx1b = qx0b + bw; }
        var qy0, qy1;
        if (cd.b !== undefined) { b.style.top = ''; b.style.bottom = cd.b + 'px'; qy1 = vr.bottom - cd.b; qy0 = qy1 - bh; }
        else { b.style.bottom = 'auto'; b.style.top = cd.t + 'px'; qy0 = vr.top + cd.t; qy1 = qy0 + bh; }
        var rx0 = cd.a === 'c' ? qx0 : qx0b, rx1 = cd.a === 'c' ? qx1 : qx1b;
        if (rx0 < vr.left || rx1 > vr.right || qy0 < vr.top - 0.5 || qy1 > vr.bottom + 0.5) continue;
        if (m53RectHitsAny({ x0: rx0, y0: qy0, x1: rx1, y1: qy1 }, obs)) continue;
        picked = cd; break;
      }
      if (picked) { m53GradeHint.pos = (picked.a + (picked.b !== undefined ? ('b' + picked.b) : ('t' + picked.t))); return; }
      b.hidden = true; b.classList.remove('show'); m53GradeHint = null;
    } catch (e) {}
  }
  function m53HideGradeShortcut() {
    try { m53GradeHint = null; var b = document.getElementById('m53GradeLock'); if (b) { b.hidden = true; b.classList.remove('show'); } } catch (e) {}
  }
  function m53GradeToast(z, def) {
    try {
      var need = (def && def.tier) || 1;
      var msg = '🔒 객실 ' + need + '★부터 놓을 수 있어요! 방을 먼저 업그레이드해 주세요';
      showToast(msg);
      var sbg = document.getElementById('itemSheetBg');
      var sheetOpen = !!(sbg && !sbg.hidden);
      var sh = document.getElementById('m53SheetHint');
      if (sheetOpen && sh) {
        sh.innerHTML = m53Esc(msg) + ' <button type="button" id="m53SheetUpBtn" class="m53-hint-btn">⬆️ 방 업그레이드</button>';
        var sb = sh.querySelector('#m53SheetUpBtn');
        if (sb) sb.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
          m53RunRoomUpgrade(z.id);
          try { m33RenderSheet(); } catch (e1) {}
        });
        m53HideGradeShortcut();
      } else {
        m53ShowGradeShortcut(z.id);
      }
    } catch (e) {}
  }
  function m53GradeBlock(z, def, ox, oy) {
    m53Stat.blockedGrade++;
    m53LastBlock = { reason: 'grade', label: '객실 ' + def.tier + '★부터', info: { itemId: def.id, zoneId: z.id, x: ox, y: oy, room: m53RoomGrade(z), need: def.tier, src: 'place' }, at: m53Ms(), seq: (m53LastBlock ? m53LastBlock.seq + 1 : 1) };
    m53GradeToast(z, def);
  }
  /* ⬆️ 방 업그레이드 바로가기: 그 방의 침대를 다음 ★로 (차액만 결제 — 기존 업그레이드 파이프라인 재사용) */
  function m53RunRoomUpgrade(zoneId) {
    try {
      var z = zoneById(zoneId); if (!z) return null;
      var bed = null;
      for (var i = 0; i < G.instances.length; i++) {
        var it = G.instances[i];
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        if (typeof m34SlotOfItem === 'function' && m34SlotOfItem(it.itemId) !== 'bed') continue;
        var d = ITEM_BY_ID[it.itemId]; if (!d || d.zoneTags.indexOf('bed') === -1) continue;
        if (!bed || d.tier < ITEM_BY_ID[bed.itemId].tier) bed = it;
      }
      if (!bed) { try { selected = { kind: 'zone', id: z.id }; updateInspector(); } catch (e1) {} showToast('🛏️ 이 객실엔 업그레이드할 침대가 없어요 — 침대를 먼저 놓아주세요'); return null; }
      try { selected = { kind: 'inst', id: bed.uid }; updateInspector(); } catch (e2) {}
      var up = m34UpgradeInst(bed);
      if (up) { try { updateHud(); renderStrip(); } catch (e3) {} m53HideGradeShortcut(); }
      return up || null;
    } catch (e) { return null; }
  }
  function m53SelectedRoom() {
    try {
      if (typeof selected !== 'undefined' && selected && selected.kind === 'zone') {
        var z = zoneById(selected.id); if (z && z.type === 'room') return z;
      }
    } catch (e) {}
    return null;
  }
  function m53DecorateItemCards(root, sel) {
    try {
      if (!root) return;
      var z = m53SelectedRoom();
      var cards = root.querySelectorAll(sel);
      for (var i = 0; i < cards.length; i++) {
        var card = cards[i];
        var id = String(card.getAttribute('data-tool') || '').slice(5);
        var d = ITEM_BY_ID[id]; if (!d) continue;
        var lock = !!(z && d.allowedZones && d.allowedZones[0] !== '*' && d.allowedZones.indexOf('room') !== -1 && d.tier > m53RoomGrade(z));
        if (lock) {
          card.classList.add('locked', 'm53-gradelock'); card.setAttribute('data-m53grade', String(d.tier));
          var meta = card.querySelector('.sc-meta, .tool-meta');
          if (meta) meta.textContent = '🔒 객실 ' + d.tier + '★부터';
          var cost = card.querySelector('.sc-cost, .tool-cost');
          if (cost && cost.textContent.indexOf('🔒') === -1) cost.textContent = '🔒 ' + cost.textContent;
        }
      }
      var host = root.id === 'itemSheetGrid' ? root.parentNode : null;
      if (host) {
        var old = document.getElementById('m53SheetHint');
        if (old && old.parentNode) old.parentNode.removeChild(old);
        if (z) {
          var hint = document.createElement('div');
          hint.id = 'm53SheetHint'; hint.className = 'm53-sheet-hint';
          hint.textContent = '🏠 ' + z.name + ' · ' + m53RoomGrade(z) + '★ — ' + m53RoomGrade(z) + '★ 이하 가구만 놓을 수 있어요 (상위 등급은 🔒)';
          var head = host.querySelector('.sheet-head');
          if (head && head.parentNode) head.parentNode.insertBefore(hint, head.nextSibling);
        }
      }
    } catch (e) {}
  }
  try {
    var __m53RenderSheet = m33RenderSheet;
    m33RenderSheet = function () {
      var r = __m53RenderSheet.apply(this, arguments);
      try { m53DecorateItemCards(document.getElementById('itemSheetGrid'), '.sheet-card[data-tool^="item:"]'); } catch (e0) {}
      return r;
    };
  } catch (eRS53) {}
  try {
    var __m53RenderStrip = renderStrip;
    renderStrip = function () {
      var r = __m53RenderStrip.apply(this, arguments);
      try { m53DecorateItemCards(document.getElementById('toolStrip'), '.tool-card[data-tool^="item:"]'); } catch (e0) {}
      try { m53HideGradeShortcutIfNoRoomLock(); } catch (e1) {}
      return r;
    };
  } catch (eRST53) {}
  function m53HideGradeShortcutIfNoRoomLock() { /* 선택이 바뀌어도 힌트는 시간 만료까지 유지 (탭 직후 다시 누를 수 있게) */ }

  try {
    var __m53HandleToolClick = handleToolClick;
    handleToolClick = function (id) {
      try {
        if (id && String(id).indexOf('item:') === 0) {
          var d = ITEM_BY_ID[String(id).slice(5)];
          var z = m53SelectedRoom();
          if (d && z && d.allowedZones[0] !== '*' && d.allowedZones.indexOf('room') !== -1 && d.tier > m53RoomGrade(z)) {
            m53GradeBlock(z, d, null, null);
            return;
          }
        }
      } catch (e0) {}
      return __m53HandleToolClick.apply(this, arguments);
    };
  } catch (eHT53) {}

  /* ================================================================
   * 4) 우측 사이드 툴바 '땅 확장' 바로가기 버튼
   * ================================================================ */
  var m53ExpandInstalled = false;
  function m53InstallExpandBtn() {
    try {
      var st = document.querySelector('.side-tools'); if (!st) return false;
      if (document.getElementById('m53ExpandBtn')) return true;
      var b = document.createElement('button');
      b.id = 'm53ExpandBtn'; b.type = 'button'; b.className = 'icon-btn cam m53-expand';
      b.title = '땅 확장'; b.setAttribute('aria-label', '땅 확장'); b.setAttribute('data-m53', 'expand');
      b.textContent = '🗺️';
      var ref = document.getElementById('inspectToggle');
      if (ref && ref.parentNode === st) st.insertBefore(b, ref); else st.appendChild(b);
      b.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
        m53OpenExpand();
      });
      try { if (window.__HA_M42__ && window.__HA_M42__.layout) window.__HA_M42__.layout(); } catch (eL) {}
      try { if (m42Schedule) m42Schedule(); } catch (eL2) {}
      return true;
    } catch (e) { return false; }
  }
  function m53OpenExpand() {
    try {
      if (typeof openExpandModal === 'function') { openExpandModal(); return true; }
      var eb = document.getElementById('expandBtn'); if (eb) { eb.click(); return true; }
    } catch (e) {}
    return false;
  }

  /* ================================================================
   * 5) 첫 손님 컷신 → 욕구 말풍선 → 몽실 → 설치 → 실제 이용 튜토리얼
   *    GPT #394 3줄 안전 규칙:
   *      1) 단일 상태기계 enter → desire → mongsil → install → watch → use → done
   *         컷신 시간은 실제 초(performance.now) 고정 — 시뮬레이션 배속(1x/2x/3x)과 분리
   *         스킵은 현재 연출만 종료(설치/확인 단계 스킵 금지), 연타 1회 처리
   *      2) 임시 손님 고정 ID = 호텔(slot) + 버전(m53) + 단계(n) → 재사용·중복 0
   *      3) 설치·보상은 기존 원자적 거래(paidTxId) 경로 그대로 — 컷신만 재생 시 지급 0회
   * ================================================================ */
  var M53_SCRIPTS = {
    welcome:    { n: 1, key: 'welcome',    badge: '🛏️ 1/5 · 첫 손님',       guest: '푹 쉴 방이 필요해요… 🛏',          mongsil: '첫 객실부터 만들어 드릴까요?' },
    room:       { n: 1, key: 'room',       badge: '🛏️ 1/5 · 객실 세트',    guest: '푹 쉴 방이 필요해요… 🛏',          mongsil: '첫 객실부터 만들어 드릴까요?' },
    upgrade:    { n: 2, key: 'upgrade',    badge: '⬆️ 2/5 · 업그레이드',   guest: '방이 더 포근하면 좋겠어요…',       mongsil: '가구 업그레이드로 바꿔볼까요?' },
    corridor:   { n: 3, key: 'corridor',   badge: '🚪 3/5 · 복도 확장',    guest: '길이 좁아 지나가기 힘들어요…',     mongsil: '복도를 넓혀 길을 터드릴까요?' },
    restaurant: { n: 4, key: 'restaurant', badge: '🍽️ 4/5 · 레스토랑',     guest: '배고파요, 맛있는 거 먹고 싶어요…', mongsil: '레스토랑을 열어 대접할까요?' },
    done:       { n: 5, key: 'done',       badge: '🎉 5/5 · 1층 완성',    guest: '여기서 푹 쉬고 또 오고 싶어요!',   mongsil: '1층 완성! 손님 맞을 준비 끝!' }
  };
  /* 실제 초(real-time) 고정 — 배속과 무관 */
  var M53_CUT_DUR = { enter: 1500, desire: 1600, watch: 3000, use: 1800, mongsilMin: 260 };
  var M53_CUT_KEY = 'ha_m53_cut';
  var m53Cut = { on: false, state: 'idle', stepKey: null, n: 0, t0: 0, stateT0: 0, guestId: null, lockUntil: 0, taps: 0, autoZoneId: null, watchUntil: 0, useKind: null, skipped: 0, startAt: 0 };
  var m53CutDom = null;
  var m53CutLastCheck = 0;
  var m53CutLastTapAt = 0;
  var m53Seeded = {};

  function m53SlotId() {
    try {
      var M = window.__HA_M34__;
      if (M && M.activeSlot) { var s = M.activeSlot(); if (s && s.id) return String(s.id).replace(/[^a-zA-Z0-9_]/g, ''); }
    } catch (e) {}
    return 'default';
  }
  function m53CutStore() { try { var raw = localStorage.getItem(M53_CUT_KEY); var o = raw ? JSON.parse(raw) : null; return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; } }
  function m53CutWriteStore(o) { try { localStorage.setItem(M53_CUT_KEY, JSON.stringify(o)); return true; } catch (e) { return false; } }
  function m53CutSlotRec(create) {
    var slot = m53SlotId(); var st = m53CutStore();
    var rec = st[slot];
    if (!rec || typeof rec !== 'object') {
      if (!create) return null;
      rec = { v: 1, seen: {}, conv: {}, updatedAt: Date.now() };
      st[slot] = rec;
    }
    if (!rec.seen || typeof rec.seen !== 'object') rec.seen = {};
    if (!rec.conv || typeof rec.conv !== 'object') rec.conv = {};
    return { rec: rec, store: st, slot: slot };
  }
  function m53CutSeen(n) {
    try {
      if (m53Seeded[m53SlotId()]) return true;
      var r = m53CutSlotRec(false); if (!r) return false;
      return !!r.rec.seen[String(n)];
    } catch (e) { return false; }
  }
  function m53CutMarkSeen(n) {
    try { var r = m53CutSlotRec(true); r.rec.seen[String(n)] = Date.now(); r.rec.updatedAt = Date.now(); m53CutWriteStore(r.store); } catch (e) {}
  }
  function m53CutResetSlot() {
    try {
      var slot = m53SlotId(); var st = m53CutStore();
      delete st[slot]; m53CutWriteStore(st); delete m53Seeded[slot];
    } catch (e) {}
    try { if (m53Cut.on) m53CutStop(true); } catch (e1) {}
  }
  /* 기존 저장(이미 튜토리얼 완료된 호텔)은 컷신을 새로 띄우지 않는다 (저장값·기존 사용자 영향 0) */
  function m53CutInitForCurrentSave() {
    try {
      if (typeof G === 'undefined' || !G) return;
      var slot = m53SlotId();
      if (m53CutSlotRec(false)) return;
      if (G.tutDone) m53Seeded[slot] = true;   /* 기존 호텔: 메모리에서만 시드(저장값에 키 추가 안 함) */
    } catch (e) {}
  }
  try { m53CutInitForCurrentSave(); } catch (eI53) {}

  function m53CutStepKey() {
    try {
      if (typeof G === 'undefined' || !G || G.startMode !== 'goshiwon') return null;
      try { if (typeof m34IntroOpen !== 'undefined' && m34IntroOpen) return null; } catch (eI0) {}
      try { var ie0 = document.getElementById('m34Intro'); if (ie0 && !ie0.hidden) return null; } catch (eI1) {}
      try { var op0 = document.getElementById('m49Opening'); if (op0 && !op0.hidden) return null; } catch (eI2) {}
      try { var mb0 = document.getElementById('modalBg'); if (mb0 && mb0.classList && mb0.classList.contains('show')) return null; } catch (eI3) {}
      var st = m46State();
      if (st.skipped) return null;
      var info = null; try { info = m46StepInfo(); } catch (e0) {}
      if (info && info.key && info.key !== 'done' && M53_SCRIPTS[info.key]) {
        var n = M53_SCRIPTS[info.key].n;
        if (!m53CutSeen(n)) return info.key;
      }
      if (G.tutDone && st.done && !m53CutSeen(5)) return 'done';
      return null;
    } catch (e) { return null; }
  }
  function m53CutStepNow() { try { var i = m46StepInfo(); return i ? i.key : null; } catch (e) { return null; } }
  function m53CutStepDone(stepKey) {
    try {
      if (stepKey === 'done') return true;
      var info = null; try { info = m46StepInfo(); } catch (e0) {}
      if (!info) return !!G.tutDone;
      if (info.key !== stepKey) return true;
      if (stepKey === 'welcome' && (G.stats.checkins || 0) >= 1) return true;
      if (stepKey === 'upgrade' && m46State().upgraded) return true;
      return false;
    } catch (e) { return false; }
  }
  function m53CutGuestId(n) { return 'c53_' + m53SlotId() + '_m53_' + n; }
  function m53CutGuest() {
    try {
      if (!m53Cut.guestId || !G || !G.guests) return null;
      for (var i = 0; i < G.guests.length; i++) if (G.guests[i] && G.guests[i].id === m53Cut.guestId) return G.guests[i];
    } catch (e) {}
    return null;
  }
  function m53CutEnsureGuest(n) {
    var id = m53CutGuestId(n);
    var g = null;
    for (var i = 0; i < G.guests.length; i++) if (G.guests[i] && G.guests[i].id === id) { g = G.guests[i]; break; }
    if (g) return g;
    /* 같은 단계의 다른 임시 손님이 남아 있으면 새로 만들지 않고 재사용 (중복 0) */
    for (var j = 0; j < G.guests.length; j++) {
      if (G.guests[j] && String(G.guests[j].id).indexOf('c53_') === 0 && G.guests[j].m53n === n) { G.guests[j].id = id; g = G.guests[j]; break; }
    }
    if (g) return g;
    var kind = null;
    try { if (typeof GUEST_ROSTER !== 'undefined' && GUEST_ROSTER.length) kind = GUEST_ROSTER[0]; } catch (e0) {}
    if (!kind) kind = { id: 0, name: '손님', tier: 1, isCritic: false, ar: { arch: 'tourist' } };
    var gx = (G.entry && G.entry.x) || 1, gy = (G.entry && G.entry.y) || 1;
    g = { id: id, kindId: kind.id, kind: kind, x: gx, y: gy, path: [], state: 'enter', timer: 0,
      waitSec: 0, patience: 99, satisfaction: 82, paid: 0, roomUid: null, zoneId: null, stayZoneId: null,
      roomTier: 1, comfort: 0, cleanAtCheckout: 100, serviceUid: null, serviceZoneId: null, serviceType: null,
      triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false,
      bubble: '', bubbleT: 0, isGuest: true, m53cut: true, m53n: n, dir: 2 };
    G.guests.push(g);
    return g;
  }

  function m53CutBuildDom() {
    try {
      if (m53CutDom && m53CutDom.parentNode) return m53CutDom;
      var vp = document.getElementById('viewport'); if (!vp) return null;
      var d = document.createElement('div');
      d.id = 'm53Cut'; d.className = 'm53-cut'; d.hidden = true;
      d.innerHTML =
        '<div class="m53-cut-badge" id="m53CutBadge"></div>' +
        '<button type="button" class="m53-cut-skip" id="m53CutSkip" aria-label="연출 건너뛰기">건너뛰기 ›</button>' +
        '<div class="m53-cut-card" id="m53CutCard" hidden>' +
          '<div class="m53-cut-head"><span class="m53-cut-ava">🛎️</span><span class="m53-cut-name">몽실</span>' +
            '<span class="m53-cut-no" id="m53CutNo"></span></div>' +
          '<div class="m53-cut-say" id="m53CutSay"></div>' +
          '<div class="m53-cut-acts">' +
            '<button type="button" class="m53-cut-btn primary" id="m53CutAuto">✅ 바로 설치</button>' +
            '<button type="button" class="m53-cut-btn" id="m53CutManual">🖐️ 직접 해볼래요</button>' +
            '<button type="button" class="m53-cut-btn primary" id="m53CutOk" hidden>🎉 확인</button>' +
          '</div>' +
        '</div>' +
        '<div class="m53-cut-tip" id="m53CutTip" hidden></div>';
      vp.appendChild(d);
      var sk = d.querySelector('#m53CutSkip');
      if (sk) sk.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} m53CutSkip(); });
      var au = d.querySelector('#m53CutAuto');
      if (au) au.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} m53CutChoose('auto'); });
      var mn = d.querySelector('#m53CutManual');
      if (mn) mn.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} m53CutChoose('manual'); });
      var ok = d.querySelector('#m53CutOk');
      if (ok) ok.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} m53CutChoose('ok'); });
      m53CutDom = d;
      return d;
    } catch (e) { return null; }
  }

  function m53CutTo(state) {
    m53Cut.state = state; m53Cut.stateT0 = m53Ms();
    if (state === 'desire') {
      var g = m53CutGuest();
      var scr = M53_SCRIPTS[m53Cut.stepKey];
      if (g && scr) { g.bubble = scr.guest; g.bubbleT = 999; }
    }
    if (state === 'mongsil') {
      var g2 = m53CutGuest(); var s2 = M53_SCRIPTS[m53Cut.stepKey];
      if (g2 && s2) { g2.bubble = s2.guest; g2.bubbleT = 999; }
    }
    if (state === 'install') {
      try { var gd2 = document.getElementById('m46Guide'); if (gd2) gd2.hidden = false; } catch (e) {}
    }
    if (state === 'watch') {
      m53Cut.watchUntil = m53Ms() + M53_CUT_DUR.watch;
      m53CutFocusZone();
    }
    if (state === 'use') {
      try { if (window.__HA_M51__ && window.__HA_M51__.isShowcasing && window.__HA_M51__.isShowcasing()) window.__HA_M51__.skipShowcase(); } catch (eW) {}
      m53CutUseShot();
    }
    m53CutApplyDom();
  }

  function m53CutFocusZone() {
    try {
      var z = null;
      if (m53Cut.stepKey === 'upgrade')z = m53CutUpgradeZone();
      if (!z) z = m53CutNewZone(m53Cut.stepKey);
      if (!z) z = m53CutLastValidZone('room');
      if (!z) return null;
      m53Cut.autoZoneId = z.id;
      var cx = (z.x1 + z.x2 + 1) / 2, cz = (z.y1 + z.y2 + 1) / 2;
      var r = Math.max(z.x2 - z.x1 + 1, z.y2 - z.y1 + 1) / 2 + 1.0;
      var v = window.__HA_VIEW3D__;
      if (v && v.focusTile) { v.focusTile(cx, cz, r); if (v.setCam) v.setCam({ ppuT: 76 }); }
      return z;
    } catch (e) { return null; }
  }
  function m53CutNewZone(stepKey) {
    try {
      var want = stepKey === 'restaurant' ? 'restaurant' : (stepKey === 'corridor' ? 'corridor' : 'room');
      var snap = m53Cut.zoneSnap || {};
      var best = null;
      for (var i = 0; i < G.zones.length; i++) {
        var z = G.zones[i];
        if (snap[z.id]) continue;
        if (z.type !== want) continue;
        if (z.status !== 'valid') continue;
        best = z;
      }
      if (best) return best;
      return m53CutLastValidZone(want);
    } catch (e) { return null; }
  }
  function m53CutLastValidZone(type) {
    try {
      var best = null;
      for (var i = 0; i < G.zones.length; i++) { var z = G.zones[i]; if (z.type === type && z.status === 'valid') best = z; }
      return best;
    } catch (e) { return null; }
  }
  function m53CutUpgradeZone() {
    try {
      if (m53Cut.autoZoneId) { var z0 = zoneById(m53Cut.autoZoneId); if (z0 && z0.type === 'room') return z0; }
      return m53CutLastValidZone('room');
    } catch (e) { return null; }
  }
  function m53ZoneIdMap() { var o = {}; try { for (var i = 0; i < G.zones.length; i++) o[G.zones[i].id] = 1; } catch (e) {} return o; }

  /* 실제 이용 1컷: 침대에 누워 💤 (또는 식탁에서 😋) */
  function m53CutUseShot() {
    try {
      var g = m53CutGuest(); if (!g) { m53Cut.useKind = null; return; }
      var stepKey = m53Cut.stepKey;
      var useKind = null, focus = null;
      /* 레스토랑 단계: 새 식당 테이블에서 먹는 1컷 */
      if (stepKey === 'restaurant') {
        var rz = m53CutNewZone('restaurant') || m53CutLastValidZone('restaurant');
        var tbl = null;
        if (rz) for (var i = 0; i < G.instances.length; i++) {
          var it = G.instances[i];
          if (it.x < rz.x1 || it.x > rz.x2 || it.y < rz.y1 || it.y > rz.y2) continue;
          if (it.state === 'broken' || it.state === 'pending_build' || it.state === 'dirty') continue;
          var d = ITEM_BY_ID[it.itemId]; if (!d) continue;
          if (d.zoneTags.indexOf('table') === -1) continue;
          tbl = it; break;
        }
        if (tbl) {
          /* M5.9 P0 — 식당 연출은 렌더 전용: 실제 테이블 예약/상태/정산에 손대지 않는다 */
          g.state = 'm51'; g.serviceType = 'restaurant';
          g.m51 = { phase: 'eat', tableUid: tbl.uid, seat: 0, cap: 2, orders: [], quality: 'super', eatT: 1, eatMax: 5, m53virt: true };
          g.roomUid = null; g.bubble = '😋 냠냠 맛있어요!'; g.bubbleT = 999;
          useKind = 'eat'; focus = tbl;
        }
      }
      if (!useKind) {
        /* 기본: 방 침대에서 자는 1컷 */
        var z = null;
        if (stepKey === 'upgrade') z = m53CutUpgradeZone();
        if (stepKey === 'corridor') z = m53CutLastValidZone('room');
        if (!z) z = m53CutNewZone('room') || m53CutLastValidZone('room');
        var bed = null;
        if (z) for (var j = 0; j < G.instances.length; j++) {
          var b = G.instances[j];
          if (b.x < z.x1 || b.x > z.x2 || b.y < z.y1 || b.y > z.y2) continue;
          var bd = ITEM_BY_ID[b.itemId]; if (!bd || bd.zoneTags.indexOf('bed') === -1) continue;
          if (b.state === 'broken' || b.state === 'pending_build') continue;
          /* M5.9 P0 — 빈 침대 우선 (이미 예약된 침대는 연출용으로도 피한다) */
          if (b.reserved && b.reserved.length) { if (!bed) bed = b; continue; }
          bed = b; break;
        }
        if (bed) {
          /* M5.9 P0 — 컷신 손님은 렌더 전용 가상 인물: 침대 예약·상태·정산을 건드리지 않는다 */
          g.state = 'inRoom'; g.roomUid = bed.uid; g.zoneId = z.id; g.stayZoneId = z.id; g.roomTier = z.grade || 1;
          g.m51 = null; g.serviceUid = null; g.m53virt = true;
          g.bubble = '💤 쿨쿨…'; g.bubbleT = 999;
          useKind = 'sleep'; focus = bed;
        }
      }
      m53Cut.useKind = useKind;
      if (!useKind) { var gq = m53CutGuest(); if (gq) { gq.bubble = '😊 만족!'; gq.bubbleT = 999; } }
      if (focus) {
        var sz = instSize(focus); var cx = focus.x + sz.w / 2, cz = focus.y + sz.h / 2;
        var v = window.__HA_VIEW3D__;
        if (v && v.focusTile) { v.focusTile(cx, cz, Math.max(sz.w, sz.h) / 2 + 1.4); if (v.setCam) v.setCam({ ppuT: 88 }); }
      }
    } catch (e) {}
  }

  /* 임시 손님 → 정상 손님 1회 전환 (중복 0)
     * M5.9 P0 — 연출 손님은 실제 객실 손님으로 입실하지 않고 정상 손님으로 전환된 뒤 퇴장한다.
     *   · 실제 손님 입실/예약/결제는 오직 freeRooms + guestCheckin 원자 경로로만.
     *   · 혹시 이전 버전이 남긴 예약이 있으면 함께 해제한다. */
  function m53CutConvert() {
    try {
      var g = m53CutGuest(); if (!g) return null;
      if (g.m53converted) return g;
      var old = g.id;
      var nid = 'g_' + (++G.seq);
      for (var i = 0; i < G.instances.length; i++) {
        var rs = G.instances[i].reserved;
        if (rs && rs.length) for (var j = 0; j < rs.length; j++) if (rs[j] === old) rs[j] = nid;
      }
      g.id = nid; g.m53cut = false; g.m53converted = true; g.m53virt = false; g.bubble = ''; g.bubbleT = 0;
      try {
        if (g.m51 && g.m51.tableUid) { var tb = instByUid(g.m51.tableUid); if (tb) { var ix = tb.reserved.indexOf(nid); if (ix >= 0) tb.reserved.splice(ix, 1); if (!tb.reserved.length && tb.state === 'in_use') tb.state = 'ready'; } }
      } catch (e0) {}
      try {
        if (g.roomUid) { var bd = instByUid(g.roomUid); if (bd) { var jx = bd.reserved.indexOf(nid); if (jx >= 0) bd.reserved.splice(jx, 1); if (!bd.reserved.length && bd.state === 'in_use') bd.state = 'ready'; } }
      } catch (e0b) {}
      g.m51 = null; g.serviceUid = null; g.serviceType = null; g.serviceZoneId = null;
      g.roomUid = null; g.zoneId = null; g.stayZoneId = null; g.hadRoom = false;
      g.state = 'toExit';
      try { g.path = pathToEntry(g); } catch (e1) { g.path = []; }
      if (!g.path || !g.path.length) g.timer = 0.2;
      m53Stat.cutConverts++;
      return g;
    } catch (e) { return null; }
  }

  /* M5.9 A2 — 되돌리기(Undo)로 거래가 취소되면 연결된 컷신·'완성!' 배지·감상 타임을 즉시 취소 (seen은 기록하지 않아 나중에 다시 재생 가능) */
  function m53CutCancel(reason) {
    try {
      if (!m53Cut.on) return false;
      var g = m53CutGuest();
      if (g) { m53Cut.guestId = g.id; try { m53CutConvert(); } catch (e0) {} }
      m53Cut.on = false; m53Cut.state = 'idle';
      m53Cut.cancelCdUntil = m53Ms() + 5000;
      m53Cut.useKind = null;
      var el = document.getElementById('m53Cut'); if (el) el.hidden = true;
      try { var vpS = document.getElementById('viewport'); if (vpS && vpS.classList) vpS.classList.remove('m53-cut-on'); } catch (eVP) {}
      try { if (document.body && document.body.classList) document.body.classList.remove('m53-cut-hide-guide'); } catch (eVB) {}
      try { var gd = document.getElementById('m46Guide'); if (gd) gd.hidden = false; } catch (eGd) {}
      try { if (typeof m46Refresh === 'function') m46Refresh(true); } catch (e1) {}
      m53Stat.cutCancels = (m53Stat.cutCancels || 0) + 1;
      try { window.__HA_M53_LAST_CANCEL__ = { at: Date.now(), reason: reason || '', stepKey: m53Cut.stepKey, n: m53Cut.n }; } catch (e2) {}
      return true;
    } catch (e) { return false; }
  }

  function m53CutStart(stepKey) {
    try {
      var scr = M53_SCRIPTS[stepKey]; if (!scr) return false;
      if (typeof G === 'undefined' || !G) return false;
      if (m53Cut.on) return false;
      if (m53CutSeen(scr.n)) return false;
      var g = m53CutEnsureGuest(scr.n);
      /* 임시 손님은 항상 하나만: 다른 c53_ 손님이 남아 있으면 정리한다 (중복 0) */
      for (var i = G.guests.length - 1; i >= 0; i--) {
        var gg = G.guests[i];
        if (gg && gg !== g && String(gg.id).indexOf('c53_') === 0) { G.guests.splice(i, 1); m53Stat.cutDupes++; }
      }
      m53Cut = { on: true, state: 'enter', stepKey: stepKey, n: scr.n, t0: m53Ms(), stateT0: m53Ms(),
        guestId: g.id, lockUntil: 0, taps: 0, autoZoneId: null, watchUntil: 0, useKind: null, skipped: 0, startAt: m53Ms(),
        zoneSnap: m53ZoneIdMap(), cancelCdUntil: m53Cut.cancelCdUntil || 0 };
      m53Stat.cutStarts++;
      m53CutBuildDom();
      /* 입장 컷신: 입구 쪽 실시간 카메라 줌인 */
      try {
        var v = window.__HA_VIEW3D__;
        if (v && v.focusTile) { v.focusTile(g.x + 0.5, g.y - 0.5, 2.4); if (v.setCam) v.setCam({ ppuT: 92 }); }
      } catch (e0) {}
      try { var gd = document.getElementById('m46Guide'); if (gd) gd.hidden = true; } catch (e1) {}
      m53CutApplyDom();
      return true;
    } catch (e) { return false; }
  }

  function m53CutStop(silent) {
    try {
      m53Cut.on = false; m53Cut.state = 'idle';
      var el = document.getElementById('m53Cut'); if (el) el.hidden = true;
      try { var vpS = document.getElementById('viewport'); if (vpS && vpS.classList) vpS.classList.remove('m53-cut-on'); } catch (eVS) {}
      try { if (document.body && document.body.classList) document.body.classList.remove('m53-cut-hide-guide'); } catch (eVB) {}
      try { if (!silent) { var gd = document.getElementById('m46Guide'); if (gd) gd.hidden = false; } } catch (e0) {}
      try { if (typeof m46Refresh === 'function') m46Refresh(true); } catch (e1) {}
    } catch (e) {}
  }

  /* 스킵: 현재 연출만 종료 — 확인/설치 단계는 건너뛰지 않는다 */
  function m53CutSkip() {
    try {
      if (!m53Cut.on) return false;
      var s = m53Cut.state;
      if (s === 'mongsil' || s === 'install') return false;   /* 설치/확인 단계 스킵 금지 */
      m53Stat.cutSkips++; m53Cut.skipped++;
      if (s === 'enter' || s === 'desire') { m53CutTo('mongsil'); return true; }
      if (s === 'watch') { m53CutTo('use'); return true; }
      if (s === 'use') { m53CutFinish(); return true; }
      return false;
    } catch (e) { return false; }
  }

  /* 몽실 카드 버튼: 연타 1회 처리 */
  function m53CutChoose(kind) {
    try {
      if (!m53Cut.on || m53Cut.state !== 'mongsil') return false;
      var now = m53Ms();
      if (now < (m53Cut.lockUntil || 0)) return false;
      if (now - m53Cut.stateT0 < M53_CUT_DUR.mongsilMin) return false;
      m53Cut.lockUntil = now + 400;
      m53Cut.taps++; m53Stat.cutTaps++;
      var scr = M53_SCRIPTS[m53Cut.stepKey];
      if (kind === 'ok' || m53Cut.stepKey === 'done') { m53CutFinish(); return true; }
      if (kind === 'manual') {
        m53CutTo('install');
        try { if (typeof m46GuideFold === 'function') m46GuideFold(); } catch (e0) {}
        try { if (typeof m46Refresh === 'function') m46Refresh(true); } catch (e1) {}
        return true;
      }
      if (kind === 'auto') {
        m53CutTo('install');
        var ok = false;
        try { ok = m46GuideAuto(); } catch (e2) { ok = false; }
        if (ok && m53CutStepDone(m53Cut.stepKey)) m53CutTo('watch');
        return !!ok;
      }
      return false;
    } catch (e) { return false; }
  }

  function m53CutFinish() {
    try {
      var n = m53Cut.n;
      m53CutConvert();
      try { m53CutMarkSeen(n); } catch (e0) {}
      m53Stat.cutDone++;
      m53Cut.on = false; m53Cut.state = 'done';
      var el = document.getElementById('m53Cut'); if (el) el.hidden = true;
      try { var vpF = document.getElementById('viewport'); if (vpF && vpF.classList) vpF.classList.remove('m53-cut-on'); } catch (eVF) {}
      try { if (document.body && document.body.classList) document.body.classList.remove('m53-cut-hide-guide'); } catch (eVB2) {}
      try { var gd = document.getElementById('m46Guide'); if (gd) gd.hidden = false; } catch (e1) {}
      try { if (typeof m46Refresh === 'function') m46Refresh(true); } catch (e2) {}
    } catch (e) {}
  }

  function m53CutApplyDom() {
    try {
      var vpC = document.getElementById('viewport');
      if (vpC && vpC.classList) vpC.classList.toggle('m53-cut-on', !!m53Cut.on);
      /* 관리인 가이드(body 직속 #m46Guide)는 설치(install) 단계에서만 보이게 */
      try { if (document.body && document.body.classList) document.body.classList.toggle('m53-cut-hide-guide', !!m53Cut.on && m53Cut.state !== 'install'); } catch (eBG) {}
      var d = m53CutDom || document.getElementById('m53Cut'); if (!d) return;
      if (!m53Cut.on) { if (!d.hidden) d.hidden = true; return; }
      d.hidden = false;
      var scr = M53_SCRIPTS[m53Cut.stepKey] || {};
      var badge = d.querySelector('#m53CutBadge'), card = d.querySelector('#m53CutCard'), tip = d.querySelector('#m53CutTip');
      var sk = d.querySelector('#m53CutSkip'), no = d.querySelector('#m53CutNo'), say = d.querySelector('#m53CutSay');
      var autoB = d.querySelector('#m53CutAuto'), manB = d.querySelector('#m53CutManual'), okB = d.querySelector('#m53CutOk');
      var s = m53Cut.state;
      if (badge) {
        if (s === 'enter') badge.textContent = scr.badge || '';
        else if (s === 'desire') badge.textContent = '💭 손님의 바람';
        else if (s === 'install') badge.textContent = '🛠️ 설치하는 중…';
        else if (s === 'watch') badge.textContent = '✨ 완성! 잠깐 감상해요';
        else if (s === 'use') badge.textContent = (m53Cut.useKind === 'eat') ? '😋 냠냠 맛있어요!' : (m53Cut.useKind === 'sleep' ? '💤 쿨쿨…' : '😊 만족!');
      }
      if (card) {
        if (s === 'mongsil') {
          card.hidden = false;
          if (no) no.textContent = (scr.n || 1) + '/5';
          if (say) say.textContent = scr.mongsil || '';
          var isDone = m53Cut.stepKey === 'done';
          if (autoB) autoB.hidden = isDone;
          if (manB) manB.hidden = isDone;
          if (okB) okB.hidden = !isDone;
        } else card.hidden = true;
      }
      if (sk) sk.hidden = !(s === 'enter' || s === 'desire' || s === 'watch' || s === 'use');
      if (tip) {
        if (s === 'enter' || s === 'desire') { tip.hidden = false; tip.textContent = '손님이 들어오고 있어요…'; }
        else if (s === 'watch') { tip.hidden = false; tip.textContent = '3초 감상 타임'; }
        else tip.hidden = true;
      }
    } catch (e) {}
  }

  /* rAF 틱: 컷신 상태기계 · 실시간 이동 · 타이머(실제 초) */
  function m53CutTick() {
    try {
      if (typeof G === 'undefined' || !G || !G.guests) return;
      var now = m53Ms();
      if (!m53Cut.on) {
        if (now - m53CutLastCheck > 350) {
          m53CutLastCheck = now;
          /* M5.9 A2 — 되돌리기로 취소된 직후에는 잠시 자동 재시작하지 않는다 */
          if (now < (m53Cut.cancelCdUntil || 0)) return;
          /* 재접속 복원: c53_ 임시 손님이 남아 있으면 처리 */
          var stray = null;
          for (var si = 0; si < G.guests.length; si++) { var sg = G.guests[si]; if (sg && String(sg.id).indexOf('c53_') === 0) { stray = sg; break; } }
          if (stray) {
            var sn = stray.m53n || 1;
            if (m53CutSeen(sn)) { m53Cut.guestId = stray.id; m53CutConvert(); }
            else {
              var k2 = m53CutStepKey();
              if (k2) { m53CutStart(k2); }
              else { m53Cut.guestId = stray.id; m53CutConvert(); }
            }
          } else {
            var k = m53CutStepKey();
            if (k) m53CutStart(k);
          }
        }
        return;
      }
      var el = now - m53Cut.stateT0;
      var st = m53Cut.state;
      if (st === 'enter') {
        var g = m53CutGuest();
        if (!g) { m53CutStop(false); return; }
        var sx = (G.entry && G.entry.x) || g.x, sy = (G.entry && G.entry.y) || g.y;
        var p = Math.min(1, el / M53_CUT_DUR.enter);
        var ease = p * p * (3 - 2 * p);
        g.x = sx; g.y = sy - 1.6 * ease; g.dir = 2; g.bubble = ''; g.bubbleT = 0;
        if (el >= M53_CUT_DUR.enter) m53CutTo('desire');
      } else if (st === 'desire') {
        var g2 = m53CutGuest(); var scr2 = M53_SCRIPTS[m53Cut.stepKey];
        if (g2 && scr2) { if (g2.bubble !== scr2.guest) { g2.bubble = scr2.guest; } g2.bubbleT = 999; }
        if (el >= M53_CUT_DUR.desire) m53CutTo('mongsil');
      } else if (st === 'mongsil') {
        var g3 = m53CutGuest(); var s3 = M53_SCRIPTS[m53Cut.stepKey];
        if (g3 && s3) { if (g3.bubble !== s3.guest) g3.bubble = s3.guest; g3.bubbleT = 999; }
        if (m53CutStepDone(m53Cut.stepKey)) m53CutTo('watch');
      } else if (st === 'install') {
        if (m53CutStepDone(m53Cut.stepKey)) m53CutTo('watch');
      } else if (st === 'watch') {
        if (el >= M53_CUT_DUR.watch) m53CutTo('use');
      } else if (st === 'use') {
        var g4 = m53CutGuest();
        if (g4) g4.bubbleT = 999;
        if (el >= M53_CUT_DUR.use) m53CutFinish();
      }
      /* 컷신 중에는 관리인 가이드 숨김 (install 단계 제외) */
      try {
        if (m53Cut.on && m53Cut.state !== 'install') {
          var gd = document.getElementById('m46Guide'); if (gd && !gd.hidden) gd.hidden = true;
        }
      } catch (eG) {}
      m53CutApplyDom();
    } catch (e) { try { window.__HA_M53_CUTERR__ = String(e && e.stack || e); } catch (e2) {} }
  }

  /* 임시 손님은 시뮬레이션에서 제외 (체크인/예약/중복 지급 0) */
  try {
    if (typeof window !== 'undefined' && window.__HA_M34_H__) {
      var __m53PrevGuestTick = window.__HA_M34_H__.guestTick;
      window.__HA_M34_H__.guestTick = function (g, dt) {
        try { if (g && g.id && String(g.id).indexOf('c53_') === 0) return 'skip'; } catch (e0) {}
        return __m53PrevGuestTick ? __m53PrevGuestTick.apply(this, arguments) : undefined;
      };
    }
  } catch (eGT53) {}

  /* 새 고시원 게임 = 튜토리얼 새 시작 → 컷신 다시 재생 가능하게 */
  try {
    var __m53NewGoshiwon = newGoshiwonGame;
    newGoshiwonGame = function () {
      var r = __m53NewGoshiwon.apply(this, arguments);
      try { m53CutResetSlot(); m53Cut.on = false; m53Cut.state = 'idle'; } catch (e0) {}
      return r;
    };
  } catch (eNG53) {}
  try {
    var __m53NewEmpty = newEmptyGame;
    newEmptyGame = function () {
      var r = __m53NewEmpty.apply(this, arguments);
      try { if (m53Cut.on) m53CutStop(true); } catch (e0) {}
      return r;
    };
  } catch (eNE53) {}

  /* 기존 저장 불러오기 후 상태 갱신(복원 시 컷신 정리) */
  try {
    var __m53LoadState = loadState;
    loadState = function () {
      var r = __m53LoadState.apply(this, arguments);
      try { m53Cut.on = false; m53Cut.state = 'idle'; var el = document.getElementById('m53Cut'); if (el) el.hidden = true; m53CutInitForCurrentSave(); } catch (e0) {}
      return r;
    };
  } catch (eLS53) {}

  /* ================================================================
   * 6) rAF 루프 · 주기 작업
   * ================================================================ */
  try {
    if (typeof requestAnimationFrame === 'function') {
      var m53Loop = function () {
        try { if (!m53ExpandInstalled) m53ExpandInstalled = m53InstallExpandBtn(); } catch (e0) {}
        try { if (m53GradeHint) { if (m53Ms() > m53GradeHint.until) m53HideGradeShortcut(); else m53PositionGradeShortcut(); } } catch (e1) {}
        try { m53CutTick(); } catch (e2) {}
        try { requestAnimationFrame(m53Loop); } catch (e3) {}
      };
      requestAnimationFrame(m53Loop);
    }
  } catch (eRAF53) {}
  try {
    if (typeof window !== 'undefined' && window.__HA_M34_H__) {
      var __m53PrevBootAfter = window.__HA_M34_H__.bootAfter;
      window.__HA_M34_H__.bootAfter = function () {
        try { m53InstallExpandBtn(); m53ExpandInstalled = true; } catch (e0) {}
        try { m53CutInitForCurrentSave(); } catch (e1) {}
        try { setTimeout(function () { m53InstallExpandBtn(); }, 200); } catch (e2) {}
        return __m53PrevBootAfter ? __m53PrevBootAfter.apply(this, arguments) : undefined;
      };
    }
  } catch (eBA53) {}

  /* ================================================================
   * 7) 공개 API (테스트 · 진단)
   * ================================================================ */
  window.__HA_M53__ = {
    build: 'M6.6.4',
    coreTags: M53_CORE_TAGS.slice(),
    labels: JSON.parse(JSON.stringify(M53_LABEL)),
    toasts: JSON.parse(JSON.stringify(M53_TOAST)),
    evalChange: m53Eval,
    previewCheck: m53PreviewCheck,
    ghostCheck: function (itemId, rot, x, y) {
      var r = m53PreviewCheck(itemId, rot, x, y);
      if (r && r.ok) return null;
      return r ? { ok: false, label: r.label, reason: r.reason, toast: r.toast || null } : null;
    },
    lastBlock: function () { return m53LastBlock ? JSON.parse(JSON.stringify(m53LastBlock)) : null; },
    lastGhost: function () { return m53LastGhost ? JSON.parse(JSON.stringify(m53LastGhost)) : null; },
    resetStats: function () { m53Stat = { blockedDoor: 0, blockedPath: 0, blockedUse: 0, blockedGrade: 0, blockedWall: 0, blockedPreset: 0, blockedMove: 0, blockedRot: 0, blockedUpgrade: 0, previews: 0, savesBlocked: 0, cutStarts: 0, cutSkips: 0, cutDone: 0, cutTaps: 0, cutDupes: 0, cutConverts: 0, cutCancels: 0 }; m53LastBlock = null; m53LastGhost = null; return true; },
    stats: function () { return JSON.parse(JSON.stringify(m53Stat)); },
    saveCalls: function () { return m53SaveCalls; },
    roomGrade: function (zoneId) { var z = zoneById(zoneId); return z ? m53RoomGrade(z) : null; },
    gradeHint: function () { return m53GradeHint ? JSON.parse(JSON.stringify(m53GradeHint)) : null; },
    gradeShortcut: function () {
      var b = document.getElementById('m53GradeLock'); if (!b) return null;
      var r = b.getBoundingClientRect();
      return { exists: true, hidden: !!b.hidden, text: (b.textContent || '').trim(), rect: { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height } };
    },
    runRoomUpgrade: m53RunRoomUpgrade,
    expandBtn: function () {
      var b = document.getElementById('m53ExpandBtn'); if (!b) return null;
      var r = b.getBoundingClientRect(); var cs = getComputedStyle(b);
      return { exists: true, id: b.id, title: b.title, aria: b.getAttribute('aria-label'), text: (b.textContent || '').trim(),
        visible: !b.hidden && cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 1 && r.height > 1,
        rect: { x0: Math.round(r.left), y0: Math.round(r.top), x1: Math.round(r.right), y1: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height) } };
    },
    openExpand: m53OpenExpand,
    openSheet: function () { try { m33OpenSheet(); return true; } catch (e) { return false; } },
    closeSheet: function () { try { m33CloseSheet(); return true; } catch (e) { return false; } },
    setTool: function (id) { try { handleToolClick(id); return true; } catch (e) { return false; } },
    sheetInfo: function () {
      var hint = document.getElementById('m53SheetHint');
      var grid = document.getElementById('itemSheetGrid');
      var locked = [];
      if (grid) { var cs = grid.querySelectorAll('.sheet-card[data-m53grade]'); for (var i = 0; i < cs.length; i++) locked.push({ tool: cs[i].getAttribute('data-tool'), need: cs[i].getAttribute('data-m53grade'), meta: (cs[i].querySelector('.sc-meta') || {}).textContent || '' }); }
      return { open: !!(document.getElementById('itemSheetBg') && !document.getElementById('itemSheetBg').hidden), hint: hint ? (hint.textContent || '').trim() : '', hintHtml: hint ? hint.innerHTML : '', lockedCount: locked.length, locked: locked.slice(0, 12) };
    },
    scripts: JSON.parse(JSON.stringify(M53_SCRIPTS)),
    cutDuration: JSON.parse(JSON.stringify(M53_CUT_DUR)),
    cut: function () {
      var g = m53CutGuest();
      return { on: !!m53Cut.on, state: m53Cut.state, stepKey: m53Cut.stepKey, n: m53Cut.n, guestId: m53Cut.guestId,
        guestFound: !!g, guestConverted: !!(g && g.m53converted), guestState: g ? g.state : null, guestBubble: g ? (g.bubble || '') : '',
        elapsed: m53Cut.on ? Math.round(m53Ms() - m53Cut.stateT0) : 0, totalElapsed: m53Cut.on ? Math.round(m53Ms() - m53Cut.t0) : 0,
        taps: m53Cut.taps, skipped: m53Cut.skipped, useKind: m53Cut.useKind, zoneId: m53Cut.autoZoneId,
        c53Count: (function () { var c = 0; try { for (var i = 0; i < G.guests.length; i++) if (String(G.guests[i].id).indexOf('c53_') === 0) c++; } catch (e) {} return c; })(),
        overlayVisible: !!(document.getElementById('m53Cut') && !document.getElementById('m53Cut').hidden),
        cardVisible: !!(document.getElementById('m53CutCard') && !document.getElementById('m53CutCard').hidden),
        cardText: (function () { var c = document.getElementById('m53CutCard'); return c ? (c.innerText || '').replace(/\s+/g, ' ').trim() : ''; })(),
        badgeText: (function () { var b = document.getElementById('m53CutBadge'); return b ? (b.textContent || '').trim() : ''; })(),
        skipVisible: !!(document.getElementById('m53CutSkip') && !document.getElementById('m53CutSkip').hidden) };
    },
    cutStart: m53CutStart,
    cutSkip: m53CutSkip,
    cutChoose: m53CutChoose,
    cutFinish: m53CutFinish,
    cutCancel: m53CutCancel,
    cutStop: function () { m53CutStop(true); return true; },
    cutResetSeen: m53CutResetSlot,
    cutMarkSeen: m53CutMarkSeen,
    cutSeen: function () { var r = m53CutSlotRec(false); return r ? JSON.parse(JSON.stringify(r.rec.seen)) : null; },
    cutTick: m53CutTick,
    cutForceState: function (s) { if (m53Cut.on) { m53CutTo(s); return m53Cut.state; } return null; },
    cutStepKey: m53CutStepKey,
    slotId: m53SlotId,
    _ctx: function (change) { var c = m53Ctx(change); return { reachCount: (function () { var n = 0; for (var i = 0; i < c.reach.length; i++) if (c.reach[i]) n++; return n; })(), doors: m53DoorStats(c), zones: m53ZoneStats(c) }; }
  };
