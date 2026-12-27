#!/usr/bin/env python3
"""M4.6 QA — 완성형 방 세트 기본 배치 · 튜토리얼(기본 1층 완성) · 설명충 호텔관리인 가이드 · 인트로 더블탭 시작.

검증 항목 (WebGL 완전 차단 헤드리스 Chromium)
 A1  부팅 BUILD>=M4.6 · __HA_M46__ API · 인트로 더블탭 안내 1줄 · 콘솔/페이지 오류 0
 A2  인트로 더블탭: <input>·<button> 위 더블클릭은 오작동 0 · 빈 배경 더블클릭 → 입력 이름으로 새 호텔 즉시 시작
 A3  설명충 관리인 가이드: 첫 인사 말풍선 · 1/5 · 대상 하이라이트(링+👇 여기!) · 접기/펼치기 · 건너뛰기 · 운영 탭 다시 보기(재개)
 A4  E2E '눈감고 완주' (384×824): 완전 새 호텔 → 가이드가 가리키는 DOM 버튼만 실제 클릭(탭)으로 1/5→5/5 완주
       · 각 단계 시작 잔액 >= 다음 행동 비용(돈 부족 막힘 0)
       · 모든 단계 하이라이트 대상이 화면 안 · elementFromPoint 적중 · 말풍선/👇 여기! 가 대상 안 가림
       · 완료 시 1층 모든 구역(로비+확장 복도+객실 3+식당) valid · reasonCodes 0
       · 손님이 로비→복도→객실·식당 이동/이용 · 체크인/식사 매출 발생 (서버 합류)
       · 🎉 기본 1층 호텔 완성! → 확인 → 운영 탭 관리인 다시 보기(5단계 리플레이)
 B  E2E '눈감고 완주' (384×369 미니): 같은 불변식 전부 재검증
 C  식당 완성형 세트 6×3 ↔ 3×6 회전(↻ 회전) 미리보기 · 1탭 완성(valid+가구 다수 ready+quoteTotal==cashDelta) · 100% 환급 철거
       · 구역 탭 기본 = 완성형 세트 카드 12장 · 보조 버튼 '자유 구역 칠하기'(11 툴카드) 토글
 D  객실 3×3 풀세트 1탭 완성 · M4.4 ↩ 되돌리기 · 전체 철거 100% 환급
스크린샷: screenshots/m46_manager_guide.png · screenshots/m46_restaurant_set.png · screenshots/m46_floor1_complete.png
출력: data/m46_room_sets_report.json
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

ROOM1_ITEMS = ['bed_001', 'room_009', 'room_011', 'room_005']
REST_ITEMS = ['RES03', 'RES04', 'RES05', 'RES01', 'RES01', 'RES01', 'RES01', 'RES01', 'RES07', 'RES08']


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


def jsclick(pg, sel):
    pg.evaluate("(s) => { const e = document.querySelector(s); if (e) e.click(); }", sel)


def rect_center(pg, sel):
    r = pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
        const cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null;
        const b = e.getBoundingClientRect(); if (b.width < 2 || b.height < 2) return null;
        return { x0: b.left, y0: b.top, x1: b.right, y1: b.bottom, w: b.width, h: b.height }; }""", sel)
    return r


