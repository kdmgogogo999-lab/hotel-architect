#!/usr/bin/env python3
"""M5.5 QA — 복도 자동 연결 · 복도↔복도 경계 벽 자동 개방 패치

검증 항목 (WebGL 완전 차단 헤드리스 Chromium · 384×824)
 A  정적 검사: BUILD=M5.5 · __M55_ACTIVE__ · __HA_M55__ API · 점선 하이라이트 코드 · 외부 URL 0
 B  일자 연장 (기존 복도 끝 벽에 복도 세트 5×2):
      자동 추천 = 맞닿는 자리 → 미리보기 허용(차단 X) → 열릴 벽 openCells 하이라이트 ·
      상태 힌트 '✨ 맞닿은 복도 벽이 자동으로 열려요' + 바 문구 · 스크린샷 m55_corridor_preview_open.png
      확정: 경계 벽 2칸 제거 · 두 복도 valid · 견적==차감(오차 0) · 잔액 불변식 · ↩ 되돌리기 토스트에 ✨ ·
      연결 토스트 1회 · 손님/직원 BFS 끝까지 통과 · 스크린샷 m55_corridor_connected.png
 C  유료 벽 환급: 첫 복도 세트의 유료 끝 벽(pw)에 2차 연장 → 환급 40원 · capex−refunds==견적 ·
      연결 토스트 쿨다운(1회만) · 3구역 일자 복도 BFS 통과
 D  ㄱ자 연결: 기존 복도 옆면(아래)에 수직 연장 → 공유 벽 5칸 개방 · 두 복도 valid · 통과 ·
      방↔방 벽/외벽 원형 보존 확인
 E  경계 보호: 복도와 무관한 벽(객실벽·외벽) 포함 배치는 기존처럼 차단·상태 불변
 F  철거/되돌리기: ↩ 되돌리기로 개방 벽·환급 원복 · 복도 구역 삭제 시 노출 경계 벽 자동 복원 ·
      복원 자리에 가구/사람이 있으면 덮어쓰지 않고 경고 안내 · 삭제 되돌리기 시 연결 상태 복원
 G  저장/재접속: 개방 상태·링크 저장 후 새로고침해도 유지(valid · 벽 없음 · links 보존)

스크린샷: screenshots/m55_corridor_preview_open.png · screenshots/m55_corridor_connected.png
출력: data/m55_corridor_connect_report.json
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
HINT = '✨ 맞닿은 복도 벽이 자동으로 열려요'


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
    try { if (window.__HA_M43__) { window.__HA_M43__.cancelPreset(); } } catch (e) {}
    return true;
}"""


SNAP_STATE_JS = """() => { const G = __HA.G;
    return { cash: Math.round(G.cash), capex: G.daily.capex || 0, refunds: G.daily.refunds || 0,
      zones: G.zones.map(z => ({ id: z.id, type: z.type, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, status: z.status, reasons: (z.reasonCodes || []).slice() })),
      walls: (function () { const a = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall || G.tiles[y][x].door) a.push(x + ',' + y + (G.tiles[y][x].door ? 'd' : 'w')); return a.sort(); })(),
      m55: window.__HA_M55__.state(), links: window.__HA_M55__.links(), last: window.__HA_M55__.last() }; }"""


def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m55 = (PROJ / 'm2_parts' / 'm55_extras.js').read_text(encoding='utf-8')
    view = (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')
    m46 = (PROJ / 'm2_parts' / 'm46_extras.js').read_text(encoding='utf-8')
    gi = (PROJ / '.gitignore').read_text(encoding='utf-8')
    st = {
        'build_tag': ('BUILD=M6.0' in html or 'BUILD=M6.0.1' in html or 'BUILD=M6.1.1' in html or 'BUILD=M6.1.2' in html or 'BUILD=M6.2.1' in html) and ('data-build-end="M6.0"' in html or 'data-build-end="M6.0.1"' in html or 'data-build-end="M6.1.1"' in html or 'data-build-end="M6.1.2"' in html or 'data-build-end="M6.2.1"' in html),
        'diag_build': ("build: 'M6.0'" in html or "build: 'M6.0.1'" in html or "build: 'M6.1.1'" in html or "build: 'M6.1.2'" in html or "build: 'M6.2.1'" in html),
        'has_m55_chunk': 'window.__M55_ACTIVE__' in html and 'window.__HA_M55__' in html,
        'has_hook': '__HA_M55_HOOK__' in html and 'beforeApply' in html and '__HA_M55_HOOK__.beforeApply(p, rect)' in m46,
        'toast_msg_in_m46': '✨ 복도 이어짐' in m46,
        'ghost_open_dash': 'g.openCells && g.openCells.length' in view and 'setLineDash' in view and 'openCells' in html,
        'hint_text': HINT in m55 and HINT in html,
        'no_external': ('http://' not in m55 and 'https://' not in m55),
        'restore_fn': 'm55OnZoneRemoved' in m55 and 'm55TryRestoreCell' in m55 and '가구·사람' in m55,
        'validate_wrap': 'validateZone = function' in m55 and 'm55ValidateCorridor' in m55,
        'snapshot_persist': 's.m55' in m55 and 'snap.m55' in m55,
        'gitignore_backup': ('backup/' in gi),
    }
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('A static fail', st))
    report['A_static'] = st


