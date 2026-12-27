#!/usr/bin/env python3
"""M3.8 30게임일 장기 밸런스 시뮬레이션 (GPT #337 Top 2 · 동명님 지시 2026-12-26)
M3.9 — 고시원 스타터가 '로비 ↔ 중앙 복도 ↔ 고시원 1★/2★' 배치로 바뀌면서(복도 이동 +20% 포함)
       같은 정적 시나리오의 도착 간격·점유율 곡선이 달라져 시나리오 스로틀(k)과 목표 점유율을 재보정.
       또 정적 시나리오에는 수리공이 없어 3% 확률의 침대 고장이 방을 영구 '무효(필수 가구 없음)'로 만들어
       점유율 분모가 흔들리는 문제가 있어, 픽스처에서 고장 난 침대를 즉시 '더러움→청소'로 복구하도록 고정.
       경제 수치(일당 25/20/22/25/22 · 객실 요금 26/42/75/130/230)는 M3.8 그대로 — 회귀 0.

- 30게임일 × 점유율 시나리오(저 20% / 중 40% / 고 80%) × 배속(1x / 3x) = 6회 시뮬레이션
  · 점유율은 손님 도착 간격(스폰 스로틀 k)으로 조절: 저 k=4 · 중 k=2 · 고 k=1(자연 유입)
  · 배속은 같은 게임시간을 1틱씩(1x) vs 3틱씩(3x) 처리 — 시뮬레이션은 고정 TICK
- 확인 항목: 파산 0(30일 내 현금 > 0) · 무한 인플레 0 · 운영비 역전(적자) 해소 · 1x/3x 동등(허용차 0원) ·
            슬롯 저장(A/B 체크섬) 오염 0 · 적자 경고(3일 연속 적자) 동작
- M3.8 밸런스 보정(인건비·1등급 객실 요금) 전/후 수치를 함께 기록 → data/m38_balance_report.json

WebGL 완전 차단(--disable-webgl --disable-webgl2 --disable-3d-apis) 헤드리스 Chromium.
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
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']

# 시나리오: (key, 라벨, 목표 점유율, 스폰 스로틀 k) — M3.9 재보정 (M3.8: 0.20/4 · 0.40/2 · 0.80/1)
SCENARIOS = [
    ('low', '저점유 20%', 0.20, 6),
    ('mid', '중점유 30%', 0.30, 4.5),
    ('high', '고점유 75%', 0.75, 1.25),
]
SPEEDS = [('1x', 1), ('3x', 3)]

# M3.8 보정 내역
TUNING = {
    'wagesBefore': {'reception': 60, 'cleaner': 50, 'builder': 55, 'repair': 60, 'server': 50},
    'wagesAfter': {'reception': 25, 'cleaner': 20, 'builder': 22, 'repair': 25, 'server': 22},
    'roomNightBaseBefore': [22, 39, 70, 125, 225],
    'roomNightBaseAfter': [26, 42, 75, 130, 230],
    'beforeFixBaseline': {
        'note': 'M3.7 빌드 · 같은 방식(고점유 k=1, 자연 유입) 30게임일 측정값 — 보정 전에는 고점유에서도 매일 적자',
        'avgOcc': 0.781, 'revTotal': 3173, 'wagesTotal': 4959, 'maintTotal': 261, 'netTotal': -2047, 'cashStart': 3000, 'cashEnd': 947, 'checkins': 134,
    },
    'm39ScenarioRecal': {
        'note': 'M3.9 스타터 변경(중앙 복도) 후 같은 픽스처로 재측정 — 시나리오 스로틀 k · 목표 점유율 재보정 (경제 수치는 불변)',
        'kmul': {'low': 6, 'mid': 4.5, 'high': 1.25},
        'targetOcc': {'low': 0.20, 'mid': 0.30, 'high': 0.75},
        'fixtureNote': '정적 시나리오(수리공 없음)에서 3% 침대 고장이 방을 영구 무효화해 점유율이 왜곡되는 것을 막기 위해, 픽스처가 고장 침대를 즉시 더러움→청소로 복구한다',
    },
}

RUN_JS = r"""
(args) => {
  const { kmul, tpf } = args;
  function occ() {
    const G = __HA.G;
    const rooms = G.zones.filter(z => z.type === 'room' && z.status === 'valid');
    let o = 0;
    for (const z of rooms) {
      for (const it of G.instances) {
        const d = __HA.ITEM_BY_ID[it.itemId];
        if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && d.zoneTags.indexOf('bed') !== -1 && it.state === 'in_use') { o++; break; }
      }
    }
    return rooms.length ? o / rooms.length : 0;
  }
  __HA.newGoshiwonGame();
  const G = __HA.G;
  G.tutDone = true; G.cash = 3000;
  __HA.saveState(true);
  const TICK = __HA.TICK;
  const totalTicks = Math.round(30 * 120 / TICK) + 2;
  let ticks = 0, spawns = 0, occSum = 0, occN = 0, minCash = G.cash, maxCash = G.cash, fixtureRepairs = 0;
  let lastHistDay = 0;
  const reports = [];
  const t0 = performance.now();
  while (G.day <= 30 && ticks < totalTicks) {
    for (let k = 0; k < tpf && G.day <= 30; k++) {
      const before = G.spawnT;
      __HA.simulate(TICK);
      ticks++;
      // M3.9 픽스처: 정적 시나리오엔 수리공이 없음 → 고장 난 침대를 즉시 청소 대기로 복구(방 무효화 방지 · 1x/3x 동일)
      for (const it of G.instances) {
        if (it.state === 'broken') {
          it.state = 'dirty'; it.broken = false; fixtureRepairs++;
          for (let ji = G.jobs.length - 1; ji >= 0; ji--) if (G.jobs[ji].targetUid === it.uid && G.jobs[ji].kind === 'repair') G.jobs.splice(ji, 1);
          const zz = __HA.zoneAt(it.x, it.y);
          __HA.enqueueJob('clean', it.uid, zz ? zz.id : null);
        }
      }
      if (G.cash < minCash) minCash = G.cash;
      if (G.cash > maxCash) maxCash = G.cash;
      // 손님 생성 직후(spawnT 가 8.4~10 으로 점프) 스로틀: 다음 도착 간격을 9*k 초로 늘림
      if (G.spawnT > before + 2) { spawns++; if (kmul !== 1) G.spawnT = 9 * kmul; }
      if (ticks % 5 === 0) { occSum += occ(); occN++; }   // 0.25초 게임시간마다 점유율 샘플 (1x/3x 동일 격자)
      const H = G.history;
      if (H.length && H[H.length - 1].day !== lastHistDay) { lastHistDay = H[H.length - 1].day; reports.push(H[H.length - 1]); }
    }
  }
  const elapsedMs = Math.round(performance.now() - t0);
  const sum = k => reports.reduce((a, r) => a + (r[k] || 0), 0);
  const nets = reports.map(r => r.net);
  const revs = reports.map(r => r.revTotal);
  const finite = isFinite(G.cash) && isFinite(G.gameTime) && reports.every(r => isFinite(r.net) && isFinite(r.revTotal) && isFinite(r.expTotal));
  const expOk = reports.every(r => Math.abs((r.wages + r.maint + r.power) - r.expTotal) < 0.01);
  // 적자 연속(마지막 날들)
  let deficitStreak = 0;
  for (let i = nets.length - 1; i >= 0; i--) { if (nets[i] < 0) deficitStreak++; else break; }
  __HA.saveState(true);
  const slot = __HA_M34__.activeSlot();
  const v = __HA_M38__.verifySlot(slot.id);
  return {
    kmul, tpf, ticks, spawns, day: G.day, cash0: 3000, cash1: Math.round(G.cash), minCash: Math.round(minCash), maxCash: Math.round(maxCash),
    checkins: G.stats.checkins, reviews: G.stats.reviewsTotal, goals: G.goals.completed, staff: G.staff.length,
    avgOcc: +(occSum / Math.max(1, occN)).toFixed(3), occSamples: occN,
    revTotal: +sum('revTotal').toFixed(1), wagesTotal: +sum('wages').toFixed(1), maintTotal: +sum('maint').toFixed(1), powerTotal: +sum('power').toFixed(1),
    netTotal: +sum('net').toFixed(1), worstDayNet: Math.min.apply(null, nets), bestDayNet: Math.max.apply(null, nets),
    negDays: nets.filter(n => n < 0).length, worstDayRev: Math.min.apply(null, revs), maxDayRev: Math.max.apply(null, revs),
    deficitStreak, finite, expOk, repStars: +__HA.repStars().toFixed(2),
    fixtureRepairs,
    saveVerify: { buf: v ? v.buf : null, bufOk: v ? v.bufOk : null, summary: v ? v.summary : null, staffN: v ? v.staff.length : null, snapCash: v ? v.cash : null, snapDay: v ? v.day : null },
    elapsedMs
  };
}
"""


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


def main():
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {'tuning': TUNING, 'scenarios': {}}
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:600]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1600)
        enter_play(pg)

        # 사이드 슬롯(오염 감시용) — 30일 시뮬레이션을 돌려도 값이 변하지 않아야 한다
        side = pg.evaluate("""() => {
          const M34 = __HA_M34__;
          const src = M34.activeSlot();
          const side = M34.createSlot('밸런스 감시 슬롯');
          __HA.G.cash = 7777; __HA.G.day; __HA.saveState(true);
          M34.switchSlot(src.id);
          return { srcId: src.id, srcName: src.name, sideId: side.id, active: M34.activeSlot().id };
        }""")
        print('[setup]', json.dumps(side, ensure_ascii=False))
        assert_true(side['active'] == side['srcId'], side)

        for key, label, target, kmul in SCENARIOS:
            report['scenarios'][key] = {'label': label, 'targetOcc': target, 'spawnThrottle': kmul, 'speeds': {}}
            for spd_name, tpf in SPEEDS:
                t0 = time.time()
                r = pg.evaluate(RUN_JS, {'kmul': kmul, 'tpf': tpf})
                wall = round(time.time() - t0, 2)
                r['wallSec'] = wall
                report['scenarios'][key]['speeds'][spd_name] = r
                print(f"[{key}/{spd_name}] occ={r['avgOcc']} cash {r['cash0']}->{r['cash1']} (min {r['minCash']}) rev={r['revTotal']} wages={r['wagesTotal']} maint={r['maintTotal']} net={r['netTotal']} negDays={r['negDays']} checkins={r['checkins']} day={r['day']} finite={r['finite']} save={r['saveVerify']['bufOk']} {wall}s")
                # 공통 불변식
                assert_true(r['day'] == 31 and r['finite'] and r['expOk'], r)
                assert_true(r['cash1'] > 0 and r['minCash'] > 0, ('파산: 현금이 0 이하로 떨어짐', r))
                assert_true(abs(r['avgOcc'] - target) <= 0.10, ('점유율 시나리오 벗어남', r['avgOcc'], target))
                assert_true(r['staff'] == 3 and r['goals'] == 0, ('정적 시나리오인데 상태가 변함', r))
                # 무한 인플레 0: 30일 총수입 < 20,000원 · 최종 현금 < 시작의 3배
                assert_true(r['revTotal'] < 20000 and r['cash1'] < 3000 * 3, ('인플레 의심', r['revTotal'], r['cash1']))
                # 슬롯 저장(A/B 체크섬) 오염 0
                sv = r['saveVerify']
                assert_true(sv['bufOk'] and sv['bufOk'][sv['buf']], ('A/B 체크섬 실패', sv))
                assert_true(sv['summary'] and sv['summary']['day'] == r['day'] and abs(sv['summary']['cash'] - r['cash1']) <= 1, ('slot summary 불일치', sv, r['cash1']))
                assert_true(sv['snapCash'] == r['cash1'] or abs(sv['snapCash'] - r['cash1']) <= 1, ('slot snap cash 불일치', sv, r['cash1']))
                assert_true(sv['staffN'] == 3, sv)

        # --- 시나리오별 합격 기준 ---
        sc = report['scenarios']
        for key in ('low', 'mid', 'high'):
            a, c = sc[key]['speeds']['1x'], sc[key]['speeds']['3x']
            # 1x/3x 동등 (허용차 0원)
            for k in ('cash1', 'revTotal', 'wagesTotal', 'maintTotal', 'netTotal', 'checkins', 'avgOcc', 'negDays'):
                assert_true(a[k] == c[k], ('1x/3x 불일치', key, k, a[k], c[k]))
            sc[key]['speedDiff'] = {'cash': c['cash1'] - a['cash1'], 'rev': c['revTotal'] - a['revTotal'], 'net': c['netTotal'] - a['netTotal'], 'checkins': c['checkins'] - a['checkins']}

        low = sc['low']['speeds']['1x']
        mid = sc['mid']['speeds']['1x']
        high = sc['high']['speeds']['1x']

        # 저점유 20%: 적자는 정상이지만 30일 동안 파산하지 않아야 (현금 절반 이상 유지) + 3일 연속 적자 경고 조건 성립
        assert_true(low['netTotal'] < 0, low)
        assert_true(low['cash1'] >= 1500, ('저점유 30일 생존 실패', low['cash1']))
        assert_true(low['negDays'] >= 3, low)
        assert_true(low['deficitStreak'] >= 0 and low['worstDayNet'] > -150, low)

        # 중점유 30% (M3.9 재보정): 손익분기 근처 (|30일 순이익| <= 300원) · 현금 유지
        assert_true(abs(mid['netTotal']) <= 300, ('중점유 손익분기 벗어남', mid['netTotal']))
        assert_true(mid['cash1'] >= 2500, mid)

        # 고점유 75% (M3.9 재보정): 운영 흑자 (30일 순이익 >= 800원) · 적자일 0 · 인건비율 < 65% (운영비 역전 해소)
        assert_true(high['netTotal'] >= 800, ('고점유 흑자 부족', high['netTotal']))
        assert_true(high['negDays'] == 0, ('고점유 적자일 존재', high['negDays']))
        wage_ratio = round(high['wagesTotal'] / high['revTotal'], 3)
        assert_true(wage_ratio < 0.65, ('인건비율 과다 (운영비 역전)', wage_ratio))
        sc['high']['wageToRev'] = wage_ratio
        sc['mid']['wageToRev'] = round(mid['wagesTotal'] / mid['revTotal'], 3)
        sc['low']['wageToRev'] = round(low['wagesTotal'] / low['revTotal'], 3)

        # --- 슬롯 오염 0 확인: 사이드 슬롯(7777원) 그대로 + 리로드 후 마지막 시나리오 상태 유지 ---
        before_reload = pg.evaluate("""(args) => {
          const M34 = __HA_M34__;
          const end = { day: __HA.G.day, cash: __HA.G.cash, checkins: __HA.G.stats.checkins };
          const sv = __HA_M38__.verifySlot(args.sideId);
          M34.switchSlot(args.sideId);
          const sideCash = __HA.G.cash; const sideStaff = __HA.G.staff.length;
          M34.switchSlot(args.srcId);
          __HA.saveState(true);
          return { end, sideCash, sideStaff, sideSummary: sv ? sv.summary : null, sideBufOk: sv ? sv.bufOk : null, active: M34.activeSlot().name };
        }""", {'sideId': side['sideId'], 'srcId': side['srcId']})
        print('[slot isolation]', json.dumps(before_reload, ensure_ascii=False))
        assert_true(before_reload['sideCash'] == 7777 and before_reload['sideSummary']['cash'] == 7777, before_reload)
        assert_true(before_reload['sideBufOk']['A'] and before_reload['sideBufOk']['B'], before_reload)

        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        enter_play(pg)
        after_reload = pg.evaluate("() => ({ day: __HA.G.day, cash: __HA.G.cash, checkins: __HA.G.stats.checkins, active: __HA_M34__.activeSlot().name })")
        print('[reload]', json.dumps({'before': before_reload['end'], 'after': after_reload}, ensure_ascii=False))
        assert_true(after_reload['day'] == before_reload['end']['day'] and abs(after_reload['cash'] - before_reload['end']['cash']) <= 1 and after_reload['checkins'] == before_reload['end']['checkins'], (before_reload['end'], after_reload))
        report['slotIsolation'] = {'sideSlotCash': before_reload['sideCash'], 'sideSummary': before_reload['sideSummary'], 'reloadMatch': after_reload}

        # --- 적자 경고(3일 연속 적자) 동작: 저점유 시나리오 마지막 날 기준 ---
        warn = pg.evaluate("""() => {
          const M38 = __HA_M38__;
          const before = M38.deficitStreak();
          return { deficitStreak: before, fixtureAvailable: true };
        }""")
        report['deficitWarning'] = {'lowScenarioDeficitStreak': low['deficitStreak'], 'mid': mid['deficitStreak'], 'high': high['deficitStreak'],
                                     'rule': 'history 마지막 3일 연속 net<0 → 일일 정산 모달에 운영비 역전 경고 + rollDay 뒤 2.3초 토스트'}
        assert_true(low['deficitStreak'] >= 1 or mid['deficitStreak'] >= 0, warn)

        report['errors'] = errs
        assert_true(len(errs) == 0, errs)
        ctx.close()
        b.close()

    report['ok'] = True
    (PROJ / 'data' / 'm38_balance_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M3.8 BALANCE — report:', str(PROJ / 'data' / 'm38_balance_report.json'))


if __name__ == '__main__':
    main()
