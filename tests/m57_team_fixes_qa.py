#!/usr/bin/env python3
"""M5.7 QA — 팀 코드 검수 반영 (GPT #436 P0 2건 · P1 1건 · 뮤즈 #435 P1 UX · README)

검증 항목 (WebGL 완전 차단 헤드리스 Chromium · 384×824 / 384×369)
 A  정적 검사: BUILD=M5.7 · 새 대피 BFS/사전 거부 코드 · 핀치 전 고스트 보존 · UX CSS/라벨 ·
      README.md(BUILD=M5.7 · backup/·개인정보 없음) · .gitignore 저장값 차단
 B  GPT #436 P0-1 (대피칸 BFS): 모의 맵에서 고립된 (0,0) 대신 '최종 배치 기준 목적지와 BFS 로
      연결된 대피칸' 선택 · 대피 후 경로가 복원 벽을 지나지 않음 · 연결 칸이 전혀 없으면 철거 사전 거부
      (구역 유지 · 벽 복원 0 · 짧은 안내 토스트)
 C  GPT #436 P0-2 (벽 통과 경로 차단): 복원 벽을 지나던 손님의 재계획 BFS 실패 →
      철거 사전 거부(벽 통과 경로 0건) + 런타임 재계획 실패 시에도 벽 통과 기존 경로 절대 유지 안 함
 D  GPT #436 P1 (3×3 고스트 핀치 복원): 첫 pointerdown 이 1×1 로 줄인 구역 고스트를
      2번째 손가락 감지 시 핀치 전 전체 rect/anchor 로 정확히 복원 · 핀치/해제 후에도 유지
 E  뮤즈 #435 P1 (UX): 확정 액션 바 활성 중 하단 카드 줄 압축 · 5초 ↩ 되돌리기 토스트 크게/고대비/
      하단(건물 모서리 회피) · 우측 아이콘 버튼 짧은 라벨 · 말풍선 동시 2개 제한 + 최소 11px
      → 스크린샷 screenshots/m57_compact_confirm_bar.png · screenshots/m57_undo_toast_and_labels.png

출력: data/m57_team_fixes_report.json
"""
import os
import sys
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
    G.spawnT = 999999; G.guests.length = 0;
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

