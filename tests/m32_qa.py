#!/usr/bin/env python3
"""M3.2 QA 회귀 테스트 (WebGL 완전 차단 · 390×844 DPR2 · Chromium).

M3.2 — 작은 고시원 스타터 튜토리얼 검증:
  ① 기본 시작 = newGoshiwonGame(): 로비 1 + 고시원 방 2 (전부 valid) · 직원 3명(프런트/청소/인부)
     · 초기 자금 3,000원 · 첫 손님 입장→체크인→수익(+23원) 발생
  ② 온보딩 1/5 노출 + 라벨 100% safe-area clamp(390 & 360) + 2/5 펄스 추천 자리(random)
     + 튜토리얼 1/5→5/5 완주(방 자리→벽→문→원목 침대→편의시설→직원 추가) + 완료 토스트
  ③ 운영 탭: '🏠 작은 고시원으로 새로 시작' · '🌱 완전 빈 부지로 새로 시작' 두 버튼 모두 정상
     · 빈 부지 = zones 0 / inst 0 / staff 0 (리로드 후에도 유지) · 고시원 리셋 = 3 zones / 3 staff / 3,000원
     · M3.1- 이전 빈 부지 저장은 최초 1회 고시원 스타터로 이어 시작
  ④ 콘솔/페이지 에러 0 · 프레임레이트 기록
스크린샷: screenshots/m32_goshiwon_start.png · screenshots/m32_goshiwon_play.png
"""
import os
import re
import sys
import json
import threading
import http.server
import socketserver
import functools

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/lib/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
SHOTS = '/workspace/hotel-architect-project/screenshots'
DATA = '/workspace/hotel-architect-project/data'
TMP = '/workspace/tmp3d'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def dbg(pg):
    return pg.evaluate("() => window.__HA_DEBUG__()")


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def tile_xy(pg, tx, ty):
    return pg.evaluate(
        "([tx,ty]) => { const vp=document.getElementById('viewport').getBoundingClientRect();"
        " const p=window.__HA_VIEW3D__.project(tx+0.5, 0, ty+0.5); return [vp.left+p.x, vp.top+p.y]; }",
        [tx, ty])


def drag_tiles(pg, a, b, steps=8):
    x0, y0 = tile_xy(pg, *a)
    x1, y1 = tile_xy(pg, *b)
    pg.mouse.move(x0, y0)
    pg.mouse.down()
    pg.mouse.move(x1, y1, steps=steps)
    pg.mouse.up()
    pg.wait_for_timeout(150)


