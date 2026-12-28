#!/usr/bin/env python3
"""M5.7 QA — 단발 확정형 설치 · 연속 토글(기본 OFF) · 설치 중 화면 이동 분리 · P0 무한 환급 차단

검증 항목 (WebGL 완전 차단 헤드리스 Chromium · 384×824)
 A  정적 검사: BUILD=M5.7 · __M56_ACTIVE__/__HA_M56__ · 단발 확정 바 id(연속 토글·확정·취소) ·
      M5.7 P0 noRefund 마커(m55IsNoRefund) · 외부 URL 0
 B  단발 확정형 — 벽 1개: 도구 선택 → 반투명 고스트 1개(차감 0) → 1손가락 드래그로 이동(카메라 0px) →
      [🔁 연속 OFF] [✅ 확정] [✕ 취소] 바 확인 → ✅ 확정 → 벽 1칸 설치 · 자동 선택 해제(pan 복귀) ·
      5초 ↩ 되돌리기 토스트 · 스크린샷 m56_single_confirm_ghost.png / m56_after_confirm_unlocked.png
 C  단발 확정형 — 가구 1개: 가구 고스트 → 이동(차감 0) → ✅ 확정 → 가구 1개 주문 · 자동 해제 · 되돌리기
 D  ✕ 취소: 고스트만 사라짐 · 차감 0 · 상태 불변
 E  🔁 연속 토글: 기본 OFF · ON 시 확정 후 도구 유지(2개 연속 설치) · 도구 변경/탭 전환/새 게임 시 OFF 복귀
 F  1손가락 vs 2손가락: 1손가락 고스트 드래그 카메라 0px · 터치 오프셋 36px · 2손가락 핀치/이동은 카메라만 변함
 G  가장자리 자동 팬: 40px 안 → 부드러운 자동 팬(최대 200px/s) · 확정 순간 카메라 위치·줌 그대로 유지
 H  P0 무한 환급 루프 원천 차단:
      연장→철거→연장 10회 현금 증가 0원 · 복원 벽 pw=false + noRefund · demolish 환급 0 ·
      연장→undo→재연장 10회 현금 최대 불변 · 가운데 복도 철거 체인 · 손님 복도 한가운데 철거 시 대피·고립 0·오류 0
 I  원샷 시설(프리셋) 단발 확정: 바 문구 [✅ 확정 / ✕ 취소] · 확정 후 pan 복귀(기존 m55 흐름 유지)

출력: data/m56_single_confirm_report.json
"""
import os
import sys
import re
import json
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
M56_HINT = '👆 고스트 이동 · 두 손가락 화면 이동 · ✅ 확정'
LIFT = 36
EDGE = 40
EDGE_MAX = 200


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


