#!/usr/bin/env python3
"""M3.9 QA — 호텔 복도 시스템 · 원터치 복도/방 확장 · 문 자동 연결.

검증 항목
 A. 390×844 (WebGL 완전 차단 헤드리스 Chromium)
   A1  부팅 BUILD=M3.9 · 진단 모달 정직 표기
   A2  새 고시원 스타터: 로비 ↔ 중앙 복도 ↔ 고시원 1★/2★ (4구역 valid · 카펫 복도 · 문 4개) · 첫 손님 체크인
   A3  구역 탭: 🚪 복도 카드(+ '이동 +20%') · 복도 빠른 바 3버튼
   A4  복도 구역 브러시(잔디→카펫 자동 · 유료 pf) → 문 없음 invalid → 점검 패널/컨텍스트 바 '🚪 문 자동 달기' → 문 (13,5) → valid
   A5  원터치 '복도 1줄 놓기' 드래그(5×2 · 바닥+외벽+문 자동) → 복도 valid · 로비↔복도 문 (10,12)
   A6  원터치 '복도 옆 방 붙이기'(3×3 객실+문 자동+간이 매트) → 문 (14,10) · 시공 후 valid
   A7  복도 이동 속도 +20%(직원·손님 실측) · 복도 우선 길찾기(객실 지름길 대신 복도)
   A8  유료 지불분 100% 환급 불변식(복도 1줄+옆 방 전부 철거 → 잔액 원복 · capex==refunds)
   A9  저장/리로드 후 복도·문 유지
 B. 384×369
   B1  구역 탭 11카드 2행 · 빠른 바 · 가로 스크롤 0 · 독 화면 안 · 캔버스 높이
   B2  실시간 12초 라벨·말풍선 겹침 0 (스타터)
   B3  복도 확장 후에도 라벨 겹침 0
스크린샷: screenshots/m39_goshiwon_corridor.png · screenshots/m39_expanded_corridor.png
출력: data/m39_corridor_report.json
"""
import os
import sys
import re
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
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
PROJ = Path('/workspace/hotel-architect-project')
SHOTS = str(PROJ / 'screenshots')
DATA = str(PROJ / 'data')
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD_RE = re.compile(r'M\d+\.\d+')


def build_ver(b):
    m = re.match(r'M(\d+)\.(\d+)', str(b or ''))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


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


def close_modal(pg):
    if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
        jsclick(pg, '#modalClose')
        pg.wait_for_timeout(200)


def close_inspect(pg):
    pg.evaluate("() => { const b = document.getElementById('inspectClose'); if (b) b.click(); }")
    pg.wait_for_timeout(120)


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
    pg.wait_for_timeout(220)


def click_tile(pg, t):
    x, y = tile_xy(pg, *t)
    pg.mouse.click(x, y)
    pg.wait_for_timeout(280)


def fit(pg, tx, ty, tp=26):
    pg.evaluate(
        "([tx,ty,tp]) => { const v=window.__HA_VIEW3D__; if (!v) return; v.centerOnTile(tx,ty);"
        " const d=v.debug(); if (d.ppu > 1) v.zoomStep(d.ppu / tp); }",
        [tx, ty, tp])
    pg.wait_for_timeout(520)


def overlaps(a, b, eps=0.51):
    return not (a['x1'] <= b['x0'] + eps or a['x0'] >= b['x1'] - eps or a['y1'] <= b['y0'] + eps or a['y0'] >= b['y1'] - eps)