def click_sel(pg, sel, wait=300, label=''):
    r = rect_center(pg, sel)
    assert_true(r is not None, 'click_sel: 요소 없음/숨김 ' + sel + ' ' + label)
    pg.mouse.click((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(wait)
    return r


OV_JS = "([a,b]) => { if(!a||!b) return 0; const w=Math.min(a.x1,b.x1)-Math.max(a.x0,b.x0); const h=Math.min(a.y1,b.y1)-Math.max(a.y0,b.y0); return (w>0.5&&h>0.5)? w*h : 0; }"


def overlap(pg, a, b):
    if not a or not b:
        return 0
    return pg.evaluate(OV_JS, [a, b])


def dblclick_blank_intro(pg):
    """인트로 빈 배경(elementFromPoint === #m34Intro) 좌표를 찾아 더블클릭."""
    pt = pg.evaluate("""() => { const el = document.getElementById('m34Intro'); if (!el || el.hidden) return null;
        const r = el.getBoundingClientRect();
        for (let y = Math.ceil(r.top) + 2; y < r.bottom - 2; y += 6)
          for (let x = 4; x < r.right - 4; x += 6) { const h = document.elementFromPoint(x, y); if (h === el) return [x, y]; }
        return null; }""")
    assert_true(pt is not None, '인트로 빈 배경 좌표를 찾지 못함')
    pg.mouse.dblclick(pt[0], pt[1])
    pg.wait_for_timeout(700)
    return pt


def dblclick_title(pg):
    r = rect_center(pg, '.m34-title')
    assert_true(r is not None, '인트로 타이틀 없음')
    pg.mouse.dblclick((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(750)


def dismiss_opening(pg, mode='start'):
    """M4.9 — 새 호텔 시작 직후 뜨는 몽실 지배인 오프닝 스토리 카드를 닫는다(테스트 진행용)."""
    try:
        pg.wait_for_timeout(250)
        vis = pg.evaluate("() => { const M = window.__HA_M49__; return !!(M && M.openingState().visible); }")
        if vis:
            pg.evaluate("(m) => { const M = window.__HA_M49__; if (m === 'skip') M.openingSkip(); else M.openingStart(); }", mode)
            pg.wait_for_timeout(350)
        return vis
    except Exception:
        return False


def fit(pg, tx, ty, tp=34):
    pg.evaluate("""([tx,ty,tp]) => { const v = window.__HA_VIEW3D__; if (!v) return; v.centerOnTile(tx, ty);
        if (v.setCam) v.setCam({ ppuT: tp, snap: true }); }""", [tx, ty, tp])
    pg.wait_for_timeout(430)


def wait_new_hotel_ready(pg, timeout_ms=20000):
    """인트로 더블탭 직후 첫 손님 체크인까지 대기하지 않고, 가이드가 준비됐는지 확인."""
    for _ in range(int(timeout_ms / 150)):
        s = pg.evaluate("() => (window.__HA_M46__ ? __HA_M46__.guideState() : null)")
        if s and s.get('active'):
            return s
        pg.wait_for_timeout(150)
    return None


def e2e_blind_run(pg, W, H, tag, report, shots=False):
    """관리인 말풍선·👇 여기! 하이라이트가 가리키는 DOM 요소만 실제 클릭(탭)해 1/5→5/5 완주."""
    steps_log = []
    inv_cash = []
    max_iters = 90
    last_key = None
    shot_guide = False
    shot_floor = False
    clicked = 0
    for it in range(max_iters):
        st = pg.evaluate("() => __HA_M46__.guideState()")
        # --- 완료 축하 확인 단계 ---
        if st.get('mode') == 'celebrate':
            t = st['target']
            assert_true(t['selector'] == '#m46ActBtn' and t['visible'] and t['hit'], ('celebrate target', t))
            if not (steps_log and steps_log[-1].get('key') == 'celebrate'):
                steps_log.append({'step': 5, 'key': 'celebrate', 'sel': t['selector'], 'cash': pg.evaluate("() => Math.round(__HA.G.cash)"), 'cost': 0, 'head': st['head'], 'text': st['text']})
            rc = t['rect']
            pg.mouse.click((rc['x0'] + rc['x1']) / 2, (rc['y0'] + rc['y1']) / 2)
            pg.wait_for_timeout(350)
            clicked += 1
            continue
        if st.get('tutDone') or st.get('done') or st.get('mode') is None:
            break
        t = st['target']
        sel = t['selector']
        key = (st['step'], sel)
        # --- 새 단계/새 대상 진입: 불변식(잔액 >= 비용) + 하이라이트 레이아웃 검사 ---
        if key != last_key:
            last_key = key
            cash = pg.evaluate("() => Math.round(__HA.G.cash)")
            cost = st.get('cost') or 0
            inv_cash.append({'step': st['step'], 'key': st['key'], 'sel': sel, 'cash': cash, 'cost': cost})
            assert_true(cash >= cost, ('돈 부족 막힘!', tag, st['step'], sel, cash, cost))
            if sel is not None:
                steps_log.append({'step': st['step'], 'key': st['key'], 'sel': sel, 'cash': cash, 'cost': cost, 'head': st['head'], 'text': st['text']})
                if sel == '#m46ActBtn':
                    # 자기 말풍선 버튼 (자유 건설 모드 폴백/완료 확인) — 링·여기 배지가 버튼을 가리면 안 됨
                    assert_true(t['visible'] and t['hit'], ('self target not hit', tag, st['step'], t))
                else:
                    assert_true(t['visible'] is True and t['found'] is True, ('target not visible', tag, st['step'], sel, t))
                    rc = t['rect']
                    assert_true(rc['x0'] >= -1 and rc['y0'] >= -1 and rc['x1'] <= W + 1 and rc['y1'] <= H + 1, ('target offscreen', tag, W, H, sel, rc))
                    assert_true(t['hit'] is True, ('target blocked', tag, st['step'], sel, rc))
                    assert_true(st['bubble'] is not None, ('no bubble', tag, st['step']))
                    assert_true(overlap(pg, st['bubble'], rc) == 0, ('bubble covers target', tag, st['step'], sel, st['bubble'], rc))
                    assert_true(st['here'] is not None, ('no here badge', tag, st['step']))
                    assert_true(overlap(pg, st['here'], rc) == 0, ('here badge covers target', tag, st['step'], sel, st['here'], rc))
                    assert_true(overlap(pg, st['bubble'], st['here']) == 0, ('bubble covers here badge', tag, st['step'], sel, st['bubble'], st['here']))
                    assert_true(overlap(pg, st['ring'], rc) > 0, ('ring not around target', tag, st['step'], sel, st['ring'], rc))
                    # 말풍선은 화면 안 + 도크를 가리지 않음
                    b = st['bubble']
                    assert_true(b['x0'] >= -1 and b['y0'] >= -1 and b['x1'] <= W + 1 and b['y1'] <= H + 1, ('bubble offscreen', tag, b))
                    dock = pg.evaluate("() => { const r = document.querySelector('.dock').getBoundingClientRect(); return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom }; }")
                    assert_true(overlap(pg, b, dock) == 0, ('bubble covers dock', tag, b, dock))
            if shots and not shot_guide and st['step'] == 2 and sel == '#m40Easy [data-m40="room"]':
                fit(pg, 7, 5, 38)
                pg.screenshot(path=f'{SHOTS}/m46_manager_guide.png')
                shot_guide = True
        # --- 대상 없음 (1/5 첫 손님 대기) → 대기 ---
        if sel is None or not t['visible']:
            pg.wait_for_timeout(250)
            continue
        rc = t['rect']
        cx = (rc['x0'] + rc['x1']) / 2
        cy = (rc['y0'] + rc['y1']) / 2
        pg.mouse.click(cx, cy)
        clicked += 1
        pg.wait_for_timeout(320)
    else:
        raise AssertionError(('E2E 타임아웃', tag))

    # 완료 뒤 확인 버튼까지 클릭했는지 (축하 → 확인)
    fin = pg.evaluate("""() => ({ tutDone: !!__HA.G.tutDone, st: __HA_M46__.state(), gs: (() => { const s = __HA_M46__.guideState(); return { active: s.active, mode: s.mode, celebrated: s.celebrated }; })() })""")
    # 축하 확인이 아직 안 눌렸으면 (루프가 celebrate 를 못 본 경우) 확인 클릭
    if not fin['st'].get('celebrated'):
        gs = pg.evaluate("() => __HA_M46__.guideState()")
        if gs.get('mode') == 'celebrate':
            rc = gs['target']['rect']
            pg.mouse.click((rc['x0'] + rc['x1']) / 2, (rc['y0'] + rc['y1']) / 2)
            pg.wait_for_timeout(350)
            fin = pg.evaluate("""() => ({ tutDone: !!__HA.G.tutDone, st: __HA_M46__.state(), gs: (() => { const s = __HA_M46__.guideState(); return { active: s.active, mode: s.mode, celebrated: s.celebrated }; })() })""")
    assert_true(fin['tutDone'] is True and fin['st']['done'] is True and fin['st']['celebrated'] is True, ('completion state', tag, fin))
    assert_true(fin['gs']['active'] is False, ('guide still active after confirm', tag, fin))

    # --- 완료 후 1층 상태 전수 검증 ---
    vy = pg.evaluate("""() => { const G = __HA.G; const zones = G.zones.map(z => ({ t: z.type, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice(), grade: z.grade, area: z.cells.length }));
        const inst = G.instances.map(i => ({ id: i.itemId, x: i.x, y: i.y, st: i.state, paid: i.paidCost }));
        const reach = __HA.computeReach(null); const W = G.cols, H = G.rows;
        const cellReach = (x, y) => !!(reach[y * W + x] && __HA.canWalk(x, y, null));
        const newRoom = G.zones.find(z => z.type === 'room' && z.x1 === 6 && z.y1 === 4 && z.x2 === 8 && z.y2 === 6);
        const rest = G.zones.find(z => z.type === 'restaurant');
        const cor = G.zones.find(z => z.type === 'corridor');
        const lobby = G.zones.find(z => z.type === 'lobby');
        let restReach = -1, restDoorAdj = 0, roomReach = -1, corReach = -1, lobbyReach = -1;
        if (rest) { for (const c of rest.cells) { if (__HA.canWalk(c[0], c[1], null) && reach[c[1] * W + c[0]]) { restReach = restReach + 1; } }
          for (const c of rest.cells) for (const d of [[1,0],[-1,0],[0,1],[0,-1]]) { const nx = c[0]+d[0], ny = c[1]+d[1]; if (G.tiles[ny] && G.tiles[ny][nx] && G.tiles[ny][nx].door) restDoorAdj++; } }
        if (newRoom) for (const c of newRoom.cells) if (__HA.canWalk(c[0], c[1], null) && reach[c[1] * W + c[0]]) roomReach = roomReach + 1;
        if (cor) for (const c of cor.cells) if (__HA.canWalk(c[0], c[1], null) && reach[c[1] * W + c[0]]) corReach = corReach + 1;
        if (lobby) for (const c of lobby.cells) if (__HA.canWalk(c[0], c[1], null) && reach[c[1] * W + c[0]]) lobbyReach = lobbyReach + 1;
        return { zones: zones, inst: inst, newRoom: newRoom ? [newRoom.x1, newRoom.y1, newRoom.x2, newRoom.y2, newRoom.status, newRoom.grade] : null,
          rest: rest ? { r: [rest.x1, rest.y1, rest.x2, rest.y2], st: rest.status, rc: rest.reasonCodes.slice(), area: rest.cells.length, doorAdj: restDoorAdj, reach: restReach } : null,
          cor: cor ? { r: [cor.x1, cor.y1, cor.x2, cor.y2], st: cor.status, w: cor.x2 - cor.x1 + 1, h: cor.y2 - cor.y1 + 1, reach: corReach } : null,
          lobbyReach: lobbyReach, roomReach: roomReach, stage: __HA.cityStage(), goals: G.goals.completed,
          staffRoles: G.staff.map(s => s.role), cash: Math.round(G.cash),
          roomItems: newRoom ? G.instances.filter(i => i.x >= 6 && i.x <= 8 && i.y >= 4 && i.y <= 6).map(i => ({ id: i.itemId, st: i.state })) : [],
          restItems: rest ? G.instances.filter(i => i.x >= rest.x1 && i.x <= rest.x2 && i.y >= rest.y1 && i.y <= rest.y2).map(i => ({ id: i.itemId, st: i.state })) : [],
          roomCount: G.zones.filter(z => z.type === 'room').length }; }""")
    assert_true(all(z['st'] == 'valid' and z['rc'] == [] for z in vy['zones']), ('1층 구역 전부 valid 실패', tag, vy['zones']))
    assert_true(vy['newRoom'] is not None and vy['newRoom'][4] == 'valid', ('새 객실 3×3 없음', tag, vy['newRoom']))
    assert_true(vy['roomCount'] == 3, ('객실 3개 아님', tag, vy['roomCount']))
    assert_true(vy['rest'] is not None and vy['rest']['st'] == 'valid' and vy['rest']['area'] == 18 and vy['rest']['doorAdj'] >= 1, ('식당 세트', tag, vy['rest']))
    assert_true(vy['cor'] is not None and vy['cor']['st'] == 'valid' and (vy['cor']['w'] >= 16 or vy['cor']['h'] >= 4), ('복도 확장', tag, vy['cor']))
    assert_true(vy['stage'] >= 2 and vy['goals'] >= 1, ('단계', tag, vy['stage'], vy['goals']))
    assert_true(vy['cash'] >= 0, ('잔액 음수', tag, vy['cash']))
    # 가구 ready
    assert_true(sorted([i['id'] for i in vy['roomItems']]) == sorted(ROOM1_ITEMS) and all(i['st'] in ('ready', 'in_use') for i in vy['roomItems']), ('새 객실 가구', tag, vy['roomItems']))
    assert_true(sorted([i['id'] for i in vy['restItems']]) == sorted(REST_ITEMS) and all(i['st'] in ('ready', 'in_use') for i in vy['restItems']), ('식당 가구', tag, vy['restItems']))
    # 동선: 로비·복도·객실·식당 interior 모두 entry 에서 도달 가능 (문 경유 BFS)
    assert_true(vy['lobbyReach'] > 0 and vy['cor']['reach'] > 0 and vy['roomReach'] > 0 and vy['rest']['reach'] > 0, ('동선 도달 불가', tag, vy['lobbyReach'], vy['cor']['reach'], vy['roomReach'], vy['rest']['reach']))
    assert_true('server' in vy['staffRoles'], ('서버 직원 없음', tag, vy['staffRoles']))

    # --- (스크린샷) 완성된 기본 1층 호텔 전체 모습 ---
    if shots and not shot_floor:
        shot_floor = True
        cb = rect_center(pg, '[data-m44cancel]')
        if cb is not None:
            pg.mouse.click((cb['x0'] + cb['x1']) / 2, (cb['y0'] + cb['y1']) / 2)
            pg.wait_for_timeout(250)
        fit(pg, 9.2, 7.5, 22)
        pg.wait_for_timeout(150)
        pg.screenshot(path=f'{SHOTS}/m46_floor1_complete.png')

    # --- 손님 실제 이동/이용 + 체크인/식사 매출 발생 대기 (3배속) ---
    spd = pg.evaluate("() => { const b = document.querySelector('.spd-btn[data-spd=\"3\"]'); if (!b) return false; b.click(); return true; }")
    assert_true(spd, 'speed 3x button')
    base = pg.evaluate("() => ({ rev: __HA.G.stats.totalRevenue, served: __HA.G.stats.restaurantServed || 0, checkins: __HA.G.stats.checkins || 0 })")
    seen = {'guestInCorridor': False, 'guestInRestaurant': False, 'guestUsingRestaurant': False, 'guestWaitServe': False, 'roomRevMax': 0, 'restRevMax': 0, 'sawGuestState': []}
    ok_use = False
    for _ in range(520):   # 약 78초 (3배속 → 게임시간 ~4분)
        g = pg.evaluate("""() => { const G = __HA.G; const cor = G.zones.find(z => z.type === 'corridor'); const rest = G.zones.find(z => z.type === 'restaurant');
            const inZ = (z, x, y) => !!(z && x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2);
            let corG = false, restG = false, usingRest = false, waitServe = false, states = [];
            for (const gu of G.guests) {
              const tx = Math.round(gu.x), ty = Math.round(gu.y);
              if (inZ(cor, tx, ty)) corG = true;
              if (inZ(rest, tx, ty) || gu.serviceType === 'restaurant' || (gu.triedZones || []).length && gu.serviceZoneId === (rest && rest.id)) restG = true;
              if (gu.state === 'using' && gu.serviceType === 'restaurant') usingRest = true;
              if (gu.state === 'waitServe' && gu.serviceType === 'restaurant') waitServe = true;
              if (states.length < 6) states.push(gu.state + ':' + (gu.serviceType || ''));
            }
            return { corG: corG, restG: restG, usingRest: usingRest, waitServe: waitServe, states: states,
              served: G.stats.restaurantServed || 0, checkins: G.stats.checkins || 0, rev: G.stats.totalRevenue,
              roomRev: G.daily.rev.room || 0, restRev: G.daily.rev.restaurant || 0, cash: Math.round(G.cash) }; }""")
        if g['corG']:
            seen['guestInCorridor'] = True
        if g['restG']:
            seen['guestInRestaurant'] = True
        if g['usingRest']:
            seen['guestUsingRestaurant'] = True
        if g['waitServe']:
            seen['guestWaitServe'] = True
        seen['roomRevMax'] = max(seen['roomRevMax'], g['roomRev'])
        seen['restRevMax'] = max(seen['restRevMax'], g['restRev'])
        if len(seen['sawGuestState']) < 5 and g['states']:
            seen['sawGuestState'].append(g['states'][:3])
        if g['served'] >= base['served'] + 1 and g['checkins'] >= 1 and g['rev'] > base['rev'] and g['restRev'] > 0 and g['roomRev'] > 0 and seen['guestUsingRestaurant']:
            ok_use = True
            seen['final'] = g
            break
        pg.wait_for_timeout(150)
    assert_true(ok_use is True, ('손님 식당 이용/매출 미발생', tag, base, seen))
    assert_true(seen['guestInCorridor'] and seen['guestInRestaurant'] and seen['guestUsingRestaurant'], ('손님 이동 증거 부족', tag, seen))

    return {'steps': steps_log, 'clicked': clicked, 'completed': fin, 'verify': {k: vy[k] for k in ('newRoom', 'rest', 'cor', 'stage', 'goals', 'staffRoles', 'cash', 'roomCount')}, 'guest': seen}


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
        # A. 새 사용자(빈 localStorage) — 인트로 더블탭 · 가이드 UI · E2E 완주 (384×824)
        # =====================================================================
        ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)

        # ---------- A1 부팅 · API · 인트로 안내 ----------
        a1 = pg.evaluate("""() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__; const hint = document.querySelector('.m46-intro-hint');
          return { mode: d.mode, build: d.build, diagBuild: g.build, diagErrors: (g.errors || []).length, m46: !!window.__HA_M46__,
            apiKeys: window.__HA_M46__ ? Object.keys(window.__HA_M46__) : [], end: (document.getElementById('haBuildEnd') || {}).dataset || null,
            intro: __HA_M34__.isIntroOpen(), hint: hint ? { text: hint.textContent, visible: !!(hint.getBoundingClientRect().height > 0) } : null }; }""")
        print('[A1 boot]', json.dumps(a1, ensure_ascii=False)[:400])
        _bv = lambda x: tuple(int(n) for n in re.search(r'M(\d+)\.(\d+)', x or 'M0.0').groups())
        assert_true(a1['mode'] == '3d-iso' and _bv(a1['build']) >= (4, 6) and a1['diagBuild'] == a1['build'] and a1['diagErrors'] == 0, a1)
        assert_true(a1['m46'] and 'guideState' in a1['apiKeys'] and 'startPreset' in a1['apiKeys'] and 'quote' in a1['apiKeys'] and 'quickStart' in a1['apiKeys'], a1)
        assert_true(a1['end'] and _bv(a1['end'].get('buildEnd')) >= (4, 6) and a1['intro'] is True, a1)
        assert_true(a1['hint'] and a1['hint']['visible'] and '더블탭' in a1['hint']['text'] and '시작' in a1['hint']['text'], a1['hint'])
        report['A1_boot'] = a1

        # ---------- A2 인트로 더블탭: 입력/버튼 위 오작동 0 · 빈 배경 → 새 호텔 즉시 시작 ----------
        inp = rect_center(pg, '#m34HotelName')
        assert_true(inp is not None, 'A2: 이름 입력칸 없음')
        pg.mouse.click((inp['x0'] + inp['x1']) / 2, (inp['y0'] + inp['y1']) / 2); pg.wait_for_timeout(120)
        pg.mouse.dblclick((inp['x0'] + inp['x1']) / 2, (inp['y0'] + inp['y1']) / 2); pg.wait_for_timeout(350)
        a2_in = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), focus: document.activeElement ? document.activeElement.id : '' })")
        assert_true(a2_in['intro'] is True, ('A2: input 더블클릭에 바로 시작됨', a2_in))
        sb = rect_center(pg, '#m34SaveName')
        if sb is not None:
            pg.mouse.dblclick((sb['x0'] + sb['x1']) / 2, (sb['y0'] + sb['y1']) / 2); pg.wait_for_timeout(350)
            a2_btn = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen() })")
            assert_true(a2_btn['intro'] is True, ('A2: 버튼 더블클릭에 바로 시작됨', a2_btn))
        pg.fill('#m34HotelName', '동명호텔')
        pg.wait_for_timeout(150)
        blank_pt = dblclick_blank_intro(pg)
        a2 = pg.evaluate("""() => ({ intro: __HA_M34__.isIntroOpen(), name: (__HA_M34__.activeSlot() || {}).name, slots: __HA_M34__.slots().length,
            cash: Math.round(__HA.G.cash), startMode: __HA.G.startMode, tutDone: __HA.G.tutDone, mode: (window.__HA_DEBUG__() || {}).mode })""")
        print('[A2 intro dblclick]', json.dumps({'blank_pt': blank_pt, **a2}, ensure_ascii=False))
        assert_true(a2['intro'] is False and a2['name'] == '동명호텔' and a2['slots'] == 1, a2)
        assert_true(a2['startMode'] == 'goshiwon' and a2['tutDone'] is False and a2['cash'] == 6000, a2)
        report['A2_intro_dblclick'] = {'blank_pt': blank_pt, **a2}
        # M4.9: 새 호텔 시작 최초 1회 오프닝 스토리 카드가 뜬다 → 시작으로 닫고 가이드 검증
        op_a = dismiss_opening(pg, 'start')
        assert_true(op_a is True, 'A2: M4.9 오프닝 스토리 카드 미표시')

        # ---------- A3 관리인 가이드 UI: 1/5 에피소드 · 링/👇 여기! · 접기 · 건너뛰기 · 운영 탭 다시 보기 ----------
        g1 = wait_new_hotel_ready(pg)
        assert_true(g1 is not None and g1['active'] is True and g1['mode'] == 'tutorial' and g1['step'] == 1 and g1['head'] == '1/5', g1)
        assert_true('첫 단골손님' in g1['text'] and '객실 세트' in g1['text'], g1['text'])
        assert_true(g1['target']['selector'] == '.spd-btn[data-spd="2"]' and g1['target']['visible'] and g1['target']['hit'], g1['target'])
        assert_true(g1['ring'] is not None and g1['here'] is not None and g1['bubble'] is not None, 'A3: 링/배지/말풍선 없음')
        assert_true(overlap(pg, g1['bubble'], g1['target']['rect']) == 0 and overlap(pg, g1['here'], g1['target']['rect']) == 0, 'A3: 말풍선/배지가 대상 가림')
        assert_true(overlap(pg, g1['ring'], g1['target']['rect']) > 0, 'A3: 링이 대상 감싸지 않음')
        print('[A3 guide step1]', json.dumps({'head': g1['head'], 'text': g1['text'], 'sel': g1['target']['selector']}, ensure_ascii=False)[:300])
        # M5.1 버튼 개편: ✅ 바로 설치 / 🖐️ 직접 해볼래요 / ✕ 안내 끄기
        ab = pg.evaluate("() => ({ a: document.getElementById('m46AutoBtn').textContent.trim(), f: document.getElementById('m46FoldBtn').textContent.trim(), x: document.getElementById('m46SkipBtn').textContent.trim(), xl: document.getElementById('m46SkipBtn').getAttribute('aria-label') })")
        assert_true('바로 설치' in ab['a'] and '직접 해볼래요' in ab['f'] and ab['x'] == '✕' and ab['xl'] == '안내 끄기', ab)
        # 🖐️ 직접 해볼래요(접힘) → 미니 말풍선 + 빛나는 자리/👇 여기! 유지 → 다시 펼치기
        bw0 = g1['bubble']['w']
        click_sel(pg, '#m46FoldBtn', 320)
        f1 = pg.evaluate("""() => { const s = __HA_M46__.guideState(); const b = document.getElementById('m46Bubble'); const c = document.getElementById('m46FoldChip');
            const ringEl = document.getElementById('m46Ring'), hereEl = document.getElementById('m46Here');
            return { folded: s.folded, active: s.active, bubble: s.bubble, ring: s.ring, here: s.here, cls: b.className,
              ringShown: !ringEl.hidden, hereShown: !hereEl.hidden, chipVisible: !!(c && !c.hidden && c.getBoundingClientRect().height > 0) }; }""")
        assert_true(f1['folded'] is True and f1['active'] is True and f1['bubble'] is not None and 'm46-folded' in f1['cls'] and f1['bubble']['w'] <= bw0 - 24, f1)
        assert_true(f1['ringShown'] and f1['hereShown'] and f1['ring'] is not None and f1['here'] is not None, f1)
        click_sel(pg, '#m46FoldBtn', 320)
        f2 = pg.evaluate("() => { const s = __HA_M46__.guideState(); const b = document.getElementById('m46Bubble'); return { folded: s.folded, bubble: s.bubble, active: s.active, cls: b.className }; }")
        assert_true(f2['folded'] is False and f2['bubble'] is not None and f2['active'] is True and 'm46-folded' not in f2['cls'] and f2['bubble']['w'] >= bw0 - 4, f2)
        # 건너뛰기 → 숨김
        click_sel(pg, '#m46SkipBtn', 320)
        sk = pg.evaluate("() => { const s = __HA_M46__.guideState(); return { skipped: s.skipped, active: s.active, bubble: s.bubble, toast: document.getElementById('toast').textContent }; }")
        assert_true(sk['skipped'] is True and sk['active'] is False and sk['bubble'] is None, sk)
        assert_true('관리인' in sk['toast'] and '다시' in sk['toast'], sk['toast'])
        # 운영 탭 [📖 관리인 튜토리얼 다시 보기] → 재개
        click_sel(pg, '#m40Easy [data-m40="edit"]', 320)          # 직접 꾸미기(자유 모드)
        click_sel(pg, '.mode-btn[data-mode="ops"]', 320)
        ops = pg.evaluate("() => { const c = document.querySelector('.tool-card[data-tool=\"ops:m46replay\"]'); return c ? { found: true, txt: c.innerText.replace(/\\s+/g, ' ').trim() } : { found: false }; }")
        assert_true(ops['found'] and '관리인' in ops['txt'] and '다시' in ops['txt'], ops)
        click_sel(pg, '.tool-card[data-tool="ops:m46replay"]', 400)
        rp = pg.evaluate("() => { const s = __HA_M46__.guideState(); return { skipped: s.skipped, active: s.active, step: s.step, sel: s.target.selector, easy: __HA_M40__.isEasy() }; }")
        assert_true(rp['skipped'] is False and rp['active'] is True and rp['step'] == 1 and rp['sel'] == '.spd-btn[data-spd="2"]', rp)
        click_sel(pg, '#m40EasyBack', 400)                        # 쉬운 모드 복귀
        eb = pg.evaluate("() => ({ easy: __HA_M40__.isEasy(), bar: !document.getElementById('m40Easy').hidden, sel: __HA_M46__.guideState().target.selector })")
        assert_true(eb['easy'] is True and eb['bar'] is True and eb['sel'] == '.spd-btn[data-spd="2"]', eb)
        report['A3_guide_ui'] = {'step1_text': g1['text'], 'fold': f1, 'fold2': f2, 'skip': sk, 'ops': ops, 'resume': rp}

        # ---------- A4 E2E '눈감고 완주' (384×824) ----------
        e2e_a = e2e_blind_run(pg, 384, 824, 'full', report, shots=True)
        print('[A4 E2E full] clicked=%d steps=%s' % (e2e_a['clicked'], [(s['step'], s['sel']) for s in e2e_a['steps']]))
        print('[A4 E2E full verify]', json.dumps(e2e_a['verify'], ensure_ascii=False)[:500])
        print('[A4 E2E full guest]', json.dumps({k: e2e_a['guest'][k] for k in ('guestInCorridor', 'guestInRestaurant', 'guestUsingRestaurant', 'roomRevMax', 'restRevMax')}, ensure_ascii=False))
        sels_a = [s['sel'] for s in e2e_a['steps']]
        assert_true(sels_a == ['.spd-btn[data-spd="2"]', '.spd-btn[data-spd="3"]', '#m40Easy [data-m40="room"]', '#m43BuildBtn',
                               '#m40Easy [data-m40="cor"]', '#m40Easy [data-m40="fac"]', '#modalBody [data-m40zone="restaurant"]',
                               '#m43BuildBtn', '#m40Easy [data-m40="up"]', '#m46ActBtn'], ('단계 순서', sels_a))
        assert_true([s['key'] for s in e2e_a['steps']] == ['welcome', 'welcome', 'room', 'room', 'corridor', 'restaurant', 'restaurant', 'restaurant', 'upgrade', 'celebrate'], ('단계 key 순서', [s['key'] for s in e2e_a['steps']]))
        report['A4_e2e_full'] = e2e_a

        # 완료 후: 운영 탭 [관리인 튜토리얼 다시 보기] = 5단계 리플레이
        click_sel(pg, '#m40Easy [data-m40="edit"]', 320)
        click_sel(pg, '.mode-btn[data-mode="ops"]', 320)
        click_sel(pg, '.tool-card[data-tool="ops:m46replay"]', 350)
        rp0 = pg.evaluate("() => { const s = __HA_M46__.guideState(); return { mode: s.mode, head: s.head, active: s.active, replay: s.replay, act: (document.getElementById('m46ActBtn') || {}).textContent }; }")
        assert_true(rp0['mode'] == 'replay' and rp0['head'] == '다시보기 1/5' and rp0['active'] and rp0['act'] == '다음 ▶', rp0)
        heads = []
        for _ in range(5):
            click_sel(pg, '#m46ActBtn', 280, 'replay next')
            heads.append(pg.evaluate("() => { const s = __HA_M46__.guideState(); return s.replay ? s.head : 'end'; }"))
        print('[A4 replay]', heads, 'end active:', pg.evaluate("() => __HA_M46__.guideState().active"))
        assert_true(heads == ['다시보기 2/5', '다시보기 3/5', '다시보기 4/5', '다시보기 5/5', 'end'], ('리플레이', heads))
        assert_true(pg.evaluate("() => __HA_M46__.guideState().active") is False, '리플레이 종료 후 가이드 숨김')
        report['A4_replay'] = {'first': rp0, 'heads': heads}

        # 인트로 더블탭 '이어하기': 저장된 슬롯이 있으면 즉시 이어서 시작 (상태 유지)
        pg.evaluate("() => { __HA.G.cash = 4321; __HA.saveState(true); }")
        slot_before = pg.evaluate("() => ({ id: __HA_M34__.activeSlot().id, tut: __HA.G.tutDone, zones: __HA.G.zones.length })")
        click_sel(pg, '#m34HomeBtn', 550)              # 타이틀 화면으로
        at_intro = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), cash: Math.round(__HA.G.cash) })")
        assert_true(at_intro['intro'] is True and 4321 <= at_intro['cash'] < 4400, at_intro)
        dblclick_title(pg)
        cont = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), cash: Math.round(__HA.G.cash), tutDone: !!__HA.G.tutDone, zones: __HA.G.zones.length, slotId: __HA_M34__.activeSlot().id, guideActive: __HA_M46__.guideState().active })")
        print('[A4 continue dbl]', json.dumps(cont, ensure_ascii=False))
        assert_true(cont['intro'] is False and 4321 <= cont['cash'] < 5000 and cont['tutDone'] is True and cont['zones'] == slot_before['zones'] and cont['slotId'] == slot_before['id'] and cont['guideActive'] is False, cont)
        report['A4_continue_dblclick'] = cont

        report['errorsA'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()

        # =====================================================================
        # B. 384×369 미니 — 같은 '눈감고 완주' E2E 재검증
        # =====================================================================
        ctxb = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2, locale="ko-KR")
        pgb = ctxb.new_page()
        errsb = []
        pgb.on('console', lambda m: errsb.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pgb.on('pageerror', lambda e: errsb.append('pageerror:' + str(e)[:500]))
        pgb.goto(URL, wait_until='load'); pgb.wait_for_timeout(1500)
        # 미니에서는 타이틀 더블클릭으로 바로 시작 (빈 배경이 없을 수 있음)
        dblclick_title(pgb)
        dismiss_opening(pgb, 'start')
        b0 = pgb.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), cash: Math.round(__HA.G.cash), tut: __HA.G.tutDone, active: __HA_M46__.guideState().active, step: __HA_M46__.guideState().step })")
        print('[B mini start]', json.dumps(b0, ensure_ascii=False))
        assert_true(b0['intro'] is False and b0['cash'] == 6000 and b0['tut'] is False and b0['active'] is True and b0['step'] == 1, b0)
        e2e_b = e2e_blind_run(pgb, 384, 369, 'mini', report, shots=False)
        print('[B E2E mini] clicked=%d steps=%s' % (e2e_b['clicked'], [(s['step'], s['sel']) for s in e2e_b['steps']]))
        print('[B E2E mini guest]', json.dumps({k: e2e_b['guest'][k] for k in ('guestInCorridor', 'guestInRestaurant', 'guestUsingRestaurant', 'roomRevMax', 'restRevMax')}, ensure_ascii=False))
        sels_b = [s['sel'] for s in e2e_b['steps']]
        assert_true(sels_b == sels_a, ('미니 단계 순서', sels_b))
        report['B_e2e_mini'] = e2e_b
        report['errorsB'] = list(errsb)
        assert_true(len(errsb) == 0, errsb)
        ctxb.close()

        # =====================================================================
        # C. 식당 6×3 ↔ 3×6 회전 미리보기 · 1탭 완성 · 100% 환급 · 구역 탭 기본 카드
        # =====================================================================
        ctxc = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        pgc = ctxc.new_page()
        errsc = []
        pgc.on('console', lambda m: errsc.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pgc.on('pageerror', lambda e: errsc.append('pageerror:' + str(e)[:500]))
        pgc.goto(URL, wait_until='load'); pgc.wait_for_timeout(1400)
        dblclick_blank_intro(pgc)
        pgc.wait_for_timeout(300)
        dismiss_opening(pgc, 'start')
        pgc.evaluate("""() => { __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 60000; G.goals.completed = 1; G.m38ui = { previewed: true };
            __HA.refreshZones(); __HA_M41__.bootSnapshot(); __HA_M41__.resetToast(); __HA_M40__.setEasy(false); }""")
        pgc.wait_for_timeout(250)
        # M4.9: 시뮬레이션 토스트가 ↩ 되돌리기 토스트를 지우지 않도록 일시정지(⏸) 후 검증
        _pause_c = rect_center(pgc, '.spd-btn[data-spd="0"]')
        if _pause_c is not None:
            pgc.mouse.click((_pause_c['x0'] + _pause_c['x1']) / 2, (_pause_c['y0'] + _pause_c['y1']) / 2); pgc.wait_for_timeout(150)
        click_sel(pgc, '.mode-btn[data-mode="zone"]', 350)
        # 구역 탭 기본 = 완성형 세트 카드 12장 + 보조 토글
        c0 = pgc.evaluate("""() => ({ presetCards: document.querySelectorAll('#toolStrip [data-m43preset]').length, toolCards: document.querySelectorAll('#toolStrip .tool-card').length,
            keys: [...document.querySelectorAll('#toolStrip [data-m43preset]')].map(x => x.dataset.m43preset),
            toggle: (function () { const b = document.getElementById('m46ZoneToggle'); return b ? { hidden: b.hidden, txt: b.textContent, hit: (function () { const r = b.getBoundingClientRect(); const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return e === b || b.contains(e); })() } : null; })() })""")
        print('[C zone tab]', json.dumps(c0, ensure_ascii=False))
        assert_true(c0['presetCards'] == 12 and c0['toolCards'] == 0, c0)
        assert_true(set(c0['keys']) == {'room1', 'room2', 'room3', 'restaurant', 'bar', 'spa', 'gym', 'pool', 'dance', 'lobby', 'backoffice', 'corridor'}, c0)
        assert_true(c0['toggle'] and c0['toggle']['hidden'] is False and '자유 구역' in c0['toggle']['txt'] and c0['toggle']['hit'] is True, c0)
        click_sel(pgc, '#m46ZoneToggle', 300)
        c1 = pgc.evaluate("() => ({ toolCards: document.querySelectorAll('#toolStrip .tool-card').length, presetCards: document.querySelectorAll('#toolStrip [data-m43preset]').length, txt: document.getElementById('m46ZoneToggle').textContent })")
        assert_true(c1['toolCards'] == 11 and c1['presetCards'] == 0 and '완성형 세트' in c1['txt'], c1)
        click_sel(pgc, '#m46ZoneToggle', 300)
        c2 = pgc.evaluate("() => ({ presetCards: document.querySelectorAll('#toolStrip [data-m43preset]').length })")
        assert_true(c2['presetCards'] == 12, c2)

        # 레스토랑 카드 클릭(실제) → 자동 3×6 미리보기 + ↻ 회전 버튼
        click_sel(pgc, '#toolStrip [data-m43preset="restaurant"]', 400)
        cs0 = pgc.evaluate("""() => ({ st: __HA_M46__.presetState(), ghost: window.__HA_M43__.ghost(), bar: document.getElementById('m43Bar').innerText.replace(/\\n/g, ' | '),
            barHidden: document.getElementById('m43Bar').hidden, rotBtn: (function () { const b = document.getElementById('m46PresetRotBtn'); if (!b) return null; const r = b.getBoundingClientRect(); return { txt: b.textContent, w: r.width, h: r.height, hit: (function () { const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return e === b || b.contains(e); })() }; })(),
            buildTxt: (document.getElementById('m43BuildBtn') || {}).innerText || '', cash: Math.round(__HA.G.cash) })""")
        print('[C restaurant preview]', json.dumps(cs0, ensure_ascii=False)[:600])
        assert_true(cs0['st'] and cs0['st']['ok'] is True and cs0['st']['autoSpot'] is True, cs0['st'])
        assert_true(cs0['st']['w'] == 3 and cs0['st']['h'] == 6 and cs0['st']['rot'] is True, cs0['st'])
        assert_true(cs0['ghost']['show'] and cs0['ghost']['ok'] and cs0['ghost']['kind'] == 'preset' and len(cs0['ghost']['cells']) == 18, cs0['ghost'])
        assert_true(cs0['rotBtn'] is not None and cs0['rotBtn']['hit'] and '회전' in cs0['rotBtn']['txt'], cs0['rotBtn'])
        assert_true(cs0['barHidden'] is False and '3×6' in cs0['bar'] and ('빌드' in cs0['bar'] or '짓기' in cs0['bar']) and ('3×6' in cs0['buildTxt'] or '여기에 짓기' in cs0['buildTxt']), cs0['bar'])
        # 식당 미리보기 스크린샷 (카메라를 식당 자리로)
        rr = cs0['st']['rect']
        fit(pgc, (rr['x1'] + rr['x2']) / 2, (rr['y1'] + rr['y2']) / 2, 34)
        pgc.screenshot(path=f'{SHOTS}/m46_restaurant_set.png')

        # ↻ 회전 → 6×3 (자동 추천 이동) → 다시 ↻ → 3×6 → 다시 ↻ → 6×3 완성
        click_sel(pgc, '#m46PresetRotBtn', 400)
        cs1 = pgc.evaluate("() => ({ st: __HA_M46__.presetState(), ghost: window.__HA_M43__.ghost(), bar: document.getElementById('m43Bar').innerText.replace(/\\n/g, ' | ') })")
        print('[C rot->6x3]', json.dumps({'st': cs1['st'] and {k: cs1['st'][k] for k in ('rect', 'ok', 'total', 'w', 'h', 'rot', 'autoSpot')}, 'ghostN': len(cs1['ghost']['cells']) if cs1['ghost'] else None, 'bar': cs1['bar']}, ensure_ascii=False))
        assert_true(cs1['st']['w'] == 6 and cs1['st']['h'] == 3 and cs1['st']['rot'] is False and cs1['st']['ok'] is True and cs1['st']['autoSpot'] is True, cs1['st'])
        assert_true(len(cs1['ghost']['cells']) == 18 and cs1['ghost']['ok'] is True, cs1['ghost'])
        assert_true('6×3' in cs1['bar'], cs1['bar'])
        click_sel(pgc, '#m46PresetRotBtn', 400)
        cs2 = pgc.evaluate("() => ({ st: __HA_M46__.presetState(), ghost: window.__HA_M43__.ghost() })")
        assert_true(cs2['st']['w'] == 3 and cs2['st']['h'] == 6 and cs2['st']['rot'] is True and cs2['st']['ok'] is True, cs2['st'])
        assert_true(len(cs2['ghost']['cells']) == 18, cs2['ghost'])
        click_sel(pgc, '#m46PresetRotBtn', 400)
        cs3 = pgc.evaluate("() => ({ st: __HA_M46__.presetState(), cash: Math.round(__HA.G.cash), capex: __HA.G.daily.capex || 0, refunds: __HA.G.daily.refunds || 0, ghost: window.__HA_M43__.ghost() })")
        assert_true(cs3['st']['w'] == 6 and cs3['st']['h'] == 3 and cs3['st']['ok'] is True, cs3['st'])
        pre_cash = cs3['cash']; pre_cap = cs3['capex']; pre_ref = cs3['refunds']
        qtotal = cs3['st']['total']
        # 카메라를 6×3 자리로
        r3 = cs3['st']['rect']
        fit(pgc, (r3['x1'] + r3['x2']) / 2, (r3['y1'] + r3['y2']) / 2, 34)
        click_sel(pgc, '#m43BuildBtn', 80)
        # M4.9: 헤드리스 부하로 ↩ 되돌리기 토스트(5초)가 평가 전에 만료되지 않도록 나타날 때까지 폴링
        for _u in range(40):
            if pgc.evaluate("() => __HA_M44__.undoState()"):
                break
            pgc.wait_for_timeout(100)
        cb = pgc.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'restaurant');
            if (!z) return { z: null };
            const inst = G.instances.filter(i => i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2);
            let doorAdj = 0; for (const c of z.cells) for (const d of [[1,0],[-1,0],[0,1],[0,-1]]) { const nx = c[0]+d[0], ny = c[1]+d[1]; if (G.tiles[ny] && G.tiles[ny][nx] && G.tiles[ny][nx].door) doorAdj++; }
            return { z: { r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice(), area: z.cells.length, doorAdj: doorAdj },
              inst: inst.map(i => ({ id: i.itemId, st: i.state })), cash: Math.round(G.cash), capex: G.daily.capex || 0, refunds: G.daily.refunds || 0,
              last: window.__HA_M43__.last().preset, undo: __HA_M44__.undoState(), barHidden: document.getElementById('m43Bar').hidden, ghost: window.__HA_M43__.ghost() }; }""")
        print('[C restaurant built]', json.dumps(cb, ensure_ascii=False)[:700])
        assert_true(cb['z'] and cb['z']['st'] == 'valid' and cb['z']['rc'] == [] and cb['z']['area'] == 18 and cb['z']['doorAdj'] >= 1, cb['z'])
        assert_true([cb['z']['r'][2] - cb['z']['r'][0] + 1, cb['z']['r'][3] - cb['z']['r'][1] + 1] == [6, 3], ('완성 방향 6×3', cb['z']['r']))
        assert_true(sorted([i['id'] for i in cb['inst']]) == sorted(REST_ITEMS) and len(cb['inst']) == 10 and all(i['st'] == 'ready' for i in cb['inst']), cb['inst'])
        assert_true(cb['last']['quoteTotal'] == qtotal and cb['last']['cashDelta'] == -qtotal and cb['cash'] == pre_cash - qtotal, ('견적==차감', cb['last'], qtotal, pre_cash, cb['cash']))
        assert_true((cb['capex'] - pre_cap) - (cb['refunds'] - pre_ref) == qtotal, ('capex-refunds==quote', cb['capex'] - pre_cap, cb['refunds'] - pre_ref, qtotal))
        assert_true(cb['undo'] and cb['undo']['kind'] == 'preset' and cb['undo']['dCash'] == -qtotal, cb['undo'])
        assert_true(cb['barHidden'] is True and cb['ghost'] is None, 'C: 빌드 후 바/고스트 정리')
        # 전체 철거 100% 환급
        cd = pgc.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'restaurant');
            const rect = z ? { x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 } : null;
            if (!z) return { fail: 'no zone' };
            const ring = []; for (let y = z.y1 - 1; y <= z.y2 + 1; y++) for (let x = z.x1 - 1; x <= z.x2 + 1; x++) { if (x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2) continue; ring.push([x, y]); }
            for (const inst of G.instances.slice()) if (inst.x >= rect.x1 && inst.x <= rect.x2 && inst.y >= rect.y1 && inst.y <= rect.y2) __HA.demolishInstance(inst);
            for (const c of z.cells.slice()) __HA.demolishTile(c[0], c[1]);
            for (const c of ring) __HA.demolishTile(c[0], c[1]);
            __HA.eraseZone(z.id); __HA.refreshZones();
            return { cash: Math.round(G.cash), capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, zones: G.zones.filter(zz => zz.type === 'restaurant').length,
              inst: G.instances.filter(i => i.x >= rect.x1 && i.x <= rect.x2 && i.y >= rect.y1 && i.y <= rect.y2).length }; }""")
        print('[C demolish]', json.dumps(cd, ensure_ascii=False))
        assert_true(cd['cash'] == pre_cash and (cd['capex'] - pre_cap) == (cd['refunds'] - pre_ref) and cd['zones'] == 0 and cd['inst'] == 0, ('철거 100% 환급', cd, pre_cash, pre_cap, pre_ref))
        report['C_restaurant_rotation'] = {'zone_tab': c0, 'toggle_free': c1, 'preview_3x6': cs0['st'], 'rot_6x3': cs1['st'], 'built': cb['z'], 'items': cb['inst'],
                                           'quoteTotal': qtotal, 'cashDelta': cb['last']['cashDelta'], 'capex': cb['capex'] - pre_cap, 'refunds': cb['refunds'] - pre_ref, 'undo': cb['undo'], 'demolish': cd}
        report['errorsC'] = list(errsc)
        assert_true(len(errsc) == 0, errsc)

        # =====================================================================
        # D. 객실 3×3 풀세트 1탭 완성 · ↩ 되돌리기 · 100% 환급
        # =====================================================================
        errsd = []
        pgc.on('pageerror', lambda e: errsd.append('pageerror:' + str(e)[:500]))
        pgc.evaluate("""() => { __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 6000; G.goals.completed = 0; G.m38ui = { previewed: true };
            __HA.refreshZones(); __HA_M41__.bootSnapshot(); __HA_M41__.resetToast(); __HA_M40__.setEasy(false); }""")
        pgc.wait_for_timeout(250)
        _pause_d = rect_center(pgc, '.spd-btn[data-spd="0"]')
        if _pause_d is not None:
            pgc.mouse.click((_pause_d['x0'] + _pause_d['x1']) / 2, (_pause_d['y0'] + _pause_d['y1']) / 2); pgc.wait_for_timeout(150)
        click_sel(pgc, '.mode-btn[data-mode="zone"]', 350)
        click_sel(pgc, '#toolStrip [data-m43preset="room1"]', 400)
        rd0 = pgc.evaluate("() => ({ st: __HA_M46__.presetState(), ghost: window.__HA_M43__.ghost(), cash: Math.round(__HA.G.cash), bar: document.getElementById('m43Bar').innerText.replace(/\\n/g, ' | ') })")
        print('[D room1 preview]', json.dumps({'st': {k: rd0['st'][k] for k in ('rect', 'ok', 'total', 'w', 'h', 'rot', 'autoSpot')}, 'ghostN': len(rd0['ghost']['cells']), 'bar': rd0['bar']}, ensure_ascii=False))
        assert_true(rd0['st']['ok'] and rd0['st']['autoSpot'] and rd0['st']['rect'] == {'x1': 6, 'y1': 4, 'x2': 8, 'y2': 6} and rd0['st']['total'] == 357 and rd0['st']['w'] == 3 and rd0['st']['h'] == 3, rd0['st'])
        assert_true(len(rd0['ghost']['cells']) == 9 and rd0['ghost']['ok'], rd0['ghost'])
        assert_true('여기에 짓기 (357원)' in rd0['bar'], rd0['bar'])
        pre_d = rd0['cash']
        pre_d_cap = pgc.evaluate("() => __HA.G.daily.capex || 0")
        pre_d_ref = pgc.evaluate("() => __HA.G.daily.refunds || 0")
        click_sel(pgc, '#m43BuildBtn', 80)
        for _u in range(40):
            if pgc.evaluate("() => __HA_M44__.undoState()"):
                break
            pgc.wait_for_timeout(100)
        rb = pgc.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'room' && z.x1 === 6 && z.y1 === 4);
            if (!z) return { z: null };
            const inst = G.instances.filter(i => i.x >= 6 && i.x <= 8 && i.y >= 4 && i.y <= 6);
            const floor = []; for (let y = 4; y <= 6; y++) for (let x = 6; x <= 8; x++) floor.push(G.tiles[y][x].floor);
            return { z: { r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice(), area: z.cells.length }, inst: inst.map(i => ({ id: i.itemId, st: i.state })),
              door: !!G.tiles[7][7].door, pd: !!G.tiles[7][7].pd, floorWood: floor.every(f => f === 'wood'), cash: Math.round(G.cash), last: window.__HA_M43__.last().preset,
              undo: __HA_M44__.undoState(), toast: document.getElementById('toast').textContent }; }""")
        print('[D room1 built]', json.dumps(rb, ensure_ascii=False)[:600])
        assert_true(rb['z'] and rb['z']['st'] == 'valid' and rb['z']['rc'] == [] and rb['z']['area'] == 9, rb['z'])
        assert_true(sorted([i['id'] for i in rb['inst']]) == sorted(ROOM1_ITEMS) and all(i['st'] == 'ready' for i in rb['inst']), rb['inst'])
        assert_true(rb['door'] and rb['pd'] and rb['floorWood'], 'D: 문/바닥')
        assert_true(rb['last']['quoteTotal'] == 357 and rb['last']['cashDelta'] == -357 and rb['cash'] == pre_d - 357, ('D: 견적==차감', rb['last'], rb['cash'], pre_d))
        assert_true(rb['undo'] and rb['undo']['kind'] == 'preset' and rb['undo']['dCash'] == -357, rb['undo'])
        # ↩ 되돌리기 (실제 버튼 클릭)
        ub = None
        for _u in range(25):
            ub = rect_center(pgc, '#m44UndoBtn')
            if ub is not None:
                break
            pgc.wait_for_timeout(100)
        assert_true(ub is not None, 'D: 되돌리기 버튼 없음')
        pgc.mouse.click((ub['x0'] + ub['x1']) / 2, (ub['y0'] + ub['y1']) / 2); pgc.wait_for_timeout(380)
        ru = pgc.evaluate("""() => { const G = __HA.G; return { zones: G.zones.length, instInRect: G.instances.filter(i => i.x >= 6 && i.x <= 8 && i.y >= 4 && i.y <= 6).length, cash: Math.round(G.cash),
            door: !!G.tiles[7][7].door, last: __HA_M44__.last().undo, toast: document.getElementById('toast').textContent }; }""")
        print('[D room1 undo]', json.dumps(ru, ensure_ascii=False))
        assert_true(ru['zones'] == 4 and ru['instInRect'] == 0 and ru['door'] is False and ru['cash'] == pre_d and ru['last'] and ru['last']['ok'] is True and '되돌렸' in ru['toast'], ru)
        # 다시 지어 전체 철거 100% 환급
        click_sel(pgc, '#toolStrip [data-m43preset="room1"]', 400)
        click_sel(pgc, '#m43BuildBtn', 300)
        rd = pgc.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'room' && z.x1 === 6 && z.y1 === 4); if (!z) return { fail: 'no zone' };
            const rect = { x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 };
            const ring = []; for (let y = rect.y1 - 1; y <= rect.y2 + 1; y++) for (let x = rect.x1 - 1; x <= rect.x2 + 1; x++) { if (x >= rect.x1 && x <= rect.x2 && y >= rect.y1 && y <= rect.y2) continue; ring.push([x, y]); }
            for (const inst of G.instances.slice()) if (inst.x >= rect.x1 && inst.x <= rect.x2 && inst.y >= rect.y1 && inst.y <= rect.y2) __HA.demolishInstance(inst);
            for (const c of z.cells.slice()) __HA.demolishTile(c[0], c[1]);
            for (const c of ring) __HA.demolishTile(c[0], c[1]);
            __HA.eraseZone(z.id); __HA.refreshZones();
            return { cash: Math.round(G.cash), capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, zones: G.zones.length, instInRect: G.instances.filter(i => i.x >= rect.x1 && i.x <= rect.x2 && i.y >= rect.y1 && i.y <= rect.y2).length }; }""")
        print('[D room1 demolish]', json.dumps(rd, ensure_ascii=False))
        assert_true(rd['cash'] == pre_d and (rd['capex'] - pre_d_cap) == (rd['refunds'] - pre_d_ref) and rd['zones'] == 4 and rd['instInRect'] == 0, ('D: 철거 100% 환급', rd, pre_d, pre_d_cap, pre_d_ref))
        report['D_room_set'] = {'preview': rd0['st'], 'built': rb['z'], 'items': rb['inst'], 'undo': ru, 'demolish': rd}
        report['errorsD'] = list(errsd)
        assert_true(len(errsd) == 0, errsd)
        ctxc.close()
        b.close()

    report['ok'] = True
    all_errors = report.get('errorsA', []) + report.get('errorsB', []) + report.get('errorsC', []) + report.get('errorsD', [])
    report['all_errors'] = all_errors
    (PROJ / 'data' / 'm46_room_sets_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M4.6 ROOM SETS / TUTORIAL / MANAGER GUIDE QA — report:', str(PROJ / 'data' / 'm46_room_sets_report.json'))


if __name__ == '__main__':
    main()