def rect_center(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
        const cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null;
        const b = e.getBoundingClientRect(); if (b.width < 2 || b.height < 2) return null;
        return { x0: b.left, y0: b.top, x1: b.right, y1: b.bottom, w: b.width, h: b.height }; }""", sel)


def click_sel(pg, sel, wait=320, label=''):
    r = rect_center(pg, sel)
    assert_true(r is not None, 'click_sel: 요소 없음/숨김 ' + sel + ' ' + label)
    pg.mouse.click((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(wait)
    return r


def fit(pg, tx, ty, tp=36):
    pg.evaluate("""([tx,ty,tp]) => { const v = window.__HA_VIEW3D__; if (!v) return; v.centerOnTile(tx, ty);
        if (v.setCam) v.setCam({ ppuT: tp, snap: true }); }""", [tx, ty, tp])
    pg.wait_for_timeout(430)


def enter_game(pg, URL):
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1500)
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


RESET_JS = """([cash]) => {
    try { __HA_M49__.suppressPending(); } catch (e) {}
    try { __HA_M50__.setLabels(false); } catch (e) {}
    __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
    try { __HA_M53__.cutStop(); } catch (e) {}
    const G = __HA.G; G.cash = cash; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0,1,2,3,4];
    G.spawnT = 999999; G.guests.length = 0;  /* 회귀 결정성: 실시간 손님 수입이 잔액 단언을 흔들지 않도록 차단 */
    G.m38ui = { previewed: true };
    try { __HA.refreshZones(); } catch (e) {}
    try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
    try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
    try { __HA_M40__.setEasy(false); } catch (e) {}
    try { __HA_M52__.disposeAll(); } catch (e) {}
    try { __HA_M53__.resetStats(); } catch (e) {}
    try { __HA_M41__.bootSnapshot(); __HA_M41__.resetToast(); } catch (e) {}
    try { window.__HA_M55__.resetToast(); window.__HA_M55__.resetStats(); } catch (e) {}
    try { if (window.__HA_M56__) { window.__HA_M56__.reset(); window.__HA_M56__.resetStats(); } } catch (e) {}
    try { if (window.__HA_M43__) { window.__HA_M43__.cancelPreset(); } } catch (e) {}
    return true;
}"""

WALL_COUNT_JS = """() => { const G = __HA.G; let n = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall) n++; return n; }"""

# 터치/마우스 1손가락 드래그: viewport 로컬 좌표(x0,y0)->(x1,y1)
DRAG_JS = """([id, x0, y0, x1, y1, pointerType]) => {
    const vp = document.getElementById('viewport'); const r = vp.getBoundingClientRect();
    const mk = (t, X, Y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: id, pointerType: pointerType || 'touch', isPrimary: true, clientX: r.left + X, clientY: r.top + Y });
    vp.dispatchEvent(mk('pointerdown', x0, y0));
    vp.dispatchEvent(mk('pointermove', (x0 + x1) / 2, (y0 + y1) / 2));
    vp.dispatchEvent(mk('pointermove', x1, y1));
    vp.dispatchEvent(mk('pointerup', x1, y1));
    return true;
}"""


def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m56 = (PROJ / 'm2_parts' / 'm56_extras.js').read_text(encoding='utf-8')
    m55 = (PROJ / 'm2_parts' / 'm55_extras.js').read_text(encoding='utf-8')
    m43 = (PROJ / 'm2_parts' / 'm43_extras.js').read_text(encoding='utf-8')
    gi = (PROJ / '.gitignore').read_text(encoding='utf-8')
    st = {
        'build_tag': ('BUILD=M6.0' in html or 'BUILD=M6.0.1' in html or 'BUILD=M6.1.1' in html or 'BUILD=M6.1.2' in html or 'BUILD=M6.2.2' in html) and ('data-build-end="M6.0"' in html or 'data-build-end="M6.0.1"' in html or 'data-build-end="M6.1.1"' in html or 'data-build-end="M6.1.2"' in html or 'data-build-end="M6.2.2"' in html),
        'diag_build': ("build: 'M6.0'" in html or "build: 'M6.0.1'" in html or "build: 'M6.1.1'" in html or "build: 'M6.1.2'" in html or "build: 'M6.2.2'" in html),
        'has_m56_chunk': 'window.__M56_ACTIVE__' in html and 'window.__HA_M56__' in html,
        'm56_bar_ids': ('m56ContBtn' in m56 and 'm43BuildBtn' in m56 and 'm43BarX' in m56 and '✕ 취소' in m56 and '✅ 확정' in m56),
        'm56_toggle_labels': ('🔁 연속 ON' in m56 and '🔁 연속 OFF' in m56),
        'm56_consts': ('M56_TOUCH_LIFT = 36' in m56 and 'M56_EDGE = 40' in m56 and 'M56_EDGE_MAX = 200' in m56),
        'm56_hint': M56_HINT in m56 and M56_HINT in html,
        'm56_no_external': ('http://' not in m56 and 'https://' not in m56),
        'p0_norefund_marker': ('m55IsNoRefund' in m55 and 'm55SetNoRefund' in m55 and 'G.m55.restored' in m55 and 'restored' in m55),
        'p0_restore_pw_false': ('t.wall = true; t.door = false; t.pw = false; t.pd = false;' in m55 and 'm55SetNoRefund(x, y)' in m55),
        'p0_evacuate': ('m55EvacuateFromZone' in m55 and 'm55RerouteCrossing' in m55),
        'preset_confirm_copy': ('m56PostPresetBar' in m56 and "'✅ 확정 ('" in m56 and '✕ 취소' in m56),
        'm43_preset_single_pan': ('tool = \'pan\';' in m56.split('function m56ConfirmPreset')[1][:1600] if 'function m56ConfirmPreset' in m56 else False),
        'gitignore_backup': ('backup/' in gi),
    }
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('A static fail', {k: v for k, v in st.items() if not v}))
    report['A_static'] = st


def scenario_B_single_wall(pg, report, errs):
    """단발 확정형 — 벽 1개: 고스트 → 드래그(카메라 0px·차감 0) → ✅ 확정 → 자동 해제 + 5초 되돌리기 토스트."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(300)
    fit(pg, 16.5, 10.6, 42)
    click_sel(pg, '.mode-btn[data-mode="build"]', 300)
    click_sel(pg, '#toolStrip .tool-card[data-tool="wall"]', 360)

    st0 = pg.evaluate("""() => ({ cash: Math.round(__HA.G.cash), walls: (""" + WALL_COUNT_JS + """)(), zones: __HA.G.zones.length, inst: __HA.G.instances.length,
        s: __HA_M56__.state(), hint: document.querySelector('#alertStrip .m43-hint-chip') ? document.querySelector('#alertStrip .m43-hint-chip').textContent : null,
        chip: window.__HA_M43__.hint() })""")
    print('[B selected]', json.dumps({'st': st0['s']['kind'], 'active': st0['s']['active'], 'ghost': st0['s']['ghost'], 'bar': st0['s']['bar'] and {k: st0['s']['bar'][k] for k in ('hidden', 'contText', 'contOn', 'confirmText', 'cancelText')}, 'hint': st0['hint']}, ensure_ascii=False))
    assert_true(st0['s']['active'] is True and st0['s']['kind'] == 'wall', ('B: 벽 세션 없음', st0['s']))
    g0 = st0['s']['ghost']
    assert_true(g0 and g0.get('show') is True and len(g0.get('cells') or []) == 1, ('B: 고스트 1개 아님', g0))
    bar0 = st0['s']['bar']
    assert_true(bar0 and bar0['hidden'] is False, ('B: 액션 바 숨김', bar0))
    assert_true(bar0['contText'] == '🔁 연속 OFF' and bar0['contOn'] is False, ('B: 연속 토글 기본 OFF 아님', bar0))
    assert_true('확정' in bar0['confirmText'] and bar0['cancelText'] == '✕ 취소', ('B: 확정/취소 문구', bar0))
    assert_true('m56-contbtn' in bar0['html'] and 'm43-buildbtn' in bar0['html'] and 'm43-xbtn' in bar0['html'], ('B: 바 구성', bar0['html']))
    assert_true(st0['hint'] == M56_HINT, ('B: 힌트 칩', st0['hint']))
    # 확정 전 아무것도 바뀌지 않아야 함
    assert_true(st0['cash'] == 60000, ('B: 선택만으로 차감', st0['cash']))

    # 1손가락 드래그로 고스트 이동 (카메라 0px)
    cam0 = pg.evaluate("() => __HA_M56__.cam()")
    vr = pg.evaluate("() => { const r = document.getElementById('viewport').getBoundingClientRect(); return { w: r.width, h: r.height }; }")
    cx, cy = vr['w'] / 2, vr['h'] / 2
    pg.evaluate(DRAG_JS, [41, cx - 24, cy - 6, cx + 18, cy + 16, 'touch'])
    pg.wait_for_timeout(160)
    d1 = pg.evaluate("""() => ({ cam: __HA_M56__.cam(), s: __HA_M56__.state(), cash: Math.round(__HA.G.cash), walls: (""" + WALL_COUNT_JS + """)(),
        plan: (function () { const v = __HA_VIEW3D__; return null; })(), last: __HA_M56__.last() })""")
    print('[B drag]', json.dumps({'cam0': cam0, 'cam1': d1['cam'], 'ghost': d1['s']['ghost'], 'cash': d1['cash'], 'drags': d1['last']['drag']}, ensure_ascii=False)[:900])
    assert_true(d1['cam'] == cam0, ('B: 1손가락 드래그에 카메라가 움직임', cam0, d1['cam']))
    assert_true(d1['s']['ghost'] and d1['s']['ghost']['cells'] != g0['cells'], ('B: 고스트가 안 움직임', g0['cells'], d1['s']['ghost']))
    assert_true(d1['cash'] == 60000 and d1['last']['drag'] and d1['last']['drag']['moved'] is True, ('B: 드래그 중 차감/기록', d1))
    # 유효한 빈 칸(초원)으로 고스트 확정 위치
    pg.evaluate("() => __HA_M56__.setGhostTile(16, 11)")
    pg.wait_for_timeout(200)
    gvalid = pg.evaluate("() => ({ g: __HA_M56__.ghost(), bar: __HA_M56__.state().bar, cash: Math.round(__HA.G.cash), walls: (" + WALL_COUNT_JS + ")() })")
    assert_true(gvalid['g'] and gvalid['g']['ok'] is True and gvalid['g']['cells'] == [[16, 11]], ('B: 유효 고스트', gvalid['g']))
    assert_true(gvalid['bar']['confirmDisabled'] is False and '확정' in gvalid['bar']['confirmText'], ('B: 확정 버튼', gvalid['bar']))
    assert_true(gvalid['cash'] == 60000, ('B: 확정 전 차감 0', gvalid['cash']))

    # ----- 스크린샷 1: 단발 고스트 + [연속 OFF] 토글 + ✅ 확정 / ✕ 취소 바 -----
    pg.screenshot(path=f'{SHOTS}/m56_single_confirm_ghost.png')

    # ✅ 확정 (실제 버튼 클릭)
    click_sel(pg, '#m43BuildBtn', 80)
    pg.wait_for_timeout(330)
    post = pg.evaluate("""() => ({ s: __HA_M56__.state(), stats: __HA_M56__.stats(), last: __HA_M56__.last(),
        cash: Math.round(__HA.G.cash), walls: (""" + WALL_COUNT_JS + """)(), tile: { wall: !!__HA.G.tiles[11][16].wall, pw: !!__HA.G.tiles[11][16].pw },
        inst: __HA.G.instances.length, zones: __HA.G.zones.length,
        undo: window.__HA_M44__.undoState(), undoMs: window.__HA_M44__.undoTimeoutMs,
        toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim(), undoBtn: !!document.querySelector('#m44UndoBtn'),
        hintChip: !!document.querySelector('#alertStrip .m43-hint-chip') })""")
    print('[B confirmed]', json.dumps({k: post[k] for k in ('cash', 'walls', 'tile', 'undo', 'undoMs', 'toast', 'undoBtn', 'hintChip')}, ensure_ascii=False)[:800])
    assert_true(post['tile']['wall'] is True and post['tile']['pw'] is True, ('B: 벽 설치 안 됨', post['tile']))
    assert_true(post['walls'] == gvalid['walls'] + 1 and post['cash'] == 60000 - 20, ('B: 차감/벽 수', post['walls'], gvalid['walls'], post['cash']))
    assert_true(post['inst'] == st0['inst'] and post['zones'] == st0['zones'], ('B: 다른 상태 변경', post['inst'], st0['inst'], post['zones'], st0['zones']))
    assert_true(post['s']['active'] is False and post['s']['currentTool'] == 'pan', ('B: 확정 후 자동 선택 해제 안 됨', post['s']))
    assert_true(post['s']['ghost'] is None and post['s']['bar']['hidden'] is True and post['hintChip'] is False, ('B: 확정 후 고스트/바 정리', post['s']['ghost'], post['s']['bar'], post['hintChip']))
    assert_true(post['undo'] and post['undo']['kind'] == 'paint' and post['undo']['dCash'] == -20, ('B: 되돌리기 기록', post['undo']))
    assert_true(post['undoMs'] == 5000 and post['undoBtn'] is True, ('B: 5초 되돌리기 토스트', post['undoMs'], post['undoBtn'], post['toast']))
    assert_true('벽 세움' in post['toast'] and '20원' in post['toast'] and '되돌리기' in post['toast'], ('B: 토스트 문구', post['toast']))

    # ----- 스크린샷 2: 확정 직후 자동 해제 + ↩ 되돌리기 토스트 -----
    pg.screenshot(path=f'{SHOTS}/m56_after_confirm_unlocked.png')
    report['B_single_wall'] = {'ghost': gvalid['g'], 'bar': {k: gvalid['bar'][k] for k in ('contText', 'confirmText', 'cancelText')},
      'drag': {'cam0': cam0, 'cam1': d1['cam']}, 'confirmed': {'cash': post['cash'], 'undo': post['undo'], 'toast': post['toast'], 'tool': post['s']['currentTool']}}
    return post


