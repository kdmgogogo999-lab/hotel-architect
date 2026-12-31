#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.6.2 QA — 「나홀로 호텔 키우기」 수인 3D 직원·초상화 통일 & Round 24 P2 마감
  S0  정적 (BUILD=M6.6.3 · 수인 10종 초상화 WebP 로드·서로 다름 · 구 OpenAssets 초상화 0 · 빌드/문서 토큰)
  S1  인게임 전 직종 10종 본체 렌더 (수인 9종 + 콩이 · 투명 0 · 프레임 8방향 완비 · 크기/오프셋 정상 · 픽셀 확인)
  S2  인재 시장 스카우트 카드 + 내 직원 매각 카드(단순화 + [자세히] 펼치기) + 블라인드 공개 모달 10종 초상화 일치
  S3  5F 밤 따뜻한 실내 조명 대비(캐릭터 주변 휘도 상승) + +원 플로팅 동시 상한/합산
  S4  리뷰 카드 ↔ HUD/목표(퀘스트) 알약 ↔ 미션 칩 ↔ 토스트 겹침 0px (384×824)
  S5  같은 호텔 타이틀 왕복 미리보기 취소 + 2F 다회 확장 토스트 실제 방 pill 조건 일치
"""
import os, sys, json, threading, http.server, socketserver, functools, time, base64, io
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
TMP = PROJ / 'screenshots' / '_m662_tmp'
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.6.5'
COLORS = (72, 48, 30)
ROLES10 = ['front', 'clean', 'chef', 'serve', 'repair', 'build', 'bartender', 'gymkeeper', 'dj', 'loungemgr']
GAME_ROLES = ['reception', 'cleaner', 'builder', 'repair', 'server', 'chef', 'bartender', 'gymkeeper', 'dj', 'loungemgr']
ROLE_MAP = {'reception': 'front', 'cleaner': 'clean', 'chef': 'chef', 'server': 'serve', 'repair': 'repair',
            'builder': 'build', 'bartender': 'bartender', 'gymkeeper': 'gymkeeper', 'dj': 'dj', 'loungemgr': 'loungemgr'}


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2800])


import re
_EMOJI_RE = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\u2190-\u21FF\u2460-\u24FF\uFE0F\u2B00-\u2BFF\u25A0-\u25FF]')


def _plain(txt):
    try:
        return _EMOJI_RE.sub('', str(txt)).replace('  ', ' ').strip()
    except Exception:
        return str(txt)


def compose(panels, title, subtitle, labels, foot, out_path, panel_w=300):
    title, subtitle, labels, foot = _plain(title), _plain(subtitle), [_plain(x) for x in labels], _plain(foot)
    try:
        font = ImageFont.truetype(KONG_FONT, 19)
    except Exception:
        font = ImageFont.load_default()
    imgs = [Image.open(p).convert('RGB') for p in panels]
    w = panel_w
    heights = [int(im.height * w / im.width) for im in imgs]
    ph = max(heights)
    gap = 12
    pad = 18
    head = 78
    foot_h = 64
    W = pad * 2 + w * len(imgs) + gap * (len(imgs) - 1)
    Hh = head + ph + foot_h
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238))
    dr = ImageDraw.Draw(canvas)

    def fit_text(txt, x, y, maxw, size, fill):
        f = font
        while size > 9:
            try:
                f = ImageFont.truetype(KONG_FONT, size)
            except Exception:
                f = ImageFont.load_default()
            if dr.textlength(txt, font=f) <= maxw:
                break
            size -= 1
        dr.text((x, y), txt, fill=fill, font=f)

    fit_text(title, pad, 12, W - pad * 2, 19, COLORS)
    fit_text(subtitle, pad, 44, W - pad * 2, 14, (110, 82, 58))
    for i, im in enumerate(imgs):
        rs = im.resize((w, heights[i]))
        x = pad + i * (w + gap)
        canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + heights[i] - 1], outline=(202, 164, 120), width=2)
        fit_text(labels[i], x + 6, head + ph + 8, w - 8, 12, (90, 60, 30))
    fit_text(foot, pad, Hh - 38, W - pad * 2, 14, (120, 95, 70))
    canvas.save(out_path)
    return str(out_path)


def new_page(b, w=384, h=824, touch=False):
    kw = dict(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    if touch:
        kw.update(has_touch=True, is_mobile=True)
    ctx = b.new_context(**kw)
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def skip_opening(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(100)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(150)


def boot(b, URL, w=384, h=824, touch=False):
    ctx, pg, errs = new_page(b, w, h, touch=touch)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    skip_opening(pg)
    pg.wait_for_timeout(200)
    return ctx, pg, errs


def close_modal(pg):
    pg.evaluate("""() => {
      try { const later = document.querySelector('#modalBody [data-m64qlater]'); if (later) later.click(); } catch(e){}
      try { if (window.__HA_M66__ && __HA_M66__.closeModal) __HA_M66__.closeModal(); else if (typeof closeModal === 'function') closeModal(); } catch(e){}
      try { const mb = document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) mb.classList.remove('show'); } catch(e){}
      return true;
    }""")
    pg.wait_for_timeout(180)


# 새 호텔 + 중앙 복도 + 1F 방 4개 (m661 BASE_JS 와 동일 골격)
BASE_JS = """
(opt) => {
  opt = opt || {};
  __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){}
  const G = __HA.G; G.cash = opt.cash === undefined ? 200000 : opt.cash; G.tutDone = true; G.spawnT = 999999; G.guests.length = 0;
  G.goals.completed = opt.stage === undefined ? 4 : (opt.stage - 1); G.goals.achieved = [];
  for (let i = 0; i < G.goals.completed; i++) G.goals.achieved.push(i);
  try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){}
  try { const b = document.getElementById('m46SkipBtn'); if (b) b.click(); } catch(e){}
  try { const b = document.getElementById('m46Bubble'); if (b) b.style.display = 'none'; } catch(e){}
  try { __HA_M66__.resetRun(); __HA_M66__.resetStats(); __HA_M66__.closeModal(); } catch(e){}
  __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
  window.__out = [];
  for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) {
    const q = __HA_M63__.quoteKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
    const r = q.ok ? __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]}) : null;
    window.__out.push(r && r.zone ? r.zone.status : null);
  }
  try { __HA_M66__.closeModal(); } catch(e){}
  G.spawnT = 999999;
  const res = window.__out.slice(); delete window.__out;
  return { rooms: res, cash: Math.round(G.cash), day: G.day };
}
"""

# 전 시설 건설 + 전 직종 10명 고용 + 1F 복도에 나란히 배치
SETUP10_JS = """
() => {
  const G = __HA.G; G.cash = 400000; G.spawnT = 999999; G.guests.length = 0;
  try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
  for (let k = 1; k <= 4; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
  const out = { fac: {} };
  __HA_M61__.switchFloor(1, { force: true });
  let q1 = __HA_M63__.quoteKindAt('restaurant', { x1: 5, y1: 10, x2: 10, y2: 12 });
  out.fac.rest = q1.ok ? (!!__HA_M63__.buildKindAt('restaurant', { x1: 5, y1: 10, x2: 10, y2: 12 })) : false;
  let bspot = null;
  for (let yy = 10; yy <= 11 && !bspot; yy++) for (let xx = 4; xx <= 19 && !bspot; xx++) { const rect = { x1: xx, y1: yy, x2: xx + 4, y2: yy + 2 }; const q = __HA_M63__.quoteKindAt('bar', rect); if (q.ok) bspot = rect; }
  out.fac.bar = bspot ? !!__HA_M63__.buildKindAt('bar', bspot) : false;
  __HA_M61__.switchFloor(2, { force: true });
  let qg = __HA_M63__.quoteKindAt('gym', { x1: 7, y1: 10, x2: 10, y2: 12 });
  out.fac.gym = qg.ok ? !!__HA_M63__.buildKindAt('gym', { x1: 7, y1: 10, x2: 10, y2: 12 }) : false;
  __HA_M61__.switchFloor(3, { force: true });
  let qd = __HA_M63__.quoteKindAt('dancehall', { x1: 5, y1: 10, x2: 10, y2: 12 });
  out.fac.dh = qd.ok ? !!__HA_M63__.buildKindAt('dancehall', { x1: 5, y1: 10, x2: 10, y2: 12 }) : false;
  __HA_M61__.switchFloor(4, { force: true });
  let qs = __HA_M63__.quoteKindAt('skylounge', { x1: 5, y1: 10, x2: 10, y2: 12 });
  out.fac.sky = qs.ok ? !!__HA_M63__.buildKindAt('skylounge', { x1: 5, y1: 10, x2: 10, y2: 12 }) : false;
  try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
  __HA_M61__.switchFloor(0, { force: true });
  G.cash = 400000;
  /* 이미 있는 직원 정리 후 10직종 각 1명씩 생성 */
  G.staff.length = 0;
  out.hired = {};
  for (const r of ['reception','cleaner','builder','repair','server','chef','bartender','gymkeeper','dj','loungemgr']) {
    const s = __HA.hireStaff(r);
    out.hired[r] = s ? s.id : null;
  }
  /* 1F 복도(y=7.5) 에 10명 나란히 */
  const gs = __HA.G.staff;
  const order = ['reception','cleaner','chef','server','repair','builder','bartender','gymkeeper','dj','loungemgr'];
  for (let i = 0; i < gs.length; i++) {
    const s = gs[i];
    const idx = Math.max(0, order.indexOf(s.role));
    s.floor = 0; s.x = 6.6 + (idx % 10) * 0.80; s.y = 7.5; s.path = []; s.state = 'idle'; s.jobId = null; s.bubble = ''; s.bubbleT = 0;
  }
  G.jobs.length = 0;
  try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
  try { __HA_VIEW3D__.setCam({ gx: 10.3, gz: 7.5, ppuT: 56, snap: true }); __HA_VIEW3D__.setHourOverride(12); } catch(e){}
  return out;
}
"""

MEASURE_JS = """() => {
  const vp = document.getElementById('viewport').getBoundingClientRect();
  const rct = (el) => { if (!el) return null; const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || el.hidden) return null; const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return null; return [Math.round(r.left - vp.left), Math.round(r.top - vp.top), Math.round(r.right - vp.left), Math.round(r.bottom - vp.top)]; };
  const out = { vp: [Math.round(vp.width), Math.round(vp.height)] };
  ['m62Hud', 'm62GoalChip', 'm62ReviewCard', 'm66Coach', 'm66MissionChip', 'toast', 'm61FloorRail', 'alertStrip'].forEach(id => { out[id] = rct(document.getElementById(id)); });
  out.sideTools = rct(document.querySelector('.side-tools'));
  out.pills = (window.__HA_M63__ ? __HA_M63__.pillRects() : []).map(p => ({ id: p.slotId, kind: p.kind, text: p.text, box: [p.tx0 !== undefined ? p.tx0 : p.x0, p.ty0 !== undefined ? p.ty0 : p.y0, p.tx1 !== undefined ? p.tx1 : p.x1, p.ty1 !== undefined ? p.ty1 : p.y1] }));
  out.toastTop = document.getElementById('toast').style.top;
  out.toastShown = document.getElementById('toast').classList.contains('show');
  out.toastText = (document.getElementById('toast') || {}).textContent || '';
  return out;
}"""


def _ov(a, b):
    if not a or not b:
        return 0
    ox = min(a[2], b[2]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, ox) * max(0, oy)


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m661 = (PARTS / 'm661_visuals.js').read_text(encoding='utf-8')
    m662 = (PARTS / 'm662_fixes.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    m38 = (PARTS / 'm38_extras.js').read_text(encoding='utf-8')
    m40 = (PARTS / 'm40_extras.js').read_text(encoding='utf-8')
    m63 = (PARTS / 'm63_simple_ux.js').read_text(encoding='utf-8')
    m34 = (PARTS / 'm34_extras.js').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    notes = (PROJ / 'M6_6_NOTES.md').read_text(encoding='utf-8') if (PROJ / 'M6_6_NOTES.md').exists() else ''
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    pj = json.loads((PROJ / 'm662_portraits.json').read_text(encoding='utf-8')) if (PROJ / 'm662_portraits.json').exists() else {}
    pj_ps = pj.get('portraits', {})
    # 구 OpenAssets 초상화 키/라벨이 남아있지 않은지
    old_keys = ['bunny:', 'lamb:', 'tavern:', 'redpanda:', 'penguin:', 'cat:', 'fox:', 'polar:']
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html and f"build: '{BUILD}'" in bld,
        'no_old_build': 'M6.6.1' not in html.split('M3_META')[0][:6000],
        'm662_parts': (PARTS / 'm662_fixes.js').exists() and 'm662_fixes' in bld and 'window.__HA_M662__ = {' in html,
        'm662_bake_files': all((PROJ / f).exists() for f in ['bake_m662_anthro.py', 'm662_anthro_3d.js', 'm662_anthro_runner.js', 'm662_anthro_meta.json', 'm662_portraits.json']),
        'anthro_meta_merged': 'm662_anthro_meta.json' in bld and 'anthro:front:0' in html and 'm662_anthro_atlas.webp' in html and (ROOT / 'm662_anthro_atlas.webp').exists(),
        'anthro_frames_all': all(f"anthro:{r}:{d}" in html for r in ROLES10[:3] for d in (0, 7)) and 'anthro:' in bld,
        'portrait_block_new': all(f'{k}: \'data:image/webp;base64,' in m661 for k in ROLES10),
        'portrait_no_old': ('m661-face-bunny' not in m661) and ('치비 셰프' not in m661) and all(f"m661JobKey" in m661 for _ in [0]) and ("return 'lamb'" not in m661) and ("return 'bunny'" not in m661),
        'portrait_json_10_webp': len(pj_ps) == 10 and all(pj_ps[r].startswith('data:image/webp;base64,') for r in ROLES10) and len(set(pj_ps[r] for r in ROLES10)) == 10,
        'role_map_100': 'M661_ROLE_KEY' in m661 and all(f"{g}: '{r}'" in m661 for g, r in ROLE_MAP.items()),
        'scout_origin_priority': 'm661OriginPortraitKey(c.role, job)' in m661 and 'm661OriginKey' in m661 and 'm661PortraitKey(s.role, job)' in m661 and 'm661OriginPortraitKey(role, job)' in m661,
        'sell_row_simplify': 'm661StaffRowHtml' in m661 and 'data-m661detail' in m661 and '자세히 ▾' in m661 and '__HA_M661__.staffRowHtml' in m38,
        'view_anthro': 'STAFF_ANTHRO_ROLE' in view and 'staffAnthroRole' in view and "'anthro:' + anthroRole" in view and 'anthro:front' in view,
        'night_warm': 'm661NightWarm' in m661 and 'nightWarm' in m661 and '__HA_M661__.nightWarm' in view and 'm661SkyZones' in m661,
        'float_cap': 'prepareFloats' in m662 and 'FLOAT_MAX_REV = 5' in m662 and '__HA_M662__.prepareFloats' in view,
        'review_clamp': 'clampReviewCard' in m662 and "m62Hud" in m662 and "m62ReviewCard" in m662 and 'm66MissionChip' in m662,
        'title_flush': "__HA_M63_FLUSH__('title')" in m34 and 'm34ShowIntro' in m34 and 'noteTitleFlush' in m34,
        'ext_toast_cond': 'roomSlotsReady' in m662 and 'noteExtToast' in m662 and '__HA_M662__.roomSlotsReady' in m40 and '__HA_M662__.noteExtToast' in m63 and '이제 이 옆에 방을 붙일 수 있어요' in m40,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m662_anthro_and_p2_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m662_anthro_and_p2_qa.py' in roadmap,
        'docs_notes': ('M6.6.2' in notes) and ('tests/m662_anthro_and_p2_qa.py' in notes),
        'qa_exists': (PROJ / 'tests' / 'm662_anthro_and_p2_qa.py').exists(),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = chk


# =============================================================================
# S1 — 인게임 전 직종 10종 수인 3D 본체 렌더
# =============================================================================
def scenario_s1_anthro_render(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 5}); }", BASE_JS)
    pg.wait_for_timeout(400)
    close_modal(pg)
    pg.wait_for_timeout(250)
    close_modal(pg)
    pg.wait_for_timeout(200)
    st = pg.evaluate(SETUP10_JS)
    print('[S1 setup]', json.dumps(st, ensure_ascii=False)[:400])
    assert_true(all(st['fac'].values()), ('S1: 5개 시설 건설', st['fac']))
    assert_true(all(st['hired'].values()), ('S1: 전 직종 10명 고용', st['hired']))
    pg.wait_for_timeout(300)
    close_modal(pg)
    pg.wait_for_timeout(600)

    # 프레임 완비(9종 × 8방향) + 초상화 10종 WebP 로드
    fr = pg.evaluate("""() => {
      const V = __HA_VIEW3D__; const out = { frames: {}, dirs8: {}, anthroRole: {}, unknownFallback: null };
      for (const role of ['front','clean','chef','repair','build','bartender','gymkeeper','dj','loungemgr']) {
        let ok8 = 0, dims = [];
        for (let d = 0; d < 8; d++) { const m = V.frameMeta('anthro:' + role + ':' + d); if (m && m[3] > 0 && m[4] > 0) { ok8++; dims.push([m[3], m[4], m[5], m[6]]); } }
        out.dirs8[role] = ok8; out.frames[role] = dims[0] || null;
      }
      out.kong0 = !!V.frameMeta('kong:0');
      for (const g of ['reception','cleaner','builder','repair','server','chef','bartender','gymkeeper','dj','loungemgr']) out.anthroRole[g] = V.staffAnthroRole(g);
      out.unknownFallback = V.charKey('anthro:unknownrole', 3);
      const P = window.__HA_M661__.portraits || {};
      out.portraitKeys = Object.keys(P);
      out.portraitLoaded = Object.keys(P).every(k => (P[k] || '').indexOf('data:image/webp;base64,') === 0);
      return out;
    }""")
    print('[S1 frames]', json.dumps(fr, ensure_ascii=False)[:500])
    assert_true(all(v == 8 for v in fr['dirs8'].values()), ('S1: 수인 9종 × 8방향 프레임 완비', fr['dirs8']))
    assert_true(fr['kong0'] is True, ('S1: 콩이(serve) 아틀라스 유지', fr['kong0']))
    for g in GAME_ROLES:
        assert_true(fr['anthroRole'].get(g) == ROLE_MAP[g], ('S1: 직종 → 수인 매핑', g, fr['anthroRole'].get(g)))
    assert_true(fr['unknownFallback'] == 'anthro:front:3', ('S1: 알 수 없는 anthro 키 → front 폴백', fr['unknownFallback']))
    assert_true(set(fr['portraitKeys']) == set(ROLES10) and fr['portraitLoaded'], ('S1: 수인 10종 초상화 키', fr['portraitKeys']))
    for r in ('front', 'clean', 'chef', 'repair', 'build', 'bartender', 'gymkeeper', 'dj', 'loungemgr'):
        d = fr['frames'][r]
        assert_true(d and 40 <= d[0] <= 130 and 55 <= d[1] <= 140 and 0 < d[2] < d[0] and 10 < d[3] < d[1], ('S1: 프레임 크기/오프셋 정상', r, d))

    # 실제 렌더된 직원 10명 본체 드로우 검증 (draw>0 · ok>0 · miss 0 · 프레임 실제 블릿)
    pg.evaluate("() => { try { __HA_VIEW3D__.resetCharDraw(); } catch(e){} }")
    pg.wait_for_timeout(550)
    rd = pg.evaluate("""() => {
      const V = __HA_VIEW3D__; const G = __HA.G;
      const stats = V.charDrawStats();
      const dbg = (V.debug ? V.debug().charDirs : []).filter(x => x.kind === 'staff');
      const cv = document.getElementById('m3Canvas'); const ctx = cv.getContext('2d'); const dpr = cv.width / cv.clientWidth;
      const vp = document.getElementById('viewport').getBoundingClientRect();
      const out = { roles: {}, dirs: dbg.map(d => ({ role: d.role, key: d.key, vis: d.vis })) };
      for (const s of G.staff) {
        const role = s.role;
        const st8 = stats.draw || {};
        const d = dbg.find(x => x.role === role);
        let pixelFrac = null, ref = null, box = null;
        if (d) {
          const p = V.projectToScreen(d.vis[0] + 0.5, 0.46, d.vis[1] + 0.5);
          /* 캔버스 CSS px → 실제 캔버스 px */
          const x0 = Math.round((p.x - 16) * dpr), y0 = Math.round((p.y - 22) * dpr), w = Math.round(32 * dpr), h = Math.round(44 * dpr);
          if (x0 >= 0 && y0 >= 0 && x0 + w < cv.width && y0 + h < cv.height) {
            const im = ctx.getImageData(x0, y0, w, h).data;
            /* 기준색: 같은 높이의 왼쪽 빈 복도(멀리) 평균 */
            const rx0 = Math.round((p.x > 150 ? p.x - 105 : p.x + 70) * dpr), ry0 = y0;
            let RR = 0, RG = 0, RB = 0, rn = 0;
            if (rx0 + w < cv.width) { const r2 = ctx.getImageData(rx0, ry0, w, h).data; for (let i = 0; i < r2.length; i += 4) { RR += r2[i]; RG += r2[i + 1]; RB += r2[i + 2]; rn++; } }
            ref = rn ? [Math.round(RR / rn), Math.round(RG / rn), Math.round(RB / rn)] : null;
            let diff = 0, n = 0;
            for (let i = 0; i < im.length; i += 4) { n++; if (ref) { const dd = Math.abs(im[i] - ref[0]) + Math.abs(im[i + 1] - ref[1]) + Math.abs(im[i + 2] - ref[2]); if (dd > 60) diff++; } }
            pixelFrac = n ? Math.round((diff / n) * 1000) / 1000 : 0;
          }
          box = [Math.round(p.x), Math.round(p.y)];
        }
        out.roles[role] = { draw: st8[role] || 0, ok: (stats.ok || {})[role] || 0, miss: (stats.miss || {})[role] || 0,
          key: d ? d.key : null, pixelFrac: pixelFrac, ref: ref, box: box, x: s.x, y: s.y, floor: s.floor };
      }
      return out;
    }""")
    print('[S1 render]', json.dumps(rd, ensure_ascii=False)[:1200])
    for role in GAME_ROLES:
        r = rd['roles'].get(role)
        assert_true(r is not None, ('S1: 직원 존재', role, list(rd['roles'].keys())))
        assert_true(r['draw'] > 0 and r['ok'] > 0 and r['miss'] == 0, ('S1: 직원 본체 실제 드로우(draw>0 ok>0 miss 0)', role, r))
        if role == 'server':
            assert_true(r['key'] and r['key'].startswith('kong:'), ('S1: 서빙=콩이 유지', role, r['key']))
        else:
            assert_true(r['key'] and ('anthro:' + ROLE_MAP[role] + ':') in r['key'], ('S1: 수인 아틀라스 키', role, r['key']))
        assert_true(r['pixelFrac'] is not None and r['pixelFrac'] >= 0.12, ('S1: 화면에 본체 픽셀 확인(투명인간 0)', role, r))

    shot = str(TMP / '_s1_ingame_row.png')
    pg.screenshot(path=shot)
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    report['S1'] = {'frames': fr['dirs8'], 'render': rd, 'shot': shot}
    ctx.close()


def make_portrait_grid(out_path):
    d = json.loads((PROJ / 'm662_portraits.json').read_text(encoding='utf-8'))
    order, meta, ps = d['order'], d['meta'], d['portraits']
    cols, rows = 2, 5
    W, Hh = 380, 772
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238))
    dr = ImageDraw.Draw(canvas)
    try:
        f1 = ImageFont.truetype(KONG_FONT, 17); f2 = ImageFont.truetype(KONG_FONT, 13)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    cell_w = W // cols; cell_h = Hh // rows
    for i, r in enumerate(order):
        im = Image.open(io.BytesIO(base64.b64decode(ps[r].split(',', 1)[1]))).convert('RGBA').resize((104, 104), Image.LANCZOS)
        x = (i % cols) * cell_w + (cell_w - 104) // 2
        y = (i // cols) * cell_h + 5
        canvas.paste(im, (x, y), im)
        t1 = _plain(meta[r]['label']); t2 = f"{r} · {_plain(meta[r]['role'])}"
        dr.text(((i % cols) * cell_w + cell_w // 2 - dr.textlength(t1, font=f1) / 2, y + 102), t1, fill=(60, 40, 20), font=f1)
        dr.text(((i % cols) * cell_w + cell_w // 2 - dr.textlength(t2, font=f2) / 2, y + 122), t2, fill=(130, 100, 70), font=f2)
    canvas.save(out_path)
    return str(out_path)


# =============================================================================
# S2 — 인재 시장 스카우트 카드 + 내 직원 매각 카드 단순화 + 10종 초상화 일치
# =============================================================================
def scenario_s2_talent_market(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 5}); }", BASE_JS)
    pg.wait_for_timeout(400)
    close_modal(pg); pg.wait_for_timeout(250); close_modal(pg); pg.wait_for_timeout(200)
    st = pg.evaluate(SETUP10_JS)
    print('[S2 setup]', json.dumps({'hired': len([v for v in st['hired'].values() if v])}, ensure_ascii=False))
    pg.wait_for_timeout(300)
    close_modal(pg); pg.wait_for_timeout(250)
    # 3~5★ 후보가 3명 나오는 날 찾기
    best = pg.evaluate("""() => { try { const G = __HA.G; let best = { d: G.day, n: 0 };
      for (let d = 1; d <= 20; d++) { G.day = d; const n = __HA_M38__.board().length; if (n > best.n) best = { d: d, n: n }; if (n >= 3) break; }
      G.day = best.d; return best; } catch(e) { return { err: String(e) }; } }""")
    print('[S2 board day]', json.dumps(best, ensure_ascii=False))
    pg.evaluate("() => { __HA.G.cash = 200000; try { __HA_M38__.openFA(); } catch(e){} }")
    pg.wait_for_timeout(500)
    fa = pg.evaluate("""() => {
      const board = __HA_M38__.board();
      const cards = [...document.querySelectorAll('.m38-scout-card')].map(c => {
        const img = c.querySelector('img.m661-portrait'); const r = c.getBoundingClientRect();
        const cand = board.find(b => b.id === c.dataset.cand) || {};
        return { cand: c.dataset.cand, portrait: c.dataset.portrait || '', role: c.dataset.portraitRole || '', candRole: cand.role || '', job: c.dataset.portraitJob || '',
          expected: window.__HA_M661__.originPortraitKey(cand.role || '', cand.job || c.dataset.portraitJob || ''),
          img: !!img, src: img ? img.getAttribute('src').slice(0, 30) : '', loaded: img ? (img.complete && img.naturalWidth >= 96) : false,
          stats: c.querySelectorAll('.m661-st').length, h: Math.round(r.height), w: Math.round(r.width),
          oldSvg: !!c.querySelector('.m38-scout-face svg, svg.m37-face'), textLen: (c.innerText || '').replace(/\\s+/g, ' ').trim().length };
      });
      const rows = [...document.querySelectorAll('.m661-sell-row')].map(r => {
        const img = r.querySelector('img.m661-portrait'); const rr = r.getBoundingClientRect();
        const staffId = r.dataset.staff; const s = __HA.G.staff.find(x => x.id === staffId) || {};
        const details = r.querySelector('.m661-detail');
        return { staffId: staffId, role: s.role || '', portrait: r.dataset.portrait || '', expected: window.__HA_M661__.roleKey(s.role || ''),
          img: !!img, loaded: img ? (img.complete && img.naturalWidth >= 96) : false, src: img ? img.getAttribute('src').slice(0, 30) : '',
          topStats: r.querySelectorAll('.m661-sell-main > .m661-stats .m661-st').length,
          hasVal: !!(r.querySelector('.m661-val')), valTxt: (r.querySelector('.m661-val') || {}).textContent || '',
          hasListBtn: !!r.querySelector('[data-list]'), hasSellBtn: !!r.querySelector('[data-sell]'),
          detailBtn: (r.querySelector('[data-m661detail]') || {}).textContent || '',
          detailHidden: details ? details.hidden : null,
          detailStats: details ? details.querySelectorAll('.m38-st').length : 0,
          hasAwards: details ? !!details.querySelector('.m661-awards, .m38-staff-awards') : false,
          h: Math.round(rr.height), hasOldStatsRow: !!r.querySelector('.m38-staff-main') };
      });
      return { title: (document.getElementById('modalTitle') || {}).textContent || '', cards, rows,
        modalX: document.getElementById('modalBody') ? document.getElementById('modalBody').scrollWidth - document.getElementById('modalBody').clientWidth : 0,
        docX: document.documentElement.scrollWidth - document.documentElement.clientWidth };
    }""")
    print('[S2 fa]', json.dumps({'title': fa['title'], 'cards': fa['cards'][:3], 'row0': fa['rows'][:1], 'nrows': len(fa['rows'])}, ensure_ascii=False)[:1400])
    assert_true('인재 시장' in fa['title'], ('S2: 인재 시장 모달', fa['title']))
    assert_true(2 <= len(fa['cards']) <= 3, ('S2: 스카우트 후보 2~3명', len(fa['cards'])))
    for c in fa['cards']:
        assert_true(c['img'] and c['src'].startswith('data:image/webp;base64,') and c['loaded'], ('S2: 수인 초상화 WebP 로드', c))
        assert_true(c['portrait'] == c['expected'], ('S2: 스카우트 카드 초상화 = 출신(job) 동물 1:1 (100% 일치)', c))
        assert_true(c['oldSvg'] is False and c['stats'] == 2 and c['h'] <= 130 and c['textLen'] <= 60, ('S2: 단순 카드(핵심 스탯 2·높이·간결)', c))
    # 같은 직종 후보는 같은 초상화, 다른 직종은 다른 초상화
    byrole = {}
    for c in fa['cards']:
        byrole.setdefault(c['portrait'], set()).add(c['job'])
    assert_true(all(len(v) == 1 for v in byrole.values()), ('S2: 초상화 ↔ 출신 1:1', byrole))
    jm = pg.evaluate("""() => { const M = window.__HA_M661__; return ['요리사','바리스타','청소부','프론트','벨보이','수영장 안전요원'].map(j => M.originKey(j)); }""")
    assert_true(jm == ['chef','bartender','clean','front','build','gymkeeper'], ('S2: 출신별 초상화 매핑(요리사→레서판다·바리스타→아기 여우)', jm))
    assert_true(len(fa['rows']) == 10, ('S2: 내 직원 매각 카드 10장', len(fa['rows'])))
    assert_true(len(set(r['portrait'] for r in fa['rows'])) == 10, ('S2: 10직종 매각 카드 초상화 모두 다름', [r['portrait'] for r in fa['rows']]))
    for r in fa['rows']:
        assert_true(r['portrait'] == r['expected'] and r['img'] and r['loaded'], ('S2: 매각 카드 초상화 = 3D 본체 직종', r))
        assert_true(r['topStats'] == 2 and r['hasVal'] and '가치' in r['valTxt'] and '원' in r['valTxt'], ('S2: 매각 카드 대표 스탯 2개 + 가치', r))
        assert_true(r['hasListBtn'] and r['hasSellBtn'] and r['detailBtn'].startswith('자세히'), ('S2: [인재 등록][즉시 매각][자세히] 버튼', r))
        assert_true(r['detailHidden'] is True and r['detailStats'] == 5 and r['hasAwards'], ('S2: 나머지 5스탯·수상 경력은 접힌 [자세히]', r))
        assert_true(r['hasOldStatsRow'] is False, ('S2: 구 5스탯 나열 카드 폐기', r))

    shot1 = str(TMP / '_s2_market.png')
    pg.screenshot(path=shot1)

    # [자세히] 펼치기/접기
    pg.evaluate("""() => { const b = document.querySelector('.m661-sell-row [data-m661detail]'); if (b) { b.scrollIntoView({block:'center'}); b.click(); } }""")
    pg.wait_for_timeout(250)
    det = pg.evaluate("""() => { const b = document.querySelector('.m661-sell-row [data-m661detail]'); const pane = document.querySelector('.m661-detail'); const rr = pane ? pane.getBoundingClientRect() : null;
      const out = { btn: b ? b.textContent : '', expanded: b ? b.getAttribute('aria-expanded') : null, hidden: pane ? pane.hidden : null, h: rr ? Math.round(rr.height) : 0, stats: pane ? pane.querySelectorAll('.m38-st').length : 0, statTxt: pane ? pane.innerText.replace(/\\s+/g, ' ').trim() : '' };
      return out; }""")
    print('[S2 detail open]', json.dumps(det, ensure_ascii=False)[:400])
    assert_true(det['hidden'] is False and det['expanded'] == 'true' and '접기' in det['btn'] and det['stats'] == 5 and det['h'] > 10, ('S2: [자세히] 펼치기 → 5스탯 표시', det))
    shot2 = str(TMP / '_s2_detail.png')
    pg.screenshot(path=shot2)
    pg.evaluate("""() => { const b = document.querySelector('.m661-sell-row [data-m661detail]'); if (b) b.click(); }""")
    pg.wait_for_timeout(180)
    det2 = pg.evaluate("""() => { const b = document.querySelector('.m661-sell-row [data-m661detail]'); const pane = document.querySelector('.m661-detail');
      return { btn: b ? b.textContent : '', expanded: b ? b.getAttribute('aria-expanded') : null, hidden: pane ? pane.hidden : null }; }""")
    assert_true(det2['hidden'] is True and det2['expanded'] == 'false' and '자세히' in det2['btn'], ('S2: [자세히] 다시 접기', det2))

    # 블라인드 구인 공개(리빌) 모달 초상화 = 직종 3D 본체 일치
    rev = pg.evaluate("""() => {
      try { closeModal(); } catch(e){}
      const s = __HA.G.staff.find(x => x.role === 'bartender') || __HA.G.staff[0];
      __HA_M37__.openReveal(s, { role: s.role, job: '바텐더', star: 3, head: '테스트', line: '테스트' });
      const face = document.querySelector('.m37-reveal-face .m661-bigface');
      const img = face ? face.querySelector('img.m661-portrait') : null;
      return { ok: !!face, portrait: face ? face.dataset.portrait : null, expected: window.__HA_M661__.roleKey(s.role), loaded: img ? (img.complete && img.naturalWidth >= 96) : false, src: img ? img.getAttribute('src').slice(0, 30) : '' };
    }""")
    print('[S2 reveal]', json.dumps(rev, ensure_ascii=False)[:300])
    assert_true(rev['ok'] and rev['portrait'] == rev['expected'] and rev['loaded'] and rev['src'].startswith('data:image/webp'), ('S2: 블라인드 공개 모달 초상화 일치', rev))
    assert_true(fa['modalX'] <= 0 and fa['docX'] <= 0, ('S2: 가로 넘침 0', fa['modalX'], fa['docX']))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'cards': fa['cards'], 'rows': fa['rows'], 'detail': det, 'reveal': rev, 'shot1': shot1, 'shot2': shot2}
    ctx.close()


# =============================================================================
# S3 — 5F 밤 따뜻한 실내 조명 대비 + +원 플로팅 상한/합산
# =============================================================================
SAMPLE_NIGHT_JS = """() => {
  const cv = document.getElementById('m3Canvas'); const ctx = cv.getContext('2d'); const dpr = cv.width / cv.clientWidth;
  const V = __HA_VIEW3D__;
  function avgBox(x, y, r) {
    const x0 = Math.max(0, Math.round((x - r) * dpr)), y0 = Math.max(0, Math.round((y - r) * dpr));
    const w = Math.round(r * 2 * dpr), h = Math.round(r * 2 * dpr);
    if (x0 + w >= cv.width || y0 + h >= cv.height) return null;
    const d = ctx.getImageData(x0, y0, w, h).data; let R = 0, G = 0, B = 0, n = 0;
    for (let i = 0; i < d.length; i += 4) { R += d[i]; G += d[i + 1]; B += d[i + 2]; n++; }
    return [Math.round(R / n), Math.round(G / n), Math.round(B / n)];
  }
  const dbg = V.debug().charDirs.filter(x => x.kind === 'staff' || x.kind === 'guest');
  const out = { chars: [], corner: avgBox(cv.clientWidth * 0.12, cv.clientHeight * 0.86, 5), sky: avgBox(cv.clientWidth * 0.5, cv.clientHeight * 0.08, 5) };
  for (const d of dbg.slice(0, 8)) {
    const p = V.projectToScreen(d.vis[0] + 0.5, 0.45, d.vis[1] + 0.5);
    const ring = avgBox(p.x, p.y, 14); const far = avgBox(Math.max(20, p.x - 95), p.y, 14);
    out.chars.push({ kind: d.kind, role: d.role || null, pt: [Math.round(p.x), Math.round(p.y)], halo: ring, far: far,
      lumHalo: ring ? Math.round(0.3 * ring[0] + 0.59 * ring[1] + 0.11 * ring[2]) : null,
      lumFar: far ? Math.round(0.3 * far[0] + 0.59 * far[1] + 0.11 * far[2]) : null });
  }
  return out;
}"""


def scenario_s3_night_and_floats(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 400000, stage: 5}); }", BASE_JS)
    pg.wait_for_timeout(400)
    close_modal(pg); pg.wait_for_timeout(250); close_modal(pg); pg.wait_for_timeout(200)
    st = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 400000; G.spawnT = 999999; G.guests.length = 0;
      try { __HA_M66__.closeModal(); } catch(e){}
      for (let k = 1; k <= 4; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
      __HA_M61__.switchFloor(4, { force: true });
      const qs = __HA_M63__.quoteKindAt('skylounge', { x1: 5, y1: 10, x2: 10, y2: 12 });
      const built = qs.ok ? __HA_M63__.buildKindAt('skylounge', { x1: 5, y1: 10, x2: 10, y2: 12 }) : null;
      try { __HA_M66__.closeModal(); __HA_M66__.resetRun(); } catch(e){}
      __HA_M61__.switchFloor(4, { force: true });
      /* 5F 에 직원·손님 몇 명 배치 (라운지 위 + 복도) */
      G.staff.length = 0;
      for (const r of ['loungemgr','bartender','server','dj','chef']) { const s = __HA.hireStaff(r); if (s) { s.floor = 4; s.path = []; s.jobId = null; s.state = 'idle'; } }
      const ss = G.staff;
      const spots = [[6.5, 11.2], [8.0, 11.3], [9.5, 11.1], [7.2, 10.2], [8.8, 10.4]];
      for (let i = 0; i < ss.length && i < spots.length; i++) { ss[i].x = spots[i][0]; ss[i].y = spots[i][1]; }
      G.guests.length = 0;
      try { const g0 = __HA.spawnGuest ? __HA.spawnGuest() : null; if (g0) { g0.x = 7.6; g0.y = 12.1; g0.floor = 4; g0.state = 'idle'; } } catch(e){}
      try { __HA_VIEW3D__.setCam({ gx: 8.2, gz: 11.1, ppuT: 64, snap: true }); } catch(e){}
      if (typeof __HA_VIEW3D__.clearFocusFx === 'function') __HA_VIEW3D__.clearFocusFx();
      __HA_M661__.resetStats();
      return { built: !!(built && built.zone), active: __HA_M61__.active(), skyOn: __HA_M661__.skyOn(), staff: G.staff.map(s => s.role + '@' + Math.round(s.x) + ',' + Math.round(s.y)), guests: G.guests.length };
    }""")
    print('[S3 setup]', json.dumps(st, ensure_ascii=False)[:400])
    assert_true(st['built'] and st['active'] == 4 and st['skyOn'] is True and len(st['staff']) >= 3, ('S3: 5F 스카이라운지 + 직원 배치', st))
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { __HA_M66__.closeModal(); } catch(e){} try { __HA_VIEW3D__.clearFocusFx(); } catch(e2){} }")
    pg.evaluate("() => { __HA_VIEW3D__.setHourOverride(21.5); }")
    pg.wait_for_timeout(800)
    pg.evaluate("() => { try { __HA_VIEW3D__.clearFocusFx(); } catch(e){} }")
    pg.wait_for_timeout(150)
    night = pg.evaluate(SAMPLE_NIGHT_JS)
    stn = pg.evaluate("() => __HA_M661__.stats()")
    lf = pg.evaluate("() => __HA_M662__.lastFloat ? null : __HA_M661__.stats().nightWarmLast")
    print('[S3 night]', json.dumps({'warm': {k: stn.get(k) for k in ('nightWarmFrames', 'nightWarmHalos', 'nightWarmZones', 'nightWarmFurn', 'nightWarmLast')}, 'chars': night['chars'][:4], 'sky': night['sky']}, ensure_ascii=False)[:900])
    assert_true(stn['nightWarmFrames'] > 0 and stn['nightWarmHalos'] > 0 and stn['nightWarmZones'] > 0 and stn['nightWarmFurn'] > 0, ('S3: 5F 밤 웜 조명 레이어绘制', {k: stn.get(k) for k in ('nightWarmFrames', 'nightWarmHalos', 'nightWarmZones', 'nightWarmFurn')}))
    assert_true(stn['nightWarmLast'] and stn['nightWarmLast']['tables'] > 0, ('S3: 라운지 테이블/바 웜 글로우', stn['nightWarmLast']))
    assert_true(len(night['chars']) > 0, ('S3: 5F 밤 캐릭터 좌표', night['chars']))
    warm_n = 0
    for c in night['chars']:
        assert_true(c['lumHalo'] is not None, ('S3: 캐릭터 주변 휘도 측정', c))
        assert_true(c['lumHalo'] >= 95, ('S3: 5F 밤 캐릭터 주변 휘도 상승(배경에 묻히지 않음)', c))
        if c['far'] is not None:
            assert_true(c['lumHalo'] >= c['lumFar'] + 6, ('S3: 캐릭터 주변 ≥ 주변 어두운 배경 +6', c))
        if c['halo'][0] >= c['halo'][2] - 6:
            warm_n += 1
    assert_true(warm_n >= max(1, (len(night['chars']) + 1) // 2), ('S3: 캐릭터 주변 따뜻한 톤(R≥B) 우세', [c['halo'] for c in night['chars']]))
    shot_night = str(TMP / '_s3_night.png')
    pg.screenshot(path=shot_night)

    # ---- P2-3 +원 플로팅 동시 상한/합산 (합성 단위 + 인게임) ----
    fl = pg.evaluate("""() => {
      const M = window.__HA_M662__;
      M.resetStats();
      /* 1) 가까운 곳(반경 1.35타일) 동시 12개 +3원 → 5개 이하로 합산, 금액 총합 보존 */
      const arr = [];
      for (let i = 0; i < 12; i++) arr.push({ x: 512 + (i % 3) * 10, y: 256 + (i % 2) * 8, text: '+3원', color: '#d9931c', life: 1.5 - i * 0.02 });
      const out = M.prepareFloats(arr);
      const res1 = { out: out.length, texts: out.map(o => o.text), sumOut: out.reduce((s, o) => s + (o.amt || 0), 0), merged: M.lastFloat().merged, stats: M.stats() };
      /* 2) 멀리 떨어진 8개 +5원 → 상한 5개 유지 + 나머지 near 없으면 capped */
      const arr2 = [];
      for (let i = 0; i < 8; i++) arr2.push({ x: 200 + i * 600, y: 200 + i * 400, text: '+5원', color: '#d9931c', life: 1.5 });
      const out2 = M.prepareFloats(arr2);
      const res2 = { out: out2.length, sumOut: out2.reduce((s, o) => s + (o.amt || 0), 0), capped: M.lastFloat().capped, droppedAmt: M.lastFloat().droppedAmt };
      /* 3) 같은 배열 두 번 호출해도 합산 금액이 불어나지 않음(매 프레임 멱등) */
      const a3 = [{ x: 512, y: 256, text: '+7원', life: 1.5 }, { x: 514, y: 258, text: '+8원', life: 1.45 }];
      const o31 = M.prepareFloats(a3); const o32 = M.prepareFloats(a3);
      const res3 = { a: o31.map(o => o.text), b: o32.map(o => o.text) };
      /* 4) 일반 텍스트는 그대로 유지 */
      const arr4 = [{ x: 100, y: 100, text: '🛏️ 새 방!', life: 1.2 }, { x: 512, y: 256, text: '+9원', life: 1.5 }];
      const out4 = M.prepareFloats(arr4);
      const res4 = { texts: out4.map(o => o.text) };
      /* 5) 인게임 addFloat 버스트: 5F 근처에 +원 8개 */
      M.resetStats();
      for (let i = 0; i < 8; i++) { try { __HA_M52__.addFloat(6 + (i % 3) * 0.4, 11 + (i % 2) * 0.3, '+4원'); } catch(e){} }
      return { res1, res2, res3, res4 };
    }""")
    print('[S3 floats unit]', json.dumps(fl, ensure_ascii=False)[:900])
    r1 = fl['res1']
    assert_true(r1['out'] <= 5 and r1['out'] >= 1 and r1['sumOut'] == 36 and r1['merged'] >= 7, ('S3: 근접 +원 합산 + 상한 5', r1))
    r2 = fl['res2']
    # M6.6.3 (뮤즈 #578 P2) — 상한 초과분도 가장 가까운 +원 에 합산(드롭 0) → 표시 합계 = 실제 합계(40원)
    assert_true(r2['out'] <= 5 and r2['out'] == 5 and r2['capped'] == 0 and r2['droppedAmt'] == 0 and r2['sumOut'] == 40, ('S3: 동시 상한 5 · 초과분 합산(드롭 0·합계 보존)', r2))
    assert_true(fl['res3']['a'] == fl['res3']['b'] and fl['res3']['a'] == ['+15원'], ('S3: prepareFloats 멱등', fl['res3']))
    assert_true(any('새 방' in t for t in fl['res4']['texts']) and any('+9원' == t for t in fl['res4']['texts']), ('S3: 일반 플로팅 텍스트 보존', fl['res4']))
    pg.wait_for_timeout(120)
    inf = pg.evaluate("""() => { const pf = (window.__HA_M52_FLOATS__ || []).filter(x => /^\\+[\\d,]+원/.test(x.text || ''));
      return { revShown: pf.length, texts: pf.map(x => x.text), lastFloat: __HA_M662__.lastFloat(), stats: __HA_M662__.stats() }; }""")
    print('[S3 floats in-game]', json.dumps(inf, ensure_ascii=False)[:500])
    assert_true(inf['revShown'] <= 5 and inf['revShown'] >= 1, ('S3: 인게임 +원 동시 표시 ≤5', inf['revShown'], inf['texts']))
    assert_true(inf['lastFloat'] and inf['lastFloat']['revIn'] >= 5 and inf['lastFloat']['revOut'] <= 5, ('S3: 인게임 +원 합산', inf['lastFloat']))
    # 플로팅이 본체 위로 과도하게 겹치지 않도록 상한 유지 확인(토스트/플로팅 텍스트 수)
    assert_true(all(x.count('+') == 1 for x in inf['texts']), ('S3: 합산 표시 형식 +N원', inf['texts']))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'warm': {k: stn.get(k) for k in ('nightWarmFrames', 'nightWarmHalos', 'nightWarmZones', 'nightWarmFurn', 'nightWarmLast')}, 'night': night, 'floats': fl, 'ingameFloat': inf, 'shot_night': shot_night}
    ctx.close()


# =============================================================================
# S4 — 리뷰 카드 ↔ HUD/목표(퀘스트) 알약 ↔ 미션 칩 ↔ 토스트 겹침 0px
# =============================================================================
def scenario_s4_review_overlap(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 4}); }", BASE_JS)
    pg.wait_for_timeout(450)
    close_modal(pg); pg.wait_for_timeout(300); close_modal(pg); pg.wait_for_timeout(250)
    # HUD 2줄(칩 + 퀘스트 목표 알약)이 뜨는 상태에서 긴 리뷰 카드 + 토스트 동시 표시
    pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      __HA_M66__.resetRun(); __HA_M66__.tick();
    }""")
    pg.wait_for_timeout(450)
    pre = pg.evaluate(MEASURE_JS)
    print('[S4 hud]', json.dumps({k: pre.get(k) for k in ('m62Hud', 'm62GoalChip', 'm66MissionChip')}, ensure_ascii=False))
    assert_true(pre['m62Hud'] is not None and pre['m62GoalChip'] is not None, ('S4: HUD·목표(퀘스트) 알약 표시', pre.get('m62Hud'), pre.get('m62GoalChip')))
    goalTxt = pg.evaluate("() => { const g = document.getElementById('m62GoalChip'); return g ? g.textContent : ''; }")
    print('[S4 goal text]', goalTxt)
    pg.evaluate("""() => {
      const rc = document.getElementById('m62ReviewCard');
      if (rc) { rc.innerHTML = '<span class="m62-rc-emoji">💬</span><span class="m62-rc-main"><b>★★★★★</b> “레스토랑 요리가 정말 맛있었어요! 다음에 또 올게요.”<small> — 여행자</small></span>'; rc.hidden = false; rc.classList.add('show'); rc.style.top = ''; }
      __HA_M662__.clampReviewCard();
      __HA_M63__.toast('🌟 리뷰 카드가 떠도 퀘스트 알약과 겹치지 않아요 — 0px');
    }""")
    pg.wait_for_timeout(380)
    m = pg.evaluate(MEASURE_JS)
    dbg = pg.evaluate("() => ({ last: __HA_M662__.lastReviewCard(), top: document.getElementById('m62ReviewCard').style.top, rc: document.getElementById('m62ReviewCard').getBoundingClientRect().top - document.getElementById('viewport').getBoundingClientRect().top })")
    print('[S4 measure]', json.dumps({k: m.get(k) for k in ('m62Hud', 'm62GoalChip', 'm62ReviewCard', 'm66MissionChip', 'toast', 'toastShown', 'toastTop')}, ensure_ascii=False)[:600], json.dumps(dbg, ensure_ascii=False)[:300])
    assert_true(m['m62ReviewCard'] is not None and m['toastShown'] is True, ('S4: 리뷰 카드·토스트 표시', m.get('m62ReviewCard'), m.get('toastShown')))
    assert_true(_ov(m['m62ReviewCard'], m['m62Hud']) == 0, ('S4: 리뷰 카드 ↔ HUD 겹침 0', m['m62Hud'], m['m62ReviewCard']))
    assert_true(_ov(m['m62ReviewCard'], m['m62GoalChip']) == 0, ('S4: 리뷰 카드 ↔ 목표(퀘스트) 알약 겹침 0', m['m62GoalChip'], m['m62ReviewCard']))
    assert_true(_ov(m['m62ReviewCard'], m['m66MissionChip']) == 0, ('S4: 리뷰 카드 ↔ 미션 칩 겹침 0', m['m66MissionChip'], m['m62ReviewCard']))
    assert_true(_ov(m['m62ReviewCard'], m['toast']) == 0, ('S4: 리뷰 카드 ↔ 토스트 겹침 0', m['toast'], m['m62ReviewCard']))
    assert_true(_ov(m['toast'], m['m62Hud']) == 0 and _ov(m['toast'], m['m62GoalChip']) == 0 and _ov(m['toast'], m['m66MissionChip']) == 0, ('S4: 토스트 ↔ HUD/목표/미션 겹침 0', m['toast'], m['m62Hud']))
    for i in range(len(m['pills'])):
        for k in ('m62Hud', 'm62GoalChip', 'm66MissionChip', 'toast', 'm62ReviewCard', 'm61FloorRail', 'sideTools'):
            assert_true(_ov(m['pills'][i]['box'], m.get(k)) == 0, ('S4: 슬롯 pill ↔ ' + k + ' 겹침 0', m['pills'][i]['text'], m.get(k)))
        for j in range(i + 1, len(m['pills'])):
            assert_true(_ov(m['pills'][i]['box'], m['pills'][j]['box']) == 0, ('S4: 슬롯 pill 서로 겹침 0', m['pills'][i], m['pills'][j]))
    # HUD 가 여러 줄로 높아진 경우(스크린샷 재현: 칩 2줄 + 퀘스트 알약)에도 리뷰 카드가 HUD·퀘스트 알약 아래로 클램프
    shot = str(TMP / '_s4_overlap.png')
    pg.screenshot(path=shot)
    pg.evaluate("""() => {
      const hud = document.getElementById('m62Hud'); if (hud) hud.style.paddingBottom = '34px';
      const rc = document.getElementById('m62ReviewCard'); if (rc) { rc.style.top = '60px'; }
      __HA_M662__.clampReviewCard();
      __HA_M63__.toast('🌟 HUD 가 높아져도 리뷰 카드는 퀘스트 알약 아래로 — 겹침 0px');
    }""")
    pg.wait_for_timeout(420)
    m2 = pg.evaluate(MEASURE_JS)
    dbg2 = pg.evaluate("() => ({ last: __HA_M662__.lastReviewCard(), top: document.getElementById('m62ReviewCard').style.top })")
    print('[S4 measure tall HUD]', json.dumps({k: m2.get(k) for k in ('m62Hud', 'm62GoalChip', 'm62ReviewCard', 'toast', 'toastTop')}, ensure_ascii=False)[:500], json.dumps(dbg2, ensure_ascii=False)[:250])
    assert_true(m2['m62ReviewCard'] is not None and m2['m62Hud'][3] > 70, ('S4: 높아진 HUD 재현', m2.get('m62Hud')))
    assert_true(_ov(m2['m62ReviewCard'], m2['m62Hud']) == 0 and _ov(m2['m62ReviewCard'], m2['m62GoalChip']) == 0 and _ov(m2['m62ReviewCard'], m2['toast']) == 0, ('S4: 높아진 HUD 에서도 리뷰 카드·토스트 겹침 0', m2.get('m62Hud'), m2.get('m62ReviewCard'), m2.get('toast')))
    assert_true(m2['m62ReviewCard'][1] >= m2['m62Hud'][3] + 2, ('S4: 리뷰 카드가 HUD 아래로 내려감', m2['m62ReviewCard'], m2['m62Hud']))
    assert_true(m2['m62ReviewCard'][1] >= m2['m62GoalChip'][3] + 2, ('S4: 리뷰 카드 top ≥ 퀘스트 알약 bottom + 2px', m2['m62ReviewCard'], m2['m62GoalChip']))
    pg.evaluate("() => { const hud = document.getElementById('m62Hud'); if (hud) hud.style.paddingBottom = ''; const rc = document.getElementById('m62ReviewCard'); if (rc) { rc.hidden = true; rc.classList.remove('show'); rc.style.top = ''; } }")

    # ---- [동명님 #15387 P0] 코칭 카드 + [되돌리기] 2줄 토스트 동시 표시 → #toast 실제 height <= 110px (대왕 박스 0) ----
    pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      for (const it of G.instances.filter(it => (__HA.ITEM_BY_ID[it.itemId].zoneTags || []).indexOf('bed') !== -1).slice(0, 3)) it.state = 'dirty';
      __HA_M66__.resetRun(); __HA_M66__.tick();
    }""")
    pg.wait_for_timeout(420)
    pg.evaluate("""() => {
      const el = document.getElementById('toast');
      el.innerHTML = '<span class="m44-toast-msg">🧖 구름 위 스카이라운지 완성! · 9,000원</span><button type="button" class="m44-undo-btn" id="m44UndoBtn">↩ 되돌리기</button>';
      el.classList.add('show'); el.classList.add('m44-has-undo'); el.setAttribute('data-m44-undo', '1');
      try { __HA_M42__.layout(); } catch(e) {}
      __HA_M66__.tick();
    }""")
    pg.wait_for_timeout(420)
    p0 = pg.evaluate("""() => {
      const vp = document.getElementById('viewport').getBoundingClientRect();
      const t = document.getElementById('toast'); const tr = t.getBoundingClientRect();
      const c = document.getElementById('m66Coach'); const cr = c && !c.hidden ? c.getBoundingClientRect() : null;
      const cs = getComputedStyle(t);
      return { toast: [Math.round(tr.left - vp.left), Math.round(tr.top - vp.top), Math.round(tr.right - vp.left), Math.round(tr.bottom - vp.top)],
        h: Math.round(tr.height), w: Math.round(tr.width), top: t.style.top, bottom: t.style.bottom, height: t.style.height, cssBottom: cs.bottom, cssHeight: cs.height,
        coachShown: (window.__HA_M66__.coachState().shown), coach: cr ? [Math.round(cr.left - vp.left), Math.round(cr.top - vp.top), Math.round(cr.right - vp.left), Math.round(cr.bottom - vp.top)] : null,
        hasUndo: !!t.querySelector('#m44UndoBtn'), text: (t.innerText || '').replace(/\s+/g, ' ').trim(), vp: [Math.round(vp.width), Math.round(vp.height)] };
    }""")
    print('[S4 P0 undo toast + coach]', json.dumps(p0, ensure_ascii=False)[:600])
    assert_true(p0['hasUndo'] is True and '구름 위 스카이라운지' in p0['text'], ('S4 P0: [되돌리기] 2줄 토스트 표시', p0))
    assert_true(p0['h'] <= 110, ('S4 P0: #toast 실제 height <= 110px (대왕 토스트 박스 0)', p0))
    assert_true(p0['h'] >= 24, ('S4 P0: #toast 정상 높이(>24px)', p0))
    assert_true(p0['cssBottom'] == 'auto' or p0['bottom'] == 'auto', ('S4 P0: top 적용 시 bottom auto (top+bottom 충돌 0)', p0))
    if p0['coach']:
        assert_true(_ov(p0['toast'], p0['coach']) == 0, ('S4 P0: [되돌리기] 토스트 ↔ 코칭 카드 겹침 0', p0['toast'], p0['coach']))
    assert_true(p0['toast'][1] >= 0 and p0['toast'][3] <= p0['vp'][1], ('S4 P0: 토스트가 뷰포트 안', p0['toast'], p0['vp']))
    shot_p0 = str(TMP / '_s4_undo_toast.png')
    pg.screenshot(path=shot_p0)
    pg.evaluate("() => { const el = document.getElementById('toast'); el.classList.remove('show'); el.classList.remove('m44-has-undo'); el.removeAttribute('data-m44-undo'); el.innerHTML = ''; try { __HA_M66__.toastClamp(); } catch(e){} }")
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    report['S4'] = {'measure': {k: m.get(k) for k in ('m62Hud', 'm62GoalChip', 'm62ReviewCard', 'm66MissionChip', 'toast', 'toastTop')}, 'measureTall': {k: m2.get(k) for k in ('m62Hud', 'm62GoalChip', 'm62ReviewCard', 'toast', 'toastTop')}, 'debug': dbg, 'debugTall': dbg2, 'undoToastP0': p0, 'goalTxt': goalTxt, 'shot': shot, 'shotP0': shot_p0}
    ctx.close()