def scenario_B_straight(pg, report, errs):
    """일자 연장: 미리보기(하이라이트·힌트) → 확정(벽 제거·견적 일치·BFS) · 스크린샷 2장."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(300)
    click_sel(pg, '.mode-btn[data-mode="zone"]', 360)
    assert_true(pg.evaluate("() => document.querySelectorAll('#toolStrip [data-m43preset]').length") == 12, 'preset cards != 12')
    click_sel(pg, '#toolStrip [data-m43preset="corridor"]', 420)
    pv = pg.evaluate("""() => { const st = __HA_M43__.presetState(); const g = window.__HA_M43__.ghost();
        const bar = document.getElementById('m43Bar');
        const info = bar.querySelector('.m43-bar-info');
        const chip = document.querySelector('#alertStrip .m43-hint-chip');
        const G = __HA.G; const cor = G.zones.filter(z => z.type === 'corridor');
        return { st: st, ghost: g, info: info ? info.textContent : null, chip: chip ? chip.textContent : null,
          hint: window.__HA_M43__.hint(), barHidden: bar.hidden,
          walls: [!!G.tiles[7][15].wall, !!G.tiles[8][15].wall], cash: Math.round(G.cash),
          corIds: cor.map(z => z.id) }; }""")
    print('[B preview]', json.dumps({'st': pv['st'], 'ghost': {'n': len(pv['ghost']['cells']), 'ok': pv['ghost']['ok'], 'openCells': pv['ghost'].get('openCells'), 'hint': pv['ghost'].get('hint'), 'label': pv['ghost'].get('label')},
                                    'info': pv['info'], 'chip': pv['chip'], 'hint': pv['hint']}, ensure_ascii=False))
    assert_true(pv['st']['ok'] is True and pv['st']['autoSpot'] is True, ('B: 자동 추천 실패', pv['st']))
    assert_true(pv['st']['rect'] == {'x1': 15, 'y1': 7, 'x2': 19, 'y2': 8}, ('B: 추천 rect', pv['st']))
    assert_true(pv['st']['total'] == 490, ('B: 견적', pv['st']))
    assert_true(pv['ghost']['ok'] is True and len(pv['ghost']['cells']) == 10, pv['ghost'])
    assert_true(pv['ghost'].get('openCells') == [[15, 7], [15, 8]], ('B: 열릴 벽 하이라이트', pv['ghost'].get('openCells')))
    assert_true(pv['ghost'].get('hint') == HINT and pv['hint'] == HINT and pv['chip'] == HINT, ('B: 상태 힌트', pv['ghost'].get('hint'), pv['hint'], pv['chip']))
    assert_true('벽 열림' in (pv['ghost'].get('label') or ''), pv['ghost'].get('label'))
    assert_true(pv['info'] is not None and '벽 자동 열림' in pv['info'], ('B: 바 문구', pv['info']))
    assert_true(pv['barHidden'] is False, 'B: 액션 바 숨김')

    # ----- 스크린샷 1: 미리보기(열릴 벽 점선 하이라이트 + 상태 힌트) -----
    fit(pg, 15.2, 7.5, 40)
    pg.screenshot(path=f'{SHOTS}/m55_corridor_preview_open.png')

    # ----- 확정 (실제 버튼 클릭) -----
    pre = pg.evaluate("() => { const G = __HA.G; return { cash: G.cash, capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, corIds: G.zones.filter(z => z.type === 'corridor').map(z => z.id) }; }")
    click_sel(pg, '#m43BuildBtn', 80)
    pg.wait_for_timeout(420)   # 완료 토스트(150ms) 표시 시점
    post = pg.evaluate("""() => { const G = __HA.G; const zs = __HA_M55__.corridorZones();
        const lk = __HA_M55__.links();
        return { cash: Math.round(G.cash), capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, zones: zs,
          walls: [G.tiles[7][15], G.tiles[8][15]].map(t => ({ wall: !!t.wall, door: !!t.door, floor: t.floor })),
          last: __HA_M43__.last().preset, undo: window.__HA_M44__.undoState(), links: lk,
          toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim(),
          toastUndoBtn: !!document.querySelector('#m44UndoBtn'),
          ghost: window.__HA_M43__.ghost(), barHidden: document.getElementById('m43Bar').hidden,
          m55: window.__HA_M55__.state(), lastToast: window.__HA_M55__.lastToast(), last55: __HA_M55__.last(),
          hint: window.__HA_M43__.hint(), chip: !!document.querySelector('#alertStrip .m43-hint-chip') }; }""")
    print('[B built]', json.dumps({k: post[k] for k in ('cash', 'capex', 'refunds', 'zones', 'walls', 'last', 'undo', 'toast', 'toastUndoBtn', 'ghost', 'barHidden', 'm55', 'lastToast')}, ensure_ascii=False)[:1700])
    qtotal = pv['st']['total']
    assert_true(post['zones'] and len(post['zones']) == 2 and all(z['status'] == 'valid' and z['reasons'] == [] for z in post['zones']), ('B: 구역 valid', post['zones']))
    nz = [z for z in post['zones'] if z['r'] == [15, 7, 19, 8]]
    assert_true(len(nz) == 1, ('B: 새 복도 구역', post['zones']))
    assert_true(all((not w['wall']) and (not w['door']) and w['floor'] == 'carpet' for w in post['walls']), ('B: 경계 벽 제거', post['walls']))
    assert_true(post['last']['quoteTotal'] == qtotal and post['last']['cashDelta'] == -qtotal, ('B: 견적==차감', post['last'], qtotal))
    assert_true(post['cash'] == round(pre['cash']) - qtotal, ('B: 잔액', post['cash'], pre['cash'], qtotal))
    assert_true((post['capex'] - pre['capex']) == qtotal and (post['refunds'] - pre['refunds']) == 0 and (post['capex'] - pre['capex']) - (post['refunds'] - pre['refunds']) == qtotal, ('B: 잔액 불변식', post['capex'] - pre['capex'], post['refunds'] - pre['refunds']))
    assert_true(post['undo'] and post['undo']['kind'] == 'preset' and post['undo']['dCash'] == -qtotal, ('B: 되돌리기 기록', post['undo']))
    assert_true('✨ 복도 이어짐' in post['toast'] and '되돌리기' in post['toast'] and post['toastUndoBtn'], ('B: 연결 완료 토스트', post['toast'], post['toastUndoBtn']))
    assert_true(post['ghost'] is None and post['barHidden'] is True and post['chip'] is False, ('B: 빌드 후 정리', post['ghost'], post['barHidden'], post['chip']))
    assert_true(post['m55']['connectedBuilds'] == 1 and post['m55']['toasts'] == 1 and post['lastToast'] is not None, ('B: 연결 통계/토스트', post['m55']))
    assert_true(len(post['links']) == 1 and len(post['links'][0]['cells']) == 2 and post['links'][0]['b'] == nz[0]['id'], ('B: 연결 링크', post['links']))
    assert_true(sorted([tuple(c[:2]) for c in post['links'][0]['cells']]) == [(15, 7), (15, 8)], post['links'])

    # 손님/직원 BFS 통과 (양방향)
    pf = pg.evaluate("""() => { const staffP = __HA_M55__.path(7, 13, 19, 7, false);
        const guestP = __HA_M55__.path(7, 13, 19, 8, true);
        const revP = __HA_M55__.path(19, 7, 7, 13, false);
        const walkAll = (p) => { if (!p) return false; for (const c of p) { if (!__HA_M55__.canWalkAt(c[0], c[1], false)) return false; } return true; };
        return { staffP: staffP, guestP: guestP, revP: revP, walkStaff: walkAll(staffP), walkGuest: (function(){ if (!guestP) return false; for (const c of guestP) if (!__HA_M55__.canWalkAt(c[0], c[1], true)) return false; return true; })() }; }""")
    assert_true(pf['staffP'] and [15, 7] in pf['staffP'] and pf['walkStaff'] is True, ('B: 직원 BFS', pf['staffP']))
    assert_true(pf['guestP'] and [15, 8] in pf['guestP'] and pf['walkGuest'] is True, ('B: 손님 BFS', pf['guestP']))
    assert_true(pf['revP'] and [15, 7] in pf['revP'], ('B: 역방향 BFS', pf['revP']))

    # ----- 스크린샷 2: 확정 후 뻥 뚫린 일자 복도 (되돌리기 토스트 포함) -----
    fit(pg, 15.2, 7.5, 40)
    pg.screenshot(path=f'{SHOTS}/m55_corridor_connected.png')

    report['B_straight'] = {'preview': pv['st'], 'ghostHint': pv['ghost'].get('hint'), 'openCells': pv['ghost'].get('openCells'), 'info': pv['info'], 'chip': pv['chip'],
      'built': {'zones': post['zones'], 'walls': post['walls'], 'last': post['last'], 'undo': post['undo'], 'toast': post['toast'], 'm55': post['m55']},
      'links': post['links'], 'path': {'staff': pf['staffP'][-6:], 'guest': pf['guestP'][-6:]}}
    return post


def scenario_C_paid_refund(pg, report, errs):
    """2차 연장: 유료 벽(pw) 개방 환급 40원 · 불변식 · 토스트 쿨다운(1회만)."""
    pg.wait_for_timeout(120)
    pre = pg.evaluate("""() => { const G = __HA.G;
        return { cash: G.cash, capex: G.daily.capex || 0, refunds: G.daily.refunds || 0,
          endWalls: [{ wall: !!G.tiles[7][20].wall, pw: !!G.tiles[7][20].pw }, { wall: !!G.tiles[8][20].wall, pw: !!G.tiles[8][20].pw }],
          links0: __HA_M55__.links().length, st: __HA_M55__.state(), toast0: window.__HA_M55__.lastToast() }; }""")
    assert_true(all(w['wall'] and w['pw'] for w in pre['endWalls']), ('C: 첫 연장 끝벽 유료 아님', pre['endWalls']))
    # 4초 쿨다운 이내에 바로 2차 연장 (토스트 억제 검증)
    click_sel(pg, '#toolStrip [data-m43preset="corridor"]', 400)
    pv = pg.evaluate("""() => { const st = __HA_M43__.presetState(); const g = window.__HA_M43__.ghost();
        const q = __HA_M55__.quoteAt(st.rect);
        return { st: st, openCells: g && g.openCells, hint: g && g.hint, q: q, chip: (document.querySelector('#alertStrip .m43-hint-chip') || {}).textContent || null }; }""")
    print('[C preview]', json.dumps({'st': pv['st'], 'openCells': pv['openCells'], 'hint': pv['hint'], 'q': pv['q'] and {k: pv['q'][k] for k in ('ok', 'total', 'openRefund', 'openCells', 'connected')}, 'chip': pv['chip']}, ensure_ascii=False))
    assert_true(pv['st']['rect'] == {'x1': 20, 'y1': 7, 'x2': 24, 'y2': 8} and pv['st']['ok'] and pv['st']['total'] == 450, ('C: 추천/견적', pv['st']))
    assert_true(pv['openCells'] == [[20, 7], [20, 8]] and pv['hint'] == HINT and pv['chip'] == HINT, ('C: 하이라이트/힌트', pv['openCells'], pv['hint'], pv['chip']))
    assert_true(pv['q']['openRefund'] == 40, ('C: 환급 견적', pv['q']))
    click_sel(pg, '#m43BuildBtn', 80)
    pg.wait_for_timeout(420)
    post = pg.evaluate("""() => { const G = __HA.G; const zs = __HA_M55__.corridorZones();
        return { cash: Math.round(G.cash), capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, zones: zs,
          walls: [G.tiles[7][20], G.tiles[8][20]].map(t => ({ wall: !!t.wall, floor: t.floor })),
          last: __HA_M43__.last().preset, undo: window.__HA_M44__.undoState(), links: __HA_M55__.links(),
          m55: __HA_M55__.state(), toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim(),
          path: __HA_M55__.path(7, 13, 24, 8, false), pathG: __HA_M55__.path(7, 13, 24, 7, true) }; }""")
    print('[C built]', json.dumps({k: post[k] for k in ('cash', 'capex', 'refunds', 'zones', 'walls', 'last', 'undo', 'm55', 'toast')}, ensure_ascii=False)[:1200])
    cap, ref = post['capex'] - pre['capex'], post['refunds'] - pre['refunds']
    assert_true(len(post['zones']) == 3 and all(z['status'] == 'valid' for z in post['zones']), ('C: 3복도 valid', post['zones']))
    assert_true(all((not w['wall']) and w['floor'] == 'carpet' for w in post['walls']), ('C: 유료 벽 제거', post['walls']))
    assert_true(post['last']['quoteTotal'] == 450 and post['last']['cashDelta'] == -450, ('C: 견적==차감', post['last']))
    assert_true(post['cash'] == round(pre['cash']) - 450, ('C: 잔액', post['cash'], pre['cash']))
    assert_true(cap == 490 and ref == 40 and cap - ref == 450, ('C: capex/refund 불변식', cap, ref))
    assert_true(post['undo'] and post['undo']['dCash'] == -450, ('C: undo dCash', post['undo']))
    assert_true(post['m55']['connectedBuilds'] == 2 and post['m55']['toasts'] == 1 and post['m55']['toastSuppressed'] >= 1, ('C: 토스트 쿨다운', post['m55']))
    assert_true('✨ 복도 이어짐' in post['toast'], post['toast'])
    assert_true(len(post['links']) == 2 and post['links'][-1]['b'] == [z for z in post['zones'] if z['r'] == [20, 7, 24, 8]][0]['id'], post['links'])
    assert_true(post['path'] and post['path'][-1] == [24, 8] and any(c in post['path'] for c in ([20, 7], [20, 8])) and post['pathG'] and post['pathG'][-1] == [24, 7] and any(c in post['pathG'] for c in ([20, 7], [20, 8])), ('C: BFS', post['path'] and post['path'][-4:], post['pathG'] and post['pathG'][-4:]))
    report['C_paid_refund'] = {'preview': pv['st'], 'openRefund': pv['q']['openRefund'], 'walls': post['walls'], 'last': post['last'],
      'capex': cap, 'refunds': ref, 'undo': post['undo'], 'm55': post['m55'], 'toast': post['toast'], 'zones': post['zones']}
    return post


def scenario_D_Lshape(pg, report, errs):
    """ㄱ자 연결: 기존 복도 옆면에 수직 연장 → 공유 벽 5칸 개방 · 방/외벽 보존."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(280)
    snap0 = pg.evaluate(SNAP_STATE_JS)
    # 방↔방/객실 벽·외벽 기준 저장
    roomWalls0 = set(snap0['walls'])
    click_sel(pg, '.mode-btn[data-mode="zone"]', 340)
    click_sel(pg, '#toolStrip [data-m43preset="corridor"]', 380)
    pg.evaluate("() => __HA_M43__.pickPresetTile(13, 9)")
    pg.wait_for_timeout(350)
    pv = pg.evaluate("""() => { const st = __HA_M43__.presetState(); const g = window.__HA_M43__.ghost();
        return { st: st, openCells: g && g.openCells, hint: window.__HA_M43__.hint(), chip: (document.querySelector('#alertStrip .m43-hint-chip') || {}).textContent || null,
          label: g && g.label, info: (document.querySelector('#m43Bar .m43-bar-info') || {}).textContent || null }; }""")
    print('[D preview]', json.dumps({'st': pv['st'], 'openCells': pv['openCells'], 'hint': pv['hint'], 'label': pv['label'], 'info': pv['info']}, ensure_ascii=False))
    assert_true(pv['st']['rect'] == {'x1': 11, 'y1': 9, 'x2': 15, 'y2': 10} and pv['st']['ok'] is True and pv['st']['total'] == 430, ('D: 견적', pv['st']))
    assert_true(pv['openCells'] == [[11, 9], [12, 9], [13, 9], [14, 9], [15, 9]], ('D: 열릴 벽 5칸', pv['openCells']))
    assert_true(pv['hint'] == HINT and pv['chip'] == HINT, ('D: 힌트', pv['hint'], pv['chip']))
    click_sel(pg, '#m43BuildBtn', 80)
    pg.wait_for_timeout(420)
    post = pg.evaluate("""() => { const G = __HA.G; const zs = __HA_M55__.corridorZones();
        const walls = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall || G.tiles[y][x].door) walls.push(x + ',' + y + (G.tiles[y][x].door ? 'd' : 'w'));
        return { zones: zs, opened: [[11,9],[12,9],[13,9],[14,9],[15,9]].map(c => ({ c: c, wall: !!G.tiles[c[1]][c[0]].wall, floor: G.tiles[c[1]][c[0]].floor })),
          last: __HA_M43__.last().preset, undo: window.__HA_M44__.undoState(), links: __HA_M55__.links(),
          path: __HA_M55__.path(7, 13, 15, 10, true), pathS: __HA_M55__.path(7, 13, 11, 10, false),
          wallsNow: walls.sort(), cash: Math.round(G.cash), capex: G.daily.capex || 0, refunds: G.daily.refunds || 0,
          roomZones: G.zones.filter(z => z.type === 'room').map(z => ({ id: z.id, st: z.status, r: [z.x1, z.y1, z.x2, z.y2] })),
          toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim() }; }""")
    print('[D built]', json.dumps({k: post[k] for k in ('zones', 'opened', 'last', 'undo', 'links', 'roomZones', 'toast')}, ensure_ascii=False)[:1400])
    assert_true(len(post['zones']) == 2 and all(z['status'] == 'valid' for z in post['zones']), ('D: valid', post['zones']))
    assert_true(all((not o['wall']) and o['floor'] == 'carpet' for o in post['opened']), ('D: 공유 벽 5칸 개방', post['opened']))
    assert_true(post['last']['quoteTotal'] == 430 and post['last']['cashDelta'] == -430, ('D: 견적==차감', post['last']))
    assert_true(post['undo'] and post['undo']['dCash'] == -430, ('D: undo', post['undo']))
    opened_set = [[11, 9], [12, 9], [13, 9], [14, 9], [15, 9]]
    assert_true(post['path'] and post['path'][-1] == [15, 10] and any(c in post['path'] for c in opened_set) and [15, 10] in post['path'], ('D: 손님 BFS', post['path']))
    assert_true(post['pathS'] and post['pathS'][-1] == [11, 10] and any(c in post['pathS'] for c in opened_set), ('D: 직원 BFS', post['pathS']))
    # 방↔방 벽·객실 벽·외벽 원형 보존: 삭제된 벽은 개방한 공유 벽 5칸(벽이었던 곳)뿐이어야 함
    before_walls = set(w for w in roomWalls0 if not w.endswith('d'))
    after_walls = set(w for w in post['wallsNow'] if not w.endswith('d'))
    removed = sorted(w[:-1] for w in (before_walls - after_walls))
    added = sorted(w[:-1] for w in (after_walls - before_walls))
    print('[D walldiff] removed', removed, 'added', added)
    assert_true(removed == ['11,9', '12,9', '13,9', '14,9', '15,9'], ('D: 허물어진 벽이 공유 경계 5칸과 다름', removed))
    assert_true(len(added) >= 1 and all(a.split(',')[1] in ('8', '11') or a.split(',')[0] == '16' for a in added), ('D: 새 벽 위치', added))
    # 객실 벽 보존 확인 (고시원 1·2호 둘레 벽/문)
    for wk in ['6,3', '6,4', '6,5', '10,3', '10,4', '10,5', '2,2', '11,2', '15,3', '15,4', '15,5']:
        assert_true(wk + 'w' in post['wallsNow'], ('D: 객실/외벽 소실', wk))
    for wk in ['1,7', '1,8']:
        assert_true(wk + 'w' in post['wallsNow'], ('D: 외벽 소실', wk))
    for wk in ['3,6', '13,6', '7,9', '7,13']:
        assert_true(wk + 'd' in post['wallsNow'], ('D: 기존 문 소실', wk))
    assert_true(all(z['st'] == 'valid' for z in post['roomZones']), ('D: 객실 상태 변화', post['roomZones']))
    report['D_Lshape'] = {'preview': pv['st'], 'openCells': pv['openCells'], 'opened': post['opened'], 'last': post['last'], 'undo': post['undo'],
      'links': post['links'], 'removedWalls': removed, 'addedWalls': added, 'roomZones': post['roomZones']}
    return post