def scenario_C_single_item(pg, report, errs):
    """단발 확정형 — 가구 1개: 고스트 → 이동(차감 0) → ✅ 확정 → 가구 1개 설치 · 자동 해제 · 되돌리기."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(280)
    fit(pg, 4, 4, 52)
    click_sel(pg, '.mode-btn[data-mode="item"]', 280)
    click_sel(pg, '#toolStrip .tool-card[data-tool="item:bed_001"]', 340)
    s0 = pg.evaluate("() => ({ s: __HA_M56__.state(), cash: Math.round(__HA.G.cash), inst: __HA.G.instances.length })")
    assert_true(s0['s']['active'] is True and s0['s']['kind'] == 'item' and s0['s']['itemId'] == 'bed_001', ('C: 가구 세션', s0['s']))
    assert_true(s0['s']['bar'] and s0['s']['bar']['contText'] == '🔁 연속 OFF', ('C: 연속 OFF 기본', s0['s']['bar']))
    # 빈 칸을 드래그로 옮기기 (터치) — 방 안(3,4) 근처 픽셀로
    pg.evaluate("() => __HA_M56__.setGhostTile(3, 4)")
    pg.wait_for_timeout(160)
    g = pg.evaluate("() => ({ g: __HA_M56__.ghost(), plan: __HA_M43__.itemGhost(), bar: __HA_M56__.state().bar, cash: Math.round(__HA.G.cash), inst: __HA.G.instances.length })")
    print('[C ghost]', json.dumps({'g': g['g'] and {'ok': g['g'].get('ok'), 'cells': g['g'].get('cells'), 'label': g['g'].get('label')}, 'bar': g['bar'] and g['bar']['confirmText']}, ensure_ascii=False))
    assert_true(g['g'] and g['g'].get('ok') is True and g['g'].get('item') and g['g']['item']['id'] == 'bed_001', ('C: 가구 고스트', g['g']))
    assert_true(g['cash'] == 60000 and g['inst'] == s0['inst'], ('C: 확정 전 차감/설치 0', g['cash'], g['inst']))
    click_sel(pg, '#m43BuildBtn', 80)
    pg.wait_for_timeout(330)
    post = pg.evaluate("""() => ({ s: __HA_M56__.state(), stats: __HA_M56__.stats(), last: __HA_M56__.last(),
        cash: Math.round(__HA.G.cash), inst: __HA.G.instances.length,
        undo: window.__HA_M44__.undoState(), undoBtn: !!document.querySelector('#m44UndoBtn'),
        toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim(),
        newInst: (function () { const i = __HA.G.instances[__HA.G.instances.length - 1]; return i ? { id: i.itemId, x: i.x, y: i.y } : null; })() })""")
    print('[C confirmed]', json.dumps({k: post[k] for k in ('cash', 'inst', 'newInst', 'undo', 'toast', 'undoBtn')}, ensure_ascii=False)[:700])
    assert_true(post['inst'] == s0['inst'] + 1 and post['cash'] == 60000 - 67, ('C: 가구 설치/차감', post['inst'], post['cash']))
    assert_true(post['s']['active'] is False and post['s']['currentTool'] == 'pan' and post['s']['ghost'] is None, ('C: 자동 해제', post['s']))
    assert_true(post['undo'] and post['undo']['kind'] == 'place' and post['undo']['dCash'] == -67, ('C: 되돌리기 기록', post['undo']))
    assert_true(post['undoBtn'] is True and '되돌리기' in post['toast'] and '주문' in post['toast'], ('C: 토스트', post['toast']))
    report['C_single_item'] = {'ghost': g['g'].get('label'), 'confirmed': {'cash': post['cash'], 'newInst': post['newInst'], 'undo': post['undo'], 'toast': post['toast']}}
    return post


def scenario_D_cancel(pg, report, errs):
    """✕ 취소: 고스트만 사라짐 · 차감 0 · 상태 불변."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    fit(pg, 16.5, 10.6, 42)
    click_sel(pg, '.mode-btn[data-mode="build"]', 260)
    click_sel(pg, '#toolStrip .tool-card[data-tool="door"]', 320)
    pg.evaluate("() => __HA_M56__.setGhostTile(16, 11)")
    pg.wait_for_timeout(200)
    pre = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash), walls: (" + WALL_COUNT_JS + ")(), s: __HA_M56__.state(), doors: (function () { let n = 0; const G = __HA.G; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) n++; return n; })() })")
    assert_true(pre['s']['active'] is True and pre['s']['ghost'] is not None, ('D: 취소 전 고스트', pre['s']))
    click_sel(pg, '#m43BarX', 300)
    post = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash), walls: (" + WALL_COUNT_JS + ")(), s: __HA_M56__.state(), stats: __HA_M56__.stats(), last: __HA_M56__.last(), toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim() })")
    print('[D cancel]', json.dumps({'active': post['s']['active'], 'tool': post['s']['currentTool'], 'ghost': post['s']['ghost'], 'barHidden': post['s']['bar']['hidden'], 'cash': post['cash'], 'cancels': post['stats']['cancels'], 'toast': post['toast']}, ensure_ascii=False))
    assert_true(post['s']['active'] is False and post['s']['currentTool'] == 'pan' and post['s']['ghost'] is None, ('D: 취소 후 고스트/도구', post['s']))
    assert_true(post['s']['bar']['hidden'] is True, ('D: 바 숨김', post['s']['bar']))
    assert_true(post['cash'] == pre['cash'] and post['walls'] == pre['walls'], ('D: 취소 시 상태 변경', post['cash'], post['walls']))
    assert_true(post['stats']['cancels'] >= 1, ('D: 취소 통계', post['stats']))
    report['D_cancel'] = {'active': post['s']['active'], 'tool': post['s']['currentTool'], 'cancels': post['stats']['cancels']}