# 모의 복도 맵: zNew(1,1~2,2) ↔ zOld(3,1~4,2) 경계 벽 (2,1),(2,2) 자동 복원 예정
#  고립 칸 (0,0) 은 구역(zIso)이라 거리+구역 우선만 쓰는 옛 코드가 골라 버리던 함정
MOCK_JS = """(mode) => {
    const HA = window.__HA; const G = HA.G;
    try { __HA_M56__.reset(); __HA_M56__.resetStats(); } catch (e) {}
    try { __HA_M43__.cancelPreset(); } catch (e) {}
    try { __HA_M49__.suppressPending(); } catch (e) {}
    G.zones.length = 0; G.instances.length = 0; G.guests.length = 0; G.staff.length = 0; G.jobs.length = 0;
    G.m55 = { links: [], restored: {} };
    G.cash = 50000; G.spawnT = 999999; G.tileSeq = 0;
    for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) {
      G.tiles[y][x] = { floor: 'grass', wall: true, door: false, pw: false, pd: false, pf: false };
    }
    const open = (x, y, fl) => { const t = G.tiles[y][x]; t.wall = false; t.door = false; t.floor = fl || 'wood'; };
    const mkZone = (id, name, type, cells) => {
      let x1 = 99, y1 = 99, x2 = -1, y2 = -1;
      for (const c of cells) { x1 = Math.min(x1, c[0]); y1 = Math.min(y1, c[1]); x2 = Math.max(x2, c[0]); y2 = Math.max(y2, c[1]); }
      return { id: id, type: type, name: name, x1: x1, y1: y1, x2: x2, y2: y2, clean: 100, status: 'valid', reasonCodes: [],
        grade: 1, comfort: 0, area: cells.length, amenityTags: [], cells: cells.map(function (c) { return [c[0], c[1]]; }) };
    };
    for (const c of [[1, 1], [2, 1], [1, 2], [2, 2], [3, 1], [4, 1], [3, 2], [4, 2]]) open(c[0], c[1], 'carpet');
    open(1, 0, 'wood');   /* 구역 밖 왼쪽 위 빈 칸 (reroute_fail 용) */
    open(0, 0, 'wood');   /* 고립 칸 (0,0) */
    G.tiles[0][4].door = true;   /* 옛 복도의 기존 문(자동 문 보정이 복원 벽을 문으로 바꾸지 않게) */
    const zOld = mkZone('m57old', '옛 복도', 'corridor', [[3, 1], [4, 1], [3, 2], [4, 2]]);
    const zNew = mkZone('m57new', '새 복도', 'corridor', [[1, 1], [2, 1], [1, 2], [2, 2]]);
    const zIso = mkZone('m57iso', '고립 칸', 'corridor', [[0, 0]]);
    G.zones = [zOld, zNew, zIso];
    G.m55 = { links: [{ a: 'm57old', b: 'm57new', cells: [[2, 1, 3, 1], [2, 2, 3, 2]], at: 1 }], restored: {} };
    G.entry = { x: 20, y: 20 };   /* 기본: 출구 주변은 전부 벽 → 출구로는 못 감(목적지/대피칸 검증용) */
    if (mode === 'connected' || mode === 'reroute_fail' || mode === 'runtime') G.entry = { x: 4, y: 2 };
    if (mode === 'connected') {
      G.guests = [{ id: 'g_m57', kindId: 'student', kind: { isCritic: false }, isGuest: true, zoneId: null,
        x: 1.5, y: 1.5, state: 'toFront', satisfaction: 70, patience: 10, waitSec: 0, timer: 0,
        path: [{ x: 1, y: 2 }, { x: 2, y: 2 }, { x: 3, y: 2 }] }];
    } else if (mode === 'noevac') {
      G.guests = [{ id: 'g_m57', kindId: 'student', kind: { isCritic: false }, isGuest: true, zoneId: null,
        x: 1.5, y: 1.5, state: 'toFront', satisfaction: 70, patience: 10, waitSec: 0, timer: 0, path: [] }];
    } else if (mode === 'reroute_fail') {
      G.tiles[0][1].floor = 'wood';
      G.guests = [{ id: 'g_out', kindId: 'student', kind: { isCritic: false }, isGuest: true, zoneId: null,
        x: 1.5, y: 0.5, state: 'toFront', satisfaction: 70, patience: 10, waitSec: 0, timer: 0,
        path: [{ x: 1, y: 1 }, { x: 2, y: 1 }, { x: 3, y: 1 }] }];
    } else if (mode === 'runtime') {
      /* 복원 벽이 이미 놓인 상태 + 벽을 지나는 예정 경로 → rerouteCrossing 런타임 안전 정지 검증 */
      G.tiles[1][2].wall = true; G.tiles[1][2].pw = false;   /* (2,1) 벽 */
      G.tiles[2][2].wall = true; G.tiles[2][2].pw = false;   /* (2,2) 벽 */
      G.entry = { x: 20, y: 20 };
      G.guests = [{ id: 'g_out', kindId: 'student', kind: { isCritic: false }, isGuest: true, zoneId: null,
        x: 1.5, y: 0.5, state: 'toFront', satisfaction: 70, patience: 10, waitSec: 0, timer: 0,
        path: [{ x: 1, y: 1 }, { x: 2, y: 1 }, { x: 3, y: 1 }] }];
    }
    try { __HA.refreshZones(); } catch (e) { console.warn('refreshZones', e); }
    return { zones: G.zones.map(function (z) { return z.id; }), entry: [G.entry.x, G.entry.y], guests: G.guests.length };
}"""


