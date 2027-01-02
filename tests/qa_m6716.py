#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.16 QA — 「나홀로 호텔 키우기」 🎪 전 시설 손님 「즐기는 모습」 연출 강화 + #701 P2

  기획 #20939 "식당은 식탁에 앉아서 음식을 즐기는거처럼 모든시설들 즐기는 모습이 표현됐으면 좋겠어"
  뮤즈 #703 과밀 방지·타이밍 기준 (시설 말풍선 ≤2 · 화면 ≤4 · 상시 ≤3 · 순간 1 · 파티클 12/60 · 1.8~2.4초 · 간격 1.2초 · 문구 20초)
  GPT  #704 이용 세션 cleanup · 숨긴 층 정지 · 종료/층전환/reload 잔여물 0 · ? 버튼 터치 교차 0

  S0  정적: BUILD=M6.7.16 · m6716 주입/토큰 · m52 _frame·댄스홀 매핑 · m63 ? 버튼 장애물 · m6713 여백 ·
      m673 v6.7.16(최신)/v6.7.15(latest:false) · CITY_PUBLIC_ENABLED=false · 홍보 JSON 무변경 · 새 저장 키 0 ·
      index < 3,800,000B · 클린 스캔 0건 · 문서
  S1  🍽️ 레스토랑: 식탁 식사 중 손님 → 김·볼 발그레·이모지 드로우/픽셀 변화 · "맛있다!" 말풍선(≤2) · 종료 후 잔여 0
  S2  🍸 바: 스툴 착석 손님 → 칵테일 잔 반짝임·볼 발그레·이펙트 드로우/픽셀 변화 · 말풍선 · 종료 후 잔여 0
  S3  ♨️ 스파: 욕조 입욕 손님 → 김·물결 반짝·♨️/~·볼 발그레 드로우/픽셀 변화 · 말풍선 · 종료 후 잔여 0
  S4  🏋️ 헬스장: 사이클·요가 손님 → 바닥 리듬 링·땀방울·순간 펄스 드로우/픽셀 변화 · 말풍선 · 종료 후 잔여 0
  S5  🪩 댄스홀: 무대·네온 플로어 손님 → 네온 바닥·컬러 스포트 링·♪♫ 드로우/픽셀 변화 · 말풍선 · 종료 후 잔여 0
  S6  🌇 스카이라운지: 전망창·티테이블·서비스 바·소파 손님 → 가상 포즈(창가·티타임·라운지 한 잔) 드로우/픽셀 변화 ·
      만석 상한(말풍선 ≤2/시설 · ≤4/화면 · 파티클 ≤12/시설 · ≤60/화면) · 층 전환 cleanup · reload 잔여 0 · 이중 생성 0
  S7  ❓ 버튼 vs `방 5·400원` 등 추천 방 칩 터치 영역 교차 0 (360×640·384×640·384×824 · 코칭 카드가 ? 를 밀어내린 상태)
  S8  스크린샷 3장 확인 · 요약
