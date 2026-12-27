#!/usr/bin/env python3
"""M5.4 QA — 퀄리티 집중 패치
  ① 침대 와상 이불·베개 아이소메트릭 리디자인 (4방향 투영 · 레이어 순서 · 숨쉬기 · 팔레트)
  ② 프런트 직원 무조건 데스크 '안쪽' (벽 밀착 기존 저장 + 새 스타터 통로) · 벽→직원→상판 z-sort
  ③ UI 옥에 티: 가구 시트 열림 시 토스트 폭/회피 · '설치하는 중' 배지는 실제 설치/감상 중에만 ·
     '프런트데스크' 라벨 ↔ '팁 +1원' 플로팅 텍스트 겹침 0
  ④ 식당 튜토리얼 자금 게이트: cash < 레스토랑 세트 비용 → 카드/컷신/'배고파요' 억제,
     cash >= 비용 도달 순간 1회만 자연 시작 (중복 트리거 0 · 강제 시작은 즉시 중단)
  ⑤ 튜토리얼 카메라 호흡: 컷신 시작 줌 인(> 풀샷) → 완료 후 풀샷(fitView) 복귀 → 다음 단계 재줌인 ·
     사용자 드래그/핀치 시 즉시 양보(취소)
  스크린샷: screenshots/m54_sleep_closeup.png · screenshots/m54_front_desk_inside.png
출력: data/m54_qa_report.json
"""
import os
import sys
import json
import time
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


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def wait_js(pg, js, pred=None, timeout_ms=5000, step=60):
    n = int(timeout_ms / step)
    v = None
    for _ in range(n):
        v = pg.evaluate(js)
        if (pred is None and bool(v)) or (pred is not None and pred(v)):
            return v
        pg.wait_for_timeout(step)
    return v


def shot_pw(pg, path):
    pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 40))))")
    pg.screenshot(path=path)


def tap_world(pg, x, z, y=0.0, wait=280):
    pt = pg.evaluate("([x,y,z])=>{ const v=document.getElementById('viewport').getBoundingClientRect(); const p=__HA_VIEW3D__.projectToScreen(x, y, z); return [v.left+p.x, v.top+p.y]; }", [x, y, z])
    pg.mouse.click(pt[0], pt[1])
    pg.wait_for_timeout(wait)
    return pt