def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m55 = (PROJ / 'm2_parts' / 'm55_extras.js').read_text(encoding='utf-8')
    m56 = (PROJ / 'm2_parts' / 'm56_extras.js').read_text(encoding='utf-8')
    css = (PROJ / 'm2_parts' / 'm3_style_extra.css').read_text(encoding='utf-8')
    view = (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')
    readme_p = PROJ / 'README.md'
    readme = readme_p.read_text(encoding='utf-8') if readme_p.exists() else ''
    gi = (PROJ / '.gitignore').read_text(encoding='utf-8')
    st = {
        'build_tag': ('BUILD=M6.0' in html or 'BUILD=M6.0.1' in html or 'BUILD=M6.1.1' in html or 'BUILD=M6.1.2' in html or 'BUILD=M6.2.2' in html) and ('data-build-end="M6.0"' in html or 'data-build-end="M6.0.1"' in html or 'data-build-end="M6.1.1"' in html or 'data-build-end="M6.1.2"' in html or 'data-build-end="M6.2.2"' in html),
        'diag_build': ("build: 'M6.0'" in html or "build: 'M6.0.1'" in html or "build: 'M6.1.1'" in html or "build: 'M6.1.2'" in html or "build: 'M6.2.2'" in html),
        'p0_evac_bfs': ('m55WalkFinal' in m55 and 'm55ReachFinal' in m55 and 'm55EvacCellFor' in m55
                        and 'm55PrecheckErase' in m55 and 'm55RestorePlan' in m55),
        'p0_pre_reject_toast': ('대피할 곳이 없어 복도는 철거할 수 없어요' in m55 and '손님이 지나갈 길이 막혀 복도는 철거할 수 없어요' in m55
                                and 'm55Stat.eraseRejected++' in m55 and 'return false;' in m55),
        'p0_reroute_safe': ('m55GuestSafeStop' in m55 and 'safeStops++' in m55 and 'rerouteBlocked++' in m55),
        'p1_pinch_restore': ('m56PrePinchGhost' in m56 and 'pinchRestores' in m56 and "m56Sess.anchor = { x: m56PrePinchGhost.anchor.x" in m56),
        'ux_compact_dock': ('.dock.m56-on .tool-strip .tool-card' in css and 'min-height: 27px' in css),
        'ux_undo_hero': ('.toast.m44-has-undo' in css and 'min-height: 38px' in css and 'm44-has-undo' in (PROJ / 'm2_parts' / 'm42_extras.js').read_text(encoding='utf-8')),
        'ux_side_labels': ('#zoomInBtn::after' in css and 'content: \'확대\'' in css and '#m50LabelBtn::after' in css and '#m53ExpandBtn::after' in css),
        'ux_bubble_min': ('M57_BUBBLE_CAP = 2' in view and 'M57_BUBBLE_MIN = 11' in view and 'size: 12' in view and 'size: 11.5' in view),
        'readme_exists': readme_p.exists() and ('BUILD=M6.0' in readme or 'BUILD=M6.0.1' in readme or 'BUILD=M6.1.1' in readme or 'BUILD=M6.1.2' in readme or 'BUILD=M6.2.2' in readme) and 'tests/m57_team_fixes_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and 'kdmgogogo' not in readme and '@gmail' not in readme),
        'gitignore_saved': ('data/*user_saved_values*.json' in gi and 'backup/' in gi),
        'no_external': ('http://' not in m56 and 'https://' not in m56 and 'http://' not in m55 and 'https://' not in m55),
    }
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('A static fail', {k: v for k, v in st.items() if not v}))
    report['A_static'] = st