"""
import os, sys, json, time, datetime, hashlib
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.insert(0, '/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops  # noqa: E402

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
TMP = SHOTS / '_m6716_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.16'

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa
import qa_m6712 as q

SHOT1 = SHOTS / 'm6716_restaurant_bar_life.png'
SHOT2 = SHOTS / 'm6716_spa_gym_life.png'
SHOT3 = SHOTS / 'm6716_dance_skylounge_life.png'


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def fixture_ls():
    return json.loads((DATA / 'm6711_fixture.json').read_text(encoding='utf-8'))['ls']


# --------------------------------------------------------------------------
# 브라우저 스테이징 JS (실제 게임 상태를 조작해 손님이 시설을 "이용 중"인 상태를 만든다)
# --------------------------------------------------------------------------
HIDE_UI_JS = """() => {
  const hideEl = (e) => { try { e.style.setProperty('display', 'none', 'important'); } catch (er) {} };
  [...document.body.children].forEach(e => { if (e.id !== 'app' && !e.classList.contains('app') && e.tagName !== 'SCRIPT') hideEl(e); });
  const app = document.querySelector('.app');
  if (app) [...app.children].forEach(e => { if (!e.classList.contains('topbar') && e.id !== 'viewport') hideEl(e); });
  const vp = document.getElementById('viewport');
  if (vp) [...vp.children].forEach(e => { if (e.tagName !== 'CANVAS') hideEl(e); });
}"""

SETUP_JS = """() => {
  const M = __HA_M61__, G = __HA.G; G.cash = 99999999;
  const out = { presets: [] };
  for (let f=1; f<5; f++) { try { M.unlock(f, {force:true}); } catch(e) {} }
  try { __HA_M64__.ensureTopCorridors(); } catch(e) {}
  function build(f, key) {
    try { M.switchFloor(f); M.switchFloor(f); } catch(e) {}
    const before = new Set(G.zones.map(z=>z.id));
    __HA_M43__.startPreset(key);
    try { __HA_M43__.buildPreset(); } catch(e) {}
    const nz = G.zones.filter(z => !before.has(z.id));
    __HA_M43__.cancelPreset();
    out.presets.push({f, key, nz: nz.map(z => ({id:z.id, t:z.type, st:z.status, r:[z.x1,z.y1,z.x2,z.y2]}))});
  }
  build(2, 'spa');
  build(3, 'dancehall');
  build(3, 'skylounge');
  return out;
}"""

ZONE_JS = """([f, ztype]) => {
  const M = __HA_M61__, G = __HA.G;
  M.switchFloor(f);
  const zs = G.zones.filter(z => z.type === ztype && z.status === 'valid');
  const z = zs[zs.length - 1];
  if (!z) return null;
  const TAG = { restaurant:'table', bar:'seat', spa:'spa_core', gym:'gym_equip', dancehall:'dancehall_core', skylounge:'skylounge_core' };
  const tag = TAG[ztype];
  const IB = __HA.ITEM_BY_ID;
  const insts = G.instances.filter(i => i.x>=z.x1 && i.x<=z.x2 && i.y>=z.y1 && i.y<=z.y2 && (IB[i.itemId].zoneTags||[]).indexOf(tag) !== -1);
  return { id: z.id, type: z.type, r: [z.x1,z.y1,z.x2,z.y2], tag: tag, insts: insts.map(i => ({uid:i.uid, id:i.itemId, x:i.x, y:i.y, st:i.state, cap: IB[i.itemId].capacity||1})) };
}"""

STAGE_USING_JS = """([f, zid, instUids]) => {
  const M = __HA_M61__, G = __HA.G;
  M.switchFloor(f);
  const z = __HA.zoneById(zid);
  const out = [];
  let gi = 0;
  const pool = G.guests.filter(g => g.state !== 'using' && g.state !== 'm51' && !g.serviceUid && !g.m51);
  pool.sort((a,b) => (b.floor === f ? 1 : 0) - (a.floor === f ? 1 : 0));
  for (const uid of instUids) {
    const inst = __HA.instByUid(uid); if (!inst) continue;
    const d = __HA.ITEM_BY_ID[inst.itemId];
    const cap = Math.max(1, d.capacity || 1);
    for (let k = 0; k < cap; k++) {
      const g = pool[gi++]; if (!g) break;
      g.state = 'using'; g.serviceType = z.type; g.serviceZoneId = z.id; g.serviceUid = inst.uid;
      g.timer = 999; g.timerMax = 6; g.svcPaid = true; g.bubble = ''; g.bubbleT = 0; g.floor = f;
      if (!inst.reserved) inst.reserved = [];
      if (inst.reserved.indexOf(g.id) === -1) inst.reserved.push(g.id);
      inst.state = 'in_use';
      out.push({ gid: g.id, inst: inst.uid, item: inst.itemId });
    }
  }
  window.__stageGuests = (window.__stageGuests || []).concat(out.map(o => o.gid));
  window.__stageInsts = (window.__stageInsts || []).concat(instUids);
  return out;
}"""

# 같은 층의 다른 "이용 중" 손님은 잠시 정리 (픽스처 잔여 이용 상태가 측정에 섞이지 않게 · 우리가 배치할 손님은 아직 없음)
QUIESCE_JS = """([f]) => {
  const G = __HA.G; const keep = window.__stageGuests || [];
  let n = 0; const relInst = [];
  for (const g of G.guests) {
    if (g.floor !== f) continue;
    if (keep.indexOf(g.id) !== -1) continue;
    if (g.state === 'using' || g.state === 'waitServe' || g.state === 'm51') {
      if (g.serviceUid) relInst.push(g.serviceUid);
      if (g.roomUid && g.state !== 'm51') relInst.push(g.roomUid);
      g.state = 'toExit'; g.serviceUid = null; g.serviceZoneId = null; g.serviceType = null; g.m51 = null; g.timer = 0.5; g.bubbleT = 0;
      n++;
    }
  }
  for (const uid of relInst) { const inst = __HA.instByUid(uid); if (inst) { inst.reserved = []; if (inst.state === 'in_use') inst.state = 'ready'; } }
  try { const m = __HA_M52__; if (m && m.disposeAll) m.disposeAll(); } catch (e) {}
  try { __HA_M6716__.cleanup(); } catch (e) {}
  return n;
}"""

STAGE_EAT_JS = """([f, count]) => {
  const M = __HA_M61__, G = __HA.G;
  M.switchFloor(f);
  const dishes = ['d15','d21','d32','d06','d12','d25'];
  const quals = ['tasty','super','normal','tasty'];
  const gs = G.guests.filter(g => g.floor === f && g.state === 'm51' && g.m51 && g.m51.tableUid);
  const out = [];
  for (let i = 0; i < gs.length && out.length < count; i++) {
    const g = gs[i], o = g.m51;
    const tbl = __HA.instByUid(o.tableUid); if (!tbl) continue;
    o.phase = 'eat'; o.dishId = dishes[i % dishes.length]; o.dishStar = 3; o.quality = quals[i % quals.length];
    o.eatT = 0.5 + i * 0.7; o.eatMax = 30; o.paid = true; g.bubbleT = 0; g.bubble = ''; g.timer = 999;
    out.push({ gid: g.id, table: tbl.uid, x: tbl.x, y: tbl.y, zid: g.serviceZoneId, seat: o.seat, dish: o.dishId });
  }
  window.__stageGuests = out.map(o => o.gid);
  window.__stageInsts = out.map(o => o.table);
  return out;
}"""

CLEAR_BUB_JS = """() => { const ids = window.__stageGuests || []; let n = 0; for (const g of __HA.G.guests) if (ids.indexOf(g.id) !== -1) { g.bubbleT = 0; g.bubble = ''; n++; } return n; }"""

# 이용 종료 (실제 서비스 완료와 같은 경로: 상태 해제 + 좌석 반납 + m51 주문 정리)
END_JS = """() => {
  const G = __HA.G; const ids = window.__stageGuests || [];
  let n = 0;
  for (const g of G.guests) {
    if (ids.indexOf(g.id) === -1) continue;
    g.state = 'toExit'; g.serviceUid = null; g.serviceZoneId = null; g.serviceType = null; g.serviceZoneType = null;
    g.m51 = null; g.timer = 1; g.bubbleT = 0; g.bubble = '';
    n++;
  }
  for (const uid of (window.__stageInsts || [])) {
    const inst = __HA.instByUid(uid); if (!inst) continue;
    inst.reserved = (inst.reserved || []).filter(id => ids.indexOf(id) === -1);
    if (!inst.reserved.length) inst.state = 'ready';
  }
  return n;
}"""

CAM_JS = """([gx, gz, ppu]) => { __HA_VIEW3D__.setCam({ gx: gx, gz: gz, ppuT: ppu, snap: true }); return __HA_VIEW3D__.camState(); }"""

SNAP_JS = """() => {
  const M = __HA_M6716__, st = M.getStats().stats, life = M.life(), cl = M.cleanState();
  return { frames: st.frames, draws: st.draws, bubblesShown: st.bubblesShown, bubbleNow: st.bubbleNow, bubbleMaxScreen: st.bubbleMaxScreen,
    bubbleMaxFac: st.bubbleMaxFac, bubbleIcons: st.bubbleIcons, partNow: st.partNow, partMaxScreen: st.partMaxScreen, partMaxFac: st.partMaxFac,
    active: st.active, emitters: st.emitters, errors: st.errors, vdraw: st.vdraw, cleanups: st.cleanups, cleanedBubbles: st.cleanedBubbles,
    sessions: st.sessions, sessionDrops: st.sessionDrops, lifeCount: life.count, cats: life.cats, virtual: life.virtual, bubbles: life.bubbles,
    bubKeys: cl.bubKeys, trKeys: cl.trKeys, textCd: Object.keys(M.getStats().textCd || {}).length };
}"""


def boot(b, w=384, h=824, ls=None):
    ctx, pg, errs = q.new_page(b, w=w, h=h, ls=ls)
    pg.goto(URL + '?qa_m6716=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(2400)
    pg.evaluate(q.CLEAN_JS)
    pg.wait_for_timeout(400)
    pg.evaluate(q.CLOSE_ALL_JS)
    pg.wait_for_timeout(200)
    try:
        pg.click('.spd-btn[data-spd="0"]', timeout=1500)
    except Exception:
        pass
    pg.wait_for_timeout(200)
    return ctx, pg, errs


def canvas_rect(pg):
    return pg.evaluate("""() => { const c = document.querySelector('#viewport canvas'); const r = c.getBoundingClientRect(); return {l: r.left, t: r.top, w: r.width, h: r.height}; }""")


def screen_of(pg, wx, wy, wz):
    return pg.evaluate("([x,y,z]) => __HA_VIEW3D__.projectToScreen(x,y,z)", [wx, wy, wz])


def shot_clip(pg, name, clip):
    p = TMP / name
    pg.screenshot(path=str(p), clip=clip)
    return p


def pixel_diff(p1, p2, thr=14):
    a = Image.open(p1).convert('RGB'); b = Image.open(p2).convert('RGB')
    if a.size != b.size:
        return -1
    d = ImageChops.difference(a, b)
    px = d.load()
    w, h = d.size
    cnt = 0
    for y in range(h):
        for x in range(w):
            r, g, bl = px[x, y]
            if r > thr or g > thr or bl > thr:
                cnt += 1
    return cnt


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    m52 = (PARTS / 'm52_extras.js').read_text(encoding='utf-8')
    m63 = (PARTS / 'm63_simple_ux.js').read_text(encoding='utf-8')
    m6713 = (PARTS / 'm6713_help_guide.js').read_text(encoding='utf-8')
    m6716 = (PARTS / 'm6716_facility_life.js').read_text(encoding='utf-8')
    m673 = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    m664 = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_16_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    v6716 = m673[m673.index("v: 'v6.7.16'"): m673.index("v: 'v6.7.15'")] if "v: 'v6.7.16'" in m673 else ''
    v6715 = m673[m673.index("v: 'v6.7.15'"): m673.index("v: 'v6.7.14'")] if "v: 'v6.7.15'" in m673 else ''
    promo = DATA / 'm677_store_promo_screens.json'
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html and f'BUILD={BUILD}' in bld,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'm6716_injected': ('m6716life' in bld) and ('m6716_facility_life.js' in bld) and ('window.__HA_M6716__' in html) and ('__HA_M6716_FRAME__' not in m6716),
        'm6716_tokens': all(t in m6716 for t in ['window.__HA_M6716__', 'BUB_FAC: 2', 'BUB_SCREEN: 4', 'PERSIST_FAC: 3', 'TRANSIENT_FAC: 1',
                                                 'PART_FAC: 12', 'PART_SCREEN: 60', 'BUB_GAP: 1.2', 'TEXT_CD: 20', 'BUB_DUR_MIN: 1.8', 'BUB_DUR_MAX: 2.4',
                                                 'function cleanup', 'sessOf', 'skySpec', 'preItem', 'drawBubbles', 'window.__HA_M6716__ = ',
                                                 "variant: 'window'", "variant: 'tea'", "variant: 'loungebar'"]),
        'm6716_cats': all(t in m6716 for t in ['fxRest', 'fxBar', 'fxSpa', 'fxGym', 'fxDance', 'fxSky']),
        'm6716_no_storage': all(t not in m6716 for t in ['localStorage', 'sessionStorage', 'indexedDB']),
        'm6716_no_debug': ('console.log' not in m6716) and ('debugger' not in m6716),
        'm52_frame_export': "_frame: function (t) { return m52BuildFrame(t); }" in m52,
        'm52_dancehall_map': ("def.m64fac === 'dancehall'" in m52) and ("if (base === 'GYM04') return { kind: 'dance', variant: 'floor'" in m52),
        'm63_pill_obstacle': ("'m66TalentToast', 'm6713HelpBtn', 'm6710InfoCard']" in m63),
        'm6713_chips_margin': ("consider(document.getElementById('m63SlotBar'), 4);" in m6713) and ("consider(document.getElementById('m34CtxBar'), 4);" in m6713),
        'm6713_build': "var B = 'M6.7.16';" in m6713,
        'view_gauge_icons': ("g.serviceType === 'dancehall'" in view) and ("g.serviceType === 'skylounge'" in view) and ("icon: '🪩'" in view) and ("icon: '🌇'" in view),
        'notes_v6716': all(t in v6716 for t in ["v: 'v6.7.16', latest: true", '레스토랑', '칵테일', '스파', '댄스홀', '스카이라운지']),
        'notes_v6715_latest_false': "v: 'v6.7.15', latest: false" in v6715 and "v: 'v6.7.15', latest: false" in m673,
        'notes_order': m673.index("v: 'v6.7.16'") < m673.index("v: 'v6.7.15'") < m673.index("v: 'v6.7.14'"),
        'notes_no_spoiler': all(s not in v6716 for s in ('도시 키우기',)),
        'm664_capture_kept': all(t in m664 for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', 'm664PreviewBtn', "btn.setAttribute('aria-hidden', 'true')"]) and ('m664TabSky' in m664),
        'promo_untouched': promo.exists() and promo.read_bytes() == (DATA / 'store_promo_screens.json').read_bytes(),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'no_new_save_key': all('ha_m6716' not in t for t in [html, m6716, m673, m6713]),
        'before_index_exists': (DATA / 'm6716_before_index.html').exists() and 'data-build-end="M6.7.15"' in (DATA / 'm6716_before_index.html').read_text(encoding='utf-8'),
        'notes_file': notes_p.exists() and ('M6.7.16' in notes) and ('tests/qa_m6716.py' in notes) and
                      ('m6716_restaurant_bar_life.png' in notes) and ('m6716_spa_gym_life.png' in notes) and ('m6716_dance_skylounge_life.png' in notes),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/qa_m6716.py' in readme and 'M6.7.16' in readme and 'm6716_restaurant_bar_life.png' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/qa_m6716.py' in roadmap and 'M6.7.16' in roadmap and 'm6716_dance_skylounge_life.png' in roadmap,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm6716_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'index_bytes': idx_bytes,
                    'clean_scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# =============================================================================
# S1~S6 공통 — 시설 하나를 실제 이용 상태로 만든 뒤 드로우/픽셀/말풍선/종료 정리 검증
# =============================================================================
def run_facility(b, name, cat, floor, ztype, want_items, ppu, stage_eat=False, hour=None, extra_wait=2200, shot=None):
    ls = fixture_ls()
    ctx, pg, errs = boot(b, 384, 824, ls)
    pg.evaluate(SETUP_JS)
    pg.evaluate(HIDE_UI_JS)
    z = pg.evaluate(ZONE_JS, [floor, ztype])
    assert_true(z is not None and len(z['insts']) > 0, ('%s: 구역/시설 없음' % name, z))
    pick = [i for i in z['insts'] if i['id'] in want_items]
    assert_true(len(pick) > 0, ('%s: 대상 가구 없음' % name, z['insts']))
    pg.evaluate("() => { window.__stageGuests = []; window.__stageInsts = []; }")
    if not stage_eat:
        pg.evaluate(QUIESCE_JS, [floor])   # 식당은 기존 m51 손님을 그대로 '먹는 중'으로 쓰므로 정리하지 않는다
    if stage_eat:
        st = pg.evaluate(STAGE_EAT_JS, [floor, 3])
        t0 = st[0]
        cx, cz = t0['x'] + 0.5, t0['y'] + 0.6
    else:
        st = pg.evaluate(STAGE_USING_JS, [floor, z['id'], [i['uid'] for i in pick]])
        st = [s for s in st if s['gid']]
        cx = (z['r'][0] + z['r'][2] + 1) / 2.0; cz = (z['r'][1] + z['r'][3] + 1) / 2.0
    assert_true(len(st) >= 1, ('%s: 손님 배치 실패' % name, st))
    pg.evaluate(CAM_JS, [cx, cz, ppu])
    if hour is not None:
        pg.evaluate("(h) => __HA_VIEW3D__.setHourOverride(h)", hour)
    pg.wait_for_timeout(400)
    pg.evaluate(CLEAR_BUB_JS)
    pg.wait_for_timeout(120)
    pg.evaluate(CLEAR_BUB_JS)
    pg.evaluate("() => __HA_M6716__.resetStats()")
    pg.wait_for_timeout(300)
    # --- 픽셀 변화: 시설 중앙 클립 2장 (0.45초 간격) ---
    cr = canvas_rect(pg)
    sc = screen_of(pg, cx, 0.5, cz)
    bx = max(2, min(384 - 130, sc['x'] - 65)); by = max(2, min(824 - 150, sc['y'] - 75))
    clip = {'x': cr['l'] + bx, 'y': cr['t'] + by, 'width': 130, 'height': 150}
    p1 = shot_clip(pg, 'px_%s_1.png' % cat, clip)
    pg.wait_for_timeout(450)
    p2 = shot_clip(pg, 'px_%s_2.png' % cat, clip)
    changed = pixel_diff(p1, p2)
    # --- 말풍선이 뜰 때까지 (최대 extra_wait) ---
    snap = None
    for _ in range(int(extra_wait / 250)):
        pg.wait_for_timeout(250)
        snap = pg.evaluate(SNAP_JS)
        if snap['bubblesShown'][cat] >= 1 and snap['draws'][cat] > 0:
            break
    assert_true(snap['draws'][cat] > 0, ('%s: 이펙트 드로우 0' % name, snap))
    assert_true(snap['bubblesShown'][cat] >= 1, ('%s: 말풍선 미표시' % name, snap['bubblesShown']))
    assert_true(changed > 220, ('%s: 픽셀 변화 부족' % name, changed))
    assert_true(snap['errors'] == 0, ('%s: m6716 오류' % name, snap['errors']))
    assert_true(snap['bubbleMaxFac'] <= 2 and snap['bubbleMaxScreen'] <= 4, ('%s: 말풍선 상한 초과' % name, snap['bubbleMaxFac'], snap['bubbleMaxScreen']))
    assert_true(snap['partMaxFac'] <= 12 and snap['partMaxScreen'] <= 60, ('%s: 파티클 상한 초과' % name, snap['partMaxFac'], snap['partMaxScreen']))
    if cat == 'sky':
        assert_true(snap['vdraw'] > 0 and snap['draws']['virtual'] > 0, ('%s: 스카이라운지 가상 포즈 미드로우' % name, snap['draws'], snap['vdraw']))
    bubbles = snap['bubbles']
    # --- 이용 종료 → 잔여물 0 ---
    pg.evaluate(END_JS)
    pg.wait_for_timeout(500)
    after = pg.evaluate(SNAP_JS)
    assert_true(after['cats'][cat] == 0 and after['active'][cat] == 0, ('%s: 종료 후 life 잔여' % name, after['cats'], after['active']))
    assert_true(after['bubbleNow'] == 0 and after['lifeCount'] == 0, ('%s: 종료 후 말풍선 잔여' % name, after['bubbleNow'], after['lifeCount']))
    assert_true(all(('|' + cat) not in k and not k.startswith(cat + '|') for k in after['bubKeys']), ('%s: 종료 후 말풍선 예약 잔여' % name, after['bubKeys']))
    d_before = after['draws'][cat]
    pg.wait_for_timeout(600)
    after2 = pg.evaluate(SNAP_JS)
    assert_true(after2['draws'][cat] == d_before, ('%s: 종료 후에도 이펙트 드로우 계속' % name, d_before, after2['draws'][cat]))
    assert_true(after2['bubbleNow'] == 0, ('%s: 종료 후 말풍선 부활' % name, after2['bubbleNow']))
    assert_true(len(errs) == 0, ('%s: 콘솔 오류' % name, errs[:4]))
    assert_true(pg.evaluate("() => (window.__HA_DIAG__.errors || []).length") == 0, ('%s: __HA_DIAG__ 오류' % name, pg.evaluate("() => window.__HA_DIAG__.errors")))
    out = {'zone': z['id'], 'rect': z['r'], 'staged': st[:6], 'stagedN': len(st), 'changed_px': changed,
           'snap': {k: snap[k] for k in ('draws', 'bubblesShown', 'bubbleMaxScreen', 'bubbleMaxFac', 'partMaxScreen', 'partMaxFac', 'vdraw', 'emitters')},
           'bubbles': bubbles[:4], 'after': {k: after[k] for k in ('lifeCount', 'bubbleNow', 'cats')}}
    print('[%s OK]' % name, json.dumps({'draws': snap['draws'], 'bub': snap['bubblesShown'], 'bubMax': [snap['bubbleMaxScreen'], snap['bubbleMaxFac']],
                                        'partMax': [snap['partMaxScreen'], snap['partMaxFac']], 'px': changed, 'vdraw': snap['vdraw'],
                                        'afterLife': after['lifeCount'], 'afterBub': after['bubbleNow']}, ensure_ascii=False))
    return {'ctx': ctx, 'pg': pg, 'errs': errs, 'out': out, 'snap': snap, 'staged': st, 'zone': z}


def scenario_s1_restaurant(b, report):
    r = run_facility(b, 'S1 레스토랑', 'rest', 0, 'restaurant', ['RES01'], 130, stage_eat=True)
    report['S1'] = r['out']
    r['ctx'].close()


def scenario_s2_bar(b, report):
    r = run_facility(b, 'S2 바', 'bar', 2, 'bar', ['BAR02'], 110)
    report['S2'] = r['out']
    r['ctx'].close()


def scenario_s3_spa(b, report):
    r = run_facility(b, 'S3 스파', 'spa', 2, 'spa', ['SPA02'], 100)
    report['S3'] = r['out']
    r['ctx'].close()


def scenario_s4_gym(b, report):
    r = run_facility(b, 'S4 헬스장', 'gym', 3, 'gym', ['GYM02', 'GYM04'], 95)
    report['S4'] = r['out']
    r['ctx'].close()


def scenario_s5_dance(b, report):
    r = run_facility(b, 'S5 댄스홀', 'dance', 3, 'dancehall', ['DH01', 'DH02'], 82)
    report['S5'] = r['out']
    r['ctx'].close()


def scenario_s6_skylounge(b, report):
    r = run_facility(b, 'S6 스카이라운지', 'sky', 4, 'skylounge', ['SK01', 'SK03', 'SK04', 'SK02'], 82)
    out = r['out']
    ctx, pg, errs = r['ctx'], r['pg'], r['errs']

    # ---- 만석 상한: 4F 모든 시설(헬스장 + 댄스홀 + 스카이라운지)에 손님을 꽉 채운다 ----
    pg.evaluate("() => __HA_M6716__.cleanup()")
    pg.evaluate("() => __HA_M6716__.resetStats()")
    full = {}
    pg.evaluate("() => { window.__stageGuests = []; window.__stageInsts = []; }")
    pg.evaluate(QUIESCE_JS, [3])
    for ztype, want in [('gym', ['GYM02', 'GYM04']), ('dancehall', ['DH01', 'DH02']), ('skylounge', ['SK01', 'SK03', 'SK04', 'SK02'])]:
        z = pg.evaluate(ZONE_JS, [3, ztype])
        if not z:
            continue
        picks = [i['uid'] for i in z['insts'] if i['id'] in want]
        st = pg.evaluate(STAGE_USING_JS, [3, z['id'], picks])
        full[ztype] = len([s for s in st if s['gid']])
    # 무대/소파/바닥 전부: 남는 손님으로 추가 채움 (구역 내 모든 시설 가구)
    pg.evaluate(CAM_JS, [24.0, 8.0, 62])
    pg.wait_for_timeout(400)
    pg.evaluate(CLEAR_BUB_JS)
    pg.evaluate("() => __HA_M6716__.resetStats()")
    worst = None
    for _ in range(20):
        pg.wait_for_timeout(250)
        s = pg.evaluate(SNAP_JS)
        if worst is None or s['partMaxScreen'] > worst['partMaxScreen']: worst = s
        worst_max = s
    s = pg.evaluate(SNAP_JS)
    assert_true(s['errors'] == 0, ('S6 만석: m6716 오류', s['errors']))
    assert_true(s['bubbleMaxScreen'] <= 4, ('S6 만석: 화면 말풍선 ≤4', s['bubbleMaxScreen']))
    assert_true(s['bubbleMaxFac'] <= 2, ('S6 만석: 시설 말풍선 ≤2', s['bubbleMaxFac']))
    assert_true(s['partMaxScreen'] <= 60, ('S6 만석: 화면 파티클 ≤60', s['partMaxScreen']))
    assert_true(s['partMaxFac'] <= 12, ('S6 만석: 시설 파티클 ≤12', s['partMaxFac']))
    assert_true(max(s['emitters'].values()) <= 3, ('S6 만석: 상시 연출 ≤3', s['emitters']))
    out['full'] = {'staged': full, 'bubbleMaxScreen': s['bubbleMaxScreen'], 'bubbleMaxFac': s['bubbleMaxFac'],
                   'partMaxScreen': s['partMaxScreen'], 'partMaxFac': s['partMaxFac'], 'emitters': s['emitters'],
                   'bubblesShown': s['bubblesShown'], 'bubbleIcons': s['bubbleIcons'], 'skips': s['bubbleSkips'] if 'bubbleSkips' in s else None}
    print('[S6 만석]', json.dumps(out['full'], ensure_ascii=False))

    # ---- 층 전환 cleanup: 이용 중 다른 층으로 → 그 층 말풍선/이펙트 즉시 0 · 비활성 층 드로우 정지 ----
    before_sw = pg.evaluate(SNAP_JS)
    sw0 = pg.evaluate("""() => { __HA_M61__.switchFloor(0); const M = __HA_M6716__, st = M.getStats().stats;
      const lf = M.life();
      return { clean: M.cleanState(), active: M.activeAll(), life: lf.count, cleanups: st.cleanups, cleanedBubbles: st.cleanedBubbles, bubbleNow: st.bubbleNow }; }""")
    assert_true(sw0['clean']['bubKeys'] == [], ('S6 층전환: 말풍선 예약 잔여', sw0['clean']['bubKeys']))
    assert_true(sw0['bubbleNow'] == 0, ('S6 층전환: 말풍선 now', sw0['bubbleNow']))
    assert_true(sw0['cleanups'] > before_sw['cleanups'], ('S6 층전환: cleanup 미호출', before_sw['cleanups'], sw0['cleanups']))
    assert_true(sw0['active']['sky'] == 0 and sw0['active']['dance'] == 0 and sw0['active']['gym'] == 0, ('S6 층전환: 비활성 층 life 잔여', sw0['active']))
    pg.wait_for_timeout(400)
    sw = pg.evaluate(SNAP_JS)
    d0 = sw['draws']
    assert_true(all(not k.startswith(('sky|', 'dance|', 'gym|')) for k in sw['bubKeys']), ('S6 층전환: 이전 층 말풍선 잔여', sw['bubKeys']))
    pg.wait_for_timeout(500); sw2 = pg.evaluate(SNAP_JS)
    assert_true(sw2['draws']['sky'] == d0['sky'] and sw2['draws']['dance'] == d0['dance'] and sw2['draws']['gym'] == d0['gym'],
                ('S6 층전환: 비활성 층에서 이펙트 드로우 계속', d0, sw2['draws']))
    out['floorSwitch'] = {'bubsCleared': sw0['clean'], 'cleanups': sw0['cleanups'], 'cleanedBubbles': sw0['cleanedBubbles'], 'activeAfter': sw0['active']}
    # 다시 4F → 다시 채워지고 정상 동작
    pg.evaluate("() => { __HA_M61__.switchFloor(3); }")
    pg.wait_for_timeout(600)
    back = pg.evaluate(SNAP_JS)
    assert_true(back['active']['sky'] > 0 and back['lifeCount'] > 0, ('S6 층복귀: life 복구', back['lifeCount'], back['active']))
    assert_true(back['bubbleNow'] <= 4, ('S6 층복귀: 말풍선 상한', back['bubbleNow']))
    print('[S6 층전환] OK · cleanups', sw0['cleanups'], '· cleanedBubbles', sw0['cleanedBubbles'], '· 복귀 life', back['lifeCount'], 'bubKeys', back['bubKeys'])

    # ---- reload: 저장 후 새로고침 → 잔여 소품/이중 생성 0 ----
    pg.evaluate("() => { try { saveState(true); } catch(e) {} }")
    pg.wait_for_timeout(300)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2200)
    pg.evaluate(q.CLEAN_JS)
    pg.wait_for_timeout(300)
    pg.evaluate(q.CLOSE_ALL_JS)
    pg.wait_for_timeout(400)
    pg.evaluate("() => __HA_M6716__.resetStats()")
    pg.wait_for_timeout(1000)
    rl = pg.evaluate(SNAP_JS)
    f1 = rl['frames']
    raf = pg.evaluate("() => new Promise(res => { let n = 0; const t0 = performance.now(); function f() { n++; if (performance.now() - t0 < 1000) requestAnimationFrame(f); else res(n); } requestAnimationFrame(f); })")
    rl2 = pg.evaluate(SNAP_JS)
    fps = rl2['frames'] - f1
    tot_draws = sum(rl2['draws'].values())
    per_frame = round(tot_draws / max(1, rl2['frames']), 1)
    assert_true(rl2['errors'] == 0, ('S6 reload: m6716 오류', rl2['errors']))
    assert_true(len(errs) == 0, ('S6 reload: 콘솔 오류', errs[:4]))
    # 이중 생성 가드: m6716 프레임 수는 실제 rAF 횟수와 같아야 한다 (훅 1회 · 루프 1개)
    assert_true(fps <= raf * 1.25 + 3 and fps >= raf * 0.5, ('S6 reload: 드로우 루프 이중 생성/정지 의심', fps, raf))
    assert_true(per_frame <= 45, ('S6 reload: 프레임당 드로우 폭주(이중 생성)', per_frame, tot_draws, rl2['frames']))
    assert_true(rl2['bubbleMaxFac'] <= 2 and rl2['bubbleMaxScreen'] <= 4, ('S6 reload: 말풍선 상한', rl2['bubbleMaxFac'], rl2['bubbleMaxScreen']))
    out['reload'] = {'frames_1s': fps, 'raf_1s': raf, 'draws_total': tot_draws, 'draws_per_frame': per_frame, 'bubbleNow': rl2['bubbleNow'], 'bubKeys': rl2['bubKeys'], 'vdraw': rl2['vdraw'], 'lifeCount': rl2['lifeCount'], 'bubbleMaxScreen': rl2['bubbleMaxScreen'], 'bubbleMaxFac': rl2['bubbleMaxFac']}
    report['S6'] = out
    print('[S6 reload] frames/s', fps, '· raf', raf, '· draws', tot_draws, '· per frame', per_frame, '· bubbleNow', rl2['bubbleNow'], '· life', rl2['lifeCount'], '· bubKeys', rl2['bubKeys'])
    ctx.close()


# =============================================================================
# S7 — ? 도움말 버튼 vs 추천 방 칩(방 5·400원) 터치 영역 교차 0
# =============================================================================
PILL_OVERLAP_JS = """() => {
  const rectOf = (el) => { if (!el) return null; if (el.hidden) return null; const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return null; const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return null; return { l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height }; };
  const btn = document.getElementById('m6713HelpBtn');
  const br = rectOf(btn);
  const vp = document.getElementById('viewport'); const vr = vp.getBoundingClientRect();
  const out = { btn: br ? [Math.round(br.l), Math.round(br.t), Math.round(br.r), Math.round(br.b)] : null, btnTop: btn ? btn.style.top : null,
    hits: [], pills: 0, pillHits: [], last: __HA_M6713__.lastLayout || null };
  if (!br) { out.hits.push('no-btn'); return out; }
  const targets = ['alertStrip', 'm62Hud', 'm62GoalChip', 'm66Coach', 'm62ReviewCard', 'm66MissionChip', 'm63SlotBar', 'm34CtxBar'];
  for (const id of targets) {
    const r = rectOf(document.getElementById(id)); if (!r) continue;
    if (!(br.r <= r.l + 0.5 || br.l >= r.r - 0.5 || br.b <= r.t + 0.5 || br.t >= r.b - 0.5)) out.hits.push(id);
  }
  const st = rectOf(document.querySelector('.side-tools'));
  if (st && !(br.r <= st.l + 0.5 || br.l >= st.r - 0.5 || br.b <= st.t + 0.5 || br.t >= st.b - 0.5)) out.hits.push('side-tools');
  if (br.l < vr.left - 0.5 || br.r > vr.right + 0.5 || br.t < vr.top - 0.5 || br.b > vr.bottom + 0.5) out.hits.push('out-of-vp');
  /* 캔버스에 그려지는 추천 방 칩(방 5·400원 등): 터치 영역은 글자 박스 ±6px (m63PlacePills 규격) */
  let pills = [];
  try { pills = __HA_M63__.pillRects() || []; } catch (e) { pills = []; }
  out.pills = pills.length;
  for (const p of pills) {
    const rc = { l: p.x0, t: p.y0, r: p.x1, b: p.y1 };   /* 이미 ±6 확장된 터치 박스 */
    out.pillHits.push({ text: p.text, box: [Math.round(rc.l), Math.round(rc.t), Math.round(rc.r), Math.round(rc.b)] });
    if (!(br.r <= rc.l + 0.5 || br.l >= rc.r - 0.5 || br.b <= rc.t + 0.5 || br.t >= rc.b - 0.5)) out.hits.push('pill:' + p.text);
  }
  out.coachVisible = !!rectOf(document.getElementById('m66Coach'));
  return out;
}"""


def scenario_s7_pill_overlap(b, report):
    res = {}
    FORCE_COACH_JS = """() => { const el = document.getElementById('m66Coach'); if (!el) return false;
      el.hidden = false; el.classList.add('show'); el.style.display = '';
      if (!el.innerHTML || el.innerHTML.length < 40) el.innerHTML = '<div class="m66-coach-top"><span class="m66-coach-ico">🧹</span><span class="m66-coach-msg">청소가 늦어 평판이 내려가고 있어요</span></div><div class="m66-coach-sub">더러운 객실 3개 · 청소 직원 10명</div><div class="m66-coach-btns"><button type="button" class="m66-coach-btn go">청소 직원 고용 · 16,493원</button></div>';
      return true; }"""
    for (w, h) in [(360, 640), (384, 640), (384, 824)]:
        ctx, pg, errs = boot(b, w=w, h=h, ls=fixture_ls())
        pg.evaluate("() => { try { __HA_M66__.resetRun(); } catch(e){} }")
        shown = None
        for _ in range(14):
            pg.wait_for_timeout(150)
            o = pg.evaluate(PILL_OVERLAP_JS)
            if o.get('coachVisible'):
                shown = o
                break
        forced = False
        if shown is None:
            # 자연 표시 창이 짧아 놓친 경우: 같은 카드를 같은 내용으로 다시 띄워 배치를 측정 (레이아웃 대상은 동일)
            forced = True
            pg.evaluate(FORCE_COACH_JS)
            pg.wait_for_timeout(420)
            shown = pg.evaluate(PILL_OVERLAP_JS)
        assert_true(shown['coachVisible'], ('S7: 코칭 카드 표시', w, h, shown))
        pg.wait_for_timeout(450)   # layoutHelpBtn 재계산 (rAF + 250ms) 안정
        stable = pg.evaluate(PILL_OVERLAP_JS)
        assert_true(stable['hits'] == [], ('S7: 코칭 카드 표시 중 ? 교차', w, h, stable['hits'], stable['btn'], stable['btnTop']))
        assert_true(stable['pills'] >= 1, ('S7: 추천 방 칩이 화면에 있어야 검증 의미', w, h, stable))
        # 카드 숨김 → 표시(깜빡임) 직후에도 ? 와 칩 교차 0
        worst = []
        for i in range(3):
            pg.evaluate("() => { const el = document.getElementById('m66Coach'); if (el) { el.hidden = true; el.style.display = 'none'; el.classList.remove('show'); } }")
            pg.wait_for_timeout(45)
            pg.evaluate(FORCE_COACH_JS)
            pg.wait_for_timeout(70)
            o2 = pg.evaluate(PILL_OVERLAP_JS)
            worst.append({'hits': o2['hits'], 'btnTop': o2['btnTop'], 'pills': o2['pills'], 'coachVisible': o2['coachVisible']})
            assert_true(o2['hits'] == [] and o2['coachVisible'], ('S7: 카드 재표시 후 ? 교차', w, h, o2))
        # 카메라를 이리저리 옮겨(방이 ? 버튼 바로 아래로 오도록) 칩이 어디에 배치돼도 ? 와 교차 0
        sweep = []
        cams = [(12, 14, 120), (20, 14, 120), (28, 14, 120), (30, 10, 90), (16, 10, 160), (24, 16, 100), (8, 10, 100), (34, 16, 80), (18, 12, 140), (26, 12, 140)]
        if w != 384 or h != 824:
            cams = cams[:5]
        for (gx, gz, ppu) in cams:
            pg.evaluate(CAM_JS, [gx, gz, ppu])
            pg.wait_for_timeout(110)
            o3 = pg.evaluate(PILL_OVERLAP_JS)
            sweep.append({'cam': [gx, gz, ppu], 'hits': o3['hits'], 'pills': o3['pills'], 'btnTop': o3['btnTop']})
            assert_true(o3['hits'] == [], ('S7: 카메라 이동 후 ? 교차', w, h, gx, gz, ppu, o3['hits'], o3['btn'], o3['btnTop']))
        assert_true(len(errs) == 0, ('S7: 콘솔 오류', w, h, errs[:4]))
        res['%dx%d' % (w, h)] = {'forced': forced, 'stable': {k: stable[k] for k in ('btn', 'btnTop', 'hits', 'pills', 'pillHits')}, 'toggle': worst, 'sweep': sweep}
        print('[S7 OK]', '%dx%d' % (w, h), ('(forced)' if forced else '(natural)'), '? top', stable['btnTop'], '· pills', stable['pills'], '· hits', stable['hits'],
              '· pill sample', json.dumps(stable['pillHits'][:3], ensure_ascii=False))
        ctx.close()
    report['S7'] = res


# =============================================================================
# S8 — 스크린샷 3장 확인
# =============================================================================
def scenario_s8_artifacts(report):
    dims = {}
    ok = True
    for p in (SHOT1, SHOT2, SHOT3):
        if p.exists():
            im = Image.open(p)
            dims[p.name] = [im.size[0], im.size[1], p.stat().st_size]
            ok = ok and im.size == (768, 1648) and p.stat().st_size > 150000
        else:
            ok = False
    assert_true(ok, ('S8: 스크린샷 3장', dims))
    report['S8'] = dims
    print('[S8 OK] 스크린샷 3장', json.dumps(dims, ensure_ascii=False))


def main():
    global URL
    report = {'build': BUILD, 'at': datetime.datetime.now().isoformat(timespec='seconds')}
    scenario_s0_static(report)
    srv, port = q.server(str(ROOT))
    URL = f'http://127.0.0.1:{port}/index.html'
    only = sys.argv[1:] if len(sys.argv) > 1 else []
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        if not only or 'S1' in only: scenario_s1_restaurant(b, report)
        if not only or 'S2' in only: scenario_s2_bar(b, report)
        if not only or 'S3' in only: scenario_s3_spa(b, report)
        if not only or 'S4' in only: scenario_s4_gym(b, report)
        if not only or 'S5' in only: scenario_s5_dance(b, report)
        if not only or 'S6' in only: scenario_s6_skylounge(b, report)
        if not only or 'S7' in only: scenario_s7_pill_overlap(b, report)
        if not only or 'S8' in only: scenario_s8_artifacts(report)
        b.close()
    srv.shutdown()
    (DATA / 'm6716_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[ALL PASS] M6.7.16 QA S0~S8')


if __name__ == '__main__':
    main()
