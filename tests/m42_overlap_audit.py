#!/usr/bin/env python3
"""M4.2 전 화면 UI 겹침 · 잘림 · 터치 미스 전수 감사.

두 뷰포트에서 전 화면·전 상태를 자동으로 순회하며 DOM 바운딩 박스로 검사한다.
  - 384×824 (실기기 전체 화면)
  - 384×369 (인앱 미니 뷰포트 · SM-S918N 실측)

탐지 항목
  1) overlap            — 우측 플로팅 툴바(+ - ⌖ 🏠 🎬 📋)·다음 목표 카드·컨텍스트 바·토스트·고용 힌트·
                          알림 스트립·점검 패널 사이의 실제 픽셀 교차 (intersect > 0)
  2) outside_viewport   — 플로팅 레이어가 뷰포트 밖으로 잘려 나감 (터치 불가)
  3) text_cut_x / _y    — 말줄임·잘림 (scrollWidth > clientWidth / scrollHeight > clientHeight)
  4) overflow_x         — 페이지·상단바·도크 가로 넘침 (scrollWidth > clientWidth)
  5) hit_blocked        — 버튼 중심·모서리 탭 지점이 다른 요소에 가려짐 (elementFromPoint)
  6) hit_offscreen      — 보여야 할 버튼이 화면 밖/클립되어 탭 불가

출력: data/m42_overlap_report.json
"""
import os
import sys
import json
import threading
import http.server
import socketserver
import functools
from collections import Counter, defaultdict
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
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