def scenario_B_evac_bfs(pg, report, errs):
    """GPT #436 P0-1: 고립 (0,0) 회피 · 연결 대피칸 선택 · 연결 칸 없으면 철거 사전 거부."""
    out = {}
    # ---- B1: 연결된 대피칸 선택 (고립 (0,0) 회피) ----
    m = pg.evaluate(MOCK_JS, 'connected')
    pre = pg.evaluate("""() => ({ pc: __HA_M55__.precheckErase('m57new'), z: __HA.G.zones.map(x => x.id) })""")
    print('[B1 mock]', json.dumps({'mock': m, 'precheck': pre}, ensure_ascii=False)[:600])
    assert_true(pre['pc'] and pre['pc']['ok'] is True and len(pre['pc']['evac']) == 1, ('B1: 사전 검증', pre))
    evac_plan = pre['pc']['evac'][0]['to']
    assert_true(evac_plan != [0, 0], ('B1: 고립 (0,0) 대피칸 선택(사전)', evac_plan))
    r = pg.evaluate("""() => { const ok = __HA_M44__.deleteZone('m57new'); const G = __HA.G; const g = G.guests[0];
        const rest = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall) rest.push([x, y]);
        const path = g.path ? g.path.map(p => [p.x, p.y]) : null;
        const pathBad = path ? path.filter(p => G.tiles[p[1]][p[0]].wall) : [];
        return { ok: ok, zones: G.zones.map(z => z.id), pos: [g.x, g.y], path: path, pathBad: pathBad,
          walls: [[2, 1], [2, 2]].map(c => ({ c: c, wall: !!G.tiles[c[1]][c[0]].wall, nr: __HA_M55__.isNoRefund(c[0], c[1]) })),
          last: __HA_M55__.last(), st: __HA_M55__.state() }; }""")
    pg.wait_for_timeout(150)
    print('[B1 connected]', json.dumps({'ok': r['ok'], 'pos': r['pos'], 'path': r['path'], 'walls': r['walls'], 'st': r['st']}, ensure_ascii=False)[:700])
    assert_true(r['ok'] is True and 'm57new' not in r['zones'], ('B1: 철거 승인', r))
    to = [int(r['pos'][0]), int(r['pos'][1])]
    assert_true(to != [0, 0], ('B1: 고립 (0,0)으로 순간이동', r['pos']))
    assert_true(to[0] >= 3, ('B1: 연결된 옛 복도 쪽으로 대피해야 함', r['pos']))
    ev = (r['last'].get('restore') or {}).get('evacuated') or []
    assert_true(len(ev) == 1 and ev[0]['to'] != [0, 0], ('B1: 대피 기록', ev))
    assert_true(all(w['wall'] and w['nr'] for w in r['walls']), ('B1: 복원 벽 pw=false+noRefund', r['walls']))
    assert_true(r['path'] is not None and len(r['path']) > 0, ('B1: 대피 후 경로 재설정', r['path']))
    assert_true(len(r['pathBad']) == 0, ('B1: 대피 경로가 복원 벽을 지남', r['pathBad']))
    assert_true(r['path'][-1] == [3, 2], ('B1: 목적지 도달 경로', r['path']))
    assert_true(r['st']['evacBlocked'] == 0 and r['st']['evacuated'] >= 1, ('B1: 통계', r['st']))
    out['connected'] = {'pos': r['pos'], 'path': r['path'], 'walls': r['walls'], 'evac': ev}

    # ---- B2: 연결된 대피칸이 하나도 없으면 철거 사전 거부 ----
    pg.evaluate(RESET_JS, [60000])   # 토스트 초기화 겸 상태 정리
    pg.wait_for_timeout(120)
    pg.evaluate(MOCK_JS, 'noevac')
    pg.wait_for_timeout(100)
    pc2 = pg.evaluate("() => __HA_M55__.precheckErase('m57new')")
    assert_true(pc2 and pc2['ok'] is False and pc2['reject'] == 'no_evac', ('B2: 사전 거부 판정', pc2))
    r2 = pg.evaluate("""() => { const G = __HA.G; const ok = __HA_M44__.deleteZone('m57new'); const g = G.guests[0];
        return { ok: ok, zones: G.zones.map(z => z.id), pos: [g.x, g.y], state: g.state,
          walls: [[2, 1], [2, 2]].map(c => ({ c: c, wall: !!G.tiles[c[1]][c[0]].wall })),
          toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim(),
          st: __HA_M55__.state(), last: __HA_M55__.last() }; }""")
    print('[B2 noevac]', json.dumps({'ok': r2['ok'], 'zones': r2['zones'], 'pos': r2['pos'], 'toast': r2['toast'], 'st': r2['st']}, ensure_ascii=False)[:700])
    assert_true(r2['ok'] is False and 'm57new' in r2['zones'], ('B2: 철거 사전 거부', r2))
    assert_true(r2['pos'] == [1.5, 1.5], ('B2: 손님 이동 없음', r2['pos']))
    assert_true(all(not w['wall'] for w in r2['walls']), ('B2: 벽 복원 0(철거 미실행)', r2['walls']))
    assert_true(r2['st']['eraseRejected'] >= 1 and r2['st']['evacBlocked'] >= 1, ('B2: 거부 통계', r2['st']))
    assert_true('대피할 곳이 없어' in r2['toast'] and '철거할 수 없어요' in r2['toast'], ('B2: 짧은 안내 토스트', r2['toast']))
    out['noevac'] = {'ok': r2['ok'], 'toast': r2['toast'], 'st': r2['st'], 'zones': r2['zones']}
    report['B_evac_bfs'] = out


