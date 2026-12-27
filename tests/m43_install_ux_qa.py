#!/usr/bin/env python3
"""M4.3 설치 UX 전면 개편 QA — ① 벽·구역 드래그 ↔ 지도 이동 분리 · ② 가구 1탭 자동 회전·스냅·연속 배치 · ③ 원샷 시설 프리셋.

검증 항목 (WebGL 완전 차단 헤드리스 Chromium)
 A1  부팅 BUILD=M4.3 · 진단 모달 · __HA_M43__ API · 콘솔/페이지 오류 0
 A2  ① 벽 1손가락 드래그: 실시간 고스트(칸 수·비용) · 카메라 이동 0px · 정확히 5칸 벽 설치 · 상단 1줄 힌트 칩
 A3  ① 구역 1손가락 드래그: 고스트(5×3·15칸) · 카메라 0px · 정확한 사각형 구역 생성
 A4  ① 2손가락 핀치·드래그: 도구 활성 상태에서도 확대·축소·이동 (벽 설치 0 · 잔액 0)
 A5  ① 안전 취소: 화면 밖으로 빼기 / ↩ 취소 버튼 → 설치 0칸
 A6  ② 가구 1탭 자동 회전(북·남·동·서 벽 등 붙이기) + 1~2칸 스냅(점유 칸·벽 너머 탭) + 연속 배치 2개 이상 + ↻ 회전 · ✓ 완료
 A7  ③ 구역 탭 ⚡ 원샷 시설 카드(툴카드 11개 유지) → 프리셋 11종 목록 → 객실 1★ 자동 추천 → 1탭 '여기에 짓기' → valid · M4.1 자동 문 · 예상가 == 실제 차감
 A8  ③ 다른 빈 칸 탭 → 미리보기 이동 · 레스토랑 1탭 valid (table+cook) · ✕ 취소
 A9  ③ 원샷 프리셋 11종 전부: 자동 추천 → 1탭 → valid · 견적 == 실제 차감(0원 오차)
 A10 ③ 전체 철거 100% 환급 불변식: 원샷 시설(기존 벽 재사용) · 새 벽 건설 모두 잔액 오차 0원 (capex == refunds)
 A11 384×369(미니): 새 UI 상태 전부 겹침·잘림·터치 미스 0 (힌트 칩 / 원샷 카드·목록 / 프리셋 바 / 가구 바 / 드래그 중 취소 버튼)
 A12 동명님 실제 저장값 39키 그대로 불러오기 — 키·바이트 보존 · 자동 문 0 · 0원
 A13 콘솔/페이지 오류 0 (전 구간)
스크린샷: screenshots/m43_drag_ghost.png · screenshots/m43_oneshot_preset.png
출력: data/m43_install_ux_report.json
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


def enter_play(pg):
    if pg.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen()"):
        jsclick(pg, '#m34StartBtn')
        pg.wait_for_timeout(450)
    if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
        jsclick(pg, '#modalClose')
        pg.wait_for_timeout(150)


def tile_xy(pg, tx, ty):
    return pg.evaluate(
        "([tx,ty]) => { const vp=document.getElementById('viewport').getBoundingClientRect();"
        " const p=window.__HA_VIEW3D__.project(tx+0.5, 0, ty+0.5); return [vp.left+p.x, vp.top+p.y]; }",
        [tx, ty])


def wait_aligned(pg, tx, ty, tries=16):
    for _ in range(tries):
        ok = pg.evaluate(
            "([tx,ty]) => { const v=window.__HA_VIEW3D__; const p=v.project(tx+0.5,0,ty+0.5); const b=v.screenToTile(p.x,p.y);"
            " return !!(b && b.x===tx && b.y===ty); }", [tx, ty])
        if ok:
            return True
        pg.wait_for_timeout(120)
    return False


def click_tile(pg, tx, ty, wait=300):
    if not wait_aligned(pg, tx, ty):
        raise AssertionError('타일 정렬 실패: %d,%d' % (tx, ty))
    x, y = tile_xy(pg, tx, ty)
    pg.mouse.click(x, y)
    pg.wait_for_timeout(wait)


def fit(pg, tx, ty, tp=34):
    pg.evaluate(
        "([tx,ty,tp]) => { const v=window.__HA_VIEW3D__; if (!v) return; v.centerOnTile(tx,ty);"
        " if (v.setCam) v.setCam({ ppuT: tp, snap: true }); }", [tx, ty, tp])
    pg.wait_for_timeout(420)


RESET_EMPTY = """(cash) => {
  __HA.newEmptyGame(); const G = __HA.G; G.tutDone = true; G.cash = cash || 5000; G.m38ui = { previewed: true };
  try { window.__HA_M40__.setEasy(false); } catch (e) {}
  const b = document.querySelector('.mode-btn[data-mode="build"]'); if (b) b.click();
  return { cash: G.cash };
}"""

RESET_GOSHI = """(opt) => {
  opt = opt || {};
  __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = opt.cash || 3000;
  G.goals.completed = opt.goals || 0; G.m38ui = { previewed: true };
  __HA.refreshZones(); __HA_M41__.bootSnapshot(); __HA_M41__.resetToast();
  try { window.__HA_M40__.setEasy(false); } catch (e) {}
  const b = document.querySelector('.mode-btn[data-mode="zone"]'); if (b) b.click();
  return { cash: G.cash, stage: __HA.cityStage() };
}"""

BUILD_ROOM_AREA = """() => {
  const G = __HA.G; G.cash = 5000; G.goals.completed = 4; G.tutDone = true;
  for (let y = 3; y <= 8; y++) for (let x = 3; x <= 12; x++) __HA.paintTile(x, y, 'floor:wood');
  for (let x = 2; x <= 13; x++) { __HA.paintTile(x, 2, 'wall'); __HA.paintTile(x, 9, 'wall'); }
  for (let y = 3; y <= 8; y++) { __HA.paintTile(2, y, 'wall'); __HA.paintTile(13, y, 'wall'); }
  __HA.paintZone('room', 3, 3, 12, 8);
  try { window.__HA_M40__.setEasy(false); } catch (e) {}
  const b = document.querySelector('.mode-btn[data-mode="item"]'); if (b) b.click();
  return { cash: G.cash };
}"""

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
  /* 1) 플로팅 레이어 (M4.2 감사와 같은 목록 + M4.3 취소 버튼) */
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
  /* 2) 텍스트 잘림 · 가로 넘침 */
  const scanRoots = ['.topbar', '.dock', '#guidePill', '#m34CtxBar', '#hireHint', '#toast', '#alertStrip', '.inspect-panel', '#m43Bar'];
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
        if (cw > 0 && sw > cw + 1 && ['hidden', 'clip', 'auto', 'scroll'].indexOf(cs.overflowX) >= 0) {
          add('text_cut_x', { el: nm(el), sw: sw, cw: cw, over: sw - cw, text: text.slice(0, 40) });
        }
        if (ch > 0 && sh > ch + 1 && (cs.overflowY === 'hidden' || cs.overflowY === 'clip')) {
          add('text_cut_y', { el: nm(el), sh: sh, ch: ch, over: sh - ch, text: text.slice(0, 40) });
        }
      }
    }
  }
  const de = document.documentElement;
  if (de.scrollWidth > vw + 1) add('overflow_x', { el: 'documentElement', sw: de.scrollWidth, cw: vw });
  if (document.body && document.body.scrollWidth > vw + 1) add('overflow_x', { el: 'body', sw: document.body.scrollWidth, cw: vw });
  for (const sel of ['.topbar', '.dock', '.mode-tabs', '.tool-strip', '.m39-quick', '.m43-bar']) {
    for (const el of document.querySelectorAll(sel)) {
      if (!isVis(el)) continue;
      if (el.scrollWidth > el.clientWidth + 1) add('overflow_x', { el: nm(el), sw: el.scrollWidth, cw: el.clientWidth, over: el.scrollWidth - el.clientWidth });
    }
  }
  /* 3) 터치 미스 (가려짐 / 화면 밖) */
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
  return { issues: issues, meta: { state: meta.state, vw: vw, vh: vh, ctrlCount: ctrls.length } };
}
"""