def close_goal_modal(pg):
    vis = pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')")
    if not vis:
        return None
    title = pg.evaluate("() => document.getElementById('modalTitle').textContent")
    try:
        pg.click('#goalOkBtn')
    except Exception:
        try:
            pg.click('#modalClose')
        except Exception:
            pg.evaluate("() => { try { closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(250)
    return title


def click_tool(pg, tid):
    pg.evaluate("(id) => { const el=document.querySelector('[data-tool=\"'+id+'\"]'); if (el) el.click(); }", tid)
    pg.wait_for_timeout(80)


def labels_inside(labels, W, H, sx, sy):
    return all(l['x0'] >= sx - 0.6 and l['x1'] <= W - sx + 0.6 and l['y0'] >= sy - 0.6 and l['y1'] <= H - sy + 0.6 for l in labels)


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: (errs.append(m.text), print('[console]', m.type, m.text[:300])) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: (errs.append(str(e)), print('[pageerror]', str(e)[:500])))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)

        # =====================================================================
        # 0. boot · 작은 고시원 시작 화면 · 스크린샷 m32_goshiwon_start.png
        # =====================================================================
        d0 = dbg(pg)
        badge = pg.evaluate("() => document.getElementById('haDiagBadge').innerText.trim()")
        guide0 = pg.evaluate("() => ({txt: document.getElementById('guideText').textContent, btn: document.getElementById('guideGo').textContent, show: document.getElementById('guidePill').classList.contains('show')})")
        st0 = pg.evaluate("""() => ({ zones: __HA.G.zones.map(z => ({name: z.name, type: z.type, status: z.status, grade: z.grade, reason: z.reasonCodes})),
            inst: __HA.G.instances.map(i => ({id: i.itemId, x: i.x, y: i.y, state: i.state})),
            staff: __HA.G.staff.map(s => s.role), cash: Math.round(__HA.G.cash), startMode: __HA.G.startMode, tutDone: __HA.G.tutDone,
            day: __HA.G.day })""")
        print('[boot]', json.dumps({'mode': d0['mode'], 'build': d0['build'], 'imgLoaded': d0['imgLoaded'], 'imgFailed': d0['imgFailed'],
                                    'fps': d0['fps'], 'ppu': d0['ppu'], 'tx': d0['tx'], 'tz': d0['tz'], 'view': [d0['viewW'], d0['viewH']], 'badge': badge}, ensure_ascii=False))
        print('[start state]', json.dumps(st0, ensure_ascii=False))
        print('[guide 0]', json.dumps(guide0, ensure_ascii=False))
        assert_true(d0['mode'] == '3d-iso' and bool(re.match(r'M3\.\d+$', str(d0['build']))), d0)
        assert_true(d0['imgLoaded'] == 5 and d0['imgFailed'] == 0, d0)
        assert_true(bool(re.match(r'M3\.\d+ · 3D ISO', badge)), badge)
        # 진단 모달: BUILD=M3.3 · MODE=iso-baked
        pg.click('#haDiagBadge')
        pg.wait_for_timeout(200)
        diag_txt = pg.evaluate("() => document.getElementById('haDiagText').textContent")
        pg.click('#haDiagClose')
        pg.wait_for_timeout(100)
        assert_true(re.search(r'BUILD=M3\.\d+', diag_txt) and 'MODE=iso-baked' in diag_txt, diag_txt[:240])
        print('[diag line]', diag_txt.splitlines()[0])

        # ① 기본 시작 상태
        assert_true(len(st0['zones']) == 3 and all(z['status'] == 'valid' for z in st0['zones']), st0['zones'])
        assert_true(sum(1 for z in st0['zones'] if z['type'] == 'room') == 2 and sum(1 for z in st0['zones'] if z['type'] == 'lobby') == 1, st0['zones'])
        assert_true(st0['staff'] == ['reception', 'cleaner', 'builder'], st0['staff'])
        assert_true(len(st0['inst']) == 6 and all(i['state'] == 'ready' for i in st0['inst']), st0['inst'])
        assert_true(any(i['id'] == 'LOB01' for i in st0['inst']) and sum(1 for i in st0['inst'] if i['id'] == 'bed_001') == 2, st0['inst'])
        assert_true(st0['cash'] == 3000, st0['cash'])
        assert_true(st0['startMode'] == 'goshiwon' and st0['tutDone'] is False and st0['day'] == 1, st0)
        report['start'] = {'zones': st0['zones'], 'staff': st0['staff'], 'cash': st0['cash'],
                           'inst': [i['id'] for i in st0['inst']], 'badge': badge, 'ppu': d0['ppu'], 'fps': d0['fps']}

        # ② 온보딩 1/5 노출 + 라벨 clamp(390)
        assert_true(guide0['show'] and guide0['txt'].startswith('1/5'), guide0)
        labels0 = d0.get('labels') or []
        print('[labels 390]', json.dumps(labels0, ensure_ascii=False)[:600])
        assert_true(len(labels0) >= 4, labels0)
        assert_true(any('로비' in l['text'] for l in labels0) and any('고시원 1' in l['text'] for l in labels0)
                     and any('고시원 2' in l['text'] for l in labels0) and any(l['text'] == '입구' for l in labels0), labels0)
        assert_true(labels_inside(labels0, d0['viewW'], d0['viewH'], d0['safeX'], d0['safeY']), labels0)
        report['labels_390'] = {'count': len(labels0), 'clamped': d0['labelClamped'],
                                'widths': [round(l['x1'] - l['x0'], 1) for l in labels0]}

        # 시작 화면 스크린샷 (아담한 고시원 전체)
        pg.screenshot(path=SHOTS + '/m32_goshiwon_start.png')
        print('[shot] m32_goshiwon_start.png')

        # =====================================================================
        # ① 첫 손님 입장 → 체크인 → 수익 발생 (실시간 1x)
        # =====================================================================
        pg.wait_for_function("() => __HA.G.stats.checkins >= 1", timeout=20000)
        pg.wait_for_timeout(350)
        r1 = pg.evaluate("""() => ({ checkins: __HA.G.stats.checkins, rev: __HA.G.stats.totalRevenue, cash: Math.round(__HA.G.cash),
            gt: Math.round(__HA.G.gameTime * 10) / 10,
            guests: __HA.G.guests.map(g => ({state: g.state, x: Math.round(g.x * 10) / 10, y: Math.round(g.y * 10) / 10, bubble: g.bubble, paid: g.paid})),
            step: window.__HA_M32__.tutorialStep(), guide: document.getElementById('guideText').textContent,
            toast: document.getElementById('toast').textContent })""")
        print('[1] first check-in:', json.dumps(r1, ensure_ascii=False))
        assert_true(r1['checkins'] >= 1 and r1['rev'] >= 20, r1)
        assert_true(r1['cash'] >= 3020, r1)
        assert_true(r1['step'] is not None and r1['step']['n'] == 2 and r1['step']['act'] == 'roomzone', r1['step'])
        assert_true(r1['guide'].startswith('2/5'), r1['guide'])
        report['first_checkin'] = {'game_time': r1['gt'], 'checkins': r1['checkins'], 'revenue': r1['rev'], 'cash': r1['cash'],
                                   'guest_state': r1['guests'][0]['state'] if r1['guests'] else None}

        # 2/5 펄스 추천 구역 표시
        pulse0 = pg.evaluate("() => window.__HA_M32__.pulse()")
        print('[1] pulse:', json.dumps(pulse0, ensure_ascii=False))
        assert_true(pulse0 and pulse0['pulseRoom'] is True and pulse0['rec']['x1'] == 6 and pulse0['rec']['y2'] == 9, pulse0)
        d_pulse = dbg(pg)
        assert_true(any('고시원 방' in l['text'] for l in (d_pulse.get('labels') or [])), d_pulse.get('labels'))
        assert_true(labels_inside(d_pulse.get('labels') or [], d_pulse['viewW'], d_pulse['viewH'], d_pulse['safeX'], d_pulse['safeY']), d_pulse.get('labels'))
        pg.screenshot(path=TMP + '/m32_pulse2.png')
        report['pulse2'] = {'pulseRoom': True, 'rec': pulse0['rec'], 'label': '🟩 여기에 고시원 방을 그려요'}

        # 361/360px 폭에서도 라벨 100% 표시
        pg.set_viewport_size({"width": 360, "height": 780})
        pg.wait_for_timeout(1000)
        d360 = dbg(pg)
        labels360 = d360.get('labels') or []
        print('[labels 360]', json.dumps(labels360, ensure_ascii=False)[:500])
        assert_true(d360['viewW'] == 360, d360['viewW'])
        assert_true(len(labels360) > 0 and labels_inside(labels360, d360['viewW'], d360['viewH'], d360['safeX'], d360['safeY']), labels360)
        report['labels_360'] = {'count': len(labels360), 'clamped': d360['labelClamped'], 'inside': True}
        pg.set_viewport_size({"width": 390, "height": 844})
        pg.wait_for_timeout(900)

        # =====================================================================
        # ② 튜토리얼 1/5 → 5/5 완주 (실제 터치/드래그)
        # =====================================================================
        flow = []
        # 2/5-a 방 자리 칠하기
        pg.click('#guideGo')
        pg.wait_for_timeout(900)
        m = pg.evaluate("() => ({mode: document.querySelector('.mode-btn.active').dataset.mode, toast: document.getElementById('toast').textContent})")
        print('[2] after guideGo(roomzone):', json.dumps(m, ensure_ascii=False))
        assert_true(m['mode'] == 'zone', m)
        drag_tiles(pg, (6, 7), (8, 9), steps=10)
        pg.wait_for_timeout(600)
        znew = pg.evaluate("() => { const zs = __HA.G.zones; const z = zs[zs.length - 1]; return {n: zs.length, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, type: z.type, status: z.status, reason: z.reasonCodes}; }")
        print('[2] new zone:', znew)
        assert_true(znew['n'] == 4 and znew['type'] == 'room' and (znew['x1'], znew['y1'], znew['x2'], znew['y2']) == (6, 7, 8, 9), znew)
        st2 = pg.evaluate("() => ({step: window.__HA_M32__.tutorialStep(), pulse: window.__HA_M32__.pulse(), toast: document.getElementById('toast').textContent})")
        print('[2] after zone:', json.dumps(st2, ensure_ascii=False))
        assert_true(st2['step']['act'] == 'roomwall', st2['step'])
        assert_true(st2['step']['n'] == 2 and len(st2['pulse']['pulseWall']) == 11, st2['pulse'])
        assert_true('벽' in st2['toast'], st2['toast'])
        pg.screenshot(path=TMP + '/m32_pulse_wall.png')
        flow.append({'after_zone': st2['step']['msg'], 'pulseWall': len(st2['pulse']['pulseWall'])})

        # 2/5-b 벽 두르기 (빛나는 11칸)
        pg.click('#guideGo')
        pg.wait_for_timeout(900)
        mt = pg.evaluate("() => ({mode: document.querySelector('.mode-btn.active').dataset.mode, active: (document.querySelector('#toolStrip .tool-card.active')||{innerText:''}).innerText})")
        assert_true(mt['mode'] == 'build' and '벽 세우기' in mt['active'], mt)
        walls_before = pg.evaluate("() => __HA.G.tiles.flat().filter(t => t.wall).length")
        drag_tiles(pg, (5, 6), (9, 6), steps=12)
        drag_tiles(pg, (5, 7), (5, 9), steps=8)
        drag_tiles(pg, (9, 7), (9, 9), steps=8)
        pg.wait_for_timeout(500)
        walls_after = pg.evaluate("() => __HA.G.tiles.flat().filter(t => t.wall).length")
        st3 = pg.evaluate("() => ({step: window.__HA_M32__.tutorialStep(), pulse: window.__HA_M32__.pulse(), toast: document.getElementById('toast').textContent, cash: Math.round(__HA.G.cash)})")
        print('[2] walls', walls_before, '->', walls_after, json.dumps({k: st3[k] for k in ('toast', 'cash')}, ensure_ascii=False), 'act', st3['step']['act'], 'doorCell', st3['pulse']['doorCell'])
        assert_true(walls_after == walls_before + 11, (walls_before, walls_after))
        assert_true(st3['step']['act'] == 'roomdoor' and st3['pulse']['pulseDoor'] is True, st3)
        assert_true(st3['pulse']['doorCell'] == {'x': 7, 'y': 10}, st3['pulse'])
        pg.screenshot(path=TMP + '/m32_pulse_door.png')
        flow.append({'walls_added': walls_after - walls_before, 'door_cell': st3['pulse']['doorCell']})

        # 2/5-c 문 달기 (빛나는 칸 (7,10))
        pg.click('#guideGo')
        pg.wait_for_timeout(900)
        dx, dy = tile_xy(pg, 7, 10)
        pg.mouse.click(dx, dy)
        pg.wait_for_timeout(500)
        st4 = pg.evaluate("() => ({step: window.__HA_M32__.tutorialStep(), doors: __HA.G.tiles.flat().filter(t => t.door).length, z: __HA.G.zones[__HA.G.zones.length-1].reasonCodes})")
        print('[2] after door:', json.dumps(st4, ensure_ascii=False))
        assert_true(st4['doors'] == 4 and st4['step']['n'] == 3 and st4['step']['act'] == 'bed', st4)
        assert_true(st4['z'] == ['missing_furniture'], st4)
        flow.append({'after_door': st4['step']['msg']})

        # 3/5 원목 침대 이상 (bed_007 원목 싱글침대)
        pg.click('#guideGo')
        pg.wait_for_timeout(900)
        mt = pg.evaluate("() => ({mode: document.querySelector('.mode-btn.active').dataset.mode, active: (document.querySelector('#toolStrip .tool-card.active')||{innerText:''}).innerText, toast: document.getElementById('toast').textContent})")
        assert_true(mt['mode'] == 'item' and '원목 싱글침대' in mt['active'], mt)
        cash_bed0 = pg.evaluate("() => __HA.G.cash")
        bx, by = tile_xy(pg, 6, 7)
        pg.mouse.click(bx, by)
        pg.wait_for_timeout(500)
        bed = pg.evaluate("() => { const i = __HA.G.instances[__HA.G.instances.length - 1]; return {id: i.itemId, x: i.x, y: i.y, state: i.state, cash: __HA.G.cash, step: window.__HA_M32__.tutorialStep()}; }")
        print('[2] bed:', json.dumps({k: bed[k] for k in ('id', 'x', 'y', 'state', 'cash')}, ensure_ascii=False), 'act', bed['step']['act'])
        assert_true(bed['id'] == 'bed_007' and bed['x'] == 6 and bed['y'] == 7 and bed['state'] == 'pending_build', bed)
        assert_true(round(cash_bed0 - bed['cash']) == 146, (cash_bed0, bed['cash']))
        assert_true(bed['step']['n'] == 4 and bed['step']['act'] == 'prop', bed['step'])

        # 인부 시공 → 3번째 객실 valid → 목표 1 달성
        pg.evaluate("() => __HA.simulateSeconds(16)")
        pg.wait_for_timeout(600)
        goal_title = close_goal_modal(pg)
        z_after = pg.evaluate("() => __HA.G.zones.map(z => ({name: z.name, status: z.status, grade: z.grade, reason: z.reasonCodes}))")
        print('[2] zones after build:', json.dumps(z_after, ensure_ascii=False), 'goal modal:', goal_title)
        assert_true(all(z['status'] == 'valid' for z in z_after) and len(z_after) == 4, z_after)
        assert_true(goal_title is not None and '목표 달성' in goal_title, goal_title)
        st5 = pg.evaluate("() => window.__HA_M32__.tutorialStep()")
        assert_true(st5['n'] == 4 and st5['act'] == 'prop', st5)
        flow.append({'wood_bed_built': True, 'goal_modal': goal_title, 'room3_grade': z_after[-1]['grade']})

        # 4/5 작은 편의시설 (LOB06 화분)
        pg.click('#guideGo')
        pg.wait_for_timeout(900)
        mt = pg.evaluate("() => ({mode: document.querySelector('.mode-btn.active').dataset.mode, toast: document.getElementById('toast').textContent})")
        assert_true(mt['mode'] == 'item' and '화분' in mt['toast'], mt)
        px, py = tile_xy(pg, 6, 13)
        pg.mouse.click(px, py)
        pg.wait_for_timeout(500)
        prop = pg.evaluate("() => { const i = __HA.G.instances[__HA.G.instances.length - 1]; return {id: i.itemId, x: i.x, y: i.y, state: i.state, step: window.__HA_M32__.tutorialStep()}; }")
        print('[2] prop:', json.dumps({k: prop[k] for k in ('id', 'x', 'y', 'state')}, ensure_ascii=False), 'act', prop['step']['act'])
        assert_true(prop['id'] == 'LOB06' and prop['x'] == 6 and prop['y'] == 13, prop)
        assert_true(prop['step']['n'] == 5 and prop['step']['act'] == 'staff', prop['step'])
        pg.evaluate("() => __HA.simulateSeconds(8)")
        pg.wait_for_timeout(400)
        flow.append({'prop': 'LOB06'})

        # 5/5 인부·수리공 추가 고용 → 완료 토스트
        pg.click('#guideGo')
        pg.wait_for_timeout(600)
        mt = pg.evaluate("() => ({mode: document.querySelector('.mode-btn.active').dataset.mode, toast: document.getElementById('toast').textContent})")
        assert_true(mt['mode'] == 'staff', mt)
        cash_hire0 = pg.evaluate("() => __HA.G.cash")
        click_tool(pg, 'hire:repair')
        pg.wait_for_timeout(600)
        fin = pg.evaluate("""() => ({ staff: __HA.G.staff.map(s => s.role), cash: __HA.G.cash, tutDone: __HA.G.tutDone,
            toast: document.getElementById('toast').textContent, step: window.__HA_M32__.tutorialStep(),
            guideShow: document.getElementById('guidePill').classList.contains('show'),
            snap: (function () { const s = __HA.snapshot(); return {startMode: s.startMode, tutDone: s.tutDone, zones: s.zones.length, inst: s.instances.length}; })() })""")
        print('[2] final:', json.dumps(fin, ensure_ascii=False))
        assert_true(fin['staff'].count('repair') == 1 and len(fin['staff']) == 4, fin['staff'])
        assert_true(round(cash_hire0 - fin['cash']) == 180, (cash_hire0, fin['cash']))
        assert_true(fin['tutDone'] is True and fin['step'] is None and fin['guideShow'] is False, fin)
        assert_true(fin['toast'] == '🎉 작은 고시원이 어엿한 미니 호텔로 컸어요!', fin['toast'])
        assert_true(fin['snap']['startMode'] == 'goshiwon' and fin['snap']['tutDone'] is True, fin['snap'])
        flow.append({'final_toast': fin['toast'], 'staff': fin['staff']})
        pg.screenshot(path=TMP + '/m32_tutorial_done.png')
        report['tutorial_flow'] = flow

        # =====================================================================
        # ③ 운영 탭: 빈 부지 / 고시원 리셋 버튼 + 리로드 유지 · 레거시 저장 이전
        # =====================================================================
        pg.click('.mode-btn[data-mode="ops"]')
        pg.wait_for_timeout(250)
        cards = pg.evaluate("""() => { const r = document.querySelector('[data-tool="ops:reset"]'); const e = document.querySelector('[data-tool="ops:empty"]');
            return { reset: r ? r.innerText.replace(/\\n/g, ' | ') : null, empty: e ? e.innerText.replace(/\\n/g, ' | ') : null }; }""")
        print('[3] ops cards:', json.dumps(cards, ensure_ascii=False))
        assert_true(cards['reset'] and '작은 고시원' in cards['reset'] and '추천' in cards['reset'], cards)
        assert_true(cards['empty'] and '빈 부지' in cards['empty'], cards)

        # 3-a 완전 빈 부지로 새로 시작
        click_tool(pg, 'ops:empty')
        pg.wait_for_timeout(250)
        t_empty = pg.evaluate("() => document.getElementById('modalTitle').textContent")
        pg.click('#emptyYes')
        pg.wait_for_timeout(500)
        st_empty = pg.evaluate("""() => ({ zones: __HA.G.zones.length, inst: __HA.G.instances.length, staff: __HA.G.staff.length, cash: Math.round(__HA.G.cash),
            startMode: __HA.G.startMode, tutDone: __HA.G.tutDone, guide: document.getElementById('guideText').textContent,
            guideShow: document.getElementById('guidePill').classList.contains('show'), pulse: window.__HA_M32__.pulse() })""")
        print('[3] empty reset:', t_empty, json.dumps(st_empty, ensure_ascii=False))
        assert_true('빈 부지' in t_empty, t_empty)
        assert_true(st_empty['zones'] == 0 and st_empty['inst'] == 0 and st_empty['staff'] == 0, st_empty)
        assert_true(st_empty['startMode'] == 'empty' and st_empty['tutDone'] is True, st_empty)
        assert_true(st_empty['guide'].startswith('1/7'), st_empty['guide'])
        assert_true(st_empty['pulse'] is None or (not st_empty['pulse'].get('pulseRoom') and not st_empty['pulse'].get('pulseDoor')), st_empty['pulse'])
        # 리로드 → 빈 부지 유지 (고시원으로 덮어쓰이지 않음)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        st_empty2 = pg.evaluate("() => ({ zones: __HA.G.zones.length, inst: __HA.G.instances.length, staff: __HA.G.staff.length, startMode: __HA.G.startMode, mode: window.__HA_DEBUG__().mode, build: window.__HA_DEBUG__().build })")
        print('[3] reload empty:', st_empty2)
        assert_true(st_empty2['zones'] == 0 and st_empty2['inst'] == 0 and st_empty2['staff'] == 0 and st_empty2['startMode'] == 'empty', st_empty2)
        assert_true(st_empty2['mode'] == '3d-iso' and bool(re.match(r'M3\.\d+$', str(st_empty2['build']))), st_empty2)
        report['empty_reset'] = {'after_reset': st_empty, 'after_reload': st_empty2}

        # 3-b 작은 고시원으로 새로 시작
        pg.click('.mode-btn[data-mode="ops"]')
        pg.wait_for_timeout(200)
        click_tool(pg, 'ops:reset')
        pg.wait_for_timeout(250)
        t_g = pg.evaluate("() => document.getElementById('modalTitle').textContent")
        pg.click('#goshiYes')
        pg.wait_for_timeout(700)
        st_g = pg.evaluate("""() => ({ zones: __HA.G.zones.length, inst: __HA.G.instances.length, staff: __HA.G.staff.map(s => s.role), cash: Math.round(__HA.G.cash),
            startMode: __HA.G.startMode, tutDone: __HA.G.tutDone, guide: document.getElementById('guideText').textContent,
            guideShow: document.getElementById('guidePill').classList.contains('show'), step: window.__HA_M32__.tutorialStep() })""")
        print('[3] goshiwon reset:', t_g, json.dumps(st_g, ensure_ascii=False))
        assert_true('작은 고시원' in t_g, t_g)
        assert_true(st_g['zones'] == 3 and st_g['inst'] == 6 and st_g['staff'] == ['reception', 'cleaner', 'builder'] and st_g['cash'] == 3000, st_g)
        assert_true(st_g['startMode'] == 'goshiwon' and st_g['tutDone'] is False and st_g['guide'].startswith('1/5') and st_g['guideShow'], st_g)

        # 건너뛰기 → 저장 → 리로드 시 숨김 유지, 다시 고시원 리셋하면 다시 보임
        pg.click('#guideClose')
        pg.wait_for_timeout(300)
        skip1 = pg.evaluate("() => ({show: document.getElementById('guidePill').classList.contains('show'), pulse: window.__HA_M32__.pulse(), off: window.__HA_M32__.isGuideOff(), toast: document.getElementById('toast').textContent})")
        print('[3] skip:', json.dumps(skip1, ensure_ascii=False))
        assert_true(skip1['show'] is False and skip1['off'] is True, skip1)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        skip2 = pg.evaluate("() => ({show: document.getElementById('guidePill').classList.contains('show'), off: window.__HA_M32__.isGuideOff(), zones: __HA.G.zones.length, step: window.__HA_M32__.tutorialStep()})")
        print('[3] reload after skip:', skip2)
        assert_true(skip2['show'] is False and skip2['off'] is True and skip2['zones'] == 3 and skip2['step']['n'] == 1, skip2)
        pg.click('.mode-btn[data-mode="ops"]')
        pg.wait_for_timeout(200)
        click_tool(pg, 'ops:reset')
        pg.wait_for_timeout(250)
        pg.click('#goshiYes')
        pg.wait_for_timeout(600)
        skip3 = pg.evaluate("() => ({show: document.getElementById('guidePill').classList.contains('show'), off: window.__HA_M32__.isGuideOff(), guide: document.getElementById('guideText').textContent})")
        print('[3] reset shows tutorial again:', skip3)
        assert_true(skip3['show'] is True and skip3['off'] is False and skip3['guide'].startswith('1/5'), skip3)
        report['goshiwon_reset'] = {'after_reset': st_g, 'skip_persisted': True, 'reset_shows_again': True}

        # 3-c M3.1- 레거시 빈 부지 저장 → 최초 1회 고시원 스타터로 이어 시작
        pg.evaluate("() => { __HA.newEmptyGame(); __HA.G.startMode = undefined; __HA.G.tutDone = undefined; __HA.G.cash = 7062; __HA.saveState(true); }")
        pg.wait_for_timeout(300)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        leg = pg.evaluate("() => ({ zones: __HA.G.zones.length, staff: __HA.G.staff.length, cash: Math.round(__HA.G.cash), startMode: __HA.G.startMode, tutDone: __HA.G.tutDone, guide: document.getElementById('guideText').textContent, snapMode: __HA.snapshot().startMode })")
        print('[3] legacy empty save → migrated:', json.dumps(leg, ensure_ascii=False))
        assert_true(leg['zones'] == 3 and leg['staff'] == 3 and leg['cash'] == 3000 and leg['startMode'] == 'goshiwon' and leg['tutDone'] is False, leg)
        assert_true(leg['guide'].startswith('1/5') and leg['snapMode'] == 'goshiwon', leg)
        report['legacy_migration'] = leg

        # =====================================================================
        # ①-b 플레이 스크린샷 (손님이 체크인하고 수익이 도는 모습) — 새 고시원에서
        # =====================================================================
        pg.wait_for_function("() => __HA.G.stats.checkins >= 1", timeout=20000)
        pg.wait_for_timeout(160)
        play = pg.evaluate("() => ({ guests: __HA.G.guests.map(g => ({state: g.state, bubble: g.bubble, paid: g.paid})), checkins: __HA.G.stats.checkins, rev: __HA.G.stats.totalRevenue, cash: Math.round(__HA.G.cash), ppu: window.__HA_DEBUG__().ppu, hour: window.__HA_DEBUG__().hour, guide: document.getElementById('guideText').textContent })")
        print('[play shot]', json.dumps(play, ensure_ascii=False))
        pg.screenshot(path=SHOTS + '/m32_goshiwon_play.png')
        print('[shot] m32_goshiwon_play.png')
        report['play_shot'] = play
        # 클로즈업 보조컷 (로비 체크인 순간)
        pg.evaluate("() => { const v = window.__HA_VIEW3D__; v.centerOnTile(7.2, 12.1); const cur = v.debug().ppu; if (cur < 46) v.zoomStep(cur / 46); }")
        pg.wait_for_timeout(900)
        pg.screenshot(path=TMP + '/m32_play_closeup.png')

        # ④ 성능/에러
        d_end = dbg(pg)
        print('[fps]', d_end['fps'], 'frameCount', d_end['frameCount'], 'errs', len(errs), errs[:3])
        assert_true(d_end['mode'] == '3d-iso' and bool(re.match(r'M3\.\d+$', str(d_end['build']))), d_end)
        assert_true(len(errs) == 0, errs[:3])
        report['perf'] = {'fps': d_end['fps'], 'frameCount': d_end['frameCount'], 'console_errors': len(errs)}
        b.close()
    srv.shutdown()
    with open(os.path.join(DATA, 'm32_qa_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print('[m32_qa] ALL PASS')


if __name__ == '__main__':
    main()