def scenario_C_reroute_block(pg, report, errs):
    """GPT #436 P0-2: 복원 벽을 지나는 경로의 BFS 실패 → 철거 사전 거부 + 런타임에도 벽 통과 경로 0건."""
    out = {}
    # ---- C1: 구역 밖 손님의 예정 경로가 복원 벽을 지나고 재계획 BFS 실패 → 철거 사전 거부 ----
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(120)
    pg.evaluate(MOCK_JS, 'reroute_fail')
    pg.wait_for_timeout(100)
    pc = pg.evaluate("() => __HA_M55__.precheckErase('m57new')")
    assert_true(pc and pc['ok'] is False and pc['reject'] == 'no_reroute', ('C1: 사전 거부 판정', pc))
    r = pg.evaluate("""() => { const G = __HA.G; const ok = __HA_M44__.deleteZone('m57new'); const g = G.guests[0];
        const path = g.path ? g.path.map(p => [p.x, p.y]) : [];
        const wallCross = path.filter(p => !!G.tiles[p[1]][p[0]].wall).length;
        return { ok: ok, zones: G.zones.map(z => z.id), path: path, wallCross: wallCross, state: g.state,
          walls: [[2, 1], [2, 2]].map(c => ({ c: c, wall: !!G.tiles[c[1]][c[0]].wall })),
          toast: document.getElementById('toast').innerText.replace(/\\s+/g, ' ').trim(), st: __HA_M55__.state() }; }""")
    print('[C1 reroute_fail]', json.dumps({'ok': r['ok'], 'zones': r['zones'], 'path': r['path'], 'wallCross': r['wallCross'],
                                            'toast': r['toast'], 'st': r['st']}, ensure_ascii=False)[:700])
    assert_true(r['ok'] is False and 'm57new' in r['zones'], ('C1: 철거 사전 거부', r))
    assert_true(r['wallCross'] == 0, ('C1: 벽 통과 경로 0건', r))
    assert_true(all(not w['wall'] for w in r['walls']), ('C1: 벽 복원 0', r['walls']))
    assert_true(r['st']['rerouteBlocked'] >= 1 and r['st']['eraseRejected'] >= 1, ('C1: 거부 통계', r['st']))
    assert_true('길이 막혀' in r['toast'] and '철거할 수 없어요' in r['toast'], ('C1: 안내 토스트', r['toast']))
    out['pre_reject'] = {'ok': r['ok'], 'path': r['path'], 'wallCross': r['wallCross'], 'toast': r['toast'], 'st': r['st']}

    # ---- C2: 런타임 재계획 BFS 실패 시에도 기존 벽 통과 경로를 절대 유지하지 않는다 ----
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(120)
    pg.evaluate(MOCK_JS, 'runtime')
    pg.wait_for_timeout(100)
    r2 = pg.evaluate("""() => { const G = __HA.G; const g = G.guests[0];
        const before = g.path.map(p => [p.x, p.y]);
        const n = __HA_M55__.rerouteCrossing({ '2,1': 1, '2,2': 1 });
        const after = g.path ? g.path.map(p => [p.x, p.y]) : [];
        const bad = after.filter(p => !!G.tiles[p[1]][p[0]].wall).length;
        return { n: n, before: before, after: after, bad: bad, state: g.state, st: __HA_M55__.state() }; }""")
    print('[C2 runtime]', json.dumps(r2, ensure_ascii=False)[:700])
    assert_true(r2['n'] >= 1, ('C2: 재계획 처리 수', r2))
    assert_true(r2['bad'] == 0 and len(r2['after']) == 0, ('C2: 벽 통과 경로 제거·안전 정지', r2))
    assert_true(r2['state'] in ('stuck', 'toExit'), ('C2: 안전 상태', r2['state']))
    assert_true(r2['st']['safeStops'] >= 1 and r2['st']['rerouteBlocked'] >= 1, ('C2: 안전 정지 통계', r2['st']))
    out['runtime_stop'] = r2
    report['C_reroute_block'] = out


