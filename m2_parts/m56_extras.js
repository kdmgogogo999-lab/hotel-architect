
  /* ==================================================================
   * M5.7 — 단발 확정형 설치 · 연속 토글(기본 OFF) · 설치 중 화면 이동 분리
   *   (동명님 2026-12-27 셋톡 #412: "벽이고 가구고 연속으로 계속 생겨서 컨트롤 안 돼
   *     이거 하나 만들고 확정 이런 식으로 해. 그리고 설치할 때 화면 이동 불편 없이 하는 법 해봐")
   *   ① 배치 도구(벽·문·바닥·철거·가구·구역) 선택 → 반투명 고스트 1개만 표시
   *      · 확정 전 돈 차감 0 · 저장 반영 0 · 드래그/탭으로 고스트 이동(가능=파랑 / 불가=빨강)
   *      · 하단 액션 바: [🔁 연속 OFF|ON] [✅ 확정] [✕ 취소]
   *      · 단발(기본): ✅ 확정 후 자동 선택 해제(pan 복귀) · ✕ 취소 / 다른 도구 탭 → 고스트만 사라짐
   *      · 🔁 연속 토글(기본 OFF): 직접 켠 경우에만 확정 후 도구 유지 · 다른 탭/도구·방 나가면 OFF 복귀
   *      · 확정 직후 5초 ↩ 되돌리기 토스트(M4.4 undo 그대로 사용)
   *   ② 설치 중 화면 이동:
   *      · 1손가락 드래그/탭 = 고스트 이동 전용 (카메라 이동 0px)
   *      · 2손가락 드래그/핀치 = 카메라 화면 이동 / 확대·축소 분리(M4.3 핀치와 동일 감각)
   *      · 화면 가장자리 40px 안으로 고스트를 끌면 부드러운 자동 팬(최대 200px/s 과속 제한)
   *      · 확정 순간 카메라 위치·줌 그대로 유지 · 터치 드래그 시 고스트를 손가락 위 36px에 띄움
   *   ③ 원샷 시설(프리셋) 확정 버튼도 같은 '✅ 확정 / ✕ 취소' 문구로 통일
   *      (프리셋 확정 후에도 단발이면 pan 복귀 — m55 복도 자동 연결 흐름 유지)
   * ================================================================== */
  try { if (typeof window !== 'undefined') window.__M56_ACTIVE__ = true; } catch (eM56A) {}

  var M56_TOUCH_LIFT = 36;     /* 터치 드래그 시 고스트를 손가락 위로 띄우는 픽셀 */
  var M56_EDGE = 40;           /* 가장자리 자동 팬 판정 40px */
  var M56_EDGE_MAX = 200;      /* 자동 팬 최대 속도 px/s (과속 제한) */
  var M56_HINT = '👆 고스트 이동 · 두 손가락 화면 이동 · ✅ 확정';

  var m56Stat = { sessions: 0, confirms: 0, cancels: 0, wall: 0, door: 0, floor: 0, demolish: 0, item: 0, zone: 0, preset: 0,
    continuousOn: 0, continuousOff: 0, edgePans: 0, edgePanPx: 0, pinches: 0, drags: 0, touchDrags: 0, camMoves: 0, pinchRestores: 0 };
  var m56Last = { confirm: null, cancel: null, toggle: null, drag: null, edge: null, pinch: null, pinchRestore: null };

  var m56Sess = null;          /* 현재 단발 확정 세션 {tool, kind, itemId, x, y, rect, anchor} */
  var m56GRef = null;          /* 게임 객체 참조(새 게임/불러오기 감지 → 연속 OFF) */
  var m56Continuous = false;   /* 🔁 연속 토글 (기본 OFF) */
  var m56ContSig = '';         /* 연속 ON 일 때의 도구 서명 */
  var m56Ptrs = new Map();     /* m56 가로채기 중인 포인터 */
  var m56Drag = null;
  var m56Pinch = null;
  var m56Edge = { on: false, vx: 0, vy: 0, raf: 0, last: 0, movedPx: 0 };
  var m56LastGhost = null;
  var m56PrePinchGhost = null;   /* M5.7 P1 → M5.7.1 — 2손가락 핀치 시작 전 고스트 '세션 상태 전체'(위치·크기·회전·anchor) 보존 (6종 공통) */
  var m56BarHtmlCache = '';
  var m56LastHover = null;

  function m56Esc(v) { return (typeof esc === 'function') ? esc(v) : String(v === null || v === undefined ? '' : v); }
  function m56View() { return (typeof view3d !== 'undefined' && view3d) ? view3d : null; }
  function m56InB(x, y) { return !!G && x >= 0 && y >= 0 && x < G.cols && y < G.rows; }
  function m56Now() { return Date.now(); }
  function m56LocalXY(e) { var r = viewport.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  function m56Deep(o) { try { return JSON.parse(JSON.stringify(o)); } catch (e) { return null; } }
  function m56Key(x, y) { return x + ',' + y; }

  /* ---------------- 1) 배치 도구 판별 · 세션 ---------------- */
  function m56KindOf(t) {
    if (typeof t !== 'string') return null;
    try {
      if (t.indexOf('item:') === 0) return ITEM_BY_ID[t.slice(5)] ? 'item' : null;
      if (t === 'wall' || t === 'door' || t === 'demolish') return t;
      if (t.indexOf('floor:') === 0) return FLOORS[t.slice(6)] ? 'floor' : null;
      if (t.indexOf('zone:') === 0) return ZONE_TYPES[t.slice(5)] ? 'zone' : null;
    } catch (e) {}
    return null;
  }
  function m56CenterTile() {
    var v = m56View(); var cs = (v && v.camState) ? v.camState() : null;
    var cx = cs ? Math.round(cs.tx) : Math.floor(G.cols / 2);
    var cy = cs ? Math.round(cs.tz) : Math.floor(G.rows / 2);
    cx = Math.max(0, Math.min(G.cols - 1, cx)); cy = Math.max(0, Math.min(G.rows - 1, cy));
    return { x: cx, y: cy };
  }
  function m56DefaultZoneSize(type) {
    var zt = (typeof ZONE_TYPES !== 'undefined') ? ZONE_TYPES[type] : null;
    var min = (zt && zt.minCells) || 4;
    if (min <= 2) return { w: 2, h: 1 };
    if (min <= 4) return { w: 2, h: 2 };
    if (min <= 6) return { w: 3, h: 2 };
    return { w: 3, h: 3 };
  }
  function m56InitSession(t) {
    var kind = m56KindOf(t); if (!kind) return null;
    var c = m56CenterTile();
    var s = { tool: t, kind: kind, itemId: kind === 'item' ? t.slice(5) : null, x: c.x, y: c.y, rect: null, anchor: null, moved: 0, at: m56Now() };
    if (kind === 'zone') {
      var sz = m56DefaultZoneSize(t.slice(5));
      var x1 = Math.max(0, Math.min(G.cols - sz.w, c.x - Math.floor((sz.w - 1) / 2)));
      var y1 = Math.max(0, Math.min(G.rows - sz.h, c.y - Math.floor((sz.h - 1) / 2)));
      s.rect = { x1: x1, y1: y1, x2: x1 + sz.w - 1, y2: y1 + sz.h - 1 };
    }
    m56Stat.sessions++;
    return s;
  }

  /* ---------------- 2) 고스트 평가 (설치 가능/불가 + 라벨) ---------------- */
  function m56PaintGhostAt(kind, t, x, y) {
    if (!m56InB(x, y)) return { ok: false, label: '❌ 부지 밖이에요', cells: [[x, y]], kind: kind };
    var tt = G.tiles[y][x];
    var kk = key2(x, y);
    if (kind === 'wall') {
      if (tt.wall || tt.door) return { ok: false, label: '❌ 벽·문이 있는 자리예요', cells: [[x, y]], kind: 'wall' };
      if (tt.floor === 'road') return { ok: false, label: '❌ 도로 위에는 지을 수 없어요', cells: [[x, y]], kind: 'wall' };
      if (INST_AT.has(kk)) return { ok: false, label: '❌ 가구가 있는 자리예요', cells: [[x, y]], kind: 'wall' };
      if (G.cash < WALL_COST) return { ok: false, label: '💰 코인 부족 · 벽 ' + WALL_COST.toLocaleString() + '원', cells: [[x, y]], kind: 'wall' };
      return { ok: true, label: '🧱 벽 1칸 · ' + WALL_COST.toLocaleString() + '원', cells: [[x, y]], kind: 'wall', cost: WALL_COST };
    }
    if (kind === 'door') {
      if (tt.door) return { ok: false, label: '❌ 이미 문이 있는 자리예요', cells: [[x, y]], kind: 'door' };
      if (tt.floor === 'road') return { ok: false, label: '❌ 도로 위에는 문을 달 수 없어요', cells: [[x, y]], kind: 'door' };
      if (INST_AT.has(kk)) return { ok: false, label: '❌ 가구가 있는 자리예요', cells: [[x, y]], kind: 'door' };
      if (G.cash < DOOR_COST) return { ok: false, label: '💰 코인 부족 · 문 ' + DOOR_COST.toLocaleString() + '원', cells: [[x, y]], kind: 'door' };
      return { ok: true, label: '🚪 문 1칸 · ' + DOOR_COST.toLocaleString() + '원', cells: [[x, y]], kind: 'door', cost: DOOR_COST };
    }
    if (kind === 'floor') {
      var f = t.slice(6); var ff = FLOORS[f];
      if (!ff) return { ok: false, label: '❌ 알 수 없는 바닥', cells: [[x, y]], kind: 'floor' };
      if (tt.floor === 'road') return { ok: false, label: '❌ 도로 위에는 칠할 수 없어요', cells: [[x, y]], kind: 'floor' };
      if (tt.floor === f) return { ok: false, label: '❌ 이미 같은 바닥이에요', cells: [[x, y]], kind: 'floor' };
      if (G.cash < ff.cost) return { ok: false, label: '💰 코인 부족 · ' + ff.name + ' ' + ff.cost.toLocaleString() + '원', cells: [[x, y]], kind: 'floor' };
      return { ok: true, label: (ff.emoji || '🎨') + ' ' + ff.name + ' 1칸 · ' + ff.cost.toLocaleString() + '원', cells: [[x, y]], kind: 'floor', cost: ff.cost };
    }
    if (kind === 'demolish') {
      var inst = null; try { inst = itemAt(x, y); } catch (e) { inst = null; }
      var refund = 0, what = '';
      if (inst) { refund = m43InstRefund(inst); what = '가구'; }
      else if (tt.door) { refund = tt.pd ? Math.floor(DOOR_COST * DEMOLISH_REFUND) : 0; what = '문'; }
      else if (tt.wall) { refund = tt.pw ? Math.floor(WALL_COST * DEMOLISH_REFUND) : 0; what = '벽'; }
      else if (tt.floor !== 'grass' && tt.floor !== 'road') { refund = tt.pf ? Math.floor((FLOORS[tt.floor] ? FLOORS[tt.floor].cost : 0) * DEMOLISH_REFUND) : 0; what = '바닥'; }
      else return { ok: false, label: '🔨 철거할 것이 없어요', cells: [[x, y]], kind: 'demolish' };
      return { ok: true, label: '🔨 ' + what + ' 철거 · 환급 ' + refund.toLocaleString() + '원', cells: [[x, y]], kind: 'demolish', refund: refund };
    }
    return { ok: false, label: '❌ 알 수 없는 도구', cells: [[x, y]], kind: kind };
  }

  function m56RenderGhost() {
    try {
      var s = m56Sess;
      if (!s) { m56LastGhost = null; return; }
      if (s.kind === 'item') {
        m43UpdateItemGhost(s.x, s.y);
        var g = (typeof window !== 'undefined') ? window.__M43_GHOST__ : null;
        if (g && g.ok) {
          var def = ITEM_BY_ID[s.itemId];
          if (def && G.cash < def.price) {
            var g2 = {}; for (var k in g) g2[k] = g[k];
            g2.ok = false; g2.label = '💰 코인 부족 · ' + def.name + ' ' + def.price.toLocaleString() + '원';
            m43SetGhost(g2); g = g2;
          }
        }
        m56LastGhost = g ? m56Deep(g) : null;
        return;
      }
      if (s.kind === 'zone') {
        var zg = m43ZoneRectGhost({ x: s.rect.x1, y: s.rect.y1 }, { x: s.rect.x2, y: s.rect.y2 }, s.tool);
        m43SetGhost(zg);
        m56LastGhost = zg;
        return;
      }
      var pg = m56PaintGhostAt(s.kind, s.tool, s.x, s.y);
      var gg = { show: true, ok: !!pg.ok, kind: pg.kind, cells: pg.cells, label: pg.label, m56: true };
      m43SetGhost(gg);
      m56LastGhost = pg;
    } catch (e) { m56LastGhost = null; }
  }

  /* ---------------- 3) 세션 동기화 · 연속 토글 ---------------- */
  function m56ToolSig() {
    try { if (m43Preset) return 'preset:' + (m43Preset.key || ''); } catch (e) {}
    return (typeof tool === 'string') ? tool : '';
  }
  function m56SetContinuous(v, why) {
    var on = !!v;
    if (on === m56Continuous) {
      if (on) m56ContSig = m56ToolSig();
      return;
    }
    m56Continuous = on;
    m56ContSig = on ? m56ToolSig() : '';
    if (on) m56Stat.continuousOn++;
    else if (why !== 'user') m56Stat.continuousOff++;
    try {
      var b = document.getElementById('m56ContBtn');
      if (b) {
        if (b.classList) b.classList.toggle('on', on);
        if (b.setAttribute) b.setAttribute('aria-pressed', on ? 'true' : 'false');
        var txt = on ? '🔁 연속 ON' : '🔁 연속 OFF';
        if (b.textContent !== txt) b.textContent = txt;
      }
    } catch (e) {}
    m56Last.toggle = { on: on, why: why || '', at: m56Now() };
  }
  function m56ResetContinuous(why) { if (m56Continuous) m56SetContinuous(false, why || 'auto'); }

  function m56Watch() {
    try {
      if (typeof G === 'undefined' || !G || !G.tiles) return;
      if (m56GRef !== G) { m56GRef = G; m56Sess = null; m56StopEdge(); m56Drag = null; m56Pinch = null; m56PrePinchGhost = null; m56Ptrs = new Map(); m56ResetContinuous('newgame'); m56BarHtmlCache = ''; }
      if (m56Continuous && m56ToolSig() !== m56ContSig) m56ResetContinuous('ctx');
      if (m43Preset) {
        if (m56Sess) { m56Sess = null; m56LastGhost = null; m56StopEdge(); m56Drag = null; m56BarHtmlCache = ''; m571ConfirmChrome(false); }
        return;
      }
      var t = (typeof tool === 'string') ? tool : '';
      var kind = m56KindOf(t);
      if (!kind) {
        if (m56Sess) {
          m56Sess = null; m56LastGhost = null;
          try { m43SetGhost(null); } catch (e0) {}
          try { m43ItemOverride = null; } catch (e1) {}
          try { m43HoverTile = null; } catch (e2) {}
          try { window.__M43_ITEM_PLAN__ = null; } catch (e3) {}
          m56StopEdge(); m56Drag = null; m56BarHtmlCache = '';
          m571ConfirmChrome(false);
        }
        return;
      }
      if (m56Sess && m56Sess.tool === t) return;
      m56Sess = m56InitSession(t);
      m56RenderGhost();
    } catch (e) {}
  }

  /* ---------------- 3-b) M5.7.1 — 확정 바 활성 중 다음 목표 알약(guidePill) 접기 ---------------- */
  /* 확정 바가 떠 있는 동안에는 '다음 목표' 카드가 월드 타일을 가리지 않도록 숨기고, 해제되면 그대로 원복한다. */
  function m571ConfirmChrome(on) {
    try {
      var vp = document.getElementById('viewport');
      if (vp && vp.classList) vp.classList.toggle('m571-confirm-on', !!on);
    } catch (e) {}
  }

  /* ---------------- 4) 하단 액션 바 (연속 토글 · ✅ 확정 · ✕ 취소) ---------------- */
  function m56ToggleBtnHtml() {
    return '<button type="button" class="m56-contbtn' + (m56Continuous ? ' on' : '') + '" id="m56ContBtn" aria-pressed="' + (m56Continuous ? 'true' : 'false') + '" aria-label="연속 설치 토글">' + (m56Continuous ? '🔁 연속 ON' : '🔁 연속 OFF') + '</button>';
  }
  function m56BarModel() {
    var s = m56Sess; if (!s) return null;
    var g = m56LastGhost || (typeof window !== 'undefined' ? window.__M43_GHOST__ : null) || {};
    var ok = !!(g && g.ok);
    var info = (g && g.label) ? String(g.label) : '';
    var confirmTxt = '✅ 확정';
    var disabled = !ok;
    var rotBtn = '';
    if (s.kind === 'item') {
      var def = ITEM_BY_ID[s.itemId];
      if (ok && def) info = (def.emoji || '🛋️') + ' ' + def.name + ' · ' + def.price.toLocaleString() + '원';
      rotBtn = '<button type="button" class="m43-rotbtn2" id="m43RotBtn">' + ((m43ItemOverride === null || m43ItemOverride === undefined) ? '↻ 자동' : ('↻ 회전 ' + m43ItemOverride)) + '</button>';
      if (ok && def) confirmTxt = '✅ 확정 (' + def.price.toLocaleString() + '원)';
    } else if (s.kind === 'zone') {
      confirmTxt = '✅ 확정';
    } else if (s.kind === 'demolish') {
      confirmTxt = '✅ 확정';
    } else if (ok && g && typeof g.cost === 'number') {
      confirmTxt = '✅ 확정 (' + g.cost.toLocaleString() + '원)';
    }
    var html = '<span class="m43-bar-info">' + m56Esc(info) + '</span>' + rotBtn + m56ToggleBtnHtml() +
      '<button type="button" class="m43-buildbtn" id="m43BuildBtn"' + (disabled ? ' disabled' : '') + '>' + m56Esc(confirmTxt) + '</button>' +
      '<button type="button" class="m43-xbtn" id="m43BarX" aria-label="취소">✕ 취소</button>';
    return { ok: ok, disabled: disabled, confirmTxt: confirmTxt, info: info, continuous: m56Continuous, html: html };
  }
  function m56RenderOwnBar() {
    var bar = document.getElementById('m43Bar'); if (!bar) return;
    var model = m56BarModel(); if (!model) return;
    if (m56BarHtmlCache !== model.html || bar.innerHTML !== model.html) {
      bar.innerHTML = model.html; m56BarHtmlCache = model.html;
    }
    if (bar.hidden) bar.hidden = false;
    var dock = bar.parentNode;
    if (dock && dock.classList) dock.classList.toggle('m56-on', true);
    m571ConfirmChrome(true);
    try { m43BarSig = ''; } catch (e) {}
  }
  function m56PostPresetBar() {
    try {
      var bar = document.getElementById('m43Bar'); if (!bar) return;
      var dock = bar.parentNode; if (dock && dock.classList) dock.classList.toggle('m56-on', false);
      m571ConfirmChrome(!!m43Preset);
      if (!m43Preset) return;
      var p = m43Preset.preset, q = m43Preset.quote;
      var ok = !!(q && q.ok), cashOk = ok && G.cash >= q.total;
      var bld = bar.querySelector('#m43BuildBtn');
      if (bld) {
        var txt = ok ? ('✅ 확정 (' + q.total.toLocaleString() + '원)') : '✅ 확정';
        if (ok && !cashOk) txt = '💰 코인 부족 (' + q.total.toLocaleString() + '원)';
        if (bld.textContent !== txt) bld.textContent = txt;
      }
      var x = bar.querySelector('#m43BarX');
      if (x && x.textContent !== '✕ 취소') x.textContent = '✕ 취소';
    } catch (e) {}
  }

  /* ---------------- 5) 세션 종료 · 취소 · 확정 ---------------- */
  function m56EndSession() {
    m56Sess = null; m56LastGhost = null;
    try { m43SetGhost(null); } catch (e0) {}
    try { tool = 'pan'; } catch (e1) {}
    try { itemRot = 0; } catch (e2) {}
    try { m43ItemOverride = null; } catch (e3) {}
    try { m43HoverTile = null; } catch (e4) {}
    try { m43ItemSession = null; } catch (e5) {}
    try { window.__M43_ITEM_PLAN__ = null; } catch (e6) {}
    m56StopEdge(); m56Drag = null; m56Pinch = null; m56PrePinchGhost = null; m56Ptrs = new Map();
    m56BarHtmlCache = '';
    try { m43BarSig = ''; } catch (e7) {}
    m571ConfirmChrome(false);
    try {
      var bar = document.getElementById('m43Bar');
      if (bar) { bar.hidden = true; bar.innerHTML = ''; var dock = bar.parentNode; if (dock && dock.classList) dock.classList.toggle('m56-on', false); }
    } catch (e8) {}
  }
  function m56Cancel() {
    try {
      if (m43Preset) {
        m56ResetContinuous('cancel');
        try { m43CancelPreset(false); } catch (e0) {}
        return true;
      }
      if (!m56Sess) return false;
      m56Stat.cancels++;
      m56Last.cancel = { tool: m56Sess.tool, kind: m56Sess.kind, at: m56Now() };
      m56EndSession();
      m56ResetContinuous('cancel');
      try { renderStrip(); } catch (e1) {}
      try { updateHud(); } catch (e2) {}
      try { showToast('설치를 취소했어요'); } catch (e3) {}
      return true;
    } catch (e) { return false; }
  }
  function m56ToggleContinuous() {
    if (!m56Sess && !m43Preset) return false;
    m56SetContinuous(!m56Continuous, 'user');
    try { m43UpdateBar(); } catch (e) {}
    return true;
  }

  function m56ConfirmPreset() {
    var p = m43Preset.preset, rect = m43Preset.rect, key = m43Preset.key, q = m43Preset.quote;
    if (!p || !rect) return null;
    if (!q || !q.ok) { try { showToast('❌ ' + ((q && q.reason) || '여기엔 지을 수 없어요')); } catch (e) {} return null; }
    if (G.cash < q.total) { try { showToast('코인이 부족해요 (' + p.name + ' ' + q.total.toLocaleString() + '원)'); } catch (e2) {} return null; }
    var res = null;
    try { res = m43ApplyPreset(p, rect); } catch (e3) { res = null; }
    if (!res) return null;
    m56Stat.confirms++; m56Stat.preset++;
    m56Last.confirm = { kind: 'preset', key: key, rect: m56Deep(rect), total: q.total, zoneId: res.zone ? res.zone.id : null, at: m56Now(), continuous: m56Continuous };
    try {
      m43Preset = null; m43PresetDrag = null;
      m43SetGhost(null);
      tool = 'pan';
    } catch (e4) {}
    m56ResetContinuous('presetSingle');
    try { m43UpdateBar(); } catch (e5) {}
    try { renderStrip(); } catch (e6) {}
    try { updateHud(); } catch (e7) {}
    return res;
  }

  function m56Confirm() {
    try { m56Watch(); } catch (e0) {}
    if (m43Preset && m43Preset.rect) return m56ConfirmPreset();
    var s = m56Sess; if (!s) return null;
    var res = null;
    try {
      if (s.kind === 'item') {
        var def = ITEM_BY_ID[s.itemId];
        var plan = m43PlanItem(s.itemId, s.x, s.y, m43ItemOverride);
        if (!plan || !plan.ok) { try { showToast('❌ ' + ((plan && plan.reason) || '여기엔 놓을 수 없어요')); } catch (e1) {} return null; }
        if (G.cash < (def ? def.price : 0)) { try { showToast('코인이 부족해요 (' + (def ? def.name : '가구') + ' ' + (def ? def.price.toLocaleString() : '0') + '원)'); } catch (e2) {} return null; }
        var itres = m43CommitItem(s.x, s.y);
        if (!itres) return null;
        m56Stat.confirms++; m56Stat.item++;
        m56Last.confirm = { kind: 'item', itemId: s.itemId, x: plan.x, y: plan.y, rot: plan.rot, uid: itres.uid, at: m56Now(), continuous: m56Continuous };
        res = { ok: true, kind: 'item', uid: itres.uid, x: plan.x, y: plan.y };
      } else if (s.kind === 'wall' || s.kind === 'door' || s.kind === 'floor') {
        var pg = m56PaintGhostAt(s.kind, s.tool, s.x, s.y);
        if (!pg.ok) { try { showToast(pg.label); } catch (e3) {} return null; }
        var kindTool = (s.kind === 'floor') ? s.tool : s.kind;
        var okp = false;
        try { okp = paintTile(s.x, s.y, kindTool); } catch (e4) { okp = false; }
        if (!okp) { try { m56RenderGhost(); } catch (e5) {} return null; }
        try { AudioFX.play('place'); } catch (e6) {}
        try { addFloat((s.x + 0.5) * TILE, s.y * TILE, s.kind === 'wall' ? '🧱 벽' : (s.kind === 'door' ? '🚪 문' : '🎨 바닥'), '#3d7fd0'); } catch (e7) {}
        m56Stat.confirms++; m56Stat[s.kind]++;
        m56Last.confirm = { kind: s.kind, x: s.x, y: s.y, tool: s.tool, at: m56Now(), continuous: m56Continuous };
        res = { ok: true, kind: s.kind, x: s.x, y: s.y };
      } else if (s.kind === 'demolish') {
        var dg = m56PaintGhostAt('demolish', s.tool, s.x, s.y);
        if (!dg.ok) { try { showToast(dg.label); } catch (e8) {} return null; }
        var okd = false; try { okd = demolishTile(s.x, s.y) !== false; } catch (e9) { okd = false; }
        if (!okd) { try { m56RenderGhost(); } catch (e10) {} return null; }
        try { AudioFX.play('place'); } catch (e11) {}
        m56Stat.confirms++; m56Stat.demolish++;
        m56Last.confirm = { kind: 'demolish', x: s.x, y: s.y, at: m56Now(), continuous: m56Continuous };
        res = { ok: true, kind: 'demolish', x: s.x, y: s.y };
      } else if (s.kind === 'zone') {
        var zg = m43ZoneRectGhost({ x: s.rect.x1, y: s.rect.y1 }, { x: s.rect.x2, y: s.rect.y2 }, s.tool);
        if (!zg || !zg.ok) { try { showToast((zg && zg.label) || '구역을 만들 수 없어요'); } catch (e12) {} return null; }
        var zt = s.tool.slice(5);
        var z = null; try { z = paintZone(zt, s.rect.x1, s.rect.y1, s.rect.x2, s.rect.y2); } catch (e13) { z = null; }
        if (!z) return null;
        m56Stat.confirms++; m56Stat.zone++;
        m56Last.confirm = { kind: 'zone', zoneType: zt, zoneId: z.id, rect: m56Deep(s.rect), at: m56Now(), continuous: m56Continuous };
        res = { ok: true, kind: 'zone', zoneId: z.id };
      }
    } catch (eC) { try { console.error('[M5.7] confirm', eC); } catch (eC2) {} return null; }
    if (!res) return null;
    try {
      if (m56Continuous && m56Sess) {
        m56RenderGhost();
      } else {
        m56EndSession();
        m56ResetContinuous('confirmSingle');
      }
    } catch (eP) {}
    try { m43UpdateBar(); } catch (eB) {}
    try { renderStrip(); } catch (eS) {}
    try { updateHud(); } catch (eH) {}
    return res;
  }

  /* ---------------- 6) 고스트 이동 · 가장자리 자동 팬 · 2손가락 카메라 ---------------- */
  function m56TileAtPoint(p, touch) {
    var v = m56View(); if (!v || !v.screenToTile) return null;
    var lift = touch ? M56_TOUCH_LIFT : 0;
    return v.screenToTile(p.x, p.y - lift);
  }
  function m56PlaceGhostAtTile(x, y) {
    var s = m56Sess; if (!s) return false;
    if (!m56InB(x, y)) return false;
    if (s.kind === 'zone') {
      if (!s.anchor) s.anchor = { x: x, y: y };
      var ax = s.anchor.x, ay = s.anchor.y;
      var nx1 = Math.min(ax, x), ny1 = Math.min(ay, y), nx2 = Math.max(ax, x), ny2 = Math.max(ay, y);
      if (s.rect && s.rect.x1 === nx1 && s.rect.y1 === ny1 && s.rect.x2 === nx2 && s.rect.y2 === ny2) return false;
      s.rect = { x1: nx1, y1: ny1, x2: nx2, y2: ny2 };
    } else {
      if (s.x === x && s.y === y) return false;
      s.x = x; s.y = y;
    }
    s.moved++;
    m56RenderGhost();
    try { m43UpdateBar(); } catch (e0) {}
    return true;
  }
  function m56MoveGhostToPx(px, py, touch) {
    var t = m56TileAtPoint({ x: px, y: py }, touch);
    if (!t) return false;
    return m56PlaceGhostAtTile(t.x, t.y);
  }
  function m56StopEdge() {
    m56Edge.on = false; m56Edge.vx = 0; m56Edge.vy = 0;
    if (m56Edge.raf) { try { cancelAnimationFrame(m56Edge.raf); } catch (e) {} m56Edge.raf = 0; }
  }
  function m56EdgeVec(p) {
    var r = viewport.getBoundingClientRect();
    var m = M56_EDGE; var vx = 0, vy = 0;
    if (p.x < m) vx = -(1 - Math.max(0, p.x) / m);
    else if (p.x > r.width - m) vx = 1 - Math.max(0, (r.width - p.x)) / m;
    if (p.y < m) vy = -(1 - Math.max(0, p.y) / m);
    else if (p.y > r.height - m) vy = 1 - Math.max(0, (r.height - p.y)) / m;
    vx = Math.max(-1, Math.min(1, vx)); vy = Math.max(-1, Math.min(1, vy));
    return { vx: vx * M56_EDGE_MAX, vy: vy * M56_EDGE_MAX };
  }
  function m56EnsureEdgeLoop() {
    if (m56Edge.on) return;
    m56Edge.on = true; m56Edge.movedPx = 0;
    m56Edge.last = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
    var step = function (ts) {
      if (!m56Edge.on) { m56Edge.raf = 0; return; }
      var now = (typeof ts === 'number') ? ts : ((typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now());
      var dt = (now - m56Edge.last) / 1000; if (!(dt > 0)) dt = 0.016; dt = Math.min(0.05, dt);
      m56Edge.last = now;
      if (m56Edge.vx || m56Edge.vy) {
        var v = m56View();
        if (v && v.panByPixels) {
          v.panByPixels(-m56Edge.vx * dt, -m56Edge.vy * dt);
          var px = Math.hypot(m56Edge.vx * dt, m56Edge.vy * dt);
          m56Edge.movedPx += px; m56Stat.edgePanPx += px;
          if (m56Drag && m56Drag.active && !m56Drag.panned) {
            m56Drag.panned = true; m56Stat.edgePans++;
            m56Last.edge = { at: m56Now(), vx: Math.round(m56Edge.vx), vy: Math.round(m56Edge.vy), max: M56_EDGE_MAX };
          }
          if (m56Drag && m56Drag.active) m56MoveGhostToPx(m56Drag.px, m56Drag.py, m56Drag.touch);
        }
      }
      m56Edge.raf = requestAnimationFrame(step);
    };
    try { m56Edge.raf = requestAnimationFrame(step); } catch (e) { m56Edge.on = false; }
  }
  function m56StartPinch() {
    var arr = Array.from(m56Ptrs.values());
    if (arr.length < 2) return;
    var v = m56View(); if (!v || !v.camState || !v.unproject) return;
    var d = Math.max(24, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y));
    var mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
    var cs = v.camState();
    m56Pinch = { d: d, ppuT: cs.ppuT, ground: v.unproject(mx, my), moved: false, cs0: cs };
  }
  function m56PinchMove() {
    var v = m56View(); if (!v || !v.camState || !v.setCam || !m56Pinch) return;
    var arr = Array.from(m56Ptrs.values());
    if (arr.length < 2) return;
    var d = Math.max(1, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y));
    var mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
    v.setCam({ ppuT: m56Pinch.ppuT * (d / m56Pinch.d), snap: true });
    var gnow = v.unproject(mx, my);
    if (gnow && m56Pinch.ground) {
      var cs = v.camState();
      v.setCam({ gx: cs.gx + (m56Pinch.ground.x - gnow.x), gz: cs.gz + (m56Pinch.ground.z - gnow.z), snap: true });
    }
    if (!m56Pinch.moved) { m56Pinch.moved = true; m56Stat.pinches++; m56Stat.camMoves++; }
  }

  /* ---------------- 7) 포인터 처리 (1손가락=고스트 · 2손가락=카메라) ---------------- */
  function m56OnDown(e) {
    if (m43IgnoreTarget(e)) return true;
    var p = m56LocalXY(e);
    m56Ptrs.set(e.pointerId, { x: p.x, y: p.y });
    try { if (viewport.setPointerCapture) viewport.setPointerCapture(e.pointerId); } catch (er) {}
    if (m56Ptrs.size === 1 && m56Sess && !m56Pinch) {
      /* M5.7.1 P1 (GPT #440) — 첫 pointerdown 이 고스트를 새 위치로 옮기기 전의 '세션 상태 전체'를 보존
         (구역 rect/anchor + 벽·문·바닥·가구·철거의 x/y + 가구 회전 override). 6종 모두 2번째 손가락 시 그대로 복원한다. */
      m56PrePinchGhost = { kind: m56Sess.kind, x: m56Sess.x, y: m56Sess.y,
        anchor: m56Sess.anchor ? { x: m56Sess.anchor.x, y: m56Sess.anchor.y } : null,
        rect: m56Sess.rect ? { x1: m56Sess.rect.x1, y1: m56Sess.rect.y1, x2: m56Sess.rect.x2, y2: m56Sess.rect.y2 } : null,
        itemOverride: (typeof m43ItemOverride !== 'undefined') ? m43ItemOverride : null,
        moved: m56Sess.moved || 0, at: m56Now() };
    }
    if (m56Ptrs.size >= 2) {
      m56StopEdge(); m56Drag = null;
      if (m56Ptrs.size === 2) {
        if (m56PrePinchGhost && m56Sess) {
          /* 2번째 손가락 감지 시 핀치 전 고스트 전체 상태(위치·크기·회전·anchor)로 정확히 복원 (구역·벽·문·바닥·가구·철거 6종) */
          if (m56Sess.kind === 'zone') {
            if (m56PrePinchGhost.anchor) m56Sess.anchor = { x: m56PrePinchGhost.anchor.x, y: m56PrePinchGhost.anchor.y };
            if (m56PrePinchGhost.rect) m56Sess.rect = { x1: m56PrePinchGhost.rect.x1, y1: m56PrePinchGhost.rect.y1, x2: m56PrePinchGhost.rect.x2, y2: m56PrePinchGhost.rect.y2 };
          } else if (typeof m56PrePinchGhost.x === 'number' && typeof m56PrePinchGhost.y === 'number') {
            m56Sess.x = m56PrePinchGhost.x; m56Sess.y = m56PrePinchGhost.y;
            if (m56Sess.kind === 'item' && typeof m43ItemOverride !== 'undefined') m43ItemOverride = m56PrePinchGhost.itemOverride;
          }
          if (typeof m56PrePinchGhost.moved === 'number') m56Sess.moved = m56PrePinchGhost.moved;
          m56RenderGhost();
          try { m43UpdateBar(); } catch (eUB) {}
          m56Stat.pinchRestores++;
          var m56After = (m56Sess.kind === 'zone')
            ? (m56Sess.rect ? { x1: m56Sess.rect.x1, y1: m56Sess.rect.y1, x2: m56Sess.rect.x2, y2: m56Sess.rect.y2 } : null)
            : { x: m56Sess.x, y: m56Sess.y, itemOverride: (typeof m43ItemOverride !== 'undefined') ? m43ItemOverride : null };
          m56Last.pinchRestore = { kind: m56Sess.kind,
            before: { x: m56PrePinchGhost.x, y: m56PrePinchGhost.y, anchor: m56PrePinchGhost.anchor, rect: m56PrePinchGhost.rect, itemOverride: m56PrePinchGhost.itemOverride },
            after: m56After, at: m56Now() };
        }
        m56StartPinch();
      }
      return true;
    }
    var touch = (e.pointerType === 'touch' || e.pointerType === 'pen');
    var t = m56TileAtPoint(p, touch);
    m56Drag = { id: e.pointerId, sx: p.x, sy: p.y, px: p.x, py: p.y, touch: touch, moved: false, active: true, panned: false };
    if (t && m56Sess) {
      if (m56Sess.kind === 'zone') {
        m56Sess.anchor = { x: t.x, y: t.y };
        m56Sess.rect = { x1: t.x, y1: t.y, x2: t.x, y2: t.y };
        m56Sess.moved++;
        m56RenderGhost();
        try { m43UpdateBar(); } catch (e0) {}
      } else {
        m56PlaceGhostAtTile(t.x, t.y);
      }
    }
    return true;
  }
  function m56OnMove(e) {
    var p = m56LocalXY(e);
    var cur = m56Ptrs.get(e.pointerId);
    if (!cur) {
      if (e.pointerType === 'mouse' && m56Sess) {
        var hv = m56TileAtPoint(p, false);
        if (hv) m56PlaceGhostAtTile(hv.x, hv.y);
      }
      return true;
    }
    cur.x = p.x; cur.y = p.y;
    if (m56Pinch) { m56PinchMove(); return true; }
    if (m56Ptrs.size >= 2) return true;
    if (m56Drag && m56Drag.id === e.pointerId) {
      var d = m56Drag;
      d.px = p.x; d.py = p.y;
      if (Math.hypot(p.x - d.sx, p.y - d.sy) > 6) d.moved = true;
      m56MoveGhostToPx(p.x, p.y, d.touch);
      var ev = m56EdgeVec(p);
      if (ev.vx || ev.vy) { m56Edge.vx = ev.vx; m56Edge.vy = ev.vy; m56EnsureEdgeLoop(); }
      else if (m56Edge.on) m56StopEdge();
    }
    return true;
  }
  function m56OnUp(e) {
    var p = m56LocalXY(e);
    m56Ptrs.delete(e.pointerId);
    if (m56Ptrs.size === 0) m56PrePinchGhost = null;
    if (m56Pinch) { if (m56Ptrs.size < 2) m56Pinch = null; m56Drag = null; m56StopEdge(); return true; }
    if (m56Drag && m56Drag.id === e.pointerId) {
      m56MoveGhostToPx(p.x, p.y, m56Drag.touch);
      if (m56Drag.moved) {
        m56Stat.drags++; if (m56Drag.touch) m56Stat.touchDrags++;
        m56Last.drag = { moved: true, touch: m56Drag.touch, x: p.x, y: p.y, panned: !!m56Drag.panned, at: m56Now() };
      }
      m56Drag = null;
      m56StopEdge();
      try { m43UpdateBar(); } catch (e0) {}
    }
    return true;
  }
  function m56OnCancel(e) {
    if (e) m56Ptrs.delete(e.pointerId);
    if (m56Ptrs.size < 2) m56Pinch = null;
    if (m56Ptrs.size === 0) m56PrePinchGhost = null;
    m56Drag = null; m56StopEdge();
    return true;
  }

  function m56WrapView() {
    var v = m56View(); if (!v || v.__m56Wrapped) return;
    var oDown = v.pointerDown, oMove = v.pointerMove, oUp = v.pointerUp, oCancel = v.pointerCancel, oLeave = v.pointerLeave;
    function mine() {
      try { m56Watch(); return !!(m56Sess && m56Sess.tool === tool && !m43Preset); } catch (e) { return false; }
    }
    v.pointerDown = function (e) {
      try { if (mine()) return m56OnDown(e); } catch (er) { try { console.error('[M5.7] down', er); } catch (e2) {} }
      return oDown.apply(this, arguments);
    };
    v.pointerMove = function (e) {
      try { if (mine() || m56Ptrs.size || m56Pinch) return m56OnMove(e); } catch (er) { try { console.error('[M5.7] move', er); } catch (e2) {} }
      return oMove.apply(this, arguments);
    };
    v.pointerUp = function (e) {
      try { if (mine() || (e && m56Ptrs.has(e.pointerId))) return m56OnUp(e); } catch (er) { try { console.error('[M5.7] up', er); } catch (e2) {} }
      return oUp.apply(this, arguments);
    };
    v.pointerCancel = function (e) {
      try { if (mine() || m56Ptrs.size || m56Pinch) return m56OnCancel(e); } catch (er) {}
      return oCancel.apply(this, arguments);
    };
    v.pointerLeave = function (e) {
      try { if (mine()) return; } catch (er) {}
      return oLeave.apply(this, arguments);
    };
    v.__m56Wrapped = true;
  }

  /* ---------------- 8) 기존 흐름 훅 ---------------- */
  try {
    var __m56PrevUpdateBar = m43UpdateBar;
    m43UpdateBar = function () {
      try { m56Watch(); } catch (e0) {}
      try { if (m56Sess && !m43Preset) { m56RenderOwnBar(); return; } } catch (e1) {}
      var r = __m56PrevUpdateBar.apply(this, arguments);
      try {
        var bar = document.getElementById('m43Bar');
        var dock = bar && bar.parentNode;
        if (dock && dock.classList) dock.classList.toggle('m56-on', false);
        m571ConfirmChrome(!!m43Preset);
        m56BarHtmlCache = '';
        if (m43Preset) m56PostPresetBar();
      } catch (e2) {}
      return r;
    };
  } catch (eUB56) {}
  try {
    var __m56PrevHintText = m43HintText;
    m43HintText = function () {
      try { if (m56Sess && !m43Preset) return M56_HINT; } catch (e0) {}
      return __m56PrevHintText.apply(this, arguments);
    };
  } catch (eHT56) {}
  try {
    var __m56PrevSetMode = setMode;
    setMode = function (m) {
      try { if (mode !== m) { m56ResetContinuous('mode'); if (m56Sess) m56EndSession(); } } catch (e0) {}
      return __m56PrevSetMode.apply(this, arguments);
    };
  } catch (eSM56) {}
  try {
    document.addEventListener('click', function (e) {
      var tg = e && e.target;
      if (!tg || !tg.closest) return;
      try {
        if (tg.closest('#m56ContBtn')) {
          e.preventDefault(); e.stopPropagation();
          try { m56ToggleContinuous(); } catch (e1) {}
          try { AudioFX.play('tap'); } catch (e2) {}
          return;
        }
        if (tg.closest('#m43BuildBtn')) {
          if (!m43Preset && !m56Sess) return;
          e.preventDefault(); e.stopPropagation();
          try { m56Confirm(); } catch (e3) { try { console.error('[M5.7] confirm', e3); } catch (e4) {} }
          return;
        }
        if (tg.closest('#m43BarX')) {
          if (!m43Preset && !m56Sess) return;
          e.preventDefault(); e.stopPropagation();
          try { m56Cancel(); } catch (e5) {}
          return;
        }
      } catch (eX) {}
    }, true);
  } catch (eClick56) {}
  try {
    var H56 = window.__HA_M34_H__;
    if (H56 && typeof H56.bootAfter === 'function') {
      var __m56PrevBoot = H56.bootAfter;
      H56.bootAfter = function () {
        try { __m56PrevBoot(); } catch (e0) {}
        try { m56WrapView(); } catch (e1) { try { console.error('[M5.7] wrap', e1); } catch (e2) {} }
        try { m56Watch(); } catch (e3) {}
      };
    }
  } catch (eB56) {}

  /* ---------------- 9) 테스트 · 진단 API ---------------- */
  try {
    window.__HA_M56__ = {
      build: 'M6.3.1',
      hint: M56_HINT,
      touchLift: M56_TOUCH_LIFT,
      edgePx: M56_EDGE,
      edgeMax: M56_EDGE_MAX,
      state: function () {
        var s = m56Sess;
        return {
          active: !!s, kind: s ? s.kind : null, tool: s ? s.tool : null,
          currentTool: (typeof tool === 'string') ? tool : '',
          modeNow: (typeof mode === 'string') ? mode : '',
          itemId: s ? s.itemId : null,
          x: s && s.kind !== 'zone' ? s.x : null, y: s && s.kind !== 'zone' ? s.y : null,
          rect: s && s.rect ? { x1: s.rect.x1, y1: s.rect.y1, x2: s.rect.x2, y2: s.rect.y2 } : null,
          anchor: s && s.kind === 'zone' && s.anchor ? { x: s.anchor.x, y: s.anchor.y } : null,
          prePinch: m56PrePinchGhost ? { kind: m56PrePinchGhost.kind, x: m56PrePinchGhost.x, y: m56PrePinchGhost.y,
            anchor: m56PrePinchGhost.anchor, rect: m56PrePinchGhost.rect, itemOverride: m56PrePinchGhost.itemOverride } : null,
          confirmChrome: (function () { try { var v = document.getElementById('viewport'); return !!(v && v.classList && v.classList.contains('m571-confirm-on')); } catch (e) { return false; } })(),
          ghost: (function () { try { return window.__M43_GHOST__ || null; } catch (e) { return null; } })(),
          continuous: m56Continuous, contSig: m56ContSig,
          dragging: !!m56Drag, pinching: !!m56Pinch,
          edgeOn: !!m56Edge.on, edgeVx: Math.round(m56Edge.vx), edgeVy: Math.round(m56Edge.vy), edgeMovedPx: Math.round(m56Edge.movedPx * 10) / 10,
          preset: !!m43Preset,
          bar: (function () {
            try {
              var bar = document.getElementById('m43Bar'); if (!bar) return null;
              var b = document.getElementById('m56ContBtn');
              var c = document.getElementById('m43BuildBtn');
              var x = document.getElementById('m43BarX');
              return { hidden: !!bar.hidden, html: String(bar.innerHTML || '').slice(0, 400),
                contText: b ? (b.textContent || '').trim() : null, contOn: !!(b && b.classList && b.classList.contains('on')),
                confirmText: c ? (c.textContent || '').trim() : null, confirmDisabled: !!(c && c.disabled),
                cancelText: x ? (x.textContent || '').trim() : null };
            } catch (e) { return null; }
          })()
        };
      },
      continuous: function () { return m56Continuous; },
      setContinuous: function (v) { m56SetContinuous(!!v, 'api'); try { m43UpdateBar(); } catch (e) {} return m56Continuous; },
      toggleContinuous: m56ToggleContinuous,
      confirm: m56Confirm,
      cancel: m56Cancel,
      ghost: function () { try { return window.__M43_GHOST__ || null; } catch (e) { return null; } },
      setGhostTile: function (x, y) { try { m56Watch(); if (!m56Sess) return false; return m56PlaceGhostAtTile(x, y); } catch (e) { return false; } },
      moveGhostTo: function (sx, sy) { try { return m56MoveGhostToPx(sx, sy, false); } catch (e) { return false; } },
      cam: function () { var v = m56View(); return (v && v.camState) ? v.camState() : null; },
      stats: function () { return Object.assign({}, m56Stat); },
      last: function () { return m56Deep(m56Last); },
      resetStats: function () { for (var k in m56Stat) m56Stat[k] = 0; m56Last = { confirm: null, cancel: null, toggle: null, drag: null, edge: null, pinch: null, pinchRestore: null }; return true; },
      reset: function () { m56EndSession(); m56ResetContinuous('reset'); m56PrePinchGhost = null; m56Ptrs = new Map(); return true; }
    };
  } catch (eAPI56) {}
