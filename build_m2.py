#!/usr/bin/env python3
"""Build the M2 (Three.js 3D) index.html from the verified M1 backup + 3D parts.

Keeps the M1 simulation core byte-for-byte; replaces styles, body markup
additions, UI hook points, and injects the 3D engine inside the UI block.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]            # /workspace
PROJ = ROOT / 'hotel-architect-project'
PARTS = PROJ / 'm2_parts'
M1 = PROJ / 'backup' / 'm1_index.html'
OUT = ROOT / 'mini-apps' / 'hotel-tycoon' / 'index.html'
THREE_SRC = PROJ / 'vendor' / 'three.min.js'
THREE_DST = ROOT / 'mini-apps' / 'hotel-tycoon' / 'three.min.js'   # legacy external bundle (no longer used)

# ---- M2.2 diagnostic bootstrap (small independent script, BEFORE three-inline / main UI script) ----
HA_BOOT_SCRIPT = r'''<script id="ha-boot">
(function () {
  var D = window.__HA_DIAG__ = { build: 'M2.2', s0: 'HTML', s1: 'PENDING', s2: 'PENDING', three: 'PENDING', gl: 'PENDING', render: 'PENDING', rect: 'PENDING', mode: 'PENDING', errors: [], glProbes: [], glAttempts: [] };
  function $(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function lineText() {
    var s = 'BUILD=M2.2 | ';
    s += (D.s1 === 'JS_OK' ? 'S1 JS_OK' : 'S0 HTML');
    s += ' | JS=' + (D.s1 === 'JS_OK' ? 'OK' : 'PENDING');
    s += ' | THREE=' + D.three;
    s += ' | GL=' + D.gl;
    s += ' | RENDER=' + D.render;
    s += ' | MODE=' + D.mode;
    return s;
  }
  function extraText() {
    var parts = [];
    if (D.diagMsg) parts.push(String(D.diagMsg).slice(0, 220));
    if (D.errors && D.errors.length) parts.push('ERR: ' + D.errors.slice(0, 3).join(' ; ').slice(0, 260));
    if (D.glProbes && D.glProbes.length) {
      var pp = [];
      for (var i = 0; i < D.glProbes.length; i++) pp.push(D.glProbes[i].kind + ':' + D.glProbes[i].status);
      parts.push(pp.join(' · '));
    }
    if (D.glAttempts && D.glAttempts.length) {
      var aa = [];
      for (var j = 0; j < D.glAttempts.length; j++) aa.push('try' + D.glAttempts[j].attempt + (D.glAttempts[j].ok ? ':OK' : ':' + D.glAttempts[j].err));
      parts.push(aa.join(' · '));
    }
    return parts.join(' | ').slice(0, 520);
  }
  function detailText() {
    var out = [];
    try { out.push(lineText()); } catch (e) {}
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
    if (D.mode === '3D' && !hasErr) {
      b.setAttribute('data-state', 'ok');
      if (line) line.textContent = 'M2.2 · 3D OK';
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
  D.s1 = 'JS_OK';
  refresh();
  try { setTimeout(function () { refresh(); }, 350); } catch (e) {}
  try { window.addEventListener('load', function () { setTimeout(refresh, 250); }); } catch (e) {}
})();
</script>'''

# ---- M2.2 three-inline result check (runs right after <script id="three-inline">) ----
HA_BOOT_THREE_SCRIPT = r'''<script id="ha-boot-three">
(function () {
  try {
    var D = window.__HA_DIAG__;
    var has = (typeof THREE !== 'undefined');
    var rev = (has && THREE && THREE.REVISION) ? String(THREE.REVISION) : '';
    if (D) {
      D.s2 = 'THREE=' + (has ? (rev || 'LOADED') : 'MISSING');
      D.three = has ? (rev || 'LOADED') : 'MISSING';
      D.threeType = typeof THREE;
      D.windowTHREE = !!(window.THREE);
      if (!has) { if (D.errors.length < 12) D.errors.push('THREE undefined after three-inline'); }
    }
    if (typeof window.__HA_DIAG_REFRESH__ === 'function') window.__HA_DIAG_REFRESH__();
  } catch (e) {}
})();
</script>'''


def read(p):
    return Path(p).read_text(encoding='utf-8')


def must_replace(src, old, new, count=1, label=''):
    n = src.count(old)
    if n != count:
        raise SystemExit(f'[build] replace "{label or old[:60]}" expected {count} got {n}')
    return src.replace(old, new)


def main():
    src = read(M1)

    # ---------- 1. CSS ----------
    css = read(PROJ / 'm15_style.css')
    assert css.strip().startswith('<style>') and css.strip().endswith('</style>')
    css_inner = css.strip()[len('<style>'):-len('</style>')] + read(PARTS / 'm2_style_extra.css')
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
        '    <div class="guide-pill" id="guidePill"><span id="guideText"></span><button class="gp-btn" id="guideGo">로비 보기</button><button class="gp-x" id="guideClose">건너뛰기</button></div>\n'
        '    <div class="gesture-tip" id="gestureTip"></div>',
        label='guide pill')

    # ---------- 3. inline three.min.js (M2.1) + M2.2 diagnostic badge / bootstrap ----------
    # M2.2: an always-visible 1-line diagnostic badge sits at the very top of <body> with the static
    # initial state, and a tiny independent <script id="ha-boot"> records S1 JS_OK and global errors
    # (onerror / unhandledrejection / securitypolicyviolation). Because the tag carries an id (not a
    # bare <script>), verify_m1.py / ui_smoke.py's r'<script>(.*)</script>' still grabs exactly the
    # simulation/UI block.
    diag_badge = (
        '<div id="haDiagBadge" data-state="boot" role="button" tabindex="0" title="탭하면 상세 진단">'
        '<span id="haDiagLine">BUILD=M2.2 | S0 HTML | JS=PENDING | THREE=PENDING | GL=PENDING | RENDER=PENDING | MODE=PENDING</span>'
        '<span id="haDiagExtra" class="ha-diag-extra"></span></div>\n'
        '<div id="haDiagModal" hidden><div class="ha-diag-card"><h3>M2.2 진단 정보</h3>'
        '<pre id="haDiagText"></pre>'
        '<div class="ha-diag-hint">텍스트를 길게 눌러 복사할 수 있어요 · 복사 버튼은 지원되는 화면에서 동작해요</div>'
        '<div class="ha-diag-btns">'
        '<button id="haDiagCopy" type="button">복사</button>'
        '<button id="haDiagClose" type="button">닫기</button></div></div></div>\n'
    )
    src = must_replace(src, '<body>\n<div class="app">',
                       '<body>\n' + diag_badge + HA_BOOT_SCRIPT + '\n<div class="app">',
                       label='M2.2 diag badge + ha-boot')

    three_js = read(THREE_SRC)
    for bad in ('</script', '<script', '<!--'):
        if bad in three_js:
            raise SystemExit(f'[build] three.min.js contains {bad!r} — cannot inline safely')
    src = must_replace(src, '<script>\n(() => {',
                       '<script id="three-inline">\n' + three_js + '\n</script>\n'
                       + HA_BOOT_THREE_SCRIPT + '\n'
                       '<script>\n(() => {',
                       label='inline three script tag')

    # M2.2: static end-of-file sentinel (attribute, not a comment) to prove the whole page arrived.
    src = must_replace(src, '</body>\n</html>',
                       '<span id="haBuildEnd" data-build-end="M2.2" hidden></span>\n</body>\n</html>',
                       label='M2.2 end sentinel')
    # 4a. view3d branches inside resize/centerCamera/centerOnTile/screenToTile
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

    # 4b. zoom buttons
    src = must_replace(src,
        "  document.getElementById('zoomInBtn').addEventListener('click', () => { zoom = Math.min(1.8, zoom + 0.14); });\n"
        "  document.getElementById('zoomOutBtn').addEventListener('click', () => { zoom = Math.max(0.45, zoom - 0.14); });",
        "  document.getElementById('zoomInBtn').addEventListener('click', () => { if (view3d) view3d.zoomStep(0.8); else zoom = Math.min(1.8, zoom + 0.14); });\n"
        "  document.getElementById('zoomOutBtn').addEventListener('click', () => { if (view3d) view3d.zoomStep(1.25); else zoom = Math.max(0.45, zoom - 0.14); });",
        label='zoom buttons')

    # 4c. pointer listeners → dispatch to 3D view first (2D fallback stays intact)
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

    # 4d. inject audio + engine + ui extras right before the input section
    audio = read(PARTS / 'm2_3d_audio.js')
    engine = '\n'.join(read(PARTS / f) for f in [
        'm2_3d_config.js', 'm2_3d_core.js', 'm2_3d_items_a.js', 'm2_3d_items_b.js',
        'm2_3d_chars.js', 'm2_3d_view.js'])
    extra = read(PARTS / 'm2_ui_extra.js')
    marker = '  // ---------- 입력 ----------\n'
    if src.count(marker) != 1:
        raise SystemExit('[build] input marker count ' + str(src.count(marker)))
    src = src.replace(marker, audio + '\n' + engine + '\n' + extra + '\n' + marker)

    # 4e. rename 2D render and add dispatcher
    src = must_replace(src, '\n  function render() {\n    const w = viewport.clientWidth, h = viewport.clientHeight;\n    ctx.clearRect(0, 0, w, h);',
                       '\n  function render2D() {\n    const w = viewport.clientWidth, h = viewport.clientHeight;\n    ctx.clearRect(0, 0, w, h);',
                       label='rename render2D')
    src = must_replace(src,
        '  // ---------- 메인 루프 & 부트 ----------',
        '  function render(dt) {\n    if (view3d) { view3d.render(dt); }\n    else { render2D(); }\n  }\n\n  // ---------- 메인 루프 & 부트 ----------',
        label='render dispatcher')
    src = must_replace(src, '    render();\n    if (ts - hudAt > 250)', '    render(rawDt);\n    if (ts - hudAt > 250)', label='loop render(dt)')

    # 4f. boot: create 3D view if THREE + WebGL available (M2.1: hardened init + diag pill)
    src = must_replace(src,
        '  function bootUI() {\n    if (!loadState()) newGame();\n    resize();',
        '  function bootUI() {\n    if (!loadState()) newGame();\n'
        '    h3InitBoot();\n'
        '    resize();',
        label='bootUI view3d')

    # 4g. M2.1: a runtime render failure must never kill the loop silently — fall back to 2D + diag
    src = must_replace(src,
        '    render(rawDt);\n    if (ts - hudAt > 250)',
        '    try { render(rawDt); }\n'
        '    catch (err) {\n'
        '      if (view3d) {\n'
        '        H3_LAST_ERR = (err && err.message) ? err.message : String(err);\n'
        '        try { console.error(\'[HA3D] render failed → 2D fallback\', err); } catch (e2) {}\n'
        '        view3d = null; try { window.__HA_VIEW3D__ = null; } catch (e2) {}\n'
        '        h3Teardown3D(); h3ShowDiag(\'3D 오류: \' + H3_LAST_ERR + \' · 2D로 표시 중\');\n'
        '      } else { try { console.error(\'[HA2D] render failed\', err); } catch (e2) {} }\n'
        '    }\n'
        '    if (ts - hudAt > 250)',
        label='loop render try/catch')

    # 4h. M2.2 · alert chips get a jump target (tx/ty world-tile centre + ring radius) — Muse #298 item 3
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
    document.getElementById('alertStrip').innerHTML = alerts.slice(0, 4).map(function (a) {
      const jump = (a.tx !== null && a.tx !== undefined) ? ' data-ax="' + a.tx + '" data-ay="' + a.ty + '" data-ar="' + (a.r || 1) + '"' : '';
      return '<div class="alert-badge' + (a.warn ? ' warn' : '') + (jump ? ' jump' : '') + '"' + jump + '>' + esc(a.msg) + '</div>';
    }).join('');'''
    src = must_replace(src, old_alerts, new_alerts, label='M2.2 alert chips with jump targets')

    # 4i. M2.2 · runtime render failure also updates the diag record (MODE=2D, RENDER=ERR:…)
    src = must_replace(src,
        "        h3Teardown3D(); h3ShowDiag('3D 오류: ' + H3_LAST_ERR + ' · 2D로 표시 중');",
        "        try { h3DiagSet('render', 'ERR:' + H3_LAST_ERR); h3DiagSet('error', 'render: ' + H3_LAST_ERR); } catch (e3) {}\n"
        "        h3Teardown3D(); h3ShowDiag('3D 오류: ' + H3_LAST_ERR + ' · 2D로 표시 중');",
        label='M2.2 runtime render diag')

    OUT.write_text(src, encoding='utf-8')
    print('[build] wrote', OUT, len(src), 'bytes (three.min.js inlined:', len(three_js), 'bytes)')
    if THREE_DST.exists():
        print('[build] NOTE: legacy external bundle still present at', THREE_DST, '(delete it; no longer referenced)')


if __name__ == '__main__':
    main()
