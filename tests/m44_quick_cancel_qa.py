#!/usr/bin/env python3
"""M4.4 선택 즉시 삭제·취소 QA — 잘못 만든 가구·벽·문·구역을 탭해서 바로 취소/철거 (100% 환급 · 5초 되돌리기).

검증 항목 (WebGL 완전 차단 헤드리스 Chromium)
 A1  부팅 BUILD=M4.4 · 진단 모달 · __HA_M44__ API · 콘솔/페이지 오류 0
 A2  쉬운 모드에서 유료 대형화분 선택 → 기존 '업그레이드' 옆 '🗑️ 삭제 +180원' + 우상단 빨간 ✕ 표시 · 겹침 0 · 스크린샷
 A3  ✕ 1탭 삭제 → 즉시 제거·작업 제거·100% 환급(+180 == paidCost) · 토스트 '🗑️ 대형화분 삭제 · +180원 환급' + '↩ 되돌리기'(5초) → 되돌리기 복구(원상복구 오차 0)
 A4  액션 바 '🗑️ 삭제' 버튼으로도 삭제·되돌리기 · 5초 만료 후 되돌리기 버튼 사라짐 확인
 A5  스타터(무료) 대형화분 → '🗑️ 삭제'(+N원 없음) · 환급 0원 · 삭제/되돌리기 정상
 A6  시공 중(pending_build) 가구 → 선택·삭제 → 작업 취소 + 100% 환급 · 되돌리기 시 작업 queued 복구
 A7  벽·문·구역 탭 → '🗑️ 철거 +N원' / '↩ 취소' 액션 바 · 철거 100% 환급 · 되돌리기 · 구역 '↩ 취소' 동작
 A8  방금 놓은 벽(M4.3 드래그)·가구 → 토스트 '↩ 되돌리기' 1탭으로 방금 설치 취소(잔액 원복)
 A9  384×824 · 384×369 레이아웃 감사: 새 ✕ 버튼·삭제 버튼·되돌리기 토스트가 다음 목표 카드·업그레이드·우측 플로팅과 겹침/잘림/터치 미스 0
 A10 동명님 실제 저장값 42키 그대로 불러오기 — 키·바이트 보존 · 실제 대형화분 선택 → ✕·삭제(100% 환급) 표시
스크린샷: screenshots/m44_selected_cancel.png (실제 저장값 · 쉬운 모드 · 대형화분 선택 + 업그레이드 + 🗑️ 삭제 + ✕)
출력: data/m44_quick_cancel_report.json
"""
import os
import sys
import re
import json
import base64
import threading
import http.server
import socketserver
import functools
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
sys.path.append('/usr/local/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
PROJ = Path('/workspace/hotel-architect-project')
SHOTS = str(PROJ / 'screenshots')
DATA = str(PROJ / 'data')
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def jsclick(pg, sel):
    pg.evaluate("(s) => { const e = document.querySelector(s); if (e) e.click(); }", sel)


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def _close_intro_modal(pg):
    if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
        if pg.evaluate("() => !!document.getElementById('m40OffLater')"):
            jsclick(pg, '#m40OffLater')
        else:
            jsclick(pg, '#modalClose')
        pg.wait_for_timeout(200)


def enter_play(pg):
    if pg.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen()"):
        jsclick(pg, '#m34StartBtn')
        pg.wait_for_timeout(500)
    _close_intro_modal(pg)


def fit(pg, tx, ty, tp=44):
    pg.evaluate(
        "([tx,ty,tp]) => { const v = window.__HA_VIEW3D__; if (!v) return; v.setCam({ ppuT: tp, snap: true }); v.centerOnTile(tx, ty); }",
        [tx, ty, tp])
    pg.wait_for_timeout(420)


def rect_of(pg, sel):
    return pg.evaluate(
        "(s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect();"
        " if (r.width < 1 || r.height < 1) return null; return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height }; }", sel)


def inter_area(a, b):
    if not a or not b:
        return 0.0
    w = min(a['x1'], b['x1']) - max(a['x0'], b['x0'])
    h = min(a['y1'], b['y1']) - max(a['y0'], b['y0'])
    return (w * h) if (w > 0.5 and h > 0.5) else 0.0


RESET_GOSHI = """(opt) => {
  opt = opt || {};
  __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = opt.cash || 3000;
  G.goals.completed = opt.goals || 0; G.m38ui = { previewed: true };
  __HA.refreshZones(); __HA_M41__.bootSnapshot(); __HA_M41__.resetToast();
  window.__HA_M40__.setEasy(opt.easy !== false);
  if (opt.easy === false) { const b = document.querySelector('.mode-btn[data-mode="build"]'); if (b) b.click(); }
  try { __HA_M44__.sync(); } catch (e) {}
  return { cash: G.cash, easy: window.__HA_M40__.isEasy(), stage: __HA.cityStage() };
}"""

RESET_EMPTY = """(opt) => {
  opt = opt || {};
  __HA.newEmptyGame(); const G = __HA.G; G.tutDone = true; G.cash = opt.cash || 5000;
  G.goals.completed = opt.goals || 3; G.m38ui = { previewed: true };
  __HA.refreshZones(); __HA_M41__.bootSnapshot(); __HA_M41__.resetToast();
  window.__HA_M40__.setEasy(opt.easy === true);
  if (opt.easy !== true) { const b = document.querySelector('.mode-btn[data-mode="build"]'); if (b) b.click(); }
  try { const p = document.querySelector('#toolStrip .tool-card[data-tool="pan"]'); if (p) p.click(); } catch (e) {}
  try { __HA_M44__.sync(); } catch (e) {}
  return { cash: G.cash, tool: window.__HA_M34__.getTool() };
}"""


def tap_inst(pg, uid, tries=4):
    """실제 탭으로 가구 선택 (실루엣 겹침을 피해 여러 높이 지점 시도)."""
    pg.evaluate("""(uid) => { const v = __HA_VIEW3D__; const it = __HA.instByUid(uid); if (!it || !v) return;
        v.setCam({ ppuT: 46, snap: true }); v.centerOnTile(it.x + 0.5, it.y + 0.5); }""", uid)
    pg.wait_for_timeout(420)
    for h in (0.3, 0.55, 0.85, 0.12, 0.7):
        xy = pg.evaluate("""([uid,h]) => { const vp=document.getElementById('viewport').getBoundingClientRect(); const v=__HA_VIEW3D__; const it=__HA.instByUid(uid); if(!it) return null;
            const p = v.project(it.x + 0.5, h, it.y + 0.5); return [vp.left + p.x, vp.top + p.y]; }""", [uid, h])
        if not xy:
            continue
        pg.mouse.click(xy[0], xy[1])
        pg.wait_for_timeout(320)
        if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg, '#modalClose')
            pg.wait_for_timeout(150)
        sel = pg.evaluate("() => __HA_M44__.sel()")
        if sel and sel.get('kind') == 'inst' and sel.get('id') == uid:
            return True
    return False


def calm(pg):
    pg.evaluate("() => { try { __HA.G.guests.length = 0; __HA.G.spawnT = 99999; } catch (e) {} }")
    pg.wait_for_timeout(80)


def close_inspect(pg):
    pg.evaluate("() => { const c = document.getElementById('inspectClose'); if (c) c.click(); __HA_M44__.sync(); }")
    pg.wait_for_timeout(260)


