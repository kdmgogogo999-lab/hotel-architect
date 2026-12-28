
  /* ==================================================================
   * M4.4 — 선택 즉시 삭제·취소 · 100% 환급 · 5초 되돌리기 (동명님 2026-12-26)
   *   "이거잘못만든거 엑스 만들어서 누르면 바로 취소가되던지 클릭하면 취소하기뜨게해줘"
   *   ① 가구 선택 → 업그레이드 옆 '🗑️ 삭제 +N원' + 바운딩 박스 우상단 빨간 ✕ (1탭 즉시 삭제)
   *   ② 벽·문·구역 탭 → '🗑️ 철거 +N원' / '↩ 취소' 액션 바 (쉬운 모드·직접 꾸미기 공통)
   *   ③ 방금 놓은/지운 가구·벽·문·구역 → 토스트에 '↩ 되돌리기' (5초)
   *   ④ 환급은 기존 paidCost 기준 100% 로직 재사용 (스타터·선물 0원 · 허공 증식 0)
   *   ⑤ 저장 형식·LS 키 무변경
   * ================================================================== */
  try { if (typeof window !== 'undefined') window.__M44_ACTIVE__ = true; } catch (eA44) {}

  var M44_UNDO_MS = 5000;
  var m44Stat = { deletes: 0, instDel: 0, tileDel: 0, zoneDel: 0, undos: 0, undoFail: 0, selXShown: 0, undoToasts: 0 };
  var m44Last = { del: null, undo: null, sel: null };
  var m44Depth = 0;
  var m44PendingOpen = false;
  var m44PendingPre = null;
  var m44PendingMeta = null;
  var m44PendingTimer = null;
  var m44PendingLastRet = null;
  var m44PendingToast = false;
  var m44NextMeta = null;
  var m44ActiveUndo = null;
  var m44UndoTimer = null;
  var m44Tap = null;

  function m44Esc(v) { return (typeof esc === 'function') ? esc(v) : String(v === null || v === undefined ? '' : v); }
  function m44Dom() { try { return (typeof document !== 'undefined') ? document : null; } catch (e) { return null; } }
  function m44El(id) { try { var d = m44Dom(); return (d && d.getElementById) ? d.getElementById(id) : null; } catch (e) { return null; } }
  function m44InBounds(x, y) { return !!(typeof G !== 'undefined' && G && x >= 0 && y >= 0 && x < G.cols && y < G.rows); }
  function m44Deep(o) { try { return JSON.parse(JSON.stringify(o)); } catch (e) { return null; } }

  /* ---------------- 1) 환급 계산 (기존 paidCost 100% 로직과 동일) ---------------- */
  function m44InstRefund(inst) {
    try {
      if (!inst) return 0;
      var tx = String(inst.paidTxId || '');
      var basis = (inst.paidCost !== undefined && inst.paidCost !== null) ? inst.paidCost
        : ((tx.indexOf('tx_starter_') === 0 || tx.indexOf('tx_gift_') === 0) ? 0 : (inst.paidPrice || 0));
      return Math.floor((basis || 0) * DEMOLISH_REFUND);
    } catch (e) { return 0; }
  }
  function m44TileRefund(t) {
    try {
      if (!t) return 0;
      if (t.door) return t.pd ? Math.floor(DOOR_COST * DEMOLISH_REFUND) : 0;
      if (t.wall) return t.pw ? Math.floor(WALL_COST * DEMOLISH_REFUND) : 0;
      if (t.floor !== 'grass' && t.floor !== 'road') return t.pf ? Math.floor((FLOORS[t.floor] ? FLOORS[t.floor].cost : 0) * DEMOLISH_REFUND) : 0;
      return 0;
    } catch (e) { return 0; }
  }

  /* ---------------- 2) 되돌리기용 미니 스냅샷 · diff · 적용 ---------------- */
  function m44CopyTile(t) { return { floor: t.floor, wall: !!t.wall, door: !!t.door, pf: !!t.pf, pw: !!t.pw, pd: !!t.pd }; }
  function m44SameTile(a, b) {
    return a.floor === b.floor && a.wall === b.wall && a.door === b.door &&
      !!a.pf === !!b.pf && !!a.pw === !!b.pw && !!a.pd === !!b.pd;
  }
  function m44MiniSnap() {
    var tiles = [];
    for (var y = 0; y < G.rows; y++) {
      var row = [];
      for (var x = 0; x < G.cols; x++) row.push(m44CopyTile(G.tiles[y][x]));
      tiles.push(row);
    }
    return {
      cash: G.cash, capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, txLen: (G.paidTxIds || []).length,
      tiles: tiles,
      zones: (G.zones || []).map(function (z) { return m44Deep(z); }),
      instances: (G.instances || []).map(function (i) { return m44Deep(i); }),
      jobs: (G.jobs || []).map(function (j) { return m44Deep(j); })
    };
  }
  function m44WorldSig() {
    try {
      var et = encodeTiles();
      var s = [et.fl.join(''), et.wl.join(''), et.dl.join(''), et.pm.join('')];
      s.push((G.zones || []).map(function (z) { return z.id + ':' + z.x1 + ',' + z.y1 + ',' + z.x2 + ',' + z.y2; }).join('|'));
      s.push((G.instances || []).map(function (i) { return i.uid + ':' + i.itemId + ':' + i.x + ',' + i.y + ':' + i.rot; }).join('|'));
      return s.join('#');
    } catch (e) { return ''; }
  }
  function m44DiffUndo(pre, post, meta) {
    var rec = {
      meta: meta || {}, dCash: post.cash - pre.cash, dCapex: post.capex - pre.capex, dRefunds: post.refunds - pre.refunds,
      txLenBefore: pre.txLen, tiles: [], zonesRemoved: [], zonesAdded: [], zonesChanged: [], instRemoved: [], instAdded: [], jobsRemoved: [], jobsAdded: []
    };
    var y, x;
    for (y = 0; y < pre.tiles.length; y++) {
      for (x = 0; x < pre.tiles[y].length; x++) {
        if (!m44SameTile(pre.tiles[y][x], post.tiles[y][x])) rec.tiles.push({ x: x, y: y, before: pre.tiles[y][x], after: post.tiles[y][x] });
      }
    }
    var preZ = {}, postZ = {}, postZi = {}, id, i;
    for (i = 0; i < pre.zones.length; i++) preZ[pre.zones[i].id] = { z: pre.zones[i], i: i };
    for (i = 0; i < post.zones.length; i++) { postZ[post.zones[i].id] = 1; postZi[post.zones[i].id] = post.zones[i]; }
    for (id in preZ) {
      if (!postZ[id]) { rec.zonesRemoved.push(preZ[id]); continue; }
      /* M5.8 — 기존 구역의 기하 변경(복도 확장 등: x1·y1·x2·y2·cells·area·clean·grade·status)도 되돌리기 대상 */
      var pzz = preZ[id].z, qzz = postZi[id];
      if (pzz.x1 !== qzz.x1 || pzz.y1 !== qzz.y1 || pzz.x2 !== qzz.x2 || pzz.y2 !== qzz.y2 || pzz.area !== qzz.area ||
          pzz.clean !== qzz.clean || pzz.grade !== qzz.grade || pzz.status !== qzz.status) {
        rec.zonesChanged.push({ id: id, before: pzz });
      }
    }
    for (i = 0; i < post.zones.length; i++) if (!preZ[post.zones[i].id]) rec.zonesAdded.push(post.zones[i].id);
    var preI = {}, postI = {}, uid;
    for (i = 0; i < pre.instances.length; i++) preI[pre.instances[i].uid] = { inst: pre.instances[i], i: i };
    for (i = 0; i < post.instances.length; i++) postI[post.instances[i].uid] = 1;
    for (uid in preI) if (!postI[uid]) rec.instRemoved.push(preI[uid]);
    for (i = 0; i < post.instances.length; i++) if (!preI[post.instances[i].uid]) rec.instAdded.push(post.instances[i].uid);
    var preJ = {}, postJ = {}, jid;
    for (i = 0; i < pre.jobs.length; i++) preJ[pre.jobs[i].id] = { j: pre.jobs[i], i: i };
    for (i = 0; i < post.jobs.length; i++) postJ[post.jobs[i].id] = 1;
    for (jid in preJ) if (!postJ[jid]) rec.jobsRemoved.push(preJ[jid]);
    for (i = 0; i < post.jobs.length; i++) if (!preJ[post.jobs[i].id]) rec.jobsAdded.push(post.jobs[i].id);
    var changed = rec.tiles.length || rec.zonesRemoved.length || rec.zonesAdded.length || rec.zonesChanged.length || rec.instRemoved.length || rec.instAdded.length ||
      rec.jobsRemoved.length || rec.jobsAdded.length || rec.dCash || rec.dCapex || rec.dRefunds;
    if (!changed) return null;
    rec.sig = m44WorldSig();
    if (rec.instRemoved.length === 1) rec.restoreSelUid = rec.instRemoved[0].inst.uid;
    return rec;
  }
  function m44ApplyUndo(rec) {
    var i;
    for (i = 0; i < rec.tiles.length; i++) {
      var c = rec.tiles[i];
      var t = G.tiles[c.y][c.x];
      t.floor = c.before.floor; t.wall = !!c.before.wall; t.door = !!c.before.door;
      t.pf = !!c.before.pf; t.pw = !!c.before.pw; t.pd = !!c.before.pd;
    }
    for (i = 0; i < rec.zonesAdded.length; i++) {
      var zid = rec.zonesAdded[i];
      for (var zi = G.zones.length - 1; zi >= 0; zi--) if (G.zones[zi].id === zid) G.zones.splice(zi, 1);
    }
    rec.zonesRemoved.sort(function (a, b) { return a.i - b.i; });
    for (i = 0; i < rec.zonesRemoved.length; i++) {
      var zc = m44Deep(rec.zonesRemoved[i].z);
      if (!zc) continue;
      if (!zc.cells || !zc.cells.length) { zc.cells = []; for (var zy = zc.y1; zy <= zc.y2; zy++) for (var zx = zc.x1; zx <= zc.x2; zx++) zc.cells.push([zx, zy]); zc.area = zc.cells.length; }
      G.zones.splice(Math.max(0, Math.min(G.zones.length, rec.zonesRemoved[i].i)), 0, zc);
    }
    if (rec.zonesChanged && rec.zonesChanged.length) {
      for (i = 0; i < rec.zonesChanged.length; i++) {
        var chg = rec.zonesChanged[i];
        var zcur = null;
        for (var zj = 0; zj < G.zones.length; zj++) if (G.zones[zj].id === chg.id) { zcur = G.zones[zj]; break; }
        if (!zcur || !chg.before) continue;
        var bfr = m44Deep(chg.before);
        if (!bfr) continue;
        for (var bk in bfr) { if (Object.prototype.hasOwnProperty.call(bfr, bk)) zcur[bk] = bfr[bk]; }
      }
    }
    for (i = 0; i < rec.instAdded.length; i++) {
      var auid = rec.instAdded[i];
      for (var ii = G.instances.length - 1; ii >= 0; ii--) if (G.instances[ii].uid === auid) G.instances.splice(ii, 1);
    }
    rec.instRemoved.sort(function (a, b) { return a.i - b.i; });
    for (i = 0; i < rec.instRemoved.length; i++) {
      var ic = m44Deep(rec.instRemoved[i].inst);
      if (!ic) continue;
      if (!ic.reserved) ic.reserved = [];
      G.instances.splice(Math.max(0, Math.min(G.instances.length, rec.instRemoved[i].i)), 0, ic);
    }
    for (i = 0; i < rec.jobsAdded.length; i++) {
      var ajid = rec.jobsAdded[i];
      for (var ji = G.jobs.length - 1; ji >= 0; ji--) if (G.jobs[ji].id === ajid) G.jobs.splice(ji, 1);
    }
    for (i = 0; i < rec.jobsRemoved.length; i++) {
      var jc = m44Deep(rec.jobsRemoved[i].j);
      if (!jc) continue;
      jc.state = 'queued'; jc.assignedStaffId = null; jc.progress = 0; jc.blockedAt = 0;
      if (G.jobs.some(function (x) { return x.id === jc.id; })) continue;
      G.jobs.push(jc);
    }
    var jset = {};
    for (i = 0; i < G.jobs.length; i++) jset[G.jobs[i].id] = 1;
    for (i = 0; i < G.staff.length; i++) {
      var s = G.staff[i];
      if (s.jobId && !jset[s.jobId]) { s.jobId = null; if (s.state !== 'idle') { s.state = 'idle'; s.path = []; s.bubble = ''; s.bubbleT = 0; } }
    }
    G.cash -= rec.dCash;
    G.daily.capex = Math.max(0, (G.daily.capex || 0) - rec.dCapex);
    G.daily.refunds = Math.max(0, (G.daily.refunds || 0) - rec.dRefunds);
    if (G.paidTxIds && G.paidTxIds.length > rec.txLenBefore) G.paidTxIds.length = rec.txLenBefore;
    try { reindexZones(); } catch (e1) {}
    try { reindexInstances(); } catch (e2) {}
    try { bumpTopology(); } catch (e3) {}
    try { refreshZones(); } catch (e4) {}
  }

  /* ---------------- 3) 변경 감지 래퍼 (가구·벽·문·바닥·구역·철거) ---------------- */
  function m44WithMeta(meta, fn) {
    var prev = m44NextMeta;
    m44NextMeta = meta;
    try { return fn(); }
    finally { m44NextMeta = prev; }
  }
  function m44BeginBatch(meta) {
    m44PendingOpen = true;
    m44PendingToast = false;
    m44PendingPre = m44MiniSnap();
    m44PendingMeta = meta || { kind: 'mut' };
    m44PendingLastRet = null;
    try { if (m44PendingTimer) clearTimeout(m44PendingTimer); } catch (e0) {}
    try {
      if (typeof setTimeout === 'function') {
        m44PendingTimer = setTimeout(function () { m44PendingTimer = null; m44FinalizePending(); }, 0);
      } else { m44FinalizePending(); }
    } catch (e1) { m44PendingTimer = null; m44FinalizePending(); }
  }
  function m44WrapMut(orig, defaultMeta) {
    if (typeof orig !== 'function') return orig;
    return function () {
      var live = false;
      try { live = (typeof document !== 'undefined' && typeof G !== 'undefined' && G && G.tiles && G.daily); } catch (eL) { live = false; }
      if (!live) return orig.apply(this, arguments);
      if (m44Depth === 0 && !m44PendingOpen) {
        var meta = null;
        try { meta = m44NextMeta || (defaultMeta ? defaultMeta.apply(null, arguments) : { kind: 'mut' }); } catch (eM) { meta = { kind: 'mut' }; }
        m44NextMeta = null;
        try { m44BeginBatch(meta); } catch (eB) { m44PendingOpen = false; }
      }
      m44Depth++;
      var ret;
      try { ret = orig.apply(this, arguments); }
      finally { m44Depth--; }
      try { m44PendingLastRet = ret; } catch (eR) {}
      return ret;
    };
  }

  /* ---------------- 4) 토스트 + '↩ 되돌리기' (5초) ---------------- */
  function m44TouchLayout() {
    try {
      if (typeof window !== 'undefined' && window.__HA_M42__ && typeof window.__HA_M42__.layout === 'function') window.__HA_M42__.layout();
    } catch (e) {}
  }
  function m44ClearUndoUi() {
    m44ActiveUndo = null;
    try { if (m44UndoTimer) { clearTimeout(m44UndoTimer); m44UndoTimer = null; } } catch (e) {}
    try {
      var el = m44El('toast');
      if (el && el.classList) el.classList.remove('m44-has-undo');
      if (el && el.removeAttribute) el.removeAttribute('data-m44-undo');
      if (el && el.querySelector) {
        var b = el.querySelector('#m44UndoBtn');
        if (b && b.parentNode && b.parentNode.removeChild) b.parentNode.removeChild(b);
      }
    } catch (e2) {}
  }
  function m44ExpireUndo() {
    m44ActiveUndo = null;
    try {
      var el = m44El('toast');
      if (el) {
        if (el.classList) { el.classList.remove('m44-has-undo'); el.classList.remove('show'); }
        if (el.removeAttribute) el.removeAttribute('data-m44-undo');
        if (el.querySelector) {
          var b = el.querySelector('#m44UndoBtn');
          if (b && b.parentNode && b.parentNode.removeChild) b.parentNode.removeChild(b);
        }
      }
    } catch (e) {}
    m44TouchLayout();
  }
  function m44ShowUndoToast(msg) {
    var el = m44El('toast');
    if (!el) return;
    try { if (typeof showToast === 'function' && showToast._t) clearTimeout(showToast._t); } catch (e0) {}
    try {
      el.innerHTML = '<span class="m44-toast-msg">' + m44Esc(msg) + '</span><button type="button" class="m44-undo-btn" id="m44UndoBtn">↩ 되돌리기</button>';
      if (el.classList) { el.classList.add('show'); el.classList.add('m44-has-undo'); }
      if (el.setAttribute) el.setAttribute('data-m44-undo', '1');
    } catch (e1) {}
    m44TouchLayout();
  }
  function m44ArmUndo(rec, msg, fromAction) {
    m44ActiveUndo = rec;
    try { if (m44UndoTimer) clearTimeout(m44UndoTimer); } catch (e0) {}
    var el = m44El('toast');
    var hasExisting = false, ownUndoToast = false;
    try {
      hasExisting = !!(el && el.classList && el.classList.contains('show') && String(el.textContent || '').replace(/\s+/g, ' ').trim());
      ownUndoToast = !!(el && el.getAttribute && el.getAttribute('data-m44-undo') === '1');
    } catch (e1) {}
    try {
      if (hasExisting && ownUndoToast) {
        m44ShowUndoToast(msg);
      } else if (fromAction && hasExisting && !(el.querySelector && el.querySelector('#m44UndoBtn'))) {
        var html = '<button type="button" class="m44-undo-btn" id="m44UndoBtn">↩ 되돌리기</button>';
        if (typeof el.insertAdjacentHTML === 'function') el.insertAdjacentHTML('beforeend', html);
        if (el.classList) el.classList.add('m44-has-undo');
        if (el.setAttribute) el.setAttribute('data-m44-undo', '1');
        try { if (typeof showToast === 'function' && showToast._t) clearTimeout(showToast._t); } catch (e2) {}
        m44TouchLayout();
      } else {
        m44ShowUndoToast(msg);
      }
    } catch (e3) { try { m44ShowUndoToast(msg); } catch (e4) {} }
    try {
      if (typeof setTimeout === 'function') {
        m44UndoTimer = setTimeout(function () { m44UndoTimer = null; m44ExpireUndo(); }, M44_UNDO_MS);
      }
    } catch (e5) {}
    m44Stat.undoToasts++;
  }
  function m44UndoMsg(meta, rec) {
    var k = (meta && meta.kind) || 'mut';
    var out = Math.max(0, Math.round(-("dCash" in rec ? rec.dCash : 0)));
    var back = Math.max(0, Math.round(rec.dCash || 0));
    var rf = Math.max(0, Math.round(rec.dRefunds || 0));
    if (k === 'delInst') return '🗑️ ' + ((meta && meta.name) || '가구') + ' 삭제 · ' + (rf > 0 ? ('+' + rf.toLocaleString() + '원 환급') : '환급 0원');
    if (k === 'delTile') {
      var what = (meta && meta.tileWhat) || '타일';
      if (rec.tiles.length > 1 && !(meta && meta.single)) return '🔨 ' + rec.tiles.length + '칸 철거 · ' + (rf > 0 ? ('+' + rf.toLocaleString() + '원 환급') : '환급 0원');
      return '🗑️ ' + what + ' 철거 · ' + (rf > 0 ? ('+' + rf.toLocaleString() + '원 환급') : '환급 0원');
    }
    if (k === 'delZone') return '🗑️ ' + ((meta && meta.name) || '구역') + (rf > 0 ? (' · +' + rf.toLocaleString() + '원 환급') : '');
    if (k === 'place') return ((meta && meta.emoji) || '🛋️') + ' ' + ((meta && meta.name) || '가구') + ' 주문! · ' + out.toLocaleString() + '원';
    if (k === 'corridorExt') return '🚪 복도 확장 · ' + out.toLocaleString() + '원';
    if (k === 'easyRoom') return '🛏️ 새 방 붙이기 · ' + out.toLocaleString() + '원';
    if (k === 'paint') {
      if (meta && meta.paintKind === 'wall') return '🧱 벽 세움 · ' + out.toLocaleString() + '원';
      if (meta && meta.paintKind === 'door') return '🚪 문 달았어요 · ' + out.toLocaleString() + '원';
      var ff = (typeof FLOORS !== 'undefined' && meta) ? FLOORS[String(meta.paintKind || '').slice(6)] : null;
      return (ff ? (ff.emoji + ' ' + ff.name) : '🎨 바닥') + ' 칠함 · ' + out.toLocaleString() + '원';
    }
    if (k === 'zone') {
      var zt = (typeof ZONE_TYPES !== 'undefined' && meta) ? ZONE_TYPES[meta.zoneType] : null;
      return (zt ? zt.emoji + ' ' + zt.name : '🟩 구역') + ' 지정';
    }
    if (back > 0) return '환급 +' + back.toLocaleString() + '원';
    return '실행됨';
  }
  function m44FinalizePending() {
    if (!m44PendingOpen) return;
    m44PendingOpen = false;
    var pre = m44PendingPre, meta = m44PendingMeta, fromAction = m44PendingToast;
    m44PendingPre = null; m44PendingMeta = null; m44PendingToast = false;
    if (!pre || typeof G === 'undefined' || !G || !G.tiles) return;
    try {
      var post = m44MiniSnap();
      var rec = m44DiffUndo(pre, post, meta);
      if (!rec) return;
      var msg = m44UndoMsg(meta, rec);
      m44ArmUndo(rec, msg, fromAction);
    } catch (e) {}
  }
  /* M5.2 — 여러 삭제/변경을 한 스텝(되돌리기 1회)으로 묶는 배치 */
  function m44Batch(meta, fn) {
    if (typeof fn !== 'function') return null;
    try {
      if (m44PendingTimer) { clearTimeout(m44PendingTimer); m44PendingTimer = null; }
      m44PendingOpen = false; m44PendingPre = null; m44PendingMeta = null; m44PendingToast = false;
      m44NextMeta = meta || { kind: 'mut' };
      try { m44BeginBatch(meta || { kind: 'mut' }); } catch (eB) { m44PendingOpen = false; }
      m44NextMeta = null;
      var prevDepth = m44Depth; m44Depth = Math.max(1, (m44Depth || 0) + 1);
      var ret = null;
      try { ret = fn(); }
      finally {
        m44Depth = prevDepth;
        if (m44PendingTimer) { clearTimeout(m44PendingTimer); m44PendingTimer = null; }
        try { m44FinalizePending(); } catch (eF) {}
      }
      return ret;
    } catch (e) { return null; }
  }
  function m44Undo() {
    var rec = m44ActiveUndo;
    try { if (m44UndoTimer) { clearTimeout(m44UndoTimer); m44UndoTimer = null; } } catch (e0) {}
    if (!rec) return false;
    try {
      var tel = m44El('toast');
      if (tel && tel.classList) tel.classList.remove('m44-has-undo');
      if (tel && tel.removeAttribute) tel.removeAttribute('data-m44-undo');
    } catch (e1) {}
    try {
      if (m44WorldSig() !== rec.sig) {
        m44ActiveUndo = null;
        m44Stat.undoFail++;
        m44Last.undo = { ok: false, reason: 'sig' };
        showToast('상황이 바뀌어 되돌릴 수 없어요');
        return false;
      }
      m44ActiveUndo = null;
      m44ApplyUndo(rec);
      m44Stat.undos++;
      m44Last.undo = { ok: true, kind: (rec.meta || {}).kind || '', dCash: rec.dCash, dCapex: rec.dCapex, dRefunds: rec.dRefunds, tiles: rec.tiles.length, instAdded: rec.instAdded.length, instRemoved: rec.instRemoved.length, zonesAdded: rec.zonesAdded.length, zonesRemoved: rec.zonesRemoved.length, zonesChanged: (rec.zonesChanged || []).length };
      /* M5.9 — 되돌리기로 거래가 취소되면 연결된 컷신·완성 배지·감상 타임 즉시 취소 */
      try { if (typeof window.__HA_M59_UNDO_HOOK__ === 'function') window.__HA_M59_UNDO_HOOK__(rec); } catch (eM59u) {}
      try {
        if (rec.restoreSelUid && instByUid(rec.restoreSelUid)) selected = { kind: 'inst', id: rec.restoreSelUid };
        else if (selected && selected.kind === 'inst' && !instByUid(selected.id)) selected = null;
        else if (selected && selected.kind === 'zone' && !zoneById(selected.id)) selected = null;
        else if (selected && selected.kind === 'tile' && (!G.tiles[selected.y] || !G.tiles[selected.y][selected.x])) selected = null;
      } catch (eS) {}
      try { saveState(true); } catch (e5) {}
      try { updateInspector(); } catch (e6) {}
      try { renderStrip(); } catch (e7) {}
      try { updateHud(); } catch (e8) {}
      try { showToast('↩ 되돌렸어요'); } catch (e9) {}
      return true;
    } catch (e10) { return false; }
  }

  /* ---------------- 5) 삭제 액션 (가구 · 벽/문/바닥 · 구역) ---------------- */
  function m44DeleteInst(uid, via) {
    var inst = null;
    try { inst = instByUid(uid); } catch (e0) { inst = null; }
    if (!inst) return false;
    try {
      if ((inst.reserved && inst.reserved.length > 0) || inst.state === 'in_use') {
        showToast('손님이 사용 중인 가구는 철거할 수 없어요');
        return false;
      }
    } catch (e1) {}
    var def = null; try { def = ITEM_BY_ID[inst.itemId]; } catch (e2) {}
    var refund = m44InstRefund(inst);
    var meta = { kind: 'delInst', name: def ? def.name : '가구', emoji: def ? def.emoji : '🛋️', via: via || 'ctx', refund: refund };
    var res = null;
    try { res = m44WithMeta(meta, function () { return demolishInstance(inst); }); } catch (e3) { res = false; }
    if (res === false) return false;
    m44Stat.deletes++; m44Stat.instDel++;
    m44Last.del = { kind: 'inst', uid: uid, itemId: inst.itemId, name: def ? def.name : '', x: inst.x, y: inst.y, refund: refund, via: via || 'ctx', state: inst.state };
    try { if (selected && selected.kind === 'inst' && selected.id === uid) selected = null; } catch (e4) {}
    try { updateInspector(); } catch (e5) {}
    try { updateHud(); } catch (e6) {}
    try { AudioFX.play('place'); } catch (e7) {}
    return true;
  }
  function m44DeleteTile(x, y) {
    if (typeof G === 'undefined' || !G || !G.tiles || !m44InBounds(x, y)) return false;
    var t = G.tiles[y][x];
    var instHere = null; try { instHere = itemAt(x, y); } catch (e) { instHere = null; }
    if (instHere) return m44DeleteInst(instHere.uid, 'tile');
    if (!t.wall && !t.door && (t.floor === 'grass' || t.floor === 'road')) return false;
    var fl = (typeof FLOORS !== 'undefined' && FLOORS[t.floor]) ? FLOORS[t.floor] : null;
    var what = t.door ? '문' : (t.wall ? '벽' : (fl ? fl.name : '바닥'));
    var meta = { kind: 'delTile', tileWhat: what, single: true, tx: x, ty: y };
    var ok = false;
    try { ok = m44WithMeta(meta, function () { return demolishTile(x, y); }); } catch (e2) { ok = false; }
    if (!ok) return false;
    m44Stat.deletes++; m44Stat.tileDel++;
    m44Last.del = { kind: 'tile', x: x, y: y, what: what };
    try { if (selected && selected.kind === 'tile' && selected.x === x && selected.y === y) selected = null; } catch (e3) {}
    try { updateInspector(); } catch (e4) {}
    try { updateHud(); } catch (e5) {}
    try { AudioFX.play('place'); } catch (e6) {}
    return true;
  }
  function m44DeleteZone(zid) {
    var z = null; try { z = zoneById(zid); } catch (e0) {}
    if (!z) return false;
    var meta = { kind: 'delZone', name: z.name };
    var ok = false;
    try { ok = m44WithMeta(meta, function () { return eraseZone(zid); }); } catch (e1) { ok = false; }
    if (!ok) return false;
    m44Stat.deletes++; m44Stat.zoneDel++;
    m44Last.del = { kind: 'zone', id: zid, name: z.name };
    try { if (selected && selected.kind === 'zone' && selected.id === zid) selected = null; } catch (e2) {}
    try { updateInspector(); } catch (e3) {}
    try { updateHud(); } catch (e4) {}
    try { AudioFX.play('place'); } catch (e5) {}
    return true;
  }

  /* ---------------- 6) 컨텍스트 바에 삭제·취소 버튼 추가 ---------------- */
  function m44HasOwnCtxBtn(bar) {
    try {
      if (!bar || typeof bar.querySelector !== 'function') return false;
      var b = bar.querySelector('[data-m44del]');
      if (!b || !b.dataset) return false;
      return b.dataset.m44del !== undefined && b.dataset.m44del !== null && String(b.dataset.m44del) !== '';
    } catch (e) { return false; }
  }
  function m44SyncCtx() {
    var bar = m44El('m34CtxBar');
    if (!bar) return;
    var key = '', html = '';
    try {
      if (typeof selected !== 'undefined' && selected) {
        if (selected.kind === 'inst') {
          var inst = instByUid(selected.id);
          if (inst) {
            var refund = m44InstRefund(inst);
            key = 'i|' + inst.uid + '|' + inst.itemId + '|' + refund + '|' + (inst.paidTxId || '');
            html = '<button class="m34-ctx-btn m44-del-btn" type="button" data-m44del="inst:' + m44Esc(inst.uid) + '">🗑️ 삭제' +
              (refund > 0 ? (' <small>+' + refund.toLocaleString() + '원</small>') : '') + '</button>';
          }
        } else if (selected.kind === 'zone') {
          var z = zoneById(selected.id);
          if (z) {
            key = 'z|' + z.id + '|' + z.type;
            html = '<button class="m34-ctx-btn m44-del-btn" type="button" data-m44del="zone:' + m44Esc(z.id) + '">🗑️ 철거</button>' +
              '<button class="m34-ctx-btn m44-cancel-btn" type="button" data-m44cancel="1">↩ 취소</button>';
          }
        } else if (selected.kind === 'tile') {
          var tt = m44InBounds(selected.x, selected.y) ? G.tiles[selected.y][selected.x] : null;
          if (tt && (tt.wall || tt.door || (tt.floor !== 'grass' && tt.floor !== 'road'))) {
            var rf = m44TileRefund(tt);
            var lab = tt.door ? '문' : (tt.wall ? '벽' : '바닥');
            key = 't|' + selected.x + ',' + selected.y + '|' + lab + '|' + rf;
            html = '<button class="m34-ctx-btn m44-del-btn" type="button" data-m44del="tile:' + selected.x + ',' + selected.y + '">🗑️ 철거' +
              (rf > 0 ? (' <small>+' + rf.toLocaleString() + '원</small>') : '') + '</button>' +
              '<button class="m34-ctx-btn m44-cancel-btn" type="button" data-m44cancel="1">↩ 취소</button>';
          }
        }
      }
    } catch (e0) {}
    var cur = '';
    try { cur = (bar.dataset && bar.dataset.m44key) ? String(bar.dataset.m44key) : ''; } catch (e1) {}
    if (key && cur === key && m44HasOwnCtxBtn(bar)) {
      try { if (bar.hidden) bar.hidden = false; } catch (e2) {}
      return;
    }
    try {
      if (typeof bar.querySelectorAll === 'function') {
        var olds = bar.querySelectorAll('[data-m44del],[data-m44cancel]');
        for (var i = 0; i < olds.length; i++) {
          try { if (olds[i].parentNode && olds[i].parentNode.removeChild) olds[i].parentNode.removeChild(olds[i]); } catch (e3) {}
        }
      }
    } catch (e4) {}
    if (!key) { try { if (bar.dataset) bar.dataset.m44key = ''; } catch (e5) {} return; }
    try {
      if (selected && selected.kind === 'tile') { bar.innerHTML = ''; }
      if (typeof bar.insertAdjacentHTML === 'function') bar.insertAdjacentHTML('beforeend', html);
      else bar.innerHTML = String(bar.innerHTML || '') + html;
      if (bar.dataset) bar.dataset.m44key = key;
      bar.hidden = false;
    } catch (e6) {}
    m44TouchLayout();
  }

  /* ---------------- 7) 선택한 가구 우상단 빨간 ✕ (매 프레임 추적) ---------------- */
  function m44VisibleEl(el, needClass) {
    try {
      if (!el) return false;
      if (needClass && !(el.classList && el.classList.contains(needClass))) return false;
      if (el.hidden) return false;
      if (typeof getComputedStyle !== 'function') return false;
      var cs = getComputedStyle(el);
      if (!cs || cs.display === 'none' || cs.visibility === 'hidden') return false;
      var r = el.getBoundingClientRect();
      return !!r && r.width > 1 && r.height > 1;
    } catch (e) { return false; }
  }
  function m44OverlayOpen() {
    try {
      if (m44VisibleEl(m44El('m34Intro'))) return true;
      if (m44VisibleEl(m44El('haDiagModal'))) return true;
      if (m44VisibleEl(m44El('itemSheetBg'))) return true;
      if (m44VisibleEl(m44El('m34Monthly'))) return true;
      if (m44VisibleEl(m44El('m34Idea'))) return true;
      var mb = m44El('modalBg');
      if (mb && mb.classList && mb.classList.contains('show')) return true;
    } catch (e) {}
    return false;
  }
  function m44SelBox(inst) {
    try {
      var v = (typeof window !== 'undefined') ? window.__HA_VIEW3D__ : null;
      if (!v || !v.project) return null;
      var sz = instSize(inst);
      var im = (typeof ITEM_META !== 'undefined') ? (ITEM_META[m34BaseId(inst.itemId)] || {}) : {};
      var hh = Math.max(0.45, Math.min(1.7, (im.maxY || 0.6) + 0.08));
      var x0 = inst.x - 0.02, x1 = inst.x + sz.w + 0.02, z0 = inst.y - 0.02, z1 = inst.y + sz.h + 0.02;
      var minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
      for (var k = 0; k < 8; k++) {
        var p = v.project((k & 1) ? x1 : x0, (k & 2) ? hh : 0, (k & 4) ? z1 : z0);
        if (p.x < minX) minX = p.x; if (p.x > maxX) maxX = p.x;
        if (p.y < minY) minY = p.y; if (p.y > maxY) maxY = p.y;
      }
      return { minX: minX, maxX: maxX, minY: minY, maxY: maxY };
    } catch (e) { return null; }
  }
  function m44PosSelX(btn, vp, box) {
    var w = btn.offsetWidth || 32, h = btn.offsetHeight || 32;
    var half = Math.max(w, h) / 2;
    var obs = [];
    function addObs(el, needClass) {
      if (!m44VisibleEl(el, needClass)) return;
      var r = el.getBoundingClientRect();
      obs.push({ x0: r.left - vp.left, y0: r.top - vp.top, x1: r.right - vp.left, y1: r.bottom - vp.top });
    }
    addObs(m44El('alertStrip'), null);
    addObs(m44El('m34CtxBar'), null);
    addObs(m44El('guidePill'), 'show');
    addObs(m44El('hireHint'), 'show');
    addObs(m44El('inspectPanel'), 'show');
    addObs(m44El('m43Cancel'), null);
    addObs(m44El('toast'), 'show');
    try {
      var d = m44Dom();
      var st = (d && d.querySelector) ? d.querySelector('.side-tools') : null;
      if (st && st.querySelectorAll) {
        var bs = st.querySelectorAll('.icon-btn');
        for (var bi = 0; bi < bs.length; bi++) addObs(bs[bi], null);
      }
    } catch (eS) {}
    var mx = (box.minX + box.maxX) / 2, my = (box.minY + box.maxY) / 2;
    var raw = [
      [box.maxX + 2, box.minY - 2], [box.maxX - 5, box.minY + 5], [box.minX - 2, box.minY - 2],
      [box.maxX + 2, box.maxY + 2], [box.minX - 2, box.maxY + 2], [box.minX - 2, my], [box.maxX + 2, my],
      [mx, box.minY - 2], [mx, box.maxY + 2],
      [6 + half, box.minY - 2], [6 + half, my], [6 + half, box.maxY + 2],
      [vp.width - 6 - half, box.minY - 2], [vp.width - 6 - half, my], [vp.width - 6 - half, box.maxY + 2],
      [mx, 6 + half], [mx, vp.height - 6 - half]
    ];
    var pick = null, firstRc = null;
    for (var ci = 0; ci < raw.length; ci++) {
      var cx = Math.max(half + 2, Math.min(vp.width - half - 2, raw[ci][0]));
      var cy = Math.max(half + 2, Math.min(vp.height - half - 2, raw[ci][1]));
      var rc = { x0: cx - half, y0: cy - half, x1: cx + half, y1: cy + half };
      if (!firstRc) firstRc = rc;
      var hit = false;
      for (var oi = 0; oi < obs.length; oi++) {
        var o = obs[oi];
        if (rc.x1 > o.x0 + 1 && rc.x0 < o.x1 - 1 && rc.y1 > o.y0 + 1 && rc.y0 < o.y1 - 1) { hit = true; break; }
      }
      if (!hit) { pick = rc; break; }
    }
    if (!pick) pick = firstRc || { x0: 4, y0: 4, x1: 4 + w, y1: 4 + h };
    btn.style.left = Math.round(pick.x0) + 'px';
    btn.style.top = Math.round(pick.y0) + 'px';
  }
  function m44TrackSelX() {
    var btn = m44El('m44SelX');
    if (!btn) return;
    var show = false, box = null, inst = null;
    try {
      if (!m44OverlayOpen() && typeof tool !== 'undefined' && tool === 'pan' && selected && selected.kind === 'inst') {
        inst = instByUid(selected.id);
        if (inst) {
          box = m44SelBox(inst);
          var vp0 = viewport.getBoundingClientRect();
          if (box && box.maxX > -16 && box.minX < vp0.width + 16 && box.maxY > -16 && box.minY < vp0.height + 16) show = true;
        }
      }
    } catch (e0) {}
    try {
      if (btn.hidden !== !show) btn.hidden = !show;
      if (show) {
        var vp = viewport.getBoundingClientRect();
        m44PosSelX(btn, vp, box);
        if (btn.getAttribute && btn.getAttribute('data-uid') !== (inst ? inst.uid : '')) {
          btn.setAttribute('data-uid', inst ? inst.uid : '');
          m44Stat.selXShown++;
        }
      }
    } catch (e1) {}
  }

  /* ---------------- 8) pan(선택) 모드에서 벽·문·바닥 타일 탭 → 선택 ---------------- */
  function m44IsUiTarget(e) {
    try {
      var tg = e && e.target;
      if (!tg || tg === viewport) return false;
      if (tg.id === 'm3Canvas' || tg.id === 'mapCanvas' || tg.tagName === 'CANVAS') return false;
      if (tg.closest) return !!tg.closest('button, .inspect-panel, .alert-strip, .guide-pill, .hire-hint, .toast, .m34-ctxbar, #m43Cancel, .side-tools, #haDiagBadge');
    } catch (er) {}
    return false;
  }
  function m44AfterTapUp(e) {
    var tp = m44Tap; m44Tap = null;
    if (!tp || !e || e.pointerId !== tp.id) return;
    var dx = (e.clientX || 0) - tp.x, dy = (e.clientY || 0) - tp.y;
    if (Math.sqrt(dx * dx + dy * dy) > 8) return;
    if (typeof tool === 'undefined' || tool !== 'pan') return;
    if (typeof selected !== 'undefined' && selected) return;   /* 원래 선택(손님·직원·가구·구역)이 처리 */
    var v = (typeof window !== 'undefined') ? window.__HA_VIEW3D__ : null;
    if (!v || !v.screenToTile || typeof G === 'undefined' || !G || !G.tiles) return;
    var vp = viewport.getBoundingClientRect();
    var tt = v.screenToTile((e.clientX || 0) - vp.left, (e.clientY || 0) - vp.top);
    if (!tt || !m44InBounds(tt.x, tt.y)) return;
    var t = G.tiles[tt.y][tt.x];
    if (!t) return;
    if (t.wall || t.door || (t.floor !== 'grass' && t.floor !== 'road')) {
      selected = { kind: 'tile', x: tt.x, y: tt.y };
      m44Last.sel = { kind: 'tile', x: tt.x, y: tt.y };
      try { updateInspector(); } catch (e1) {}
      try { updateHud(); } catch (e2) {}
      try { AudioFX.play('tap'); } catch (e3) {}
    }
  }
  function m44WrapView() {
    var v = null;
    try { v = (typeof window !== 'undefined') ? window.__HA_VIEW3D__ : null; } catch (e0) {}
    if (!v || v.__m44Wrapped) return;
    var oDown = v.pointerDown, oUp = v.pointerUp, oCancel = v.pointerCancel, oRender = v.render;
    v.pointerDown = function (e) {
      try {
        if (e && !m44IsUiTarget(e) && typeof tool !== 'undefined' && tool === 'pan') m44Tap = { id: e.pointerId, x: e.clientX || 0, y: e.clientY || 0 };
        else m44Tap = null;
      } catch (er0) { m44Tap = null; }
      return oDown.apply(this, arguments);
    };
    v.pointerUp = function (e) {
      var r = oUp.apply(this, arguments);
      try { m44AfterTapUp(e); } catch (er1) {}
      return r;
    };
    v.pointerCancel = function (e) { m44Tap = null; return oCancel.apply(this, arguments); };
    v.render = function (dt) {
      var r = oRender.apply(this, arguments);
      try { m44TrackSelX(); } catch (er2) {}
      return r;
    };
    v.__m44Wrapped = true;
    try { m44TrackSelX(); } catch (er3) {}
  }

  /* ---------------- 9) 클릭 처리 ---------------- */
  function m44BindClicks() {
    var d = m44Dom();
    if (!d || !d.addEventListener) return;
    d.addEventListener('click', function (e) {
      var tg = e && e.target;
      if (!tg || !tg.closest) return;
      try {
        if (tg.closest('#m44SelX')) {
          var uid = null;
          try { if (selected && selected.kind === 'inst') uid = selected.id; } catch (e0) {}
          if (uid) m44DeleteInst(uid, 'x');
          return;
        }
        if (tg.closest('#m44UndoBtn')) { m44Undo(); return; }
        var del = tg.closest('[data-m44del]');
        if (del) {
          var v = (del.getAttribute ? del.getAttribute('data-m44del') : '') || '';
          if (v.indexOf('inst:') === 0) m44DeleteInst(v.slice(5), 'ctx');
          else if (v.indexOf('zone:') === 0) m44DeleteZone(v.slice(5));
          else if (v.indexOf('tile:') === 0) { var p = v.slice(5).split(','); m44DeleteTile(parseInt(p[0], 10), parseInt(p[1], 10)); }
          return;
        }
        if (tg.closest('[data-m44cancel]')) {
          try { selected = null; } catch (e1) {}
          try { updateInspector(); } catch (e2) {}
          try { updateHud(); } catch (e3) {}
          try { AudioFX.play('tap'); } catch (e4) {}
          return;
        }
      } catch (eX) { try { console.error('[M4.4] click', eX); } catch (eY) {} }
    });
  }

  /* ---------------- 10) 기존 래퍼 연결 ---------------- */
  try {
    tryPlaceItem = m44WrapMut(tryPlaceItem, function (itemId) {
      var def = (typeof ITEM_BY_ID !== 'undefined') ? ITEM_BY_ID[itemId] : null;
      return { kind: 'place', itemId: itemId, name: def ? def.name : (itemId || '가구'), emoji: def ? def.emoji : '🛋️' };
    });
    paintTile = m44WrapMut(paintTile, function (tx, ty, kind) { return { kind: 'paint', paintKind: kind, tx: tx, ty: ty }; });
    demolishTile = m44WrapMut(demolishTile, function (tx, ty) { return { kind: 'delTile', tx: tx, ty: ty }; });
    paintZone = m44WrapMut(paintZone, function (type) { return { kind: 'zone', zoneType: type }; });
    eraseZone = m44WrapMut(eraseZone, function (zid) {
      var z = null; try { z = zoneById(zid); } catch (e) {}
      return { kind: 'delZone', name: z ? z.name : '구역' };
    });
    demolishInstance = m44WrapMut(demolishInstance, function (inst) {
      var d = (inst && typeof ITEM_BY_ID !== 'undefined') ? ITEM_BY_ID[inst.itemId] : null;
      return { kind: 'delInst', name: d ? d.name : '가구' };
    });
  } catch (eWrapMut44) {}

  try {
    if (typeof showToast === 'function') {
      var __m44PrevToast = showToast;
      showToast = function (msg) {
        try { if (m44PendingOpen) m44PendingToast = true; m44ClearUndoUi(); } catch (e0) {}
        return __m44PrevToast(msg);
      };
    }
  } catch (eToast44) {}

  try {
    if (typeof m34UpdateCtxBar === 'function') {
      var __m44PrevCtxBar = m34UpdateCtxBar;
      m34UpdateCtxBar = function () {
        var r = __m44PrevCtxBar();
        try { m44SyncCtx(); } catch (e1) {}
        return r;
      };
    }
  } catch (eCtx44) {}

  try {
    if (typeof updateHud === 'function') {
      var __m44PrevHud = updateHud;
      updateHud = function () {
        var r = __m44PrevHud();
        try { m44SyncCtx(); } catch (e1) {}
        try { m44TrackSelX(); } catch (e2) {}
        return r;
      };
    }
  } catch (eHud44) {}

  try {
    var H44 = (typeof window !== 'undefined') ? window.__HA_M34_H__ : null;
    if (H44 && typeof H44.bootAfter === 'function') {
      var __m44PrevBoot = H44.bootAfter;
      H44.bootAfter = function () {
        try { __m44PrevBoot(); } catch (e) {}
        try { m44WrapView(); } catch (e2) {}
        try { m44SyncCtx(); } catch (e3) {}
        try { m44TrackSelX(); } catch (e4) {}
      };
    }
  } catch (eB44) {}
  try { m44BindClicks(); } catch (eBC44) {}

  /* ---------------- 11) 테스트 · 진단 API ---------------- */
  try {
    if (typeof window !== 'undefined') {
      window.__HA_M44__ = {
        undoTimeoutMs: M44_UNDO_MS,
        deleteInst: m44DeleteInst,
        deleteTile: m44DeleteTile,
        deleteZone: m44DeleteZone,
        undo: m44Undo,
        refundOf: m44InstRefund,
        tileRefund: function (x, y) { try { return m44TileRefund(G.tiles[y][x]); } catch (e) { return 0; } },
        stats: function () { return Object.assign({}, m44Stat); },
        last: function () { return m44Last; },
        undoState: function () {
          if (!m44ActiveUndo) return null;
          var r = m44ActiveUndo;
          return { kind: (r.meta || {}).kind || '', dCash: r.dCash, dCapex: r.dCapex, dRefunds: r.dRefunds, tiles: r.tiles.length,
            instAdded: r.instAdded.length, instRemoved: r.instRemoved.length, zonesAdded: r.zonesAdded.length, zonesRemoved: r.zonesRemoved.length,
            zonesChanged: (r.zonesChanged || []).length };
        },
        undoBtn: function () {
          var b = m44El('m44UndoBtn');
          if (!b) return null;
          var r = b.getBoundingClientRect();
          return { text: (b.textContent || '').replace(/\s+/g, ' ').trim(), w: Math.round(r.width), h: Math.round(r.height), x0: Math.round(r.left), y0: Math.round(r.top) };
        },
        selX: function () {
          var b = m44El('m44SelX');
          if (!b) return null;
          var r = b.getBoundingClientRect();
          return { hidden: !!b.hidden, x0: Math.round(r.left), y0: Math.round(r.top), x1: Math.round(r.right), y1: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height), uid: b.getAttribute ? (b.getAttribute('data-uid') || '') : '' };
        },
        ctx: function () {
          var bar = m44El('m34CtxBar');
          if (!bar) return null;
          var del = null;
          try { del = bar.querySelector('[data-m44del]'); } catch (e) {}
          return {
            hidden: !!bar.hidden,
            text: ((bar.innerText || bar.textContent || '') + '').replace(/\s+/g, ' ').trim(),
            del: del && del.dataset ? (del.dataset.m44del || '') : '',
            delText: del ? ((del.textContent || '') + '').replace(/\s+/g, ' ').trim() : ''
          };
        },
        sel: function () { try { return (typeof selected !== 'undefined' && selected) ? JSON.parse(JSON.stringify(selected)) : null; } catch (e) { return null; } },
        sync: function () { try { m44SyncCtx(); m44TrackSelX(); } catch (e) {} return true; },
        active: function () { return !!(typeof window !== 'undefined' && window.__M44_ACTIVE__); },
        pushAdvanced: function () { return m44FinalizePending(); },
        batch: m44Batch
      };
    }
  } catch (eAPI44) {}
