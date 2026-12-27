#!/usr/bin/env python3
"""M4.1 QA — 문 자동 설치(Auto-Door) · 문 도구 자동 스냅 · 철거 100% 환급 · 실제 저장값 보존.

검증 항목 (390×844 · WebGL 완전 차단 헤드리스 Chromium)
 A1  부팅 BUILD=M4.1 · 진단 모달 · __HA_M41__ API · 기존 스타터 문 4개 그대로
 A2  ① 구역 지정(사방 벽이 이미 둘러싼 '빛나는 자리') → 클릭 없이 자동 문 (7,7) 1개 · 35원 · 토스트
 A3  ① 직접 구역 + 벽 4면 한 칸씩 그려 닫기 → 마지막 벽에서 자동 문 (15,5) · 유료 벽 20원 환급 → 순 15원
 A4  우선순위 ① 복도 인접 > ② 로비 인접 (backoffice 11..13,11..13 → 복도 쪽 벽 (12,10))
 A5  ② 가구가 막은 벽 → 비어 있는 옆 벽 자동 선택 ((15,5) 막힘 → (16,5))
 A6  중복 방지 · 이미 문 있는 구역은 그대로 · 문 지우고 벽으로 다시 닫으면 다시 자동 문
 A7  자동벽(구역 지정) · 원터치 벽+문 자동 완성(m34AutoWallZone) → 문 1개만 · 잔액 불변식
 A8  안내 토스트 문구 · 3초 쿨다운
 A9  ③ 수동 '문' 도구 — 가구 막힌 칸 탭 → 옆 벽 자동 스냅 (실제 화면 탭) · 막힌 벽 탭도 스냅
 A10 ④ 철거 시 100% 환급 불변식 (잔액 원복 · capex == refunds) — 자동 문 포함 0원 오차
 A11 모든 구역 종류 10종(객실·로비·복도·레스토랑·바·스파·헬스장·수영장·댄스 스테이지·백오피스) 자동 문
 A12 ⑤ 동명님 실제 저장값(36키) 그대로 불러오기 — 5구역 valid · 문 12개 그대로 · 자동 문 0 · 무료 0원 · 저장값 보존
스크린샷: screenshots/m41_auto_door.png
출력: data/m41_autodoor_report.json
"""
import os
import sys
import re
import json
import time
import hashlib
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


def tile_xy(pg, tx, ty):
    return pg.evaluate(
        "([tx,ty]) => { const vp=document.getElementById('viewport').getBoundingClientRect();"
        " const p=window.__HA_VIEW3D__.project(tx+0.5, 0, ty+0.5); return [vp.left+p.x, vp.top+p.y]; }",
        [tx, ty])


def click_tile(pg, t, tries=14):
    # 카메라 보간이 끝나 화면 좌표 ↔ 타일이 정확히 맞을 때까지 기다렸다가 탭
    for _ in range(tries):
        ok = pg.evaluate(
            "([tx,ty]) => { const v=window.__HA_VIEW3D__; const p=v.project(tx+0.5,0,ty+0.5); const b=v.screenToTile(p.x,p.y);"
            " return !!(b && b.x===tx && b.y===ty); }", [t[0], t[1]])
        if ok:
            x, y = tile_xy(pg, *t)
            pg.mouse.click(x, y)
            pg.wait_for_timeout(280)
            return True
        pg.wait_for_timeout(150)
    raise AssertionError('타일 좌표 정렬 실패: ' + str(t))


def fit(pg, tx, ty, tp=26):
    pg.evaluate(
        "([tx,ty,tp]) => { const v=window.__HA_VIEW3D__; if (!v) return; v.centerOnTile(tx,ty);"
        " const d=v.debug(); if (d.ppu > 1) v.zoomStep(d.ppu / tp); }",
        [tx, ty, tp])
    pg.wait_for_timeout(520)


RESET_JS = """(cash) => {
  __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = cash || 5000;
  G.m38ui = { previewed: true };   /* 2.6초 뒤 '다음 목표' 미리보기 토스트가 자동 문 토스트를 덮지 않게 */
  __HA_M41__.bootSnapshot(); __HA_M41__.resetToast();
  let d = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) d++;
  return { cash: G.cash, doors: d, zones: G.zones.length };
}"""