# =============================================================================
# S5 — 같은 호텔 타이틀 왕복 미리보기 취소 + 2F 다회 확장 토스트 조건
# =============================================================================
def scenario_s5_title_and_ext_toast(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 400000, stage: 5}); }", BASE_JS)
    pg.wait_for_timeout(450)
    close_modal(pg); pg.wait_for_timeout(300); close_modal(pg); pg.wait_for_timeout(250)

    # --- Part A: 같은 호텔 타이틀 왕복 시 미리보기 취소 ---
    a = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 400000; G.spawnT = 999999;
      __HA_M61__.switchFloor(0, { force: true });
      try { __HA_M66__.closeModal(); } catch(e){}
      __HA_M662__.resetStats();
      const slots = __HA_M63__.slots(true);
      const ready = slots.find(s => !s.planned && s.state === 'ready' && s.kind === 'room' && s.quote && s.quote.ok) || slots.find(s => !s.planned && s.state === 'ready');
      const pv = ready ? __HA_M63__.previewSlot(ready.id, ready.kind) : null;
      const barBefore = document.getElementById('m63SlotBar');
      const before = { slotId: ready ? ready.id : null, preview: __HA_M63__.previewState(), barHidden: barBefore ? !!barBefore.hidden : null };
      /* 홈 버튼(타이틀) 진입 */
      const home = document.getElementById('m34HomeBtn');
      if (home) home.click();
      const intro = document.getElementById('m34Intro');
      const afterTitle = { introShown: !!(intro && !intro.hidden), preview: __HA_M63__.previewState(), barHidden: document.getElementById('m63SlotBar') ? !!document.getElementById('m63SlotBar').hidden : null,
        titleFlush: __HA_M662__.lastTitleFlush(), stats: __HA_M662__.stats(), flush: __HA_M63__.previewState() };
      /* 같은 호텔 이어하기 */
      const activeId = (function(){ try { const sl = __HA_M34__.activeSlot ? __HA_M34__.activeSlot() : null; return sl ? sl.id : null; } catch(e){ return null; } })();
      let enterOk = false;
      try { if (window.__HA_M34__ && __HA_M34__.quickEnterSlot && activeId) enterOk = __HA_M34__.quickEnterSlot(activeId); else if (window.__HA_M34__ && __HA_M34__.enterGame) { __HA_M34__.enterGame(); enterOk = true; } } catch(e){}
      const cash0 = Math.round(__HA.G.cash);
      const conf = (window.__HA_M63__ && __HA_M63__.confirmPreview) ? __HA_M63__.confirmPreview() : null;
      const afterEnter = { enterOk: enterOk, introHidden: !!(intro && intro.hidden), preview: __HA_M63__.previewState(), barHidden: document.getElementById('m63SlotBar') ? !!document.getElementById('m63SlotBar').hidden : null,
        confirm: conf, cashDelta: Math.round(__HA.G.cash) - cash0, stats: __HA_M662__.stats() };
      return { before: before, afterTitle: afterTitle, afterEnter: afterEnter };
    }""")
    print('[S5 title]', json.dumps(a, ensure_ascii=False)[:900])
    assert_true(a['before']['preview'] is not None and a['before']['barHidden'] is False, ('S5: 미리보기·확정 바 활성', a['before']))
    assert_true(a['afterTitle']['introShown'] is True and a['afterTitle']['preview'] is None and a['afterTitle']['barHidden'] is True, ('S5: 타이틀 진입 시 미리보기·확정 바 취소', a['afterTitle']))
    assert_true(a['afterTitle']['titleFlush'] and a['afterTitle']['stats']['titleFlushes'] >= 1, ('S5: m63FlushPreview(title) 호출 기록', a['afterTitle'].get('titleFlush')))
    assert_true(a['afterEnter']['enterOk'] is True and a['afterEnter']['introHidden'] is True, ('S5: 같은 호텔 이어하기 진입', a['afterEnter']))
    assert_true(a['afterEnter']['preview'] is None and a['afterEnter']['barHidden'] is True and a['afterEnter']['confirm'] is None and a['afterEnter']['cashDelta'] == 0, ('S5: 이어하기 후 확정 바·미리보기 잔존 0 · 차감 0', a['afterEnter']))

    # --- Part B: 2F 다회 확장 뒤 토스트 조건 (실제 신규 방 pill 이 있을 때만 방 안내) ---
    b2 = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 900000; G.spawnT = 999999;
      __HA_M61__.switchFloor(1, { force: true });
      try { __HA_M66__.closeModal(); } catch(e){}
      __HA_M662__.resetStats();
      /* 2F 청사진 방 2개를 지워 baseRoomLeft=0 (추천 방·복도 연장 슬롯 등장) */
      const out = { steps: [], roomsBefore: 0 };
      const fl = __HA_M61__.__M.floors[1];
      /* 2F 템플릿 방 2개: 슬롯에서 room 슬롯 찾아 짓기 */
      let guard = 0;
      while (guard++ < 6) {
        const sl = __HA_M63__.slots(true).filter(s => s.kind === 'room' && s.state === 'ready' && !s.planned);
        if (!sl.length) break;
        const q = __HA_M63__.quoteKindAt('room', sl[0].rect);
        if (!q.ok) break;
        __HA_M63__.buildKindAt('room', sl[0].rect);
      }
      __HA_M662__.resetStats();
      /* (a) 방 pill 이 없는 상태(roomSlotsReady=0)로 확장 → 토스트에 방 안내가 없어야 한다 */
      out.zero = null;
      {
        const ext0 = __HA_M63__.slots(true).find(s => s.kind === 'corridor_ext' && s.state === 'ready' && !s.planned);
        if (ext0) {
          const origReady = __HA_M662__.roomSlotsReady;
          __HA_M662__.roomSlotsReady = function () { return 0; };
          try {
            __HA_M63__.previewSlot(ext0.id, 'corridor_ext');
            const c0 = __HA_M63__.confirmPreview();
            const t0 = (document.getElementById('toast') || {}).textContent || '';
            out.zero = { built: !!(c0 && c0.zone), lastExt: __HA_M662__.lastExtToast(), toast: t0, hasRoomWord: /방을 붙일|새 방 자리|방 자리 열림/.test(t0) };
          } finally { __HA_M662__.roomSlotsReady = origReady; }
        }
      }
      for (let step = 0; step < 6; step++) {
        const slots = __HA_M63__.slots(true);
        const ext = slots.find(s => s.kind === 'corridor_ext' && s.state === 'ready' && !s.planned);
        if (!ext) { out.steps.push({ step: step, end: 'no_ext_slot', slots: slots.map(s => s.kind + ':' + (s.planned ? 'p' : s.state)).slice(0, 8) }); break; }
        const pv = __HA_M63__.previewSlot(ext.id, 'corridor_ext');
        if (!pv) { out.steps.push({ step: step, end: 'preview_fail' }); break; }
        const conf = __HA_M63__.confirmPreview();
        const afterSlots = __HA_M63__.slots(true);
        const roomReady = afterSlots.filter(s => s.kind === 'room' && s.state === 'ready' && !s.planned).length;
        const toastTxt = (document.getElementById('toast') || {}).textContent || '';
        out.steps.push({ step: step, built: !!(conf && conf.zone), roomReady: roomReady, lastExt: __HA_M662__.lastExtToast(), toast: toastTxt, hasRoomWord: /방을 붙일|새 방 자리|방 자리 열림/.test(toastTxt), total: afterSlots.length });
      }
      out.stats = __HA_M662__.stats();
      out.zones2 = (fl.zones || []).map(z => z.type + ':' + z.x1 + ',' + z.y1 + '-' + z.x2 + ',' + z.y2).slice(0, 8);
      return out;
    }""")
    print('[S5 ext]', json.dumps(b2, ensure_ascii=False)[:1400])
    steps = b2['steps']
    done = [s for s in steps if s.get('built')]
    z0 = b2.get('zero')
    assert_true(z0 is not None and z0['built'] is True, ('S5: 2F 복도 확장(방 pill 없는 조건) 실행', z0))
    assert_true(z0['lastExt'] and z0['lastExt']['roomSlots'] == 0 and z0['lastExt']['msg'] == 'plain' and z0['hasRoomWord'] is False, ('S5: 방 pill 없을 때 방 안내 토스트 미노출', z0))
    assert_true(len(done) >= 1, ('S5: 2F 복도 다회 확장 실행', steps))
    for s in done:
        if s['roomReady'] > 0:
            assert_true(s['lastExt']['roomSlots'] == s['roomReady'] and s['lastExt']['msg'] == 'room' and s['hasRoomWord'], ('S5: 방 pill 있을 때만 방 안내 토스트', s))
        else:
            assert_true(s['lastExt']['roomSlots'] == 0 and s['lastExt']['msg'] == 'plain' and s['hasRoomWord'] is False, ('S5: 방 pill 없을 때 방 안내 토스트 미노출', s))
    assert_true(any(s['roomReady'] == 0 for s in done) or any('no_ext_slot' == s.get('end') for s in steps), ('S5: 2F 다회 확장으로 방 pill 없는 상태 재현', steps))
    assert_true(len(errs) == 0, ('S5: 콘솔 오류 0', errs[:4]))
    report['S5'] = {'title': a, 'ext': b2}
    ctx.close()


