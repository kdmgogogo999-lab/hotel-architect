#!/usr/bin/env python3
"""Build the M3 (WebGL ZERO · pre-rendered 3D isometric sprite engine) index.html.

From the verified M1 backup + M3 parts:
  - keeps the M1 simulation core byte-for-byte (with M3.1/M3.2 additions: newGoshiwonGame / newEmptyGame / boot branch / ops card)
  - drops the Three.js runtime entirely (sprites are pre-baked by bake_m3.py)
  - injects m3_view.js (Canvas 2D sprite engine) + m3_ui_extra.js (boot/guide) + inline M3_META
  - writes index.html and copies the m3/ atlas folder is already in mini-apps/hotel-tycoon/m3
"""
import base64
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJ = ROOT / 'hotel-architect-project'
PARTS = PROJ / 'm2_parts'
M1 = PROJ / 'backup' / 'm1_index.html'
OUT = ROOT / 'mini-apps' / 'hotel-tycoon' / 'index.html'
META_JSON = PROJ / 'm3_meta.json'
M3_ATLAS_DIR = ROOT / 'mini-apps' / 'hotel-tycoon'

HA_BOOT_SCRIPT = r'''<script id="ha-boot">
(function () {
  var D = window.__HA_DIAG__ = { build: 'M6.7.16', s0: 'HTML', s1: 'PENDING', iso: 'PENDING', render: 'PENDING', rect: 'PENDING', mode: 'PENDING', errors: [] };
  function $(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function lineText() {
    return 'BUILD=M6.7.16 | ' + (D.s1 === 'JS_OK' ? 'S1 JS_OK' : 'S0 HTML') + ' | JS=' + (D.s1 === 'JS_OK' ? 'OK' : 'PENDING') + ' | ISO=' + D.iso + ' | RENDER=' + D.render + ' | MODE=' + D.mode;
  }
  function extraText() {
    var parts = [];
    if (D.diagMsg) parts.push(String(D.diagMsg).slice(0, 220));
    if (D.errors && D.errors.length) parts.push('ERR: ' + D.errors.slice(0, 3).join(' ; ').slice(0, 260));
    return parts.join(' | ').slice(0, 520);
  }
  function detailText() {
    var out = [];
    try { out.push(lineText()); } catch (e) {}
    try { out.push('렌더링 방식: 3D 모델 기반 2.5D 아이소메트릭 (사전 렌더 3D 스프라이트 + Canvas 2D · WebGL 미사용)'); } catch (eR0) {}
    try { var ex = extraText(); if (ex) out.push(ex); } catch (e1) {}
    try { out.push('--- __HA_DIAG__ ---'); out.push(JSON.stringify(D, null, 1)); } catch (e2) {}
    try {
      out.push('--- env ---');
      out.push('UA=' + navigator.userAgent);
      out.push('screen=' + (window.screen ? (screen.width + 'x' + screen.height) : '?') + ' dpr=' + (window.devicePixelRatio || 1) + ' inner=' + window.innerWidth + 'x' + window.innerHeight);
      out.push('url=' + location.href);
      var be = document.getElementById('haBuildEnd');
      out.push('buildEnd=' + (be ? be.getAttribute('data-build-end') : 'MISSING'));
    } catch (e3) {}
    return out.join('\n');
  }
  window.__HA_DIAG_TEXT__ = detailText;
  function refresh() {
    var b = $('haDiagBadge'); if (!b) return;
    var line = $('haDiagLine'), extra = $('haDiagExtra');
    var hasErr = !!(D.errors && D.errors.length);
    if ((D.mode === 'iso-baked' || D.mode === '3D') && !hasErr) {
      b.setAttribute('data-state', 'ok');
      if (line) line.textContent = 'M6.7.16 · 3D ISO';
      if (extra) extra.textContent = '';
      try {
        var vpEl = document.getElementById('viewport');
        if (vpEl && vpEl.getBoundingClientRect) {
          var vr = vpEl.getBoundingClientRect();
          var off = window.innerHeight - vr.bottom + 4;
          b.style.bottom = Math.max(6, Math.round(off)) + 'px';
        }
      } catch (eP) {}
    } else {
      var bad = (D.mode === '2D') || hasErr;
      b.setAttribute('data-state', bad ? 'bad' : 'boot');
      b.style.bottom = '';
      if (line) line.textContent = lineText();
      if (extra) extra.textContent = (bad ? extraText() : '');
    }
  }
  window.__HA_DIAG_REFRESH__ = refresh;
  function addErr(msg) {
    try {
      if (!msg) return;
      msg = String(msg).slice(0, 220);
      if (D.errors.length < 12 && D.errors.indexOf(msg) === -1) D.errors.push(msg);
      refresh();
    } catch (e) {}
  }
  try {
    window.addEventListener('error', function (ev) {
      var m = '';
      try {
        m = (ev && ev.message) ? ev.message : 'error';
        if (ev && ev.filename) m += ' @' + String(ev.filename).split('/').pop() + ':' + (ev.lineno || 0);
        if (ev && ev.error && ev.error.stack) m += ' :: ' + String(ev.error.stack).split('\n').slice(0, 2).join(' / ');
      } catch (e) {}
      D.errorCount = (D.errorCount || 0) + 1;
      addErr(m);
    }, true);
    window.addEventListener('unhandledrejection', function (ev) {
      var m = 'unhandledrejection: ';
      try { m += (ev && ev.reason && (ev.reason.message || ev.reason)) || 'unknown'; } catch (e) { m += 'unknown'; }
      D.errorCount = (D.errorCount || 0) + 1;
      addErr(m);
    });
    document.addEventListener('securitypolicyviolation', function (ev) {
      D.csp = { directive: (ev && ev.violatedDirective) || '', blocked: (ev && ev.blockedURI) || '' };
      addErr('CSP ' + D.csp.directive + ' ' + D.csp.blocked);
    });
  } catch (e) {}
  function copyText(txt, btn) {
    function done() { if (btn) { var o = btn.textContent; btn.textContent = '복사됨 ✓'; setTimeout(function () { btn.textContent = o; }, 1300); } }
    function fallback() {
      try {
        var ta = document.createElement('textarea');
        ta.value = txt; ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.focus(); ta.select();
        var ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
        document.body.removeChild(ta);
        if (ok) done(); else if (btn) btn.textContent = '길게 눌러 복사';
      } catch (e) {}
    }
    try { if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(txt).then(done, fallback); return; } } catch (e) {}
    fallback();
  }
  function openModal() {
    var m = $('haDiagModal'), t = $('haDiagText');
    try { if (t) t.textContent = detailText(); if (m) m.hidden = false; } catch (e) {}
  }
  window.__HA_DIAG_OPEN__ = openModal;
  function bindBadge() {
    var b = $('haDiagBadge'); if (!b) return;
    if (b.addEventListener) b.addEventListener('click', openModal);
    var m = $('haDiagModal'), c = $('haDiagClose'), cp = $('haDiagCopy');
    if (c && c.addEventListener) c.addEventListener('click', function () { if (m) m.hidden = true; });
    if (m && m.addEventListener) m.addEventListener('click', function (e) { if (e && e.target === m) m.hidden = true; });
    if (cp && cp.addEventListener) cp.addEventListener('click', function () { copyText(detailText(), cp); });
  }
  try { bindBadge(); } catch (e) {}
  try { window.addEventListener('resize', function () { refresh(); }); } catch (e) {}
  try { if (window.ResizeObserver) { var vpEl0 = $('viewport'); if (vpEl0) new ResizeObserver(function () { refresh(); }).observe(vpEl0); } } catch (eR) {}
  try { setInterval(function () { if (D.mode === 'iso-baked' || D.mode === '3D') refresh(); }, 1200); } catch (eI) {}
  D.s1 = 'JS_OK';
  refresh();
  try { setTimeout(function () { refresh(); }, 350); } catch (e) {}
  try { window.addEventListener('load', function () { setTimeout(refresh, 250); }); } catch (e) {}
})();
</script>'''


def read(p):
    return Path(p).read_text(encoding='utf-8')


def must_replace(src, old, new, count=1, label=''):
    n = src.count(old)
    if n != count:
        raise SystemExit(f'[build] replace "{label or old[:60]}" expected {count} got {n}')
    return src.replace(old, new)