RING_JS = """(rect) => {
  const G = __HA.G; const out = [];
  const x1 = rect.x1, y1 = rect.y1, x2 = rect.x2, y2 = rect.y2;
  for (let x = x1; x <= x2; x++) { out.push([x, y1 - 1]); out.push([x, y2 + 1]); }
  for (let y = y1; y <= y2; y++) { out.push([x1 - 1, y]); out.push([x2 + 1, y]); }
  return out;
}"""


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

        # ---------- A1 부팅 · API ----------
        a1 = pg.evaluate("""() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__;
          return { mode: d.mode, build: d.build, diagBuild: g.build, api: !!window.__HA_M41__,
                   apiKeys: window.__HA_M41__ ? Object.keys(window.__HA_M41__) : [],
                   cooldown: window.__HA_M41__ ? window.__HA_M41__.toastCooldownMs : 0,
                   easy: window.__HA_M40__.isEasy() }; }""")
        print('[A1 boot]', json.dumps(a1, ensure_ascii=False))
        assert_true(a1['mode'] == '3d-iso' and BUILD_RE.match(a1['build']) and build_ver(a1['build']) >= (4, 1) and a1['diagBuild'] == a1['build'], a1)
        diag = pg.evaluate("() => { window.__HA_DIAG_OPEN__(); const t = document.getElementById('haDiagText').textContent; const h = document.querySelector('#haDiagModal h3').textContent; document.getElementById('haDiagClose').click(); return { h, t: t.slice(0, 400), phrase: t.indexOf('3D 모델 기반 2.5D 아이소메트릭') >= 0 }; }")
        assert_true(re.search(r'BUILD=M\d+\.\d+', diag['t']) is not None and diag['phrase'] and re.search(r'M\d+\.\d+', diag['h']) is not None, diag)
        assert_true(a1['api'] and a1['cooldown'] == 3000 and 'zoneInfo' in a1['apiKeys'] and 'snap' in a1['apiKeys'], a1)
        report['A1_boot'] = a1

        # ---------- A2 ① 구역 지정(이미 둘러싸인 빛나는 자리) → 자동 문 ----------
        pg.evaluate(RESET_JS, 5000)
        a2 = pg.evaluate("""() => { const G = __HA.G; const c0 = G.cash, cap0 = G.daily.capex || 0, ref0 = G.daily.refunds || 0;
          const st0 = __HA_M41__.stats();
          const z = __HA.paintZone('room', 6, 4, 8, 6);
          let d = 0, doors = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) { d++; doors.push(x + ',' + y); }
          const t77 = G.tiles[7][7];
          return { z: z ? { id: z.id, st: z.status, rc: z.reasonCodes.slice() } : null,
                   doors: doors, d: d, door77: t77.door, pd77: !!t77.pd, pw77: !!t77.pw, wall77: t77.wall,
                   cashDelta: G.cash - c0, capexDelta: (G.daily.capex || 0) - cap0, refundDelta: (G.daily.refunds || 0) - ref0,
                   stDelta: window.__HA_M41__.stats().autoDoors - st0.autoDoors, last: window.__HA_M41_LAST__ || null,
                   seen: z ? window.__HA_M41__.zoneInfo(z.id) : null, toastNow: document.getElementById('toast').textContent };
        }""")
        print('[A2 zone paint → auto door]', json.dumps(a2, ensure_ascii=False))
        assert_true(a2['z'] is not None and a2['d'] == 5 and a2['door77'] is True and a2['pd77'] is True and a2['wall77'] is False, a2)
        assert_true('no_door' not in a2['z']['rc'] and a2['z']['rc'] == ['missing_furniture'], a2['z'])
        assert_true(a2['cashDelta'] == -35 and a2['capexDelta'] == 35 and a2['refundDelta'] == 0, a2)
        assert_true(a2['stDelta'] == 1 and a2['last'] and len(a2['last']) == 1 and a2['last'][0]['x'] == 7 and a2['last'][0]['y'] == 7 and a2['last'][0]['tier'] == 0, a2['last'])
        assert_true(a2['seen'] and a2['seen']['closed'] is True and a2['seen']['doors'] == 1 and a2['seen']['seenClosed'] is True, a2['seen'])
        toast2 = ''
        for _ in range(20):
            pg.wait_for_timeout(80)
            toast2 = pg.evaluate("() => document.getElementById('toast').textContent")
            if toast2 == '🚪 문이 알맞은 자리에 자동으로 달렸어요!':
                break
        print('[A2 toast]', toast2)
        assert_true(toast2 == '🚪 문이 알맞은 자리에 자동으로 달렸어요!', toast2)
        report['A2_zone_paint'] = a2

        # ---------- A3 ① 직접 구역 + 벽 4면 한 칸씩 → 마지막 벽에서 자동 문 ----------
        pg.evaluate(RESET_JS, 5000)
        ring = pg.evaluate(RING_JS, {'x1': 15, 'y1': 2, 'x2': 17, 'y2': 4})
        print('[A3 ring]', ring)
        a3a = pg.evaluate("""(ring) => { const G = __HA.G; const c0 = G.cash, cap0 = G.daily.capex || 0, ref0 = G.daily.refunds || 0;
          const st0 = window.__HA_M41__.stats();
          const z = __HA.paintZone('room', 15, 2, 17, 4);
          const info0 = window.__HA_M41__.zoneInfo(z.id);
          let d0 = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) d0++;
          for (let i = 0; i < ring.length; i++) { const c = ring[i]; if (c[0] === 15 && c[1] === 5) continue; const ok = __HA.paintTile(c[0], c[1], 'wall'); if (!ok) return { err: 'wall fail ' + c[0] + ',' + c[1] }; }
          let dMid = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) dMid++;
          const infoMid = window.__HA_M41__.zoneInfo(z.id);
          window.__M41_A3__ = { zid: z.id, c0: c0, cap0: cap0, ref0: ref0, auto0: st0.autoDoors };
          return { zid: z.id, afterPaint: { closed: info0.closed, walls: info0.walls, open: info0.open, doors: d0 }, dMid: dMid, infoMidClosed: infoMid.closed };
        }""", ring)
        print('[A3a 11 walls, still open]', json.dumps(a3a, ensure_ascii=False))
        assert_true('err' not in a3a, a3a)
        assert_true(a3a['afterPaint']['closed'] is False and a3a['afterPaint']['doors'] == 4 and a3a['afterPaint']['open'] == 12, a3a['afterPaint'])
        assert_true(a3a['infoMidClosed'] is False and a3a['dMid'] == 4, a3a)
        fit(pg, 16, 4, 36)   # 마지막 벽을 그리기 전에 카메라를 방으로 (스크린샷용)
        a3 = pg.evaluate("""() => { const G = __HA.G; const m = window.__M41_A3__;
          const okLast = __HA.paintTile(15, 5, 'wall');   // 마지막 벽 → 클릭 없이 자동 문
          const t = G.tiles[5][15];
          let doors = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push(x + ',' + y);
          const z = G.zones.find(zz => zz.id === m.zid);
          return { okLast: okLast, door155: t.door, wall155: t.wall, pd155: !!t.pd, pw155: !!t.pw, doors: doors,
                   cashDelta: G.cash - m.c0, capexDelta: (G.daily.capex || 0) - m.cap0, refundDelta: (G.daily.refunds || 0) - m.ref0,
                   autoDelta: window.__HA_M41__.stats().autoDoors - m.auto0, last: window.__HA_M41_LAST__ || null,
                   zone: { st: z.status, rc: z.reasonCodes.slice() } };
        }""")
        print('[A3 walls close → auto door]', json.dumps(a3, ensure_ascii=False))
        assert_true(a3['okLast'] is True and a3['door155'] is True and a3['wall155'] is False and a3['pd155'] is True and a3['pw155'] is False, a3)
        assert_true(sorted(a3['doors']) == sorted(['15,5', '3,7', '11,7', '7,10', '7,14']), a3['doors'])
        assert_true(a3['cashDelta'] == -255 and a3['capexDelta'] == 275 and a3['refundDelta'] == 20, a3)
        assert_true(a3['cashDelta'] == -(a3['capexDelta'] - a3['refundDelta']), a3)   # 잔액 불변식
        assert_true(a3['autoDelta'] == 1 and a3['last'][0]['refund'] == 20 and a3['last'][0]['cost'] == 15, a3['last'])
        # 안내 토스트 확인 + 스크린샷 (토스트가 떠 있는 순간에 CDP 로 즉시 캡처)
        tshot = ''
        for _ in range(20):
            pg.wait_for_timeout(80)
            tshot = pg.evaluate("() => { const el = document.getElementById('toast'); return (el.classList.contains('show') ? 'SHOW|' : 'HIDE|') + el.textContent; }")
            if tshot.startswith('SHOW|') and '자동으로 달렸어요' in tshot:
                break
        print('[A3 toast]', tshot)
        assert_true(tshot == 'SHOW|🚪 문이 알맞은 자리에 자동으로 달렸어요!', tshot)
        cdp = ctx.new_cdp_session(pg)
        shot = cdp.send('Page.captureScreenshot', {'format': 'png'})
        import base64
        Path(f'{SHOTS}/m41_auto_door.png').write_bytes(base64.b64decode(shot['data']))
        cdp.detach()
        report['A3_wall_close'] = a3

        # ---------- A4 우선순위: 복도 인접 > 로비 인접 ----------
        pg.evaluate(RESET_JS, 5000)
        a4 = pg.evaluate("""() => { const G = __HA.G;
          const z = __HA.paintZone('backoffice', 11, 11, 13, 13);
          const info0 = window.__HA_M41__.zoneInfo(z.id);
          const evC = window.__HA_M41__.evalWall(z.id, 12, 10);   // 복도(12,9)와 맞닿은 벽
          const evL = window.__HA_M41__.evalWall(z.id, 10, 12);   // 로비(9,12)와 맞닿은 벽
          const walls = [[11,14],[12,14],[13,14],[14,11],[14,12],[14,13]];
          for (let i = 0; i < walls.length; i++) __HA.paintTile(walls[i][0], walls[i][1], 'wall');
          let doors = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push(x + ',' + y);
          return { z: { id: z.id, st: z.status, rc: z.reasonCodes.slice() }, open0: info0.open, closed0: info0.closed,
                   evC: evC ? { tier: evC.tier, score: evC.score } : null, evL: evL ? { tier: evL.tier, score: evL.score } : null,
                   door1210: G.tiles[10][12].door, wall1210: G.tiles[10][12].wall, door1012: G.tiles[12][10].door, wall1012: G.tiles[12][10].wall,
                   doors: doors };
        }""")
        print('[A4 priority corridor>lobby]', json.dumps(a4, ensure_ascii=False))
        assert_true(a4['closed0'] is False and a4['open0'] == 6, a4)
        assert_true(a4['evC'] and a4['evL'] and a4['evC']['tier'] == 0 and a4['evL']['tier'] == 1, a4)
        assert_true(a4['door1210'] is True and a4['wall1210'] is False and a4['door1012'] is False and a4['wall1012'] is True, a4)
        report['A4_priority'] = a4

        # ---------- A5 ② 가구가 막은 벽 → 비어 있는 옆 벽 자동 선택 ----------
        pg.evaluate(RESET_JS, 5000)
        a5 = pg.evaluate("""(ring) => { const G = __HA.G;
          const z = __HA.paintZone('room', 15, 2, 17, 4);
          const bed = __HA.tryPlaceItem('bed_001', 15, 3, 0);   // 1×2 세로 → (15,3),(15,4) : 벽 (15,5) 안쪽 통로를 막음
          const bedCells = bed ? __HA.instCells(bed).map(c => c.join(',')) : [];
          for (let i = 0; i < ring.length; i++) {
            const c = ring[i];
            if (c[0] === 17 && c[1] === 1) continue;    // 마지막 벽은 (17,1) — 아직 열려 있음
            __HA.paintTile(c[0], c[1], 'wall');
          }
          const evBlocked = window.__HA_M41__.evalWall(z.id, 15, 5);   // 벽 (15,5) : 안쪽 (15,4) 가 침대 → 막힘
          const evNext = window.__HA_M41__.evalWall(z.id, 16, 5);      // 벽 (16,5) : 통로 비어 있음
          const pickBefore = window.__HA_M41__.pickWall(z.id);         // 아직 열려 있어 null
          __HA.paintTile(17, 1, 'wall');   // 마지막 벽 → 자동 문은 (15,5) 대신 (16,5)
          let doors = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push(x + ',' + y);
          return { bed: bed ? { x: bed.x, y: bed.y, cells: bedCells, st: bed.state } : null,
                   evBlocked: evBlocked, evNext: evNext ? { tier: evNext.tier, x: evNext.x, y: evNext.y } : null, pickBefore: pickBefore,
                   door165: G.tiles[5][16].door, wall155: G.tiles[5][15].wall, door155: G.tiles[5][15].door,
                   doors: doors, last: window.__HA_M41_LAST__ || null };
        }""", ring)
        print('[A5 furniture blocked → next wall]', json.dumps(a5, ensure_ascii=False))
        assert_true(a5['bed'] is not None and a5['bed']['cells'] == ['15,3', '15,4'], a5['bed'])
        assert_true(a5['evBlocked'] is None and a5['evNext'] is not None and a5['pickBefore'] is None, a5)
        assert_true(a5['door165'] is True and a5['wall155'] is True and a5['door155'] is False, a5)
        assert_true(a5['last'] and a5['last'][0]['x'] == 16 and a5['last'][0]['y'] == 5, a5['last'])
        report['A5_blocked'] = a5

        # ---------- A6 중복 방지 · 이미 문 있는 구역 · 지웠다 벽으로 다시 닫기 ----------
        a6 = pg.evaluate("""() => { const G = __HA.G; const st0 = __HA_M41__.stats();
          const z = G.zones.find(z => z.type === 'room' && z.x1 === 15);
          const scan1 = window.__HA_M41__.scan();
          let d1 = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) d1++;
          __HA.paintTile(19, 10, 'wall');     // 무관한 벽 1칸 → 스캔 트리거
          let d2 = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) d2++;
          return { scan1: scan1, d1: d1, d2: d2, autoDelta: window.__HA_M41__.stats().autoDoors - st0.autoDoors, zid: z.id };
        }""")
        print('[A6 dedupe]', json.dumps(a6, ensure_ascii=False))
        assert_true(a6['scan1'] == 0 and a6['d1'] == 5 and a6['d2'] == 5 and a6['autoDelta'] == 0, a6)
        report['A6_dedupe'] = a6

        # 문 지우고 → 벽으로 다시 막으면 다시 자동 문 (닫힘 전이)
        pg.evaluate(RESET_JS, 5000)
        a6b = pg.evaluate("""() => { const G = __HA.G;
          const z = __HA.paintZone('room', 6, 4, 8, 6);   // 자동 문 (7,7)
          const d1 = G.tiles[7][7].door;
          const rm = __HA.demolishTile(7, 7);             // 문 철거 → 경계 열림
          const infoOpen = window.__HA_M41__.zoneInfo(z.id);
          const c0 = G.cash, cap0 = G.daily.capex || 0, ref0 = G.daily.refunds || 0;
          __HA.paintTile(7, 7, 'wall');                   // 유료 벽으로 다시 닫기 → 다시 자동 문
          return { d1: d1, rm: rm, afterOpen: { closed: infoOpen.closed, doors: infoOpen.doors, seenClosed: infoOpen.seenClosed },
                   door77again: G.tiles[7][7].door, pd: !!G.tiles[7][7].pd,
                   cashDelta: G.cash - c0, capexDelta: (G.daily.capex || 0) - cap0, refundDelta: (G.daily.refunds || 0) - ref0 };
        }""")
        print('[A6b reopen-close again]', json.dumps(a6b, ensure_ascii=False))
        assert_true(a6b['d1'] is True and a6b['afterOpen']['closed'] is False and a6b['afterOpen']['seenClosed'] is False, a6b)
        assert_true(a6b['door77again'] is True and a6b['pd'] is True, a6b)
        assert_true(a6b['cashDelta'] == -35 and a6b['capexDelta'] == 55 and a6b['refundDelta'] == 20 and a6b['cashDelta'] == -(a6b['capexDelta'] - a6b['refundDelta']), a6b)   # 벽 20 + 문 35 − 벽 환급 20
        report['A6b_reclose'] = a6b

        # ---------- A7 자동벽 구역 지정 · 원터치 벽+문 자동 완성 ----------
        a7 = pg.evaluate("""() => { const G = (__HA.newEmptyGame(), __HA.G); G.cash = 5000; G.autoWall = true;
          window.__HA_M41__.bootSnapshot(); window.__HA_M41__.resetToast();
          const c0 = G.cash, cap0 = G.daily.capex || 0, ref0 = G.daily.refunds || 0;
          const z = __HA.paintZone('room', 5, 4, 7, 6);
          let d = 0, doorAt = null, walls = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) { if (G.tiles[y][x].door) { d++; doorAt = [x, y]; } if (G.tiles[y][x].wall) walls++; }
          const q = __HA_M34__.autoWallQuote(z);
          return { d: d, doorAt: doorAt, walls: walls, cashDelta: G.cash - c0, capexDelta: (G.daily.capex || 0) - cap0, refundDelta: (G.daily.refunds || 0) - ref0,
                   quoteChanges: q.changes, last: window.__HA_M41_LAST__ || null, z: { st: z.status, rc: z.reasonCodes.slice() } };
        }""")
        print('[A7 autoWall zone → auto door]', json.dumps(a7, ensure_ascii=False))
        assert_true(a7['d'] == 1 and a7['doorAt'] == [7, 7], a7)
        assert_true(a7['walls'] == 15 and a7['cashDelta'] == -335 and a7['capexDelta'] == 355 and a7['refundDelta'] == 20, a7)   # 둘레 16칸(320원) 중 1칸이 문으로
        assert_true(a7['quoteChanges'] == 0, a7)   # 문까지 완성돼 벽+문 자동 완성 할 일 없음
        assert_true(a7['z']['rc'] == ['missing_furniture'], a7['z'])

        a7b = pg.evaluate("""() => { const G = (__HA.newEmptyGame(), __HA.G); G.cash = 5000; G.autoWall = false;
          window.__HA_M41__.bootSnapshot(); window.__HA_M41__.resetToast();
          const st0 = window.__HA_M41__.stats();
          const z = __HA.paintZone('room', 5, 4, 7, 6);
          const d0 = 0;
          const zo = G.zones.find(x => x.id === z.id);
          const ok = __HA_M34__.autoWallZone(zo);
          let d = 0, doorAt = null; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) { d++; doorAt = [x, y]; }
          const scan = window.__HA_M41__.scan();
          return { ok: ok, d: d, doorAt: doorAt, scan: scan, autoDelta: window.__HA_M41__.stats().autoDoors - st0.autoDoors, cash: Math.round(G.cash) };
        }""")
        print('[A7b m34 autowall zone]', json.dumps(a7b, ensure_ascii=False))
        assert_true(a7b['ok'] is True and a7b['d'] == 1 and a7b['doorAt'] == [7, 7] and a7b['scan'] == 0 and a7b['autoDelta'] == 0, a7b)
        report['A7_autowall'] = {'zoneAutoWall': a7, 'touchQuote': a7b}

        # ---------- A8 토스트 3초 쿨다운 ----------
        pg.evaluate(RESET_JS, 5000)
        a8 = pg.evaluate("""() => { const G = __HA.G; const out = {};
          const st0 = window.__HA_M41__.stats().toasts;
          __HA.paintZone('room', 6, 4, 8, 6);                     // 자동 문 (7,7) → 토스트 1
          out.t1 = window.__HA_M41__.stats().toasts - st0;
          // 3초 안에 또 다른 자동 문 → 토스트는 억제
          const z2 = __HA.paintZone('backoffice', 11, 11, 13, 13);
          [[11,14],[12,14],[13,14],[14,11],[14,12],[14,13]].forEach(c => __HA.paintTile(c[0], c[1], 'wall'));
          out.t2 = window.__HA_M41__.stats().toasts - st0;
          out.door2 = G.tiles[10][12].door;
          return out;
        }""")
        print('[A8 toast cooldown part1]', json.dumps(a8, ensure_ascii=False))
        assert_true(a8['t1'] == 1 and a8['t2'] == 1 and a8['door2'] is True, a8)
        pg.wait_for_timeout(3300)
        a8b = pg.evaluate("""() => { const st0 = window.__HA_M41__.stats().toasts;
          const G = __HA.G;   // 실제 시간 3.3초 경과 → 쿨다운 끝나 토스트가 다시 울림
          const z3 = __HA.paintZone('room', 15, 2, 17, 4);
          [[15,1],[16,1],[17,1],[15,5],[16,5],[17,5],[14,2],[14,3],[14,4],[18,2],[18,3],[18,4]].forEach(c => __HA.paintTile(c[0], c[1], 'wall'));
          return { t3: window.__HA_M41__.stats().toasts - st0, last: window.__HA_M41__.lastToast() };
        }""")
        print('[A8 toast cooldown part2]', json.dumps(a8b, ensure_ascii=False))
        assert_true(a8b['t3'] == 1 and a8b['last']['msg'] == '🚪 문이 알맞은 자리에 자동으로 달렸어요!', a8b)
        report['A8_toast'] = {'part1': a8, 'part2': a8b}

        # ---------- A9 ③ 수동 '문' 도구 — 가구 막힌 칸 탭 → 옆 벽 자동 스냅 (실제 화면 탭) ----------
        pg.evaluate(RESET_JS, 5000)
        snapSetup = pg.evaluate("""() => { const G = __HA.G;
          const z = __HA.paintZone('room', 6, 4, 8, 6);            // 자동 문 (7,7)
          const bed = __HA.tryPlaceItem('bed_001', 6, 5, 1);       // 가로 2×1 → (6,5),(7,5) : 벽 (5,5) 안쪽을 막음
          const evBlockedWall = window.__HA_M41__.evalWall(z.id, 5, 5);
          const c0 = G.cash; const st0 = window.__HA_M41__.stats().snapDoors;
          return { z: z.id, bed: bed ? __HA.instCells(bed).map(c => c.join(',')) : null, evBlockedWall: evBlockedWall, c0: c0, snap0: st0,
                   door77: G.tiles[7][7].door };
        }""")
        print('[A9 setup]', json.dumps(snapSetup, ensure_ascii=False))
        assert_true(snapSetup['bed'] == ['6,5', '7,5'] and snapSetup['evBlockedWall'] is None and snapSetup['door77'] is True, snapSetup)
        # 직접 꾸미기 → 건설 탭 → 문 도구 (실제 UI 클릭)
        jsclick(pg, '.mode-btn[data-mode="build"]')
        pg.wait_for_timeout(350)
        jsclick(pg, '#toolStrip .tool-card[data-tool="door"]')
        pg.wait_for_timeout(250)
        toolNow = pg.evaluate("() => window.__HA_M34__.getTool()")
        assert_true(toolNow == 'door', toolNow)
        fit(pg, 7, 5, 30)
        # 토스트 문구를 놓치지 않도록 토스트 DOM 변화를 기록
        pg.evaluate("""() => { window.__M41_TOASTS__ = []; const el = document.getElementById('toast');
          try { new MutationObserver(function () { window.__M41_TOASTS__.push(el.textContent); }).observe(el, { childList: true, characterData: true, subtree: true }); } catch (e) {} }""")
        click_tile(pg, (6, 5))   # 침대가 막은 칸을 문 도구로 탭
        a9 = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'room' && z.x1 === 6);
          let doors = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push(x + ',' + y);
          return { door67: G.tiles[7][6].door, pd67: !!G.tiles[7][6].pd, door65: G.tiles[5][6].door, doors: doors,
                   cash: Math.round(G.cash), snap: window.__HA_M41_LAST_SNAP__ || null, toast: document.getElementById('toast').textContent,
                   st: window.__HA_M41__.stats(), tool: window.__HA_M34__.getTool(), zst: z ? z.status : null };
        }""")
        toasts9 = pg.evaluate("() => window.__M41_TOASTS__ || []")
        print('[A9 snap via UI tap]', json.dumps(a9, ensure_ascii=False), 'toasts:', json.dumps(toasts9, ensure_ascii=False))
        assert_true(a9['door67'] is True and a9['pd67'] is True and a9['door65'] is False, a9)
        assert_true(a9['snap'] and a9['snap']['x'] == 6 and a9['snap']['y'] == 7 and a9['snap']['dist'] == 2 and a9['snap']['tier'] == 0, a9['snap'])
        assert_true(a9['cash'] == snapSetup['c0'] - 35 and a9['st']['snapDoors'] == 1, a9)
        assert_true(any('옆 벽에 문을 달았어요' in t for t in toasts9), toasts9)
        report['A9_snap_ui'] = a9

        # 막힌 '벽 타일'을 손가락으로 탭해도 스냅 (API 레벨 + 결과 동일)
        pg.evaluate(RESET_JS, 5000)
        a9b = pg.evaluate("""() => { const G = __HA.G;
          __HA.paintZone('room', 6, 4, 8, 6);
          __HA.tryPlaceItem('bed_001', 6, 5, 1);
          const ok = __HA.paintTile(5, 5, 'door');     // 가구에 막힌 벽 타일 탭
          return { ok: ok, door67: G.tiles[7][6].door, wall55: G.tiles[5][5].wall, door55: G.tiles[5][5].door, snap: window.__HA_M41_LAST_SNAP__ || null };
        }""")
        print('[A9b blocked wall tap]', json.dumps(a9b, ensure_ascii=False))
        assert_true(a9b['ok'] is True and a9b['door67'] is True and a9b['wall55'] is True and a9b['door55'] is False, a9b)
        # 막히지 않은 벽은 탭한 그 자리에 그대로 달린다
        a9c = pg.evaluate("""() => { __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 5000; G.m38ui = { previewed: true }; window.__HA_M41__.bootSnapshot();
          const z = __HA.paintZone('room', 6, 4, 8, 6);
          const sd0 = window.__HA_M41__.stats().snapDoors;
          const ok = __HA.paintTile(8, 3, 'door');       // 막히지 않은 벽 타일
          return { ok: ok, door83: G.tiles[3][8].door, snapDelta: window.__HA_M41__.stats().snapDoors - sd0 };
        }""")
        print('[A9c unblocked wall tap unchanged]', json.dumps(a9c, ensure_ascii=False))
        assert_true(a9c['ok'] is True and a9c['door83'] is True and a9c['snapDelta'] == 0, a9c)
        report['A9_snap_api'] = {'blockedWall': a9b, 'unblocked': a9c}

        # ---------- A10 ④ 철거 100% 환급 불변식 (자동 문 포함 0원 오차) ----------
        pg.evaluate(RESET_JS, 5000)
        a10 = pg.evaluate("""(ring) => { const G = __HA.G; const c0 = G.cash, cap0 = G.daily.capex || 0, ref0 = G.daily.refunds || 0;
          const w0 = (function () { let n = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall) n++; return n; })();
          const z = __HA.paintZone('room', 15, 2, 17, 4);
          for (let i = 0; i < ring.length; i++) __HA.paintTile(ring[i][0], ring[i][1], 'wall');   // 마지막에 자동 문 (15,5)
          const mid = { cash: G.cash, capex: (G.daily.capex || 0) - cap0, refunds: (G.daily.refunds || 0) - ref0, door: G.tiles[5][15].door };
          const dres = __HA.demolishTile(15, 5);         // 자동 문 철거 → 100% 환급(35)
          for (let i = 0; i < ring.length; i++) { const c = ring[i]; if (c[0] === 15 && c[1] === 5) continue; __HA.demolishTile(c[0], c[1]); }
          return { c0: c0, cEnd: G.cash, mid: mid, dres: dres,
                   capexDelta: (G.daily.capex || 0) - cap0, refundDelta: (G.daily.refunds || 0) - ref0,
                   w0: w0, wallsLeft: (function () { let n = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall) n++; return n; })(),
                   doorsLeft: (function () { let n = 0; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) n++; return n; })(),
                   zone: { st: z.status, rc: z.reasonCodes.slice() } };
        }""", ring)
        print('[A10 100% refund invariant]', json.dumps(a10, ensure_ascii=False))
        assert_true(a10['mid']['door'] is True and a10['mid']['capex'] == 275 and a10['mid']['refunds'] == 20, a10['mid'])
        assert_true(a10['cEnd'] == a10['c0'], (a10['cEnd'], a10['c0']))     # 잔액 정확히 원복 (0원 오차)
        assert_true(a10['capexDelta'] == a10['refundDelta'] == 275, a10)     # 지출 == 환급
        assert_true(a10['doorsLeft'] == 4 and a10['wallsLeft'] == a10['w0'], a10)   # 새로 지은 벽 12칸 전부 철거 → 원래 벽 수로 복귀
        report['A10_refund'] = a10

        # ---------- A11 모든 구역 종류 10종 자동 문 ----------
        a11 = pg.evaluate("""(ring) => { const G = (__HA.newEmptyGame(), __HA.G); G.cash = 50000; G.goals.completed = 4;  // 5단계 해금
          const types = ['room', 'lobby', 'corridor', 'restaurant', 'bar', 'spa', 'gym', 'pool', 'dance', 'backoffice'];
          const out = [];
          for (let ti = 0; ti < types.length; ti++) {
            const t = types[ti];
            __HA.newEmptyGame(); const GG = __HA.G; GG.cash = 50000; GG.goals.completed = 4;
            window.__HA_M41__.bootSnapshot(); window.__HA_M41__.resetToast();
            const z = __HA.paintZone(t, 5, 4, 7, 6);
            if (!z) { out.push({ t: t, fail: 'paint' }); continue; }
            const before = (function () { let n = 0; for (let y = 0; y < GG.rows; y++) for (let x = 0; x < GG.cols; x++) if (GG.tiles[y][x].door) n++; return n; })();
            const r2 = [];
            for (let x = 5; x <= 7; x++) { r2.push([x, 3]); r2.push([x, 7]); }
            for (let y = 4; y <= 6; y++) { r2.push([4, y]); r2.push([8, y]); }
            for (let i = 0; i < r2.length; i++) __HA.paintTile(r2[i][0], r2[i][1], 'wall');
            let d = 0, at = null; for (let y = 0; y < GG.rows; y++) for (let x = 0; x < GG.cols; x++) if (GG.tiles[y][x].door) { d++; at = [x, y]; }
            out.push({ t: t, before: before, doors: d, at: at, st: z.status, rc: z.reasonCodes.slice() });
          }
          return out;
        }""", ring)
        print('[A11 all zone types]', json.dumps(a11, ensure_ascii=False))
        assert_true(len(a11) == 10 and all(r.get('doors') == 1 and r.get('at') == [7, 7] and r.get('before') == 0 for r in a11), a11)
        report['A11_all_types'] = a11

        report['errors390'] = errs
        assert_true(len(errs) == 0, errs)
        ctx.close()

        # =====================================================================
        # A12 ⑤ 동명님 실제 저장값(36키) 보존 — 불러오기 그대로 · 자동 문 0 · 0원
        # =====================================================================
        snap_path = PROJ / 'data' / 'm41_user_saved_values.json'
        snapdoc = json.loads(snap_path.read_text(encoding='utf-8'))
        uvals = snapdoc['values']
        umeta = snapdoc['meta']
        ctx2 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        # 앱 스크립트보다 먼저 실제 앱의 localStorage 상태(저장값 36개)를 그대로 주입
        ctx2.add_init_script("(() => { const V = " + json.dumps(uvals, ensure_ascii=False) + "; try { for (const k in V) localStorage.setItem(k, V[k]); } catch (e) {} })();")
        pg2 = ctx2.new_page()
        errs2 = []
        pg2.on('console', lambda m: errs2.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: errs2.append('pageerror:' + str(e)[:600]))
        pg2.goto(URL, wait_until='load')
        pg2.wait_for_timeout(1800)
        intro = pg2.evaluate("() => ({ intro: window.__HA_M34__.isIntroOpen(), activeSlot: (window.__HA_M34__.activeSlot() || {}).id || null, slots: window.__HA_M34__.slots().length })")
        print('[A12 intro]', json.dumps(intro, ensure_ascii=False))
        assert_true(intro['intro'] is True and intro['activeSlot'] == '36760ea3-032f-b3e4' and intro['slots'] == 1, intro)
        saved_slot = json.loads(uvals['ha_v4_slot_36760ea3-032f-b3e4_A'])
        saved_state = json.loads(saved_slot['state'])
        saved_doors = []
        for yy in range(len(saved_state['tiles']['dl'])):
            for xx in range(len(saved_state['tiles']['dl'][yy])):
                if saved_state['tiles']['dl'][yy][xx] == '1':
                    saved_doors.append(f'{xx},{yy}')
        saved_zones = [[z['type'], z['x1'], z['y1'], z['x2'], z['y2']] for z in saved_state['zones']]
        a12 = pg2.evaluate("""() => { const G = __HA.G; const snap = __HA.snapshot();
          let doors = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push(x + ',' + y);
          const st0 = window.__HA_M41__.stats();
          const scan = window.__HA_M41__.scan();
          let doors2 = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors2.push(x + ',' + y);
          const ls = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); ls[k] = localStorage.getItem(k); }
          return { cash: Math.round(G.cash), day: G.day, zones: G.zones.map(z => ({ t: z.type, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice() })),
                   instances: G.instances.length, staff: G.staff.length, goals: G.goals.completed, stage: window.__HA_M40__.stage(),
                   doors: doors, doorsAfterScan: doors2, scan: scan, autoDelta: window.__HA_M41__.stats().autoDoors - st0.autoDoors,
                   tiles: snap.tiles, lsKeys: Object.keys(ls), ls: ls, easy: window.__HA_M40__.isEasy(), capex: G.daily.capex || 0, refunds: G.daily.refunds || 0,
                   last: window.__HA_M41_LAST__ || null };
        }""")
        print('[A12 at intro]', json.dumps({k: a12[k] for k in ('cash', 'day', 'zones', 'instances', 'staff', 'goals', 'stage', 'doors', 'scan', 'autoDelta', 'easy', 'capex', 'refunds')}, ensure_ascii=False))
        assert_true(len(a12['zones']) == 5 and [z['t'] for z in a12['zones']] == [z[0] for z in saved_zones], a12['zones'])
        assert_true([[z['r'][0], z['r'][1], z['r'][2], z['r'][3]] for z in a12['zones']] == [[z[1], z[2], z[3], z[4]] for z in saved_zones], a12['zones'])
        assert_true(all('no_door' not in z['rc'] and 'blocked_door' not in z['rc'] for z in a12['zones']), a12['zones'])
        assert_true(a12['instances'] == len(saved_state['instances']) == 7 and a12['staff'] == 3, a12)
        assert_true(a12['goals'] == 1 and a12['stage'] == 2, a12)
        assert_true(sorted(a12['doors']) == sorted(saved_doors) and len(saved_doors) == 12, (a12['doors'], saved_doors))
        assert_true(a12['scan'] == 0 and a12['doorsAfterScan'] == a12['doors'] and a12['autoDelta'] == 0 and a12['last'] is None, a12)
        assert_true(a12['tiles'] == saved_state['tiles'], '타일 인코딩이 저장값과 달라짐')   # 마이그레이션 없음
        assert_true(a12['capex'] == saved_state['daily'].get('capex', 0) and a12['refunds'] == saved_state['daily'].get('refunds', 0), (a12['capex'], saved_state['daily'].get('capex')))
        assert_true(874 <= a12['cash'] <= 920, a12['cash'])   # 입장만 하고 자동 문·건설 지출 0 (객실 수입만 소폭 반영)
        # 저장값 36키: 앱이 스스로 다시 저장한 키(인덱스·슬롯 버퍼·오프라인 원장) 외에는 바이트 그대로 (키 유실 0)
        kept = 0
        app_saved = []
        changed = []
        for k, v in uvals.items():
            if a12['ls'].get(k) == v:
                kept += 1
            elif k == 'ha_v4_index' or k.startswith('ha_v4_slot_') or k.startswith('ha_m40_off_'):
                app_saved.append(k)    # 앱이 정상적으로 다시 저장한 키
            else:
                changed.append(k)
        print('[A12 saved values kept]', kept, '/', len(uvals), 'appSaved:', app_saved, 'changed:', changed, 'lsKeys:', len(a12['lsKeys']))
        assert_true(len(changed) == 0 and kept + len(app_saved) == len(uvals) and len(a12['lsKeys']) == len(uvals), f'저장값 변경/유실: {changed}')
        # 이어하기 → 오프라인 팝업은 '나중에 받기' → 문·구역 그대로 · 자동 문 0
        jsclick(pg2, '#m34StartBtn')
        pg2.wait_for_timeout(900)
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            if pg2.evaluate("() => !!document.getElementById('m40OffLater')"):
                jsclick(pg2, '#m40OffLater')
            else:
                jsclick(pg2, '#modalClose')
            pg2.wait_for_timeout(250)
        after = pg2.evaluate("""() => { const G = __HA.G;
          let doors = []; for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push(x + ',' + y);
          const st0 = window.__HA_M41__.stats();
          const scan = window.__HA_M41__.scan();
          return { zones: G.zones.length, instances: G.instances.length, staff: G.staff.length, doors: doors, scan: scan,
                   autoDelta: window.__HA_M41__.stats().autoDoors - st0.autoDoors, capex: G.daily.capex || 0, intro: window.__HA_M34__.isIntroOpen() }; }""")
        print('[A12 after enter]', json.dumps(after, ensure_ascii=False))
        assert_true(after['intro'] is False and after['zones'] == 5 and after['instances'] == 7 and after['staff'] == 3, after)
        assert_true(sorted(after['doors']) == sorted(saved_doors), after)
        assert_true(after['scan'] == 0 and after['autoDelta'] == 0 and after['capex'] == saved_state['daily'].get('capex', 0), after)
        report['A12_user_saved'] = {'keys': len(uvals), 'kept': kept, 'appSaved': app_saved, 'changed': changed,
                                    'cash_at_intro': a12['cash'], 'cash_saved': saved_state['cash'], 'zones': a12['zones'],
                                    'doors': len(a12['doors']), 'scan': a12['scan'], 'tilesSame': a12['tiles'] == saved_state['tiles'],
                                    'capex': a12['capex'], 'md5_slotA': umeta['md5']['ha_v4_slot_36760ea3-032f-b3e4_A'], 'afterEnter': after}
        report['errors_saved'] = errs2
        assert_true(len(errs2) == 0, errs2)
        ctx2.close()
        b.close()

    report['ok'] = True
    (PROJ / 'data' / 'm41_autodoor_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M4.1 AUTO-DOOR QA — report:', str(PROJ / 'data' / 'm41_autodoor_report.json'))


if __name__ == '__main__':
    main()