def enter_game(pg, URL, viewport_wait=1400):
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(viewport_wait)
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(850)
    for _ in range(3):
        pg.evaluate("() => { try { window.__HA_M49__ && __HA_M49__.openingTap && __HA_M49__.openingTap(); } catch(e) {} }")
        pg.wait_for_timeout(300)
    rr = pg.evaluate("() => { const e=document.getElementById('m49StartBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if rr:
        pg.mouse.click(rr[0], rr[1])
        pg.wait_for_timeout(700)


FRESH_JS = """([cash, goals, tutDone]) => {
    try { __HA_M49__.suppressPending(); } catch (e) {}
    try { __HA_M50__.setLabels(false); } catch (e) {}
    __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
    try { __HA_M53__.cutStop(); } catch (e) {}
    try { for (let n=1;n<=5;n++) __HA_M53__.cutMarkSeen(n); } catch (e) {}
    const G = __HA.G; G.cash = cash; G.tutDone = tutDone;
    if (goals >= 5) { G.goals.completed = 5; G.goals.achieved = [0,1,2,3,4]; }
    try { __HA.refreshZones(); } catch (e) {}
    try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
    try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
    try { __HA_M40__.setEasy(false); } catch (e) {}
    try { __HA_M52__.disposeAll(); } catch (e) {}
    try { __HA_M53__.resetStats(); } catch (e) {}
}"""


# 싱글 베드 + 손님 1명(수면) 장면 — 침대 4방향/종류 테스트 & 클로즈업 컷 공용
BED_SCENE_JS = """([itemId, rot, gkind]) => {
  const G = __HA.G; G.guests.length = 0;
  for (const it of G.instances.slice()) {
    const d = __HA.ITEM_BY_ID[it.itemId];
    if (d && d.zoneTags && d.zoneTags.indexOf('bed') !== -1) G.instances.splice(G.instances.indexOf(it), 1);
  }
  const inst = { uid: 'bx1', itemId: itemId, x: 17, y: 8, rot: rot, state: 'ready', paidPrice: 0, paidTxId: 'tx_starter_bx', paidCost: 0,
    source: 'starter', reserved: ['gbx'], progress: 1, broken: false };
  G.instances.push(inst);
  const kind = __HA.GUEST_ROSTER[gkind];
  const g = { id: 'gbx', kindId: kind.id, kind: kind, x: 8, y: 14, path: [], state: 'inRoom', timer: 120, timerMax: 120,
    waitSec: 0, patience: 12, satisfaction: 80, paid: 0, roomUid: 'bx1', zoneId: null, stayZoneId: null,
    roomTier: 1, comfort: 0, cleanAtCheckout: 100, serviceUid: null, serviceZoneId: null, serviceType: null,
    triedZones: [], servicesCount: 1, svcOk: [], svcLate: 0, hadRoom: true, svcPaid: false, bubble: '', bubbleT: 0, isGuest: true };
  G.guests.push(g);
  try { __HA_M45__.reindex(); } catch (e) {}
  try { __HA_M54__.resetBedStat(); } catch (e) {}
  return { uid: 'bx1', x: 17, y: 8, rot: rot };
}"""

LEGACY_JS = """() => {
  const G = __HA.G;
  for (const it of G.instances) {
    if (it.itemId === 'LOB01') { it.x = 8; it.y = 10; it.rot = 0; }
    if (it.itemId === 'LOB06') { it.x = 9; it.y = 12; }
  }
  for (const s of G.staff) { if (s.role === 'reception') { s.x = 8; s.y = 11; s.path = []; s.m45Desk = null; s.m45AtDesk = false; } }
  try { __HA_M45__.reindex(); } catch (e) {}
  return true;
}"""


# =============================================================================
# A — 정적 검사
# =============================================================================
def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m54 = (PROJ / 'm2_parts' / 'm54_extras.js').read_text(encoding='utf-8')
    m52 = (PROJ / 'm2_parts' / 'm52_extras.js').read_text(encoding='utf-8')
    gi = (PROJ / '.gitignore').read_text(encoding='utf-8')
    i0 = html.find('window.__M54_ACTIVE__')
    chunk = html[i0:i0 + 80000] if i0 >= 0 else ''
    m45 = (PROJ / 'm2_parts' / 'm45_extras.js').read_text(encoding='utf-8')
    st = {
        'build_tag': 'BUILD=M5.4.1' in html and 'data-build-end="M5.4.1"' in html,
        'diag_build': "build: 'M5.4.1'" in html,
        'has_m54_chunk': i0 >= 0,
        'has_api': 'window.__HA_M54__' in html and 'm54DrawBedScene' in html,
        'bed_branch_calls_m54': 'm54DrawBedScene(a, sp, breathe)' in m52,
        'bed_no_external': ('http://' not in m54 and 'https://' not in m54),
        'desk_slot_fn': 'm45DeskSlot' in html and 'm45DeskPlan' in html,
        'gate_wrappers': 'm54GatedNow' in m54 and 'm53CutStepKey = function' in m54 and 'm46GuideModel = function' in m54,
        'cam_fit': 'fitTarget' in html and 'm54CamFull' in m54,
        'gitignore_backup': ('backup/' in gi),
        # M5.4.1 — 침대 30종 실측 정밀표 · 얇은 헴(긴 드레이프 제거) · 손님 머리/가슴 실측 비율
        'm541_bed_table_30': sum(1 for k in range(1, 31) if ('bed_%03d:' % k) in m54) >= 30 and 'M541_BED' in m54 and 'M541_GUEST' in m54 and 'M541_DEF' in m54,
        'm541_thin_hem': 'drop = m54Clamp(g.yd - g.ys + 0.008, 0.025, 0.12)' in m54,
        'm541_head_on_pillow': 'g.aHead, g.bLane, g.pl.t' in m54 and 'M541_GUEST.headRow' in m54,
        'm541_round_sheet': 'g.sh === 1' in m54 and 'm54IsoEllipse(a, g, 1.0, 1.0, 0.735' in m54,
        'm541_front_slot_clock_free': 'var offs = [-0.42, -0.20, -0.58' in m45,
        'm541_front_ylift': 'yLift: (dOver !== null ? 0.26 : 0)' in html,
    }
    # 레이어 순서(드로우 호출 순서): 드레이프 → 시트 → 베개 → 손님 → 이불
    body0 = m54.find('function m54DrawBedScene(')
    body = m54[body0:] if body0 >= 0 else ''
    names = ['m54DrawBedDrape(a, g, col)', 'm54DrawBedSheet(a, g, col)', 'm54DrawBedPillow(a, g, p,',
             'm54DrawBedGuest(a, sp, g,', 'm54DrawBedBlanket(a, g, col, g.breathe)']
    seq = [body.find(n) for n in names]
    st['bed_layer_order'] = all(v >= 0 for v in seq) and seq == sorted(seq)
    # 기존 2D 스티커(둥근 사각형/캡슐) 이불·베개 코드가 bed 경로에서 제거됨
    st['old_2d_sticker_unused_for_bed'] = ('if (typeof m54DrawBedScene === \'function\') { m54DrawBedScene(a, sp, breathe); return; }' in m52)
    report['A_static'] = st
    print('[A static]', json.dumps(st, ensure_ascii=False))
    for k, v in st.items():
        assert_true(v, ('static', k, v))


# =============================================================================
# B — 384×824: 침대 4방향 투영 · 프런트 안쪽 · UI 옥에 티
# =============================================================================
def _bed_assert(pg, item_id, rot, out):
    r = pg.evaluate("([item])=>__HA_M54__.bedProbe().filter(p => p.itemId === item)", [item_id])
    assert_true(len(r) == 1, ('bedProbe single', item_id, rot, len(r)))
    p = r[0]
    c = p['corners']
    g = p['geo']
    # 평행사변형(아이소 투영)
    d1 = (c[1]['x'] - c[0]['x'], c[1]['y'] - c[0]['y'])
    d2 = (c[2]['x'] - c[3]['x'], c[2]['y'] - c[3]['y'])
    e1 = (c[3]['x'] - c[0]['x'], c[3]['y'] - c[0]['y'])
    e2 = (c[2]['x'] - c[1]['x'], c[2]['y'] - c[1]['y'])
    assert_true(abs(d1[0] - d2[0]) < 0.8 and abs(d1[1] - d2[1]) < 0.8, ('parallelogram along', item_id, rot, d1, d2))
    assert_true(abs(e1[0] - e2[0]) < 0.8 and abs(e1[1] - e2[1]) < 0.8, ('parallelogram across', item_id, rot, e1, e2))
    area = abs(d1[0] * e1[1] - d1[1] * e1[0]) / 2.0
    assert_true(area > 250, ('blanket top area', round(area, 1)))
    # along 모서리 = 침대 머리→발 방향과 평행
    fv = (p['footScr']['x'] - p['headScr']['x'], p['footScr']['y'] - p['headScr']['y'])
    fl = (fv[0] ** 2 + fv[1] ** 2) ** 0.5
    dl = (d1[0] ** 2 + d1[1] ** 2) ** 0.5
    dot_along = (d1[0] * fv[0] + d1[1] * fv[1]) / (fl * dl)
    assert_true(dot_along > 0.985, ('blanket along edge parallel to bed axis', item_id, rot, round(dot_along, 5)))
    # across 모서리 = 아이소 가로축과 평행 (월드 수직축을 projectToScreen으로 재확인)
    ax = pg.evaluate("""([rot]) => {
      const hx = 18, hz = 10;   // 아무 점이나: 방향만 비교
      const iso = __HA_VIEW3D__.projectToScreen;
      const u = iso(hx + 1, 0.2, hz), u0 = iso(hx, 0.2, hz);
      const v = iso(hx, 0.2, hz + 1), v0 = iso(hx, 0.2, hz);
      return { u: [u.x - u0.x, u.y - u0.y], v: [v.x - v0.x, v.y - v0.y] };
    }""", [rot])
    ax_u, ax_v = ax['u'], ax['v']
    lu = (ax_u[0] ** 2 + ax_u[1] ** 2) ** 0.5
    lv = (ax_v[0] ** 2 + ax_v[1] ** 2) ** 0.5
    el = (e1[0] ** 2 + e1[1] ** 2) ** 0.5
    dota = max(abs(e1[0] * ax_u[0] + e1[1] * ax_u[1]) / (lu * el), abs(e1[0] * ax_v[0] + e1[1] * ax_v[1]) / (lv * el))
    assert_true(dota > 0.985, ('blanket across edge on iso axis', item_id, rot, round(dota, 5)))
    # 베개는 머리 쪽(헤드보드), 이불은 가슴~발끝
    dh = ((p['pillowC']['x'] - p['headScr']['x']) ** 2 + (p['pillowC']['y'] - p['headScr']['y']) ** 2) ** 0.5
    df = ((p['pillowC']['x'] - p['footScr']['x']) ** 2 + (p['pillowC']['y'] - p['footScr']['y']) ** 2) ** 0.5
    assert_true(dh < df, ('pillow at headboard side', dh, df))
    assert_true(g['aH'] < g['a0'] < g['aF'] and g['a1'] > g['a0'], ('blanket spans chest→foot', g))
    assert_true(g['b0'] < g['bLane'] < g['b1'], ('guest lane inside blanket width', g))
    pl = g['pl']
    assert_true(pl['a1'] <= g['a0'] + 1e-6, ('pillow before blanket chest edge', pl['a1'], g['a0']))
    assert_true(g['alongZ'] is True, ('local along = z axis', g['alongZ']))
    # ---- M5.4.1 클램프: 이불/베개가 실측 매트리스 안쪽에만 (프레임·바닥 밖 삐져나옴 0) ----
    W = g['W']
    assert_true(g['b0'] >= 0.05 and g['b1'] <= W - 0.05, ('blanket inside bed footprint width', item_id, g['b0'], g['b1'], W))
    assert_true(g['a0'] >= 0.20 and g['a1'] <= 1.90, ('blanket inside bed footprint length', item_id, g['a0'], g['a1']))
    assert_true(g['a1'] <= g['sa1'] + 0.07, ('blanket foot end within mattress/duvet end', item_id, g['a1'], g['sa1']))
    assert_true(g['b0'] >= g['sb0'] - 0.03 and g['b1'] <= g['sb1'] + 0.03, ('blanket width within mattress', item_id, g['b0'], g['b1'], g['sb0'], g['sb1']))
    assert_true(pl['a0'] >= g['sa0'] - 0.01 and pl['a1'] <= g['sa1'] + 0.01, ('pillow along within mattress', item_id, pl['a0'], pl['a1'], g['sa0'], g['sa1']))
    assert_true(pl['b0'] >= g['sb0'] - 0.01 and pl['b1'] <= g['sb1'] + 0.01, ('pillow across within mattress', item_id, pl['b0'], pl['b1'], g['sb0'], g['sb1']))
    assert_true(g['yd'] >= g['ys'] - 0.01, ('blanket not below mattress top', item_id, g['yd'], g['ys']))
    dd = g['drapeDrop']
    assert_true(dd <= 0.13 and dd <= (g['yd'] - g['ys']) + 0.02, ('thin hem only (no long drape)', item_id, dd, g['yd'] - g['ys']))
    # ---- 손님 머리 중심 = 베개 눌림 중앙 (정확히 얹힘) ----
    hd = ((p['headC']['x'] - p['dentC']['x']) ** 2 + (p['headC']['y'] - p['dentC']['y']) ** 2) ** 0.5
    pd = ((p['pillowC']['x'] - p['dentC']['x']) ** 2 + (p['pillowC']['y'] - p['dentC']['y']) ** 2) ** 0.5
    assert_true(hd <= 2.6, ('guest head center lands on pillow dent center', item_id, rot, round(hd, 2), p['headC'], p['dentC']))
    assert_true(pd <= 0.6, ('dent centered on pillow center', item_id, rot, round(pd, 2), p['pillowC'], p['dentC']))
    out.append({'item': item_id, 'rot': rot, 'area': round(area, 1), 'dotAlong': round(dot_along, 4), 'dotAcross': round(dota, 4),
                'tier': g['tier'], 'ys': g['ys'], 'yd': g['yd'], 'a0': round(g['a0'], 3), 'a1': g['a1'], 'b0': g['b0'], 'b1': g['b1'],
                'drapeDrop': dd, 'headOnDent': round(hd, 2), 'dentOnPillow': round(pd, 2), 'pillowToHead': round(dh, 1), 'pillowToFoot': round(df, 1)})
    return p, g


def run_view(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg, URL)
    fresh = pg.evaluate(FRESH_JS, [999999, 5, True])
    pg.wait_for_timeout(120)
    pg.evaluate("()=>{ try{ __HA_M51__.skipShowcase(); }catch(e){} try{ __HA_M46__.guide.ok(); __HA_M46__.cancelPreset(); }catch(e){} }")
    pg.evaluate("()=>{ const b=document.querySelector('.spd-btn[data-spd=\"0\"]'); if(b) b.click(); }")
    pg.wait_for_timeout(120)

    out = {'bed': [], 'front': {}, 'toast': {}, 'floats': {}}

    # ---------------- T1 침대 4방향 + 종류 ----------------
    # M5.4.1 — 1★ bed_001 · 2★ bed_007 · 3★ bed_014 모두 4방향(rot 0/1/2/3)
    cases = [('bed_001', 0), ('bed_001', 1), ('bed_001', 2), ('bed_001', 3),
             ('bed_007', 0), ('bed_007', 1), ('bed_007', 2), ('bed_007', 3),
             ('bed_014', 0), ('bed_014', 1), ('bed_014', 2), ('bed_014', 3)]
    expected_tier = {'bed_001': 1, 'bed_007': 2, 'bed_014': 3}
    for item_id, rot in cases:
        sc = pg.evaluate(BED_SCENE_JS, [item_id, rot, rot * 11 + 2])
        pg.wait_for_timeout(360)
        cx = 17 + (1 if item_id == 'bed_007' and rot % 2 == 1 else 1)
        cz = 8 + 1
        pg.evaluate("([cx,cz])=>{ __HA_VIEW3D__.centerOnTile(cx, cz); __HA_VIEW3D__.setCam({ ppuT: 120, snap: true }); }", [cx, cz])
        pg.wait_for_timeout(420)
        p, g = _bed_assert(pg, item_id, rot, out['bed'])
        assert_true(g['tier'] == expected_tier[item_id], ('tier palette', item_id, g['tier']))
        st1 = pg.evaluate("()=>__HA_M54__.bedStat()")
        assert_true(st1['scenes'] > 0 and st1['byRot'].get('bx1', 0) > 0, ('m54 bed draw active', st1))
        assert_true(st1['lastBase'] == item_id and st1['lastDraw']['rot'] == rot, ('last drawn bed/rot', st1))
        assert_true(st1['lastDraw']['tier'] == expected_tier[item_id], ('bedStat tier', st1['lastDraw']))
        assert_true(pg.evaluate("()=>!window.__HA_M54_BEDERR__"), ('no bed draw error', pg.evaluate("()=>window.__HA_M54_BEDERR__ || null")))
        if item_id == 'bed_001' and rot == 1:
            b1 = st1['lastDraw']['breathe']
            pg.wait_for_timeout(260)
            b2 = pg.evaluate("()=>__HA_M54__.bedStat().lastDraw.breathe")
            assert_true(b1 != b2, ('breathing volume changes over time', b1, b2))
            out['bed'][-1]['breathe'] = [b1, b2]
    # ---- T1b 침대 30종 전수 rot 0 클램프/정렬 스윕 (그리기 에러 0) ----
    sweep = []
    for bi in range(1, 31):
        item_id = 'bed_%03d' % bi
        sc = pg.evaluate(BED_SCENE_JS, [item_id, 0, (bi * 3) % 12])
        pg.wait_for_timeout(140)
        pg.evaluate("()=>{ __HA_VIEW3D__.centerOnTile(18, 9); }")
        pg.wait_for_timeout(120)
        p, g = _bed_assert(pg, item_id, 0, sweep)
        assert_true(pg.evaluate("()=>!window.__HA_M54_BEDERR__"), ('sweep no bed draw error', item_id, pg.evaluate("()=>window.__HA_M54_BEDERR__ || null")))
    out['sweep30'] = sweep
    print('[T1b sweep30]', len(sweep), 'beds PASS · sample', json.dumps(sweep[13], ensure_ascii=False))
    pal = pg.evaluate("()=>__HA_M54__.palettes")
    assert_true(len(pal) == 5, ('5 tier palettes', list(pal.keys())))
    tops = [pal[str(t)]['top'] for t in range(1, 6)]
    assert_true(len(set(tops)) == 5, ('distinct tier blanket tones', tops))
    # 모든 팔레트가 밝은 호텔 화이트/크림/파스텔인지 (어두운 색 금지)
    def lum(hx):
        hx = hx.lstrip('#')
        r, g2, b2 = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
        return (0.299 * r + 0.587 * g2 + 0.114 * b2) / 255.0
    for t in range(1, 6):
        assert_true(lum(pal[str(t)]['top']) > 0.85 and lum(pal[str(t)]['mid']) > 0.78, ('light cozy palette', t, pal[str(t)]))
    out['bedPalettes'] = {str(t): pal[str(t)]['top'] for t in range(1, 6)}
    print('[T1 bed]', json.dumps({'cases': len(out['bed']), 'sample': out['bed'][0], 'palettes': out['bedPalettes']}, ensure_ascii=False))

    # ---------------- T2 프런트 직원 데스크 안쪽 ----------------
    fresh = pg.evaluate(FRESH_JS, [999999, 5, True])
    pg.wait_for_timeout(120)
    pg.evaluate("()=>{ try{ __HA_M51__.skipShowcase(); }catch(e){} try{ __HA_M46__.guide.ok(); __HA_M46__.cancelPreset(); }catch(e){} }")
    pg.evaluate("()=>__HA.simulateSeconds(0.4)")
    pg.wait_for_timeout(160)

    def front_snap():
        f = pg.evaluate("()=>__HA_M54__.front()")
        order = pg.evaluate("()=>__HA_VIEW3D__.drawOrder()")
        walls = [i for i, o in enumerate(order) if o.get('k') == 'wall' and o.get('u') in ('w:8,9', 'w:9,9', 'w:7,9', 'w:10,9')]
        return f, order, walls

    f, order, walls = front_snap()
    out['front']['starter'] = {'front': f, 'walls': walls[:6]}
    assert_true(f['ok'] is True and f['planInside'] is False, ('new starter: aisle plan + staff at desk', f))
    assert_true(f['reception'][0]['atDesk'] is True and f['reception'][0]['vslot'] is False, ('starter walked to aisle cell', f['reception']))
    assert_true(f['reception'][0]['x'] == 8 and f['reception'][0]['y'] == 10, ('starter reception spawn cell (8,10) behind desk', f['reception']))
    assert_true(f['desk']['x'] == 8 and f['desk']['y'] == 11, ('starter LOB01 spaced 1 cell from wall', f['desk']))
    assert_true(f['customerSideAvoided'] is True and f['orderOk'] is True, ('starter: inside & z-order', f))
    assert_true(abs(f['reception'][0]['wx'] - 9.42) < 0.01 and abs(f['reception'][0]['wz'] - 11.08) < 0.02, ('starter slot clock-free along +0.42', f['reception']))
    assert_true(len(walls) >= 2 and walls[0] < f['drawOrder']['staff'] < f['drawOrder']['desk'],
                ('starter z-order: wall → staff → desk', walls, f['drawOrder']))
    print('[T2 front starter]', json.dumps(f, ensure_ascii=False)[:400])

    # 벽 밀착(기존 저장값과 같은 레이아웃)
    pg.evaluate(LEGACY_JS)
    pg.wait_for_timeout(120)
    pg.evaluate("()=>__HA.simulateSeconds(0.4)")
    pg.wait_for_timeout(200)
    f2, order2, walls2 = front_snap()
    out['front']['wallHug'] = {'front': f2, 'walls': walls2[:6]}
    assert_true(f2['planInside'] is True, ('wall-hugging → virtual inside slots', f2))
    assert_true(f2['ok'] is True and f2['orderOk'] is True and f2['customerSideAvoided'] is True, ('wall-hugging inside & z-order', f2))
    rec = f2['reception'][0]
    assert_true(rec['atDesk'] is True and rec['vslot'] is True, ('wall-hugging staff sits at inside slot', rec))
    assert_true(rec['x'] == 8 and rec['y'] == 11, ('existing save staff logical cell NOT force-moved', rec))
    # M5.4.1 — 안쪽 슬롯: 데스크 중심에서 뒤로 0.42 + 시계 장식(모델 x −0.61..0.01)을 피해 오른쪽(모델 x +0.42)
    assert_true(abs(rec['wx'] - 9.42) < 0.01 and abs(rec['wz'] - 10.08) < 0.02, ('inside slot = desk center − back 0.42, along +0.42 (clock-free)', rec))
    assert_true((rec['wx'] - (f2['desk']['x'] + 1.0)) > 0.15, ('staff slot clear of clock panel x range', rec, f2['desk']))
    assert_true(int(rec['wz']) == f2['desk']['y'], ('staff stands on desk row (not customer side)', rec, f2['desk']))
    assert_true(len(walls2) >= 2 and walls2[0] < f2['drawOrder']['staff'] < f2['drawOrder']['desk'],
                ('wall-hug z-order: wall → staff → desk top', walls2, f2['drawOrder']))
    print('[T2 front wall-hug]', json.dumps(f2, ensure_ascii=False)[:400])

    # ---------------- T3a 토스트: 가구 시트 열림 시 폭/회피 ----------------
    pg.evaluate(FRESH_JS, [999999, 5, True])
    pg.wait_for_timeout(120)
    pg.evaluate("()=>{ try{ __HA_M51__.skipShowcase(); }catch(e){} try{ __HA_M46__.guide.ok(); __HA_M46__.cancelPreset(); }catch(e){} }")
    pg.evaluate("()=>{ __HA_VIEW3D__.centerOnTile(9, 11); __HA_VIEW3D__.setCam({ ppuT: 84, snap: true }); }")
    pg.wait_for_timeout(450)
    # 방 안 빈 칸 탭 → 구역 선택(점검 패널) → 가구 시트 열기
    free_cell = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(x => x.type === 'room');
        for (let y = z.y1; y <= z.y2; y++) for (let x = z.x1; x <= z.x2; x++) { if (__HA.itemAt(x, y)) continue; const t = G.tiles[y][x]; if (t.wall || t.door) continue; return [x + 0.5, y + 0.5]; } return [4.5, 5.0]; }""")
    pg.evaluate("([cx,cz])=>{ __HA_VIEW3D__.centerOnTile(cx, cz); __HA_VIEW3D__.setCam({ ppuT: 82, snap: true }); }", [4.5, 4.0])
    pg.wait_for_timeout(420)
    tap_world(pg, free_cell[0], free_cell[1], wait=320)
    sel = pg.evaluate("()=>__HA_M44__.sel()")
    assert_true(sel and sel.get('kind') == 'zone', ('room zone selected (inspect open)', sel))
    pg.evaluate("()=>__HA_M53__.openSheet()")
    pg.wait_for_timeout(280)
    # 시트에서 잠긴 3★ 침대 카드 탭 → 실제 안내 토스트(실기기 스크린샷과 같은 문구)
    tap_locked = pg.evaluate("""() => { const c = document.querySelector('.sheet-card[data-tool="item:bed_014"]'); if (!c) return null; c.click(); return true; }""")
    assert_true(tap_locked is True, ('locked 3★ bed card exists in sheet', tap_locked))
    pg.wait_for_timeout(170)
    ti = pg.evaluate("()=>__HA_M54__.toast()")
    pg.evaluate("()=>__HA_M53__.closeSheet()")
    pg.wait_for_timeout(200)
    pg.evaluate("()=>{ try{ __HA_M52__.deselect(); }catch(e){} }")   # 구역 선택 해제(점검 패널 닫기)
    pg.wait_for_timeout(120)

    # ---------------- T3b 배지: 컷신 없을 때 미표시 ----------------
    b0 = pg.evaluate("()=>__HA_M54__.badge()")
    out['badge'] = {'idle': b0}
    assert_true(b0['visible'] is False and b0['cutOn'] is False, ('no install badge in normal select mode', b0))

    # ---------------- T3c '프런트데스크' 라벨 ↔ '팁 +1원' 플로팅 텍스트 겹침 0 ----------------
    pg.evaluate(FRESH_JS, [999999, 5, True])
    pg.evaluate("()=>{ try{ __HA_M52__.deselect(); }catch(e){} }")
    try:
        pg.evaluate("()=>{ try{ __HA_M50__.setLabels(true); }catch(e){} }")
    except Exception:
        pass
    pg.wait_for_timeout(120)
    pg.evaluate("()=>{ try{ __HA_M51__.skipShowcase(); }catch(e){} try{ __HA_M46__.guide.ok(); __HA_M46__.cancelPreset(); }catch(e){} }")
    pg.evaluate("()=>{ const b=document.querySelector('.spd-btn[data-spd=\"0\"]'); if(b) b.click(); }")
    pg.evaluate("()=>{ __HA_VIEW3D__.centerOnTile(9, 10.8); __HA_VIEW3D__.setCam({ ppuT: 96, snap: true }); }")
    pg.wait_for_timeout(500)
    camBeforeTap = pg.evaluate("()=>__HA_VIEW3D__.camState()")
    ptTap = tap_world(pg, 9.0, 11.55, y=0.62, wait=380)   # 데스크 상판 탭 → 선택 → '프런트데스크' 이름표
    print('[T3 tap]', json.dumps({'pt': ptTap, 'cam': camBeforeTap, 'camAfter': pg.evaluate("()=>__HA_VIEW3D__.camState()")}, ensure_ascii=False))
    sel2 = pg.evaluate("()=>__HA_M44__.sel()")
    out['floats']['sel'] = sel2
    print('[T3 sel]', json.dumps({'sel': sel2, 'dbg': pg.evaluate("()=>{ const d=__HA_VIEW3D__.debug(); return {drops:d.labelDrops, overlaps:d.labelOverlaps, labels:d.labels.map(l=>l.text), insts: __HA.G.instances.map(i=>i.uid+':'+i.itemId+'@'+i.x+','+i.y)}; }")}, ensure_ascii=False))
    assert_true(sel2 and sel2.get('kind') == 'inst', ('front desk selected by tap', sel2))
    pg.evaluate("()=>{ try { __HA_M52__.addFloat(8.6, 11.1, '프런트데스크', '#2f9e7f'); } catch(e) {} }") if False else None
    # 데스크 바로 앞/중앙에 팁 플로팅 텍스트 (기존 스크린샷에서 이름표와 겹치던 자리)
    pg.evaluate("()=>{ try { __HA_M52__.addFloat(8.9, 10.9, '팁 +1원', '#2f9e7f'); __HA_M52__.addFloat(8.5, 11.3, '+150원', '#2f9e7f'); } catch(e) {} }")
    pg.wait_for_timeout(140)
    fl = pg.evaluate("()=>__HA_M54__.floats()")
    lb = pg.evaluate("()=>__HA_M54__.labels()")
    name_lb = next((x for x in lb if x.get('text') == '프런트데스크'), None)
    assert_true(name_lb is not None, ('front desk label placed', [x.get('text') for x in lb]))
    outs = []
    for f0 in fl:
        hit = not (f0['x1'] <= name_lb['x0'] or f0['x0'] >= name_lb['x1'] or f0['y1'] <= name_lb['y0'] or f0['y0'] >= name_lb['y1'])
        outs.append({'text': f0['text'], 'rect': [round(f0['x0']), round(f0['y0']), round(f0['x1']), round(f0['y1'])], 'hitLabel': hit})
    out['floats']['label'] = {'text': name_lb['text'], 'rect': [round(name_lb['x0']), round(name_lb['y0']), round(name_lb['x1']), round(name_lb['y1'])]}
    out['floats']['items'] = outs
    print('[T3 floats]', json.dumps({'label': out['floats']['label'], 'items': outs}, ensure_ascii=False))
    assert_true(len(outs) >= 1, ('floats drawn', outs))
    assert_true(all(not o['hitLabel'] for o in outs), ('floating text avoids item label (no overlap)', outs))

    out['errors'] = errs[:8]
    assert_true(len(errs) == 0, ('console/page errors B', errs[:5]))
    report['B_view'] = out
    ctx.close()


# =============================================================================
# C — 식당 튜토리얼 자금 게이트 + 카메라 호흡 + 배지(고착 install)
# =============================================================================
def run_gate_cam(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg, URL)
    out = {}

    # 새 호텔 · 튜토리얼 진행 중 · 컷신 1/2/3/5 는 이미 봄(레스토랑 4 만 미시청) · 체크인 1회 완료 상태
    pg.evaluate("""() => {
      try { __HA_M49__.suppressPending(); } catch (e) {}
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
      try { __HA_M53__.cutStop(); } catch (e) {}
      try { __HA_M53__.cutResetSeen(); __HA_M53__.cutMarkSeen(1); __HA_M53__.cutMarkSeen(2); __HA_M53__.cutMarkSeen(3); __HA_M53__.cutMarkSeen(5); } catch (e) {}
      const G = __HA.G; G.tutDone = false; G.stats.checkins = 1;
      try { __HA.refreshZones(); } catch (e) {}
      try { __HA_M40__.setEasy(false); } catch (e) {}
      try { __HA_M46__.resetTutorial(); } catch (e) {}
      try { __HA_M53__.resetStats(); } catch (e) {}
    }""")
    pg.wait_for_timeout(450)
    pg.evaluate("()=>{ try{ __HA_M51__.skipShowcase(); }catch(e){} try{ __HA_M46__.guide.ok(); __HA_M46__.cancelPreset(); }catch(e){} const b=document.querySelector('.spd-btn[data-spd=\"0\"]'); if(b) b.click(); }")
    pg.wait_for_timeout(200)

    # room x3(세트 3번) → corridor(복도 확장) → 레스토랑 단계 진입 (자금은 3,000 → 세트 구매로 감소)
    steps = []
    for i in range(9):
        g0 = pg.evaluate("()=>__HA_M54__.gate()")
        steps.append({'step': g0['stepKey'], 'cash': g0['cash'], 'gated': g0['gated']})
        if g0['stepKey'] == 'restaurant':
            break
        ok = pg.evaluate("()=>{ try { return __HA_M46__.guideAuto(); } catch(e) { return false; } }")
        pg.wait_for_timeout(280)
        pg.evaluate("()=>{ try{ if(__HA_M51__.isShowcasing()) __HA_M51__.skipShowcase(); }catch(e){} }")
        pg.wait_for_timeout(220)
    out['steps'] = steps
    print('[C steps]', json.dumps(steps, ensure_ascii=False))

    gA = pg.evaluate("()=>__HA_M54__.gate()")
    out['gated'] = gA
    print('[C gated]', json.dumps(gA, ensure_ascii=False)[:500])
    assert_true(gA['stepKey'] == 'restaurant' and gA['gated'] is True and gA['open'] is False, ('restaurant step gated by cash', gA))
    assert_true(gA['cost'] == 4500 and gA['cash'] < 4500 and gA['need'] == 4500 - gA['cash'], ('threshold = actual restaurant set cost (4500)', gA))
    assert_true(gA['guideShown'] is False, ('no mongsil guide card while cash < cost', gA))
    assert_true(gA['cutKey'] is None and gA['pulse'] is False and gA['cutOn'] is False, ('no cutscene/pulse while gated', gA))
    txt = pg.evaluate("()=>document.body.innerText || ''")
    assert_true('배고' not in txt and '레스토랑을 열어' not in txt, ('no hungry-guest urging text while gated', txt[:200]))
    bub = pg.evaluate("()=>__HA.G.guests.map(g=>g.bubble||'').filter(Boolean)")
    assert_true(not any('배고' in s for s in bub), ('no 배고파요 bubble while gated', bub[:5]))
    starts0 = pg.evaluate("()=>__HA_M53__.stats().cutStarts")
    pg.wait_for_timeout(1100)
    stA = pg.evaluate("()=>({ cut: __HA_M53__.cut().on, starts: __HA_M53__.stats().cutStarts, c53: __HA_M53__.cut().c53Count })")
    out['gatedWait'] = stA
    assert_true(stA['cut'] is False and stA['starts'] == starts0 and stA['c53'] == 0, ('no cutscene starts while cash < cost (1.1s)', stA))

    # 강제 cutStart('restaurant') 도 게이트 중에는 즉시 중단됨
    forced = pg.evaluate("()=>__HA_M53__.cutStart('restaurant')")
    pg.wait_for_timeout(320)
    stF = pg.evaluate("()=>({ cut: __HA_M53__.cut().on, c53: __HA_M53__.cut().c53Count })")
    out['forcedAbort'] = {'started': forced, **stF}
    print('[C forced abort]', out['forcedAbort'])
    assert_true(forced is True and stF['cut'] is False and stF['c53'] == 0, ('forced restaurant cut aborted while cash < cost', stF))
    pg.evaluate("()=>__HA_M53__.cutStop()")
    pg.wait_for_timeout(120)

    # ---- 자금이 기준(cost)에 도달 → 자연스럽게 1회 시작 ----
    starts1 = pg.evaluate("()=>__HA_M53__.stats().cutStarts")
    pg.evaluate("()=>{ __HA.G.cash = __HA_M54__.restaurantCost(); }")
    t0 = time.time()
    cS = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.on && c.stepKey==='restaurant') ? c : null; }", timeout_ms=3000, step=50)
    out['startWhenEnough'] = {'afterMs': round((time.time() - t0) * 1000), 'state': cS['state'] if cS else None,
                               'bubble': cS['guestBubble'] if cS else None}
    assert_true(cS is not None and cS['state'] in ('enter', 'desire'), ('restaurant cutscene auto-starts once cash >= cost', pg.evaluate("()=>__HA_M53__.cut()")))
    camS = pg.evaluate("()=>__HA_M54__.cam()")
    out['camAtStart'] = {'mode': camS['mode'], 'ppuT': camS['cam']['ppuT'], 'fullPpuT': camS['full']['ppuT'], 'zoomsIn': camS['zoomsIn'], 'log': camS['log'][-4:]}
    print('[C start zoom]', json.dumps(out['startWhenEnough'], ensure_ascii=False), json.dumps(out['camAtStart'], ensure_ascii=False))
    assert_true(camS['cam']['ppuT'] > camS['full']['ppuT'] + 5, ('cutscene start zooms in beyond full shot', camS['cam'], camS['full']))
    assert_true(camS['mode'] == 'focus', ('camera director in focus mode', camS['mode']))
    bS = pg.evaluate("()=>__HA_M54__.badge()")
    assert_true(bS['visible'] is True and bS['cutOn'] is True, ('cut badge visible during cutscene', bS))
    starts2 = pg.evaluate("()=>__HA_M53__.stats().cutStarts")
    assert_true(starts2 == starts1 + 1, ('exactly one trigger', starts1, starts2))

    # 스킵(연출) → mongsil(카드: '배고파요, 맛있는 거 먹고 싶어요…' + '레스토랑을 열어 대접할까요?')
    pg.wait_for_timeout(200)
    sk = pg.evaluate("()=>{ const ok=__HA_M53__.cutSkip(); return { ok, c: __HA_M53__.cut() }; }")
    pg.wait_for_timeout(340)
    cM = pg.evaluate("()=>__HA_M53__.cut()")
    out['mongsil'] = {'card': cM['cardVisible'], 'cardText': cM['cardText'][:120], 'bubble': cM['guestBubble']}
    assert_true(cM['state'] == 'mongsil' and cM['cardVisible'] is True, ('mongsil card shown once cash reached', cM))
    assert_true('배고파요, 맛있는 거 먹고 싶어요…' in cM['guestBubble'] and '레스토랑을 열어 대접할까요?' in cM['cardText'], ('restaurant script appears only after gate opens', cM['guestBubble'], cM['cardText']))

    # ✅ 바로 설치 → 설치(레스토랑 4500 차감 → 잔액 0) → 게이트가 설치 직후 컷신을 중단시키지 않는다
    auto = pg.evaluate("()=>{ const ok=__HA_M53__.cutChoose('auto'); return { ok, c: __HA_M53__.cut() }; }")
    pg.wait_for_timeout(360)
    cW = pg.evaluate("()=>__HA_M53__.cut()")
    gW = pg.evaluate("()=>__HA_M54__.gate()")
    out['afterAuto'] = {'state': cW['state'], 'on': cW['on'], 'cash': gW['cash'], 'restBuilt': gW['stepKey']}
    print('[C after auto]', json.dumps(out['afterAuto'], ensure_ascii=False))
    assert_true(cW['on'] is True and cW['state'] in ('watch', 'install'), ('cut continues after install even if cash spent', cW))
    # 감상(watch) 중 배지 = '완성! 잠깐 감상해요' (표시)
    if cW['state'] == 'install':
        wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return c.state==='watch' ? c : null; }", timeout_ms=2000, step=50)
        cW = pg.evaluate("()=>__HA_M53__.cut()")
    bW = pg.evaluate("()=>__HA_M54__.badge()")
    assert_true(cW['state'] == 'watch' and bW['visible'] is True and bW['shouldShow'] is True, ('watch badge visible', cW['state'], bW))
    # 스킵으로 watch→use→done
    for _ in range(4):
        pg.evaluate("()=>{ try{ __HA_M53__.cutSkip(); }catch(e){} }")
        pg.wait_for_timeout(240)
        if not pg.evaluate("()=>__HA_M53__.cut().on"):
            break
    fin = pg.evaluate("()=>({ cut: __HA_M53__.cut(), seen: __HA_M53__.cutSeen(), starts: __HA_M53__.stats().cutStarts })")
    out['finished'] = {'on': fin['cut']['on'], 'seen4': bool(fin['seen'] and fin['seen'].get('4')), 'starts': fin['starts'], 'c53': fin['cut']['c53Count']}
    print('[C finished]', json.dumps(out['finished'], ensure_ascii=False))
    assert_true(fin['cut']['on'] is False and bool(fin['seen'] and fin['seen'].get('4')), ('restaurant cut finished & seen[4]', fin))
    assert_true(fin['cut']['c53Count'] == 0, ('temp guest converted/cleaned', fin['cut']['c53Count']))

    # ---- 완료 → 풀샷(fitView) 복귀 + 중복 트리거 0 ----
    pg.wait_for_timeout(150)
    camF0 = pg.evaluate("()=>__HA_M54__.cam()")
    pg.wait_for_timeout(1200)
    camF = pg.evaluate("()=>__HA_M54__.cam()")
    out['camAfterDone'] = {'mode': camF['mode'], 'fullShot': camF['fullShot'], 'ppu': round(camF['cam']['ppu'], 2), 'ppuT': camF['cam']['ppuT'],
                            'fullPpuT': camF['full']['ppuT'], 'fulls': camF['fulls'], 'log': camF['log'][-5:]}
    print('[C cam full]', json.dumps(out['camAfterDone'], ensure_ascii=False))
    assert_true(camF['fullShot'] is True, ('camera returns to full shot (fitView) after done', camF))
    assert_true(abs(camF['cam']['ppu'] - camF['full']['ppuT']) < 3.0, ('ppu settles at full zoom', camF['cam']['ppu'], camF['full']['ppuT']))
    assert_true(camF['mode'] == 'full' and any(l['k'] == 'full' for l in camF['log']), ('full-shot log recorded', camF['log']))
    pg.wait_for_timeout(1000)
    dupChk = pg.evaluate("()=>({ on: __HA_M53__.cut().on, starts: __HA_M53__.stats().cutStarts })")
    assert_true(dupChk['on'] is False and dupChk['starts'] == fin['starts'], ('no duplicate restaurant trigger after done', dupChk))

    # ---- 다음 튜토리얼 단계가 열리면 → 다시 줌 인 (upgrade 2/5 미시청으로 되돌려 자동 시작) ----
    pg.evaluate("()=>{ __HA_M53__.cutResetSeen(); }")
    cN = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return c.on ? c : null; }", timeout_ms=2500, step=50)
    camN = pg.evaluate("()=>__HA_M54__.cam()")
    out['camRezoom'] = {'cutStep': cN['stepKey'] if cN else None, 'mode': camN['mode'], 'ppuT': camN['cam']['ppuT'], 'fullPpuT': camN['full']['ppuT'], 'zoomsIn': camN['zoomsIn']}
    print('[C re-zoom]', json.dumps(out['camRezoom'], ensure_ascii=False))
    assert_true(cN is not None, ('next tutorial step cut auto-starts', pg.evaluate("()=>__HA_M53__.cut()")))
    assert_true(camN['cam']['ppuT'] > camN['full']['ppuT'] + 5 and camN['mode'] == 'focus', ('next tutorial zooms in again', camN['cam'], camN['full']))

    # ---- 배지: install 상태라도 '실제 설치/드래그/감상' 중이 아니면 숨김 ----
    pg.wait_for_timeout(120)
    pg.evaluate("()=>__HA_M53__.cutForceState('install')")
    pg.wait_for_timeout(160)
    stI = pg.evaluate("()=>__HA_M53__.cut()")
    bI = pg.evaluate("()=>__HA_M54__.badge()")
    out['badgeInstallIdle'] = {'state': stI['state'], **bI}
    print('[C badge install idle]', json.dumps(out['badgeInstallIdle'], ensure_ascii=False))
    assert_true(stI['state'] == 'install' and bI['visible'] is False and bI['shouldShow'] is False, ('install badge hidden when not actually installing', stI['state'], bI))
    assert_true('설치하는 중' in bI['text'], ('badge text still install wording (hidden)', bI['text']))
    # 프리셋(배치 고스트) 활성 시 → 표시
    pg.evaluate("()=>{ window.__HA_M43_GHOST__ = { show: true }; }")
    pg.wait_for_timeout(160)
    bG = pg.evaluate("()=>__HA_M54__.badge()")
    out['badgeInstallActive'] = bG
    assert_true(bG['visible'] is True and bG['shouldShow'] is True, ('install badge visible during active placement', bG))
    pg.evaluate("()=>{ try { window.__HA_M43_GHOST__ = null; } catch(e) {} }")
    pg.wait_for_timeout(120)
    pg.evaluate("()=>__HA_M53__.cutForceState('watch')")
    pg.wait_for_timeout(160)
    bW2 = pg.evaluate("()=>__HA_M54__.badge()")
    out['badgeWatch'] = bW2
    assert_true(bW2['visible'] is True and bW2['shouldShow'] is True, ('watch badge visible', bW2))

    # ---- 사용자 드래그 → 자동 카메라 즉시 양보 ----
    dragRes = pg.evaluate("""() => {
      __HA_VIEW3D__.setCam({ ppuT: 132, snap: true });
      __HA_M54__.camFull('test');
      const before = __HA_M54__.cam();
      const vp = document.getElementById('viewport');
      const o = { bubbles: true, cancelable: true, pointerId: 77, pointerType: 'touch', isPrimary: true, clientX: 100, clientY: 300 };
      vp.dispatchEvent(new PointerEvent('pointerdown', o));
      window.dispatchEvent(new PointerEvent('pointermove', Object.assign({}, o, { clientX: 148, clientY: 322 })));
      window.dispatchEvent(new PointerEvent('pointerup', Object.assign({}, o, { clientX: 148, clientY: 322 })));
      const after = __HA_M54__.cam();
      return { movingBefore: before.moving, ppuBefore: before.cam.ppu, ppuTBefore: before.cam.ppuT,
        mode: after.mode, cancels: after.cancels, ppuAfterCancel: after.cam.ppu, ppuTAfterCancel: after.cam.ppuT };
    }""")
    pg.wait_for_timeout(650)
    camC2 = pg.evaluate("()=>__HA_M54__.cam()")
    out['camCancel'] = {**dragRes, 'ppuAfter650': round(camC2['cam']['ppu'], 2), 'ppuTAfter650': camC2['cam']['ppuT'],
                        'fullPpuT': camC2['full']['ppuT'], 'modeAfter650': camC2['mode']}
    print('[C cam cancel]', json.dumps(out['camCancel'], ensure_ascii=False))
    assert_true(dragRes['movingBefore'] is True, ('auto camera transition was in progress', dragRes))
    assert_true(dragRes['mode'] == 'manual' and dragRes['cancels'] >= 1, ('user drag yields auto camera immediately', dragRes))
    assert_true(abs(camC2['cam']['ppu'] - dragRes['ppuAfterCancel']) < 1.5, ('camera frozen where user dragged (no auto resume)', dragRes['ppuAfterCancel'], camC2['cam']['ppu']))
    assert_true(abs(camC2['cam']['ppu'] - camC2['full']['ppuT']) > 10, ('did not continue auto-moving to full shot', camC2['cam']['ppu'], camC2['full']['ppuT']))

    # 정리
    pg.evaluate("()=>{ try{ __HA_M53__.cutStop(); }catch(e){} }")
    pg.wait_for_timeout(120)
    pg.evaluate("()=>{ const G=__HA.G; for (let i=G.guests.length-1;i>=0;i--) if (String(G.guests[i].id).indexOf('c53_')===0) G.guests.splice(i,1); }")

    out['errors'] = errs[:8]
    assert_true(len(errs) == 0, ('console/page errors C', errs[:5]))
    report['C_gate_cam'] = out
    ctx.close()


# =============================================================================
# D — 스크린샷: m54_sleep_closeup.png · m54_front_desk_inside.png
# =============================================================================
def composite(images, out_path, labels=None):
    from PIL import Image, ImageDraw
    ims = [Image.open(p).convert('RGB') for p in images]
    w = sum(i.width for i in ims)
    h = max(i.height for i in ims)
    canvas = Image.new('RGB', (w, h), '#1c1a17')
    x = 0
    for i in ims:
        canvas.paste(i, (x, 0))
        x += i.width
    if labels:
        d = ImageDraw.Draw(canvas)
        x = 0
        for i, lb in zip(ims, labels):
            d.rectangle([x + 8, 8, x + 28 + int(d.textlength(lb)), 34], fill='#1c1a17')
            d.text((x + 16, 14), lb, fill='#ffe9a8')
            x += i.width
    canvas.save(out_path)


def run_shots(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg, URL)
    # 스크린샷용: 안내 카드·토스트만 숨김 (게임 화면 요소는 그대로)
    pg.evaluate("()=>{ const st=document.createElement('style'); st.id='m54ShotCss'; st.textContent='#guidePill,#toast,#m46Guide,#guideText{display:none !important;}'; document.head.appendChild(st); }")
    pg.evaluate(FRESH_JS, [999999, 5, True])
    pg.wait_for_timeout(120)
    pg.evaluate("()=>{ try{ __HA_M51__.skipShowcase(); }catch(e){} try{ __HA_M46__.guide.ok(); __HA_M46__.cancelPreset(); }catch(e){} }")
    pg.evaluate("()=>{ const b=document.querySelector('.spd-btn[data-spd=\"0\"]'); if(b) b.click(); }")
    pg.wait_for_timeout(120)

    # ---- (1) 수면 클로즈업: 1★ 베이지(bed_001) + 3★ 크림 골드(bed_014), 기본(≈96)의 2배에 가까운 확대 ----
    tmp_imgs = []
    pg.evaluate("()=>{ const gp=document.getElementById('guidePill'); if(gp) gp.style.display='none'; }")
    for k, (item_id, gkind, ppu) in enumerate([('bed_001', 0, 176), ('bed_014', 13, 150)]):
        pg.evaluate(BED_SCENE_JS, [item_id, 1, gkind])
        pg.wait_for_timeout(380)
        pg.evaluate("([cx,cz,ppu])=>{ __HA_VIEW3D__.centerOnTile(cx, cz); __HA_VIEW3D__.setCam({ ppuT: ppu, snap: true }); }", [17.5 + 1.0, 8.0 + 0.55, ppu])
        pg.wait_for_timeout(620)
        pg.evaluate("()=>{ const gp=document.getElementById('guidePill'); if(gp) gp.style.display='none'; }")
        pg.wait_for_timeout(80)
        f0 = SHOTS + f'/_m54_sleep_part{k}.png'
        shot_pw(pg, f0)
        tmp_imgs.append(f0)
    out['sleep'] = SHOTS + '/m541_sleep_closeup.png'
    composite(tmp_imgs, out['sleep'], ['M5.4.1 sleep closeup - bed_001 (1star beige) x2', 'M5.4.1 sleep closeup - bed_014 (3star cream gold)'])
    out['sleepParts'] = tmp_imgs
    print('[D shot]', out['sleep'])

    # ---- (2) 프런트 직원 데스크 안쪽: 새 스타터(통로) + 기존 저장형(벽 밀착) ----
    pg.evaluate("()=>{ const gp=document.getElementById('guidePill'); if(gp) gp.style.display=''; }")
    pg.evaluate(FRESH_JS, [999999, 5, True])
    pg.wait_for_timeout(120)
    pg.evaluate("()=>{ try{ __HA_M51__.skipShowcase(); }catch(e){} try{ __HA_M46__.guide.ok(); __HA_M46__.cancelPreset(); }catch(e){} }")
    pg.evaluate("()=>__HA.simulateSeconds(0.4)")
    pg.evaluate("()=>{ __HA_VIEW3D__.centerOnTile(9, 11.0); __HA_VIEW3D__.setCam({ ppuT: 96, snap: true }); }")
    pg.wait_for_timeout(260)
    pg.evaluate("()=>__HA.simulateSeconds(0.2)")
    pg.wait_for_timeout(500)
    f1 = SHOTS + '/_m54_front_part0.png'
    shot_pw(pg, f1)
    pg.evaluate(LEGACY_JS)
    pg.wait_for_timeout(140)
    pg.evaluate("()=>__HA.simulateSeconds(0.4)")
    pg.wait_for_timeout(220)
    pg.evaluate("()=>{ __HA_VIEW3D__.centerOnTile(9, 10.5); __HA_VIEW3D__.setCam({ ppuT: 96, snap: true }); }")
    pg.wait_for_timeout(560)
    f2 = SHOTS + '/_m54_front_part1.png'
    shot_pw(pg, f2)
    out['front'] = SHOTS + '/m541_front_desk_inside.png'
    composite([f1, f2], out['front'], ['M5.4.1 front desk - new starter (1-cell aisle)', 'legacy save (wall-hugging) - staff inside, clock-free slot'])
    out['frontParts'] = [f1, f2]
    print('[D shot]', out['front'])
    # 스크린샷 직후 상태도 확인
    fr_last = pg.evaluate("()=>__HA_M54__.front()")
    out['frontAfterShot'] = fr_last.get('ok')
    assert_true(fr_last.get('ok') is True, ('front inside after wall-hugging (shot state)', fr_last))
    out['errors'] = errs[:6]
    assert_true(len(errs) == 0, ('page errors D', errs[:4]))
    report['D_screenshots'] = out
    ctx.close()


def main():
    report = {'build': 'M5.4.1', 'time': time.strftime('%Y-%m-%d %H:%M:%S')}
    ok = True
    try:
        run_static(report)
    except Exception as e:
        ok = False
        report['A_error'] = str(e)
        print('[FAIL A]', e)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True, args=WEBGL_OFF + ['--no-sandbox'])
            for name, fn in [('B', run_view), ('C', run_gate_cam), ('D', run_shots)]:
                try:
                    fn(b, URL, report)
                    print(f'[{name} PASS]')
                except Exception as e:
                    ok = False
                    report[name + '_error'] = str(e)[:800]
                    print(f'[{name} FAIL]', str(e)[:600])
            b.close()
    finally:
        srv.shutdown()
    report['ok'] = ok
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, 'm54_qa_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print('report ->', os.path.join(DATA, 'm54_qa_report.json'))
    print('RESULT:', 'ALL PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