def scenario_D_pinch_ghost_restore(pg, report, errs):
    """GPT #436 P1: 3×3 구역 고스트 → 첫 pointerdown 축소 → 2번째 손가락에서 핀치 전 상태 복원."""
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    fit(pg, 8.0, 8.0, 30)
    click_sel(pg, '.mode-btn[data-mode="zone"]', 300)
    click_sel(pg, '#m46ZoneToggle', 340)   # 자유 구역 칠하기 ON → zone 도구 활성(단발 고스트 세션)
    st0 = pg.evaluate("""() => { __HA_M56__.setGhostTile(8, 8); __HA_M56__.setGhostTile(10, 10);
        const s = __HA_M56__.state(); return { active: s.active, kind: s.kind, rect: s.rect, anchor: s.anchor, ghost: s.ghost && { ok: s.ghost.ok, cells: s.ghost.cells } }; }""")
    print('[D setup]', json.dumps(st0, ensure_ascii=False)[:400])
    assert_true(st0['active'] is True and st0['kind'] == 'zone', ('D: 구역 세션', st0))
    assert_true(st0['rect'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10}, ('D: 3×3 고스트 준비', st0))
    assert_true(st0['anchor'] == {'x': 8, 'y': 8}, ('D: anchor 준비', st0))
    r = pg.evaluate("""() => {
        const vp = document.getElementById('viewport'); const vr = vp.getBoundingClientRect(); const v = __HA_VIEW3D__;
        const p1 = v.projectToScreen(4.5, 0, 4.5);
        const mk = (t, id, X, Y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: id, pointerType: 'touch', isPrimary: id === 91, clientX: vr.left + X, clientY: vr.top + Y });
        const Y1 = p1.y + 36;   /* touch lift 36px 보정 → 고스트가 (4,4) 로 */
        const cam0 = __HA_M56__.cam();
        vp.dispatchEvent(mk('pointerdown', 91, p1.x, Y1));
        const s1 = __HA_M56__.state();
        const cx = vr.width / 2, cy = vr.height / 2;
        vp.dispatchEvent(mk('pointerdown', 92, cx + 30, cy));
        const s2 = __HA_M56__.state();
        const last2 = __HA_M56__.last();
        vp.dispatchEvent(mk('pointermove', 91, p1.x - 30, Y1));
        vp.dispatchEvent(mk('pointermove', 92, cx + 70, cy));
        const s3 = __HA_M56__.state(); const cam1 = __HA_M56__.cam();
        vp.dispatchEvent(mk('pointerup', 91, p1.x - 30, Y1));
        vp.dispatchEvent(mk('pointerup', 92, cx + 70, cy));
        const s4 = __HA_M56__.state();
        const fs = __HA_M56__.stats();
        return { p1: [Math.round(p1.x), Math.round(p1.y)], s1: { rect: s1.rect, anchor: s1.anchor },
          s2: { rect: s2.rect, anchor: s2.anchor }, last2: last2,
          s3: { rect: s3.rect, anchor: s3.anchor, pinching: s3.pinching }, cam0: cam0, cam1: cam1,
          s4: { rect: s4.rect, anchor: s4.anchor, active: s4.active }, stats: fs };
    }""")
    print('[D pinch]', json.dumps({'p1': r['p1'], 's1': r['s1'], 's2': r['s2'], 's3': r['s3'], 's4': r['s4'],
                                   'cam': [r['cam0']['ppuT'], r['cam1']['ppuT']], 'pinchRestores': r['stats']['pinchRestores']}, ensure_ascii=False)[:900])
    # 1번째 손가락: 1×1 로 축소 (GPT 재현 출발 상태)
    assert_true(r['s1']['rect'] == {'x1': 4, 'y1': 4, 'x2': 4, 'y2': 4}, ('D: 첫 pointerdown 1×1 축소(재현)', r['s1']))
    # 2번째 손가락: 핀치 전 3×3 전체 상태 정확 복원
    assert_true(r['s2']['rect'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10} and r['s2']['anchor'] == {'x': 8, 'y': 8}, ('D: 2번째 손가락에서 전체 고스트 복원', r['s2']))
    assert_true(r['last2'].get('pinchRestore') and r['last2']['pinchRestore']['after'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10}, ('D: pinchRestore 기록', r['last2'].get('pinchRestore')))
    assert_true(r['stats']['pinchRestores'] >= 1, ('D: pinchRestores 통계', r['stats']))
    # 핀치 중·후에도 고스트 유지, 카메라는 확대
    assert_true(r['s3']['rect'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10}, ('D: 핀치 중 고스트 유지', r['s3']))
    assert_true(r['cam1']['ppuT'] > r['cam0']['ppuT'] * 1.2, ('D: 핀치 확대 동작', r['cam0']['ppuT'], r['cam1']['ppuT']))
    assert_true(r['s4']['rect'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10} and r['s4']['active'] is True, ('D: 핀치 해제 후 고스트 유지', r['s4']))
    report['D_pinch_ghost'] = r