def click_rect_center(pg, r):
    if 'x1' in r:
        pg.mouse.click((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    else:
        pg.mouse.click(r['x0'] + r['w'] / 2, r['y0'] + r['h'] / 2)


AUDIT_JS = r"""
(meta) => {
  const vw = window.innerWidth, vh = window.innerHeight;
  const issues = [];
  const add = (type, d) => issues.push(Object.assign({ type: type }, d));
  const nn = (v) => Math.round(v * 10) / 10;
  function isVis(el) {
    if (!el || el.nodeType !== 1) return false;
    if (el.hidden) return false;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return false;
    if (parseFloat(cs.opacity || '1') < 0.05) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0.5 && r.height > 0.5;
  }
  function rectOf(el) { const b = el.getBoundingClientRect(); return { x0: nn(b.left), y0: nn(b.top), x1: nn(b.right), y1: nn(b.bottom), w: nn(b.width), h: nn(b.height) }; }
  function nm(el) {
    if (!el) return 'null';
    let s = el.tagName.toLowerCase(); if (el.id) s += '#' + el.id;
    if (el.classList && el.classList.length) for (let i = 0; i < el.classList.length && i < 3; i++) s += '.' + el.classList[i];
    let t = ''; try { t = Array.from((el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim()).slice(0, 24).join(''); } catch (e) {}
    return t ? (s + ' "' + t + '"') : s;
  }
  function interArea(a, b) {
    const w = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0);
    const h = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
    return (w > 0.5 && h > 0.5) ? nn(w * h) : 0;
  }
  const vpEl = document.getElementById('viewport');
  const vpR = vpEl ? rectOf(vpEl) : { x0: 0, y0: 0, x1: vw, y1: vh, w: vw, h: vh };
  const layers = [];
  function addLayer(name, el, opt) {
    if (!isVis(el)) return null;
    const o = Object.assign({ name: name, el: el, r: rectOf(el), bounds: null }, opt || {});
    layers.push(o); return o;
  }
  Array.from(document.querySelectorAll('.side-tools .icon-btn')).filter(isVis).forEach(function (b) {
    addLayer('side:' + (b.id || '?'), b, { bounds: vpR, side: true });
  });
  addLayer('guidePill', document.getElementById('guidePill'), { bounds: vpR });
  const toastEl = document.getElementById('toast');
  if (toastEl && toastEl.classList && toastEl.classList.contains('show')) addLayer('toast', toastEl, { bounds: vpR });
  addLayer('ctxBar', document.getElementById('m34CtxBar'), { bounds: vpR });
  addLayer('hireHint', document.getElementById('hireHint'), { bounds: vpR });
  addLayer('m43Cancel', document.getElementById('m43Cancel'), { bounds: vpR });
  addLayer('m44SelX', document.getElementById('m44SelX'), { bounds: vpR });
  const alertEl = document.getElementById('alertStrip');
  if (alertEl && alertEl.children && alertEl.children.length) addLayer('alertStrip', alertEl, { bounds: vpR });
  addLayer('inspectPanel', document.getElementById('inspectPanel'), {});
  for (const L of layers) {
    if (!L.bounds) continue;
    const b = L.bounds, r = L.r;
    const out = { l: nn(Math.max(0, b.x0 - r.x0)), t: nn(Math.max(0, b.y0 - r.y0)), r: nn(Math.max(0, r.x1 - b.x1)), b: nn(Math.max(0, r.y1 - b.y1)) };
    if (out.l > 0.5 || out.t > 0.5 || out.r > 0.5 || out.b > 0.5) add('outside_viewport', { el: L.name, rect: r, cut: out });
  }
  for (let i = 0; i < layers.length; i++) for (let j = i + 1; j < layers.length; j++) {
    const a = layers[i], c = layers[j];
    if (a.el.contains(c.el) || c.el.contains(a.el)) continue;
    if (a.side && c.side) continue;
    const area = interArea(a.r, c.r);
    if (area > 0.5) add('overlap', { a: a.name, b: c.name, area: area, ra: a.r, rb: c.r });
  }
  const scanRoots = ['.topbar', '.dock', '#guidePill', '#m34CtxBar', '#hireHint', '#toast', '#alertStrip', '.inspect-panel', '#m44SelX'];
  const skipTags = { SCRIPT: 1, STYLE: 1, CANVAS: 1, SVG: 1, PATH: 1, INPUT: 1, TEXTAREA: 1, OPTION: 1, BR: 1, IMG: 1, HR: 1 };
  const seenEl = new Set();
  for (const sel of scanRoots) {
    for (const root of document.querySelectorAll(sel)) {
      if (!isVis(root)) continue;
      const all = [root].concat(Array.from(root.querySelectorAll('*')));
      for (const el of all) {
        if (seenEl.has(el)) continue; seenEl.add(el);
        if (skipTags[el.tagName]) continue;
        if (!isVis(el)) continue;
        let text = ''; try { text = (el.textContent || '').replace(/\s+/g, ' ').trim(); } catch (e) { continue; }
        if (!text) continue;
        const cs = getComputedStyle(el);
        const sw = el.scrollWidth, cw = el.clientWidth, sh = el.scrollHeight, ch = el.clientHeight;
        if (cw > 0 && sw > cw + 1 && ['hidden', 'clip', 'auto', 'scroll'].indexOf(cs.overflowX) >= 0) add('text_cut_x', { el: nm(el), sw: sw, cw: cw, text: text.slice(0, 40) });
        if (ch > 0 && sh > ch + 1 && (cs.overflowY === 'hidden' || cs.overflowY === 'clip')) add('text_cut_y', { el: nm(el), sh: sh, ch: ch, text: text.slice(0, 40) });
      }
    }
  }
  const de = document.documentElement;
  if (de.scrollWidth > vw + 1) add('overflow_x', { el: 'documentElement', sw: de.scrollWidth, cw: vw });
  if (document.body && document.body.scrollWidth > vw + 1) add('overflow_x', { el: 'body', sw: document.body.scrollWidth, cw: vw });
  for (const sel of ['.topbar', '.dock', '.mode-tabs', '.tool-strip', '.m43-bar']) {
    for (const el of document.querySelectorAll(sel)) {
      if (!isVis(el)) continue;
      if (el.scrollWidth > el.clientWidth + 1) add('overflow_x', { el: nm(el), sw: el.scrollWidth, cw: el.clientWidth, over: el.scrollWidth - el.clientWidth });
    }
  }
  const ctrlSel = 'button, .tool-card, .mode-btn, .chip, .m43-pcard';
  const ctrls = Array.from(document.querySelectorAll(ctrlSel)).filter(isVis);
  for (const el of ctrls) {
    const r = rectOf(el);
    if (r.w < 2 || r.h < 2) continue;
    let clipped = false, anc = el.parentElement;
    while (anc && anc !== document.body && anc !== document.getElementById('viewport')) {
      const acs = getComputedStyle(anc);
      if (acs.overflowX !== 'visible' || acs.overflowY !== 'visible') {
        const ar = anc.getBoundingClientRect();
        if (r.x0 < ar.left - 0.5 || r.y0 < ar.top - 0.5 || r.x1 > ar.right + 0.5 || r.y1 > ar.bottom + 0.5) {
          const canScroll = (acs.overflowY === 'auto' || acs.overflowY === 'scroll' || acs.overflowX === 'auto' || acs.overflowX === 'scroll');
          if (!canScroll) add('hit_clipped', { el: nm(el), by: nm(anc) });
          clipped = true; break;
        }
      }
      anc = anc.parentElement;
    }
    if (clipped) continue;
    if (r.x0 < -0.5 || r.y0 < -0.5 || r.x1 > vw + 0.5 || r.y1 > vh + 0.5) { add('hit_offscreen', { el: nm(el), rect: r }); continue; }
    const pts = [[r.x0 + r.w / 2, r.y0 + r.h / 2], [r.x0 + Math.min(6, r.w * 0.2), r.y0 + r.h / 2], [r.x1 - Math.min(6, r.w * 0.2), r.y0 + r.h / 2]];
    for (const p of pts) {
      const px = Math.max(0, Math.min(vw - 1, p[0])), py = Math.max(0, Math.min(vh - 1, p[1]));
      const hit = document.elementFromPoint(px, py);
      if (!hit) { add('hit_blocked', { el: nm(el), by: '(none)' }); break; }
      if (hit === el || el.contains(hit)) continue;
      add('hit_blocked', { el: nm(el), by: nm(hit), pt: [nn(px), nn(py)] });
      break;
    }
  }
  return { issues: issues, meta: { state: meta.state, vw: vw, vh: vh, ctrlCount: ctrls.length, layers: layers.map(function (l) { return l.name; }) } };
}
"""


def run_audit(pg, state, bucket):
    res = pg.evaluate(AUDIT_JS, {'state': state})
    for it in res['issues']:
        it['state'] = state
        bucket.append(it)
    return res['meta']


def place_paid_plant(pg, x=6, y=12, wait_ready=True):
    """고시원 로비에 유료 대형화분(LOB06, 180원) 배치 → ready 대기."""
    r = pg.evaluate("""([x,y]) => { const G = __HA.G; const c0 = G.cash;
        const inst = __HA.tryPlaceItem('LOB06', x, y, 0);
        return inst ? { uid: inst.uid, paidCost: inst.paidCost, state: inst.state, cash: G.cash, cashDelta: G.cash - c0 } : null; }""", [x, y])
    assert_true(r is not None and r['cashDelta'] == -180, ('place LOB06', r))
    uid = r['uid']
    if wait_ready:
        for _ in range(32):
            st = pg.evaluate("(u) => { const i = __HA.instByUid(u); return i ? i.state : null; }", uid)
            if st == 'ready':
                break
            pg.wait_for_timeout(260)
    return uid


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    all_errors = []

    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # =====================================================================
        # A. 384×824 — 기능 검증
        # =====================================================================
        ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)
        enter_play(pg)

        # ---------- A1 부팅 · API ----------
        a1 = pg.evaluate("""() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__;
          return { mode: d.mode, build: d.build, diagBuild: g.build, diagErrors: (g.errors || []).length, api: !!window.__HA_M44__,
                   apiKeys: window.__HA_M44__ ? Object.keys(window.__HA_M44__) : [], end: (document.getElementById('haBuildEnd') || {}).dataset || null,
                   selXEl: !!document.getElementById('m44SelX') }; }""")
        print('[A1 boot]', json.dumps(a1, ensure_ascii=False)[:400])
        # M4.5: 버전 단언 유연화 (M4.4 이상)
        _bv = lambda x: tuple(int(n) for n in re.search(r'M(\d+)\.(\d+)', x or 'M0.0').groups())
        assert_true(a1['mode'] == '3d-iso' and _bv(a1['build']) >= (4, 4) and a1['diagBuild'] == a1['build'] and a1['diagErrors'] == 0, a1)
        assert_true(a1['api'] and 'deleteInst' in a1['apiKeys'] and 'undo' in a1['apiKeys'] and a1['end'] and _bv(a1['end'].get('buildEnd')) >= (4, 4) and a1['selXEl'], a1)
        diag = pg.evaluate("() => { window.__HA_DIAG_OPEN__(); const t = document.getElementById('haDiagText').textContent; const h = document.querySelector('#haDiagModal h3').textContent; document.getElementById('haDiagClose').click(); return { h: h, hasBuild: /BUILD=M\\d+\\.\\d+/.test(t) }; }")
        assert_true(diag['hasBuild'] and re.search(r'M\d+\.\d+', diag['h']) is not None, diag)
        report['A1_boot'] = a1

        # ---------- A2 쉬운 모드 · 유료 대형화분 선택 → 업그레이드 + 🗑️ 삭제 +180원 + ✕ ----------
        pg.evaluate(RESET_GOSHI, {'cash': 3000, 'easy': True})
        pg.wait_for_timeout(350)
        uid = place_paid_plant(pg, 6, 12, wait_ready=True)
        base = pg.evaluate("""(u) => { const G = __HA.G; const it = __HA.instByUid(u);
          return { uid: u, state: it ? it.state : null, cash: G.cash, capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, n: G.instances.length, easy: window.__HA_M40__.isEasy(), tool: window.__HA_M34__.getTool() }; }""", uid)
        print('[A2 base]', json.dumps(base, ensure_ascii=False))
        assert_true(base['easy'] is True and base['tool'] == 'pan' and base['state'] == 'ready', base)
        calm(pg)
        ok_tap = tap_inst(pg, uid)
        assert_true(ok_tap, 'A2: 대형화분 탭 선택 실패')
        close_inspect(pg)
        a2 = pg.evaluate("""(u) => ({ sel: __HA_M44__.sel(), ctx: __HA_M44__.ctx(), selX: __HA_M44__.selX(),
            upgradeTxt: (function () { const b = document.querySelector('#m34CtxBar [data-act="upgrade"]'); return b ? b.textContent.replace(/\\s+/g, ' ').trim() : ''; })(),
            delTxt: (function () { const b = document.querySelector('#m34CtxBar [data-m44del]'); return b ? b.textContent.replace(/\\s+/g, ' ').trim() : ''; })(),
            refund: (function () { const it = __HA.instByUid(u); return it ? __HA_M44__.refundOf(it) : -1; })(),
            vp: (function () { const r = document.getElementById('viewport').getBoundingClientRect(); return { w: r.width, h: r.height }; })() })""", uid)
        print('[A2 select]', json.dumps(a2, ensure_ascii=False))
        assert_true(a2['sel'] and a2['sel']['kind'] == 'inst' and a2['sel']['id'] == uid, a2['sel'])
        assert_true('업그레이드' in a2['upgradeTxt'] and '차액' in a2['upgradeTxt'], a2['upgradeTxt'])
        assert_true(a2['delTxt'] == '🗑️ 삭제 +180원', a2['delTxt'])
        assert_true(a2['refund'] == 180, a2['refund'])
        sx = a2['selX']
        assert_true(sx and sx['hidden'] is False and sx['w'] >= 26 and sx['h'] >= 26, sx)
        assert_true(sx['x0'] >= -0.5 and sx['y0'] >= -0.5 and sx['x1'] <= a2['vp']['w'] + 0.5 and sx['y1'] <= a2['vp']['h'] + 0.5, sx)
        # ✕ 가 가구 바운딩 박스 우상단 근처인지 (투영 박스 최우상단과 거리)
        near = pg.evaluate("""(u) => { const v = __HA_VIEW3D__, it = __HA.instByUid(u); if (!v || !it) return null;
            const im = (window.__HA_M44__ && null) || {}; const hh = Math.max(0.45, Math.min(1.7, 0.6 + 0.16));
            let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
            for (let k = 0; k < 8; k++) { const p = v.project((k & 1) ? it.x + 1 : it.x, (k & 2) ? hh : 0, (k & 4) ? it.y + 1 : it.y);
              if (p.x < minX) minX = p.x; if (p.x > maxX) maxX = p.x; if (p.y < minY) minY = p.y; if (p.y > maxY) maxY = p.y; }
            const b = document.getElementById('m44SelX').getBoundingClientRect(); const vp = document.getElementById('viewport').getBoundingClientRect();
            const cx = b.left + b.width / 2 - vp.left, cy = b.top + b.height / 2 - vp.top;
            return { cx: Math.round(cx), cy: Math.round(cy), maxX: Math.round(maxX), minY: Math.round(minY), dx: Math.round(Math.abs(cx - maxX)), dy: Math.round(Math.abs(cy - minY)) }; }""", uid)
        print('[A2 near]', near)
        assert_true(near and near['dx'] <= 34 and near['dy'] <= 34, near)
        # 겹침 0: ✕ · ctxBar · 업그레이드/삭제 버튼 · 다음 목표 카드 · 우측 플로팅
        rects = {
            'selX': rect_of(pg, '#m44SelX'),
            'ctxBar': rect_of(pg, '#m34CtxBar'),
            'upgradeBtn': rect_of(pg, '#m34CtxBar [data-act="upgrade"]'),
            'delBtn': rect_of(pg, '#m34CtxBar [data-m44del]'),
            'guidePill': rect_of(pg, '#guidePill'),
            'inspectPanel': rect_of(pg, '#inspectPanel'),
            'sideZoomIn': rect_of(pg, '#zoomInBtn'),
            'sideInspect': rect_of(pg, '#inspectToggle'),
        }
        overlaps = []
        keys = list(rects.keys())
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                a_, b_ = keys[i], keys[j]
                if a_ == 'ctxBar' and b_ in ('upgradeBtn', 'delBtn'):
                    continue
                if b_ == 'ctxBar' and a_ in ('upgradeBtn', 'delBtn'):
                    continue
                ar = inter_area(rects[a_], rects[b_])
                if ar > 0.5:
                    overlaps.append({'a': a_, 'b': b_, 'area': round(ar, 1)})
        print('[A2 overlaps]', overlaps)
        assert_true(len(overlaps) == 0, overlaps)
        report['A2_select'] = {'ctx': a2['ctx'], 'selX': sx, 'near': near, 'overlaps': overlaps}
        pg.screenshot(path=f'{SHOTS}/m44_fresh_selected.png')

        # ---------- A3 ✕ 1탭 삭제 → 즉시 제거 + 100% 환급 + 되돌리기 복구 ----------
        pg.mouse.click((sx['x0'] + sx['x1']) / 2, (sx['y0'] + sx['y1']) / 2)
        pg.wait_for_timeout(160)
        a3 = pg.evaluate("""(u) => { const G = __HA.G; const it = __HA.instByUid(u);
          const jobs = G.jobs.filter(j => j.targetUid === u).length;
          return { instGone: !it, n: G.instances.length, jobs: jobs, cash: G.cash, capex: G.daily.capex || 0, refunds: G.daily.refunds || 0,
            toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(),
            undoBtn: __HA_M44__.undoBtn(), undoState: __HA_M44__.undoState(), selX: __HA_M44__.selX(), sel: __HA_M44__.sel(), last: __HA_M44__.last().del }; }""", uid)
        print('[A3 after delete]', json.dumps(a3, ensure_ascii=False))
        assert_true(a3['instGone'] is True and a3['jobs'] == 0 and a3['n'] == base['n'] - 1, a3)
        assert_true(a3['cash'] == base['cash'] + 180 and (a3['refunds'] - base['refunds']) == 180, (a3, base))
        assert_true(a3['capex'] == base['capex'], (a3, base))
        assert_true('🗑️ 대형화분 삭제' in a3['toast'] and '+180원 환급' in a3['toast'] and '되돌리기' in a3['toast'], a3['toast'])
        assert_true(a3['undoBtn'] and '되돌리기' in a3['undoBtn']['text'] and a3['undoBtn']['w'] > 30 and a3['undoBtn']['h'] >= 22, a3['undoBtn'])
        assert_true(a3['undoState'] and a3['undoState']['kind'] == 'delInst' and a3['undoState']['dRefunds'] == 180, a3['undoState'])
        assert_true(a3['selX']['hidden'] is True and a3['sel'] is None, a3)
        # 되돌리기 클릭
        pg.mouse.click(a3['undoBtn']['x0'] + a3['undoBtn']['w'] / 2, a3['undoBtn']['y0'] + a3['undoBtn']['h'] / 2)
        pg.wait_for_timeout(220)
        a3u = pg.evaluate("""(u) => { const G = __HA.G; const it = __HA.instByUid(u);
          return { inst: it ? { uid: it.uid, itemId: it.itemId, x: it.x, y: it.y, paidCost: it.paidCost, state: it.state } : null,
            n: G.instances.length, cash: G.cash, capex: G.daily.capex || 0, refunds: G.daily.refunds || 0,
            toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(), last: __HA_M44__.last().undo, undoState: __HA_M44__.undoState() }; }""", uid)
        print('[A3 after undo]', json.dumps(a3u, ensure_ascii=False))
        assert_true(a3u['inst'] and a3u['inst']['itemId'] == 'LOB06' and a3u['inst']['x'] == 6 and a3u['inst']['y'] == 12 and a3u['inst']['paidCost'] == 180, a3u['inst'])
        assert_true(a3u['n'] == base['n'] and a3u['cash'] == base['cash'] and a3u['capex'] == base['capex'] and a3u['refunds'] == base['refunds'], (a3u, base))
        assert_true('되돌렸어요' in a3u['toast'] and a3u['undoState'] is None, a3u['toast'])
        assert_true(a3u['last'] and a3u['last']['ok'] is True, a3u['last'])
        report['A3_delete_undo'] = {'deleted': a3, 'undone': a3u}

        # ---------- A4 액션 바 🗑️ 삭제 버튼 + 5초 만료 ----------
        # 되돌리기로 복구되며 선택도 복구됨 → 패널이 열렸으면 닫고 바 버튼 클릭
        close_inspect(pg)
        pg.evaluate("() => __HA_M44__.sync()")
        pg.wait_for_timeout(200)
        dbtn = rect_of(pg, '#m34CtxBar [data-m44del]')
        assert_true(dbtn is not None, 'A4: ctx 삭제 버튼 없음')
        click_rect_center(pg, dbtn)
        pg.wait_for_timeout(180)
        a4 = pg.evaluate("""(u) => { const G = __HA.G; return { instGone: !__HA.instByUid(u), cash: G.cash, refunds: G.daily.refunds || 0,
            toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(), undoBtn: __HA_M44__.undoBtn(), undoState: __HA_M44__.undoState() }; }""", uid)
        print('[A4 ctx delete]', json.dumps(a4, ensure_ascii=False))
        assert_true(a4['instGone'] is True and a4['cash'] == base['cash'] + 180 and a4['refunds'] == base['refunds'] + 180, a4)
        assert_true('+180원 환급' in a4['toast'] and a4['undoBtn'] is not None, a4)
        # 만료: 5초 뒤 되돌리기 버튼/토스트 사라짐
        # M4.7 — 고정 5.3초 대기가 부하 시 타이트해 간헐 flake → 상태 기반 대기(최대 9초, 100ms 폴링)
        _exp_t0 = pg.evaluate("() => performance.now()")
        a4e = None
        for _poll in range(90):
            pg.wait_for_timeout(100)
            a4e = pg.evaluate("""() => ({ undoBtn: __HA_M44__.undoBtn(), undoState: __HA_M44__.undoState(), show: document.getElementById('toast').classList.contains('show'),
                toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(),
                waited: Math.round(performance.now() - %d) })""" % _exp_t0)
            if a4e['undoBtn'] is None and a4e['undoState'] is None and a4e['show'] is False:
                break
        a4e['waited'] = round(pg.evaluate("() => performance.now()") - _exp_t0)
        assert_true(a4e['waited'] >= 4950, ('A4: 5초 만료 전에 사라짐', a4e))
        print('[A4 expire]', json.dumps(a4e, ensure_ascii=False))
        assert_true(a4e['undoBtn'] is None and a4e['undoState'] is None and a4e['show'] is False, a4e)
        report['A4_ctx_btn_expire'] = {'deleted': a4, 'expired': a4e}

        # ---------- A5 스타터(무료) 대형화분 → '🗑️ 삭제' · 환급 0원 ----------
        pg.evaluate(RESET_GOSHI, {'cash': 3000, 'easy': True})
        pg.wait_for_timeout(320)
        st_uid = pg.evaluate("() => { const it = __HA.G.instances.find(i => i.itemId === 'LOB06'); return it ? it.uid : null; }")
        assert_true(st_uid is not None, 'A5: 스타터 대형화분 없음')
        calm(pg)
        ok5 = tap_inst(pg, st_uid)
        assert_true(ok5, 'A5: 스타터 대형화분 탭 실패')
        close_inspect(pg)
        a5s = pg.evaluate("""(u) => { const G = __HA.G; const it = __HA.instByUid(u); const c0 = G.cash;
            return { delTxt: (function () { const b = document.querySelector('#m34CtxBar [data-m44del]'); return b ? b.textContent.replace(/\\s+/g, ' ').trim() : ''; })(),
              refund: __HA_M44__.refundOf(it), paidCost: it.paidCost, paidTxId: it.paidTxId, cash: c0, selX: __HA_M44__.selX(), ctx: __HA_M44__.ctx() }; }""", st_uid)
        print('[A5 starter select]', json.dumps(a5s, ensure_ascii=False))
        assert_true(a5s['delTxt'] == '🗑️ 삭제', a5s['delTxt'])
        assert_true(a5s['refund'] == 0 and a5s['paidCost'] == 0 and str(a5s['paidTxId']).startswith('tx_starter_'), a5s)
        assert_true(a5s['selX']['hidden'] is False, a5s['selX'])
        click_rect_center(pg, a5s['selX'])
        pg.wait_for_timeout(180)
        a5d = pg.evaluate("""(u) => { const G = __HA.G; return { gone: !__HA.instByUid(u), cash: G.cash, refunds: G.daily.refunds || 0,
            toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(), undoState: __HA_M44__.undoState() }; }""", st_uid)
        print('[A5 starter delete]', json.dumps(a5d, ensure_ascii=False))
        assert_true(a5d['gone'] is True and a5d['cash'] == a5s['cash'] and a5d['refunds'] == 0, (a5d, a5s))
        assert_true('🗑️ 대형화분 삭제 · 환급 0원' in a5d['toast'], a5d['toast'])
        assert_true(pg.evaluate("() => __HA_M44__.undo()") is True, 'A5 undo API 실패')
        pg.wait_for_timeout(150)
        a5u = pg.evaluate("(u) => { const G = __HA.G; return { back: !!__HA.instByUid(u), cash: G.cash }; }", st_uid)
        assert_true(a5u['back'] is True and a5u['cash'] == a5s['cash'], a5u)
        report['A5_starter_free'] = {'select': a5s, 'deleted': a5d, 'undone': a5u}

        # ---------- A6 시공 중(pending_build) 가구 → 삭제 = 작업 취소 + 100% 환급 · 되돌리기 ----------
        pg.evaluate("""() => { __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 3000; G.goals.completed = 0; G.m38ui = { previewed: true };
          __HA.refreshZones(); __HA_M41__.bootSnapshot(); __HA_M41__.resetToast();
          for (const s of G.staff.slice()) { __HA.fireStaff(s.id); }
          G.guests.length = 0; G.spawnT = 99999;
          window.__HA_M40__.setEasy(true); __HA_M44__.sync(); }""")
        pg.wait_for_timeout(300)
        p6 = pg.evaluate("""() => { const G = __HA.G; const c0 = G.cash, cap0 = G.daily.capex || 0;
          const inst = __HA.tryPlaceItem('LOB06', 6, 12, 0);
          return inst ? { uid: inst.uid, state: inst.state, jobs: G.jobs.filter(j => j.targetUid === inst.uid).length, cashDelta: G.cash - c0, capexDelta: (G.daily.capex || 0) - cap0 } : null; }""")
        print('[A6 place pending]', json.dumps(p6, ensure_ascii=False))
        assert_true(p6 and p6['state'] == 'pending_build' and p6['jobs'] == 1 and p6['cashDelta'] == -180 and p6['capexDelta'] == 180, p6)
        uid6 = p6['uid']
        # 시공 중 가구는 타일 탭으로 선택됨(itemAt)
        pg.evaluate("() => { const v = __HA_VIEW3D__; v.setCam({ ppuT: 46, snap: true }); v.centerOnTile(6.5, 12.5); }")
        pg.wait_for_timeout(420)
        xy6 = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const v = __HA_VIEW3D__; const p = v.project(6.5, 0.0, 12.5); return [vp.left + p.x, vp.top + p.y]; }""")
        pg.mouse.click(xy6[0], xy6[1]); pg.wait_for_timeout(320)
        if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg, '#modalClose'); pg.wait_for_timeout(120)
        a6s = pg.evaluate("""() => ({ sel: __HA_M44__.sel(), ctx: __HA_M44__.ctx(), selX: __HA_M44__.selX() })""")
        print('[A6 select pending]', json.dumps(a6s, ensure_ascii=False))
        if not (a6s['sel'] and a6s['sel'].get('kind') == 'inst' and a6s['sel'].get('id') == uid6):
            # 근처 다른 지점 재시도
            xy6 = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const v = __HA_VIEW3D__; const p = v.project(6.5, 0.45, 12.5); return [vp.left + p.x, vp.top + p.y]; }""")
            pg.mouse.click(xy6[0], xy6[1]); pg.wait_for_timeout(320)
            a6s = pg.evaluate("""() => ({ sel: __HA_M44__.sel(), ctx: __HA_M44__.ctx(), selX: __HA_M44__.selX() })""")
            print('[A6 select pending retry]', json.dumps(a6s, ensure_ascii=False))
        assert_true(a6s['sel'] and a6s['sel'].get('kind') == 'inst' and a6s['sel'].get('id') == uid6, a6s['sel'])
        assert_true('🗑️ 삭제 +180원' in a6s['ctx']['text'], a6s['ctx'])
        close_inspect(pg)
        click_rect_center(pg, rect_of(pg, '#m44SelX'))
        pg.wait_for_timeout(180)
        a6d = pg.evaluate("""(u) => { const G = __HA.G; return { gone: !__HA.instByUid(u), jobs: G.jobs.filter(j => j.targetUid === u).length, cash: G.cash,
            refunds: G.daily.refunds || 0, toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(), undoState: __HA_M44__.undoState() }; }""", uid6)
        print('[A6 deleted]', json.dumps(a6d, ensure_ascii=False))
        assert_true(a6d['gone'] is True and a6d['jobs'] == 0 and a6d['cash'] == 3000 and a6d['refunds'] == 180, a6d)
        assert_true('+180원 환급' in a6d['toast'], a6d['toast'])
        assert_true(pg.evaluate("() => __HA_M44__.undo()") is True, 'A6 undo 실패')
        pg.wait_for_timeout(180)
        a6u = pg.evaluate("""(u) => { const G = __HA.G; const it = __HA.instByUid(u);
            return { back: !!it, state: it ? it.state : null, jobs: G.jobs.filter(j => j.targetUid === u).map(j => j.state), cash: G.cash, refunds: G.daily.refunds || 0 }; }""", uid6)
        print('[A6 undone]', json.dumps(a6u, ensure_ascii=False))
        assert_true(a6u['back'] is True and a6u['jobs'] == ['queued'] and a6u['cash'] == 3000 - 180 and a6u['refunds'] == 0, a6u)
        report['A6_building_cancel'] = {'place': p6, 'select': a6s, 'deleted': a6d, 'undone': a6u}

        # ---------- A7 벽·문·구역 탭 → 철거 / 취소 (빈 부지 · 직접 꾸미기) ----------
        pg.evaluate(RESET_EMPTY, {'cash': 5000, 'easy': False})
        pg.wait_for_timeout(300)
        a7p = pg.evaluate("""() => { const G = __HA.G; const c0 = G.cash;
            const w = __HA.paintTile(5, 5, 'wall'); const d = __HA.paintTile(6, 5, 'door'); const z = __HA.paintZone('room', 10, 3, 12, 5);
            return { w: w, d: d, zid: z ? z.id : null, cash: G.cash, cashDelta: G.cash - c0, tool: __HA_M34__.getTool() }; }""")
        print('[A7 setup]', json.dumps(a7p, ensure_ascii=False))
        assert_true(a7p['w'] is True and a7p['d'] is True and a7p['zid'] and a7p['tool'] == 'pan' and a7p['cashDelta'] == -(20 + 35), a7p)
        pg.wait_for_timeout(150)
        # A7a 벽 탭
        fit(pg, 5.5, 5.5, 46)
        xy = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const v = __HA_VIEW3D__; const p = v.project(5.5, 0.0, 5.5); return [vp.left + p.x, vp.top + p.y]; }""")
        pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(320)
        a7a = pg.evaluate("""() => ({ sel: __HA_M44__.sel(), ctx: __HA_M44__.ctx(), selX: __HA_M44__.selX(), cash: __HA.G.cash })""")
        print('[A7 wall select]', json.dumps(a7a, ensure_ascii=False))
        assert_true(a7a['sel'] and a7a['sel']['kind'] == 'tile' and a7a['sel']['x'] == 5 and a7a['sel']['y'] == 5, a7a['sel'])
        assert_true('🗑️ 철거 +20원' in a7a['ctx']['text'] and '↩ 취소' in a7a['ctx']['text'], a7a['ctx'])
        assert_true(a7a['selX']['hidden'] is True, a7a['selX'])
        # '↩ 취소' → 선택 해제
        cbtn = rect_of(pg, '#m34CtxBar [data-m44cancel]')
        click_rect_center(pg, cbtn); pg.wait_for_timeout(200)
        a7c = pg.evaluate("() => ({ sel: __HA_M44__.sel(), ctx: __HA_M44__.ctx() })")
        print('[A7 cancel]', json.dumps(a7c, ensure_ascii=False))
        assert_true(a7c['sel'] is None and (a7c['ctx'] is None or a7c['ctx']['hidden'] is True), a7c)
        # 다시 벽 탭 → 철거 → 환급 + 되돌리기
        pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(320)
        c7a = pg.evaluate("() => ({ sel: __HA_M44__.sel(), ctx: __HA_M44__.ctx(), cash: __HA.G.cash, refunds: __HA.G.daily.refunds || 0 })")
        assert_true(c7a['sel'] and c7a['sel']['kind'] == 'tile' and c7a['sel']['x'] == 5, c7a)
        click_rect_center(pg, rect_of(pg, '#m34CtxBar [data-m44del]')); pg.wait_for_timeout(180)
        d7a = pg.evaluate("""() => { const G = __HA.G; return { wall: !!G.tiles[5][5].wall, cash: G.cash, refunds: G.daily.refunds || 0,
            toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(), undoState: __HA_M44__.undoState(), sel: __HA_M44__.sel() }; }""")
        print('[A7 wall delete]', json.dumps(d7a, ensure_ascii=False))
        assert_true(d7a['wall'] is False and d7a['cash'] == c7a['cash'] + 20 and d7a['refunds'] == c7a['refunds'] + 20, (d7a, c7a))
        assert_true('🗑️ 벽 철거 · +20원 환급' in d7a['toast'] and d7a['undoState'] and d7a['undoState']['kind'] == 'delTile', d7a)
        assert_true(pg.evaluate("() => __HA_M44__.undo()") is True, 'A7 wall undo 실패')
        pg.wait_for_timeout(150)
        u7a = pg.evaluate("() => { const G = __HA.G; return { wall: !!G.tiles[5][5].wall, pw: !!G.tiles[5][5].pw, cash: G.cash, refunds: G.daily.refunds || 0 }; }")
        print('[A7 wall undo]', json.dumps(u7a, ensure_ascii=False))
        assert_true(u7a['wall'] is True and u7a['pw'] is True and u7a['cash'] == c7a['cash'] and u7a['refunds'] == c7a['refunds'], u7a)
        # A7b 문 탭 → 철거 +35원
        fit(pg, 6.5, 5.5, 46)
        xy = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const v = __HA_VIEW3D__; const p = v.project(6.5, 0.0, 5.5); return [vp.left + p.x, vp.top + p.y]; }""")
        pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(320)
        a7b = pg.evaluate("() => ({ sel: __HA_M44__.sel(), ctx: __HA_M44__.ctx() })")
        print('[A7 door select]', json.dumps(a7b, ensure_ascii=False))
        assert_true(a7b['sel'] and a7b['sel']['kind'] == 'tile' and a7b['sel']['x'] == 6 and a7b['sel']['y'] == 5, a7b['sel'])
        assert_true('🗑️ 철거 +35원' in a7b['ctx']['text'], a7b['ctx'])
        c0 = pg.evaluate("() => __HA.G.cash")
        click_rect_center(pg, rect_of(pg, '#m34CtxBar [data-m44del]')); pg.wait_for_timeout(180)
        d7b = pg.evaluate("() => { const G = __HA.G; return { door: !!G.tiles[5][6].door, cash: G.cash, toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim() }; }")
        print('[A7 door delete]', json.dumps(d7b, ensure_ascii=False))
        assert_true(d7b['door'] is False and d7b['cash'] == c0 + 35, (d7b, c0))
        assert_true('🗑️ 문 철거 · +35원 환급' in d7b['toast'], d7b['toast'])
        assert_true(pg.evaluate("() => __HA_M44__.undo()") is True, 'A7 door undo 실패')
        pg.wait_for_timeout(150)
        u7b = pg.evaluate("() => { const G = __HA.G; return { door: !!G.tiles[5][6].door, pd: !!G.tiles[5][6].pd, cash: G.cash }; }")
        assert_true(u7b['door'] is True and u7b['cash'] == c0, u7b)
        # A7c 구역 탭 → '🗑️ 철거' / '↩ 취소' → 철거 → 되돌리기
        fit(pg, 11, 4, 44)
        xy = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const v = __HA_VIEW3D__; const p = v.project(11.0, 0.0, 4.0); return [vp.left + p.x, vp.top + p.y]; }""")
        pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(320)
        a7z = pg.evaluate("() => ({ sel: __HA_M44__.sel(), ctx: __HA_M44__.ctx(), zones: __HA.G.zones.length, zid: __HA.G.zones[0] ? __HA.G.zones[0].id : null })")
        print('[A7 zone select]', json.dumps(a7z, ensure_ascii=False))
        assert_true(a7z['sel'] and a7z['sel']['kind'] == 'zone', a7z['sel'])
        assert_true('🗑️ 철거' in a7z['ctx']['text'] and '↩ 취소' in a7z['ctx']['text'], a7z['ctx'])
        zid = a7z['sel']['id']
        zrect = pg.evaluate("(z) => { const zz = __HA.zoneById(z); return zz ? [zz.x1, zz.y1, zz.x2, zz.y2] : null; }", zid)
        close_inspect(pg)
        click_rect_center(pg, rect_of(pg, '#m34CtxBar [data-m44del]')); pg.wait_for_timeout(180)
        d7z = pg.evaluate("""(z) => ({ gone: !__HA.zoneById(z), zones: __HA.G.zones.length,
            toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(), undoState: __HA_M44__.undoState(), sel: __HA_M44__.sel() })""", zid)
        print('[A7 zone delete]', json.dumps(d7z, ensure_ascii=False))
        assert_true(d7z['gone'] is True and d7z['zones'] == a7z['zones'] - 1 and d7z['sel'] is None, d7z)
        assert_true('구역 삭제' in d7z['toast'] and d7z['undoState'] and d7z['undoState']['kind'] == 'delZone', d7z)
        assert_true(pg.evaluate("() => __HA_M44__.undo()") is True, 'A7 zone undo 실패')
        pg.wait_for_timeout(150)
        u7z = pg.evaluate("""(z) => { const zz = __HA.zoneById(z); return { back: !!zz, rect: zz ? [zz.x1, zz.y1, zz.x2, zz.y2] : null, zones: __HA.G.zones.length }; }""", zid)
        print('[A7 zone undo]', json.dumps(u7z, ensure_ascii=False))
        assert_true(u7z['back'] is True and u7z['rect'] == zrect and u7z['zones'] == a7z['zones'], (u7z, zrect))
        report['A7_tile_zone'] = {'wall_select': a7a, 'cancel': a7c, 'wall_delete': d7a, 'wall_undo': u7a,
                                  'door_select': a7b, 'door_delete': d7b, 'door_undo': u7b,
                                  'zone_select': a7z, 'zone_delete': d7z, 'zone_undo': u7z}

        # ---------- A8 방금 놓은 벽(M4.3 드래그)·가구 → '↩ 되돌리기' 1탭 취소 ----------
        pg.evaluate(RESET_EMPTY, {'cash': 5000, 'easy': False})
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const b = document.querySelector('#toolStrip .tool-card[data-tool=\"wall\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(250)
        fit(pg, 15, 8, 40)
        pre8 = pg.evaluate("""() => ({ cash: __HA.G.cash, walls: (function () { let n = 0; for (let y = 0; y < __HA.G.rows; y++) for (let x = 0; x < __HA.G.cols; x++) if (__HA.G.tiles[y][x].wall) n++; return n; })(), cam: __HA_VIEW3D__.camState(), pc: __HA_VIEW3D__.project(15.5, 0, 8.5) })""")
        x0, y0 = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const p = __HA_VIEW3D__.project(14.5, 0, 8.5); return [vp.left + p.x, vp.top + p.y]; }""")
        x1, y1 = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const p = __HA_VIEW3D__.project(16.5, 0, 8.5); return [vp.left + p.x, vp.top + p.y]; }""")
        pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x1, y1, steps=5); pg.wait_for_timeout(130); pg.mouse.up()
        pg.wait_for_timeout(330)
        a8 = pg.evaluate("""() => ({ cash: __HA.G.cash, walls: (function () { let n = 0; for (let y = 0; y < __HA.G.rows; y++) for (let x = 0; x < __HA.G.cols; x++) if (__HA.G.tiles[y][x].wall) n++; return n; })(),
            toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(), undoBtn: __HA_M44__.undoBtn(), undoState: __HA_M44__.undoState(), last: window.__HA_M43__.last().stroke })""")
        print('[A8 wall drag]', json.dumps(a8, ensure_ascii=False))
        assert_true(a8['walls'] == pre8['walls'] + 3 and a8['cash'] == pre8['cash'] - 60, (a8, pre8))
        assert_true(a8['undoState'] and a8['undoState']['kind'] == 'paint' and a8['undoState']['tiles'] == 3, a8['undoState'])
        assert_true(a8['undoBtn'] is not None and '되돌리기' in a8['undoBtn']['text'], a8)
        click_rect_center(pg, a8['undoBtn']); pg.wait_for_timeout(220)
        a8u = pg.evaluate("""() => ({ cash: __HA.G.cash, walls: (function () { let n = 0; for (let y = 0; y < __HA.G.rows; y++) for (let x = 0; x < __HA.G.cols; x++) if (__HA.G.tiles[y][x].wall) n++; return n; })(), toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim() })""")
        print('[A8 wall undo]', json.dumps(a8u, ensure_ascii=False))
        assert_true(a8u['walls'] == pre8['walls'] and a8u['cash'] == pre8['cash'] and '되돌렸어요' in a8u['toast'], a8u)
        # 가구 배치 → 토스트 되돌리기
        pg.evaluate(RESET_GOSHI, {'cash': 3000, 'easy': False})
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const p = document.querySelector('#toolStrip .tool-card[data-tool=\"pan\"]'); if (p) p.click(); }")
        pg.wait_for_timeout(200)
        c8 = pg.evaluate("() => __HA.G.cash")
        placed8 = pg.evaluate("() => { const r = window.__HA_M43__.placeItemAt('LOB06', 6, 12); return r ? { uid: r.uid, x: r.x, y: r.y } : null; }")
        pg.wait_for_timeout(120)
        a8i = pg.evaluate("""() => ({ cash: __HA.G.cash, n: __HA.G.instances.length, toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(),
            undoBtn: __HA_M44__.undoBtn(), undoState: __HA_M44__.undoState() })""")
        print('[A8 item place]', json.dumps({'placed': placed8, **a8i}, ensure_ascii=False))
        assert_true(placed8 is not None and a8i['cash'] == c8 - 180, (placed8, a8i, c8))
        assert_true(a8i['undoState'] and a8i['undoState']['kind'] == 'place' and a8i['undoBtn'] is not None, a8i)
        click_rect_center(pg, a8i['undoBtn']); pg.wait_for_timeout(220)
        a8iu = pg.evaluate("""() => ({ cash: __HA.G.cash, n: __HA.G.instances.length, toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim() })""")
        print('[A8 item undo]', json.dumps(a8iu, ensure_ascii=False))
        assert_true(a8iu['cash'] == c8 and a8iu['n'] == 6 and '되돌렸어요' in a8iu['toast'], a8iu)
        report['A8_undo_toast'] = {'wall_drag': a8, 'wall_undo': a8u, 'item_place': a8i, 'item_undo': a8iu}

        report['errorsA'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()

        # =====================================================================
        # B. 레이아웃 감사 — 384×824 · 384×369
        # =====================================================================
        audit_issues = []
        audit_meta = []
        for vpname, VW, VH in [('full', 384, 824), ('mini', 384, 369)]:
            ctxb = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=2, locale="ko-KR")
            pgb = ctxb.new_page()
            errsb = []
            pgb.on('console', lambda m: errsb.append('console:' + m.text[:300]) if m.type == 'error' else None)
            pgb.on('pageerror', lambda e: errsb.append('pageerror:' + str(e)[:500]))
            pgb.goto(URL, wait_until='load'); pgb.wait_for_timeout(1500)
            enter_play(pgb)
            # B1 쉬운 모드 · 유료 대형화분 선택 (패널 닫힘)
            pgb.evaluate(RESET_GOSHI, {'cash': 3000, 'easy': True}); pgb.wait_for_timeout(350)
            uidb = place_paid_plant(pgb, 6, 12, wait_ready=True)
            okb = tap_inst(pgb, uidb)
            assert_true(okb, 'B: 대형화분 탭 실패 ' + vpname)
            close_inspect(pgb)
            meta = run_audit(pgb, vpname + ':m44_easy_inst_selected', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            # B2 패널 열림 상태
            pgb.evaluate("() => { document.getElementById('inspectToggle').click(); __HA_M44__.sync(); }")
            pgb.wait_for_timeout(280)
            meta = run_audit(pgb, vpname + ':m44_easy_inst_panel_open', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            close_inspect(pgb)
            # B3 ✕ 삭제 직후 (되돌리기 토스트 + 선택 해제)
            click_rect_center(pgb, rect_of(pgb, '#m44SelX')); pgb.wait_for_timeout(200)
            meta = run_audit(pgb, vpname + ':m44_undo_toast', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            # B4 벽 선택 바 (빈 부지 무료 아님: paid wall)
            pgb.evaluate(RESET_EMPTY, {'cash': 5000, 'easy': False}); pgb.wait_for_timeout(300)
            pgb.evaluate("() => { __HA.paintTile(5, 5, 'wall'); __HA.M44 && 0; }")
            pgb.wait_for_timeout(120)
            fit(pgb, 5.5, 5.5, 46)
            xyb = pgb.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const v = __HA_VIEW3D__; const p = v.project(5.5, 0.0, 5.5); return [vp.left + p.x, vp.top + p.y]; }""")
            pgb.mouse.click(xyb[0], xyb[1]); pgb.wait_for_timeout(320)
            meta = run_audit(pgb, vpname + ':m44_tile_selected', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            # B5 구역 선택 바 (방 4버튼)
            pgb.evaluate("""() => { __HA.paintZone('room', 10, 3, 12, 5); const z = __HA.G.zones[__HA.G.zones.length - 1]; __HA_M44__.sync(); }""")
            pgb.wait_for_timeout(120)
            fit(pgb, 11, 4, 44)
            xyb = pgb.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const v = __HA_VIEW3D__; const p = v.project(11.0, 0.0, 4.0); return [vp.left + p.x, vp.top + p.y]; }""")
            pgb.mouse.click(xyb[0], xyb[1]); pgb.wait_for_timeout(320)
            close_inspect(pgb)
            meta = run_audit(pgb, vpname + ':m44_zone_selected', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            # B6 직접 꾸미기 가구 선택
            pgb.evaluate(RESET_GOSHI, {'cash': 3000, 'easy': False}); pgb.wait_for_timeout(350)
            calm(pgb)
            uidb2 = pgb.evaluate("() => { const inst = __HA.tryPlaceItem('LOB06', 6, 12, 0); return inst ? inst.uid : null; }")
            for _ in range(32):
                if pgb.evaluate("(u) => { const i = __HA.instByUid(u); return i ? i.state : null; }", uidb2) == 'ready':
                    break
                pgb.wait_for_timeout(260)
            okb2 = tap_inst(pgb, uidb2)
            assert_true(okb2, 'B: free-mode 대형화분 탭 실패 ' + vpname)
            close_inspect(pgb)
            meta = run_audit(pgb, vpname + ':m44_free_inst_selected', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            audit_meta.append({'viewport': vpname, 'errors': len(errsb)})
            report.setdefault('errorsB', []).extend(errsb)
            ctxb.close()
        report['B_layout_meta'] = audit_meta
        report['B_issues'] = audit_issues
        print('[B audit] states:', len([m for m in audit_meta if 'state' in m]), 'issues:', len(audit_issues))
        assert_true(len(audit_issues) == 0, 'M4.4 레이아웃 문제 %d건: %s' % (len(audit_issues), json.dumps(audit_issues[:6], ensure_ascii=False)))
        assert_true(len(report.get('errorsB', [])) == 0, report.get('errorsB'))

        # =====================================================================
        # C. 동명님 실제 저장값 42키 보존 + 실제 화면에서 대형화분 선택 → 스크린샷
        # =====================================================================
        snap_path = PROJ / 'data' / 'm44_user_saved_values.json'
        snapdoc = json.loads(snap_path.read_text(encoding='utf-8'))
        uvals = snapdoc['values']; umeta = snapdoc['meta']
        ctx2 = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        ctx2.add_init_script("(() => { const V = " + json.dumps(uvals, ensure_ascii=False) + "; try { for (const k in V) localStorage.setItem(k, V[k]); } catch (e) {} })();")
        pg2 = ctx2.new_page()
        errs2 = []
        pg2.on('console', lambda m: errs2.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: errs2.append('pageerror:' + str(e)[:600]))
        pg2.goto(URL, wait_until='load'); pg2.wait_for_timeout(1800)
        intro = pg2.evaluate("""() => ({ intro: window.__HA_M34__.isIntroOpen(), activeSlot: (window.__HA_M34__.activeSlot() || {}).id || null,
            slots: window.__HA_M34__.slots().length, easy: window.__HA_M40__.isEasy() })""")
        print('[C intro]', json.dumps(intro, ensure_ascii=False))
        assert_true(intro['intro'] is True and intro['activeSlot'] == '31981d0f-3733-113a' and intro['slots'] >= 1 and intro['easy'] is True, intro)
        saved_state = json.loads(json.loads(uvals['ha_v4_slot_31981d0f-3733-113a_A'])['state'])
        c12 = pg2.evaluate("""() => { const G = __HA.G; const snap = __HA.snapshot();
          const ls = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); ls[k] = localStorage.getItem(k); }
          return { cash: Math.round(G.cash), day: G.day, zones: G.zones.map(z => ({ t: z.type, r: [z.x1, z.y1, z.x2, z.y2], st: z.status })),
            instances: G.instances.length, staff: G.staff.length, goals: G.goals.completed, tiles: snap.tiles, lsKeys: Object.keys(ls), ls: ls,
            capex: G.daily.capex || 0, refunds: G.daily.refunds || 0 }; }""")
        print('[C at intro]', json.dumps({k: c12[k] for k in ('cash', 'day', 'zones', 'instances', 'staff', 'goals', 'capex', 'refunds')}, ensure_ascii=False))
        assert_true(c12['cash'] == saved_state['cash'] and c12['day'] == saved_state['day'] and c12['instances'] == len(saved_state['instances']) == 10 and c12['staff'] == 3, c12['cash'])
        assert_true(len(c12['zones']) == len(saved_state['zones']) == 5 and [z['t'] for z in c12['zones']] == [z['type'] for z in saved_state['zones']], c12['zones'])
        assert_true(c12['tiles'] == saved_state['tiles'], '타일 인코딩이 저장값과 달라짐')
        assert_true(c12['capex'] == saved_state['daily'].get('capex', 0) and c12['refunds'] == saved_state['daily'].get('refunds', 0), c12)
        kept = 0; app_saved = []; changed = []
        for k, v in uvals.items():
            if c12['ls'].get(k) == v:
                kept += 1
            elif k == 'ha_v4_index' or k.startswith('ha_v4_slot_') or k.startswith('ha_m40_off_') or k == 'ha3d_lastSaved' or k == 'ht_lastSaved':
                app_saved.append(k)
            else:
                changed.append(k)
        print('[C saved values]', kept, '/', len(uvals), 'appSaved:', app_saved, 'changed:', changed, 'lsKeys:', len(c12['lsKeys']))
        assert_true(len(changed) == 0 and kept + len(app_saved) == len(uvals) and len(c12['lsKeys']) == len(uvals), f'저장값 변경/유실: {changed}')
        # 게임 진입 → 쉬운 모드 → 유료 대형화분(i_41/i_46) 탭 선택
        jsclick(pg2, '#m34StartBtn'); pg2.wait_for_timeout(900)
        _close_intro_modal(pg2)
        pg2.wait_for_timeout(300)
        after_enter = pg2.evaluate("""() => { const G = __HA.G; return { zones: G.zones.length, instances: G.instances.length, staff: G.staff.length,
            easy: window.__HA_M40__.isEasy(), tool: window.__HA_M34__.getTool() }; }""")
        print('[C after enter]', json.dumps(after_enter, ensure_ascii=False))
        assert_true(after_enter['easy'] is True and after_enter['tool'] == 'pan' and after_enter['zones'] == 5 and after_enter['instances'] == 10 and after_enter['staff'] == 3, after_enter)
        target = pg2.evaluate("() => { const G = __HA.G; const arr = G.instances.filter(i => i.itemId === 'LOB06' && (i.paidCost || 0) > 0); return arr.map(i => i.uid); }")
        print('[C paid plants]', target)
        assert_true(len(target) >= 1, 'C: 유료 대형화분 없음')
        picked = None
        for u in target:
            if tap_inst(pg2, u):
                picked = u
                break
        assert_true(picked is not None, 'C: 실제 화면에서 유료 대형화분 선택 실패')
        close_inspect(pg2)
        c3 = pg2.evaluate("""(u) => { const it = __HA.instByUid(u); return { sel: __HA_M44__.sel(), ctx: __HA_M44__.ctx(),
            delTxt: (function () { const b = document.querySelector('#m34CtxBar [data-m44del]'); return b ? b.textContent.replace(/\\s+/g, ' ').trim() : ''; })(),
            upgradeTxt: (function () { const b = document.querySelector('#m34CtxBar [data-act="upgrade"]'); return b ? b.textContent.replace(/\\s+/g, ' ').trim() : ''; })(),
            refund: it ? __HA_M44__.refundOf(it) : 0, selX: __HA_M44__.selX(),
            guideShown: document.getElementById('guidePill').classList.contains('show') }; }""", picked)
        print('[C select]', json.dumps(c3, ensure_ascii=False))
        assert_true(c3['sel'] and c3['sel']['kind'] == 'inst' and c3['sel']['id'] == picked, c3['sel'])
        assert_true('업그레이드' in c3['upgradeTxt'], c3['upgradeTxt'])
        assert_true(c3['delTxt'] == '🗑️ 삭제 +180원' and c3['refund'] == 180, c3)
        assert_true(c3['selX']['hidden'] is False, c3['selX'])
        # 겹침 0 (실제 저장값 화면)
        o2 = []
        rr = {'selX': rect_of(pg2, '#m44SelX'), 'ctxBar': rect_of(pg2, '#m34CtxBar'), 'guidePill': rect_of(pg2, '#guidePill'),
              'inspectPanel': rect_of(pg2, '#inspectPanel'), 'sideZoomIn': rect_of(pg2, '#zoomInBtn'), 'sideHome': rect_of(pg2, '#m34HomeBtn')}
        k2 = list(rr.keys())
        for i in range(len(k2)):
            for j in range(i + 1, len(k2)):
                ar = inter_area(rr[k2[i]], rr[k2[j]])
                if ar > 0.5:
                    o2.append({'a': k2[i], 'b': k2[j], 'area': round(ar, 1)})
        print('[C overlaps]', o2)
        assert_true(len(o2) == 0, o2)
        pg2.wait_for_timeout(350)
        pg2.screenshot(path=f'{SHOTS}/m44_selected_cancel.png')
        report['C_saved_real'] = {'keys': len(uvals), 'kept': kept, 'appSaved': app_saved, 'changed': changed, 'total_chars': umeta.get('total_chars'),
                                  'pickedInst': picked, 'select': c3, 'overlaps': o2, 'afterEnter': after_enter}
        report['errorsC'] = list(errs2)
        assert_true(len(errs2) == 0, errs2)
        ctx2.close()
        b.close()

    report['ok'] = True
    all_errors = report.get('errorsA', []) + report.get('errorsB', []) + report.get('errorsC', [])
    report['all_errors'] = all_errors
    (PROJ / 'data' / 'm44_quick_cancel_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M4.4 QUICK CANCEL QA — report:', str(PROJ / 'data' / 'm44_quick_cancel_report.json'))


if __name__ == '__main__':
    main()