def scenario_E_protect(pg, report, errs):
    """경계 보호: 복도와 무관한 벽(객실벽·외벽) 포함 배치 차단 · 상태 불변."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    s0 = pg.evaluate(SNAP_STATE_JS)
    res = pg.evaluate("""() => {
        const cases = [
          { name: 'roomWallNotCorridor', rect: { x1: 15, y1: 2, x2: 19, y2: 3 } },
          { name: 'roomZoneInside', rect: { x1: 2, y1: 4, x2: 4, y2: 5 } },   /* M5.8: 1방 스타터(고시원 1 안) 로 갱신 — 빈 방 터(11..14,3..5)는 이제 구역이 아님 */
          { name: 'lobbyWallNotCorridor', rect: { x1: 10, y1: 12, x2: 14, y2: 13 } },
          { name: 'outOfBounds', rect: { x1: -1, y1: 7, x2: 3, y2: 8 } },
          { name: 'roadTouch', rect: { x1: 11, y1: 14, x2: 15, y2: 15 } },
          { name: 'lobbyRing', rect: { x1: 3, y1: 10, x2: 7, y2: 11 } }
        ];
        const out = [];
        for (const cs of cases) {
          const q = __HA_M55__.quoteAt(cs.rect);
          out.push({ name: cs.name, ok: q && q.ok, reason: q && q.reason, connected: q && q.connected, openCells: q && q.openCells });
        }
        return out;
    }""")
    print('[E protect]', json.dumps(res, ensure_ascii=False))
    for c in res:
        assert_true(c['ok'] is False, ('E: 차단돼야 하는데 허용됨', c))
    assert_true('벽·문이 있는 자리예요' in res[0]['reason'] and '벽·문이 있는 자리예요' in res[2]['reason'], ('E: 객실/외벽 사유', res[0], res[2]))
    assert_true(('이미 구역' in res[1]['reason']) or ('가구가 있는 자리' in res[1]['reason']), res[1])
    assert_true('부지' in res[3]['reason'], res[3])
    # 차단 배치를 강제로 build 시도해도 상태 불변
    att = pg.evaluate("""() => { __HA_M43__.startPreset('corridor');
        const q = __HA_M55__.quoteAt({ x1: 15, y1: 2, x2: 19, y2: 3 });
        return { qok: q && q.ok, qr: q && q.reason, cash: Math.round(__HA.G.cash), zonesNow: __HA.G.zones.length }; }""")
    pg.wait_for_timeout(250)
    s1 = pg.evaluate(SNAP_STATE_JS)
    assert_true(s0['cash'] == s1['cash'] and s0['zones'] == s1['zones'] and s0['walls'] == s1['walls'], 'E: 차단 시 상태 변경됨')
    assert_true(att['qok'] is False, ('E: 강제 견적', att))
    report['E_protect'] = {'cases': res, 'unchanged': True}
    return res


def scenario_F_restore(pg, report, errs):
    """되돌리기 · 철거 복원 · 가구/사람 차단 경고 · 삭제 되돌리기."""
    out = {}
    # F1: ↩ 되돌리기(개방 벽·환급 원복)
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    c0 = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash), walls: [!!__HA.G.tiles[7][15].wall, !!__HA.G.tiles[8][15].wall], zones: __HA.G.zones.filter(z => z.type === 'corridor').length })")
    pg.evaluate("""() => { __HA_M43__.startPreset('corridor'); __HA_M43__.pickPresetTile(17, 7); const res = __HA_M43__.buildPreset(); window.__M55F__ = res ? res.zone.id : null; }""")
    pg.wait_for_timeout(350)
    mid = pg.evaluate("""() => ({ cash: Math.round(__HA.G.cash), walls: [!!__HA.G.tiles[7][15].wall, !!__HA.G.tiles[8][15].wall], undo: window.__HA_M44__.undoState(), zones: __HA_M55__.corridorZones() })""")
    u = pg.evaluate("""() => { const ok = window.__HA_M44__.undo(); const G = __HA.G;
        return { ok: ok, cash: Math.round(G.cash), walls: [!!G.tiles[7][15].wall, !!G.tiles[8][15].wall], zones: __HA_M55__.corridorZones(), links: __HA_M55__.links() }; }""")
    print('[F1 undo]', json.dumps({'c0': c0, 'mid': {'cash': mid['cash'], 'walls': mid['walls'], 'undo': mid['undo']}, 'undo': {'ok': u['ok'], 'cash': u['cash'], 'walls': u['walls'], 'zones': len(u['zones'])}}, ensure_ascii=False))
    assert_true(mid['walls'] == [False, False] and len(mid['zones']) == 2, ('F1: 개방 후', mid))
    assert_true(u['ok'] is True and u['cash'] == c0['cash'] and u['walls'] == [True, True] and len(u['zones']) == 1, ('F1: 되돌리기 원복', u, c0))
    out['undo'] = {'before': c0, 'mid': {'cash': mid['cash'], 'walls': mid['walls']}, 'after': {'cash': u['cash'], 'walls': u['walls'], 'zones': len(u['zones'])}}

    # F2: 복도 삭제 → 노출 경계 벽 복원 → 삭제 되돌리기 → 연결 복원 → 재삭제 복원
    pg.evaluate(RESET_JS, [60000]); pg.wait_for_timeout(250)
    pg.evaluate("""() => { __HA_M43__.startPreset('corridor'); __HA_M43__.pickPresetTile(17, 7); const res = __HA_M43__.buildPreset(); window.__M55F__ = res ? res.zone.id : null; }""")
    pg.wait_for_timeout(450)
    d1 = pg.evaluate("""() => { const zid = window.__M55F__; const ok = window.__HA_M44__.deleteZone(zid);
        const G = __HA.G; return { ok: ok, walls: [!!G.tiles[7][15].wall, !!G.tiles[8][15].wall], zones: __HA_M55__.corridorZones(), toast: document.getElementById('toast').textContent,
          undo: window.__HA_M44__.undoState(), links: __HA_M55__.links(), last: __HA_M55__.last().restore }; }""")
    pg.wait_for_timeout(320)
    d1t = pg.evaluate("() => ({ toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim(), btn: !!document.querySelector('#m44UndoBtn') })")
    print('[F2 delete]', json.dumps({'walls': d1['walls'], 'zones': d1['zones'], 'toast': d1['toast'], 'last': d1['last'], 'after': d1t}, ensure_ascii=False))
    assert_true(d1['ok'] is True and d1['walls'] == [True, True], ('F2: 노출 경계 벽 복원', d1))
    assert_true(len(d1['zones']) == 1 and d1['zones'][0]['status'] == 'valid', ('F2: 남은 복도 valid', d1['zones']))
    assert_true('벽 2칸 복원' in d1['toast'] and '복원' in d1t['toast'] and d1t['btn'] is True, ('F2: 복원 안내', d1['toast'], d1t))
    assert_true(d1['last'] and len(d1['last']['restored']) == 2 and len(d1['last']['blocked']) == 0, ('F2: 복원 기록', d1['last']))
    u2 = pg.evaluate("""() => { const ok = window.__HA_M44__.undo(); const G = __HA.G;
        return { ok: ok, walls: [!!G.tiles[7][15].wall, !!G.tiles[8][15].wall], zones: __HA_M55__.corridorZones(), links: __HA_M55__.links().length }; }""")
    print('[F2 undo-delete]', json.dumps({'ok': u2['ok'], 'walls': u2['walls'], 'zones': [(z['id'], z['status']) for z in u2['zones']], 'links': u2['links']}, ensure_ascii=False))
    assert_true(u2['ok'] is True and u2['walls'] == [False, False] and len(u2['zones']) == 2 and all(z['status'] == 'valid' for z in u2['zones']), ('F2: 삭제 되돌리기', u2))
    d2 = pg.evaluate("""() => { const zid = window.__M55F__; const ok = window.__HA_M44__.deleteZone(zid); const G = __HA.G;
        return { ok: ok, walls: [!!G.tiles[7][15].wall, !!G.tiles[8][15].wall], zones: __HA_M55__.corridorZones().length }; }""")
    assert_true(d2['ok'] is True and d2['walls'] == [True, True] and d2['zones'] == 1, ('F2: 재삭제 후 재복원', d2))
    out['restore'] = {'walls': d1['walls'], 'toast': d1t['toast'], 'restored': d1['last']['restored'], 'undoDelete': {'walls': u2['walls'], 'zones': len(u2['zones'])}, 'reDelete': d2['walls']}

    # F3: 복원 자리에 가구 → 덮어쓰지 않고 경고
    pg.evaluate(RESET_JS, [60000]); pg.wait_for_timeout(250)
    pg.evaluate("""() => { __HA_M43__.startPreset('corridor'); __HA_M43__.pickPresetTile(17, 7); const res = __HA_M43__.buildPreset(); window.__M55F__ = res ? res.zone.id : null; }""")
    pg.wait_for_timeout(420)
    f3a = pg.evaluate("""() => { const G = __HA.G; const inst = __HA.tryPlaceItem('COM04', 15, 7, 0); window.__M55FURN__ = inst ? inst.uid : null;
        return { placed: !!inst, uid: inst && inst.uid, itemAt: (__HA.itemAt(15, 7) || {}).uid || null, itemId: (__HA.itemAt(15, 7) || {}).itemId || null }; }""")
    assert_true(f3a['placed'] is True and f3a['itemAt'] == f3a['uid'], ('F3: 가구 배치 준비', f3a))
    f3b = pg.evaluate("""() => { const zid = window.__M55F__; const ok = window.__HA_M44__.deleteZone(zid); const G = __HA.G;
        const it = __HA.itemAt(15, 7);
        return { ok: ok, walls: [!!G.tiles[7][15].wall, !!G.tiles[8][15].wall],
          furnKept: !!(it && it.uid === window.__M55FURN__ && it.itemId === 'COM04'), furnState: it && it.state,
          last: __HA_M55__.last().restore, toast: document.getElementById('toast').textContent }; }""")
    print('[F3 furniture]', json.dumps({k: f3b[k] for k in ('walls', 'furnKept', 'furnState', 'last', 'toast')}, ensure_ascii=False))
    assert_true(f3b['ok'] is True, ('F3: 삭제 실패', f3b))
    assert_true(f3b['walls'] == [False, True], ('F3: 가구 칸은 보존·다른 칸만 복원', f3b['walls']))
    assert_true(f3b['furnKept'] is True and f3b['furnState'] in ('pending_build', 'ready'), ('F3: 가구 덮어쓰기', f3b))
    assert_true(f3b['last'] and len(f3b['last']['blocked']) == 1 and f3b['last']['blocked'][0]['why'] == 'furniture' and len(f3b['last']['restored']) == 1, ('F3: 차단 기록', f3b['last']))
    assert_true('가구·사람' in f3b['toast'] and '1칸' in f3b['toast'], ('F3: 경고 안내', f3b['toast']))
    out['furnitureBlocked'] = {'walls': f3b['walls'], 'restore': f3b['last'], 'toast': f3b['toast'], 'furnKept': f3b['furnKept']}

    # F4: 복원 자리에 사람(직원) → 덮어쓰지 않고 경고
    pg.evaluate(RESET_JS, [60000]); pg.wait_for_timeout(250)
    pg.evaluate("""() => { __HA_M43__.startPreset('corridor'); __HA_M43__.pickPresetTile(17, 7); const res = __HA_M43__.buildPreset(); window.__M55F__ = res ? res.zone.id : null; }""")
    pg.wait_for_timeout(420)
    f4 = pg.evaluate("""() => { const G = __HA.G; const s = G.staff[G.staff.length - 1]; s.x = 15.5; s.y = 8.5; s.path = []; s.state = 'idle'; s.jobId = null;
        const ok = window.__HA_M44__.deleteZone(window.__M55F__);
        return { ok: ok, walls: [!!G.tiles[7][15].wall, !!G.tiles[8][15].wall], last: __HA_M55__.last().restore, toast: document.getElementById('toast').textContent,
          staffAt: [Math.floor(s.x), Math.floor(s.y)] }; }""")
    print('[F4 person]', json.dumps({k: f4[k] for k in ('walls', 'last', 'toast', 'staffAt')}, ensure_ascii=False))
    assert_true(f4['ok'] is True and f4['walls'] == [True, False], ('F4: 사람 칸 보존', f4['walls']))
    assert_true(f4['last'] and len(f4['last']['blocked']) == 1 and f4['last']['blocked'][0]['why'] == 'person', ('F4: 사람 차단 기록', f4['last']))
    assert_true('가구·사람' in f4['toast'], ('F4: 경고', f4['toast']))
    out['personBlocked'] = {'walls': f4['walls'], 'restore': f4['last'], 'toast': f4['toast']}
    report['F_restore'] = out
    return out


def scenario_G_persist(pg, report, errs):
    """저장/재접속: 개방 상태·링크·구역 valid 유지."""
    pg.evaluate(RESET_JS, [60000]); pg.wait_for_timeout(250)
    saved = pg.evaluate("""() => { __HA_M43__.startPreset('corridor'); __HA_M43__.pickPresetTile(17, 7); const res = __HA_M43__.buildPreset();
        const G = __HA.G; const ok = __HA_M34__.save();
        return { ok: ok, zoneId: res && res.zone && res.zone.id, cash: Math.round(G.cash), walls: [!!G.tiles[7][15].wall, !!G.tiles[8][15].wall], links: __HA_M55__.links().length }; }""")
    assert_true(saved['ok'] is True and saved['walls'] == [False, False] and saved['links'] == 1, ('G: 저장 준비', saved))
    pg.wait_for_timeout(500)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1700)
    # 인트로가 뜨면 이어하기 (타이틀 더블탭)
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1]); pg.wait_for_timeout(850)
    for _ in range(3):
        pg.evaluate("() => { try { window.__HA_M49__ && __HA_M49__.openingTap && __HA_M49__.openingTap(); } catch(e) {} }")
        pg.wait_for_timeout(300)
    loaded = pg.evaluate("""() => { const G = __HA.G; const zs = __HA_M55__.corridorZones();
        return { cash: Math.round(G.cash), zones: zs, walls: [!!G.tiles[7][15].wall, !!G.tiles[8][15].wall], floors: [G.tiles[7][15].floor, G.tiles[8][15].floor],
          links: __HA_M55__.links(), path: __HA_M55__.path(7, 13, 19, 7, true) }; }""")
    print('[G reload]', json.dumps({'cash': loaded['cash'], 'zones': loaded['zones'], 'walls': loaded['walls'], 'links': len(loaded['links'])}, ensure_ascii=False)[:900])
    assert_true(loaded['cash'] == saved['cash'], ('G: 잔액', loaded['cash'], saved['cash']))
    assert_true(len(loaded['zones']) == 2 and all(z['status'] == 'valid' for z in loaded['zones']), ('G: 재접속 구역 valid', loaded['zones']))
    assert_true(loaded['walls'] == [False, False] and loaded['floors'] == ['carpet', 'carpet'], ('G: 개방 상태 유지', loaded['walls'], loaded['floors']))
    assert_true(len(loaded['links']) == 1 and loaded['links'][0]['cells'][0][:2] in ([15, 7], [15, 8]), ('G: 링크 persisted', loaded['links']))
    assert_true(loaded['path'] and [15, 7] in loaded['path'], ('G: 재접속 후 BFS', loaded['path']))
    report['G_persist'] = {'saved': saved, 'loaded': {'cash': loaded['cash'], 'zones': loaded['zones'], 'walls': loaded['walls'], 'links': len(loaded['links'])}}
    return loaded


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
        boot = pg.evaluate("() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__; return { mode: d.mode, build: d.build, diag: g.build, errs: (g.errors || []).length, m55: !!window.__HA_M55__, api: Object.keys(window.__HA_M55__ || {}) }; }")
        print('[boot]', json.dumps(boot, ensure_ascii=False)[:400])
        assert_true(boot['mode'] == '3d-iso' and boot['build'] in ('M6.0', 'M6.0.1', 'M6.1.1', 'M6.1.2', 'M6.1.3', 'M6.2.1') and boot['diag'] in ('M6.0', 'M6.0.1', 'M6.1.1', 'M6.1.2', 'M6.1.3', 'M6.2.1') and boot['errs'] == 0, boot)
        assert_true(boot['m55'] and 'quote' in boot['api'] and 'bestSpot' in boot['api'] and 'path' in boot['api'], boot)
        report['boot'] = boot

        scenario_B_straight(pg, report, errs)
        scenario_C_paid_refund(pg, report, errs)
        scenario_D_Lshape(pg, report, errs)
        scenario_E_protect(pg, report, errs)
        scenario_F_restore(pg, report, errs)
        scenario_G_persist(pg, report, errs)

        print('[errors]', errs[:8])
        report['errors'] = list(errs)
        assert_true(len(errs) == 0, ('콘솔/페이지 오류', errs[:8]))
        ctx.close()
        b.close()

    (PROJ / 'data' / 'm55_corridor_connect_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M5.5 CORRIDOR CONNECT QA — report:', str(PROJ / 'data' / 'm55_corridor_connect_report.json'))


if __name__ == '__main__':
    main()