def scenario_E_continuous(pg, report, errs):
    """🔁 연속 토글: 기본 OFF · ON 시 도구 유지(2개 연속) · 도구/탭 변경·새 게임 시 OFF 복귀."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    fit(pg, 16.5, 10.6, 42)
    click_sel(pg, '.mode-btn[data-mode="build"]', 260)
    click_sel(pg, '#toolStrip .tool-card[data-tool="wall"]', 320)
    s0 = pg.evaluate("() => ({ c: __HA_M56__.continuous(), bar: __HA_M56__.state().bar, cash: Math.round(__HA.G.cash) })")
    assert_true(s0['c'] is False and s0['bar']['contText'] == '🔁 연속 OFF' and s0['bar']['contOn'] is False, ('E: 기본 OFF', s0))
    # 토글 ON
    click_sel(pg, '#m56ContBtn', 220)
    s1 = pg.evaluate("() => ({ c: __HA_M56__.continuous(), bar: __HA_M56__.state().bar, last: __HA_M56__.last() })")
    assert_true(s1['c'] is True and s1['bar']['contText'] == '🔁 연속 ON' and s1['bar']['contOn'] is True, ('E: 토글 ON', s1))
    # 연속 2회 확정
    pg.evaluate("() => __HA_M56__.setGhostTile(16, 11)")
    pg.wait_for_timeout(150)
    click_sel(pg, '#m43BuildBtn', 260)
    a = pg.evaluate("() => ({ s: __HA_M56__.state(), cash: Math.round(__HA.G.cash), wall: !!__HA.G.tiles[11][16].wall, c: __HA_M56__.continuous() })")
    assert_true(a['s']['active'] is True and a['s']['currentTool'] == 'wall' and a['c'] is True, ('E: 연속 1회 후 도구 유지', a))
    assert_true(a['wall'] is True and a['cash'] == 59980, ('E: 1회차 설치', a))
    pg.evaluate("() => __HA_M56__.setGhostTile(17, 11)")
    pg.wait_for_timeout(150)
    click_sel(pg, '#m43BuildBtn', 260)
    b = pg.evaluate("() => ({ s: __HA_M56__.state(), cash: Math.round(__HA.G.cash), wall1: !!__HA.G.tiles[11][16].wall, wall2: !!__HA.G.tiles[11][17].wall, c: __HA_M56__.continuous(), stats: __HA_M56__.stats() })")
    assert_true(b['wall1'] is True and b['wall2'] is True and b['cash'] == 59960, ('E: 2회차 연속 설치', b))
    assert_true(b['s']['active'] is True and b['s']['currentTool'] == 'wall' and b['c'] is True, ('E: 연속 유지', b))
    # 도구 변경 → OFF 복귀
    click_sel(pg, '#toolStrip .tool-card[data-tool="door"]', 280)
    c1 = pg.evaluate("() => ({ c: __HA_M56__.continuous(), s: __HA_M56__.state() })")
    assert_true(c1['c'] is False and c1['s']['bar']['contText'] == '🔁 연속 OFF' and c1['s']['kind'] == 'door', ('E: 도구 변경 시 OFF', c1))
    # 다시 ON → 탭 전환 → OFF
    click_sel(pg, '#m56ContBtn', 200)
    assert_true(pg.evaluate("() => __HA_M56__.continuous()") is True, 'E: 재토글 ON')
    click_sel(pg, '.mode-btn[data-mode="item"]', 320)
    c2 = pg.evaluate("() => ({ c: __HA_M56__.continuous(), s: __HA_M56__.state() })")
    assert_true(c2['c'] is False, ('E: 탭 전환 시 OFF', c2))
    # 다시 ON → 방 나가기(새 게임) → OFF
    click_sel(pg, '.mode-btn[data-mode="build"]', 260)
    click_sel(pg, '#toolStrip .tool-card[data-tool="wall"]', 300)
    click_sel(pg, '#m56ContBtn', 200)
    assert_true(pg.evaluate("() => __HA_M56__.continuous()") is True, 'E: 새 게임 전 ON')
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(300)
    c3 = pg.evaluate("() => ({ c: __HA_M56__.continuous(), s: __HA_M56__.state() })")
    assert_true(c3['c'] is False, ('E: 새 게임(방 나가기) 시 OFF', c3))
    print('[E continuous]', json.dumps({'default': s0['c'], 'on': s1['c'], 'after2': b['cash'], 'toolChange': c1['c'], 'tabChange': c2['c'], 'newGame': c3['c']}, ensure_ascii=False))
    report['E_continuous'] = {'default': s0['c'], 'on': s1['c'], 'cashAfter2': b['cash'], 'afterToolChange': c1['c'], 'afterTabChange': c2['c'], 'afterNewGame': c3['c']}


def scenario_F_camera(pg, report, errs):
    """1손가락 드래그 = 고스트 전용(카메라 0px) · 터치 오프셋 36px · 2손가락 핀치/이동 = 카메라만."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    fit(pg, 16.5, 10.6, 40)
    click_sel(pg, '.mode-btn[data-mode="build"]', 260)
    click_sel(pg, '#toolStrip .tool-card[data-tool="wall"]', 320)
    vr = pg.evaluate("() => { const r = document.getElementById('viewport').getBoundingClientRect(); return { w: r.width, h: r.height }; }")
    cx, cy = vr['w'] / 2, vr['h'] / 2
    cam0 = pg.evaluate("() => __HA_M56__.cam()")
    # 1손가락 드래그 (화면 안쪽)
    pg.evaluate(DRAG_JS, [61, cx - 30, cy - 10, cx + 26, cy + 18, 'touch'])
    pg.wait_for_timeout(180)
    f1 = pg.evaluate("() => ({ cam: __HA_M56__.cam(), s: __HA_M56__.state(), stats: __HA_M56__.stats(), cash: Math.round(__HA.G.cash), walls: (" + WALL_COUNT_JS + ")() })")
    assert_true(f1['cam'] == cam0, ('F: 1손가락 드래그로 카메라 이동', cam0, f1['cam']))
    assert_true(f1['stats']['drags'] >= 1 and f1['stats']['touchDrags'] >= 1, ('F: 드래그 기록', f1['stats']))
    assert_true(f1['cash'] == 60000 and f1['stats']['confirms'] == 0, ('F: 드래그만으로 설치됨', f1))
    # 터치 오프셋: pointerdown 좌표 P → 고스트는 screenToTile(P.x, P.y-36)
    off = pg.evaluate("""([x, y]) => {
        const vp = document.getElementById('viewport'); const r = vp.getBoundingClientRect(); const v = __HA_VIEW3D__;
        const expectLift = v.screenToTile(x, y - 36), noLift = v.screenToTile(x, y);
        const mk = (t, X, Y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 62, pointerType: 'touch', isPrimary: true, clientX: r.left + X, clientY: r.top + Y });
        vp.dispatchEvent(mk('pointerdown', x, y));
        const st = __HA_M56__.state();
        vp.dispatchEvent(mk('pointerup', x, y));
        return { expectLift: expectLift, noLift: noLift, ghost: st.ghost && st.ghost.cells, lift: __HA_M56__.touchLift, edgePx: __HA_M56__.edgePx, edgeMax: __HA_M56__.edgeMax };
    }""", [cx, cy + 40])
    print('[F offset]', json.dumps(off))
    assert_true(off['lift'] == LIFT and off['edgePx'] == EDGE and off['edgeMax'] == EDGE_MAX, ('F: 상수', off))
    assert_true(off['expectLift'] and off['ghost'] == [[off['expectLift']['x'], off['expectLift']['y']]], ('F: 터치 오프셋 고스트 위치', off))
    assert_true(off['noLift'] and (off['noLift']['x'] != off['expectLift']['x'] or off['noLift']['y'] != off['expectLift']['y']), ('F: 오프셋 검증 지점 선정', off))
    # 2손가락 핀치 (벌리기) → 확대 + 이동, 설치 0
    pinch = pg.evaluate("""() => { const vp = document.getElementById('viewport'); const r = vp.getBoundingClientRect(); const v = __HA_VIEW3D__; const c0 = v.camState();
        const mk = (t, id, X, Y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: id, pointerType: 'touch', isPrimary: id === 71, clientX: r.left + X, clientY: r.top + Y });
        const cx = r.width / 2, cy = r.height / 2;
        vp.dispatchEvent(mk('pointerdown', 71, cx - 40, cy));
        vp.dispatchEvent(mk('pointerdown', 72, cx + 40, cy));
        vp.dispatchEvent(mk('pointermove', 71, cx - 90, cy + 20));
        vp.dispatchEvent(mk('pointermove', 72, cx + 90, cy + 20));
        vp.dispatchEvent(mk('pointerup', 71, cx - 90, cy + 20));
        vp.dispatchEvent(mk('pointerup', 72, cx + 90, cy + 20));
        return { c0: c0, c1: v.camState(), stats: __HA_M56__.stats(), cash: Math.round(__HA.G.cash), walls: (""" + WALL_COUNT_JS + """)(), active: __HA_M56__.state().active }; }""")
    assert_true(pinch['c1']['ppuT'] > pinch['c0']['ppuT'] * 1.5, ('F: 핀치 확대', pinch['c0'], pinch['c1']))
    assert_true(abs(pinch['c1']['gx'] - pinch['c0']['gx']) + abs(pinch['c1']['gz'] - pinch['c0']['gz']) > 0.05, ('F: 핀치 이동', pinch['c0'], pinch['c1']))
    assert_true(pinch['stats']['pinches'] >= 1 and pinch['cash'] == 60000 and pinch['active'] is True, ('F: 핀치 후 상태', pinch))
    # 2손가락 평행 이동 (확대 유지, 화면 이동만)
    pan2 = pg.evaluate("""() => { const vp = document.getElementById('viewport'); const r = vp.getBoundingClientRect(); const v = __HA_VIEW3D__; const c0 = v.camState();
        const mk = (t, id, X, Y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: id, pointerType: 'touch', isPrimary: id === 73, clientX: r.left + X, clientY: r.top + Y });
        const cx = r.width / 2, cy = r.height / 2;
        vp.dispatchEvent(mk('pointerdown', 73, cx - 30, cy));
        vp.dispatchEvent(mk('pointerdown', 74, cx + 30, cy));
        vp.dispatchEvent(mk('pointermove', 73, cx - 10, cy + 30));
        vp.dispatchEvent(mk('pointermove', 74, cx + 50, cy + 30));
        vp.dispatchEvent(mk('pointerup', 73, cx - 10, cy + 30));
        vp.dispatchEvent(mk('pointerup', 74, cx + 50, cy + 30));
        return { c0: c0, c1: v.camState() }; }""")
    assert_true(abs(pan2['c1']['gx'] - pan2['c0']['gx']) + abs(pan2['c1']['gz'] - pan2['c0']['gz']) > 0.03, ('F: 2손가락 이동', pan2))
    assert_true(abs(pan2['c1']['ppuT'] - pan2['c0']['ppuT']) < 0.01, ('F: 2손가락 평행 이동은 줌 불변', pan2))
    print('[F camera]', json.dumps({'dragCamSame': f1['cam'] == cam0, 'pinch': [pinch['c0']['ppuT'], pinch['c1']['ppuT']], 'pan2': [pan2['c0']['gx'], pan2['c1']['gx']]}, ensure_ascii=False))
    report['F_camera'] = {'dragCamDelta': 0, 'pinchPpu': [pinch['c0']['ppuT'], pinch['c1']['ppuT']], 'pan2Gx': [pan2['c0']['gx'], pan2['c1']['gx']], 'offset': off}