def run_audit(pg, state, bucket):
    res = pg.evaluate(AUDIT_JS, {'state': state})
    for it in res['issues']:
        it['state'] = state
        bucket.append(it)
    return res['meta']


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
          return { mode: d.mode, build: d.build, diagBuild: g.build, diagErrors: (g.errors || []).length, api: !!window.__HA_M43__,
                   apiKeys: window.__HA_M43__ ? Object.keys(window.__HA_M43__) : [], end: (document.getElementById('haBuildEnd') || {}).dataset || null }; }""")
        print('[A1 boot]', json.dumps(a1, ensure_ascii=False)[:400])
        # M4.4: 버전 단언 유연화 (M4.3 이상)
        _bv = lambda x: tuple(int(n) for n in re.search(r'M(\d+)\.(\d+)', x or 'M0.0').groups())
        assert_true(a1['mode'] == '3d-iso' and _bv(a1['build']) >= (4, 3) and a1['diagBuild'] == a1['build'] and a1['diagErrors'] == 0, a1)
        assert_true(a1['api'] and 'startPreset' in a1['apiKeys'] and 'itemPlan' in a1['apiKeys'] and a1['end'] and _bv(a1['end'].get('buildEnd')) >= (4, 3), a1)
        diag = pg.evaluate("() => { window.__HA_DIAG_OPEN__(); const t = document.getElementById('haDiagText').textContent; const h = document.querySelector('#haDiagModal h3').textContent; document.getElementById('haDiagClose').click(); return { h: h, hasBuild: /BUILD=M\\d+\\.\\d+/.test(t) }; }")
        assert_true(diag['hasBuild'] and re.search(r'M\d+\.\d+', diag['h']) is not None, diag)
        report['A1_boot'] = a1

        # ---------- A2 ① 벽 1손가락 드래그: 고스트 · 카메라 0px · 5칸 ----------
        pg.evaluate(RESET_EMPTY, 5000)
        pg.wait_for_timeout(250)
        jsclick(pg, '#toolStrip .tool-card[data-tool="wall"]')
        pg.wait_for_timeout(250)
        fit(pg, 8, 8, 40)
        a2pre = pg.evaluate("""() => ({ cam: __HA_VIEW3D__.camState(), p: __HA_VIEW3D__.project(8.5, 0, 8.5), cash: __HA.G.cash,
          hint: window.__HA_M43__.hint(), hintChip: (document.querySelector('#alertStrip .m43-hint-chip') || {}).textContent || '' })""")
        assert_true(a2pre['hint'] == '✏️ 그리기 중 · 두 손가락으로 이동' and a2pre['hintChip'] == a2pre['hint'], a2pre)
        x0, y0 = tile_xy(pg, 4, 8)
        xm, ym = tile_xy(pg, 6, 8)
        x1, y1 = tile_xy(pg, 8, 8)
        pg.mouse.move(x0, y0); pg.mouse.down()
        pg.mouse.move(xm, ym, steps=4); pg.wait_for_timeout(140)
        gmid = pg.evaluate("() => ({ ghost: window.__HA_M43__.ghost(), wallsMid: (function () { let n = 0; for (let y = 0; y < __HA.G.rows; y++) for (let x = 0; x < __HA.G.cols; x++) if (__HA.G.tiles[y][x].wall) n++; return n; })(), cancelShown: !document.getElementById('m43Cancel').hidden })")
        pg.mouse.move(x1, y1, steps=4); pg.wait_for_timeout(140)
        gmid2 = pg.evaluate("() => window.__HA_M43__.ghost()")
        # 드래그 고스트 스크린샷 (손가락 떼기 전 캡처)
        cdp = ctx.new_cdp_session(pg)
        shot = cdp.send('Page.captureScreenshot', {'format': 'png'})
        Path(f'{SHOTS}/m43_drag_ghost.png').write_bytes(base64.b64decode(shot['data']))
        cdp.detach()
        pg.mouse.up(); pg.wait_for_timeout(350)
        a2 = pg.evaluate("""() => ({ cam: __HA_VIEW3D__.camState(), p: __HA_VIEW3D__.project(8.5, 0, 8.5), cash: __HA.G.cash,
          row: (function () { const o = []; for (let x = 4; x <= 8; x++) o.push(__HA.G.tiles[8][x].wall); return o; })(),
          walls: (function () { let n = 0; for (let y = 0; y < __HA.G.rows; y++) for (let x = 0; x < __HA.G.cols; x++) if (__HA.G.tiles[y][x].wall) n++; return n; })(),
          toast: document.getElementById('toast').textContent, last: window.__HA_M43__.last().stroke,
          cancelHidden: document.getElementById('m43Cancel').hidden, ghost: window.__HA_M43__.ghost() })""")
        print('[A2 wall drag]', json.dumps(a2, ensure_ascii=False))
        print('[A2 ghost mid]', json.dumps(gmid, ensure_ascii=False), json.dumps(gmid2, ensure_ascii=False))
        assert_true(gmid['ghost'] and gmid['ghost']['show'] and gmid['ghost']['ok'] and gmid['ghost']['kind'] == 'wall' and len(gmid['ghost']['cells']) == 3 and '3칸' in gmid['ghost']['label'] and '60원' in gmid['ghost']['label'], gmid)
        assert_true(gmid['wallsMid'] == 0 and gmid['cancelShown'] is True, gmid)   # 손가락 떼기 전에는 설치 0 (고스트만)
        assert_true(gmid2['show'] and len(gmid2['cells']) == 5 and '5칸' in gmid2['label'] and '100원' in gmid2['label'], gmid2)
        dx = abs(a2['p']['x'] - a2pre['p']['x']); dy = abs(a2['p']['y'] - a2pre['p']['y'])
        print('[A2 cam 0px check]', dx, dy, a2['cam'], a2pre['cam'])
        assert_true(dx < 0.01 and dy < 0.01, (dx, dy))                                           # 카메라 이동 0px
        assert_true(a2['cam']['ppuT'] == a2pre['cam']['ppuT'] and a2['cam']['gx'] == a2pre['cam']['gx'] and a2['cam']['gz'] == a2pre['cam']['gz'], a2)
        assert_true(a2['row'] == [True] * 5 and a2['walls'] == 5 and a2['cash'] == a2pre['cash'] - 100, a2)   # 정확히 5칸 · 100원
        assert_true('벽 5칸 세움' in a2['toast'] and '100원' in a2['toast'], a2['toast'])
        assert_true(a2['cancelHidden'] is True and a2['ghost'] is None, a2)
        report['A2_wall_drag'] = {'ghost3': gmid['ghost'], 'ghost5': gmid2, 'result': {k: a2[k] for k in ('cash', 'walls', 'toast')}, 'dx': dx, 'dy': dy}

        # ---------- A3 ① 구역 1손가락 드래그 ----------
        pg.evaluate(RESET_EMPTY, 5000)
        pg.wait_for_timeout(200)
        pg.evaluate("() => { document.querySelector('.mode-btn[data-mode=\"zone\"]').click(); }")
        pg.wait_for_timeout(300)
        # M4.6: 구역 탭 기본은 완성형 세트 카드 → 보조 버튼 '자유 구역 칠하기'로 직접 칠하기 전환
        ztg = pg.evaluate("() => { const b = document.getElementById('m46ZoneToggle'); return b ? { hidden: b.hidden, txt: b.textContent } : null; }")
        print('[A3 zone toggle]', ztg)
        assert_true(ztg is not None and ztg['hidden'] is False and '자유 구역' in ztg['txt'], ztg)
        jsclick(pg, '#m46ZoneToggle')
        pg.wait_for_timeout(250)
        jsclick(pg, '#toolStrip .tool-card[data-tool=\"zone:room\"]')
        pg.wait_for_timeout(200)
        fit(pg, 8, 8, 40)
        a3pre = pg.evaluate("() => ({ cam: __HA_VIEW3D__.camState(), p: __HA_VIEW3D__.project(8.5, 0, 8.5), tool: __HA_M34__.getTool() })")
        x0, y0 = tile_xy(pg, 5, 5); xm, ym = tile_xy(pg, 7, 6); x1, y1 = tile_xy(pg, 9, 7)
        pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(xm, ym, steps=4); pg.wait_for_timeout(120)
        g1 = pg.evaluate("() => window.__HA_M43__.ghost()")
        pg.mouse.move(x1, y1, steps=4); pg.wait_for_timeout(120)
        g2 = pg.evaluate("() => window.__HA_M43__.ghost()")
        pg.mouse.up(); pg.wait_for_timeout(350)
        a3 = pg.evaluate("""() => ({ cam: __HA_VIEW3D__.camState(), p: __HA_VIEW3D__.project(8.5, 0, 8.5),
          zones: __HA.G.zones.map(z => ({ t: z.type, r: [z.x1, z.y1, z.x2, z.y2], cells: z.cells.length })),
          toast: document.getElementById('toast').textContent, last: window.__HA_M43__.last().stroke })""")
        print('[A3 zone drag]', json.dumps(g1, ensure_ascii=False), '|', json.dumps(g2, ensure_ascii=False), '|', json.dumps(a3, ensure_ascii=False))
        assert_true(g1['show'] and g1['ok'] and len(g1['cells']) == 6 and '3×2' in g1['label'], g1)
        assert_true(g2['show'] and g2['ok'] and len(g2['cells']) == 15 and '5×3' in g2['label'] and '15칸' in g2['label'], g2)
        dx = abs(a3['p']['x'] - a3pre['p']['x']); dy = abs(a3['p']['y'] - a3pre['p']['y'])
        assert_true(dx < 0.01 and dy < 0.01 and a3['cam']['ppuT'] == a3pre['cam']['ppuT'], (dx, dy, a3['cam']))
        assert_true(len(a3['zones']) == 1 and a3['zones'][0]['t'] == 'room' and a3['zones'][0]['r'] == [5, 5, 9, 7] and a3['zones'][0]['cells'] == 15, a3)
        assert_true('구역 지정' in a3['toast'], a3['toast'])
        report['A3_zone_drag'] = {'ghost': g2, 'zone': a3['zones'][0], 'dx': dx, 'dy': dy}

        # ---------- A4 ① 2손가락 핀치/드래그 (도구 활성 상태) ----------
        pg.evaluate("() => { document.querySelector('.mode-btn[data-mode=\"build\"]').click(); document.querySelector('#toolStrip .tool-card[data-tool=\"wall\"]').click(); }")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { const v = __HA_VIEW3D__; v.centerOnTile(8, 8); v.setCam({ ppuT: 40, snap: true }); }")
        pg.wait_for_timeout(350)
        pinch = pg.evaluate("""() => {
          const v = __HA_VIEW3D__, vp = document.getElementById('viewport'), r = vp.getBoundingClientRect();
          const c0 = v.camState(); const n0 = __HA.G.instances.length; const cash0 = __HA.G.cash;
          const walls0 = (function () { let n = 0; for (let y = 0; y < __HA.G.rows; y++) for (let x = 0; x < __HA.G.cols; x++) if (__HA.G.tiles[y][x].wall) n++; return n; })();
          const mk = (t, id, x, y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: id, pointerType: 'touch', isPrimary: id === 31, clientX: x, clientY: y });
          const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
          vp.dispatchEvent(mk('pointerdown', 31, cx - 40, cy));
          vp.dispatchEvent(mk('pointermove', 31, cx - 20, cy));
          vp.dispatchEvent(mk('pointerdown', 32, cx + 40, cy));         /* 2번째 손가락 → 핀치 시작, 스트로크 취소 */
          vp.dispatchEvent(mk('pointermove', 31, cx - 90, cy + 40));    /* 두 손가락으로 벌리며 드래그 */
          vp.dispatchEvent(mk('pointermove', 32, cx + 90, cy + 40));
          vp.dispatchEvent(mk('pointerup', 31, cx - 90, cy + 40));
          vp.dispatchEvent(mk('pointermove', 32, cx + 60, cy + 40));    /* 한 손가락 남음 → 아무것도 설치 안 됨 */
          vp.dispatchEvent(mk('pointerup', 32, cx + 60, cy + 40));
          const c1 = v.camState();
          const walls1 = (function () { let n = 0; for (let y = 0; y < __HA.G.rows; y++) for (let x = 0; x < __HA.G.cols; x++) if (__HA.G.tiles[y][x].wall) n++; return n; })();
          return { c0: c0, c1: c1, walls0: walls0, walls1: walls1, cash0: cash0, cash1: __HA.G.cash, last: window.__HA_M43__.last().pinch, stats: window.__HA_M43__.stats() };
        }""")
        print('[A4 pinch]', json.dumps(pinch, ensure_ascii=False))
        assert_true(pinch['c1']['ppuT'] > pinch['c0']['ppuT'] * 1.5, pinch)                 # 확대
        assert_true(abs(pinch['c1']['gx'] - pinch['c0']['gx']) + abs(pinch['c1']['gz'] - pinch['c0']['gz']) > 0.05, pinch)   # 이동
        assert_true(pinch['walls1'] == pinch['walls0'] and pinch['cash1'] == pinch['cash0'] and pinch['stats']['pinches'] >= 1, pinch)  # 설치 0
        report['A4_pinch'] = {'ppuT': [pinch['c0']['ppuT'], pinch['c1']['ppuT']], 'g0': [pinch['c0']['gx'], pinch['c0']['gz']], 'g1': [pinch['c1']['gx'], pinch['c1']['gz']]}
        # 축소도 확인 (손가락 모으기)
        pinch2 = pg.evaluate("""() => {
          const v = __HA_VIEW3D__, vp = document.getElementById('viewport'), r = vp.getBoundingClientRect();
          const c0 = v.camState();
          const mk = (t, id, x, y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: id, pointerType: 'touch', isPrimary: id === 31, clientX: x, clientY: y });
          const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
          vp.dispatchEvent(mk('pointerdown', 31, cx - 80, cy));
          vp.dispatchEvent(mk('pointerdown', 32, cx + 80, cy));
          vp.dispatchEvent(mk('pointermove', 31, cx - 30, cy));
          vp.dispatchEvent(mk('pointermove', 32, cx + 30, cy));
          vp.dispatchEvent(mk('pointerup', 31, cx - 30, cy));
          vp.dispatchEvent(mk('pointerup', 32, cx + 30, cy));
          return { c0: c0.ppuT, c1: v.camState().ppuT };
        }""")
        print('[A4 pinch out]', pinch2)
        assert_true(pinch2['c1'] < pinch2['c0'] * 0.7, pinch2)
        report['A4_pinch']['out'] = pinch2

        # ---------- A5 ① 안전 취소 (화면 밖으로 빼기 · ↩ 취소 버튼) ----------
        pg.evaluate("() => { const v = __HA_VIEW3D__; v.centerOnTile(8, 8); v.setCam({ ppuT: 40, snap: true }); }")
        pg.wait_for_timeout(350)
        a5 = pg.evaluate("""() => {
          const G = __HA.G; const walls0 = (function () { let n = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall) n++; return n; })();
          return { walls0: walls0, cash0: G.cash, st0: window.__HA_M43__.stats() };
        }""")
        x0, y0 = tile_xy(pg, 4, 9)
        vr = pg.evaluate("() => { const r = document.getElementById('viewport').getBoundingClientRect(); return { l: r.left, t: r.top, w: r.width, h: r.height }; }")
        pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x0 + 26, y0, steps=3); pg.wait_for_timeout(90)
        pg.mouse.move(vr['l'] + vr['w'] + 60, vr['t'] + vr['h'] / 2, steps=5); pg.wait_for_timeout(110)
        g_out = pg.evaluate("() => window.__HA_M43__.ghost()")
        pg.mouse.up(); pg.wait_for_timeout(300)
        after_out = pg.evaluate("""() => { const G = __HA.G; let n = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall) n++; return { walls: n, cash: G.cash, stats: window.__HA_M43__.stats() }; }""")
        # ↩ 취소 버튼 (드래그 중 두 번째 손가락으로 탭)
        x0, y0 = tile_xy(pg, 4, 10)
        pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x0 + 26, y0, steps=3); pg.wait_for_timeout(110)
        cbtn = pg.evaluate("() => { const b = document.getElementById('m43Cancel'); const r = b.getBoundingClientRect(); return { hidden: b.hidden, w: r.width, h: r.height, inVp: r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight }; }")
        pg.evaluate("() => { const b = document.getElementById('m43Cancel'); b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerId: 77, pointerType: 'touch' })); b.click(); }")
        pg.wait_for_timeout(150)
        g_cancel = pg.evaluate("() => ({ ghost: window.__HA_M43__.ghost(), hidden: document.getElementById('m43Cancel').hidden })")
        pg.mouse.up(); pg.wait_for_timeout(250)
        after_cancel = pg.evaluate("""() => { const G = __HA.G; let n = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall) n++; return { walls: n, cash: G.cash, stats: window.__HA_M43__.stats() }; }""")
        print('[A5 cancel]', json.dumps({'g_out': g_out, 'after_out': after_out, 'cbtn': cbtn, 'g_cancel': g_cancel, 'after_cancel': after_cancel}, ensure_ascii=False))
        assert_true(g_out is None and after_out['walls'] == a5['walls0'] and after_out['cash'] == a5['cash0'], (g_out, after_out, a5))
        assert_true(cbtn['hidden'] is False and cbtn['w'] > 10 and cbtn['inVp'] is True, cbtn)
        assert_true(g_cancel['ghost'] is None and g_cancel['hidden'] is True and after_cancel['walls'] == a5['walls0'] and after_cancel['cash'] == a5['cash0'], (g_cancel, after_cancel))
        assert_true(after_cancel['stats']['cancels'] >= after_out['stats']['cancels'] + 1, (after_cancel['stats'], after_out['stats']))
        report['A5_cancel'] = {'dragOut': {'ghost': g_out, 'walls': after_out['walls'], 'cash': after_out['cash']}, 'cancelBtn': {'btn': cbtn, 'ghost': g_cancel, 'walls': after_cancel['walls']}}

        # ---------- A6 ② 가구 자동 회전 · 스냅 · 연속 배치 ----------
        pg.evaluate(RESET_EMPTY, 5000)
        pg.wait_for_timeout(200)
        pg.evaluate(BUILD_ROOM_AREA)
        pg.wait_for_timeout(300)
        fit(pg, 7, 5, 36)
        jsclick(pg, '#toolStrip .tool-card[data-tool="item:bed_007"]')
        pg.wait_for_timeout(300)
        a6pre = pg.evaluate("""() => ({ tool: __HA_M34__.getTool(), barHidden: document.getElementById('m43Bar').hidden, barTxt: document.getElementById('m43Bar').innerText.replace(/\\n/g, ' | '),
          hint: window.__HA_M43__.hint(), hintChip: (document.querySelector('#alertStrip .m43-hint-chip') || {}).textContent || '' })""")
        print('[A6 item bar]', json.dumps(a6pre, ensure_ascii=False))
        assert_true(a6pre['barHidden'] is False and '↻' in a6pre['barTxt'] and '✓ 완료' in a6pre['barTxt'] and a6pre['hintChip'] == a6pre['hint'], a6pre)
        dirs = [((5, 4), 0, 'north'), ((9, 7), 2, 'south'), ((11, 6), 1, 'east'), ((4, 5), 3, 'west')]
        placed = []
        for (tx, ty), want_rot, label in dirs:
            click_tile(pg, tx, ty, wait=320)
            r = pg.evaluate("() => ({ last: window.__HA_M43__.last().item, inst: __HA.G.instances.map(i => ({ id: i.itemId, x: i.x, y: i.y, rot: i.rot, st: i.state })), cash: __HA.G.cash, tool: __HA_M34__.getTool() })")
            print('[A6 dir %s]' % label, json.dumps(r, ensure_ascii=False))
            assert_true(r['last'] and r['last']['rot'] == want_rot and r['last']['autoRot'] is True and r['last']['attach'] == 0, (label, r['last']))
            assert_true(r['tool'] == 'item:bed_007', '연속 배치: 도구 유지 ' + str(r['tool']))
            placed.append(r['last'])
        # 벽 등 붙이기 검증: 각 칸이 그 방향 벽에 닿아 있는지
        attach_ok = pg.evaluate("""() => { const G = __HA.G, out = [];
          const dirs = { 0: [0, -1], 1: [1, 0], 2: [0, 1], 3: [-1, 0] };
          for (const it of G.instances) { const fp = __HA.instCells(it); const bk = dirs[it.rot]; let touch = 0;
            for (const c of fp) { const t = G.tiles[c[1] + bk[1]] && G.tiles[c[1] + bk[1]][c[0] + bk[0]]; if (t && (t.wall || t.door)) touch++; }
            out.push({ id: it.itemId, x: it.x, y: it.y, rot: it.rot, touch: touch }); }
          return out; }""")
        print('[A6 attach]', json.dumps(attach_ok, ensure_ascii=False))
        assert_true(len(attach_ok) == 4 and all(x['touch'] >= 1 for x in attach_ok), attach_ok)
        # 스냅 ① 이미 가구가 있는 칸을 탭 → 1~2칸 안 유효 빈 칸으로 스냅
        occ_x, occ_y = placed[0]['x'], placed[0]['y']
        click_tile(pg, occ_x, occ_y, wait=320)
        s1 = pg.evaluate("() => ({ last: window.__HA_M43__.last().item, n: __HA.G.instances.length })")
        print('[A6 snap occupied]', json.dumps(s1, ensure_ascii=False))
        assert_true(s1['n'] == 5 and s1['last'] and 1 <= s1['last']['snapDist'] <= 2 and s1['last']['attach'] == 0, s1)
        # 스냅 ② 방 벽 너머(1칸 밖)를 탭 → 방 안 유효 칸으로 스냅
        click_tile(pg, 7, 2, wait=320)     # y=2 는 위쪽 벽 타일
        s2 = pg.evaluate("() => ({ last: window.__HA_M43__.last().item, n: __HA.G.instances.length, inRoom: __HA.G.instances[__HA.G.instances.length - 1].y >= 3 && __HA.G.instances[__HA.G.instances.length - 1].y <= 8 })")
        print('[A6 snap wall]', json.dumps(s2, ensure_ascii=False))
        assert_true(s2['n'] == 6 and s2['last'] and 1 <= s2['last']['snapDist'] <= 2 and s2['inRoom'] is True, s2)
        # ↻ 회전 버튼 → 고정 회전, ✓ 완료 → 선택(이동/선택) 도구로 복귀
        jsclick(pg, '#m43RotBtn'); pg.wait_for_timeout(200)
        rotb = pg.evaluate("() => ({ bar: document.getElementById('m43Bar').innerText.replace(/\\n/g, ' | '), sideRot: document.getElementById('rotBtn').textContent })")
        print('[A6 rotate btn]', rotb)
        assert_true('↻ 회전' in rotb['bar'], rotb)
        jsclick(pg, '#m43DoneBtn'); pg.wait_for_timeout(300)
        done = pg.evaluate("() => ({ tool: __HA_M34__.getTool(), barHidden: document.getElementById('m43Bar').hidden, toast: document.getElementById('toast').textContent, stats: window.__HA_M43__.stats() })")
        print('[A6 done]', json.dumps(done, ensure_ascii=False))
        assert_true(done['tool'] == 'pan' and done['barHidden'] is True and '배치 완료' in done['toast'] and done['stats']['itemPlaced'] == 6, done)
        report['A6_item'] = {'dirs': placed, 'attach': attach_ok, 'snapOccupied': s1, 'snapWall': s2, 'done': done}

        # ---------- A7 ③ (M4.6) 구역 탭 기본 = 완성형 세트 카드 → 객실 1★ 자동 추천 → 1탭 valid → ↩ 되돌리기 ----------
        pg.evaluate(RESET_GOSHI, {'cash': 3000, 'goals': 0})
        pg.wait_for_timeout(350)
        a7tab = pg.evaluate("""() => ({ cards: document.querySelectorAll('#toolStrip .tool-card').length,
          presetCards: document.querySelectorAll('#toolStrip [data-m43preset]').length,
          keys: [...document.querySelectorAll('#toolStrip [data-m43preset]')].map(x => x.dataset.m43preset),
          entry: !!document.querySelector('#toolStrip [data-m43="oneshot-open"]'),
          rows: new Set([...document.querySelectorAll('#toolStrip [data-m43preset]')].map(c => Math.round(c.getBoundingClientRect().top))).size,
          toggle: (function () { const b = document.getElementById('m46ZoneToggle'); return b ? { hidden: b.hidden, txt: b.textContent } : null; })(),
          vpH: Math.round(document.getElementById('viewport').getBoundingClientRect().height) })""")
        print('[A7 tab]', json.dumps(a7tab, ensure_ascii=False))
        assert_true(a7tab['cards'] == 0 and a7tab['presetCards'] == 12 and a7tab['entry'] is False, a7tab)
        assert_true(set(a7tab['keys']) == {'room1', 'room2', 'room3', 'restaurant', 'bar', 'spa', 'gym', 'pool', 'dance', 'lobby', 'backoffice', 'corridor'}, a7tab)
        assert_true(a7tab['toggle'] and a7tab['toggle']['hidden'] is False and '자유 구역' in a7tab['toggle']['txt'], a7tab)
        pre7 = pg.evaluate("() => ({ cash: __HA.G.cash, zones: __HA.G.zones.length })")
        jsclick(pg, '#toolStrip [data-m43preset="room1"]'); pg.wait_for_timeout(350)
        a7prev = pg.evaluate("""() => ({ st: window.__HA_M43__.presetState(), ghost: window.__HA_M43__.ghost(), bar: document.getElementById('m43Bar').innerText.replace(/\\n/g, ' | '),
          barHidden: document.getElementById('m43Bar').hidden, quickHidden: getComputedStyle(document.getElementById('m39Quick')).display === 'none',
          buildTxt: (document.getElementById('m43BuildBtn') || {}).innerText || '', hint: window.__HA_M43__.hint() })""")
        print('[A7 preview]', json.dumps(a7prev, ensure_ascii=False))
        assert_true(a7prev['st']['ok'] is True and a7prev['st']['autoSpot'] is True and a7prev['st']['rect'] == {'x1': 6, 'y1': 4, 'x2': 8, 'y2': 6} and a7prev['st']['total'] == 357, a7prev['st'])
        assert_true(a7prev['st']['w'] == 3 and a7prev['st']['h'] == 3 and a7prev['st']['rot'] is False, a7prev['st'])
        assert_true(a7prev['ghost']['show'] and a7prev['ghost']['kind'] == 'preset' and a7prev['ghost']['ok'] and len(a7prev['ghost']['cells']) == 9, a7prev['ghost'])
        assert_true(a7prev['barHidden'] is False and '여기에 짓기 (357원)' in a7prev['buildTxt'] and a7prev['quickHidden'] is True, a7prev)
        # 완성형 세트 미리보기 스크린샷 (파란 미리보기 + ✅ 여기에 짓기 바)
        pg.screenshot(path=f'{SHOTS}/m43_oneshot_preset.png')
        jsclick(pg, '#m43BuildBtn'); pg.wait_for_timeout(420)
        a7 = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'room' && z.x1 === 6 && z.y1 === 4);
          const inst = G.instances.filter(i => i.x >= 6 && i.x <= 8 && i.y >= 4 && i.y <= 6);
          const door = G.tiles[7][7].door; const floorCells = []; for (let y = 4; y <= 6; y++) for (let x = 6; x <= 8; x++) floorCells.push(G.tiles[y][x].floor);
          return { z: z ? { t: z.type, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice() } : null,
            inst: inst.map(i => ({ id: i.itemId, x: i.x, y: i.y, rot: i.rot, st: i.state, paid: i.paidCost })),
            door: door, pd: !!G.tiles[7][7].pd, floorSame: floorCells.every(f => f === 'wood'), cash: G.cash,
            last: window.__HA_M43__.last().preset, barHidden: document.getElementById('m43Bar').hidden, ghost: window.__HA_M43__.ghost(),
            preset: window.__HA_M43__.presetState() }; }""")
        print('[A7 built]', json.dumps(a7, ensure_ascii=False))
        assert_true(a7['z'] and a7['z']['st'] == 'valid' and a7['z']['r'] == [6, 4, 8, 6] and a7['z']['rc'] == [], a7['z'])
        assert_true(sorted([i['id'] for i in a7['inst']]) == sorted(['bed_001', 'room_009', 'room_011', 'room_005']) and all(i['st'] == 'ready' for i in a7['inst']), a7['inst'])
        assert_true(a7['door'] is True and a7['pd'] is True and a7['floorSame'] is True, a7)
        assert_true(a7['last']['quoteTotal'] == 357 and a7['last']['cashDelta'] == -357 and a7['cash'] == pre7['cash'] - 357, (a7['last'], a7['cash'], pre7))
        assert_true(a7['barHidden'] is True and a7['ghost'] is None and a7['preset'] is None, a7)
        pg.wait_for_timeout(420)
        toasts7 = pg.evaluate("() => document.getElementById('toast').textContent")
        print('[A7 toast]', toasts7)
        assert_true('객실 1★ 세트 완성' in toasts7 and '357원' in toasts7, toasts7)
        # M4.4 ↩ 되돌리기 호환: 프리셋 전체가 1스텝으로 되돌려진다
        undo7 = pg.evaluate("""() => ({ state: __HA_M44__.undoState(), btn: __HA_M44__.undoBtn(), toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(),
          st: __HA_M44__.stats() })""")
        print('[A7 undo state]', json.dumps(undo7, ensure_ascii=False))
        assert_true(undo7['state'] and undo7['state']['kind'] == 'preset' and undo7['state']['dCash'] == -357 and undo7['btn'] is not None and '되돌리기' in undo7['toast'], undo7)
        pg.mouse.click(undo7['btn']['x0'] + undo7['btn']['w'] / 2, undo7['btn']['y0'] + undo7['btn']['h'] / 2)
        pg.wait_for_timeout(320)
        a7u = pg.evaluate("""() => { const G = __HA.G;
          return { zones: G.zones.length, instInRect: G.instances.filter(i => i.x >= 6 && i.x <= 8 && i.y >= 4 && i.y <= 6).length,
            door: !!G.tiles[7][7].door, cash: G.cash, last: __HA_M44__.last().undo, toast: document.getElementById('toast').textContent }; }""")
        print('[A7 undo]', json.dumps(a7u, ensure_ascii=False))
        assert_true(a7u['zones'] == pre7['zones'] and a7u['instInRect'] == 0 and a7u['door'] is False and a7u['cash'] == pre7['cash'] and a7u['last'] and a7u['last']['ok'] is True and '되돌렸어요' in a7u['toast'], a7u)
        report['A7_oneshot_room'] = {'preview': a7prev['st'], 'built': a7['z'], 'inst': a7['inst'], 'door': a7['door'], 'cashDelta': a7['last']['cashDelta'], 'undo': a7u['last']}

        # ---------- A8 ③ 다른 빈 칸 탭 → 미리보기 이동 · 레스토랑 1탭 valid · ✕ 취소 ----------
        pg.evaluate("() => { window.__HA_M43__.startPreset('backoffice'); }"); pg.wait_for_timeout(250)
        st0 = pg.evaluate("() => window.__HA_M43__.presetState()")
        fit(pg, 14, 11, 36)
        click_tile(pg, 15, 11, wait=350)      # 빈 잔디(건물 오른쪽) 탭 → 미리보기 이동
        st1 = pg.evaluate("() => ({ st: window.__HA_M43__.presetState(), ghost: window.__HA_M43__.ghost() })")
        print('[A8 move preview]', json.dumps(st0, ensure_ascii=False), '->', json.dumps(st1, ensure_ascii=False))
        assert_true(st1['st']['rect'] == {'x1': 14, 'y1': 11, 'x2': 16, 'y2': 12} and st1['st']['ok'] is True and st1['st']['autoSpot'] is False, st1['st'])
        # 유효하지 않은 곳(로비 내부) 탭 → 빨간 미리보기 + 짓기 비활성
        fit(pg, 7, 12, 36)
        click_tile(pg, 7, 12, wait=350)
        st2 = pg.evaluate("() => ({ st: window.__HA_M43__.presetState(), ghost: window.__HA_M43__.ghost(), disabled: !!document.getElementById('m43BuildBtn').disabled })")
        print('[A8 invalid pick]', json.dumps(st2, ensure_ascii=False))
        assert_true(st2['st']['ok'] is False and st2['ghost']['ok'] is False and st2['disabled'] is True, st2)
        jsclick(pg, '#m43BarX'); pg.wait_for_timeout(280)
        st3 = pg.evaluate("() => ({ preset: window.__HA_M43__.presetState(), ghost: window.__HA_M43__.ghost(), barHidden: document.getElementById('m43Bar').hidden, zones: __HA.G.zones.length })")
        print('[A8 cancel]', json.dumps(st3, ensure_ascii=False))
        assert_true(st3['preset'] is None and st3['ghost'] is None and st3['barHidden'] is True, st3)

        # 레스토랑 1탭 valid (2단계 · 자금 5000)
        pg.evaluate(RESET_GOSHI, {'cash': 5000, 'goals': 1})
        pg.wait_for_timeout(350)
        pg.evaluate("() => { window.__HA_M43__.startPreset('restaurant'); }"); pg.wait_for_timeout(300)
        rst = pg.evaluate("() => ({ st: window.__HA_M43__.presetState(), cash: __HA.G.cash })")
        print('[A8 restaurant preview]', json.dumps(rst, ensure_ascii=False))
        assert_true(rst['st']['ok'] is True and rst['st']['autoSpot'] is True, rst)
        res8 = pg.evaluate("() => window.__HA_M43__.buildPreset()")
        a8 = pg.evaluate("""() => { const G = __HA.G; const z = G.zones[G.zones.length - 1];
          const inst = G.instances.filter(i => i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2);
          const rt = __HA.CATALOG().find(d => d.id === 'RES01'), ck = __HA.CATALOG().find(d => d.id === 'RES03');
          const hasTable = inst.some(i => rt.zoneTags.some(t => i.itemId === 'RES01')) && inst.some(i => i.itemId === 'RES01');
          const hasCook = inst.some(i => i.itemId === 'RES03');
          let doorAdj = 0; for (const c of z.cells) for (const d of [[1,0],[-1,0],[0,1],[0,-1]]) { const nx = c[0] + d[0], ny = c[1] + d[1]; if (G.tiles[ny] && G.tiles[ny][nx] && G.tiles[ny][nx].door) doorAdj++; }
          return { z: { t: z.type, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice() }, inst: inst.map(i => ({ id: i.itemId, x: i.x, y: i.y, rot: i.rot, st: i.state })),
                   hasTable: hasTable, hasCook: hasCook, doorAdj: doorAdj, cash: G.cash, last: window.__HA_M43__.last().preset }; }""")
        print('[A8 restaurant built]', json.dumps(a8, ensure_ascii=False))
        assert_true(res8 is not None and a8['z']['t'] == 'restaurant' and a8['z']['st'] == 'valid' and a8['z']['rc'] == [], a8)
        assert_true(a8['hasTable'] and a8['hasCook'] and a8['doorAdj'] >= 1, a8)
        assert_true(a8['last']['quoteTotal'] == -a8['last']['cashDelta'] and a8['cash'] == rst['cash'] - a8['last']['quoteTotal'], (a8['last'], rst))
        report['A8_restaurant'] = {'preview': rst['st'], 'built': a8['z'], 'inst': a8['inst'], 'quoteTotal': a8['last']['quoteTotal']}

        # ---------- A9 ③ 원샷 프리셋 11종 전부 valid · 견적 == 실제 차감 ----------
        a9 = pg.evaluate("""() => {
          const out = [];
          const keys = window.__HA_M43__.presets().map(p => p.key);
          for (const key of keys) {
            __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 60000; G.goals.completed = 4; G.m38ui = { previewed: true };
            __HA.refreshZones(); __HA_M41__.bootSnapshot(); __HA_M41__.resetToast();
            const c0 = G.cash, cap0 = G.daily.capex || 0, ref0 = G.daily.refunds || 0;
            window.__HA_M43__.startPreset(key);
            const st = window.__HA_M43__.presetState();
            const res = window.__HA_M43__.buildPreset();
            const z = res ? res.zone : null;
            let doorAdj = 0;
            if (z) for (const c of z.cells) for (const d of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = c[0] + d[0], ny = c[1] + d[1]; if (G.tiles[ny] && G.tiles[ny][nx] && G.tiles[ny][nx].door) doorAdj++; }
            const insts = z ? G.instances.filter(i => i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2) : [];
            out.push({ key: key, autoSpot: st.autoSpot, autoOk: st.ok, total: st.total, built: !!res, type: z ? z.type : null, rect: z ? [z.x1, z.y1, z.x2, z.y2] : null,
              st: z ? z.status : null, rc: z ? z.reasonCodes.slice() : null, cashDelta: G.cash - c0, quoteTotal: res ? res.quote.total : null,
              capex: (G.daily.capex || 0) - cap0, refunds: (G.daily.refunds || 0) - ref0, doorAdj: doorAdj,
              insts: insts.map(i => ({ id: i.itemId, st: i.state, rot: i.rot })) });
          }
          return out;
        }""")
        for x in a9:
            print('[A9 %s]' % x['key'], json.dumps(x, ensure_ascii=False))
        assert_true(len(a9) == 12 and all(x['autoSpot'] and x['built'] and x['st'] == 'valid' and x['rc'] == [] for x in a9), a9)
        assert_true(all(x['cashDelta'] == -x['quoteTotal'] and x['capex'] == x['quoteTotal'] and x['refunds'] == 0 for x in a9), a9)
        assert_true(all(x['doorAdj'] >= 1 for x in a9), a9)
        report['A9_all_presets'] = a9

        # ---------- A10 ③ 전체 철거 잔액 오차 0원 (100% 환급 불변식) ----------
        a10 = pg.evaluate("""() => {
          const results = [];
          const cases = [{ key: 'room1', pick: null }, { key: 'restaurant', pick: null }, { key: 'corridor', pick: { x: 15, y: 11 } }];
          for (const cs of cases) {
            __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 60000; G.goals.completed = 4; G.m38ui = { previewed: true };
            __HA.refreshZones(); __HA_M41__.bootSnapshot(); __HA_M41__.resetToast();
            if (cs.pick) { window.__HA_M43__.startPreset(cs.key); window.__HA_M43__.pickPresetTile(cs.pick.x, cs.pick.y); }
            else window.__HA_M43__.startPreset(cs.key);
            const c0 = G.cash, cap0 = G.daily.capex || 0, ref0 = G.daily.refunds || 0;
            const res = window.__HA_M43__.buildPreset();
            if (!res) { results.push({ key: cs.key, fail: 'build' }); continue; }
            const z = res.zone; const q = res.quote;
            const zid = z.id; const rect = q.rect;
            const midCash = G.cash, midCap = (G.daily.capex || 0) - cap0, midRef = (G.daily.refunds || 0) - ref0;
            /* 전체 철거: 가구 → 구역 안 바닥 → 둘레 벽·문 */
            for (const inst of G.instances.slice()) {
              if (inst.x >= rect.x1 && inst.x <= rect.x2 && inst.y >= rect.y1 && inst.y <= rect.y2) __HA.demolishInstance(inst);
            }
            for (const c of (z.cells || []).slice()) __HA.demolishTile(c[0], c[1]);
            const ring = q.ring.slice();
            for (const c of ring) __HA.demolishTile(c[0], c[1]);
            __HA.eraseZone(zid); __HA.refreshZones();
            results.push({ key: cs.key, rect: rect, c0: c0, cEnd: G.cash, midCash: midCash, midCap: midCap, midRef: midRef,
              capexDelta: (G.daily.capex || 0) - cap0, refundDelta: (G.daily.refunds || 0) - ref0,
              wallsLeftInRing: (function () { let n = 0; for (const c of ring) { const t = G.tiles[c[1]][c[0]]; if (t.wall || t.door) n++; } return n; })(),
              instLeftInRect: G.instances.filter(i => i.x >= rect.x1 && i.x <= rect.x2 && i.y >= rect.y1 && i.y <= rect.y2).length });
          }
          return results;
        }""")
        print('[A10 refund]', json.dumps(a10, ensure_ascii=False))
        assert_true(all('fail' not in x for x in a10), a10)
        assert_true(all(x['cEnd'] == x['c0'] and x['capexDelta'] == x['refundDelta'] and x['midCash'] == x['c0'] - x['midCap'] + x['midRef'] for x in a10), a10)
        assert_true(all(x['instLeftInRect'] == 0 for x in a10) and a10[2]['wallsLeftInRing'] >= 0, a10)
        report['A10_refund'] = a10

        report['errorsA'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()

        # =====================================================================
        # B. M4.3 새 UI 상태 겹침·잘림·터치 미스 감사 — 384×824 · 384×369 둘 다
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
            pgb.evaluate(RESET_GOSHI, {'cash': 5000, 'goals': 1}); pgb.wait_for_timeout(400)
            meta = run_audit(pgb, vpname + ':m43_zone_tab_entry', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            # 완성형 세트 미리보기 (추천 자리 + ✅ 여기에 짓기 바)
            assert_true(pgb.evaluate("() => document.querySelectorAll('#toolStrip [data-m43preset]').length") == 12, 'preset cards != 12')
            jsclick(pgb, '#toolStrip [data-m43preset="room1"]'); pgb.wait_for_timeout(350)
            meta = run_audit(pgb, vpname + ':m43_preset_preview', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            jsclick(pgb, '#m43BarX'); pgb.wait_for_timeout(250)
            # 보조: 자유 구역 칠하기 (구역 툴카드 11개)
            jsclick(pgb, '#m46ZoneToggle'); pgb.wait_for_timeout(300)
            assert_true(pgb.evaluate("() => document.querySelectorAll('#toolStrip .tool-card').length") == 11, 'free zone tool cards != 11')
            meta = run_audit(pgb, vpname + ':m46_free_zone_tools', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            # 벽 드래그 중 (고스트 + ↩ 취소 + 힌트 칩)
            pgb.evaluate("() => { document.querySelector('.mode-btn[data-mode=\"build\"]').click(); document.querySelector('#toolStrip .tool-card[data-tool=\"wall\"]').click(); const v=__HA_VIEW3D__; v.centerOnTile(15, 5); v.setCam({ppuT: 40, snap:true}); }")
            pgb.wait_for_timeout(400)
            x0, y0 = tile_xy(pgb, 14, 4); x1, y1 = tile_xy(pgb, 17, 4)
            pgb.mouse.move(x0, y0); pgb.mouse.down(); pgb.mouse.move(x1, y1, steps=4); pgb.wait_for_timeout(160)
            meta = run_audit(pgb, vpname + ':m43_wall_dragging', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            pgb.mouse.up(); pgb.wait_for_timeout(250)
            # 가구 도구 활성 (하단 가구 바 + 힌트 칩)
            pgb.evaluate("() => { document.querySelector('.mode-btn[data-mode=\"item\"]').click(); }"); pgb.wait_for_timeout(280)
            jsclick(pgb, '#toolStrip .tool-card[data-tool="item:bed_001"]'); pgb.wait_for_timeout(300)
            meta = run_audit(pgb, vpname + ':m43_item_tool_bar', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            # 선택(pan) 모드: 힌트 칩 없음 + 기존 레이아웃
            pgb.evaluate("() => { document.querySelector('.mode-btn[data-mode=\"build\"]').click(); }"); pgb.wait_for_timeout(300)
            pan_state = pgb.evaluate("() => ({ tool: __HA_M34__.getTool(), hint: window.__HA_M43__.hint(), chip: !!document.querySelector('#alertStrip .m43-hint-chip'), barHidden: document.getElementById('m43Bar').hidden })")
            print('[B %s pan]' % vpname, pan_state)
            assert_true(pan_state['tool'] == 'pan' and pan_state['hint'] == '' and pan_state['chip'] is False and pan_state['barHidden'] is True, pan_state)
            meta = run_audit(pgb, vpname + ':m43_pan_select', audit_issues); meta['viewport'] = vpname; audit_meta.append(meta)
            audit_meta.append({'viewport': vpname, 'errors': len(errsb)})
            report.setdefault('errorsB', []).extend(errsb)
            ctxb.close()
        report['B_layout_meta'] = audit_meta
        report['B_issues'] = audit_issues
        print('[B audit] states:', len([m for m in audit_meta if 'state' in m]), 'issues:', len(audit_issues))
        assert_true(len(audit_issues) == 0, 'M4.3 레이아웃 문제 %d건: %s' % (len(audit_issues), json.dumps(audit_issues[:6], ensure_ascii=False)))
        assert_true(len(report.get('errorsB', [])) == 0, report.get('errorsB'))

        # =====================================================================
        # C. 동명님 실제 저장값 39키 보존 (M4.2 배포본 기준)
        # =====================================================================
        snap_path = PROJ / 'data' / 'm43_user_saved_values.json'
        snapdoc = json.loads(snap_path.read_text(encoding='utf-8'))
        uvals = snapdoc['values']; umeta = snapdoc['meta']
        ctx2 = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        ctx2.add_init_script("(() => { const V = " + json.dumps(uvals, ensure_ascii=False) + "; try { for (const k in V) localStorage.setItem(k, V[k]); } catch (e) {} })();")
        pg2 = ctx2.new_page()
        errs2 = []
        pg2.on('console', lambda m: errs2.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: errs2.append('pageerror:' + str(e)[:600]))
        pg2.goto(URL, wait_until='load'); pg2.wait_for_timeout(1800)
        intro = pg2.evaluate("() => ({ intro: window.__HA_M34__.isIntroOpen(), activeSlot: (window.__HA_M34__.activeSlot() || {}).id || null, slots: window.__HA_M34__.slots().length })")
        print('[C intro]', json.dumps(intro, ensure_ascii=False))
        assert_true(intro['intro'] is True and intro['activeSlot'] == '47fc5506-e641-4fa8' and intro['slots'] == 1, intro)
        saved_slot = json.loads(uvals['ha_v4_slot_47fc5506-e641-4fa8_A'])
        saved_state = json.loads(saved_slot['state'])
        saved_doors = []
        for yy in range(len(saved_state['tiles']['dl'])):
            for xx in range(len(saved_state['tiles']['dl'][yy])):
                if saved_state['tiles']['dl'][yy][xx] == '1':
                    saved_doors.append(f'{xx},{yy}')
        c12 = pg2.evaluate("""() => { const G = __HA.G; const snap = __HA.snapshot();
          let doors = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push(x + ',' + y);
          const st0 = window.__HA_M41__.stats(); const scan = window.__HA_M41__.scan();
          let doors2 = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors2.push(x + ',' + y);
          const ls = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); ls[k] = localStorage.getItem(k); }
          return { cash: Math.round(G.cash), day: G.day, zones: G.zones.map(z => ({ t: z.type, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice() })),
            instances: G.instances.length, staff: G.staff.length, goals: G.goals.completed,
            doors: doors, doorsAfterScan: doors2, scan: scan, autoDelta: window.__HA_M41__.stats().autoDoors - st0.autoDoors,
            tiles: snap.tiles, lsKeys: Object.keys(ls), ls: ls, capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, last: window.__HA_M41_LAST__ || null }; }""")
        print('[C at intro]', json.dumps({k: c12[k] for k in ('cash', 'day', 'zones', 'instances', 'staff', 'goals', 'doors', 'scan', 'autoDelta', 'capex', 'refunds')}, ensure_ascii=False))
        assert_true(len(c12['zones']) == 5 and [z['t'] for z in c12['zones']] == [z['type'] for z in saved_state['zones']], c12['zones'])
        assert_true(c12['instances'] == len(saved_state['instances']) == 6 and c12['staff'] == 3 and c12['goals'] == 0, c12)
        assert_true(sorted(c12['doors']) == sorted(saved_doors) and len(saved_doors) == 4, (c12['doors'], saved_doors))
        assert_true(c12['scan'] == 0 and c12['doorsAfterScan'] == c12['doors'] and c12['autoDelta'] == 0 and c12['last'] is None, c12)
        assert_true(c12['tiles'] == saved_state['tiles'], '타일 인코딩이 저장값과 달라짐')
        assert_true(c12['capex'] == saved_state['daily'].get('capex', 0) and c12['refunds'] == saved_state['daily'].get('refunds', 0), (c12['capex'], c12['refunds']))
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
        jsclick(pg2, '#m34StartBtn'); pg2.wait_for_timeout(900)
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            if pg2.evaluate("() => !!document.getElementById('m40OffLater')"):
                jsclick(pg2, '#m40OffLater')
            else:
                jsclick(pg2, '#modalClose')
            pg2.wait_for_timeout(250)
        after = pg2.evaluate("""() => { const G = __HA.G;
          let doors = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push(x + ',' + y);
          const st0 = window.__HA_M41__.stats(); const scan = window.__HA_M41__.scan();
          return { zones: G.zones.length, instances: G.instances.length, staff: G.staff.length, doors: doors, scan: scan,
            autoDelta: window.__HA_M41__.stats().autoDoors - st0.autoDoors, capex: G.daily.capex || 0, intro: window.__HA_M34__.isIntroOpen() }; }""")
        print('[C after enter]', json.dumps(after, ensure_ascii=False))
        assert_true(after['intro'] is False and after['zones'] == 5 and after['instances'] == 6 and after['staff'] == 3, after)
        assert_true(sorted(after['doors']) == sorted(saved_doors) and after['scan'] == 0 and after['autoDelta'] == 0 and after['capex'] == saved_state['daily'].get('capex', 0), after)
        report['C_saved'] = {'keys': len(uvals), 'kept': kept, 'appSaved': app_saved, 'changed': changed, 'total_chars': umeta.get('total_chars'),
                             'tilesSame': c12['tiles'] == saved_state['tiles'], 'doors': len(c12['doors']), 'scan': c12['scan'], 'afterEnter': after}
        report['errorsC'] = list(errs2)
        assert_true(len(errs2) == 0, errs2)
        ctx2.close()
        b.close()

    report['ok'] = True
    all_errors = report.get('errorsA', []) + report.get('errorsB', []) + report.get('errorsC', [])
    report['all_errors'] = all_errors
    (PROJ / 'data' / 'm43_install_ux_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M4.3 INSTALL UX QA — report:', str(PROJ / 'data' / 'm43_install_ux_report.json'))


if __name__ == '__main__':
    main()