# =============================================================================
# 브라우저 안에서 실행되는 감사 함수
# =============================================================================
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
  function rectOf(el) {
    const b = el.getBoundingClientRect();
    return { x0: nn(b.left), y0: nn(b.top), x1: nn(b.right), y1: nn(b.bottom), w: nn(b.width), h: nn(b.height) };
  }
  function nm(el) {
    if (!el) return 'null';
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    if (el.classList && el.classList.length) {
      for (let i = 0; i < el.classList.length && i < 3; i++) s += '.' + el.classList[i];
    }
    let t = '';
    try { t = Array.from((el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim()).slice(0, 28).join(''); } catch (e) {}
    return t ? (s + ' "' + t + '"') : s;
  }
  function interArea(a, b) {
    const w = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0);
    const h = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
    return (w > 0.5 && h > 0.5) ? nn(w * h) : 0;
  }

  /* ---------- 0) 최상위 오버레이 ---------- */
  const overlaySels = ['#haDiagModal', '.m34-idea-bg', '.m34-sheet-bg', '.modal-bg.show', '.sheet-bg', '.m34-intro'];
  let topOverlay = null, topOverlaySel = null;
  for (const sel of overlaySels) {
    const el = document.querySelector(sel);
    if (el && isVis(el)) { topOverlay = el; topOverlaySel = sel; break; }
  }

  /* ---------- 1) 플로팅 레이어 ---------- */
  const vpEl = document.getElementById('viewport');
  const vpR = vpEl ? rectOf(vpEl) : { x0: 0, y0: 0, x1: vw, y1: vh, w: vw, h: vh };
  const layers = [];
  function addLayer(name, el, opt) {
    if (!isVis(el)) return null;
    const r = rectOf(el);
    const o = Object.assign({ name: name, el: el, r: r, bounds: null }, opt || {});
    layers.push(o);
    return o;
  }
  Array.from(document.querySelectorAll('.side-tools .icon-btn')).filter(isVis).forEach(function (b) {
    addLayer('side:' + (b.id || '?'), b, { bounds: vpR, side: true });
  });
  addLayer('guidePill', document.getElementById('guidePill'), { bounds: vpR });
  const toastEl = document.getElementById('toast');
  if (toastEl && toastEl.classList && toastEl.classList.contains('show')) addLayer('toast', toastEl, { bounds: vpR });
  addLayer('ctxBar', document.getElementById('m34CtxBar'), { bounds: vpR });
  addLayer('hireHint', document.getElementById('hireHint'), { bounds: vpR });
  const alertEl = document.getElementById('alertStrip');
  if (alertEl && alertEl.children && alertEl.children.length) addLayer('alertStrip', alertEl, { bounds: vpR });
  addLayer('inspectPanel', document.getElementById('inspectPanel'), {});

  // 1-a) 뷰포트 밖으로 잘림
  for (const L of layers) {
    if (!L.bounds) continue;
    const b = L.bounds, r = L.r;
    const out = { l: nn(Math.max(0, b.x0 - r.x0)), t: nn(Math.max(0, b.y0 - r.y0)), r: nn(Math.max(0, r.x1 - b.x1)), b: nn(Math.max(0, r.y1 - b.y1)) };
    if (out.l > 0.5 || out.t > 0.5 || out.r > 0.5 || out.b > 0.5) {
      add('outside_viewport', { el: L.name, rect: r, bounds: b, cut: out });
    }
  }

  // 1-b) 레이어 쌍 교차
  for (let i = 0; i < layers.length; i++) {
    for (let j = i + 1; j < layers.length; j++) {
      const a = layers[i], c = layers[j];
      if (a.el.contains(c.el) || c.el.contains(a.el)) continue;
      if (a.side && c.side) continue;
      const area = interArea(a.r, c.r);
      if (area > 0.5) {
        const ix0 = nn(Math.max(a.r.x0, c.r.x0)), iy0 = nn(Math.max(a.r.y0, c.r.y0));
        const ix1 = nn(Math.min(a.r.x1, c.r.x1)), iy1 = nn(Math.min(a.r.y1, c.r.y1));
        add('overlap', { a: a.name, b: c.name, area: area, inter: { x0: ix0, y0: iy0, x1: ix1, y1: iy1 }, ra: a.r, rb: c.r });
      }
    }
  }

  /* ---------- 2) 텍스트 잘림 · 가로 넘침 ---------- */
  const scanRoots = ['.topbar', '.dock', '#guidePill', '#m34CtxBar', '#hireHint', '#toast', '#alertStrip',
    '.inspect-panel', '.modal-bg.show', '.sheet-bg', '.m34-intro', '.m34-sheet-bg', '.m34-idea-bg',
    '#haDiagModal', '.m40-easy', '.m39-quick', '.m34-intro-card', '.m34-monthly', '.m34-idea'];
  const skipTags = { SCRIPT: 1, STYLE: 1, CANVAS: 1, SVG: 1, PATH: 1, INPUT: 1, TEXTAREA: 1, OPTION: 1, BR: 1, IMG: 1, HR: 1 };
  const seenEl = new Set();
  const cutIssues = [];
  function scanText(root) {
    if (!root || !isVis(root)) return;
    const all = [root].concat(Array.from(root.querySelectorAll('*')));
    for (const el of all) {
      if (seenEl.has(el)) continue;
      seenEl.add(el);
      if (skipTags[el.tagName]) continue;
      if (!isVis(el)) continue;
      let text = '';
      try { text = (el.textContent || '').replace(/\s+/g, ' ').trim(); } catch (e) { continue; }
      if (!text) continue;
      const cs = getComputedStyle(el);
      const sw = el.scrollWidth, cw = el.clientWidth, sh = el.scrollHeight, ch = el.clientHeight;
      const ox = cs.overflowX, oy = cs.overflowY;
      if (cw > 0 && sw > cw + 1 && (ox === 'hidden' || ox === 'clip' || ox === 'auto' || ox === 'scroll')) {
        cutIssues.push({ type: 'text_cut_x', el: nm(el), sw: sw, cw: cw, over: sw - cw, overflowX: ox, textOverflow: cs.textOverflow, whiteSpace: cs.whiteSpace, text: text.slice(0, 60) });
      }
      if (ch > 0 && sh > ch + 1 && (oy === 'hidden' || oy === 'clip')) {
        cutIssues.push({ type: 'text_cut_y', el: nm(el), sh: sh, ch: ch, over: sh - ch, overflowY: oy, text: text.slice(0, 60) });
      }
    }
  }
  for (const sel of scanRoots) {
    const list = document.querySelectorAll(sel);
    for (const el of list) scanText(el);
  }
  // 중복 제거 후 추가
  const cutSeen = new Set();
  for (const it of cutIssues) {
    const k = it.type + '|' + it.el + '|' + (it.text || '');
    if (cutSeen.has(k)) continue;
    cutSeen.add(k);
    add(it.type, it);
  }

  // 2-b) 페이지 · 주요 컨테이너 가로 넘침
  const de = document.documentElement;
  if (de.scrollWidth > vw + 1) add('overflow_x', { el: 'documentElement', sw: de.scrollWidth, cw: vw });
  if (document.body && document.body.scrollWidth > vw + 1) add('overflow_x', { el: 'body', sw: document.body.scrollWidth, cw: vw });
  for (const sel of ['.topbar', '.dock', '.toprow', '.toprow .stats', '.mode-tabs', '.tool-strip', '.m39-quick', '.m40-easy']) {
    const list = document.querySelectorAll(sel);
    for (const el of list) {
      if (!isVis(el)) continue;
      if (el.scrollWidth > el.clientWidth + 1) add('overflow_x', { el: nm(el), sw: el.scrollWidth, cw: el.clientWidth, over: el.scrollWidth - el.clientWidth });
    }
  }

  /* ---------- 3) 터치 미스 (가려짐 / 화면 밖) ---------- */
  const scope = topOverlay || document;
  const ctrlSel = 'button, .tool-card, .mode-btn, .chip, [role="button"], .m34-slot, .gp-btn, .gp-x';
  const ctrls = Array.from(scope.querySelectorAll(ctrlSel)).filter(isVis);
  if (scope === document) {
    // 오버레이가 없을 때는 오버레이 내부 버튼이 없으므로 그대로
  }
  let hitChecked = 0;
  const hitSeen = new Set();
  for (const el of ctrls) {
    const r = rectOf(el);
    if (r.w < 2 || r.h < 2) continue;
    // 클리핑 조상(스크롤/overflow hidden) 밖으로 나간 부분은 스크롤 대상이므로 건너뜀
    // (스크롤 불가능한 hidden 클리핑이면 hit_clipped 로 기록)
    let clipped = false;
    let anc = el.parentElement;
    while (anc && anc !== document.body && anc !== document.getElementById('viewport')) {
      const acs = getComputedStyle(anc);
      if (acs.overflowX !== 'visible' || acs.overflowY !== 'visible') {
        const ar = anc.getBoundingClientRect();
        if (r.x0 < ar.left - 0.5 || r.y0 < ar.top - 0.5 || r.x1 > ar.right + 0.5 || r.y1 > ar.bottom + 0.5) {
          const canScroll = (acs.overflowY === 'auto' || acs.overflowY === 'scroll' || acs.overflowX === 'auto' || acs.overflowX === 'scroll');
          if (!canScroll) add('hit_clipped', { el: nm(el), rect: r, by: nm(anc), overflow: acs.overflowX + '/' + acs.overflowY });
          clipped = true; break;
        }
      }
      anc = anc.parentElement;
    }
    if (clipped) continue;
    // 창 밖이면 이미 잘림 — 별도 기록
    if (r.x0 < -0.5 || r.y0 < -0.5 || r.x1 > vw + 0.5 || r.y1 > vh + 0.5) {
      add('hit_offscreen', { el: nm(el), rect: r });
      continue;
    }
    hitChecked++;
    const pts = [
      [r.x0 + r.w / 2, r.y0 + r.h / 2],
      [r.x0 + Math.min(6, r.w * 0.2), r.y0 + r.h / 2],
      [r.x1 - Math.min(6, r.w * 0.2), r.y0 + r.h / 2],
      [r.x0 + r.w / 2, r.y0 + Math.min(6, r.h * 0.2)],
      [r.x0 + r.w / 2, r.y1 - Math.min(6, r.h * 0.2)]
    ];
    for (const p of pts) {
      const px = Math.max(0, Math.min(vw - 1, p[0])), py = Math.max(0, Math.min(vh - 1, p[1]));
      const hit = document.elementFromPoint(px, py);
      if (!hit) {
        add('hit_blocked', { el: nm(el), rect: r, by: '(none)', pt: [nn(px), nn(py)] });
        break;
      }
      if (hit === el || el.contains(hit)) continue;
      const k = nm(el) + '|' + nm(hit);
      if (hitSeen.has(k)) continue;
      hitSeen.add(k);
      add('hit_blocked', { el: nm(el), rect: r, by: nm(hit), z: getComputedStyle(hit).zIndex, pt: [nn(px), nn(py)] });
      break;
    }
  }

  /* ---------- 4) 요약용 레이어 스냅샷 ---------- */
  const layerInfo = {};
  for (const L of layers) layerInfo[L.name] = L.r;
  return {
    issues: issues,
    layers: layerInfo,
    meta: { state: meta.state, viewport: meta.viewport, vw: vw, vh: vh, overlay: topOverlaySel, hitChecked: hitChecked, ctrlCount: ctrls.length }
  };
}
"""


# =============================================================================
# 상태 설정 JS (모두 UI 안에서 실제 게임 상태를 만든다)
# =============================================================================
ADD_SLOTS = "() => { __HA_M34__.createSlot('둘째 호텔'); __HA_M34__.createSlot('셋째 호텔'); __HA_M34__.showIntro(); }"
TRASH_OPEN = "() => { const sl = __HA_M34__.slots(); __HA_M34__.deleteSlot(sl[sl.length - 1].id); __HA_M34__.showIntro(); const t = document.getElementById('m35TrashToggle'); if (t) t.click(); }"
CLOSE_TRASH = "() => { const t = document.getElementById('m35TrashToggle'); if (t && t.getAttribute('data-open') === '1') t.click(); }"
OPEN_MONTHLY = "() => __HA_M34__.openMonthly()"
CLOSE_MONTHLY = "() => __HA_M34__.closeMonthly()"
OPEN_IDEA = "() => { const b = document.getElementById('m34IdeaBtn'); if (b) b.click(); }"
CLOSE_IDEA = "() => { const b = document.getElementById('m34IdeaClose'); if (b) b.click(); }"

FRESH_ENTER = """() => {
  const s = __HA_M34__.createSlot('M42 검증');
  __HA_M34__.enterGame();
  try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (eM49) {}
  const G = __HA.G; try { G.m38ui = { previewed: true }; } catch (e) {}
}"""

SET_EASY = "(on) => __HA_M40__.setEasy(!!on)"
TAB = "(m) => { const b = document.querySelector('.mode-btn[data-mode=\"' + m + '\"]'); if (b) b.click(); }"
TOOL = "(t) => { const b = document.querySelector('.tool-card[data-tool=\"' + t + '\"]'); if (b) b.click(); }"
CLOSE_MODAL = "() => { const b = document.getElementById('modalClose'); if (b) b.click(); }"
CLOSE_DIAG = "() => { const b = document.getElementById('haDiagClose'); if (b) b.click(); }"
SCROLL_MODAL_BOTTOM = "() => { const b = document.getElementById('modalBody'); if (b) b.scrollTop = b.scrollHeight; }"
SCROLL_SHEET_BOTTOM = "() => { const g = document.getElementById('itemSheetGrid'); if (g) g.scrollTop = g.scrollHeight; }"
GUIDE_GO = "() => { const b = document.getElementById('guideGo'); if (b) b.click(); }"

STEP2 = "() => { const G = __HA.G; G.stats.checkins = 1; __HA_M32__.updateGuidePill(); }"
STEP3 = "() => { __HA.paintZone('room', 6, 4, 8, 6); __HA_M32__.updateGuidePill(); }"
STEP4 = "() => { __HA.tryPlaceItem('bed_007', 6, 5, 0); __HA_M32__.updateGuidePill(); }"
STEP5 = "() => { __HA.tryPlaceItem('room_009', 8, 4, 0); __HA_M32__.updateGuidePill(); }"
STEP6 = "() => { const G = __HA.G; for (let i = 0; i < G.staff.length; i++) { if ((G.staff[i].gifts || 0) > 0 || (G.staff[i].nick || '').trim()) { G.staff[i].nick = ''; G.staff[i].gifts = 0; } } if (G.staff[0]) { G.staff[0].nick = '복숭아'; G.staff[0].gifts = 1; } __HA_M32__.updateGuidePill(); }"
TUT_DONE = "() => { const G = __HA.G; G.tutDone = true; __HA_M32__.updateGuidePill(); }"

GOAL_DIRTY = "() => { const G = __HA.G; G.instances[0].state = 'dirty'; __HA_M32__.updateGuidePill(); }"
GOAL_BROKEN = "() => { const G = __HA.G; G.instances[0].state = 'broken'; __HA_M32__.updateGuidePill(); }"
GOAL_INVALID_ZONE = "() => { const z = __HA.paintZone('room', 14, 2, 16, 4); __HA_M32__.updateGuidePill(); }"
GOAL_CLEAR = "() => { const G = __HA.G; for (const it of G.instances) { if (it.state === 'dirty' || it.state === 'broken') it.state = 'ready'; } for (const z of G.zones) { if (z.x1 === 14) { __HA.eraseZone(z.id); break; } } __HA_M32__.updateGuidePill(); }"

PICK_ZONE_TILE_JS = """() => {
  const G = __HA.G, v = window.__HA_VIEW3D__;
  let best = null, bestD = -1;
  for (const z of G.zones) {
    if (z.status !== 'valid') continue;
    for (const c of z.cells) {
      const x = c[0], y = c[1];
      if (__HA.itemAt(x, y)) continue;
      let md = 99;
      for (const st of G.staff || []) md = Math.min(md, Math.abs(st.x - (x + 0.5)) + Math.abs(st.y - (y + 0.5)));
      for (const g of G.guests || []) md = Math.min(md, Math.abs(g.x - (x + 0.5)) + Math.abs(g.y - (y + 0.5)));
      if (md > bestD) { bestD = md; best = { x: x, y: y, zid: z.id }; }
    }
  }
  if (best && v && v.centerOnTile) v.centerOnTile(best.x + 0.5, best.y + 0.5);
  return best;
}"""

PICK_INST_TILE_JS = """() => {
  const G = __HA.G, v = window.__HA_VIEW3D__;
  let best = null, bestD = -1;
  for (const it of G.instances) {
    let md = 99;
    for (const st of G.staff || []) md = Math.min(md, Math.abs(st.x - (it.x + 0.5)) + Math.abs(st.y - (it.y + 0.5)));
    for (const g of G.guests || []) md = Math.min(md, Math.abs(g.x - (it.x + 0.5)) + Math.abs(g.y - (it.y + 0.5)));
    if (md > bestD) { bestD = md; best = { x: it.x, y: it.y, uid: it.uid }; }
  }
  if (best && v && v.centerOnTile) v.centerOnTile(best.x + 0.5, best.y + 0.5);
  return best;
}"""

CLOSE_ANY_MODAL_JS = "() => { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const c=document.getElementById('modalClose'); if (c) c.click(); return true; } return false; }"

ALERTS_MULTI_JS = r"""() => {
  const G = __HA.G;
  for (let i = 0; i < G.instances.length; i++) {
    if (i === 0) G.instances[i].state = 'broken';
    else if (i === 1) G.instances[i].state = 'dirty';
  }
  __HA_M32__.updateGuidePill();
  return document.getElementById('alertStrip').innerText.replace(/\n/g, ' | ');
}"""

AUTOWALL_TOAST = "() => { const b = document.querySelector('.tool-card[data-tool=\"autowall\"]'); if (b) b.click(); }"
TUT_SKIP_RESET = "() => { __HA.newGoshiwonGame(); try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (eM49) {} __HA_M32__.updateGuidePill(); }"
GUIDE_CLOSE_CLICK = "() => { const b = document.getElementById('guideClose'); if (b) b.click(); }"
GOAL_LAST_CLEAR_ALERTS = """() => {
  const G = __HA.G;
  for (const it of G.instances) { if (it.state === 'dirty' || it.state === 'broken') it.state = 'ready'; }
  __HA_M32__.updateGuidePill();
}"""

SELECT_LOBBY_JS = """() => {
  const G = __HA.G; const v = window.__HA_VIEW3D__; if (!v) return 'no view3d';
  if (v.centerOnTile) v.centerOnTile(7.5, 12);
  return true;
}"""

FIRE_BUILDERS_PENDING = """() => {
  const G = __HA.G;
  for (const s of G.staff.slice()) { if (s.role === 'builder') { try { __HA.fireStaff(s.id); } catch (e) {} } }
  const r = __HA.tryPlaceItem('bed_001', 15, 12, 0);
  return { builders: G.staff.filter(s => s.role === 'builder').length, placed: !!r };
}"""

CONFIRM_EMPTY = "() => { const b = document.getElementById('emptyYes'); if (b) b.click(); }"
SET_STAGE3 = "() => { const G = __HA.G; G.goals.completed = 2; __HA_M32__.updateGuidePill(); }"
OPEN_STAFF_CARD = "() => { const G = __HA.G; if (G.staff[0]) __HA_M34__.openStaffCard(G.staff[0].id); }"


def click_tile(pg, tx, ty, tries=14):
    for _ in range(tries):
        ok = pg.evaluate(
            "([tx,ty]) => { const v=window.__HA_VIEW3D__; const p=v.project(tx+0.5,0,ty+0.5); const b=v.screenToTile(p.x,p.y);"
            " return !!(b && b.x===tx && b.y===ty); }", [tx, ty])
        if ok:
            xy = pg.evaluate(
                "([tx,ty]) => { const vp=document.getElementById('viewport').getBoundingClientRect();"
                " const p=window.__HA_VIEW3D__.project(tx+0.5,0,ty+0.5); return [vp.left+p.x, vp.top+p.y]; }", [tx, ty])
            pg.mouse.click(xy[0], xy[1])
            pg.wait_for_timeout(300)
            return True
        pg.wait_for_timeout(120)
    return False


def run_viewport(b, vpname, W, H, URL, issues, states, errors, shots_wanted):
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    ctx_errs = []
    pg.on('console', lambda m: ctx_errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: ctx_errs.append('pageerror:' + str(e)[:400]))

    def S(name, js=None, wait=280, shot=None, arg=None):
        try:
            if js is not None:
                if arg is not None:
                    pg.evaluate(js, arg)
                else:
                    pg.evaluate(js)
            if wait:
                pg.wait_for_timeout(wait)
            res = pg.evaluate(AUDIT_JS, {'state': name, 'viewport': vpname})
            for it in res['issues']:
                it['state'] = name
                it['viewport'] = vpname
                issues.append(it)
            states.append({'state': name, 'viewport': vpname, 'vw': W, 'vh': H, 'layers': res.get('layers'), 'meta': res.get('meta')})
            if shot:
                p = os.path.join(SHOTS, shot)
                pg.screenshot(path=p)
                shots_wanted.append({'viewport': vpname, 'state': name, 'path': p})
        except Exception as e:  # 상태 하나가 실패해도 전체 감사는 계속
            errors.append({'viewport': vpname, 'state': name, 'error': str(e)[:300]})

    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1500)

    # ---------------- 인트로 ----------------
    S('intro_1slot', wait=100)
    S('intro_3slots', ADD_SLOTS, wait=300)
    S('intro_trash_open', TRASH_OPEN, wait=300)
    pg.evaluate(CLOSE_TRASH)
    S('intro_monthly', OPEN_MONTHLY, wait=300)
    pg.evaluate(CLOSE_MONTHLY)
    pg.wait_for_timeout(120)
    S('intro_idea', OPEN_IDEA, wait=250)
    pg.evaluate(CLOSE_IDEA)
    pg.wait_for_timeout(120)

    # ---------------- 고시원 새 게임 · 튜토리얼 1/6 ----------------
    pg.evaluate(FRESH_ENTER)
    pg.wait_for_timeout(180)
    S('tut1_easy_welcome_toast', wait=120)
    pg.wait_for_timeout(2200)   # 환영 토스트 사라질 때까지
    S('tut1_easy', wait=100)
    S('tut1_easy_toast_step', GUIDE_GO, wait=260)
    pg.wait_for_timeout(1900)

    # 자유 건축 5탭 (튜토리얼 1/6)
    S('tut1_free_build', SET_EASY, arg=False, wait=350)
    S('tut1_free_zone', TAB, arg='zone', wait=250)
    S('tut1_free_item', TAB, arg='item', wait=250)
    # 전체 가구 시트
    S('sheet_items_top', TOOL, arg='itemsheet', wait=320)
    S('sheet_items_bottom', SCROLL_SHEET_BOTTOM, wait=260)
    pg.evaluate("() => { const b = document.getElementById('itemSheetClose'); if (b) b.click(); }")
    pg.wait_for_timeout(180)
    S('tut1_free_staff', TAB, arg='staff', wait=250)
    # 구인광고 30종
    S('modal_recruit_top', TOOL, arg='staff:recruit', wait=350)
    S('modal_recruit_bottom', SCROLL_MODAL_BOTTOM, wait=260)
    pg.evaluate(CLOSE_MODAL); pg.wait_for_timeout(180)
    # FA 시장
    S('modal_fa_top', TOOL, arg='staff:fa', wait=350)
    S('modal_fa_bottom', SCROLL_MODAL_BOTTOM, wait=260)
    pg.evaluate(CLOSE_MODAL); pg.wait_for_timeout(180)
    # 운영 탭 + 모달 전수
    S('tut1_free_ops', TAB, arg='ops', wait=250)
    for tool, nmstate in [('ops:daily', 'modal_daily'), ('ops:reviews', 'modal_reviews'), ('ops:goals', 'modal_goals'),
                          ('ops:rep', 'modal_rep'), ('ops:stafflist', 'modal_stafflist'), ('ops:branch', 'modal_branch_top')]:
        pg.evaluate(TOOL, tool)
        pg.wait_for_timeout(330)
        S(nmstate, wait=120)
        if tool == 'ops:branch':
            S('modal_branch_bottom', SCROLL_MODAL_BOTTOM, wait=250)
        pg.evaluate(CLOSE_MODAL)
        pg.wait_for_timeout(160)
    pg.evaluate(TOOL, 'ops:diag'); pg.wait_for_timeout(300)
    S('modal_diag', wait=120)
    pg.evaluate(CLOSE_DIAG); pg.wait_for_timeout(160)
    pg.evaluate(TOOL, 'ops:reset'); pg.wait_for_timeout(300)
    S('modal_goshiwon_confirm', wait=120)
    pg.evaluate(CLOSE_MODAL); pg.wait_for_timeout(160)
    pg.evaluate(TOOL, 'ops:empty'); pg.wait_for_timeout(300)
    S('modal_empty_confirm', wait=120)
    pg.evaluate(CLOSE_MODAL); pg.wait_for_timeout(160)
    pg.evaluate(TOOL, 'ops:save'); pg.wait_for_timeout(260)
    S('ops_save_toast', wait=100)
    pg.wait_for_timeout(1900)

    # ---------------- 튜토리얼 2/6 (동명님 스크린샷 그 상태) ----------------
    pg.evaluate(STEP2); pg.wait_for_timeout(250)
    S('tut2_easy', SET_EASY, arg=True, wait=320)
    if vpname == 'mini':
        S('tut2_easy_shot', wait=100, shot=shots_wanted_map.get('m42_easy_384x369.png'))
    S('tut2_free_zone', SET_EASY, arg=False, wait=200)
    pg.evaluate(TAB, 'zone')
    S('tut2_free_zone_settle', wait=320, shot=shots_wanted_map.get(('m42_zone_fixed.png' if vpname == 'full' else 'm42_zone_fixed_384x369.png')))
    S('tut2_free_zone_toast', GUIDE_GO, wait=260)
    pg.wait_for_timeout(1900)
    S('tut2_free_build', TAB, arg='build', wait=250)
    S('tut2_free_item', TAB, arg='item', wait=250)
    S('tut2_free_staff', TAB, arg='staff', wait=250)
    S('tut2_free_ops', TAB, arg='ops', wait=250)

    # ---------------- 튜토리얼 3~6단계 메시지 (긴 문구 포함) ----------------
    S('tut3_easy', STEP3, wait=380)
    pg.evaluate(SET_EASY, True); pg.wait_for_timeout(250)
    S('tut3_easy_ready', wait=120)
    pg.evaluate(SET_EASY, False); pg.evaluate(TAB, 'zone'); pg.wait_for_timeout(250)
    S('tut3_free_zone', wait=120)

    pg.evaluate(STEP4); pg.wait_for_timeout(250)
    S('tut4_free_zone', wait=120)
    pg.evaluate(SET_EASY, True); pg.wait_for_timeout(250)
    S('tut4_easy', wait=120)

    pg.evaluate(STEP5); pg.wait_for_timeout(250)
    S('tut5_easy', wait=120)
    pg.evaluate(SET_EASY, False); pg.evaluate(TAB, 'zone'); pg.wait_for_timeout(250)
    S('tut5_free_zone', wait=120)

    pg.evaluate(STEP6); pg.wait_for_timeout(250)
    S('tut6_free_zone', wait=120)
    pg.evaluate(SET_EASY, True); pg.wait_for_timeout(250)
    S('tut6_easy', wait=120)

    # ---------------- 튜토리얼 종료 → 다음 목표 카드 ----------------
    pg.evaluate(TUT_DONE); pg.wait_for_timeout(280)
    S('goal_easy', wait=120)
    pg.evaluate(SET_EASY, False); pg.evaluate(TAB, 'zone'); pg.wait_for_timeout(250)
    S('goal_free_zone', wait=120)

    # 목표 메시지 변형
    pg.evaluate(SET_EASY, True); pg.wait_for_timeout(200)
    S('goal_dirty_easy', GOAL_DIRTY, wait=280)
    S('goal_broken_easy', GOAL_BROKEN, wait=280)
    S('goal_invalidzone_easy', GOAL_INVALID_ZONE, wait=320)
    pg.evaluate(SET_EASY, False); pg.evaluate(TAB, 'zone'); pg.wait_for_timeout(220)
    S('goal_invalidzone_free_zone', wait=120)
    # 알림 스트립 + 토스트 동시
    S('goal_alerts_toast', GUIDE_GO, wait=240)
    pg.wait_for_timeout(1900)
    pg.evaluate(GOAL_CLEAR); pg.wait_for_timeout(260)
    # 알림 여러 개(고장+청소대기+미완성) → 알림 스트립 2줄 + 토스트 + 다음 목표 카드
    pg.evaluate(SET_EASY, True); pg.wait_for_timeout(220)
    pg.evaluate(ALERTS_MULTI_JS); pg.wait_for_timeout(280)
    S('alerts_many_easy', wait=120)
    pg.evaluate(SET_EASY, False); pg.evaluate(TAB, 'zone'); pg.wait_for_timeout(280)
    S('alerts_many_free_zone', GUIDE_GO, wait=240)
    pg.wait_for_timeout(1900)
    pg.evaluate(GOAL_LAST_CLEAR_ALERTS); pg.wait_for_timeout(260)

    # ---------------- 점검 패널 · 컨텍스트 바 (선택) ----------------
    pg.evaluate(SET_EASY, False)
    pg.evaluate(TAB, 'build'); pg.wait_for_timeout(220)
    pg.evaluate(TOOL, 'pan'); pg.wait_for_timeout(150)
    # 직원·손님과 멀리 떨어진 구역 타일을 골라 탭 (직원 근처를 탭하면 직원 카드 모달이 뜸)
    got_zone = False
    for _attempt in range(5):
        cand = pg.evaluate(PICK_ZONE_TILE_JS)
        if not cand:
            break
        pg.wait_for_timeout(700)
        click_tile(pg, cand['x'], cand['y'])
        if pg.evaluate(CLOSE_ANY_MODAL_JS):
            pg.wait_for_timeout(150)
            continue
        got_zone = True
        break
    S('sel_zone_panel', wait=220)
    pg.evaluate("() => { const c = document.getElementById('inspectClose'); if (c) c.click(); }"); pg.wait_for_timeout(150)
    # 가구 선택
    got_inst = False
    for _attempt in range(5):
        cand = pg.evaluate(PICK_INST_TILE_JS)
        if not cand:
            break
        pg.wait_for_timeout(700)
        click_tile(pg, cand['x'], cand['y'])
        if pg.evaluate(CLOSE_ANY_MODAL_JS):
            pg.wait_for_timeout(150)
            continue
        got_inst = True
        break
    S('sel_inst_panel', wait=220)
    pg.evaluate("() => { const c = document.getElementById('inspectClose'); if (c) c.click(); }"); pg.wait_for_timeout(150)

    # ---------------- 직원 카드 모달 ----------------
    S('modal_staffcard_top', OPEN_STAFF_CARD, wait=330)
    S('modal_staffcard_bottom', SCROLL_MODAL_BOTTOM, wait=240)
    pg.evaluate(CLOSE_MODAL); pg.wait_for_timeout(160)

    # ---------------- 인부 없음 힌트 ----------------
    pg.evaluate(FIRE_BUILDERS_PENDING); pg.wait_for_timeout(500)
    S('hirehint_free_build', wait=120)
    pg.evaluate(SET_EASY, True); pg.wait_for_timeout(350)
    S('hirehint_easy', wait=120)

    # ---------------- 쉬운 모드 3단계 바 (시설·리뷰·FA·지점 칩) ----------------
    pg.evaluate(SET_STAGE3); pg.wait_for_timeout(350)
    S('easy_stage3', wait=150)
    # 쉬운 모드 버튼 → 모달 전수 (직원 · 새 시설 · 리뷰 · FA · 지점)
    for m40act, nmstate in [('staff', 'easy_staff_modal'), ('fac', 'easy_fac_modal'), ('rev', 'easy_rev_modal'),
                            ('fa', 'easy_fa_modal'), ('branch', 'easy_branch_modal')]:
        try:
            pg.evaluate("(a) => { const b = document.querySelector('[data-m40=\"' + a + '\"]'); if (b) b.click(); }", m40act)
            pg.wait_for_timeout(380)
            S(nmstate, wait=120)
            pg.evaluate(CLOSE_MODAL)
            pg.wait_for_timeout(160)
        except Exception as e:
            errors.append({'viewport': vpname, 'state': nmstate, 'error': str(e)[:200]})
    # 오프라인 방치 수익 팝업
    try:
        pg.evaluate("() => { __HA_M40__.prepareOffline(7200); __HA_M40__.showOffline(); }")
        pg.wait_for_timeout(420)
        S('easy_offline_modal', wait=120)
        pg.evaluate("() => { const b = document.querySelector('.m40-off-later'); if (b) b.click(); }")
        pg.wait_for_timeout(180)
        pg.evaluate(CLOSE_MODAL)
        pg.wait_for_timeout(160)
    except Exception as e:
        errors.append({'viewport': vpname, 'state': 'easy_offline_modal', 'error': str(e)[:200]})

    # ---------------- 자유 건축 긴 토스트 (자동벽 ON 안내) ----------------
    pg.evaluate(SET_EASY, False); pg.wait_for_timeout(200)
    pg.evaluate(TAB, 'build'); pg.wait_for_timeout(220)
    S('toast_long_autowall', AUTOWALL_TOAST, wait=240)
    pg.wait_for_timeout(1900)
    pg.evaluate(AUTOWALL_TOAST); pg.wait_for_timeout(200)   # 자동벽 OFF 복귀

    # ---------------- 빈 부지 새 게임 ----------------
    pg.evaluate(SET_EASY, False); pg.evaluate(TAB, 'ops'); pg.wait_for_timeout(250)
    pg.evaluate(TOOL, 'ops:empty'); pg.wait_for_timeout(320)
    pg.evaluate(CONFIRM_EMPTY); pg.wait_for_timeout(500)
    S('empty_free_build', wait=120)
    pg.evaluate(TAB, 'zone'); pg.wait_for_timeout(250)
    S('empty_free_zone', wait=120)
    pg.evaluate(SET_EASY, True); pg.wait_for_timeout(350)
    S('empty_easy', wait=120)

    # ---------------- 튜토리얼 건너뛰기 긴 토스트 (마지막 상태) ----------------
    pg.evaluate(TUT_SKIP_RESET); pg.wait_for_timeout(400)
    S('tut_skip_long_toast', GUIDE_CLOSE_CLICK, wait=260)
    pg.wait_for_timeout(1900)

    errors.extend({'viewport': vpname, 'state': 'console', 'error': e} for e in ctx_errs)
    ctx.close()


def run_height_sweep(b, URL, issues, states, errors, shots_wanted):
    """실기기 중간 높이(384×369~824 사이) 스윕 — 같은 상태를 높이만 바꿔 가며 재검사."""
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1400)
    pg.evaluate("() => { __HA_M34__.createSlot('M42 스윕'); __HA_M34__.enterGame(); try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (eM49) {} const G=__HA.G; G.m38ui={previewed:true}; G.stats.checkins=1; }")
    pg.wait_for_timeout(400)
    pg.evaluate(SET_EASY, False)
    pg.evaluate(TAB, 'zone'); pg.wait_for_timeout(300)
    for h in [824, 760, 700, 660, 620, 580, 540, 500, 460, 420, 390, 369]:
        pg.set_viewport_size({"width": 384, "height": h})
        pg.wait_for_timeout(420)
        # 1) 구역 탭 + 자유 건축 + 튜토리얼 2/6
        pg.evaluate(TAB, 'zone'); pg.wait_for_timeout(80)
        res = pg.evaluate(AUDIT_JS, {'state': 'sweep_zone_%d' % h, 'viewport': 'sweep'})
        for it in res['issues']:
            it['state'] = 'sweep_zone_%d' % h; it['viewport'] = 'sweep'
            issues.append(it)
        states.append({'state': 'sweep_zone_%d' % h, 'viewport': 'sweep', 'vw': 384, 'vh': h, 'layers': res.get('layers'), 'meta': res.get('meta')})
        # 2) 쉬운 모드 (탭 숨김) — 같은 높이
        pg.evaluate(SET_EASY, True); pg.wait_for_timeout(260)
        res2 = pg.evaluate(AUDIT_JS, {'state': 'sweep_easy_%d' % h, 'viewport': 'sweep'})
        for it in res2['issues']:
            it['state'] = 'sweep_easy_%d' % h; it['viewport'] = 'sweep'
            issues.append(it)
        states.append({'state': 'sweep_easy_%d' % h, 'viewport': 'sweep', 'vw': 384, 'vh': h, 'layers': res2.get('layers'), 'meta': res2.get('meta')})
        pg.evaluate(SET_EASY, False); pg.wait_for_timeout(80)
    ctx.close()


shots_wanted_map = {}


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'

    shots_wanted_map.update({
        'm42_zone_fixed.png': 'm42_zone_fixed.png',
        'm42_zone_fixed_384x369.png': 'm42_zone_fixed_384x369.png',
        'm42_easy_384x369.png': 'm42_easy_384x369.png',
    })

    issues = []
    states = []
    errors = []
    shots = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        for vpname, W, H in [('full', 384, 824), ('mini', 384, 369)]:
            run_viewport(b, vpname, W, H, URL, issues, states, errors, shots)
        try:
            run_height_sweep(b, URL, issues, states, errors, shots)
        except Exception as e:
            errors.append({'viewport': 'sweep', 'state': 'sweep', 'error': str(e)[:300]})
        b.close()

    # ---------- 요약 ----------
    by_type = Counter(it['type'] for it in issues)
    # 상태×유형 그룹
    grouped = defaultdict(list)
    for it in issues:
        key = (it['viewport'], it['state'], it['type'])
        grouped[key].append(it)
    state_index = {(s['viewport'], s['state']): s for s in states}

    report = {
        'build': None,
        'viewports': ['384x824', '384x369'],
        'state_count': len(states),
        'issue_count': len(issues),
        'by_type': dict(by_type),
        'grouped': [
            {'viewport': k[0], 'state': k[1], 'type': k[2], 'count': len(v), 'items': v}
            for k, v in sorted(grouped.items())
        ],
        'issues': issues,
        'states': states,
        'errors': errors,
        'screenshots': shots,
    }
    out = Path(DATA) / 'm42_overlap_report.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1).encode('utf-8', 'replace').decode('utf-8'), encoding='utf-8')

    print('states:', len(states), 'issues:', len(issues))
    print('by_type:', dict(by_type))
    print('errors:', len(errors))
    for e in errors[:20]:
        print('  ERR', e)
    print('\n--- grouped issues ---')
    for g in report['grouped']:
        print(f"[{g['viewport']}] {g['state']} · {g['type']} x{g['count']}")
        for it in g['items'][:4]:
            if it['type'] == 'overlap':
                print(f"    {it['a']} x {it['b']} area={it['area']} inter={it['inter']}")
            elif it['type'] == 'hit_blocked':
                print(f"    {it['el']} <- by {it['by']} pt={it['pt']}")
            elif it['type'] == 'outside_viewport':
                print(f"    {it['el']} cut={it['cut']} rect={it['rect']}")
            elif it['type'] in ('text_cut_x', 'text_cut_y'):
                print(f"    {it['el']} over={it.get('over')} text={it.get('text','')[:40]!r}")
            else:
                print(f"    {json.dumps(it, ensure_ascii=False)[:220]}")
    print('\nreport ->', out)
    return 0 if not issues else 1


if __name__ == '__main__':
    sys.exit(main())