def main():
    os.makedirs(SHOTS, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # =====================================================================
        # A. 390×844
        # =====================================================================
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:600]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1600)
        enter_play(pg)

        # ---------- A1 부팅 · 진단 ----------
        d0 = pg.evaluate("() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__; return { mode: d.mode, build: d.build, imgLoaded: d.imgLoaded, imgFailed: d.imgFailed, atlases: d.atlases, frames: d.frames, diagBuild: g.build }; }")
        print('[boot]', json.dumps(d0, ensure_ascii=False))
        assert_true(d0['mode'] == '3d-iso' and BUILD_RE.match(d0['build']) and build_ver(d0['build']) >= (4, 0) and BUILD_RE.match(d0['diagBuild']), d0)  # M4.1: 버전 단언 유연화
        assert_true(d0['imgLoaded'] == d0['atlases'] == 7 and d0['imgFailed'] == 0 and d0['frames'] == 1665, d0)
        diag = pg.evaluate("() => { window.__HA_DIAG_OPEN__(); const t = document.getElementById('haDiagText').textContent; const h = document.querySelector('#haDiagModal h3').textContent; document.getElementById('haDiagClose').click(); return { t: t.slice(0, 400), h }; }")
        assert_true(re.search(r'BUILD=M\d+\.\d+', diag['t']) is not None and '3D 모델 기반 2.5D 아이소메트릭' in diag['t'] and BUILD_RE.search(diag['h']) is not None, diag)
        report['boot'] = d0

        # ---------- A2 새 고시원 스타터 (로비 ↔ 중앙 복도 ↔ 고시원 1★/2★) ----------
        st = pg.evaluate("""() => {
          __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.saveState(true);
          const G = __HA.G;
          const zs = G.zones.map(z => ({ id: z.id, type: z.type, name: z.name, r: [z.x1, z.y1, z.x2, z.y2], status: z.status, rc: z.reasonCodes.slice() }));
          const cz = G.zones.find(z => z.type === 'corridor');
          let carpet = 0, czCells = 0;
          if (cz) for (const c of cz.cells) { czCells++; if (G.tiles[c[1]][c[0]].floor === 'carpet') carpet++; }
          const doors = [];
          for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push(x + ',' + y);
          const beds = G.instances.filter(i => i.itemId === 'bed_001');
          const med = window.__HA_M39__;
          return { zones: zs, doors, carpet, czCells, beds: beds.map(b => ({ x: b.x, y: b.y, s: b.state, zone: (__HA.zoneAt(b.x, b.y) || {}).name })),
                   staff: G.staff.map(s => s.role), inst: G.instances.length, cash: G.cash, tutDone: G.tutDone,
                   tutSpot: window.__HA_M32__ ? window.__HA_M32__.rec : null,
                   corridors: med ? med.corridorZones() : null, speedC: med ? med.speedAt(7, 8) : null, speedL: med ? med.speedAt(7, 12) : null,
                   wall77: G.tiles[7][7].wall, floorExtra: G.tiles[13][13].floor };
        }""")
        print('[starter]', json.dumps(st, ensure_ascii=False))
        assert_true(len(st['zones']) == 4, st['zones'])
        zc = [z for z in st['zones'] if z['type'] == 'corridor']
        assert_true(len(zc) == 1 and zc[0]['r'] == [2, 8, 12, 9] and zc[0]['name'] == '중앙 복도' and zc[0]['status'] == 'valid', zc)
        lob = [z for z in st['zones'] if z['type'] == 'lobby']
        assert_true(len(lob) == 1 and lob[0]['r'] == [6, 11, 9, 13] and lob[0]['status'] == 'valid', lob)
        rooms = sorted([z for z in st['zones'] if z['type'] == 'room'], key=lambda z: z['r'][0])
        assert_true(len(rooms) == 2 and rooms[0]['r'] == [2, 4, 4, 6] and rooms[1]['r'] == [10, 4, 12, 6], rooms)
        assert_true(all(z['status'] == 'valid' for z in st['zones']), st['zones'])
        assert_true(st['carpet'] == st['czCells'] == 22, (st['carpet'], st['czCells']))
        assert_true(sorted(st['doors']) == sorted(['7,14', '7,10', '3,7', '11,7']), st['doors'])
        assert_true(st['inst'] == 6 and st['staff'] == ['reception', 'cleaner', 'builder'] and st['cash'] == 3000, st)
        assert_true(st['speedC'] == 1.2 and st['speedL'] == 1, (st['speedC'], st['speedL']))
        assert_true(st['wall77'] is True, '빛나는 자리(6..8,4..6) 문 자리 (7,7)은 아직 벽')
        assert_true(st['tutSpot'] and st['tutSpot']['x1'] == 6 and st['tutSpot']['y1'] == 4 and st['tutSpot']['y2'] == 6, st['tutSpot'])
        report['starter'] = st

        # 첫 손님 체크인 (새 동선으로 정상 영업)
        first = pg.evaluate("""() => { const G = __HA.G; let i = 0; const t0 = G.gameTime;
          for (; i < 200 && (G.stats.checkins || 0) < 1; i++) __HA.simulateSeconds(0.25);
          return { checkins: G.stats.checkins, rev: G.daily.rev.room || 0, elapsed: Math.round((G.gameTime - t0) * 10) / 10 }; }""")
        print('[first guest]', json.dumps(first, ensure_ascii=False))
        assert_true(first['checkins'] >= 1 and first['rev'] > 0 and first['elapsed'] <= 30, first)
        report['firstGuest'] = first

        # 스크린샷: 새 고시원 스타터(복도)
        pg.evaluate("() => { const G = __HA.G; G.spawnT = 99; }")
        pg.evaluate("() => { window.__HA_VIEW3D__.centerCamera(); }")
        pg.wait_for_timeout(2600)   # 토스트 사라지길
        pg.evaluate("() => { const el = document.getElementById('toast'); if (el) el.classList.remove('show'); }")
        pg.wait_for_timeout(200)
        pg.screenshot(path=f'{SHOTS}/m39_goshiwon_corridor.png')

        # ---------- A3 구역 탭: 🚪 복도 카드 + 복도 빠른 바 ----------
        jsclick(pg, '.mode-btn[data-mode="zone"]')
        pg.wait_for_timeout(400)
        ztab = pg.evaluate("""() => {
          const cards = [...document.querySelectorAll('#toolStrip .tool-card')];
          const cz = cards.find(c => c.dataset.tool === 'zone:corridor');
          const qb = document.getElementById('m39Quick');
          return { n: cards.length, hasCorridor: !!cz, czTxt: cz ? cz.innerText.replace(/\\n/g, ' | ') : '',
                   quickHidden: qb.hidden, qbtns: [...qb.querySelectorAll('button')].map(x => ({ k: x.dataset.m39q, t: x.innerText.replace(/\\n/g, ' | '), act: x.classList.contains('active') })),
                   cardNames: cards.map(c => c.dataset.tool) }; }""")
        print('[zone tab]', json.dumps(ztab, ensure_ascii=False))
        assert_true(ztab['hasCorridor'] and '복도' in ztab['czTxt'] and '이동 +20%' in ztab['czTxt'], ztab['czTxt'])
        assert_true(ztab['quickHidden'] is False and len(ztab['qbtns']) == 3, ztab['qbtns'])
        assert_true([q['k'] for q in ztab['qbtns']] == ['qline', 'qroom', 'doors'], ztab['qbtns'])
        assert_true('복도 1줄' in ztab['qbtns'][0]['t'] and '복도 옆 방' in ztab['qbtns'][1]['t'] and '문 자동 달기' in ztab['qbtns'][2]['t'], ztab['qbtns'])
        report['zoneTab'] = ztab

        # ---------- A4 복도 구역 브러시 → 카펫 자동 · 문 자동 달기(점검 패널/컨텍스트 바) ----------
        jsclick(pg, '#toolStrip .tool-card[data-tool="zone:corridor"]')
        pg.wait_for_timeout(200)
        assert_true(pg.evaluate("() => window.__HA_M39__.tool()") == 'zone:corridor', 'corridor tool selected')
        close_inspect(pg)
        fit(pg, 14, 5, 26)
        cash_before = pg.evaluate("() => Math.round(__HA.G.cash)")
        drag_tiles(pg, (14, 4), (15, 6))
        brush = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.filter(z => z.type === 'corridor').map(z => ({ id: z.id, n: z.name, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice() }));
          let carpetPf = 0; for (let y = 4; y <= 6; y++) for (let x = 14; x <= 15; x++) { const t = G.tiles[y][x]; if (t.floor === 'carpet' && t.pf) carpetPf++; }
          const nz = G.zones.find(z => z.type === 'corridor' && z.x1 === 14);
          const q = nz ? window.__HA_M39__.doorQuote(nz.id) : null;
          return { corridors: z, cash: Math.round(G.cash), carpetPf, quote: q ? { spots: q.spots.map(s => ({ x: s.x, y: s.y, zn: s.zoneName, cost: s.cost, refund: s.wallPaidRefund })), cost: q.cost } : null }; }""")
        print('[A4 brush]', json.dumps(brush, ensure_ascii=False), 'cash before', cash_before)
        bz = [z for z in brush['corridors'] if z['r'] == [14, 4, 15, 6]]
        assert_true(len(bz) == 1 and bz[0]['st'] == 'invalid' and bz[0]['rc'] == ['no_door'], bz)
        assert_true(brush['carpetPf'] == 6 and brush['cash'] == cash_before - 150, (brush['carpetPf'], brush['cash'], cash_before))
        assert_true(brush['quote'] and len(brush['quote']['spots']) == 1 and brush['quote']['spots'][0]['x'] == 13 and brush['quote']['spots'][0]['y'] == 5 and brush['quote']['cost'] == 35, brush['quote'])

        # build(선택) 모드에서 복도 구역 탭 → 점검 패널 + 컨텍스트 바 '문 자동 달기'
        jsclick(pg, '.mode-btn[data-mode="build"]')
        pg.wait_for_timeout(400)
        fit(pg, 14, 5, 30)
        click_tile(pg, (14, 5))
        insp = pg.evaluate("""() => ({ body: document.getElementById('inspectBody').innerHTML, hasBtn: !!document.querySelector('#inspectBody [data-m39doors]'),
          btnTxt: (document.querySelector('#inspectBody [data-m39doors]') || {}).textContent || '', ctxHtml: document.getElementById('m34CtxBar').innerHTML, ctxHidden: document.getElementById('m34CtxBar').hidden })""")
        assert_true('🚪 복도 — 이동 속도 +20%' in insp['body'] and '문 자동 달기' in insp['body'], insp['body'][:400])
        assert_true(insp['hasBtn'] and '1곳' in insp['btnTxt'] and '35원' in insp['btnTxt'], insp['btnTxt'])
        assert_true(insp['ctxHidden'] is False and 'data-m39doors' in insp['ctxHtml'] and '문 자동 달기' in insp['ctxHtml'], insp['ctxHtml'][:200])
        # 컨텍스트 바 버튼으로 문 자동 달기
        c0 = pg.evaluate("() => Math.round(__HA.G.cash)")
        jsclick(pg, '#m34CtxBar [data-m39doors]')
        pg.wait_for_timeout(350)
        door1 = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'corridor' && z.x1 === 14);
          return { door: G.tiles[5][13].door, wall: G.tiles[5][13].wall, pd: !!G.tiles[5][13].pd, st: z ? z.status : null, rc: z ? z.reasonCodes.slice() : null,
                   rm2: (G.zones.find(z => z.type === 'room' && z.x1 === 10) || {}).status, cash: Math.round(G.cash), toast: document.getElementById('toast').textContent }; }""")
        print('[A4 door]', json.dumps(door1, ensure_ascii=False))
        assert_true(door1['door'] is True and door1['st'] == 'valid' and door1['rm2'] == 'valid' and door1['cash'] == c0 - 35, door1)
        assert_true('문 자동' in door1['toast'], door1['toast'])
        report['brushAndDoor'] = {'brush': brush, 'inspectorBtn': insp['btnTxt'], 'afterDoor': door1}
        close_inspect(pg)

        # ---------- A5 원터치 '복도 1줄 놓기' (드래그 5×2) ----------
        jsclick(pg, '.mode-btn[data-mode="zone"]')
        pg.wait_for_timeout(350)
        jsclick(pg, '#m39Quick [data-m39q="qline"]')
        pg.wait_for_timeout(250)
        tl = pg.evaluate("() => ({ tool: window.__HA_M39__.tool(), act: document.querySelector('#m39Quick [data-m39q=\"qline\"]').classList.contains('active') })")
        assert_true(tl['tool'] == 'm39:corridorline' and tl['act'], tl)
        close_inspect(pg)
        fit(pg, 13, 11, 26)
        c0 = pg.evaluate("() => Math.round(__HA.G.cash)")
        drag_tiles(pg, (11, 11), (15, 11))
        line = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'corridor' && z.x1 === 11);
          let carpet = 0; for (let y = 11; y <= 12; y++) for (let x = 11; x <= 15; x++) if (G.tiles[y][x].floor === 'carpet' && G.tiles[y][x].pf) carpet++;
          const walls = []; for (let y = 10; y <= 13; y++) for (let x = 10; x <= 16; x++) { if (x >= 11 && x <= 15 && y >= 11 && y <= 12) continue; if (G.tiles[y][x].wall) walls.push(x + ',' + y); }
          return { zone: z ? { id: z.id, n: z.name, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice() } : null, carpet,
                   door1012: G.tiles[12][10].door, door1011: G.tiles[11][10].door, wall1011: G.tiles[11][10].wall, wall1410: G.tiles[10][14].wall && !!G.tiles[10][14].pw,
                   cash: Math.round(G.cash), toast: document.getElementById('toast').textContent }; }""")
        print('[A5 line]', json.dumps(line, ensure_ascii=False), 'cash before', c0)
        assert_true(line['zone'] and line['zone']['r'] == [11, 11, 15, 12] and line['zone']['st'] == 'valid', line['zone'])
        assert_true(line['carpet'] == 10 and line['door1012'] is True and line['door1011'] is False and line['wall1011'] is True, line)
        assert_true(line['cash'] == c0 - 505, (line['cash'], c0))  # 카펫 10×25 + 외벽 11×20 + 자동 문 35
        report['corridorLine'] = {'zone': line['zone'], 'carpet': line['carpet'], 'door': [10, 12], 'spend': c0 - line['cash']}
        close_inspect(pg)

        # ---------- A6 원터치 '복도 옆 방 붙이기' (3×3 + 문 자동) ----------
        jsclick(pg, '#m39Quick [data-m39q="qroom"]')
        pg.wait_for_timeout(250)
        assert_true(pg.evaluate("() => window.__HA_M39__.tool()") == 'm39:roomnext', 'roomnext tool')
        q6 = pg.evaluate("() => { const q = window.__HA_M39__.roomNextQuote(15, 10); return { ok: q.ok, x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, door: q.door, cost: q.cost, refund: q.doorRefund, side: q.side, cid: q.corridorId, cname: q.corridorName }; }")
        print('[A6 quote]', json.dumps(q6, ensure_ascii=False))
        assert_true(q6['ok'] and (q6['x1'], q6['y1'], q6['x2'], q6['y2']) == (14, 7, 16, 9) and q6['door'] == {'x': 14, 'y': 10}, q6)
        # 비용: 목재 바닥 9×15 + 새 벽 6칸×20(위쪽 2칸은 A4 복도 구역과 맞닿아 벽 생략) + 문 35 − 벽 환급 20 + 간이 매트 67 = 337
        assert_true(q6['cid'] == line['zone']['id'] and q6['cost'] == 337 and q6['refund'] == 20 and q6['side'] == 'up', q6)
        fit(pg, 14, 8, 26)
        c0 = pg.evaluate("() => Math.round(__HA.G.cash)")
        click_tile(pg, (15, 10))
        rm = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'room' && z.x1 === 14);
          const beds = G.instances.filter(i => i.itemId === 'bed_001').map(b => ({ x: b.x, y: b.y, rot: b.rot, st: b.state, cost: b.paidCost }));
          return { zone: z ? { id: z.id, n: z.name, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice() } : null,
                   door1410: G.tiles[10][14].door, door1410pd: !!G.tiles[10][14].pd, beds, cash: Math.round(G.cash), toast: document.getElementById('toast').textContent }; }""")
        print('[A6 room]', json.dumps(rm, ensure_ascii=False), 'cash before', c0)
        assert_true(rm['zone'] and rm['zone']['r'] == [14, 7, 16, 9], rm['zone'])
        assert_true(rm['door1410'] is True and rm['door1410pd'] is True, rm)
        assert_true(rm['cash'] == c0 - 337, (rm['cash'], c0))
        nb = [x for x in rm['beds'] if x['x'] == 14 and x['y'] == 8]
        assert_true(len(nb) == 1 and nb[0]['rot'] == 1 and nb[0]['st'] == 'pending_build' and nb[0]['cost'] == 67, nb)
        close_inspect(pg)
        built = pg.evaluate("""() => { const G = __HA.G; for (let i = 0; i < 60; i++) { __HA.simulateSeconds(0.25); const z = G.zones.find(z => z.type === 'room' && z.x1 === 14); if (z && z.status === 'valid') break; }
          const z = G.zones.find(z => z.type === 'room' && z.x1 === 14); const b = G.instances.find(i => i.itemId === 'bed_001' && i.x === 14 && i.y === 8);
          return { st: z.status, rc: z.reasonCodes.slice(), bed: b.state, corridor: G.zones.filter(z => z.type === 'corridor').map(z => z.status) }; }""")
        print('[A6 built]', json.dumps(built, ensure_ascii=False))
        assert_true(built['st'] == 'valid' and built['bed'] == 'ready', built)
        assert_true(all(x == 'valid' for x in built['corridor']), built)
        report['roomNext'] = {'quote': q6, 'zone': rm['zone'], 'bed': nb[0], 'built': built}

        # 스크린샷: 확장된 복도(5×2 + 옆 방 + 브러시 복도)
        close_modal(pg)   # 3번째 객실 완성 → 1단계 목표 달성 모달이 뜸
        pg.evaluate("() => { const G = __HA.G; G.spawnT = 99; window.__HA_VIEW3D__.centerOnTile(11.5, 10); }")
        for _ in range(6):
            cur = pg.evaluate("() => window.__HA_VIEW3D__.debug().ppu")
            if abs(cur - 22) <= 1.2:
                break
            pg.evaluate("(c) => { if (c > 1) window.__HA_VIEW3D__.zoomStep(c / 22); }", cur)
            pg.wait_for_timeout(320)
        pg.wait_for_timeout(500)
        print('[shot] ppu', pg.evaluate("() => window.__HA_VIEW3D__.debug().ppu"))
        pg.evaluate("() => { const el = document.getElementById('toast'); if (el) el.classList.remove('show'); }")
        pg.wait_for_timeout(150)
        pg.screenshot(path=f'{SHOTS}/m39_expanded_corridor.png')

        # ---------- A7 이동 속도 +20% 실측 · 복도 우선 길찾기 ----------
        spd = pg.evaluate("""() => {
          __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 3000;
          const room1 = G.zones.find(z => z.type === 'room' && z.x1 === 2);
          const bed = G.instances.find(i => i.itemId === 'bed_001' && i.x >= 2 && i.x <= 4 && i.y >= 4 && i.y <= 6);
          bed.state = 'dirty';
          const s = G.staff.find(x => x.role === 'cleaner');
          __HA.enqueueJob('clean', bed.uid, room1.id, {});
          const inC = [], outC = [];
          for (let i = 0; i < 600; i++) {
            const px = s.x, py = s.y;
            __HA.simulate(0.05);
            const d = Math.hypot(s.x - px, s.y - py);
            if (d > 0.02) {
              const sp = d / 0.05;
              if (window.__HA_M39__.corridorAt(Math.round(px), Math.round(py))) inC.push(sp); else outC.push(sp);
            }
            if (bed.state === 'ready') break;
          }
          const avg = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0;
          return { nC: inC.length, nO: outC.length, avgC: +avg(inC).toFixed(3), avgO: +avg(outC).toFixed(3), bedState: bed.state, ratio: +(avg(inC) / Math.max(0.001, avg(outC))).toFixed(3) };
        }""")
        print('[A7 staff speed]', json.dumps(spd, ensure_ascii=False))
        assert_true(spd['nC'] >= 8 and spd['nO'] >= 3, spd)
        # 한 틱 이동량은 타일 경계에서 남는 거리가 버려져 이론값(3.36 / 2.8)보다 조금씩 낮게 측정됨 → 비율(≈1.2)과 구간으로 확인
        assert_true(3.15 <= spd['avgC'] <= 3.37 and 2.55 <= spd['avgO'] <= 2.81, spd)
        assert_true(abs(spd['ratio'] - 1.2) < 0.06 and spd['bedState'] == 'ready', spd)

        gspd = pg.evaluate("""() => {
          __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true;
          const inC = [], outC = [];
          const prev = {};
          let stats0 = null;
          for (let i = 0; i < 1400; i++) {
            __HA.simulate(0.05);
            for (const g of G.guests) {
              const p = prev[g.id] || { x: g.x, y: g.y };
              const d = Math.hypot(g.x - p.x, g.y - p.y);
              if (d > 0.02) { const sp = d / 0.05; if (window.__HA_M39__.corridorAt(Math.round(p.x), Math.round(p.y))) inC.push(sp); else outC.push(sp); }
              prev[g.id] = { x: g.x, y: g.y };
            }
            if (inC.length >= 25 && outC.length >= 25) break;
          }
          const avg = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0;
          const st = window.__HA_M39__.stats();
          return { nC: inC.length, nO: outC.length, avgC: +avg(inC).toFixed(3), avgO: +avg(outC).toFixed(3), ratio: +(avg(inC) / Math.max(0.001, avg(outC))).toFixed(3), guestBuff: st.guestBuff, staffBuff: st.staffBuff, checkins: G.stats.checkins };
        }""")
        print('[A7 guest speed]', json.dumps(gspd, ensure_ascii=False))
        assert_true(gspd['nC'] >= 25 and gspd['nO'] >= 25, gspd)
        assert_true(gspd['avgC'] >= 2.4 and gspd['avgC'] <= 2.8, gspd)
        assert_true(gspd['ratio'] >= 1.12 and gspd['guestBuff'] > 0, gspd)

        pref = pg.evaluate("""() => {
          __HA.newEmptyGame(); const G = __HA.G; G.cash = 99999;
          const rz = __HA.paintZone('room', 2, 6, 4, 8);
          const p0 = __HA.bfsPath(3, 5, 3, 9, null);
          const cz = __HA.paintZone('corridor', 5, 6, 8, 8);
          const p1 = __HA.bfsPath(3, 5, 3, 9, null);
          const p2 = __HA.bfsPath(3, 5, 3, 9, { isGuest: true, zoneId: 'z_none' });
          const k = p => (p || []).map(c => c.x + ',' + c.y);
          return { roomZone: !!rz, corridorZone: !!cz, p0: k(p0), p1: k(p1), p2: k(p2) };
        }""")
        print('[A7 path]', json.dumps(pref, ensure_ascii=False))
        assert_true(pref['p0'] == ['3,6', '3,7', '3,8', '3,9'], pref['p0'])
        assert_true(len(pref['p1']) == 8 and '3,7' not in pref['p1'] and '5,6' in pref['p1'] and '5,7' in pref['p1'] and '5,8' in pref['p1'], pref['p1'])
        assert_true(len(pref['p2']) == 8 and '3,7' not in pref['p2'] and '5,7' in pref['p2'], pref['p2'])
        report['speed'] = {'staff': spd, 'guest': gspd}
        report['pathPreference'] = pref

        # ---------- A8 유료 지불분 100% 환급 불변식 ----------
        ref = pg.evaluate("""() => {
          __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 5000;
          const c0 = G.cash, cap0 = G.daily.capex || 0, ref0 = G.daily.refunds || 0;
          const r1 = window.__HA_M39__.placeCorridorLine(11, 11, 15, 11, true);
          const c1 = G.cash;
          const r2 = window.__HA_M39__.placeRoomNext(15, 10);
          const c2 = G.cash;
          const zLine = r1.zone.id, zRoom = r2.zone.id;
          // ① 옆 방: 가구(침대) → 바닥/벽/문 → 구역
          __HA.demolishInstance(__HA.instByUid(r2.inst.uid));
          for (let y = 6; y <= 10; y++) for (let x = 13; x <= 17; x++) __HA.demolishTile(x, y);
          __HA.eraseZone(zRoom);
          // ② 복도 1줄: 내부 + 둘레 + 문 → 구역
          for (let y = 10; y <= 13; y++) for (let x = 10; x <= 16; x++) __HA.demolishTile(x, y);
          __HA.eraseZone(zLine);
          // ③ A4 브러시 복도는 이 게임에 없음 (새 게임)
          return { c0: c0, c1: c1, c2: c2, cEnd: G.cash, spendLine: c0 - c1, spendRoom: c1 - c2,
                   capex: (G.daily.capex || 0) - cap0, refund: (G.daily.refunds || 0) - ref0,
                   zones: G.zones.map(z => z.type), jobs: G.jobs.length, inst: G.instances.filter(i => !i.split) };
        }""")
        print('[A8 refund]', json.dumps({k: ref[k] for k in ('c0', 'c1', 'c2', 'cEnd', 'spendLine', 'spendRoom', 'capex', 'refund', 'zones')}, ensure_ascii=False))
        assert_true(ref['cEnd'] == ref['c0'], ref)
        assert_true(ref['capex'] == ref['refund'] and ref['capex'] > 0, ref)
        assert_true('corridor' in ref['zones'] and ref['zones'].count('corridor') == 1, ref['zones'])  # 스타터 중앙 복도만 남음
        report['refundInvariant'] = {k: ref[k] for k in ('c0', 'c1', 'c2', 'cEnd', 'spendLine', 'spendRoom', 'capex', 'refund', 'zones')}

        # ---------- A9 저장/리로드 유지 ----------
        pg.evaluate("""() => { __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 60000;
          window.__HA_M39__.placeCorridorLine(11, 11, 15, 11, true); window.__HA_M39__.placeRoomNext(15, 10);
          __HA.saveState(true); window.__M39_SAVED_CASH__ = Math.round(G.cash); }""")
        saved = pg.evaluate("() => ({ cash: window.__M39_SAVED_CASH__, zones: __HA.G.zones.map(z => ({ t: z.type, r: [z.x1, z.y1, z.x2, z.y2], st: z.status })) })")
        pg.wait_for_timeout(300)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        enter_play(pg)
        reloaded = pg.evaluate("""() => { const G = __HA.G;
          return { cash: Math.round(G.cash), zones: G.zones.map(z => ({ t: z.type, n: z.name, r: [z.x1, z.y1, z.x2, z.y2], st: z.status })),
          door1012: G.tiles[12][10].door, door1410: G.tiles[10][14].door, corridors: window.__HA_M39__.corridorZones().length,
          bed: (G.instances.find(i => i.itemId === 'bed_001' && i.x === 14 && i.y === 8) || {}).state }; }""")
        print('[A9 reload]', json.dumps({'savedCash': saved['cash'], 'reloadCash': reloaded['cash'], 'corridors': reloaded['corridors'], 'zones': [z['t'] for z in reloaded['zones']]}, ensure_ascii=False))
        assert_true(reloaded['corridors'] == 2, reloaded)
        assert_true(reloaded['door1012'] is True and reloaded['door1410'] is True, reloaded)
        assert_true(abs(reloaded['cash'] - saved['cash']) <= 2, (reloaded['cash'], saved['cash']))   # 시공 중 저장 → 재청구 없음
        assert_true(reloaded['bed'] == 'pending_build', reloaded)
        after = pg.evaluate("""() => { const G = __HA.G; __HA.simulateSeconds(14);
          return { zones: G.zones.map(z => ({ t: z.type, n: z.name, st: z.status })),
                   bed: (G.instances.find(i => i.itemId === 'bed_001' && i.x === 14 && i.y === 8) || {}).state }; }""")
        print('[A9 after build]', json.dumps(after, ensure_ascii=False))
        assert_true(after['bed'] == 'ready' and all(z['st'] == 'valid' for z in after['zones']), after)
        report['reload'] = {'savedCash': saved['cash'], 'reloadCash': reloaded['cash'], 'corridors': reloaded['corridors'], 'zones': [z['t'] for z in reloaded['zones']], 'afterBuild': after}

        report['errors390'] = errs
        assert_true(len(errs) == 0, errs)
        ctx.close()

        # =====================================================================
        # B. 384×369
        # =====================================================================
        ctx2 = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2.8125, locale="ko-KR")
        pg2 = ctx2.new_page()
        errs2 = []
        pg2.on('console', lambda m: errs2.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: errs2.append('pageerror:' + str(e)[:600]))
        pg2.goto(URL, wait_until='load')
        pg2.wait_for_timeout(1600)
        enter_play(pg2)
        pg2.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.G.cash = 50000; __HA.saveState(true); }")
        pg2.wait_for_timeout(250)
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg2, '#modalClose')
            pg2.wait_for_timeout(150)

        jsclick(pg2, '.mode-btn[data-mode="zone"]')
        pg2.wait_for_timeout(400)
        z384 = pg2.evaluate("""() => {
          const strip = document.getElementById('toolStrip'); const cards = [...strip.querySelectorAll('.tool-card')];
          const rows = new Set(cards.map(c => Math.round(c.getBoundingClientRect().top)));
          const vp = document.getElementById('viewport').getBoundingClientRect();
          const qb = document.getElementById('m39Quick');
          return { cards: cards.length, rows: rows.size, cols: getComputedStyle(strip).gridTemplateColumns.split(' ').length,
                   viewH: Math.round(vp.height), docW: document.documentElement.scrollWidth, vw: innerWidth,
                   dockBottom: Math.round(document.querySelector('.dock').getBoundingClientRect().bottom),
                   quickHidden: qb.hidden, qbtns: qb.querySelectorAll('button').length, hasCorridor: cards.some(c => c.dataset.tool === 'zone:corridor') };
        }""")
        print('[B1 384 zone tab]', json.dumps(z384, ensure_ascii=False))
        assert_true(z384['cards'] == 11 and z384['rows'] == 2 and z384['hasCorridor'], z384)
        assert_true(z384['docW'] <= 384 and z384['dockBottom'] <= 369 + 1 and z384['viewH'] >= 150, z384)
        assert_true(z384['quickHidden'] is False and z384['qbtns'] == 3, z384)
        report['viewport384ZoneTab'] = z384

        # B2 실시간 라벨·말풍선 겹침 0 (스타터)
        jsclick(pg2, '.mode-btn[data-mode="build"]')
        pg2.wait_for_timeout(300)
        jsclick(pg2, '#toolStrip .tool-card[data-tool="pan"]')
        pg2.evaluate("() => { const v = window.__HA_VIEW3D__; if (v) v.centerCamera(); }")
        pg2.wait_for_timeout(300)

        def sample(pg, secs):
            worst = {'pairOverlaps': [], 'outOfSafe': [], 'obstacleHits': [], 'maxBubbles': 0, 'overlapsFlag': 0, 'maxDrops': 0, 'frames': 0, 'labelsMax': 0}
            t_start = time.time()
            while time.time() - t_start < secs:
                pg.wait_for_timeout(260)
                pg.evaluate("() => { __HA.simulateSeconds(1.2); }")
                pg.wait_for_timeout(160)
                d = pg.evaluate("() => { const d = __HA_DEBUG__(); return { labels: d.labels, bubbles: d.bubbles, labelDrops: d.labelDrops, labelOverlaps: d.labelOverlaps, safeRight: d.safeRight, obstacles: d.obstacles, viewW: d.viewW, viewH: d.viewH }; }")
                worst['frames'] += 1
                worst['labelsMax'] = max(worst['labelsMax'], len(d['labels']))
                worst['maxBubbles'] = max(worst['maxBubbles'], len(d['bubbles']))
                worst['maxDrops'] = max(worst['maxDrops'], d['labelDrops'])
                worst['overlapsFlag'] = max(worst['overlapsFlag'], d['labelOverlaps'])
                labels = d['labels']
                for i in range(len(labels)):
                    for j in range(i + 1, len(labels)):
                        if overlaps(labels[i], labels[j]):
                            worst['pairOverlaps'].append([labels[i], labels[j]])
                for l in labels:
                    if l['x0'] < 6 - 0.6 or l['x1'] > d['viewW'] - 6 + 0.6 or l['y0'] < 6 - 0.6 or l['y1'] > d['viewH'] - 6 + 0.6:
                        worst['outOfSafe'].append([l['text'], d['viewW'], d['viewH']])
                    if l['x1'] > d['safeRight'] + 0.6:
                        worst['outOfSafe'].append(['sideTools', l['text'], d['safeRight']])
                    for o in d['obstacles']:
                        if not (l['x1'] <= o['x0'] + 0.5 or l['x0'] >= o['x1'] - 0.5 or l['y1'] <= o['y0'] + 0.5 or l['y0'] >= o['y1'] - 0.5):
                            worst['obstacleHits'].append([l['text'], o])
            return worst

        w1 = sample(pg2, 12)
        print('[B2 384 starter labels]', json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in w1.items()}, ensure_ascii=False))
        assert_true(w1['frames'] >= 15, w1)
        assert_true(len(w1['pairOverlaps']) == 0, str(w1['pairOverlaps'][:2])[:400])
        assert_true(len(w1['outOfSafe']) == 0, str(w1['outOfSafe'][:3])[:400])
        assert_true(len(w1['obstacleHits']) == 0, str(w1['obstacleHits'][:3])[:400])
        assert_true(w1['overlapsFlag'] == 0 and w1['maxBubbles'] <= 2, w1)
        report['labels384Starter'] = {k: (len(v) if isinstance(v, list) else v) for k, v in w1.items()}

        # B3 복도 확장 후 라벨 겹침 0
        pg2.evaluate("""() => { const G = __HA.G; G.cash = 50000;
          window.__HA_M39__.placeCorridorLine(11, 11, 15, 11, true); window.__HA_M39__.placeRoomNext(15, 10); __HA.saveState(true); }""")
        pg2.wait_for_timeout(200)
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg2, '#modalClose')
            pg2.wait_for_timeout(120)
        close_inspect(pg2)
        pg2.evaluate("() => { const v = window.__HA_VIEW3D__; if (v) v.centerCamera(); }")
        pg2.wait_for_timeout(300)
        w2 = sample(pg2, 6)
        print('[B3 384 expanded labels]', json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in w2.items()}, ensure_ascii=False))
        assert_true(w2['frames'] >= 8, w2)
        assert_true(len(w2['pairOverlaps']) == 0, str(w2['pairOverlaps'][:2])[:400])
        assert_true(len(w2['outOfSafe']) == 0, str(w2['outOfSafe'][:3])[:400])
        assert_true(len(w2['obstacleHits']) == 0, str(w2['obstacleHits'][:3])[:400])
        assert_true(w2['overlapsFlag'] == 0 and w2['maxBubbles'] <= 2, w2)
        report['labels384Expanded'] = {k: (len(v) if isinstance(v, list) else v) for k, v in w2.items()}
        report['errors384'] = errs2
        assert_true(len(errs2) == 0, errs2)
        ctx2.close()
        b.close()

    report['ok'] = True
    (PROJ / 'data' / 'm39_corridor_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M3.9 CORRIDOR QA — report:', str(PROJ / 'data' / 'm39_corridor_report.json'))


if __name__ == '__main__':
    main()