NEW_EMPTY_GAME = r'''
// M3.1 — 빈 부지 새 게임 (동명님: "내가 배치하기전까지는 아무것도 없어야해 하나하나 배치하는맛이있게")
// verify_m1 은 헤드리스에서 newGame()(샘플 프리셋)을 그대로 사용한다. 브라우저 새 게임/초기화만 빈 부지.
function newEmptyGame() {
  newGame();                       // 샘플 호텔 BOM 으로 START_CASH 계산 (넉넉한 초기 자금 유지)
  const cash = START_CASH;
  G = {
    schemaVersion: SCHEMA_VERSION, catalogVersion: CATALOG_VERSION, saveRev: 0, seq: 0,
    gameTime: 0, day: 1, cash: 0, cols: 20, rows: 16, entry: { x: 7, y: 15 }, expandCount: 0,
    tiles: [], zones: [], instances: [], jobs: [], staff: [], guests: [], reviews: [],
    goals: { completed: 0, achieved: [] },
    stats: initialStats(),
    rep: { clean: 50, wait: 50, grade: 50, kind: 50, price: 50 },
    daily: emptyDaily(1), lastReport: null, history: [],
    paidTxIds: [], hireCounts: { reception: 0, cleaner: 0, builder: 0, repair: 0, server: 0 },
    autoWall: false, rngState: 20261225,
    spawnT: 3, blockedDirty: true, nextBlockedRetry: 0,
    startMode: 'empty', tutDone: true
  };
  RNG.s = G.rngState;
  buildTiles();                    // 잔디 부지 + 맨 아래 석재 입구 길(road) + 입구 좌표
  // M3.1 — 진짜 0명 시작: 가구 0 · 구역 0 · 손님 0 · 직원 0 (인부는 직접 고용)
  reindexZones(); reindexInstances(); refreshZones();
  START_CASH = cash;
  G.cash = cash;
  return G;
}

// M3.2 — 작은 고시원 스타터 튜토리얼 (동명님 2026-12-26: "처음에 너무 아무것도없어서 힘든거같아 튜토리얼로 작은 호텔이나 고시원같은거 하나로 시작하게 해줘")
// M3.9 — 고시원 스타터 기본 레이아웃: 로비 ↔ 중앙 복도 ↔ 고시원 1★ / 고시원 2★ (새 게임 전용 · 기존 저장은 건드리지 않음)
// M5.2 — 새 호텔 스타터: 26×16 부지 + 고시원 방 2칸을 4×3(12칸)으로 넓힘(침대+협탁 외에 TV·소품 놓을 자리 확보).
//        복도 위 가운데 3×3 빈 자리(7..9, 4..6)는 '빛나는 자리'. 시작 자금 3,000코인(m52econ) · 첫 손님 2초 뒤 입장.
function newGoshiwonGame() {
  G = {
    schemaVersion: SCHEMA_VERSION, catalogVersion: CATALOG_VERSION, saveRev: 0, seq: 0,
    gameTime: 0, day: 1, cash: 0, cols: 36, rows: 22, entry: { x: 7, y: 21 }, expandCount: 0,
    tiles: [], zones: [], instances: [], jobs: [], staff: [], guests: [], reviews: [],
    goals: { completed: 0, achieved: [] },
    stats: initialStats(),
    rep: { clean: 50, wait: 50, grade: 50, kind: 50, price: 50 },
    daily: emptyDaily(1), lastReport: null, history: [],
    paidTxIds: [], hireCounts: { reception: 0, cleaner: 0, builder: 0, repair: 0, server: 0, chef: 0 },
    autoWall: false, rngState: 20261226,
    spawnT: 2, blockedDirty: true, nextBlockedRetry: 0,
    startMode: 'goshiwon', tutDone: false, m52econ: true, m52sets: {}
  };
  RNG.s = G.rngState;
  buildTiles();
  const putFloor = (x1, y1, x2, y2, f) => {
    for (let y = y1; y <= y2; y++) for (let x = x1; x <= x2; x++) if (inBounds(x, y)) G.tiles[y][x].floor = f;
  };
  const putWall = (x, y) => { if (inBounds(x, y)) { const t = G.tiles[y][x]; t.wall = true; t.door = false; } };
  const putDoor = (x, y) => { if (inBounds(x, y)) { const t = G.tiles[y][x]; t.wall = false; t.door = true; } };
  // --- 바닥: 고시원 방 2칸(원목 마루 4×3) + 중앙 복도(호텔 카펫 13×2) + 작은 로비(대리석 4×3) ---
  putFloor(2, 3, 5, 5, 'wood');      // 고시원 1 (4×3) — M5.8: 유효 객실은 딱 1개!
  putFloor(11, 3, 14, 5, 'wood');    // M5.8: 빈 방 터 (구역·가구 없음 — 원하면 2번째 방으로 꾸밈)
  putFloor(2, 7, 14, 8, 'carpet');   // 중앙 복도 (13×2)
  putFloor(6, 10, 9, 12, 'marble');  // 작은 로비 (4×3)
  // --- 벽: 건물 외벽 + 칸막이 (방↔복도 경계 y=6, 복도↔로비 경계 y=9) ---
  /* M5.2 — 건물을 위로 1칸 올림: 복도 아래 남쪽 띠(y10..14)가 넓어져 4×4 객실 세트가
     복도 확장 자리(오른쪽 5칸 띠)를 막지 않고 문을 복도 벽에 바로 낼 수 있다 */
  for (let x = 1; x <= 15; x++) { putWall(x, 2); putWall(x, 6); putWall(x, 9); }
  for (let y = 3; y <= 5; y++) { putWall(1, y); putWall(6, y); putWall(10, y); putWall(15, y); }
  for (let y = 7; y <= 8; y++) { putWall(1, y); putWall(15, y); }
  for (let y = 10; y <= 12; y++) { putWall(5, y); putWall(10, y); }
  for (let x = 5; x <= 10; x++) putWall(x, 13);
  // --- 문: 정문(입구 정렬) + 복도↔로비(7,9) + 복도↔고시원 1·2호(3,6 / 13,6) ---
  putDoor(7, 13); putDoor(7, 9); putDoor(3, 6); putDoor(13, 6);
  // --- 구역 ---
  const mkZone = (type, name, x1, y1, x2, y2) => {
    const z = { id: 'z_' + (++G.seq), type: type, name: name, x1: x1, y1: y1, x2: x2, y2: y2, clean: 100, status: 'invalid', reasonCodes: [], grade: 1, comfort: 0, area: 0, amenityTags: [], cells: [] };
    for (let y = y1; y <= y2; y++) for (let x = x1; x <= x2; x++) z.cells.push([x, y]);
    z.area = z.cells.length;
    G.zones.push(z);
    return z;
  };
  mkZone('lobby', '로비 1', 6, 10, 9, 12);
  if (ZONE_TYPES.corridor) mkZone('corridor', '중앙 복도', 2, 7, 14, 8);
  mkZone('room', '고시원 1', 2, 3, 5, 5);
  // M5.8 — 신규 호텔 1방 스타터: 고시원 2 존은 만들지 않는다 (유효 객실 1개 · 기존 저장 슬롯은 손대지 않음)
  // --- 가구 (전부 ready — 바로 영업 가능) ---
  const putInst = (itemId, x, y, rot) => {
    const def = ITEM_BY_ID[itemId];
    const uid = 'i_' + (++G.seq);
    const txId = 'tx_starter_g_' + G.seq;
    G.paidTxIds.push(txId);
    const inst = { uid: uid, itemId: itemId, x: x, y: y, rot: rot || 0, state: 'ready', paidPrice: def.price, paidTxId: txId, paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false };
    G.instances.push(inst);
    return inst;
  };
  putInst('LOB01', 8, 11, 0);     // 프런트데스크 (2×1) — M5.4: 벽에서 1칸 앞(뒤 (8,10),(9,10) 직원 통로 확보)
  putInst('LOB06', 6, 10, 0);     // 대형화분
  putInst('bed_001', 2, 3, 1);    // 고시원 1 간이 매트 (세로 2×1)
  putInst('room_009', 5, 5, 0);   // 협탁
  // --- 시작 직원: 접수(프런트) 1 + 청소 1 (M5.8 1방 스타터) ---
  const startRoles = ['reception', 'cleaner'];
  for (const role of startRoles) {
    const s = createStaff(role, { skill: 3, silent: true });
    // M5.4 — 프런트 직원은 데스크 바로 뒤 직원 통로 칸(8,10)에 스폰 (벽 밀착 레이아웃에서도 손님 쪽 금지)
    if (role === 'reception') { s.x = 8; s.y = 10; } else { s.x = 7; s.y = 12; }
    G.hireCounts[role] = 1;
  }
  reindexZones(); reindexInstances(); refreshZones();
  START_CASH = 3000; /* M5.2 — 경제 리밸런싱: 초기 자금 3,000코인 (GPT #378) */
  G.cash = START_CASH;
  return G;
}
'''


# M3.3 — '전체 가구' 세로 스크롤 시트 + 도크 마크업 (가로 스크롤 0)
SHEET_HTML = '''
<div class="sheet-bg" id="itemSheetBg" hidden>
  <div class="sheet" id="itemSheet" role="dialog" aria-label="전체 가구">
    <div class="sheet-head"><span class="sheet-title" id="itemSheetTitle">🛋️ 전체 가구</span><button class="sheet-close" id="itemSheetClose" type="button" aria-label="닫기">✕</button></div>
    <div class="sheet-chips" id="itemSheetChips"></div>
    <div class="sheet-grid" id="itemSheetGrid"></div>
  </div>
</div>
'''

# M3.3 — 슬라이드 없는 컴팩트 그리드 툴스트립 (renderFilterBar + renderStrip 전체 교체)
NEW_M33_STRIP = r'''  function renderFilterBar() {
    // M3.3 — 필터 칩은 하단 도크가 아니라 '전체 가구' 시트 안(#itemSheetChips)에서만 보여준다
    const bar = document.getElementById('filterBar');
    const cats = [['all', '전체']].concat(ZONE_CATS.map(c => [c, CAT_LABEL[c]]));
    bar.innerHTML = cats.map(c => '<button class="chip' + (itemFilter === c[0] ? ' active' : '') + '" data-filter="' + c[0] + '">' + c[1] + '</button>').join('');
    bar.classList.add('hidden');
  }
  function renderStrip() {
    const strip = document.getElementById('toolStrip');
    renderFilterBar();
    let html = '';
    let cols = 4;
    if (mode === 'build') {
      cols = 5;
      html = BUILD_TOOLS.map(t => {
        let cost = t.cost;
        if (t.id === 'pan') cost = '선택·보기';
        else if (t.id === 'autowall') cost = '자동 ' + (G.autoWall ? 'ON' : 'OFF');
        return cardHtml(t.id, t.emoji, t.name, cost, '', tool === t.id ? 'active' : '');
      }).join('');
    } else if (mode === 'zone') {
      cols = 4;
      html = (typeof m37ZoneOrder === 'function' ? m37ZoneOrder() : ZONE_ORDER).map(zt => {
        const z = ZONE_TYPES[zt];
        const locked = z.unlockStage > cityStage();
        return cardHtml('zone:' + zt, z.emoji, z.name, locked ? '🔒 ' + z.unlockStage + '단계' : (zt === 'corridor' ? '이동 +20%' : ('최소 ' + z.minCells + '칸')), '', (tool === 'zone:' + zt ? 'active ' : '') + (locked ? 'locked' : ''));
      }).join('') + cardHtml('zoneerase', '🧽', '구역 지우기', '탭해서 삭제', '', tool === 'zoneerase' ? 'active' : '');
    } else if (mode === 'item') {
      cols = 3;
      const cur = (tool.indexOf('item:') === 0) ? ITEM_BY_ID[tool.slice(5)] : null;
      const quick = M33_POPULAR_ITEMS.slice(0, 4);
      if (cur && quick.indexOf(cur.id) === -1) quick.push(cur.id); else quick.push('room_009');
      html = quick.map(id => ITEM_BY_ID[id]).filter(Boolean).map(d => {
        const locked = d.unlockStage > cityStage();
        return cardHtml('item:' + d.id, d.emoji, d.name, d.price.toLocaleString() + '원', '', (tool === 'item:' + d.id ? 'active ' : '') + (locked ? 'locked' : ''));
      }).join('');
      html += cardHtml('itemsheet', '📚', '전체 가구', CATALOG.length + '종 ▾', '', '');
    } else if (mode === 'staff') {
      cols = 4;
      html = STAFF_ROLES.map(r => {
        const info = ROLE_INFO[r];
        const cnt = staffCount(r);
        const cost = hireCost(r);
        return cardHtml('hire:' + r, info.emoji, M33_STAFF_SHORT[r] || info.name, cnt + '명 · ' + cost.toLocaleString() + '원', '', '');
      }).join('') + cardHtml('staff:recruit', '📣', '구인광고', '블라인드 3명', '', '') + cardHtml('staff:fa', '🤝', '인재 시장', '매각·스카우트', '', '');
    } else if (mode === 'ops') {
      cols = 4;
      html = [
        cardHtml('ops:daily', '📊', '일일 정산', '수입·지출', ''),
        cardHtml('ops:reviews', '⭐', '리뷰', (typeof m37ReviewCardSub === 'function' ? m37ReviewCardSub() : ((G.stats.reviewsTotal || 0) + '개')), ''),
        cardHtml('ops:goals', '🎯', '목표 5단계', '몽글시티', ''),
        cardHtml('ops:rep', '🧾', '평판 5요소', repStars().toFixed(1) + '★', ''),
        cardHtml('ops:stafflist', '👥', '직원 목록', staffCount('reception') + '+' + staffCount('cleaner') + '+' + staffCount('builder'), ''),
        cardHtml('ops:save', '💾', '지금 저장', 'A/B 슬롯', ''),
        cardHtml('ops:branch', '✈️', '지점 이적', (function () { try { return (window.__HA_M38__ && window.__HA_M38__.branchUnlocked()) ? '2지점 가능' : '목표 2단계'; } catch (eB) { return '목표 2단계'; } })(), ''),
        cardHtml('ops:reset', '🏠', '작은 고시원', '추천 · 튜토리얼', ''),
        cardHtml('ops:empty', '🌱', '완전 빈 부지', '처음부터 배치', ''),
        cardHtml('ops:m46replay', '📖', '관리인 튜토리얼', '다시 보기', ''),
        cardHtml('ops:m49replay', '🌸', '스토리 튜토리얼', '다시 보기', ''),
        cardHtml('ops:m50cut', '🎬', '그랜드 오픈 컷신', '다시 보기', ''),
        cardHtml('ops:diag', 'ℹ️', '버전 · 진단 정보', (function () { try { var D = window.__HA_DIAG__; return (D && D.errors && D.errors.length) ? ('⚠ 오류 ' + D.errors.length) : ((D && D.build) || 'M5.4'); } catch (eD) { return 'M5.4'; } })(), ''),
        cardHtml('ops:m59season', '🌸', '4계절 운영', (function () { try { var M = window.__HA_M59__; if (M && M.current) { var c = M.current(); return c.emoji + ' ' + c.name + ' · 전력×' + c.power.toFixed(2); } } catch (e59) {} return '수익·지출·입자'; })(), '')
      ].join('');
    }
    strip.dataset.cols = String(cols);
    strip.innerHTML = html;
    const rotBtn = document.getElementById('rotBtn');
    if (tool.indexOf('item:') === 0) { rotBtn.classList.remove('hidden'); rotBtn.textContent = '🔄' + itemRot; }
    else rotBtn.classList.add('hidden');
  }
'''


# M3.4 — 인트로 타이틀(반투명 파스텔 오버레이) · 월간 선물 · 아이디어 팝업
M34_DIALOGS_HTML = '''
<div class="m34-intro" id="m34Intro" hidden>
  <div class="m34-intro-card">
    <div class="m34-studio">DM소프트</div>
    <h1 class="m34-title">나홀로 호텔 키우기</h1>
    <p class="m34-copy">나홀로 호텔에 오신 걸 환영해요<br>작은 호텔이 반짝이는 이야기로 자라나요</p>
    <div class="m34-slotbox">
      <div class="m34-slotbox-title">🏨 내 호텔</div>
      <div class="m34-name-row">
        <input class="m34-name-input" id="m34HotelName" type="text" maxlength="24" placeholder="호텔 이름 (1~24자)" autocomplete="off" />
        <button class="m34-mini-btn" id="m34SaveName" type="button">이름 저장</button>
      </div>
      <div class="m34-slot-list" id="m34SlotList"></div>
      <button class="m35-trash-toggle" id="m35TrashToggle" type="button" data-open="0">🗑️ 삭제된 호텔 <span id="m35TrashCount"></span></button>
      <div class="m35-trash-list" id="m35TrashList" hidden></div>
    </div>
    <button class="m34-start-btn" id="m34StartBtn" type="button">+ 새 호텔 시작하기</button>
    <div class="m34-copyright">© 2026 DM소프트 · K.D.M</div>
  </div>
</div>
<div class="m34-sheet-bg" id="m34Monthly" hidden>
  <div class="m34-monthly" role="dialog" aria-label="이달의 선물">
    <div class="m34-monthly-head"><span class="m34-monthly-title">🎁 이달의 선물</span><button class="sheet-close" id="m34MonthlyClose" type="button" aria-label="닫기">✕</button></div>
    <div class="m34-monthly-body" id="m34MonthlyBody"></div>
  </div>
</div>
<div class="m34-idea-bg" id="m34Idea" hidden>
  <div class="m34-idea" role="dialog" aria-label="아이디어 보내기">
    <div class="m34-idea-emoji">💌</div>
    <div class="m34-idea-title">아이디어 보내기</div>
    <div class="m34-idea-text">스토어 평가·댓글에 후기·아이디어를 남겨 주세요!</div>
    <button class="m34-start-btn" id="m34IdeaClose" type="button">확인</button>
  </div>
</div>
'''