def scenario_E_ux(pg, report, errs):
    """뮤즈 #435 P1: 확정 바 활성 중 카드 줄 압축 · 되돌리기 토스트 크게/하단 · 우측 라벨 · 말풍선 제한."""
    out = {}
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    fit(pg, 16.5, 10.6, 42)
    click_sel(pg, '.mode-btn[data-mode="build"]', 300)
    normal = pg.evaluate("""() => { const ts = document.getElementById('toolStrip'); const c = ts.querySelector('.tool-card');
        return { stripH: ts.getBoundingClientRect().height, cardH: c.getBoundingClientRect().height,
          cost: getComputedStyle(c.querySelector('.tool-cost')).display }; }""")
    click_sel(pg, '#toolStrip .tool-card[data-tool="wall"]', 340)
    pg.evaluate("() => __HA_M56__.setGhostTile(16, 11)")
    pg.wait_for_timeout(250)
    compact = pg.evaluate("""() => { const ts = document.getElementById('toolStrip'); const c = ts.querySelector('.tool-card');
        const dock = document.querySelector('.dock');
        return { dockClass: dock.className, stripH: ts.getBoundingClientRect().height, cardH: c.getBoundingClientRect().height,
          dir: getComputedStyle(c).flexDirection, cost: getComputedStyle(c.querySelector('.tool-cost')).display,
          barHidden: document.getElementById('m43Bar').hidden }; }""")
    print('[E compact]', json.dumps({'normal': normal, 'compact': compact}, ensure_ascii=False))
    assert_true(compact['dockClass'].find('m56-on') >= 0 and compact['barHidden'] is False, ('E: 확정 바 활성', compact))
    assert_true(compact['cost'] == 'none' and compact['dir'] == 'row', ('E: 카드 줄 압축 스타일', compact))
    assert_true(compact['stripH'] <= normal['stripH'] - 20, ('E: 월드 가시 영역 확대(카드 줄 높이 감소)', normal, compact))
    assert_true(compact['cardH'] <= 30, ('E: 카드 높이 축소', compact))
    pg.screenshot(path=f'{SHOTS}/m57_compact_confirm_bar.png')
    out['compact'] = {'normalStripH': normal['stripH'], 'compactStripH': compact['stripH'],
                      'normalCardH': normal['cardH'], 'compactCardH': compact['cardH'],
                      'shot': 'screenshots/m57_compact_confirm_bar.png'}

    # ---- 되돌리기 토스트 + 우측 라벨 + 라벨 ON 스크린샷 ----
    pg.evaluate("() => { try { __HA_M50__.setLabels(true); } catch (e) {} }")
    pg.wait_for_timeout(200)
    # 확정 → 5초 ↩ 되돌리기 토스트
    click_sel(pg, '#m43BuildBtn', 380)
    t = pg.evaluate("""() => { const t = document.getElementById('toast'); const b = document.getElementById('m44UndoBtn');
        const tr = t.getBoundingClientRect(); const br = b ? b.getBoundingClientRect() : null;
        const vr = document.getElementById('viewport').getBoundingClientRect();
        const gp = document.getElementById('guidePill'); const gr = gp ? gp.getBoundingClientRect() : null;
        const cs = getComputedStyle(t); const bs = b ? getComputedStyle(b) : null;
        return { text: t.innerText.replace(/\\s+/g, ' ').trim(), hasUndo: t.classList.contains('m44-has-undo'),
          tr: { top: Math.round(tr.top), bottom: Math.round(tr.bottom), left: Math.round(tr.left), right: Math.round(tr.right), w: Math.round(tr.width), h: Math.round(tr.height) },
          vr: { top: Math.round(vr.top), bottom: Math.round(vr.bottom), h: Math.round(vr.height) },
          font: cs.fontSize, bg: cs.backgroundColor, border: cs.borderTopColor,
          btn: br ? { w: Math.round(br.width), h: Math.round(br.height), font: bs.fontSize } : null,
          guideTop: gr ? Math.round(gr.top) : null }; }""")
    print('[E undo toast]', json.dumps(t, ensure_ascii=False)[:700])
    assert_true(t['hasUndo'] is True and '되돌리기' in t['text'], ('E: 되돌리기 토스트', t))
    assert_true(float(t['font'].replace('px', '')) >= 13, ('E: 토스트 글자 크기', t['font']))
    assert_true(t['tr']['h'] >= 40 and t['btn'] and t['btn']['h'] >= 36 and float(t['btn']['font'].replace('px', '')) >= 12.5, ('E: 토스트/버튼 크기', t))
    assert_true(t['tr']['top'] >= t['vr']['top'] and t['tr']['bottom'] <= t['vr']['bottom'], ('E: 토스트 뷰포트 안', t))
    assert_true(t['tr']['top'] > t['vr']['top'] + t['vr']['h'] * 0.45, ('E: 토스트 하단 배치(건물 모서리 회피)', t))
    if t['guideTop'] is not None:
        assert_true(t['tr']['bottom'] <= t['guideTop'] + 2, ('E: 토스트가 다음 목표 카드 위에', t))
    # 우측 아이콘 버튼 라벨
    labels = pg.evaluate("""() => Array.from(document.querySelectorAll('.side-tools .icon-btn')).filter(b => {
        const cs = getComputedStyle(b); return !b.classList.contains('hidden') && cs.display !== 'none' && b.getBoundingClientRect().width > 2;
      }).map(b => { const r = b.getBoundingClientRect(); const a = getComputedStyle(b, '::after');
        return { id: b.id, text: (a.content || '').replace(/"/g, ''), font: a.fontSize, w: Math.round(r.width), h: Math.round(r.height),
          inVp: r.left >= 0 && r.right <= window.innerWidth && r.top >= 0 && r.bottom <= window.innerHeight }; })""")
    print('[E side labels]', json.dumps(labels, ensure_ascii=False)[:700])
    expected = {'zoomInBtn': '확대', 'zoomOutBtn': '축소', 'centerBtn': '호텔', 'roomTplBtn': '템플릿',
                'm34HomeBtn': '타이틀', 'm53ExpandBtn': '확장', 'inspectToggle': '점검', 'm50LabelBtn': '라벨'}
    seen = {x['id']: x for x in labels}
    for k, v in expected.items():
        assert_true(k in seen and seen[k]['text'] == v, ('E: 우측 라벨', k, v, seen.get(k)))
        assert_true(float(seen[k]['font'].replace('px', '')) >= 8 and seen[k]['inVp'], ('E: 라벨 최소 크기/뷰포트', seen[k]))
    pg.screenshot(path=f'{SHOTS}/m57_undo_toast_and_labels.png')
    out['undoToast'] = t
    out['sideLabels'] = {x['id']: x['text'] for x in labels}
    out['shot2'] = 'screenshots/m57_undo_toast_and_labels.png'

    # ---- 말풍선 동시 개수 제한 + 최소 글자 크기 (384×824 · 384×369) ----
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(200)
    fit(pg, 14.5, 10.5, 42)
    bubble = pg.evaluate("""() => {
        try { __HA_M50__.setLabels(true); } catch (e) {}
        const G = __HA.G; G.spawnT = 0.01; __HA.simulateSeconds(0.25);
        const src = G.guests[0];
        if (!src) return { n: 0 };
        for (let i = 0; i < 4; i++) {
          const c = JSON.parse(JSON.stringify(src));
          c.id = 'g_m57_b' + i; c.x = 13.5 + i * 0.6; c.y = 10.2 + (i % 2) * 0.5;
          c.path = []; c.bubble = ['맛있어요!', '방이 포근해요', '또 오고 싶어요', '체크인 할게요'][i]; c.bubbleT = 8;
          G.guests.push(c);
        }
        if (G.staff && G.staff[0]) { G.staff[0].bubble = '청소 완료!'; G.staff[0].bubbleT = 8; }
        return { n: G.guests.length, staff: G.staff.length };
    }""")
    pg.wait_for_timeout(600)
    d1 = pg.evaluate("() => { const d = __HA_DEBUG__(); return { bubbles: d.bubbles, bubbleCap: d.bubbleCap, bubbleMinPx: d.bubbleMinPx, labels: d.labelOverlaps, drops: d.labelDrops, w: d.viewW, h: d.viewH }; }")
    pg.set_viewport_size({"width": 384, "height": 369})
    pg.wait_for_timeout(650)
    d2 = pg.evaluate("() => { const d = __HA_DEBUG__(); return { bubbles: d.bubbles, bubbleCap: d.bubbleCap, bubbleMinPx: d.bubbleMinPx, labels: d.labelOverlaps, drops: d.labelDrops, w: d.viewW, h: d.viewH }; }")
    print('[E bubbles 384x824]', json.dumps(d1, ensure_ascii=False)[:700])
    print('[E bubbles 384x369]', json.dumps(d2, ensure_ascii=False)[:700])
    for tag, d in (('full', d1), ('mini', d2)):
        assert_true(d['bubbleCap'] == 2 and d['bubbleMinPx'] == 11, ('E: 말풍선 상수', tag, d))
        assert_true(len(d['bubbles']) <= 2, ('E: 말풍선 동시 개수 ≤ 2', tag, d['bubbles']))
        assert_true(all(b.get('size', 0) >= 11 for b in d['bubbles']), ('E: 말풍선 최소 글자 크기 ≥ 11', tag, d['bubbles']))
        assert_true(d['labels'] == 0, ('E: 라벨 겹침 0', tag, d['labels'], d['drops']))
    out['bubbles'] = {'full': d1, 'mini': d2}
    pg.set_viewport_size({"width": 384, "height": 824})
    report['E_ux'] = out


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
        boot = pg.evaluate("() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__; return { mode: d.mode, build: d.build, diag: g.build, errs: (g.errors || []).length, m55: !!window.__HA_M55__, m56: !!window.__HA_M56__ }; }")
        print('[boot]', json.dumps(boot, ensure_ascii=False)[:400])
        assert_true(boot['mode'] == '3d-iso' and boot['build'] in ('M6.0', 'M6.0.1', 'M6.1.1', 'M6.1.2', 'M6.1.3', 'M6.2.2') and boot['diag'] in ('M6.0', 'M6.0.1', 'M6.1.1', 'M6.1.2', 'M6.1.3', 'M6.2.2') and boot['errs'] == 0, boot)
        report['boot'] = boot

        scenario_B_evac_bfs(pg, report, errs)
        scenario_C_reroute_block(pg, report, errs)
        scenario_D_pinch_ghost_restore(pg, report, errs)
        scenario_E_ux(pg, report, errs)

        print('[errors]', errs[:8])
        report['errors'] = list(errs)
        assert_true(len(errs) == 0, ('콘솔/페이지 오류', errs[:8]))
        ctx.close()
        b.close()

    (PROJ / 'data' / 'm57_team_fixes_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M5.7 TEAM FIXES QA — report:', str(PROJ / 'data' / 'm57_team_fixes_report.json'))


if __name__ == '__main__':
    main()
