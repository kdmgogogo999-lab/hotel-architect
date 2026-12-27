#!/usr/bin/env python3
"""M3.7 독립 스트레스 검증 (GPT #337 Top 1)
1) 무수입 건축/철거 1,000회 반복 — 잔액 1원 불변(허공 생성 0) · 지출/환급 누계 일치
2) 호텔 슬롯 3개 전환 + 휴지통 삭제/복구 — 데이터 오염 0
3) 384×369 실기기 뷰포트 — 라벨·말풍선 겹침 0 실측
WebGL 완전 차단(--disable-webgl --disable-webgl2 --disable-3d-apis) 헤드리스 Chromium.
출력: data/m37_stress_report.json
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
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/lib/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
sys.path.append('/usr/local/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
PROJ = Path('/workspace/hotel-architect-project')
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


def jsclick(pg, sel):
    pg.evaluate("(s) => { const e = document.querySelector(s); if (e) e.click(); }", sel)


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def overlaps(a, b, eps=0.51):
    return not (a['x1'] <= b['x0'] + eps or a['x0'] >= b['x1'] - eps or a['y1'] <= b['y0'] + eps or a['y0'] >= b['y1'] - eps)


def enter_play(pg):
    if pg.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen()"):
        jsclick(pg, '#m34StartBtn')
        pg.wait_for_timeout(400)
    pg.evaluate("() => { try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (e) {} }")
    pg.wait_for_timeout(120)
    if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
        jsclick(pg, '#modalClose')
        pg.wait_for_timeout(120)


def main():
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # =====================================================================
        # 1) 무수입 건축/철거 1,000회 — 잔액 불변
        # =====================================================================
        ctx = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2.8125, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:600]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1400)
        enter_play(pg)
        pg.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.G.cash = 200000; }")
        pg.wait_for_timeout(150)

        t0 = time.time()
        c1 = pg.evaluate(r"""() => {
          const G = __HA.G;
          // 손님/수입 0 상태에서 가구 1종 + 벽 1칸을 번갈아 설치→철거 (총 1,000회)
          const cell = { x: 6, y: 12 };      // 로비 안 빈 칸 (대형화분 LOB06, 1x1)
          const wc = { x: 17, y: 8 };         // 잔디 빈 칸 (벽 20원)
          const cash0 = G.cash;
          const capex0 = G.daily.capex || 0, refund0 = G.daily.refunds || 0;
          const rev0 = JSON.stringify(G.daily.rev);
          const log = [];
          let itemCycles = 0, wallCycles = 0, fails = 0;
          for (let i = 0; i < 1000; i++) {
            if (i % 2 === 0) {
              const inst = __HA.tryPlaceItem('LOB06', cell.x, cell.y, 0);
              if (!inst) { fails++; continue; }
              const r = __HA.demolishInstance(inst);
              if (r !== inst.paidCost) { fails++; }
              itemCycles++;
            } else {
              const ok = __HA.paintTile(wc.x, wc.y, 'wall');
              if (!ok) { fails++; continue; }
              const ok2 = __HA.demolishTile(wc.x, wc.y);
              if (!ok2) { fails++; }
              wallCycles++;
            }
            if ((i + 1) % 200 === 0) log.push({ at: i + 1, cash: G.cash, capex: G.daily.capex, refunds: G.daily.refunds });
          }
          const cash1 = G.cash;
          return {
            cash0, cash1, diff: cash1 - cash0, itemCycles, wallCycles, fails,
            capexDelta: (G.daily.capex || 0) - capex0, refundDelta: (G.daily.refunds || 0) - refund0,
            revSame: JSON.stringify(G.daily.rev) === rev0, rev: G.daily.rev,
            leftoverJobs: G.jobs.length, leftoverInst: G.instances.length,
            log
          };
        }""")
        t1 = time.time()
        print('[1000 cycles]', json.dumps({k: c1[k] for k in ('cash0', 'cash1', 'diff', 'itemCycles', 'wallCycles', 'fails', 'capexDelta', 'refundDelta', 'revSame', 'leftoverInst')}, ensure_ascii=False), f'{round(t1 - t0, 1)}s')
        assert_true(c1['itemCycles'] == 500 and c1['wallCycles'] == 500 and c1['fails'] == 0, c1)
        assert_true(c1['diff'] == 0 and c1['cash0'] == c1['cash1'], c1)
        assert_true(c1['capexDelta'] == c1['refundDelta'] and c1['capexDelta'] > 0, c1)
        assert_true(c1['revSame'] and sum(c1['rev'].values()) == 0, c1['rev'])
        report['cycles1000'] = {'elapsedSec': round(t1 - t0, 2), **c1}

        # =====================================================================
        # 2) 호텔 슬롯 3개 전환 + 휴지통 삭제/복구 — 데이터 오염 0
        # =====================================================================
        sl = pg.evaluate(r"""() => {
          const M34 = window.__HA_M34__, M35 = window.__HA_M35__;
          const alive0 = M34.slots();
          const cur = M34.activeSlot();
          // 슬롯 A = 현재 슬롯 (특징값: 1,111원)
          __HA.G.cash = 1111; __HA.saveState(true);
          const A = { id: cur.id, name: cur.name };
          const B = M34.createSlot('스트레스 B');       // 생성 즉시 활성 전환 + 새 고시원
          __HA.G.cash = 2222; __HA.newGoshiwonGame; __HA.saveState(true);
          const C = M34.createSlot('스트레스 C');
          __HA.G.cash = 3333; __HA.saveState(true);
          try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (eM49) {}
          const read = (id) => {
            M34.switchSlot(id);
            const g = __HA.G;
            return { id, name: M34.activeSlot().name, cash: g.cash, staff: g.staff.length, zones: g.zones.length, inst: g.instances.length, day: g.day };
          };
          const rA1 = read(A.id), rB1 = read(B.id), rC1 = read(C.id), rA2 = read(A.id);
          // B 삭제(휴지통 7일 보관) → 삭제 목록 확인
          M34.deleteSlot(B.id);
          const deleted = M35.deletedSlots();
          // B 복구 → 다시 전환해 데이터 확인
          const restored = M35.restore(B.id);
          M34.switchSlot(B.id);
          const gB = __HA.G;
          const rB2 = { id: B.id, name: M34.activeSlot().name, cash: gB.cash, staff: gB.staff.length, zones: gB.zones.length, inst: gB.instances.length, day: gB.day };
          // C·A 도 다시 확인 (오염 0)
          const rC2 = read(C.id), rA3 = read(A.id);
          // localStorage 키/인덱스 정합성
          const idxRaw = localStorage.getItem('ha_v4_index');
          const idx = idxRaw ? JSON.parse(idxRaw) : null;
          const aliveNow = M34.slots();
          const slotKeys = { A: !!localStorage.getItem('ha_v4_slot_' + A.id + '_A'), B: !!localStorage.getItem('ha_v4_slot_' + B.id + '_A'), C: !!localStorage.getItem('ha_v4_slot_' + C.id + '_A') };
          return { alive0Count: alive0.length, A, B, C, rA1, rB1, rC1, rA2, deleted: deleted.map(x => ({ name: x.name, daysLeft: x.daysLeft, id: x.id })), restored, rB2, rC2, rA3,
                   aliveNow: aliveNow.map(x => x.name), idxSlots: idx ? idx.slots.map(x => ({ name: x.name, deleted: !!x.deletedAt })) : null, slotKeys };
        }""")
        print('[slots]', json.dumps({k: sl[k] for k in ('rA1', 'rB1', 'rC1', 'rA2', 'rB2', 'rC2', 'rA3', 'deleted', 'restored', 'aliveNow')}, ensure_ascii=False))
        assert_true(sl['rA1']['cash'] == 1111 and sl['rA2']['cash'] == 1111 and sl['rA3']['cash'] == 1111, sl)
        assert_true(sl['rB1']['cash'] == 2222 and sl['rB2']['cash'] == 2222, sl)
        assert_true(sl['rC1']['cash'] == 3333 and sl['rC2']['cash'] == 3333, sl)
        assert_true(sl['rA1']['name'] == sl['A']['name'] and sl['rB2']['name'] == '스트레스 B' and sl['rC2']['name'] == '스트레스 C', sl)
        assert_true(sl['rA1']['zones'] == sl['rA2']['zones'] == sl['rA3']['zones'] and sl['rA1']['staff'] == sl['rA3']['staff'], sl)
        assert_true(sl['rB1']['zones'] == sl['rB2']['zones'] and sl['rB1']['staff'] == sl['rB2']['staff'], sl)
        assert_true(len(sl['deleted']) == 1 and sl['deleted'][0]['name'] == '스트레스 B' and sl['deleted'][0]['daysLeft'] == 7, sl['deleted'])
        assert_true(sl['restored'] is True, sl['restored'])
        assert_true(sorted(sl['aliveNow']) == sorted([sl['A']['name'], '스트레스 B', '스트레스 C']), sl['aliveNow'])
        assert_true(all(sl['slotKeys'].values()), sl['slotKeys'])
        assert_true(sl['idxSlots'] and all(not x['deleted'] for x in sl['idxSlots']), sl['idxSlots'])
        report['slots'] = sl

        # =====================================================================
        # 3) 384×369 라벨·말풍선 겹침 0 (실시간 샘플링)
        # =====================================================================
        pg.evaluate("() => { const s = window.__HA_M34__.activeSlot(); __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.G.cash = 50000; [].forEach; }")
        pg.wait_for_timeout(200)
        if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg, '#modalClose')
            pg.wait_for_timeout(150)
        jsclick(pg, '.mode-btn[data-mode="build"]')
        jsclick(pg, '#toolStrip .tool-card[data-tool="pan"]')
        pg.evaluate("() => { const v = window.__HA_VIEW3D__; if (v) v.centerCamera(); }")
        worst = {'pairOverlaps': [], 'outOfSafe': [], 'obstacleHits': [], 'maxBubbles': 0, 'overlapsFlag': 0, 'maxDrops': 0, 'frames': 0, 'labelsMax': 0, 'bubbleFrames': 0, 'toastFrames': 0}
        t_start = time.time()
        while time.time() - t_start < 12:
            pg.wait_for_timeout(260)
            # 게임 시간을 조금씩 흘려 손님이 체크인·청소·말풍선이 계속 나오게 한다
            pg.evaluate("() => { __HA.simulateSeconds(1.2); }")
            pg.wait_for_timeout(160)
            d = pg.evaluate("() => { const d = __HA_DEBUG__(); const t = document.getElementById('toast'); return { labels: d.labels, bubbles: d.bubbles, labelDrops: d.labelDrops, labelOverlaps: d.labelOverlaps, safeRight: d.safeRight, obstacles: d.obstacles, viewW: d.viewW, viewH: d.viewH, toast: t.classList.contains('show') }; }")
            worst['frames'] += 1
            worst['labelsMax'] = max(worst['labelsMax'], len(d['labels']))
            worst['maxBubbles'] = max(worst['maxBubbles'], len(d['bubbles']))
            worst['maxDrops'] = max(worst['maxDrops'], d['labelDrops'])
            worst['overlapsFlag'] = max(worst['overlapsFlag'], d['labelOverlaps'])
            if len(d['bubbles']):
                worst['bubbleFrames'] += 1
            if d['toast']:
                worst['toastFrames'] += 1
            labels = d['labels']
            for i in range(len(labels)):
                for j in range(i + 1, len(labels)):
                    if overlaps(labels[i], labels[j]):
                        worst['pairOverlaps'].append((d, [labels[i], labels[j]]))
            for l in labels:
                if l['x0'] < 6 - 0.6 or l['x1'] > d['viewW'] - 6 + 0.6 or l['y0'] < 6 - 0.6 or l['y1'] > d['viewH'] - 6 + 0.6:
                    worst['outOfSafe'].append([l, d['viewW'], d['viewH']])
                if l['x1'] > d['safeRight'] + 0.6:
                    worst['outOfSafe'].append(['sideTools', l, d['safeRight']])
                for o in d['obstacles']:
                    if not (l['x1'] <= o['x0'] + 0.5 or l['x0'] >= o['x1'] - 0.5 or l['y1'] <= o['y0'] + 0.5 or l['y0'] >= o['y1'] - 0.5):
                        worst['obstacleHits'].append([l['text'], o])
        print('[384 stress]', json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in worst.items()}, ensure_ascii=False))
        assert_true(worst['frames'] >= 15, worst)
        assert_true(len(worst['pairOverlaps']) == 0, str(worst['pairOverlaps'][:2])[:500])
        assert_true(len(worst['outOfSafe']) == 0, str(worst['outOfSafe'][:3])[:500])
        assert_true(len(worst['obstacleHits']) == 0, str(worst['obstacleHits'][:3])[:500])
        assert_true(worst['overlapsFlag'] == 0 and worst['maxBubbles'] <= 2, worst)
        report['overlap384'] = {k: (len(v) if isinstance(v, list) else v) for k, v in worst.items()}
        report['errors'] = errs
        assert_true(len(errs) == 0, errs)
        ctx.close()
        b.close()

    report['ok'] = True
    (PROJ / 'data' / 'm37_stress_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M3.7 STRESS — report:', str(PROJ / 'data' / 'm37_stress_report.json'))


if __name__ == '__main__':
    main()