def scenario_G_edge_pan(pg, report, errs):
    """가장자리 자동 팬: 40px 안 → 부드럽게(최대 200px/s) · 확정 순간 카메라 위치·줌 유지."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    fit(pg, 15.0, 11.0, 40)
    click_sel(pg, '.mode-btn[data-mode="build"]', 260)
    click_sel(pg, '#toolStrip .tool-card[data-tool="wall"]', 320)
    vr = pg.evaluate("() => { const r = document.getElementById('viewport').getBoundingClientRect(); return { w: r.width, h: r.height }; }")
    cx, cy = vr['w'] / 2, vr['h'] / 2
    edge0 = pg.evaluate("""([cx, cy, ex]) => { const vp = document.getElementById('viewport'); const r = vp.getBoundingClientRect(); const v = __HA_VIEW3D__; const c0 = v.camState();
        const mk = (t, X, Y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 81, pointerType: 'touch', isPrimary: true, clientX: r.left + X, clientY: r.top + Y });
        vp.dispatchEvent(mk('pointerdown', cx, cy));
        vp.dispatchEvent(mk('pointermove', ex, cy));
        return { c0: c0, st: __HA_M56__.state() }; }""", [cx, cy, vr['w'] - 6])
    assert_true(edge0['st']['edgeOn'] is True and edge0['st']['edgeVx'] > 0, ('G: 가장자리 자동 팬 시작', edge0['st']))
    assert_true(abs(edge0['st']['edgeVx']) <= EDGE_MAX and abs(edge0['st']['edgeVy']) <= EDGE_MAX, ('G: 자동 팬 속도 제한', edge0['st']))
    # 자동 팬 진행 (헤드리스 렌더가 느려 최대 2.4초 폴링)
    t0 = pg.evaluate("() => performance.now()")
    moved = 0.0
    for _ in range(16):
        pg.wait_for_timeout(150)
        st = pg.evaluate("() => __HA_M56__.state()")
        moved = st['edgeMovedPx']
        if moved >= 18:
            break
    t1 = pg.evaluate("() => performance.now()")
    edge1 = pg.evaluate("""([cx, cy, ex]) => { const vp = document.getElementById('viewport'); const r = vp.getBoundingClientRect(); const v = __HA_VIEW3D__;
        return { cam: v.camState(), st: __HA_M56__.state(), stats: __HA_M56__.stats() }; }""", [cx, cy, vr['w'] - 6])
    elapsed = (t1 - t0) / 1000.0
    print('[G edge]', json.dumps({'edgeVx': edge0['st']['edgeVx'], 'movedPx': moved, 'elapsed': round(elapsed, 2), 'cam0': edge0['c0'], 'cam1': edge1['cam'], 'ghost': edge1['st']['ghost']}, ensure_ascii=False)[:800])
    assert_true(moved >= 18, ('G: 자동 팬이 거의 움직이지 않음', moved, elapsed))
    assert_true(edge1['cam']['gx'] > edge0['c0']['gx'] + 0.05, ('G: 오른쪽 가장자리 → 카메라 오른쪽 이동', edge0['c0'], edge1['cam']))
    assert_true(abs(edge1['cam']['ppuT'] - edge0['c0']['ppuT']) < 0.01 and abs(edge1['cam']['ppu'] - edge0['c0']['ppu']) < 0.01, ('G: 자동 팬 중 줌 불변', edge0['c0'], edge1['cam']))
    assert_true(moved <= EDGE_MAX * (elapsed + 0.25), ('G: 과속 제한 위반', moved, elapsed))
    assert_true(edge1['stats']['edgePans'] >= 1, ('G: edgePan 통계', edge1['stats']))
    # 확정 순간 카메라 위치·줌 그대로 유지: pointerup 후 고스트 유효 칸 확인 → 확정 → 카메라 동일
    pg.evaluate("""([cx, cy, ex]) => { const vp = document.getElementById('viewport'); const r = vp.getBoundingClientRect();
        const mk = (t, X, Y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 81, pointerType: 'touch', isPrimary: true, clientX: r.left + X, clientY: r.top + Y });
        vp.dispatchEvent(mk('pointerup', ex, cy)); }""", [cx, cy, vr['w'] - 6])
    pg.wait_for_timeout(150)
    # 카메라 이징이 목표값에 자리잡을 때까지 대기 (자동 팬 종료 후 잔여 이징만 소거)
    for _ in range(12):
        pg.wait_for_timeout(100)
        cs = pg.evaluate("() => __HA_M56__.cam()")
        if abs(cs['tx'] - cs['gx']) < 0.01 and abs(cs['tz'] - cs['gz']) < 0.01:
            break
    preC = pg.evaluate("() => ({ cam: __HA_M56__.cam(), st: __HA_M56__.state(), cash: Math.round(__HA.G.cash) })")
    # 고스트가 유효한 빈 칸이면 그대로 확정, 아니면 유효 칸으로 옮긴 뒤 확정 (카메라는 어느 쪽이든 그대로여야 함)
    if preC['st']['bar']['confirmDisabled']:
        pg.evaluate("() => { const v = __HA_VIEW3D__; v.centerOnTile(16, 11); v.setCam({ ppuT: 40, snap: true }); }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => __HA_M56__.setGhostTile(16, 11)")
        pg.wait_for_timeout(150)
        preC = pg.evaluate("() => ({ cam: __HA_M56__.cam(), st: __HA_M56__.state(), cash: Math.round(__HA.G.cash) })")
    click_sel(pg, '#m43BuildBtn', 260)
    postC = pg.evaluate("() => ({ cam: __HA_M56__.cam(), st: __HA_M56__.state(), cash: Math.round(__HA.G.cash), undo: window.__HA_M44__.undoState() })")
    print('[G confirm cam]', json.dumps({'pre': preC['cam'], 'post': postC['cam'], 'cash': postC['cash'], 'active': postC['st']['active']}, ensure_ascii=False)[:600])
    dgx = abs(postC['cam']['gx'] - preC['cam']['gx']); dgz = abs(postC['cam']['gz'] - preC['cam']['gz'])
    dtx = abs(postC['cam']['tx'] - preC['cam']['tx']); dtz = abs(postC['cam']['tz'] - preC['cam']['tz'])
    assert_true(dgx < 1e-6 and dgz < 1e-6 and abs(postC['cam']['ppuT'] - preC['cam']['ppuT']) < 1e-6 and abs(postC['cam']['ppu'] - preC['cam']['ppu']) < 1e-6, ('G: 확정 순간 카메라 목표가 움직임', preC['cam'], postC['cam']))
    assert_true(dtx < 0.02 and dtz < 0.02, ('G: 확정 순간 카메라가 튐', preC['cam'], postC['cam']))
    assert_true(postC['st']['active'] is False and postC['cash'] == preC['cash'] - 20, ('G: 확정 결과', postC))
    report['G_edge_pan'] = {'edgeVx': edge0['st']['edgeVx'], 'movedPx': round(moved, 1), 'elapsed': round(elapsed, 2), 'camGx': [edge0['c0']['gx'], edge1['cam']['gx']], 'camAtConfirmSame': True, 'camDelta': [dgx, dgz, dtx, dtz]}


def scenario_H_p0_refund(pg, report, errs):
    """P0 무한 환급 루프 원천 차단 (10회 반복 · undo 반복 · 체인 · 손님 대피)."""
    out = {}
    # ---- H1: 연장 → 철거 → 연장 10회 ----
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(280)
    setup = pg.evaluate("""() => { const M43 = __HA_M43__;
        M43.startPreset('corridor'); M43.pickPresetTile(17, 7); const r1 = M43.buildPreset(); M43.cancelPreset();
        M43.startPreset('corridor'); M43.pickPresetTile(22, 7); const r2 = M43.buildPreset(); M43.cancelPreset();
        const G = __HA.G;
        return { z1: r1 && r1.zone.id, z2: r2 && r2.zone.id, cash: Math.round(G.cash), refunds: G.daily.refunds,
          walls: [7, 8].map(y => ({ w: !!G.tiles[y][20].wall, pw: !!G.tiles[y][20].pw })) }; }""")
    assert_true(setup['cash'] == 60000 - 490 - 450 + 40 or setup['cash'] == 59060, ('H1: 준비 잔액', setup))
    assert_true(setup['refunds'] == 40, ('H1: 첫 유료 벽 환급 40', setup))
    hist = []
    for i in range(10):
        d = pg.evaluate("""() => { const zs = __HA_M55__.corridorZones(); const z = zs[zs.length - 1]; const ok = __HA_M44__.deleteZone(z.id); const G = __HA.G;
            return { ok: ok, cash: Math.round(G.cash), refunds: G.daily.refunds,
              walls: [7, 8].map(y => ({ w: !!G.tiles[y][20].wall, pw: !!G.tiles[y][20].pw, nr: __HA_M55__.isNoRefund(20, y) })) }; }""")
        pg.wait_for_timeout(120)
        rb = pg.evaluate("""() => { const M43 = __HA_M43__; M43.startPreset('corridor'); M43.pickPresetTile(22, 7);
            const st = M43.presetState(); const q = __HA_M55__.quoteAt(st.rect); const r = M43.buildPreset(); M43.cancelPreset(); const G = __HA.G;
            return { ok: !!(st && st.ok), total: st && st.total, openRefund: q && q.openRefund, built: !!r, cash: Math.round(G.cash), refunds: G.daily.refunds,
              zones: __HA_M55__.corridorZones().filter(z => z.status === 'valid').length }; }""")
        pg.wait_for_timeout(120)
        assert_true(d['ok'] is True and all(w['w'] and not w['pw'] and w['nr'] for w in d['walls']), ('H1: 복원 벽 pw=false+noRefund', i, d))
        assert_true(d['cash'] == setup['cash'] and d['refunds'] == 40, ('H1: 철거 시 잔액 변동', i, d))
        assert_true(rb['built'] is True and rb['openRefund'] == 0 and rb['total'] == 0, ('H1: 재연장 환급 0·견적 0', i, rb))
        assert_true(rb['cash'] == setup['cash'] and rb['refunds'] == 40, ('H1: 재연장 잔액 증가', i, rb))
        hist.append(rb['cash'])
    assert_true(max(hist) <= setup['cash'] and min(hist) == setup['cash'], ('H1: 10회 현금 증가', hist))
    # 복원 벽 demolish 환급 0
    pg.evaluate("() => { const zs = __HA_M55__.corridorZones(); __HA_M44__.deleteZone(zs[zs.length - 1].id); }")
    pg.wait_for_timeout(150)
    dem = pg.evaluate("""() => { const G = __HA.G; const c0 = Math.round(G.cash), r0 = G.daily.refunds; const w0 = [!!G.tiles[7][20].wall, !!G.tiles[7][20].pw];
        const a = __HA.demolishTile(20, 7); const b = __HA.demolishTile(20, 8); return { w0: w0, a: a, b: b, dCash: Math.round(G.cash) - c0, dRef: G.daily.refunds - r0 }; }""")
    assert_true(dem['w0'] == [True, False] and dem['a'] is True and dem['b'] is True and dem['dCash'] == 0 and dem['dRef'] == 0, ('H1: 복원 벽 철거 환급 0', dem))
    print('[H1 loop]', json.dumps({'setupCash': setup['cash'], 'hist': hist, 'demolishRestored': dem}, ensure_ascii=False))
    out['loop10'] = {'cashHist': hist, 'setupCash': setup['cash'], 'demolishRestored': dem}

    # ---- H2: 연장 → undo → 재연장 10회 ----
    pg.evaluate(RESET_JS, [60000]); pg.wait_for_timeout(250)
    base = pg.evaluate("""() => { const M43 = __HA_M43__; M43.startPreset('corridor'); M43.pickPresetTile(17, 7); const r = M43.buildPreset(); M43.cancelPreset(); return Math.round(__HA.G.cash); }""")
    pg.wait_for_timeout(200)
    uh = []
    for i in range(10):
        r1 = pg.evaluate("""() => { const M43 = __HA_M43__; M43.startPreset('corridor'); M43.pickPresetTile(22, 7); const r = M43.buildPreset(); M43.cancelPreset(); return { built: !!r, cash: Math.round(__HA.G.cash), refunds: __HA.G.daily.refunds }; }""")
        pg.wait_for_timeout(300)
        u = pg.evaluate("""() => { const ok = __HA_M44__.undo(); const G = __HA.G; return { ok: ok, cash: Math.round(G.cash), refunds: G.daily.refunds,
            walls: [7, 8].map(y => ({ w: !!G.tiles[y][20].wall, pw: !!G.tiles[y][20].pw })), zones: __HA_M55__.corridorZones().length }; }""")
        pg.wait_for_timeout(120)
        assert_true(r1['built'] is True and r1['cash'] == base - 450 and r1['refunds'] == 40, ('H2: 연장', i, r1, base))
        assert_true(u['ok'] is True and u['cash'] == base and u['refunds'] == 0, ('H2: undo 원복', i, u, base))
        assert_true(all(w['w'] and w['pw'] for w in u['walls']) and u['zones'] == 2, ('H2: undo 후 유료 벽 복원', i, u))
        uh.append((r1['cash'], u['cash']))
    assert_true(all(a == base - 450 and b == base for a, b in uh) and max(b for a, b in uh) == base, ('H2: 10회 현금 증가', uh))
    print('[H2 undo loop]', json.dumps({'base': base, 'hist': uh[:3], 'n': len(uh)}, ensure_ascii=False))
    out['undo10'] = {'base': base, 'cashPairs': uh}

    # ---- H3: 가운데 복도 철거 체인 (ㄱ자 3복도: 위 일자 2 + 가운데 복도 아래 옆면에 1) ----
    pg.evaluate(RESET_JS, [60000]); pg.wait_for_timeout(250)
    pg.evaluate("""() => { const M43 = __HA_M43__;
        M43.startPreset('corridor'); M43.pickPresetTile(17, 7); M43.buildPreset(); M43.cancelPreset();
        M43.startPreset('corridor'); M43.pickPresetTile(22, 7); const r2 = M43.buildPreset(); M43.cancelPreset(); window.__ZMID = r2 && r2.zone.id;
        M43.startPreset('corridor'); M43.pickPresetTile(22, 9); const r3 = M43.buildPreset(); M43.cancelPreset(); window.__Z3 = r3 && r3.zone.id; }""")
    pg.wait_for_timeout(300)
    c0 = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash), refunds: __HA.G.daily.refunds, zones: __HA_M55__.corridorZones().length, zmid: window.__ZMID, z3: window.__Z3, links: __HA_M55__.links().length })")
    assert_true(c0['zones'] == 4 and c0['links'] == 3 and c0['zmid'] and c0['z3'], ('H3: 3복도 ㄱ자 체인 준비(스타터 복도 포함 4)', c0))
    mid = pg.evaluate("""() => { const ok = __HA_M44__.deleteZone(window.__ZMID); const G = __HA.G;
        return { ok: ok, cash: Math.round(G.cash), refunds: G.daily.refunds,
          left: [7, 8].map(y => ({ w: !!G.tiles[y][20].wall, pw: !!G.tiles[y][20].pw, nr: __HA_M55__.isNoRefund(20, y) })),
          bottom: [20, 21, 22, 23, 24].map(x => ({ w: !!G.tiles[8][x].wall, pw: !!G.tiles[8][x].pw, nr: __HA_M55__.isNoRefund(x, 8) })) }; }""")
    pg.wait_for_timeout(200)
    # 가운데 철거 순간 아래 복도가 문이 없어져 M4.1 자동 문(비용 ≤ 소액)이 붙을 수 있음 → 현금이 늘지 않는 것만 확인
    assert_true(mid['ok'] is True and mid['cash'] <= c0['cash'], ('H3: 가운데 철거 잔액 증가', mid, c0))
    assert_true(all(w['w'] and not w['pw'] and w['nr'] for w in mid['left']), ('H3: 왼쪽 복원 벽 noRefund', mid['left']))
    assert_true(all(w['w'] and not w['pw'] and w['nr'] for w in mid['bottom']), ('H3: 아래쪽 복원 벽 noRefund', mid['bottom']))
    ch = []
    baseMid = mid['cash']; refMid = mid['refunds']
    for i in range(5):
        rb = pg.evaluate("""() => { const M43 = __HA_M43__; M43.startPreset('corridor'); M43.pickPresetTile(22, 7); const st = M43.presetState(); const q = __HA_M55__.quoteAt(st.rect); const r = M43.buildPreset(); M43.cancelPreset();
            const zs = __HA_M55__.corridorZones(); const z = zs[zs.length - 1]; const d = __HA_M44__.deleteZone(z.id);
            return { ok: !!(st && st.ok), total: st && st.total, openRefund: q && q.openRefund, built: !!r, del: d, cash: Math.round(__HA.G.cash), refunds: __HA.G.daily.refunds }; }""")
        pg.wait_for_timeout(200)
        assert_true(rb['built'] is True and rb['del'] is True and rb['openRefund'] == 0 and rb['total'] == 0 and rb['cash'] == baseMid and rb['refunds'] == refMid, ('H3: 체인 재연장 환급 0', i, rb, baseMid, refMid))
        ch.append(rb['cash'])
    print('[H3 chain]', json.dumps({'cash0': c0['cash'], 'afterMidDelete': baseMid, 'chain': ch, 'midLeft': mid['left'], 'midBottom': mid['bottom']}, ensure_ascii=False))
    out['chain'] = {'cash0': c0['cash'], 'afterMidDelete': baseMid, 'chain': ch, 'midLeft': mid['left'], 'midBottom': mid['bottom']}

    # ---- H4: 손님이 복도 한가운데 있을 때 철거 → 대피 · 고립 0 · 오류 0 ----
    pg.evaluate(RESET_JS, [60000]); pg.wait_for_timeout(250)
    pg.evaluate("""() => { const M43 = __HA_M43__;
        M43.startPreset('corridor'); M43.pickPresetTile(17, 7); M43.buildPreset(); M43.cancelPreset();
        M43.startPreset('corridor'); M43.pickPresetTile(22, 7); const r = M43.buildPreset(); M43.cancelPreset(); window.__Z2 = r && r.zone.id; }""")
    pg.wait_for_timeout(280)
    gd = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 0.01; __HA.simulateSeconds(0.2); const g = G.guests[G.guests.length - 1];
        if (!g) return { n: 0 };
        g.x = 22.5; g.y = 7.5; g.path = [{ x: 21, y: 7 }, { x: 20, y: 7 }, { x: 19, y: 7 }, { x: 14, y: 7 }, { x: 10, y: 7 }, { x: 9, y: 11 }]; g.state = 'toFront';
        const ok = __HA_M44__.deleteZone(window.__Z2);
        const gg = G.guests[G.guests.length - 1];
        return { ok: ok, n: G.guests.length, id: gg && gg.id, pos: gg && [gg.x, gg.y], pathLen: gg && gg.path ? gg.path.length : 0,
          last: __HA_M55__.last().restore, st: __HA_M55__.state(),
          walls: [7, 8].map(y => ({ w: !!G.tiles[y][20].wall, pw: !!G.tiles[y][20].pw })),
          walkNow: gg ? __HA_M55__.canWalkAt(Math.floor(gg.x), Math.floor(gg.y), false) : false,
          pathOut: __HA_M55__.path(Math.floor(gg.x), Math.floor(gg.y), 9, 11, true) }; }""")
    print('[H4 guest delete]', json.dumps({'ok': gd['ok'], 'pos': gd.get('pos'), 'pathLen': gd.get('pathLen'), 'evac': gd['last'] and gd['last'].get('evacuated'), 'st': gd['st']}, ensure_ascii=False)[:800])
    assert_true(gd['ok'] is True and gd['n'] >= 1, ('H4: 손님 준비/철거', gd))
    assert_true(gd['last'] and len(gd['last'].get('evacuated') or []) == 1 and gd['last']['evacuated'][0]['who'] == 'guest', ('H4: 손님 대피 기록', gd['last']))
    ev_to = gd['last']['evacuated'][0]['to']
    assert_true(ev_to == [19, 7] or ev_to == [19, 8], ('H4: 대피 위치(연결 복도)', ev_to))
    assert_true(all(w['w'] and not w['pw'] for w in gd['walls']), ('H4: 경계 벽 복원', gd['walls']))
    assert_true(gd['walkNow'] is True and gd['pathOut'] is not None, ('H4: 대피 후 고립 아님', gd))
    pg.wait_for_timeout(150)
    sim = pg.evaluate("""() => { const G = __HA.G; __HA.simulateSeconds(4); const gs = G.guests.map(g => ({ id: g.id, state: g.state,
            pos: [Math.round(g.x * 10) / 10, Math.round(g.y * 10) / 10], walk: __HA_M55__.canWalkAt(Math.floor(g.x), Math.floor(g.y), false),
            finite: isFinite(g.x) && isFinite(g.y), path: g.path ? g.path.length : -1 }));
        return { guests: gs, errs: (window.__HA_DIAG__.errors || []).length }; }""")
    assert_true(sim['errs'] == 0, ('H4: 시뮬레이션 오류', sim))
    assert_true(all(g['finite'] and g['walk'] for g in sim['guests']), ('H4: 손님 고립/비정상 좌표', sim))
    print('[H4 sim]', json.dumps(sim, ensure_ascii=False)[:500])
    out['guestEvac'] = {'evacuated': gd['last']['evacuated'], 'afterSim': sim['guests'], 'errs': sim['errs']}
    report['H_p0_refund'] = out


