#!/usr/bin/env python3
"""M3.1 QA 회귀 테스트 (WebGL 완전 차단 · 390×844 DPR2 · Chromium).

검증 항목 (#304 팀 교차검수 9건 통합 수정):
  ① 빈 부지 시작: 직원 0명 · 가구 0 · 구역 0 · 손님 0 · 3일 경과(미고용) 급여 0원
  ①-b 인부 고용 바로가기 배지(hireHint) + 7단계 온보딩 가이드 + 완료 카피
  ② 철거/취소 반복 시 현금 증식 0원 (가구/벽/문/바닥/잘못된 배치/구역)
  ③ 팬 + 줌(0.7/1.0/1.5) + 서쪽 확장 조합 터치 좌표 역투영 회귀
     (오배치 0 · 실패 시 코인 차감 0 · 두 손가락 중 배치 0)
  ④ 가구 탭 선택 골드 글로우 + 구역 라벨 뷰포트 safe-area clamp (390 & 360)
  ⑤ 아틀라스 압축 용량 / 디코딩 메모리(w×h×4 bytes) 기록
  ⑥ 시간대 틴트(낮/노을/밤) 픽셀 평균 비교 + 스크린샷 3장 생성
"""
import os
import re
import sys
import glob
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


def set_zoom(pg, target):
    """zoomStep 으로 ppu 를 target 근처까지 맞추고 카메라가 안정될 때까지 기다린다."""
    for _ in range(10):
        ppu = pg.evaluate("() => window.__HA_DEBUG__().ppu")
        if abs(ppu - target) <= max(0.9, target * 0.025):
            break
        pg.evaluate("(t) => { const v = window.__HA_VIEW3D__; const p = window.__HA_DEBUG__().ppu; v.zoomStep(p / t); }", target)
        pg.wait_for_timeout(600)
    pg.wait_for_timeout(700)
    return pg.evaluate("() => window.__HA_DEBUG__().ppu")


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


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
        pg.wait_for_timeout(2400)

        # =====================================================================
        # 0. boot · 빈 부지 첫 화면 · 스크린샷 m31_empty_start.png
        # =====================================================================
        d0 = dbg(pg)
        badge = pg.evaluate("() => document.getElementById('haDiagBadge').innerText.trim()")
        guide0 = pg.evaluate("() => ({txt: document.getElementById('guideText').textContent, btn: document.getElementById('guideGo').textContent, show: document.getElementById('guidePill').classList.contains('show')})")
        st0 = pg.evaluate("() => ({zones: __HA.G.zones.length, inst: __HA.G.instances.length, staff: __HA.G.staff.length, guests: __HA.G.guests.length, jobs: __HA.G.jobs.length, day: __HA.G.day, cash: Math.round(__HA.G.cash)})")
        print('[boot]', json.dumps({'mode': d0['mode'], 'build': d0['build'], 'imgLoaded': d0['imgLoaded'], 'imgFailed': d0['imgFailed'], 'fps': d0['fps'], 'ppu': d0['ppu'], 'emptyHint': d0['emptyHint'], 'badge': badge}, ensure_ascii=False))
        print('[start state]', st0)
        print('[guide]', json.dumps(guide0, ensure_ascii=False))
        assert_true(d0['mode'] == '3d-iso' and bool(re.match(r'M3\.\d+$', str(d0['build']))), d0)
        assert_true(d0['imgLoaded'] == 5 and d0['imgFailed'] == 0, d0)
        assert_true(bool(re.match(r'M3\.\d+ · 3D ISO', badge)), badge)
        assert_true(st0 == {'zones': 0, 'inst': 0, 'staff': 0, 'guests': 0, 'jobs': 0, 'day': 1, 'cash': st0['cash']}, st0)
        assert_true(guide0['show'] and guide0['txt'].startswith('1/7'), guide0)
        assert_true(d0['emptyHint'] is True, 'empty pulse hint flag')
        labels0 = d0.get('labels') or []
        assert_true(any('로비' in l['text'] for l in labels0), labels0)
        # 정직한 모드 표기: 진단 모달 MODE=iso-baked
        pg.click('#haDiagBadge')
        pg.wait_for_timeout(200)
        diag_txt = pg.evaluate("() => document.getElementById('haDiagText').textContent")
        pg.click('#haDiagClose')
        pg.wait_for_timeout(100)
        assert_true(re.search(r'BUILD=M3\.\d+', diag_txt) and 'MODE=iso-baked' in diag_txt, diag_txt[:200])
        print('[diag line]', diag_txt.splitlines()[0])
        pg.screenshot(path=SHOTS + '/m31_empty_start.png')
        print('[shot] m31_empty_start.png')

        # =====================================================================
        # ① 빈 부지 3일 경과 (미고용 → 급여 0원)
        # =====================================================================
        r1 = pg.evaluate("""() => {
          const HA = __HA; const G = HA.G;
          const c0 = G.cash, day0 = G.day;
          HA.simulateSeconds(120 * 3 + 6);
          return { day: G.day, day0: day0, staff: G.staff.length, zones: G.zones.length, inst: G.instances.length,
            guests: G.guests.length, cash0: c0, cash: G.cash,
            hist: G.history.map(h => ({ day: h.day, wages: h.wages, expTotal: h.expTotal, net: h.net, cash: h.cash })) };
        }""")
        print('[1] 3-day empty soak:', json.dumps(r1, ensure_ascii=False))
        assert_true(r1['day'] >= r1['day0'] + 3, r1)
        assert_true(r1['staff'] == 0 and r1['zones'] == 0 and r1['inst'] == 0, r1)
        assert_true(len(r1['hist']) >= 3, r1)
        assert_true(all(h['wages'] == 0 for h in r1['hist']), r1['hist'])
        assert_true(r1['cash'] == r1['cash0'], 'no wages/maint/power leak: %s -> %s' % (r1['cash0'], r1['cash']))
        report['empty_3day'] = {'day': r1['day'], 'staff': r1['staff'], 'wages': [h['wages'] for h in r1['hist']], 'cash_before': r1['cash0'], 'cash_after': r1['cash']}
        assert_true(d0['cull']['objects'] > 0 and d0['cull']['culled'] > 0, d0['cull'])
        report['cull_at_boot'] = d0['cull']

        # =====================================================================
        # ①-b 온보딩 7단계 · 인부 고용 바로가기 배지 · 완료 카피
        # =====================================================================
        steps = []
        pg.evaluate("() => { __HA.newEmptyGame(); }")
        pg.wait_for_timeout(500)
        steps.append(pg.evaluate("() => window.__HA_M31__.guideStepInfo()"))
        # 1) 로비 4×2 구역 (입구 앞 추천 칸)
        pg.evaluate("() => { const G = __HA.G; __HA.paintZone('lobby', G.entry.x - 1, G.rows - 3, G.entry.x + 2, G.rows - 2); }")
        pg.wait_for_timeout(350)
        steps.append(pg.evaluate("() => window.__HA_M31__.guideStepInfo()"))
        # 2) 벽 6칸 (로비 위쪽 라인)
        pg.evaluate("() => { for (let x = 5; x <= 10; x++) __HA.paintTile(x, 12, 'wall'); }")
        pg.wait_for_timeout(350)
        steps.append(pg.evaluate("() => window.__HA_M31__.guideStepInfo()"))
        # 3) 문 1개
        pg.evaluate("() => { __HA.paintTile(7, 12, 'door'); }")
        pg.wait_for_timeout(350)
        steps.append(pg.evaluate("() => window.__HA_M31__.guideStepInfo()"))
        # 4) 프런트데스크 (인부 미고용 → 공사 대기 + hireHint 표시)
        pg.evaluate("() => { __HA.tryPlaceItem('LOB01', 8, 13, 0); }")
        pg.wait_for_timeout(600)
        steps.append(pg.evaluate("() => window.__HA_M31__.guideStepInfo()"))
        hint = pg.evaluate("""() => ({ show: document.getElementById('hireHint').classList.contains('show'),
            btn: document.getElementById('hireHintBtn').textContent,
            need: window.__HA_M31__.needsBuilderHint(),
            toast: document.getElementById('toast').textContent })""")
        print('[1b] hire hint:', json.dumps(hint, ensure_ascii=False))
        assert_true(hint['need'] is True and hint['show'] is True, hint)
        assert_true('인부 고용' in hint['btn'], hint)
        assert_true('인부' in hint['toast'] or '고용' in hint['toast'], hint)
        pg.screenshot(path=TMP + '/m31_hire_hint.png')
        # 바로가기 버튼 한 번으로 인부 고용
        cash_before_hire = pg.evaluate("() => __HA.G.cash")
        pg.click('#hireHintBtn')
        pg.wait_for_timeout(500)
        hired = pg.evaluate("""() => ({ staff: __HA.G.staff.length, builders: __HA.G.staff.filter(s => s.role === 'builder').length,
            cash: __HA.G.cash, hintShow: document.getElementById('hireHint').classList.contains('show') })""")
        hire_cost = pg.evaluate("() => Math.round(__HA.ROLE_INFO.builder.hire)")
        print('[1b] after hire:', hired, 'cost', hire_cost)
        assert_true(hired['builders'] == 1 and hired['staff'] == 1, hired)
        assert_true(round(cash_before_hire - hired['cash']) == hire_cost, (cash_before_hire, hired['cash'], hire_cost))
        pg.wait_for_timeout(400)
        assert_true(pg.evaluate("() => !document.getElementById('hireHint').classList.contains('show')"), 'hint hides after hire')
        # 인부가 프런트를 시공 → 로비 valid → 5) 단계는 넘어가고 6) 객실 구역
        pg.evaluate("() => { __HA.simulateSeconds(16); __HA.refreshZones(); }")
        pg.wait_for_timeout(400)
        steps.append(pg.evaluate("() => ({ step: window.__HA_M31__.guideStepInfo(), lobby: (__HA.G.zones[0]||{}).status })"))
        # 6) 객실 구역 (4×2) + 침대 + 문
        pg.evaluate("() => { const z = __HA.paintZone('room', 4, 8, 7, 9); window.__roomZid = z ? z.id : null; }")
        pg.wait_for_timeout(350)
        steps.append(pg.evaluate("() => window.__HA_M31__.guideStepInfo()"))
        pg.evaluate("() => { __HA.tryPlaceItem('bed_001', 4, 8, 0); }")
        pg.wait_for_timeout(350)
        steps.append(pg.evaluate("() => window.__HA_M31__.guideStepInfo()"))
        # 객실 문 달기 (구역 아래 경계) → 시공 대기 완료까지
        pg.evaluate("() => { __HA.paintTile(5, 10, 'door'); __HA.simulateSeconds(16); __HA.refreshZones(); }")
        pg.wait_for_timeout(450)
        final = pg.evaluate("""() => ({ step: window.__HA_M31__.guideStepInfo(),
            zones: __HA.G.zones.map(z => ({ type: z.type, status: z.status, grade: z.grade, reason: z.reasonCodes })),
            toast: document.getElementById('toast').textContent,
            guideShown: document.getElementById('guidePill').classList.contains('show') })""")
        print('[1b] final:', json.dumps(final, ensure_ascii=False))
        print('[1b] steps:', json.dumps([s for s in steps], ensure_ascii=False)[:1200])
        seq = []
        for s in steps:
            if isinstance(s, dict) and 'step' in s:
                s = s['step']
            seq.append(s.get('n') if isinstance(s, dict) else None)
        print('[1b] step numbers:', seq)
        assert_true(seq[:4] == [1, 2, 3, 4], seq)
        assert_true(seq[4] == 5, seq)
        assert_true(seq[5] == 6, seq)
        assert_true(seq[6] == 7, seq)
        assert_true(final['step'] is None, final)
        assert_true(all(z['status'] == 'valid' for z in final['zones']), final['zones'])
        assert_true('호텔 문 열 준비 끝!' in final['toast'], final['toast'])
        pg.screenshot(path=TMP + '/m31_guide_done.png')
        report['onboarding'] = {'steps': seq, 'final_toast': final['toast'],
                                'hint_btn': hint['btn'], 'hint_toast': hint['toast']}

        # =====================================================================
        # ② 철거/취소 반복 시 현금 증식 0원
        # =====================================================================
        r2 = pg.evaluate("""() => {
          const HA = __HA; HA.newEmptyGame(); const G = HA.G; G.cash = 5000;
          const price = HA.ITEM_BY_ID['COM02'].price;
          let gains = 0, cycles = [], refSum = 0;
          for (let k = 0; k < 5; k++) {
            const b = G.cash;
            const inst = HA.tryPlaceItem('COM02', 10, 10, 0);
            if (!inst) return { error: 'place failed at ' + k };
            const paid = b - G.cash;
            const r = HA.demolishInstance(inst);
            refSum += r;
            const delta = G.cash - b;
            if (delta > 0) gains++;
            cycles.push({ paid: paid, refund: r, delta: delta });
          }
          const cashAfterItems = G.cash;
          let wallGains = 0, doorGains = 0, floorGains = 0;
          const wd = [], dd = [], fd = [];
          for (let k = 0; k < 5; k++) { const b = G.cash; HA.paintTile(9, 10, 'wall'); HA.demolishTile(9, 10); const d = G.cash - b; wd.push(d); if (d > 0) wallGains++; }
          for (let k = 0; k < 5; k++) { const b = G.cash; HA.paintTile(9, 11, 'door'); HA.demolishTile(9, 11); const d = G.cash - b; dd.push(d); if (d > 0) doorGains++; }
          for (let k = 0; k < 5; k++) { const b = G.cash; HA.paintTile(9, 12, 'floor:wood'); HA.demolishTile(9, 12); const d = G.cash - b; fd.push(d); if (d > 0) floorGains++; }
          // 잘못된 배치(도로/구역 밖) → 코인 차감 0
          const b2 = G.cash;
          const roadTry = HA.tryPlaceItem('COM02', 7, 15, 0);
          const roadDelta = G.cash - b2;
          const noZoneTry = HA.tryPlaceItem('LOB01', 10, 12, 0);
          const noZoneDelta = G.cash - b2;
          // 구역 칠하기/지우기 반복 → 현금 변화 0
          const b3 = G.cash; const z = HA.paintZone('backoffice', 12, 8, 13, 9); const zoneDelta = G.cash - b3; if (z) HA.eraseZone(z.id);
          const b4 = G.cash; const z2 = HA.paintZone('backoffice', 12, 8, 13, 9); if (z2) HA.eraseZone(z2.id);
          const zoneCancelDelta = G.cash - b4;
          return { price, gains, cycles, cashAfterItems, wallGains, doorGains, floorGains, wd: wd, dd: dd, fd: fd, refSum,
            roadTry: !!roadTry, roadDelta: roadDelta, noZoneTry: !!noZoneTry, noZoneDelta: noZoneDelta,
            zoneDelta: zoneDelta, zoneCancelDelta: zoneCancelDelta, cash: G.cash };
        }""")
        print('[2] demolish/cancel:', json.dumps(r2, ensure_ascii=False))
        assert_true(r2.get('gains') == 0 and r2['wallGains'] == 0 and r2['doorGains'] == 0 and r2['floorGains'] == 0, r2)
        assert_true(all(c['delta'] <= 0 for c in r2['cycles']), r2['cycles'])
        assert_true(r2['roadTry'] is False and r2['roadDelta'] == 0, r2)
        assert_true(r2['noZoneTry'] is False and r2['noZoneDelta'] == 0, r2)
        assert_true(r2['zoneDelta'] == 0 and r2['zoneCancelDelta'] == 0, r2)
        assert_true(r2['cash'] == r2['cashAfterItems'] + sum(r2['wd']) + sum(r2['dd']) + sum(r2['fd']), r2)
        report['cash_no_gain'] = {'gains': 0, 'item_delta': r2['cycles'][0]['delta'], 'road_delta': r2['roadDelta'],
                                   'no_zone_delta': r2['noZoneDelta'], 'zone_cancel_delta': r2['zoneCancelDelta']}

        # =====================================================================
        # ③ 서쪽 확장 + 팬 + 줌(0.7/1.0/1.5) 터치 좌표 역투영 회귀
        # =====================================================================
        pg.evaluate("() => { __HA.newEmptyGame(); __HA.G.cash = 90000; }")
        pg.wait_for_timeout(300)
        exp = pg.evaluate("() => { const ok = __HA.expandLand('west'); return { ok: ok, cols: __HA.G.cols, rows: __HA.G.rows, entry: __HA.G.entry, cash: __HA.G.cash }; }")
        print('[3] west expand:', exp)
        assert_true(exp['ok'] is True and exp['cols'] == 26 and exp['entry']['x'] == 13, exp)
        pg.wait_for_timeout(1000)

        rect = pg.evaluate("() => { const r = document.getElementById('viewport').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        vx, vy, vw, vh = rect
        vcx, vcy = vx + vw / 2, vy + vh / 2

        combos = [(0.7, 70, 34), (1.0, -58, 44), (1.5, 38, -48)]
        placements = []
        for (z, pdx, pdy) in combos:
            # pan in build mode (tool=pan)
            pg.click('.mode-btn[data-mode="build"]')
            pg.wait_for_timeout(150)
            pg.mouse.move(vcx, vcy)
            pg.mouse.down()
            pg.mouse.move(vcx + pdx, vcy + pdy, steps=8)
            pg.mouse.up()
            pg.wait_for_timeout(750)
            ppu = set_zoom(pg, 48.0 * z)
            # item tool COM02
            pg.click('.mode-btn[data-mode="item"]')
            pg.wait_for_timeout(200)
            pg.evaluate("() => { const el = document.querySelector('[data-tool=\"item:COM02\"]'); if (el) el.click(); }")
            pg.wait_for_timeout(120)
            cand = pg.evaluate("""() => {
              const v = window.__HA_VIEW3D__; const rect = document.getElementById('viewport').getBoundingClientRect();
              const W = rect.width, H = rect.height; let best = null, bestD = 1e9;
              for (let y = 1; y < __HA.G.rows - 1; y++) for (let x = 0; x < __HA.G.cols - 1; x++) {
                const t = __HA.G.tiles[y][x];
                if (t.floor !== 'grass' || t.wall || t.door) continue;
                if (__HA.itemAt(x, y)) continue;
                const p = v.project(x + 0.5, 0, y + 0.5);
                if (p.x < 70 || p.x > W - 80 || p.y < 175 || p.y > H - 215) continue;
                const dd = Math.hypot(p.x - W / 2, p.y - H / 2);
                if (dd < bestD) { bestD = dd; best = { tx: x, ty: y, sx: p.x, sy: p.y }; }
              }
              if (best) { const tt = v.screenToTile(best.sx, best.sy); best.rt = tt ? (tt.x + ',' + tt.y) : null; }
              return best;
            }""")
            assert_true(cand is not None, 'no candidate tile for zoom %.1f' % z)
            assert_true(cand['rt'] == '%d,%d' % (cand['tx'], cand['ty']), 'round-trip screenToTile mismatch: %s' % cand)
            before = pg.evaluate("() => ({ n: __HA.G.instances.length, cash: __HA.G.cash, ppu: window.__HA_DEBUG__().ppu })")
            price = pg.evaluate("() => __HA.ITEM_BY_ID['COM02'].price")
            pg.mouse.click(vx + cand['sx'], vy + cand['sy'])
            pg.wait_for_timeout(350)
            after = pg.evaluate("""() => { const G = __HA.G; const last = G.instances[G.instances.length - 1];
              return { n: G.instances.length, cash: G.cash, last: last ? { id: last.itemId, x: last.x, y: last.y, state: last.state } : null }; }""")
            misplaced = not (after['n'] == before['n'] + 1 and after['last'] and after['last']['id'] == 'COM02'
                             and after['last']['x'] == cand['tx'] and after['last']['y'] == cand['ty'])
            paid = before['cash'] - after['cash']
            placements.append({'zoom_req': z, 'ppu': round(before['ppu'], 1), 'tile': [cand['tx'], cand['ty']],
                               'sx': round(cand['sx'], 1), 'sy': round(cand['sy'], 1), 'after': after['last'],
                               'paid': paid, 'expect_price': price, 'misplaced': misplaced})
            print('[3] place', placements[-1])
            assert_true(not misplaced, 'misplaced: %s' % placements[-1])
            assert_true(paid == price, 'coin deduction mismatch: %s vs %s' % (paid, price))
            if z == 1.5:
                # 실패 배치: 이미 가구가 있는 같은 타일 재클릭 → 배치 거부 · 코인 차감 0
                b2 = pg.evaluate("() => ({ cash: __HA.G.cash, n: __HA.G.instances.length })")
                pg.mouse.click(vx + cand['sx'], vy + cand['sy'])
                pg.wait_for_timeout(300)
                a2 = pg.evaluate("() => ({ cash: __HA.G.cash, n: __HA.G.instances.length, toast: document.getElementById('toast').textContent })")
                print('[3] occupied retry:', b2, '->', a2)
                assert_true(a2['cash'] == b2['cash'] and a2['n'] == b2['n'], a2)
                report['fail_place_no_charge'] = {'cash_delta': a2['cash'] - b2['cash'], 'toast': a2['toast']}

        report['touch_projection'] = placements
        assert_true(sum(1 for pl in placements if pl['misplaced']) == 0, placements)

        # 두 손가락 제스처 중 배치 0 (COM02 선택 상태 유지)
        two = pg.evaluate("""() => {
          const v = window.__HA_VIEW3D__; const vp = document.getElementById('viewport'); const r = vp.getBoundingClientRect();
          const W = r.width, H = r.height;
          const pts = [];
          for (let y = 2; y < __HA.G.rows - 1 && pts.length < 2; y++) for (let x = 0; x < __HA.G.cols - 1 && pts.length < 2; x++) {
            const t = __HA.G.tiles[y][x]; if (t.floor !== 'grass' || t.wall || t.door || __HA.itemAt(x, y)) continue;
            const p = v.project(x + 0.5, 0, y + 0.5);
            if (p.x < 70 || p.x > W - 90 || p.y < 190 || p.y > H - 230) continue;
            if (pts.some(q => Math.hypot(q.x - p.x, q.y - p.y) < 70)) continue;
            pts.push({ x: r.left + p.x, y: r.top + p.y });
          }
          if (pts.length < 2) return { error: 'not enough fingers points' };
          const G = __HA.G; const n0 = G.instances.length; const c0 = G.cash;
          const mk = (t, id, x, y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: id, pointerType: 'touch', isPrimary: id === 31, clientX: x, clientY: y });
          vp.dispatchEvent(mk('pointerdown', 31, pts[0].x, pts[0].y));
          vp.dispatchEvent(mk('pointerdown', 32, pts[1].x, pts[1].y));
          vp.dispatchEvent(mk('pointermove', 31, pts[0].x - 24, pts[0].y));
          vp.dispatchEvent(mk('pointermove', 32, pts[1].x + 24, pts[1].y));
          vp.dispatchEvent(mk('pointerup', 31, pts[0].x - 24, pts[0].y));
          vp.dispatchEvent(mk('pointerup', 32, pts[1].x + 24, pts[1].y));
          return { n0: n0, n1: G.instances.length, c0: c0, c1: G.cash, pts: pts.length };
        }""")
        print('[3] two-finger:', two)
        assert_true('error' not in two and two['n1'] == two['n0'] and two['c1'] == two['c0'], two)
        report['two_finger_no_place'] = {'instances_delta': two['n1'] - two['n0'], 'cash_delta': two['c1'] - two['c0']}

        # =====================================================================
        # ④ 가구 탭 선택 골드 글로우 + 라벨 clamp (390/360) · 샘플 스크린샷
        # =====================================================================
        pg.evaluate("() => { __HA.newGame(); }")
        pg.wait_for_timeout(900)
        pg.evaluate("() => __HA.simulateSeconds(38)")
        pg.wait_for_timeout(1500)
        for _ in range(4):
            vis = pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')")
            if not vis:
                break
            try:
                pg.click('#modalClose')
            except Exception:
                pg.evaluate("() => { try { closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)
        pg.wait_for_timeout(500)
        # 선택(탭)을 위해 이동/선택 도구로 전환 (테스트 ③에서 가구 도구가 남아 있음)
        pg.click('.mode-btn[data-mode="build"]')
        pg.wait_for_timeout(200)
        d4 = dbg(pg)
        labels = d4.get('labels') or []
        W4, H4 = d4['viewW'], d4['viewH']
        sx, sy = d4['safeX'], d4['safeY']
        print('[4] labels:', json.dumps(labels, ensure_ascii=False)[:600])
        assert_true(len(labels) > 0, 'no labels')
        assert_true(all(l['x0'] >= sx - 0.6 and l['x1'] <= W4 - sx + 0.6 and l['y0'] >= sy - 0.6 and l['y1'] <= H4 - sy + 0.6 for l in labels), labels)
        pg.screenshot(path=SHOTS + '/m31_built_sample.png')
        print('[shot] m31_built_sample.png')

        # 라벨 clamp 강제: 구역 앵커를 화면 왼쪽 가장자리 밖으로 밀어 보기
        cv = pg.evaluate("""() => { const z = __HA.G.zones[0]; const v = window.__HA_VIEW3D__;
          v.centerOnTile(z.x1 + 0.12 + 3.6, z.y1 + 0.12 - 3.6); return { z: z.name, type: z.type }; }""")
        pg.wait_for_timeout(900)
        d4b = dbg(pg)
        lb = d4b.get('labels') or []
        print('[4] edge labels:', json.dumps(lb, ensure_ascii=False)[:600])
        assert_true(all(l['x0'] >= sx - 0.6 and l['x1'] <= d4b['viewW'] - sx + 0.6 and l['y0'] >= sy - 0.6 and l['y1'] <= d4b['viewH'] - sy + 0.6 for l in lb), lb)
        assert_true(d4b['labelClamped'] > 0 and any(l['clamped'] for l in lb), 'no clamp applied: %s' % d4b['labelClamped'])
        report['label_clamp_390'] = {'clamped': d4b['labelClamped'], 'labels_inside': True, 'width': d4b['viewW']}

        # 360px 폭에서도 100% 읽히는지
        pg.set_viewport_size({"width": 360, "height": 780})
        pg.wait_for_timeout(1100)
        d4c = dbg(pg)
        lc = d4c.get('labels') or []
        Wc = d4c['viewW']
        print('[4] 360 labels:', json.dumps(lc, ensure_ascii=False)[:600])
        assert_true(Wc == 360, Wc)
        assert_true(all(l['x0'] >= sx - 0.6 and l['x1'] <= Wc - sx + 0.6 and l['y0'] >= sy - 0.6 and l['y1'] <= d4c['viewH'] - sy + 0.6 for l in lc), lc)
        report['label_clamp_360'] = {'clamped': d4c['labelClamped'], 'labels_inside': True, 'width': Wc}
        pg.set_viewport_size({"width": 390, "height": 844})
        pg.wait_for_timeout(900)

        # 가구 탭 선택 → 골드 글로우
        pg.evaluate("() => { window.__HA_VIEW3D__.centerCamera(); }")
        pg.wait_for_timeout(900)
        target = pg.evaluate("""() => {
          const v = window.__HA_VIEW3D__; const r = document.getElementById('viewport').getBoundingClientRect();
          const W = r.width, H = r.height; let best = null, bestD = 1e9;
          for (const inst of __HA.G.instances) {
            if (inst.state !== 'ready') continue;
            const p = v.project(inst.x + 0.5, 0, inst.y + 0.5);
            if (p.x < 50 || p.x > W - 62 || p.y < 180 || p.y > H - 230) continue;
            const tt = v.screenToTile(p.x, p.y);
            if (!tt) continue;
            const hit = __HA.itemAt(tt.x, tt.y) || __HA.itemAt(inst.x, inst.y);
            if (!hit || hit.uid !== inst.uid) continue;
            const dd = Math.hypot(p.x - W / 2, p.y - H / 2);
            if (dd < bestD) { bestD = dd; best = { uid: inst.uid, item: inst.itemId, x: p.x, y: p.y }; }
          }
          return best;
        }""")
        assert_true(target is not None, 'no selectable item on screen')
        g0 = pg.evaluate("() => window.__HA_DEBUG__().glowFrames")
        pg.mouse.click(vx + target['x'], vy + target['y'])
        pg.wait_for_timeout(600)
        sel = pg.evaluate("""() => ({ glow: window.__HA_DEBUG__().glow, glowFrames: window.__HA_DEBUG__().glowFrames,
            show: document.getElementById('inspectPanel').classList.contains('show'),
            body: document.getElementById('inspectBody').innerText.slice(0, 80) })""")
        print('[4] select:', target, '->', json.dumps(sel, ensure_ascii=False))
        assert_true(sel['glow'] == target['uid'], sel)
        assert_true(sel['glowFrames'] > g0, (g0, sel['glowFrames']))
        assert_true(sel['show'] is True, sel)
        report['select_glow'] = {'uid': target['uid'], 'item': target['item'], 'glowFrames_delta': sel['glowFrames'] - g0}

        # =====================================================================
        # ⑥ 시간대 틴트(낮/노을/밤) 픽셀 비교 + 노을 선택 스크린샷
        # =====================================================================
        def mean_rgb():
            return pg.evaluate("""() => {
              const d = window.__HA_DEBUG__(); const cv = document.getElementById('m3Canvas'); const c = cv.getContext('2d');
              const im = c.getImageData(0, 0, cv.width, cv.height).data;
              let r = 0, g = 0, b = 0, n = 0;
              for (let i = 0; i < im.length; i += 4 * 137) { r += im[i]; g += im[i + 1]; b += im[i + 2]; n++; }
              return { hour: d.hour, r: Math.round(r / n * 10) / 10, g: Math.round(g / n * 10) / 10, b: Math.round(b / n * 10) / 10, n: n };
            }""")

        tint = {}
        for key, hr in [('morning', 8.5), ('noon', 12.0), ('sunset', 17.9), ('night', 21.5)]:
            pg.evaluate("(h) => window.__HA_VIEW3D__.setHourOverride(h)", hr)
            pg.wait_for_timeout(500)
            tint[key] = mean_rgb()
            print('[6] tint', key, tint[key])
        assert_true(tint['sunset']['r'] - tint['sunset']['b'] > tint['noon']['r'] - tint['noon']['b'] + 10, tint)
        assert_true(tint['sunset']['r'] > tint['noon']['r'] + 15 and tint['sunset']['b'] < tint['noon']['b'], tint)
        assert_true(tint['night']['b'] > tint['night']['r'] + 8, tint)
        assert_true((tint['night']['r'] + tint['night']['g'] + tint['night']['b']) < 0.82 * (tint['noon']['r'] + tint['noon']['g'] + tint['noon']['b']), tint)
        report['tint'] = tint

        # 노을 + 선택 골드 글로우 클로즈업 스크린샷
        pg.evaluate("() => { try { document.getElementById('inspectClose').click(); } catch (e) {} }")
        inst_uid = target['uid']
        pg.evaluate("""(uid) => { const v = window.__HA_VIEW3D__; const inst = __HA.instByUid(uid);
          v.centerOnTile(inst.x + 1.0, inst.y + 0.6); v.setHourOverride(17.9);
          const cur = v.debug().ppu; if (cur < 62) v.zoomStep(cur / 62); }""", inst_uid)
        pg.wait_for_timeout(1100)
        pre = pg.evaluate("() => ({ glow: window.__HA_DEBUG__().glow, gf: window.__HA_DEBUG__().glowFrames, ppu: window.__HA_DEBUG__().ppu, hour: window.__HA_DEBUG__().hour })")
        pg.wait_for_timeout(300)
        post = pg.evaluate("() => ({ glow: window.__HA_DEBUG__().glow, gf: window.__HA_DEBUG__().glowFrames })")
        print('[6] sunset selected:', pre, post)
        assert_true(pre['glow'] == inst_uid and post['gf'] > pre['gf'], (pre, post))
        assert_true(abs(pre['hour'] - 17.9) < 0.2, pre)
        pg.screenshot(path=SHOTS + '/m31_sunset_selected.png')
        print('[shot] m31_sunset_selected.png')
        pg.evaluate("() => window.__HA_VIEW3D__.setHourOverride(-1)")

        # =====================================================================
        # ⑤ 아틀라스 압축 용량 / 디코딩 메모리 기록
        # =====================================================================
        d5 = dbg(pg)
        ainfo = d5['atlasesInfo']
        files = sorted(glob.glob(os.path.join(ROOT, 'm3_atlas_*.webp')))
        fsize = {os.path.basename(f): os.path.getsize(f) for f in files}
        rows = []
        for a in ainfo:
            rows.append({'file': a['file'], 'w': a['w'], 'h': a['h'],
                         'compressed_bytes': fsize.get(a['file'], 0),
                         'decoded_bytes': a['bytes'],
                         'decoded_mb': round(a['bytes'] / (1024 * 1024), 2)})
        tot_c = sum(r['compressed_bytes'] for r in rows)
        tot_d = sum(r['decoded_bytes'] for r in rows)
        print('[5] atlas rows:', json.dumps(rows, ensure_ascii=False))
        print('[5] total compressed = %d bytes (%.1f KB) · decoded = %d bytes (%.2f MB)' % (tot_c, tot_c / 1024, tot_d, tot_d / 1024 / 1024))
        assert_true(len(rows) == 5 and all(r['w'] > 0 and r['h'] > 0 for r in rows), rows)
        assert_true(d5['imgLoaded'] == 5 and d5['imgFailed'] == 0, d5)
        report['atlas_memory'] = {'rows': rows, 'total_compressed_bytes': tot_c, 'total_decoded_bytes': tot_d,
                                  'total_compressed_kb': round(tot_c / 1024, 1), 'total_decoded_mb': round(tot_d / 1024 / 1024, 2)}
        with open(os.path.join(DATA, 'm31_atlas_memory.json'), 'w', encoding='utf-8') as f:
            json.dump(report['atlas_memory'], f, ensure_ascii=False, indent=2)

        # 페이지 크기 등 기타
        report['page_bytes'] = os.path.getsize(os.path.join(ROOT, 'index.html'))

        print('[errs]', len(errs), errs[:3])
        assert_true(len(errs) == 0, errs[:3])
        b.close()
    srv.shutdown()
    with open(os.path.join(DATA, 'm31_qa_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print('[m31_qa] ALL PASS')


if __name__ == '__main__':
    main()