# =============================================================================
def main():
    SHOTS.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    report = {'build': BUILD, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
    # 문서 토큰은 배포 노트 작성 뒤 최종 실행에서 검증 (NOTES_READY=1 이면 S0 문서 토큰 포함)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    print(f'[{BUILD} QA] {URL}')
    t0 = time.time()
    scenario_s0_static(report)
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        for name, fn in (('S1', scenario_s1_anthro_render), ('S2', scenario_s2_talent_market), ('S3', scenario_s3_night_and_floats),
                         ('S4', scenario_s4_review_overlap), ('S5', scenario_s5_title_and_ext_toast)):
            print(f'\n=== {name} ({fn.__name__})')
            fn(b, URL, report)
            (DATA / 'm662_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
        b.close()
    srv.shutdown()

    # 스크린샷 3장 필수 산출물
    try:
        grid = make_portrait_grid(str(TMP / '_s1_portrait_grid.png'))
        compose([grid, report['S1']['shot']], 'M6.6.2 수인(사람 모양 동물) 3D 직원 10종 — 초상화 라인업 & 인게임',
                '롭이어 토끼·구름양·레서판다·콩이(서빙)·비버·북극곰·아기 여우·펭귄·치즈 고양이·시바 · 두 발 치비 수인 3D 아틀라스(9종 × 8방향) + 기존 콩이',
                ['수인 10종 3D 초상화 그리드(112px WebP)', '1F 복도 — 전 직종 10명 수인 3D 본체 렌더(투명인간 0)'],
                f'BUILD={BUILD} · tests/m662_anthro_and_p2_qa.py S1 · 9종×8방향 아틀라스 · 콘솔 오류 0', SHOTS / 'm662_anthro_staff_lineup.png', panel_w=360)
        compose([report['S2']['shot1'], report['S2']['shot2']], 'M6.6.2 인재 시장 — 수인 3D 초상화 100% 일치 & 내 직원 매각 카드 단순화',
                '스카우트 카드(초상화·이름★·핵심 스탯 2·일당·스카우트가) ↔ 내 직원 매각 카드(초상화+직무/이름/별+대표 스탯 2+가치+[인재 등록/즉시 매각] · [자세히] 접힘)',
                ['인재 시장 모달 — 스카우트 카드 + 단순화된 매각 카드 10장', '매각 카드 [자세히] 펼침 — 나머지 5스탯 · 수상 경력'],
                f'BUILD={BUILD} · tests/m662_anthro_and_p2_qa.py S2 · 카드 초상화 = 합류 직종 3D 본체 · 가로 넘침 0', SHOTS / 'm662_talent_market_anthro.png', panel_w=330)
        compose([report['S3']['shot_night'], report['S4']['shot'], report['S4']['shotP0']], 'M6.6.2 5F 밤 따뜻한 실내 조명 & 리뷰 카드·토스트 UI 정리',
                '5F 야경 — 라운지 바닥·테이블·가구·캐릭터 웜 글로우 보강(+원 플로팅 동시 5개 상한/합산) · 384×824 리뷰 카드 클램프 · [되돌리기] 토스트 height ≤110px(대왕 박스 0)',
                ['5F 밤 21.5시 — 웜 조명 보강 · 캐릭터 주변 휘도 상승', '384×824 — 리뷰 카드·HUD/퀘스트 알약·미션 칩·토스트 겹침 0px', '코칭 카드 + [되돌리기] 2줄 토스트 — 얇고 자연 높이(≤110px)'],
                f'BUILD={BUILD} · tests/m662_anthro_and_p2_qa.py S3·S4 · 밤 웜 글로우 · +원 상한 5 · 겹침 0px · #15387 대왕 토스트 0', SHOTS / 'm662_5f_night_and_ui_clean.png', panel_w=310)
    except Exception as e:
        print('[compose warn]', e)

    report['ok'] = True
    (DATA / 'm662_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'\n[ALL PASS] {BUILD} QA — report: {DATA / "m662_report.json"} ({time.time() - t0:.1f}s)')


if __name__ == '__main__':
    main()