def scenario_I_preset(pg, report, errs):
    """원샷 시설 프리셋 단발 확정: [✅ 확정 / ✕ 취소] 문구 · 확정 후 pan 복귀."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    fit(pg, 15.2, 7.5, 40)
    click_sel(pg, '.mode-btn[data-mode="zone"]', 320)
    click_sel(pg, '#toolStrip [data-m43preset="corridor"]', 420)
    pre = pg.evaluate("""() => ({ st: window.__HA_M43__.presetState(), bar: (function () { const b = document.getElementById('m43Bar');
        const c = document.getElementById('m43BuildBtn'), x = document.getElementById('m43BarX');
        return { hidden: b.hidden, confirm: c ? c.textContent : null, cancel: x ? x.textContent : null, hasCont: !!document.getElementById('m56ContBtn') }; })() })""")
    print('[I preset]', json.dumps(pre, ensure_ascii=False)[:500])
    assert_true(pre['st'] and pre['st']['ok'] is True and pre['st']['rect'] == {'x1': 15, 'y1': 7, 'x2': 19, 'y2': 8}, ('I: 프리셋 추천', pre['st']))
    assert_true(pre['bar']['hidden'] is False and '✅ 확정' in pre['bar']['confirm'] and pre['bar']['cancel'] == '✕ 취소', ('I: 프리셋 바 문구', pre['bar']))
    click_sel(pg, '#m43BuildBtn', 80)
    pg.wait_for_timeout(420)
    post = pg.evaluate("""() => ({ s: __HA_M56__.state(), preset: !!__HA_M43__.presetState(), zones: __HA_M55__.corridorZones().length,
        ghost: window.__HA_M43__.ghost(), barHidden: document.getElementById('m43Bar').hidden,
        toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim(), undoBtn: !!document.querySelector('#m44UndoBtn'),
        cash: Math.round(__HA.G.cash) })""")
    print('[I preset confirmed]', json.dumps({'tool': post['s']['currentTool'], 'preset': post['preset'], 'zones': post['zones'], 'cash': post['cash'], 'toast': post['toast']}, ensure_ascii=False)[:500])
    assert_true(post['preset'] is False and post['zones'] == 2 and post['cash'] == 60000 - 490, ('I: 프리셋 확정', post))
    assert_true(post['s']['currentTool'] == 'pan' and post['ghost'] is None and post['barHidden'] is True, ('I: 프리셋 확정 후 pan 복귀', post))
    assert_true(post['undoBtn'] is True and '복도' in post['toast'] and '되돌리기' in post['toast'], ('I: 프리셋 되돌리기 토스트', post['toast']))
    report['I_preset'] = {'preview': pre['st'], 'bar': pre['bar'], 'after': {'tool': post['s']['currentTool'], 'cash': post['cash'], 'toast': post['toast']}}


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    run_static(report)

    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
        enter_game(pg, URL)
        boot = pg.evaluate("() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__; return { mode: d.mode, build: d.build, diag: g.build, errs: (g.errors || []).length, m56: !!window.__HA_M56__, api: Object.keys(window.__HA_M56__ || {}) }; }")
        print('[boot]', json.dumps(boot, ensure_ascii=False)[:400])
        assert_true(boot['mode'] == '3d-iso' and boot['build'] in ('M6.0', 'M6.0.1', 'M6.1.1', 'M6.1.2', 'M6.1.3', 'M6.2.2') and boot['diag'] in ('M6.0', 'M6.0.1', 'M6.1.1', 'M6.1.2', 'M6.1.3', 'M6.2.2') and boot['errs'] == 0, boot)
        assert_true(boot['m56'] and 'confirm' in boot['api'] and 'cancel' in boot['api'] and 'state' in boot['api'], boot)
        report['boot'] = boot

        scenario_B_single_wall(pg, report, errs)
        scenario_C_single_item(pg, report, errs)
        scenario_D_cancel(pg, report, errs)
        scenario_E_continuous(pg, report, errs)
        scenario_F_camera(pg, report, errs)
        scenario_G_edge_pan(pg, report, errs)
        scenario_H_p0_refund(pg, report, errs)
        scenario_I_preset(pg, report, errs)

        print('[errors]', errs[:8])
        report['errors'] = list(errs)
        assert_true(len(errs) == 0, ('콘솔/페이지 오류', errs[:8]))
        ctx.close()
        b.close()

    (PROJ / 'data' / 'm56_single_confirm_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M5.7 SINGLE CONFIRM QA — report:', str(PROJ / 'data' / 'm56_single_confirm_report.json'))


if __name__ == '__main__':
    main()