def main():
    src = read(M1)
    # M6.4 [동명님 #13953] 게임 이름 변경 — "몽글몽글 호텔 아키텍트" → "귀여운 호텔 키우기" (저장 키 ha_* 는 그대로)
    src = must_replace(src, '<title>몽글몽글 호텔 아키텍트</title>', '<title>나홀로 호텔 키우기</title>', label='title-name')
    # M6.5 [동명님 #14033] 게임 이름 변경 — "귀여운 호텔 키우기" → "나홀로 호텔 키우기" (저장 키 ha_* 불변)
    src = src.replace('귀여운 호텔 키우기', '나홀로 호텔 키우기')

    # M6.6.3 [동명님 #15452] — 피클 스토어 출시 RC: 1배속 고정 (2x/3x 버튼 완전 제거)
    src = must_replace(src,
        '        <button class="spd-btn" data-spd="0">⏸</button>\n'
        '        <button class="spd-btn active" data-spd="1">1x</button>\n'
        '        <button class="spd-btn" data-spd="2">2x</button>\n'
        '        <button class="spd-btn" data-spd="3">3x</button>',
        '        <button class="spd-btn" data-spd="0" aria-label="일시정지">⏸</button>\n'
        '        <button class="spd-btn active" data-spd="1" aria-label="1배속">1x</button>',
        label='M6.6.3 1x speed buttons')

    # ---------- 1. CSS ----------
    css = read(PROJ / 'm15_style.css')
    assert css.strip().startswith('<style>') and css.strip().endswith('</style>')
    css_inner = css.strip()[len('<style>'):-len('</style>')] + read(PARTS / 'm2_style_extra.css') + read(PARTS / 'm3_style_extra.css')
    src, n = re.subn(r'<style>.*?</style>', '<style>' + css_inner + '</style>', src, count=1, flags=re.S)
    if n != 1:
        raise SystemExit('[build] style block not replaced')

    # ---------- 2. body markup additions ----------
    src = must_replace(src,
        '<button class="icon-btn" id="expandBtn" title="부지 확장">🗺️</button>',
        '<button class="icon-btn" id="expandBtn" title="부지 확장">🗺️</button>\n      <button class="icon-btn" id="muteBtn" title="소리">🔊</button>',
        label='muteBtn')
    old_tools = '''    <div class="side-tools">
      <button class="icon-btn hidden" id="rotBtn" title="회전">🔄</button>
      <button class="icon-btn" id="zoomInBtn" title="확대">＋</button>
      <button class="icon-btn" id="zoomOutBtn" title="축소">－</button>
      <button class="icon-btn" id="centerBtn" title="호텔로 이동">⌖</button>
      <button class="icon-btn" id="inspectToggle" title="점검 패널">📋</button>
    </div>'''
    new_tools = '''    <div class="side-tools">
      <button class="icon-btn hidden" id="rotBtn" title="회전">🔄</button>
      <button class="icon-btn cam" id="rotLeftBtn" title="카메라 왼쪽 회전">↺</button>
      <button class="icon-btn cam" id="rotRightBtn" title="카메라 오른쪽 회전">↻</button>
      <button class="icon-btn cam" id="zoomInBtn" title="확대">＋</button>
      <button class="icon-btn cam" id="zoomOutBtn" title="축소">－</button>
      <button class="icon-btn cam" id="centerBtn" title="호텔로 이동">⌖</button>
      <button class="icon-btn cam" id="inspectToggle" title="점검 패널">📋</button>
    </div>'''
    src = must_replace(src, old_tools, new_tools, label='side-tools')
    src = must_replace(src,
        '    <div class="alert-strip" id="alertStrip"></div>',
        '    <div class="alert-strip" id="alertStrip"></div>\n'
        '    <div class="guide-pill" id="guidePill"><span class="gp-label">🎯 다음 목표</span><span id="guideText"></span><button class="gp-btn" id="guideGo">로비 보기</button><button class="gp-x" id="guideClose">건너뛰기</button></div>\n'
        '    <div class="hire-hint" id="hireHint"><span id="hireHintText">👷 공사할 인부가 없어요</span><button id="hireHintBtn" type="button">👷 인부 고용</button></div>\n'
        '    <div class="gesture-tip" id="gestureTip"></div>',
        label='guide pill')

    # ---------- 2b. M3.3: dock + '전체 가구' 세로 스크롤 시트 마크업 ----------
    src = must_replace(src,
        '    <div class="tool-strip" id="toolStrip"></div>\n  </div>\n</div>\n\n<div class="modal-bg" id="modalBg">',
        '    <div class="tool-strip" id="toolStrip"></div>\n  </div>\n</div>\n' + SHEET_HTML + '\n<div class="modal-bg" id="modalBg">',
        label='M3.3 item sheet markup')
    # ---------- 2b-2. M3.9: 구역 탭 '쉬운 복도 건축' 빠른 바 ----------
    src = must_replace(src,
        '    <div class="filter-bar hidden" id="filterBar"></div>\n    <div class="tool-strip" id="toolStrip"></div>',
        '    <div class="filter-bar hidden" id="filterBar"></div>\n    <div class="m39-quick" id="m39Quick" hidden></div>\n    <div class="tool-strip" id="toolStrip"></div>',
        label='M3.9 quick bar markup')
    # ---------- 2b-3. M4.0: 쉬운 모드 원터치 성장 바 (도크 맨 위, 기본 ON) ----------
    src = must_replace(src,
        '  <div class="dock">\n    <div class="mode-tabs" id="modeTabs">',
        '  <div class="dock">\n    <div class="m40-easy" id="m40Easy" hidden></div>\n    <div class="mode-tabs" id="modeTabs">',
        label='M4.0 easy bar markup')

    # ---------- 2c. M3.3: renderFilterBar + renderStrip -> slide-free compact grid ----------
    rs_a = src.index('  function renderFilterBar() {')
    rs_b = src.index('  function setMode(m) {')
    if not (0 < rs_a < rs_b):
        raise SystemExit('[build] M3.3 strip region not found')
    src = src[:rs_a] + NEW_M33_STRIP + src[rs_b:]
    src = must_replace(src,
        "  function setMode(m) {\n    mode = m;",
        "  function setMode(m) {\n    mode = m;\n    try { m33CloseSheet(); } catch (eM33) {}",
        label='M3.3 setMode closes sheet')
    src = must_replace(src,
        "    if (id === 'autowall') { G.autoWall = !G.autoWall;",
        "    if (id === 'itemsheet') { m33OpenSheet(); return; }\n    if (id === 'autowall') { G.autoWall = !G.autoWall;",
        label='M3.3 itemsheet tool')

    # ---------- 3. M3 diagnostic badge + bootstrap (no Three.js runtime at all) ----------
    diag_badge = (
        '<div id="haDiagBadge" data-state="boot" role="button" tabindex="0" title="탭하면 상세 진단">'
        '<span id="haDiagLine">BUILD=M6.7.16 | S0 HTML | JS=PENDING | ISO=PENDING | RENDER=PENDING | MODE=PENDING</span>'
        '<span id="haDiagExtra" class="ha-diag-extra"></span></div>\n'
        '<div id="haDiagModal" hidden><div class="ha-diag-card"><h3>M6.7.16 진단 정보</h3>'
        '<pre id="haDiagText"></pre>'
        '<div class="ha-diag-hint">텍스트를 길게 눌러 복사할 수 있어요 · 복사 버튼은 지원되는 화면에서 동작해요</div>'
        '<div class="ha-diag-btns">'
        '<button id="haDiagCopy" type="button">복사</button>'
        '<button id="haDiagClose" type="button">닫기</button></div></div></div>\n'
        '<audio id="haBgm" src="hotel_lobby_bgm_loop.mp3" loop preload="auto"></audio>\n'
    )
    src = must_replace(src, '<body>\n<div class="app">',
                       '<body>\n' + diag_badge + HA_BOOT_SCRIPT + '\n<div class="app">',
                       label='M3 diag badge + ha-boot')

    src = must_replace(src, '</body>\n</html>',
                       '<span id="haBuildEnd" data-build-end="M6.7.16" hidden></span>\n</body>\n</html>',
                       label='M3 end sentinel')

    # ---------- 4a. view3d branches ----------
    src = must_replace(src,
        '  function resize() {\n    const dpr = Math.min(2, window.devicePixelRatio || 1);',
        '  function resize() {\n    if (view3d) { view3d.resize(); return; }\n    const dpr = Math.min(2, window.devicePixelRatio || 1);',
        label='resize branch')
    src = must_replace(src,
        '  function centerCamera() {\n    const w = viewport.clientWidth, h = viewport.clientHeight;\n    camX = w / 2 - 7.5 * TILE * zoom;',
        '  function centerCamera() {\n    if (view3d) { view3d.centerCamera(); return; }\n    const w = viewport.clientWidth, h = viewport.clientHeight;\n    camX = w / 2 - 7.5 * TILE * zoom;',
        label='centerCamera branch')
    src = must_replace(src,
        '  function centerOnTile(tx, ty) {\n    const w = viewport.clientWidth, h = viewport.clientHeight;\n    camX = w / 2 - (tx + 0.5) * TILE * zoom;',
        '  function centerOnTile(tx, ty) {\n    if (view3d) { view3d.centerOnTile(tx, ty); return; }\n    const w = viewport.clientWidth, h = viewport.clientHeight;\n    camX = w / 2 - (tx + 0.5) * TILE * zoom;',
        label='centerOnTile branch')
    src = must_replace(src,
        '  function screenToTile(sx, sy) {\n    const wx = (sx - camX) / zoom, wy = (sy - camY) / zoom;',
        '  function screenToTile(sx, sy) {\n    if (view3d) return view3d.screenToTile(sx, sy);\n    const wx = (sx - camX) / zoom, wy = (sy - camY) / zoom;',
        label='screenToTile branch')

    # ---------- 4b. zoom buttons ----------
    src = must_replace(src,
        "  document.getElementById('zoomInBtn').addEventListener('click', () => { zoom = Math.min(1.8, zoom + 0.14); });\n"
        "  document.getElementById('zoomOutBtn').addEventListener('click', () => { zoom = Math.max(0.45, zoom - 0.14); });",
        "  document.getElementById('zoomInBtn').addEventListener('click', () => { if (view3d) view3d.zoomStep(0.8); else zoom = Math.min(1.8, zoom + 0.14); });\n"
        "  document.getElementById('zoomOutBtn').addEventListener('click', () => { if (view3d) view3d.zoomStep(1.25); else zoom = Math.max(0.45, zoom - 0.14); });",
        label='zoom buttons')

    # ---------- 4c. pointer listeners → dispatch to view3d first ----------
    src = must_replace(src,
        "  viewport.addEventListener('pointerdown', e => {\n    viewport.setPointerCapture && viewport.setPointerCapture(e.pointerId);",
        "  viewport.addEventListener('pointerdown', e => {\n    if (view3d) { view3d.pointerDown(e); return; }\n    viewport.setPointerCapture && viewport.setPointerCapture(e.pointerId);",
        label='pointerdown dispatch')
    src = must_replace(src,
        "  viewport.addEventListener('pointermove', e => {\n    const r = viewport.getBoundingClientRect();\n    const sx = e.clientX - r.left, sy = e.clientY - r.top;\n    if (pointers.has(e.pointerId)) pointers.set(e.pointerId, { x: sx, y: sy });",
        "  viewport.addEventListener('pointermove', e => {\n    if (view3d) { view3d.pointerMove(e); return; }\n    const r = viewport.getBoundingClientRect();\n    const sx = e.clientX - r.left, sy = e.clientY - r.top;\n    if (pointers.has(e.pointerId)) pointers.set(e.pointerId, { x: sx, y: sy });",
        label='pointermove dispatch')
    src = must_replace(src,
        "  viewport.addEventListener('pointerup', endPointer);\n  viewport.addEventListener('pointercancel', e => { pointers.delete(e.pointerId); panLast = null; dragStartTile = null; dragCurTile = null; pinchStart = null; });\n  viewport.addEventListener('pointerleave', () => { if (!panLast) hoverTile = null; });",
        "  viewport.addEventListener('pointerup', e => { if (view3d) { view3d.pointerUp(e); return; } endPointer(e); });\n  viewport.addEventListener('pointercancel', e => { if (view3d) { view3d.pointerCancel(e); return; } pointers.delete(e.pointerId); panLast = null; dragStartTile = null; dragCurTile = null; pinchStart = null; });\n  viewport.addEventListener('pointerleave', e => { if (view3d) { view3d.pointerLeave(e); return; } if (!panLast) hoverTile = null; });",
        label='pointerup/cancel/leave dispatch')

    # ---------- 4d. inject audio + M3 sprite engine + ui extras ----------
    audio = read(PARTS / 'm2_3d_audio.js')
    meta = json.loads(META_JSON.read_text(encoding='utf-8'))
    # M6.0 — 콩이 3D 아틀라스(m60_kong_meta.json)를 M3_META 에 병합 (전용 아틀라스 1장 + 프레임 16개)
    k_meta = None
    k_meta_path = PROJ / 'm60_kong_meta.json'
    if k_meta_path.exists():
        k_meta = json.loads(k_meta_path.read_text(encoding='utf-8'))
        k_atlas_idx = len(meta['atlases'])
        for ka in k_meta.get('atlases', []):
            meta['atlases'].append({'file': ka['file'], 'w': ka['w'], 'h': ka['h']})
        for kname, kf in k_meta.get('frames', {}).items():
            meta['frames'][kname] = [k_atlas_idx + kf[0], kf[1], kf[2], kf[3], kf[4], kf[5], kf[6]]
        meta['count'] = len(meta['frames'])
        meta['kong'] = {'anchors': k_meta.get('anchors', {}), 'metrics': k_meta.get('metrics', {}), 'S': k_meta.get('S', 96)}
        print('[build] M6.0 kong atlas merged:', k_atlas_idx, 'frames', len(k_meta.get('frames', {})), 'bodyV', k_meta.get('metrics', {}).get('bodyV'), 'earsV', k_meta.get('metrics', {}).get('earsV'))
    # M6.6.2 — 수인 3D 직원 9종 아틀라스(m662_anthro_meta.json)를 M3_META 에 병합 (anthro:<role>:<dir> 72프레임)
    a_meta = None
    a_meta_path = PROJ / 'm662_anthro_meta.json'
    if a_meta_path.exists():
        a_meta = json.loads(a_meta_path.read_text(encoding='utf-8'))
        a_atlas_idx = len(meta['atlases'])
        for aa in a_meta.get('atlases', []):
            meta['atlases'].append({'file': aa['file'], 'w': aa['w'], 'h': aa['h']})
        for aname, af in a_meta.get('frames', {}).items():
            meta['frames'][aname] = [a_atlas_idx + af[0], af[1], af[2], af[3], af[4], af[5], af[6]]
        meta['count'] = len(meta['frames'])
        meta['anthro'] = {'anchors': a_meta.get('anchors', {}), 'metrics': a_meta.get('metrics', {}), 'S': a_meta.get('S', 96)}
        print('[build] M6.6.2 anthro atlas merged:', a_atlas_idx, 'frames', len(a_meta.get('frames', {})), 'roles', len(a_meta.get('metrics', {}).get('roles', {})))
    # M6.7.16 — 스파 테라피스트 3D 아틀라스(m6715_spa_therapist_meta.json)를 M3_META 에 병합 (spt:<dir>[:pose] 72프레임)
    s_meta = None
    s_meta_path = PROJ / 'm6715_spa_therapist_meta.json'
    if s_meta_path.exists():
        s_meta = json.loads(s_meta_path.read_text(encoding='utf-8'))
        s_atlas_idx = len(meta['atlases'])
        for sa in s_meta.get('atlases', []):
            meta['atlases'].append({'file': sa['file'], 'w': sa['w'], 'h': sa['h']})
        for sname, sf in s_meta.get('frames', {}).items():
            meta['frames'][sname] = [s_atlas_idx + sf[0], sf[1], sf[2], sf[3], sf[4], sf[5], sf[6]]
        meta['count'] = len(meta['frames'])
        meta['spt'] = {'S': s_meta.get('S', 96)}
        print('[build] M6.7.16 spa therapist atlas merged:', s_atlas_idx, 'frames', len(s_meta.get('frames', {})))
    view = read(PARTS / 'm3_view.js')
    if '/*__M3_META__*/' not in view:
        raise SystemExit('[build] M3_META placeholder missing in m3_view.js')
    view = view.replace('/*__M3_META__*/', 'const M3_META = ' + json.dumps(meta, ensure_ascii=False, separators=(',', ':')) + ';')
    extra = read(PARTS / 'm3_ui_extra.js')
    toolbar33 = read(PARTS / 'm3_33_toolbar.js')
    m34extras = read(PARTS / 'm34_extras.js')
    m38extras = read(PARTS / 'm38_extras.js')
    m39extras = read(PARTS / 'm39_extras.js')
    m40extras = read(PARTS / 'm40_extras.js')
    m41extras = read(PARTS / 'm41_extras.js')
    m42extras = read(PARTS / 'm42_extras.js')
    m43extras = read(PARTS / 'm43_extras.js')
    m44extras = read(PARTS / 'm44_extras.js')
    m45extras = read(PARTS / 'm45_extras.js')
    m46extras = read(PARTS / 'm46_extras.js')
    m48extras = read(PARTS / 'm48_extras.js')
    m49extras = read(PARTS / 'm49_extras.js')
    m50extras = read(PARTS / 'm50_extras.js')
    m51extras = read(PARTS / 'm51_extras.js')
    m52extras = read(PARTS / 'm52_extras.js')
    m53extras = read(PARTS / 'm53_extras.js')
    m54extras = read(PARTS / 'm54_extras.js')
    m55extras = read(PARTS / 'm55_extras.js')
    m56extras = read(PARTS / 'm56_extras.js')
    m58extras = read(PARTS / 'm58_extras.js')
    m59extras = read(PARTS / 'm59_seasons.js')
    m60extras = read(PARTS / 'm60_couples.js')
    if '/*__M60_KONG_META__*/' in m60extras:
        m60extras = m60extras.replace('/*__M60_KONG_META__*/', 'const M60_KONG_META = ' + json.dumps(k_meta or {'anchors': {}, 'metrics': {}, 'S': 96}, ensure_ascii=False, separators=(',', ':')) + ';')
    m601extras = read(PARTS / 'm601_polish.js')
    m602extras = read(PARTS / 'm602_hotfix.js')
    m61extras = read(PARTS / 'm61_floors.js')
    m611extras = read(PARTS / 'm611_fixes.js')
    m612extras = read(PARTS / 'm612_fixes.js')
    m613extras = read(PARTS / 'm613_fixes.js')
    m62extras = read(PARTS / 'm62_simplify_dopamine.js')
    m63extras = read(PARTS / 'm63_simple_ux.js')
    m632extras = read(PARTS / 'm632_fixes.js')
    m633extras = read(PARTS / 'm633_fixes.js')
    m64extras = read(PARTS / 'm64_quests_and_topfloors.js')
    m65extras = read(PARTS / 'm65_fixes.js')
    m651extras = read(PARTS / 'm651_fixes.js')
    m66extras = read(PARTS / 'm66_retention_coaching.js')
    m661extras = read(PARTS / 'm661_visuals.js')
    m662fixes = read(PARTS / 'm662_fixes.js')
    m663extras = read(PARTS / 'm663_store_rc.js')
    m664extras = read(PARTS / 'm664_preview_gallery.js')
    m665fixes = read(PARTS / 'm665_fixes.js')
    m67extras = read(PARTS / 'm67_city_branch.js')
    m672extras = read(PARTS / 'm672_crowded.js')
    m673notes = read(PARTS / 'm673_patch_notes.js')
    m674ranking = read(PARTS / 'm674_ranking.js')
    m674attendance = read(PARTS / 'm674_attendance.js')
    m678review = read(PARTS / 'm678_review_prompt.js')
    m6710fixes = read(PARTS / 'm6710_fixes.js')
    m6711fixes = read(PARTS / 'm6711_fixes.js')
    m6712fixes = read(PARTS / 'm6712_fixes.js')
    m6713help = read(PARTS / 'm6713_help_guide.js')
    m6715spa = read(PARTS / 'm6715_spa_therapist.js')
    m6716life = read(PARTS / 'm6716_facility_life.js')
    # M6.7.2 — OpenAssets CC0 3D 스프라이트 아틀라스(WebP)를 data URI 로 주입 (런타임 GLB 로드 0 · WebGL 미사용)
    __m67_atlas_meta = json.loads((PROJ / 'm671_city_meta.json').read_text(encoding='utf-8'))
    __m67_atlas_b64 = base64.b64encode((PROJ / 'm671_city_atlas.webp').read_bytes()).decode('ascii')
    __m67_atlas_meta['uri'] = 'data:image/webp;base64,' + __m67_atlas_b64
    if '/*__M671_ATLAS__*/null' not in m67extras:
        raise SystemExit('[build] m671 atlas placeholder missing')
    m67extras = m67extras.replace('/*__M671_ATLAS__*/null', json.dumps(__m67_atlas_meta, ensure_ascii=False, separators=(',', ':')))
    # M6.7.2 — 살아 움직이는 도시(작업자·지게차) 애니메이션 아틀라스도 data URI 로 주입
    __m67_alive_meta = dict(__m67_atlas_meta.get('alive') or {})
    __m67_alive_b64 = base64.b64encode((PROJ / 'm671_alive_atlas.webp').read_bytes()).decode('ascii')
    __m67_alive_meta['uri'] = 'data:image/webp;base64,' + __m67_alive_b64
    if '/*__M671_ALIVE__*/null' not in m67extras:
        raise SystemExit('[build] m671 alive placeholder missing')
    m67extras = m67extras.replace('/*__M671_ALIVE__*/null', json.dumps(__m67_alive_meta, ensure_ascii=False, separators=(',', ':')))
    marker = '  // ---------- 입력 ----------\n'
    if src.count(marker) != 1:
        raise SystemExit('[build] input marker count ' + str(src.count(marker)))
    def __m6715_slim(t):
        # M6.7.16 — 대용량 index.html 3.8MB 한도: 백틱 템플릿이 없는 파트는 줄 앞뒤 공백만 제거(의미 동일)
        if '`' in t or 'window.__HA_M673__ = {' in t:
            return t
        return '\n'.join(ln.strip() for ln in t.split('\n'))
    __m6715_parts = [audio, view, extra, toolbar33, m34extras, m38extras, m39extras, m40extras, m41extras, m42extras, m43extras, m44extras, m45extras, m46extras, m48extras, m49extras, m50extras, m51extras, m52extras, m53extras, m54extras, m55extras, m56extras, m58extras, m59extras, m60extras, m601extras, m602extras, m61extras, m611extras, m612extras, m613extras, m62extras, m63extras, m632extras, m633extras, m64extras, m65extras, m651extras, m66extras, m661extras, m662fixes, m663extras, m664extras, m665fixes, m67extras, m672extras, m673notes, m674ranking, m674attendance, m678review, m6710fixes, m6711fixes, m6712fixes, m6713help, m6715spa, m6716life]
    src = src.replace(marker, '\n'.join(__m6715_slim(x) for x in __m6715_parts) + '\n' + marker)

    # ---------- 4e. rename 2D render and add dispatcher ----------
    src = must_replace(src, '\n  function render() {\n    const w = viewport.clientWidth, h = viewport.clientHeight;\n    ctx.clearRect(0, 0, w, h);',
                       '\n  function render2D() {\n    const w = viewport.clientWidth, h = viewport.clientHeight;\n    ctx.clearRect(0, 0, w, h);',
                       label='rename render2D')
    src = must_replace(src,
        '  // ---------- 메인 루프 & 부트 ----------',
        '  function render(dt) {\n    if (view3d) { view3d.render(dt); }\n    else { render2D(); }\n  }\n\n  // ---------- 메인 루프 & 부트 ----------',
        label='render dispatcher')
    src = must_replace(src, '    render();\n    if (ts - hudAt > 250)', '    render(rawDt);\n    if (ts - hudAt > 250)', label='loop render(dt)')
    # M6.7.12 — 저장 쓰기 폭주 수리: 루프가 4초에 한 번만 saveState(false) 를 시도하도록 lastSaveAt 동기화 (m34Save 스로틀과 어긋나 매 프레임 호출되던 문제)
    src = must_replace(src,
        '    if (saveDirty && ts - lastSaveAt > 4000) saveState(false);\n    requestAnimationFrame(loop);',
        '    if (saveDirty && ts - lastSaveAt > 4000) { lastSaveAt = ts; saveState(false); }\n    requestAnimationFrame(loop);',
        label='M6.7.12 autosave storm guard')
    # ---------- 4e-2. M5.8: 타이틀/시작 화면이 열려 있는 동안 시뮬레이션 일시정지 ----------
    src = must_replace(src,
        '    if (speed > 0) {\n      acc += rawDt * speed;',
        '    var __m663Sp = (typeof window !== "undefined" && typeof window.__HA_M663_EFF__ === "function") ? window.__HA_M663_EFF__(speed) : (speed > 1 ? 1 : speed);\n'
        '    if (__m663Sp > 0 && !(typeof window !== "undefined" && window.__HA_M58__ && window.__HA_M58__.simPaused && window.__HA_M58__.simPaused())) {\n'
        '      acc += rawDt * __m663Sp;',
        label='M5.8 title pause + M6.6.3 1x speed clamp')
    # M6.6.3 — 배속 버튼 클릭도 1배속 고정(1 초과는 1로 클램프)
    src = must_replace(src,
        '    speed = Number(btn.dataset.spd);\n  }));',
        '    speed = Math.min(1, Math.max(0, Number(btn.dataset.spd) || 0)); /* M6.6.3 1x 고정 */\n  }));',
        label='M6.6.3 1x speed click clamp')

    # ---------- 4f. boot: M3 view ----------
    src = must_replace(src,
        '  function bootUI() {\n    if (!loadState()) newGame();\n    resize();',
        '  function bootUI() {\n'
        '    if (!loadState()) {\n'
        '      const presetUrl = (typeof location !== "undefined" && /[?&]preset=1/.test(location.search || ""));\n'
        '      if (HEADLESS || presetUrl) newGame(); else newGoshiwonGame();\n'
        '    } else if (!HEADLESS && G.startMode === \'legacy\' && !G.zones.length && !G.instances.length && !G.staff.length && !G.goals.completed) {\n'
        '      // M3.2 — 이전 버전(M3.1-)의 텅 빈 부지 저장은 한 번만 작은 고시원 스타터로 이어 시작\n'
        '      newGoshiwonGame(); saveState(true);\n'
        '    }\n'
        '    h3InitBoot();\n'
        '    resize();',
        label='bootUI view3d + goshiwon default')

    # ---------- 4f-2. M3.2: save startMode / tutDone (legacy save migration marker) ----------
    src = must_replace(src,
        "    paidTxIds: G.paidTxIds.slice(-600), hireCounts: G.hireCounts, autoWall: G.autoWall, rngState: RNG.s\n  };",
        "    paidTxIds: G.paidTxIds.slice(-600), hireCounts: G.hireCounts, autoWall: G.autoWall, rngState: RNG.s,\n    startMode: G.startMode || 'legacy', tutDone: !!G.tutDone\n  };",
        label='snapshot startMode/tutDone')
    src = must_replace(src,
        "    autoWall: !!snap.autoWall, rngState: snap.rngState || 20261225,\n    spawnT: 4, blockedDirty: true, nextBlockedRetry: 0\n  };",
        "    autoWall: !!snap.autoWall, rngState: snap.rngState || 20261225,\n    startMode: snap.startMode || 'legacy', tutDone: !!snap.tutDone,\n    spawnT: 4, blockedDirty: true, nextBlockedRetry: 0\n  };",
        label='restoreSnap startMode/tutDone')

    # ---------- 4g. runtime render failure → 2D fallback + diag ----------
    src = must_replace(src,
        '    render(rawDt);\n    if (ts - hudAt > 250)',
        '    try { render(rawDt); }\n'
        '    catch (err) {\n'
        '      if (view3d) {\n'
        '        H3_LAST_ERR = (err && err.message) ? err.message : String(err);\n'
        '        try { console.error(\'[M3] render failed → 2D fallback\', err); } catch (e2) {}\n'
        '        view3d = null; try { window.__HA_VIEW3D__ = null; } catch (e2) {}\n'
        '        try { h3DiagSet(\'render\', \'ERR:\' + H3_LAST_ERR); h3DiagSet(\'error\', \'render: \' + H3_LAST_ERR); } catch (e3) {}\n'
        '        h3Teardown3D(); h3ShowDiag(\'M3 오류: \' + H3_LAST_ERR + \' · 2D로 표시 중\');\n'
        '      } else { try { console.error(\'[HA2D] render failed\', err); } catch (e2) {} }\n'
        '    }\n'
        '    if (ts - hudAt > 250)',
        label='loop render try/catch')

    # ---------- 4h. alert chips get a jump target ----------
    old_alerts = '''    const alerts = [];
    const inv = G.zones.filter(z => z.status !== 'valid').length;
    const blocked = G.jobs.filter(j => j.state === 'blocked').length;
    const broken = G.instances.filter(i => i.state === 'broken').length;
    const dirty = G.instances.filter(i => i.state === 'dirty').length;
    if (inv) alerts.push({ msg: '⚠ 미완성 구역 ' + inv + '개', warn: true });
    if (blocked) alerts.push({ msg: '🚫 막힌 작업 ' + blocked + '개', warn: true });
    if (broken) alerts.push({ msg: '🔧 고장 ' + broken + '개' + (staffCount('repair') ? '' : ' · 수리공 없음'), warn: true });
    if (dirty) alerts.push({ msg: '🧹 청소 대기 ' + dirty + '개', warn: false });
    document.getElementById('alertStrip').innerHTML = alerts.slice(0, 4).map(a => '<div class="alert-badge' + (a.warn ? ' warn' : '') + '">' + esc(a.msg) + '</div>').join('');'''
    new_alerts = '''    const alerts = [];
    const invZ = G.zones.filter(z => z.status !== 'valid');
    const inv = invZ.length;
    const blockedJ = G.jobs.filter(j => j.state === 'blocked');
    const blocked = blockedJ.length;
    const brokenI = G.instances.filter(i => i.state === 'broken');
    const broken = brokenI.length;
    const dirtyI = G.instances.filter(i => i.state === 'dirty');
    const dirty = dirtyI.length;
    const _instC = function (it) { const s = instSize(it); return { x: it.x + s.w / 2, y: it.y + s.h / 2, r: Math.max(s.w, s.h) / 2 + 0.25 }; };
    const _jobC = function (j) { const it = instByUid(j.targetUid); if (it) return _instC(it); const z = j.zoneId ? zoneById(j.zoneId) : null; if (z) return { x: (z.x1 + z.x2 + 1) / 2, y: (z.y1 + z.y2 + 1) / 2, r: Math.max(z.x2 - z.x1 + 1, z.y2 - z.y1 + 1) / 2 + 0.25 }; return null; };
    if (inv) { const z = invZ[0]; alerts.push({ msg: '⚠ 미완성 구역 ' + inv + '개', warn: true, tx: (z.x1 + z.x2 + 1) / 2, ty: (z.y1 + z.y2 + 1) / 2, r: Math.max(z.x2 - z.x1 + 1, z.y2 - z.y1 + 1) / 2 + 0.25 }); }
    if (blocked) { const c = _jobC(blockedJ[0]); alerts.push({ msg: '🚫 막힌 작업 ' + blocked + '개', warn: true, tx: c ? c.x : null, ty: c ? c.y : null, r: c ? c.r : 1 }); }
    if (broken) { const c = _instC(brokenI[0]); alerts.push({ msg: '🔧 고장 ' + broken + '개' + (staffCount('repair') ? '' : ' · 수리공 없음'), warn: true, tx: c.x, ty: c.y, r: c.r }); }
    if (dirty) { const c = _instC(dirtyI[0]); alerts.push({ msg: '🧹 청소 대기 ' + dirty + '개', warn: false, tx: c.x, ty: c.y, r: c.r }); }
    window.__HA_M50_ALERTS__ = alerts;
    document.getElementById('alertStrip').innerHTML = alerts.slice(0, 4).map(function (a) {
      const jump = (a.tx !== null && a.tx !== undefined) ? ' data-ax="' + a.tx + '" data-ay="' + a.ty + '" data-ar="' + (a.r || 1) + '"' : '';
      return '<div class="alert-badge' + (a.warn ? ' warn' : '') + (jump ? ' jump' : '') + '"' + jump + '>' + esc(a.msg) + '</div>';
    }).join('');'''
    src = must_replace(src, old_alerts, new_alerts, label='alert chips with jump targets')

    # ---------- 4i. empty-lot start: newEmptyGame + ops card + reset modal ----------
    anchor = '\n// =========================================================================\n// 4. 저장 (A/B 슬롯 + 검증값 + active 포인터)'
    src = must_replace(src, anchor, '\n' + NEW_EMPTY_GAME + anchor, label='newEmptyGame insert')
    if "cardHtml('ops:reset', '🏠', '작은 고시원'" not in src or "cardHtml('ops:empty', '🌱', '완전 빈 부지'" not in src:
        raise SystemExit('[build] M3.3 ops goshiwon/empty cards missing')
    src = must_replace(src, "      else if (op === 'reset') openResetModal();",
                       "      else if (op === 'empty') openEmptyModal();\n      else if (op === 'reset') openGoshiwonModal();\n      else if (op === 'diag') { if (window.__HA_DIAG_OPEN__) window.__HA_DIAG_OPEN__(); }\n      else if (op === 'm59season') { try { if (window.__HA_M59__ && window.__HA_M59__.openPanel) window.__HA_M59__.openPanel(); } catch (e59) {} }",
                       label='ops empty/reset handlers')
    src = must_replace(src, "모든 건설·돈·손님 기록이 사라지고 시작 상태로 돌아갑니다.",
                       "모든 건설·돈·손님 기록이 사라지고 <b>빈 잔디 부지</b>에서 새로 시작합니다.", label='reset modal copy')
    src = must_replace(src, "        newGame(); saveState(true); selected = null; centerCamera(); renderStrip(); updateHud(); closeModal(); showToast('새 게임을 시작했어요');",
                       "        newEmptyGame(); saveState(true); selected = null; inspectorOpen = false; inspectPanel.classList.remove('show'); centerCamera(); setMode('build'); tool = 'pan'; renderStrip(); updateHud(); closeModal(); showToast('🌱 빈 부지에서 새로 시작했어요!');",
                       label='reset modal action')
    src = must_replace(src, "    newGame: newGame,\n    simulate: simulate,",
                       "    newGame: newGame,\n    newEmptyGame: newEmptyGame,\n    newGoshiwonGame: newGoshiwonGame,\n    simulate: simulate,", label='export newGoshiwonGame')

    # ---------- 4j. M3.1 player-language copy (no dev terms like valid/무효/BLOCKED) ----------
    src = must_replace(src, "z.status === 'valid' ? '<span class=\"ip-ok\">유효</span>' : '<span class=\"ip-warn\">무효: '",
                       "z.status === 'valid' ? '<span class=\"ip-ok\">✓ 완성</span>' : '<span class=\"ip-warn\">아직: '", label='inspect zone status copy')
    src = must_replace(src, "'<div class=\"ip-warn\">🚫 BLOCKED 작업 '", "'<div class=\"ip-warn\">🚫 막힌 작업 '", label='blocked copy')

    # ===================== M3.4 =====================
    # --- 5a. 사이드 툴: 방 템플릿(🏠) · 타이틀(🎬)
    src = must_replace(src,
        '      <button class="icon-btn cam" id="inspectToggle" title="점검 패널">📋</button>',
        '      <button class="icon-btn cam" id="roomTplBtn" title="3×3 고시원 방 템플릿">🏠</button>\n'
        '      <button class="icon-btn cam" id="m34HomeBtn" title="타이틀 화면">🎬</button>\n'
        '      <button class="icon-btn cam" id="inspectToggle" title="점검 패널">📋</button>',
        label='M3.4 side-tools buttons')

    # --- 5b. 컨텍스트 액션 바 (뷰포트 하단)
    src = must_replace(src,
        '    <div class="toast" id="toast"></div>',
        '    <div class="toast" id="toast"></div>\n    <div class="m34-ctxbar" id="m34CtxBar" hidden></div>\n    <button class="m43-cancel" id="m43Cancel" type="button" hidden>↩ 취소</button>\n    <button class="m44-selx" id="m44SelX" type="button" aria-label="선택한 가구 삭제" hidden>✕</button>',
        label='M3.4 ctx bar')

    # ---------- 5e. M4.3: 하단 액션 바(원샷 프리셋 · 가구 연속 배치) ----------
    src = must_replace(src,
        '    <div class="m39-quick" id="m39Quick" hidden></div>\n    <div class="tool-strip" id="toolStrip"></div>',
        '    <div class="m39-quick" id="m39Quick" hidden></div>\n    <div class="m43-bar" id="m43Bar" hidden></div>\n    <div class="tool-strip" id="toolStrip"></div>',
        label='M4.3 bar markup')

    # --- 5c. 인트로 · 월간 선물 · 아이디어 팝업 마크업
    src = must_replace(src, '\n<div class="modal-bg" id="modalBg">',
                       '\n' + M34_DIALOGS_HTML + '\n<div class="modal-bg" id="modalBg">',
                       label='M3.4 dialogs markup')

    # --- 5d. 핵심 로직 훅/변경 (헤드리스 계약 유지)
    src = must_replace(src, 'const DEMOLISH_REFUND = 0.5;',
        'const DEMOLISH_REFUND = HEADLESS ? 0.5 : 1; /* M3.4: 플레이에서는 100% 전액 환급 (헤드리스 verify_m1 T15 계약 유지) */\n'
        'function m34Hook(name) {\n'
        '  try {\n'
        '    const h = (typeof window !== \'undefined\') ? window.__HA_M34_H__ : null;\n'
        '    if (!h || typeof h[name] !== \'function\') return undefined;\n'
        '    return h[name].apply(null, Array.prototype.slice.call(arguments, 1));\n'
        '  } catch (e) { return undefined; }\n'
        '}',
        label='DEMOLISH_REFUND + m34Hook')

    src = must_replace(src, "{ id: 'demolish', emoji: '🔨', name: '철거', cost: '50% 환급' },",
                       "{ id: 'demolish', emoji: '🔨', name: '철거', cost: '100% 환급' },", label='demolish cost label')

    # tryPlaceItem — paidCost/source + 무료(월간 선물) 즉시 설치
    src = must_replace(src,
        "  const txId = 'tx_' + (++G.seq);\n"
        "  G.cash -= cost;\n"
        "  G.daily.capex += cost;\n"
        "  G.paidTxIds.push(txId);\n"
        "  const inst = { uid: 'i_' + (++G.seq), itemId: itemId, x: ox, y: oy, rot: ((rot || 0) % 4 + 4) % 4, state: 'pending_build', paidPrice: cost, paidTxId: txId, reserved: [], progress: 0, broken: false };\n"
        "  G.instances.push(inst);\n"
        "  reindexInstances();\n"
        "  if (G.tiles[oy][ox].floor === 'grass') G.tiles[oy][ox].floor = 'wood';\n"
        "  enqueueJob('build', inst.uid, zone ? zone.id : null, { paidTxId: txId });\n"
        "  bumpTopology();",
        "  const isGift = cost <= 0;\n"
        "  const txId = (isGift ? 'tx_gift_' : 'tx_') + (++G.seq);\n"
        "  G.cash -= cost;\n"
        "  if (cost > 0) G.daily.capex += cost;\n"
        "  G.paidTxIds.push(txId);\n"
        "  const inst = { uid: 'i_' + (++G.seq), itemId: itemId, x: ox, y: oy, rot: ((rot || 0) % 4 + 4) % 4, state: isGift ? 'ready' : 'pending_build', paidPrice: cost, paidTxId: txId, paidCost: cost, source: isGift ? 'gift' : 'paid', reserved: [], progress: isGift ? 1 : 0, broken: false };\n"
        "  G.instances.push(inst);\n"
        "  reindexInstances();\n"
        "  if (G.tiles[oy][ox].floor === 'grass') G.tiles[oy][ox].floor = 'wood';\n"
        "  if (!isGift) enqueueJob('build', inst.uid, zone ? zone.id : null, { paidTxId: txId });\n"
        "  bumpTopology();",
        label='tryPlaceItem paidCost/gift')

    # demolishInstance — paidCost 기준 환급(스타터/선물 0)
    src = must_replace(src,
        "  const refund = Math.floor(inst.paidPrice * DEMOLISH_REFUND);\n"
        "  G.cash += refund; G.daily.refunds += refund;",
        "  const _tx = String(inst.paidTxId || '');\n"
        "  const _basis = (inst.paidCost !== undefined && inst.paidCost !== null) ? inst.paidCost : ((_tx.indexOf('tx_starter_') === 0 || _tx.indexOf('tx_gift_') === 0) ? 0 : inst.paidPrice);\n"
        "  const refund = Math.floor(_basis * DEMOLISH_REFUND);\n"
        "  G.cash += refund; G.daily.refunds += refund;",
        label='demolishInstance paidCost basis')

    # snapshot / restoreSnap
    src = must_replace(src,
        "instances: G.instances.map(i => ({ uid: i.uid, itemId: i.itemId, x: i.x, y: i.y, rot: i.rot, state: i.state, paidPrice: i.paidPrice, paidTxId: i.paidTxId, reserved: i.reserved.slice(), progress: i.progress || 0, broken: i.broken ? 1 : 0 })),",
        "instances: G.instances.map(i => ({ uid: i.uid, itemId: i.itemId, x: i.x, y: i.y, rot: i.rot, state: i.state, paidPrice: i.paidPrice, paidTxId: i.paidTxId, paidCost: (i.paidCost !== undefined ? i.paidCost : i.paidPrice), source: i.source || 'paid', reserved: i.reserved.slice(), progress: i.progress || 0, broken: i.broken ? 1 : 0 })),",
        label='snapshot instance paidCost')
    src = must_replace(src,
        "staff: G.staff.map(s => ({ id: s.id, role: s.role, name: s.name, skill: s.skill, wagePerDay: s.wagePerDay, x: r2(s.x), y: r2(s.y), profile: s.profile, hiredDay: s.hiredDay })),",
        "staff: G.staff.map(s => ({ id: s.id, role: s.role, name: s.name, skill: s.skill, wagePerDay: s.wagePerDay, x: r2(s.x), y: r2(s.y), profile: s.profile, hiredDay: s.hiredDay, nick: s.nick || '', xp: s.xp || 0, gifts: s.gifts || 0, tips: s.tips || 0, stats: s.stats || null, moraleUntil: r2(s.moraleUntil || 0), appliedLv: (typeof s.appliedLv === 'number' ? s.appliedLv : 0) })),",
        label='snapshot staff M3.4 fields')
    src = must_replace(src,
        "hadRoom: g.hadRoom, svcPaid: !!g.svcPaid })),",
        "hadRoom: g.hadRoom, svcPaid: !!g.svcPaid, thoughts: (g.thoughts || []).slice(-5), thinkCd: g.thinkCd || 0, m34Thought: g.m34Thought || '', m34ThoughtT: g.m34ThoughtT || 0 })),",
        label='snapshot guest thoughts')
    src = must_replace(src,
        "    startMode: G.startMode || 'legacy', tutDone: !!G.tutDone\n  };",
        "    startMode: G.startMode || 'legacy', tutDone: !!G.tutDone, ownerStaffId: G.ownerStaffId || null\n  };",
        label='snapshot ownerStaffId')
    src = must_replace(src,
        "    startMode: snap.startMode || 'legacy', tutDone: !!snap.tutDone,\n    spawnT: 4, blockedDirty: true, nextBlockedRetry: 0",
        "    startMode: snap.startMode || 'legacy', tutDone: !!snap.tutDone, ownerStaffId: snap.ownerStaffId || null,\n    spawnT: 4, blockedDirty: true, nextBlockedRetry: 0",
        label='restoreSnap ownerStaffId')
    src = must_replace(src,
        "  G.instances = (snap.instances || []).map(i => ({ uid: i.uid, itemId: i.itemId, x: i.x, y: i.y, rot: i.rot || 0, state: i.state, paidPrice: i.paidPrice, paidTxId: i.paidTxId, reserved: i.reserved || [], progress: i.progress || 0, broken: !!i.broken })).filter(i => !!ITEM_BY_ID[i.itemId]);",
        "  G.instances = (snap.instances || []).map(i => {\n"
        "    const _tx = String(i.paidTxId || '');\n"
        "    const _starter = _tx.indexOf('tx_starter_') === 0 || _tx.indexOf('tx_gift_') === 0;\n"
        "    return { uid: i.uid, itemId: i.itemId, x: i.x, y: i.y, rot: i.rot || 0, state: i.state, paidPrice: i.paidPrice, paidTxId: i.paidTxId, reserved: i.reserved || [], progress: i.progress || 0, broken: !!i.broken, paidCost: (i.paidCost !== undefined ? i.paidCost : (_starter ? 0 : (i.paidPrice || 0))), source: i.source || (_starter ? 'starter' : 'paid') };\n"
        "  }).filter(i => !!ITEM_BY_ID[i.itemId]);",
        label='restoreSnap instance paidCost')
    src = must_replace(src,
        "  G.staff = (snap.staff || []).map(s => ({ id: s.id, role: s.role, name: s.name, skill: s.skill, wagePerDay: s.wagePerDay, hiredDay: s.hiredDay, x: s.x, y: s.y, path: [], jobId: null, state: 'idle', bubble: '', bubbleT: 0, profile: s.profile }));",
        "  G.staff = (snap.staff || []).map(s => ({ id: s.id, role: s.role, name: s.name, skill: s.skill, wagePerDay: s.wagePerDay, hiredDay: s.hiredDay, x: s.x, y: s.y, path: [], jobId: null, state: 'idle', bubble: '', bubbleT: 0, profile: s.profile, nick: s.nick || '', xp: s.xp || 0, gifts: s.gifts || 0, tips: s.tips || 0, stats: s.stats || null, moraleUntil: s.moraleUntil || 0, appliedLv: (typeof s.appliedLv === 'number' ? s.appliedLv : 0) }));",
        label='restoreSnap staff M3.4 fields')
    src = must_replace(src,
        "    o.kind = kind; o.path = []; o.bubble = ''; o.bubbleT = 0;",
        "    o.kind = kind; o.path = []; o.bubble = ''; o.bubbleT = 0; o.thoughts = o.thoughts || []; o.thinkCd = o.thinkCd || 0; o.m34ThoughtT = o.m34ThoughtT || 0;",
        label='restoreSnap guest thoughts')

    # 작업 속도(스탯·레벨·사기·사장) & 완료 보상 훅
    src = must_replace(src,
        "    } else if (j.state === 'working') {\n      j.progress += dt;\n      if (j.progress >= j.totalTicks) completeJob(j);\n    }",
        "    } else if (j.state === 'working') {\n      j.progress += dt * (function () { const r = m34Hook('staffSpeed', s, j); return (typeof r === 'number' && isFinite(r)) ? r : 1; })();\n      if (j.progress >= j.totalTicks) completeJob(j);\n    }",
        label='M3.4 staff speed hook')
    src = must_replace(src,
        "  if (worker) { worker.jobId = null; worker.state = 'idle'; worker.path = []; worker.bubble = ''; worker.bubbleT = 0; }\n  const idx = G.jobs.indexOf(j);",
        "  m34Hook('staffWorkReward', worker, j);\n  if (worker) { worker.jobId = null; worker.state = 'idle'; worker.path = []; worker.bubble = ''; worker.bubbleT = 0; }\n  const idx = G.jobs.indexOf(j);",
        label='M3.4 staff reward hook')

    # 청소/수리 중 대기 훅
    src = must_replace(src,
        "function spawnGuest() {\n  const rooms = freeRooms();\n  if (!rooms.length) return null;",
        "function spawnGuest() {\n  const rooms = freeRooms();\n  if (!rooms.length && !m34Hook('hasWaitingRoom')) return null;",
        label='M3.4 spawn wait-clean guest')
    src = must_replace(src,
        "function guestCheckin(g) {\n  const rooms = freeRooms();\n  if (!rooms.length) {",
        "function guestCheckin(g) {\n  const rooms = freeRooms();\n  if (!rooms.length && m34Hook('waitForCleaning', g)) return;\n  if (!rooms.length) {",
        label='M3.4 waitForCleaning hook')
    src = must_replace(src,
        "  g.path = path; g.state = 'toRoom'; g.timer = 18 + chosen.def.tier * 2;",
        "  g.path = path; g.state = 'toRoom'; g.timer = 18 + chosen.def.tier * 2; g.timerMax = g.timer;",
        label='M3.4 toRoom timerMax')
    src = must_replace(src,
        "          g.state = 'checkin';\n          const rec = staffCount('reception');\n          g.timer = 2.0 / (1 + (rec - 1) * 0.45) * (hasKiosk() ? 0.7 : 1);",
        "          g.state = 'checkin';\n          const rec = staffCount('reception');\n          g.timer = 2.0 / (1 + (rec - 1) * 0.45) * (hasKiosk() ? 0.7 : 1);\n          g.timerMax = g.timer;",
        count=2, label='M3.4 checkin timerMax')
    src = must_replace(src,
        "        if (fd) releaseSeat(fd, g.id);\n        guestCheckin(g);\n      }\n    }",
        "        if (fd) releaseSeat(fd, g.id);\n        guestCheckin(g);\n        m34Hook('checkinDone', g);\n      }\n    }",
        label='M3.4 checkinDone hook')
    src = must_replace(src,
        "          g.state = 'waitServe'; g.timer = 9;",
        "          g.state = 'waitServe'; g.timer = 9; g.timerMax = 9;",
        label='M3.4 waitServe timerMax')
    # M6.3.1 — 다른 층 시설(위층 바·식당) 주문 대기: 서버가 계단·엘리베이터로 이동하는 시간만큼 대기 여유(층당 +5초).
    #            같은 층 주문은 기존 9초 그대로(변화 0).
    src = must_replace(src,
        "          g.state = 'waitServe'; g.timer = 9; g.timerMax = 9;",
        "          g.state = 'waitServe'; var _m631z = g.serviceZoneId ? zoneById(g.serviceZoneId) : null; var _m631zf = _m631z ? (_m631z.floorId | 0) : (g.floor | 0); g.timer = 9 + Math.max(0, _m631zf) * 5; g.timerMax = g.timer;",
        label='M6.3.1 multi-floor waitServe travel allowance')
    src = must_replace(src,
        "          g.state = 'using'; g.timer = g.serviceType === 'spa' ? 8 : 6;\n          g.bubble = g.serviceType === 'spa' ? '♨️ 힐링 중' : '🏋️ 운동 중'; g.bubbleT = g.timer;",
        "          g.state = 'using'; g.timer = (g.serviceType === 'spa' || g.serviceType === 'dancehall') ? 8 : (g.serviceType === 'skylounge' ? 10 : 6); g.timerMax = g.timer;\n          g.bubble = g.serviceType === 'spa' ? '♨️ 힐링 중' : g.serviceType === 'dancehall' ? '🪩 신나게 한 곡!' : g.serviceType === 'skylounge' ? '🌇 야경 한 잔!' : '🏋️ 운동 중'; g.bubbleT = g.timer;",
        label='M3.4/M6.4 using timerMax + dancehall/skylounge bubble')
    src = must_replace(src,
        "  g.state = 'using'; g.timer = 2.5;",
        "  g.state = 'using'; g.timer = 2.5; g.timerMax = 2.5;",
        label='M3.4 serveDone timerMax')
    src = must_replace(src,
        "    const g = G.guests[i];\n    if (g.bubbleT > 0) g.bubbleT -= dt;\n    const st = g.state;",
        "    const g = G.guests[i];\n    if (g.bubbleT > 0) g.bubbleT -= dt;\n    if (m34Hook('guestTick', g, dt) === 'skip') continue;\n    const st = g.state;",
        label='M3.4 guestTick hook')

    # 점검 패널 확장 훅
    src = must_replace(src,
        "          parts.push('<button class=\"sub-btn\" id=\"ipEraseZone\" style=\"margin-top:6px\" data-zone=\"' + z.id + '\">이 구역 지우기</button>');",
        "          parts.push('<button class=\"sub-btn\" id=\"ipEraseZone\" style=\"margin-top:6px\" data-zone=\"' + z.id + '\">이 구역 지우기</button>');\n          { const _zh = m34Hook('zoneInspectorHtml', z); if (_zh) parts.push(_zh); }",
        label='M3.4 zone inspector hook')
    src = must_replace(src,
        "          if (inst.paidTxId) parts.push('<div><small>결제 1회 기록: ' + esc(inst.paidTxId) + '</small></div>');",
        "          if (inst.paidTxId) parts.push('<div><small>결제 1회 기록: ' + esc(inst.paidTxId) + '</small></div>');\n          { const _ih = m34Hook('instInspectorHtml', inst, d); if (_ih) parts.push(_ih); }",
        label='M3.4 inst inspector hook')
    src = must_replace(src,
        "          parts.push('<div>대기 ' + g.waitSec.toFixed(1) + '초 / 인내심 ' + g.patience.toFixed(1) + '초</div>');",
        "          parts.push('<div>대기 ' + g.waitSec.toFixed(1) + '초 / 인내심 ' + g.patience.toFixed(1) + '초</div>');\n          { const _gh = m34Hook('guestInspectorHtml', g); if (_gh) parts.push(_gh); }",
        label='M3.4 guest inspector hook')
    src = must_replace(src,
        "          parts.push('<button class=\"sub-btn\" id=\"ipFireStaff\" style=\"margin-top:6px\" data-staff=\"' + s.id + '\">내보내기</button>');",
        "          parts.push('<button class=\"sub-btn\" id=\"ipFireStaff\" style=\"margin-top:6px\" data-staff=\"' + s.id + '\">내보내기</button>');\n          { const _sh = m34Hook('staffInspectorHtml', s); if (_sh) parts.push(_sh); }",
        label='M3.4 staff inspector hook')

    # ===================== M3.5 =====================
    # 오늘 입장 손님 수 카운터 (spawnGuest 훅)
    src = must_replace(src, "  G.guests.push(g);\n  return g;\n}",
                       "  G.guests.push(g);\n  m34Hook('guestSpawned', g);\n  return g;\n}",
                       label='M3.5 guestSpawned hook')

    # 2D 폴백 탭 입력에도 방 템플릿 지원
    src = must_replace(src,
        "    } else if (tool.indexOf('item:') === 0 && movedDist < 8 && t) {\n      const inst = tryPlaceItem(tool.slice(5), t.x, t.y, itemRot);\n      if (inst) addFloat((t.x + 0.5) * TILE, t.y * TILE, '📐 주문!', '#3d7fd0');\n    }",
        "    } else if (tool.indexOf('item:') === 0 && movedDist < 8 && t) {\n      const inst = tryPlaceItem(tool.slice(5), t.x, t.y, itemRot);\n      if (inst) addFloat((t.x + 0.5) * TILE, t.y * TILE, '📐 주문!', '#3d7fd0');\n    } else if (tool === 'roomtpl' && movedDist < 8 && t) {\n      m34Hook('placeRoomTemplate', t.x, t.y);\n    }",
        label='M3.4 2D fallback roomtpl')

    # 부트 후 인트로 화면
    src = must_replace(src,
        "    lastTs = performance.now();\n    requestAnimationFrame(loop);\n  }\n  bootUI();",
        "    lastTs = performance.now();\n    requestAnimationFrame(loop);\n    m34Hook('bootAfter');\n  }\n  bootUI();",
        label='M3.4 boot hook')

    # ===================== M3.4 (P0) — 타일 유료 지불 추적 (무료 스타터 100% 환급 허공 생성 차단) =====================
    src = must_replace(src,
        "function encodeTiles() {\n  const fl = [], wl = [], dl = [];\n  for (let y = 0; y < G.rows; y++) {\n    let a = '', b = '', c = '';\n    for (let x = 0; x < G.cols; x++) { const t = G.tiles[y][x]; a += FLOOR_ENC[t.floor] || 'g'; b += t.wall ? '1' : '0'; c += t.door ? '1' : '0'; }\n    fl.push(a); wl.push(b); dl.push(c);\n  }\n  return { w: G.cols, h: G.rows, fl: fl, wl: wl, dl: dl };\n}",
        "function encodeTiles() {\n  const fl = [], wl = [], dl = [], pm = [];\n  for (let y = 0; y < G.rows; y++) {\n    let a = '', b = '', c = '', d = '';\n    for (let x = 0; x < G.cols; x++) { const t = G.tiles[y][x]; a += FLOOR_ENC[t.floor] || 'g'; b += t.wall ? '1' : '0'; c += t.door ? '1' : '0'; d += String((t.pf ? 1 : 0) | (t.pw ? 2 : 0) | (t.pd ? 4 : 0)); }\n    fl.push(a); wl.push(b); dl.push(c); pm.push(d);\n  }\n  return { w: G.cols, h: G.rows, fl: fl, wl: wl, dl: dl, pm: pm };\n}",
        label='M3.4 encodeTiles paid mask')
    src = must_replace(src,
        "    for (let x = 0; x < e.w; x++) row.push({ floor: FLOOR_DEC[e.fl[y][x]] || 'grass', wall: e.wl[y][x] === '1', door: e.dl[y][x] === '1' });",
        "    for (let x = 0; x < e.w; x++) {\n      const m = (e.pm && e.pm[y] && e.pm[y][x]) ? parseInt(e.pm[y][x], 10) : 0;\n      row.push({ floor: FLOOR_DEC[e.fl[y][x]] || 'grass', wall: e.wl[y][x] === '1', door: e.dl[y][x] === '1', pf: !!(m & 1), pw: !!(m & 2), pd: !!(m & 4) });\n    }",
        label='M3.4 decodeTiles paid mask')
    src = must_replace(src,
        "    for (let x = 0; x < G.cols; x++) row.push({ floor: y === G.rows - 1 ? 'road' : 'grass', wall: false, door: false });",
        "    for (let x = 0; x < G.cols; x++) row.push({ floor: y === G.rows - 1 ? 'road' : 'grass', wall: false, door: false, pf: false, pw: false, pd: false });",
        label='M3.4 buildTiles paid flags')
    src = must_replace(src,
        "    G.cash -= WALL_COST; G.daily.capex += WALL_COST; t.wall = true; t.door = false; bumpTopology(); return true;",
        "    G.cash -= WALL_COST; G.daily.capex += WALL_COST; t.wall = true; t.door = false; t.pw = true; t.pd = false; bumpTopology(); return true;",
        label='M3.4 paintTile wall paid')
    src = must_replace(src,
        "    G.cash -= DOOR_COST; G.daily.capex += DOOR_COST; t.wall = false; t.door = true; bumpTopology(); return true;",
        "    G.cash -= DOOR_COST; G.daily.capex += DOOR_COST; t.wall = false; t.door = true; t.pd = true; t.pw = false; bumpTopology(); return true;",
        label='M3.4 paintTile door paid')
    src = must_replace(src,
        "    G.cash -= cost; G.daily.capex += cost; t.floor = f; return true;",
        "    G.cash -= cost; G.daily.capex += cost; t.floor = f; t.pf = cost > 0; return true;",
        label='M3.4 paintTile floor paid')
    src = must_replace(src,
        "  if (t.door) { const r = Math.floor(DOOR_COST * DEMOLISH_REFUND); G.cash += r; G.daily.refunds += r; t.door = false; bumpTopology(); saveState(); return true; }\n"
        "  if (t.wall) { const r = Math.floor(WALL_COST * DEMOLISH_REFUND); G.cash += r; G.daily.refunds += r; t.wall = false; bumpTopology(); saveState(); return true; }\n"
        "  if (t.floor !== 'grass' && t.floor !== 'road') { const r = Math.floor(FLOORS[t.floor].cost * DEMOLISH_REFUND); G.cash += r; G.daily.refunds += r; t.floor = 'grass'; saveState(); return true; }",
        "  if (t.door) { const r = t.pd ? Math.floor(DOOR_COST * DEMOLISH_REFUND) : 0; if (r) { G.cash += r; G.daily.refunds += r; } t.door = false; t.pd = false; bumpTopology(); saveState(); return true; }\n"
        "  if (t.wall) { const r = t.pw ? Math.floor(WALL_COST * DEMOLISH_REFUND) : 0; if (r) { G.cash += r; G.daily.refunds += r; } t.wall = false; t.pw = false; bumpTopology(); saveState(); return true; }\n"
        "  if (t.floor !== 'grass' && t.floor !== 'road') { const r = t.pf ? Math.floor(FLOORS[t.floor].cost * DEMOLISH_REFUND) : 0; if (r) { G.cash += r; G.daily.refunds += r; } t.floor = 'grass'; t.pf = false; saveState(); return true; }",
        label='M3.4 demolishTile paid-only refund')
    src = must_replace(src,
        "      G.cash -= WALL_COST; G.daily.capex += WALL_COST; t.wall = true; built++;",
        "      G.cash -= WALL_COST; G.daily.capex += WALL_COST; t.wall = true; t.pw = true; built++;",
        label='M3.4 autoWallZone paid flag')
    src = must_replace(src,
        "  const mk = isRoad => ({ floor: isRoad ? 'road' : 'grass', wall: false, door: false });",
        "  const mk = isRoad => ({ floor: isRoad ? 'road' : 'grass', wall: false, door: false, pf: false, pw: false, pd: false });",
        label='M3.4 expandLand paid flags')

    # ===================== M3.7 =====================
    # 1) 직원 탭 '📣 구인광고' 카드 클릭 → 블라인드 구인광고 모달
    src = must_replace(src,
        "  function handleToolClick(id) {\n    if (id.indexOf('hire:') === 0) {\n",
        "  function handleToolClick(id) {\n    if (id === 'staff:recruit') { try { if (window.__HA_M37__ && window.__HA_M37__.openRecruit) window.__HA_M37__.openRecruit(); } catch (eR37) {} return; }\n    if (id.indexOf('hire:') === 0) {\n",
        label='M3.7 staff:recruit handler')

    # ===================== M3.8 =====================
    # 0) M3.8 밸런스 보정 — 30게임일 시뮬레이션에서 확인된 '운영비 역전' 해소 (인건비·1등급 객실 요금)
    src = must_replace(src,
        "  reception: { name: '프런트 직원', emoji: '🛎️', hire: 180, wage: 60, desc: '체크인 처리 · 체크인 대기 시간 ↓' },\n"
        "  cleaner:   { name: '청소 직원',   emoji: '🧹', hire: 150, wage: 50, desc: '더러워진 침대·가구를 청소' },\n"
        "  builder:   { name: '건설 인부',   emoji: '👷', hire: 160, wage: 55, desc: '설계도(고스트)를 실제로 시공' },\n"
        "  repair:    { name: '수리공',      emoji: '🔧', hire: 180, wage: 60, desc: '고장 난 가구를 수리' },\n"
        "  server:    { name: '서버/바텐더', emoji: '🍽️', hire: 170, wage: 50, desc: '레스토랑·바 주문을 서빙' }",
        "  reception: { name: '프런트 직원', emoji: '🛎️', hire: 180, wage: 25, desc: '체크인 처리 · 체크인 대기 시간 ↓' },\n"
        "  cleaner:   { name: '청소 직원',   emoji: '🧹', hire: 150, wage: 20, desc: '더러워진 침대·가구를 청소' },\n"
        "  builder:   { name: '건설 인부',   emoji: '👷', hire: 160, wage: 22, desc: '설계도(고스트)를 실제로 시공' },\n"
        "  repair:    { name: '수리공',      emoji: '🔧', hire: 180, wage: 25, desc: '고장 난 가구를 수리' },\n"
        "  server:    { name: '서버/바텐더', emoji: '🍽️', hire: 170, wage: 22, desc: '레스토랑·바 주문을 서빙' }",
        label='M3.8 wage rebalance')
    src = must_replace(src,
        "const ROOM_NIGHT_BASE = [22, 39, 70, 125, 225];",
        "const ROOM_NIGHT_BASE = [26, 42, 75, 130, 230];",
        label='M3.8 room rate rebalance')

    # 1) M3.8 카드 핸들러: 직원 탭 🤝 FA 시장 · 운영 탭 ✈️ 지점 이적
    src = must_replace(src,
        "    if (id === 'staff:recruit') { try { if (window.__HA_M37__ && window.__HA_M37__.openRecruit) window.__HA_M37__.openRecruit(); } catch (eR37) {} return; }\n",
        "    if (id === 'staff:recruit') { try { if (window.__HA_M37__ && window.__HA_M37__.openRecruit) window.__HA_M37__.openRecruit(); } catch (eR37) {} return; }\n"
        "    if (id === 'staff:fa') { try { if (window.__HA_M38__ && window.__HA_M38__.openFA) window.__HA_M38__.openFA(); } catch (eR38a) {} return; }\n"
        "    if (id === 'ops:branch') { try { if (window.__HA_M38__ && window.__HA_M38__.openBranch) window.__HA_M38__.openBranch(); } catch (eR38b) {} return; }\n",
        label='M3.8 staff:fa + ops:branch handlers')

    # 2) 체크아웃 리뷰 저장 직후 → 시설 불만/칭찬 리뷰 확장 루프 훅 (헤드리스에서는 훅 없음 → 영향 0)
    src = must_replace(src,
        "    G.reviews.push(review);\n    if (G.reviews.length > 60) G.reviews.shift();\n    G.stats.reviewsTotal++;\n    // 평판 5요소는 체크아웃 리뷰로만 갱신 (EMA)",
        "    G.reviews.push(review);\n    if (G.reviews.length > 60) G.reviews.shift();\n    G.stats.reviewsTotal++;\n    m34Hook('reviewAfter', review, g);\n    // 평판 5요소는 체크아웃 리뷰로만 갱신 (EMA)",
        label='M3.7 reviewAfter hook')


    # ===================== M6.2.3 =====================
    # [GPT #509 P2④] 첫 손님 이름 통일 — 손님 이름 목록의 '하율' 을 스토리 첫 손님 '하늘' 로 통일
    src = must_replace(src,
        "const FIRST_NAMES = ['민지', '하준', '서연', '도윤', '지우', '시우', '수아', '예준', '채원', '지호', '하은', '주원', '서아', '건우', '윤서', '현우', '다은', '선우', '유나', '연우', '소율', '준서', '지민', '은우', '보라', '태민', '나연', '재원', '아린', '승현', '하율', '동혁', '수빈', '민재', '세아', '진우', '예린', '시헌', '라온', '유진'];",
        "const FIRST_NAMES = ['민지', '하준', '서연', '도윤', '지우', '시우', '수아', '예준', '채원', '지호', '하은', '주원', '서아', '건우', '윤서', '현우', '다은', '선우', '유나', '연우', '소율', '준서', '지민', '은우', '보라', '태민', '나연', '재원', '아린', '승현', '하늘', '동혁', '수빈', '민재', '세아', '진우', '예린', '시헌', '라온', '유진'];",
        label='M6.2.3 guest name 하율→하늘')

    # ===================== M6.4 =====================
    # 신규 시설(4F 몽글 댄스홀 · 5F 구름 위 스카이라운지) 셀프서비스 파이프라인 확장 (기존 4종 동작 불변)
    src = must_replace(src,
        "function serviceSeatTag(type) { return type === 'restaurant' ? 'table' : type === 'bar' ? 'seat' : type === 'spa' ? 'spa_core' : 'gym_equip'; }",
        "function serviceSeatTag(type) { return type === 'restaurant' ? 'table' : type === 'bar' ? 'seat' : type === 'spa' ? 'spa_core' : type === 'dancehall' ? 'dancehall_core' : type === 'skylounge' ? 'skylounge_core' : 'gym_equip'; }",
        label='M6.4 serviceSeatTag dancehall/skylounge')
    src = must_replace(src,
        "  if (ar === 'photo' && zone.type === 'spa') p += 0.2;\n  return p;",
        "  if (ar === 'photo' && zone.type === 'spa') p += 0.2;\n  if (zone.type === 'dancehall') { p = 0.30; if (ar === 'music' || ar === 'vip' || ar === 'photo') p += 0.40; }\n  if (zone.type === 'skylounge') { p = 0.26; if (ar === 'vip' || ar === 'photo' || ar === 'music') p += 0.38; }\n  return p;",
        label='M6.4 serviceChance dancehall/skylounge')
    src = must_replace(src,
        "  if (zone.type === 'spa') return 18 + g * 10 + def.tier * 3;\n  return 8 + g * 4 + def.tier;",
        "  if (zone.type === 'spa') return 18 + g * 10 + def.tier * 3;\n  if (zone.type === 'dancehall') return 20 + g * 8 + def.tier * 3;\n  if (zone.type === 'skylounge') return 24 + g * 9 + def.tier * 3;\n  return 8 + g * 4 + def.tier;",
        label='M6.4 serviceFee dancehall/skylounge')
    src = must_replace(src,
        "          const src = z.type === 'restaurant' ? 'restaurant' : z.type === 'bar' ? 'bar' : z.type === 'spa' ? 'spa' : 'gym';\n          addRevenue(src, fee); g.paid += fee;\n          if (z.type === 'spa') G.stats.spaUsed++; else if (z.type === 'gym') G.stats.gymUsed++;",
        "          const src = z.type === 'restaurant' ? 'restaurant' : z.type === 'bar' ? 'bar' : z.type === 'spa' ? 'spa' : z.type === 'dancehall' ? 'dancehall' : z.type === 'skylounge' ? 'skylounge' : 'gym';\n          addRevenue(src, fee); g.paid += fee;\n          if (z.type === 'spa') G.stats.spaUsed++; else if (z.type === 'gym') G.stats.gymUsed++; else if (z.type === 'dancehall') G.stats.dancehallUsed = (G.stats.dancehallUsed || 0) + 1; else if (z.type === 'skylounge') G.stats.skyloungeUsed = (G.stats.skyloungeUsed || 0) + 1;\n          try { if (window.__HA_M64__ && typeof window.__HA_M64__.onServiceUse === 'function') window.__HA_M64__.onServiceUse(g, z, inst, fee); } catch (eM64a) {}",
        label='M6.4 using branch src/stats/hook')
    src = must_replace(src,
        "    if (['restaurant', 'bar', 'spa', 'gym'].indexOf(z.type) === -1) continue;",
        "    if (['restaurant', 'bar', 'spa', 'gym', 'dancehall', 'skylounge'].indexOf(z.type) === -1) continue;",
        label='M6.4 base chooseService list')

    # ===================== M6.6.3 =====================
    # 피클 스토어 공개 전 클린 스캔 — 게임 코드 주석에 남아 있던 실명(동명님)을 중립 표기로 치환
    n_pii = src.count('동명님') + src.count('동명')
    src = src.replace('동명님', '기획').replace('동명', '기획')
    if '동명' in src:
        raise SystemExit('[build] M6.6.3 clean scan: 실명 잔존')
    print('[build] M6.6.3 clean scan sanitized tokens:', n_pii)

    OUT.write_text(src, encoding='utf-8')
    # M4.6 — 호텔 로비 BGM 루프본을 미니앱 폴더로 동봉 (상대경로 src="hotel_lobby_bgm_loop.mp3")
    bgm_src = PROJ / 'assets' / 'hotel_lobby_bgm_loop.mp3'
    if bgm_src.exists():
        shutil.copyfile(bgm_src, M3_ATLAS_DIR / 'hotel_lobby_bgm_loop.mp3')
    # M6.5 — OpenAssets(CC0 1.0) SFX 10종 (모노 64kbps mp3, 합계 ~64KB) 미니앱 폴더로 동봉
    sfx_dir = PROJ / 'assets' / 'm65_sfx'
    if sfx_dir.exists():
        for f in sorted(sfx_dir.glob('*.mp3')):
            shutil.copyfile(f, M3_ATLAS_DIR / f.name)
        print('[build] sfx copied:', len(list(sfx_dir.glob('*.mp3'))), 'files')
    # M6.6.4 — 타이틀 [게임 미리보기] 갤러리 이미지 (preview/p1_play.jpg · preview/p2_sky.jpg) 미니앱 폴더로 동봉
    preview_src = PROJ / 'assets' / 'preview'
    if preview_src.exists():
        preview_dst = M3_ATLAS_DIR / 'preview'
        preview_dst.mkdir(parents=True, exist_ok=True)
        for f in sorted(preview_src.glob('*.jpg')):
            shutil.copyfile(f, preview_dst / f.name)
        print('[build] preview copied:', [f.name for f in sorted(preview_dst.glob('*.jpg'))])
    print('[build] wrote', OUT, len(src), 'chars; atlases:', len(list(M3_ATLAS_DIR.glob('m3_atlas_*.webp'))),
          '; bgm:', (M3_ATLAS_DIR / 'hotel_lobby_bgm_loop.mp3').exists())


if __name__ == '__main__':
    main()
