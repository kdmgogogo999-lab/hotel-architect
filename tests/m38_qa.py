#!/usr/bin/env python3
"""M3.8 QA — 가상 FA 이적 시장 · 2스테이지 지점 간 직원 이적 · 첫 5분 감정 곡선.
WebGL 완전 차단(--disable-webgl --disable-webgl2 --disable-3d-apis) 헤드리스 Chromium.
출력: data/m38_qa_report.json · screenshots/m38_fa_market.png · m38_branch_transfer.png
"""
import os
import re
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


def main():
    os.makedirs(SHOTS, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # =====================================================================
        # A. 390×844 — FA 시장(매각 2단계·등록·스카우트·가드) · 지점 이적(2스테이지)
        # =====================================================================
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:600]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1600)
        enter_play(pg)

        d0 = pg.evaluate("() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__; return { mode: d.mode, build: d.build, imgLoaded: d.imgLoaded, imgFailed: d.imgFailed, atlases: d.atlases, frames: d.frames, diagBuild: g.build }; }")
        print('[boot]', json.dumps(d0, ensure_ascii=False))
        assert_true(d0['mode'] == '3d-iso' and BUILD_RE.match(d0['build']) and build_ver(d0['build']) >= (3, 8) and BUILD_RE.match(d0['diagBuild']), d0)  # M3.9~M4.x: 버전 단언 유연화
        assert_true(d0['imgLoaded'] == d0['atlases'] == 7 and d0['imgFailed'] == 0 and d0['frames'] == 1665, d0)
        report['boot'] = d0

        # 진단 모달 정직 표기
        diag = pg.evaluate("() => { window.__HA_DIAG_OPEN__(); const t = document.getElementById('haDiagText').textContent; const h = document.querySelector('#haDiagModal h3').textContent; document.getElementById('haDiagClose').click(); return { t: t.slice(0, 400), h }; }")
        assert_true(BUILD_RE.search(diag['t']) is not None and '3D 모델 기반 2.5D 아이소메트릭' in diag['t'] and BUILD_RE.search(diag['h']) is not None, diag)
        report['diag'] = {'title': diag['h'], 'hasBuild': BUILD_RE.search(diag['t']) is not None}

        # --- 직원 탭: 7카드(2행 · 4열) + 🤝 FA 시장 ---
        jsclick(pg, '.mode-btn[data-mode="staff"]')
        pg.wait_for_timeout(350)
        strip = pg.evaluate("""() => {
          const cards = [...document.querySelectorAll('#toolStrip .tool-card')];
          const ts = document.getElementById('toolStrip');
          const rows = new Set(cards.map(c => Math.round(c.getBoundingClientRect().top)));
          return { n: cards.length, tools: cards.map(c => c.dataset.tool), last: cards[cards.length-1].dataset.tool,
                   lastTxt: cards[cards.length-1].innerText.replace(/\\n/g, ' | '), cols: getComputedStyle(ts).gridTemplateColumns.split(' ').length, rows: rows.size };
        }""")
        print('[staff strip]', json.dumps(strip, ensure_ascii=False))
        assert_true(strip['n'] == 7 and strip['last'] == 'staff:fa' and 'FA 시장' in strip['lastTxt'], strip)
        assert_true(strip['cols'] == 4 and strip['rows'] == 2, strip)
        report['staffStrip'] = strip

        # --- FA 시장 모달 ---
        pg.evaluate("() => { __HA.G.cash = 3000; __HA.saveState(true); }")
        jsclick(pg, '#toolStrip .tool-card[data-tool="staff:fa"]')
        pg.wait_for_timeout(500)
        fa = pg.evaluate(r"""() => {
          const m = document.querySelector('.modal').getBoundingClientRect();
          const scouts = [...document.querySelectorAll('.m38-scout-card')].map(c => ({
            cand: c.dataset.cand, stars: (c.querySelector('.m38-star') || {}).textContent || '',
            tag: (c.querySelector('.m38-scout-tag') || {}).textContent || '',
            quote: (c.querySelector('.m38-scout-quote') || {}).textContent || '',
            stats: c.querySelectorAll('.m38-st st, .m38-st').length, face: !!c.querySelector('.m38-scout-face svg'),
            btn: (c.querySelector('[data-scout]') || {}).textContent || '', price: Number((c.querySelector('[data-scout]') || {dataset:{}}).dataset.price || 0)
          }));
          const rows = [...document.querySelectorAll('.m38-staff-row')].map(r => ({
            id: r.dataset.staff, name: (r.querySelector('.m38-staff-name') || {}).innerText.replace(/\n/g, ' '),
            value: (r.querySelector('.m38-staff-val > b') || {}).textContent || '',
            sell: (r.querySelector('[data-sell]') || {}).textContent || '', sellPrice: Number((r.querySelector('[data-sell]') || {dataset:{}}).dataset.price || 0),
            hasList: !!r.querySelector('[data-list]'), awards: (r.querySelector('.m38-staff-awards') || {}).textContent || ''
          }));
          return { title: document.getElementById('modalTitle').textContent, scouts, rows,
                   chips: [...document.querySelectorAll('.m38-chip')].map(x => x.textContent),
                   modal: [Math.round(m.top), Math.round(m.bottom), innerHeight] };
        }""")
        print('[fa modal]', json.dumps({'title': fa['title'], 'nScouts': len(fa['scouts']), 'scout0': fa['scouts'][0], 'nRows': len(fa['rows']), 'row0': fa['rows'][0]}, ensure_ascii=False))
        assert_true('FA 이적 시장' in fa['title'] and len(fa['scouts']) == 3 and len(fa['rows']) == 3, fa)
        for sc in fa['scouts']:
            assert_true(sc['face'] and sc['stats'] == 5 and sc['price'] > 0 and '★' in sc['stars'] and '원' in sc['btn'], sc)
            assert_true(3 <= sc['stars'].count('★') <= 5 and '출신' in sc['tag'] and len(sc['quote']) > 4, sc)
        assert_true(all(r['hasList'] and '즉시 매각' in r['sell'] and r['sellPrice'] > 0 and '가치' in r['value'] for r in fa['rows']), fa['rows'])
        assert_true(fa['modal'][0] >= 0 and fa['modal'][1] <= fa['modal'][2] + 1, fa['modal'])
        pg.screenshot(path=f'{SHOTS}/m38_fa_market.png')
        report['faModal'] = fa

        # --- 즉시 매각 2단계 (인부 → 다른 가상 호텔 시세 제안) ---
        sale = pg.evaluate("() => { const r = [...document.querySelectorAll('.m38-staff-row')].find(x => /인부/.test(x.innerText)); return { id: r.dataset.staff, price: Number(r.querySelector('[data-sell]').dataset.price), buyer: r.querySelector('[data-sell]').dataset.buyer, cash: __HA.G.cash, staff: __HA.G.staff.length }; }")
        jsclick(pg, f'[data-sell="{sale["id"]}"]')
        pg.wait_for_timeout(200)
        s1 = pg.evaluate("""(id) => { const b = document.querySelector('[data-sell="' + id + '"]'); const o = document.querySelector('[data-offer="' + id + '"]'); return { txt: b ? b.textContent : '', confirm: b ? b.dataset.confirm : '', offerTxt: o ? o.textContent : '', staff: __HA.G.staff.length, cash: __HA.G.cash }; }""", sale['id'])
        print('[sell step1]', json.dumps(s1, ensure_ascii=False))
        assert_true(s1['confirm'] == '1' and '확인' in s1['txt'] and '제안' in s1['offerTxt'] and s1['staff'] == sale['staff'] and s1['cash'] == sale['cash'], s1)
        jsclick(pg, f'[data-sell="{sale["id"]}"]')
        pg.wait_for_timeout(400)
        s2 = pg.evaluate("""(id) => ({ id, staffIds: __HA.G.staff.map(x => x.id), cash: __HA.G.cash, fa: __HA_M38__.fa().ledger,
                                   modalOpen: document.getElementById('modalBg').classList.contains('show'), toast: document.getElementById('toast').textContent,
                                   last: window.__HA_M38_LAST_SALE__ || null })""", sale['id'])
        print('[sell step2]', json.dumps(s2, ensure_ascii=False))
        assert_true(sale['id'] not in s2['staffIds'] and len(s2['staffIds']) == sale['staff'] - 1, s2)
        assert_true(s2['cash'] == sale['cash'] + sale['price'] and s2['fa']['earned'] == sale['price'] and s2['fa']['sold'] == 1, s2)
        assert_true('매각' in s2['toast'] and s2['last'] and s2['last']['price'] == sale['price'] and s2['last']['via'] == 'instant', s2)
        report['instantSale'] = {'price': sale['price'], 'buyer': sale['buyer'], 'afterCash': s2['cash'], 'ledger': s2['fa']}

        # --- 두 번째 매각(청소) → 1명 남김 → 매각 방지 가드 ---
        r2 = pg.evaluate("() => { const s = __HA.G.staff.find(x => x.role === 'cleaner'); const price = __HA_M38__.offerFor(s); const res = __HA_M38__.sell(s.id, price, 'instant'); return { res, left: __HA.G.staff.length, cash: __HA.G.cash }; }")
        print('[sell 2]', json.dumps(r2, ensure_ascii=False))
        assert_true(r2['res']['ok'] and r2['left'] == 1, r2)
        guard = pg.evaluate("""() => {
          const s = __HA.G.staff[0];
          const res = __HA_M38__.sell(s.id, 999, 'instant');
          const listPrice = __HA_M38__.list(s.id);
          __HA_M38__.openFA();
          const body = document.getElementById('modalBody');
          const guardBox = !!body.querySelector('.m38-guard');
          const btns = [...body.querySelectorAll('.m38-staff-row [data-sell]')].map(b => b.disabled);
          return { res, listPrice, left: __HA.G.staff.length, guardBox, btns, toast: document.getElementById('toast').textContent };
        }""")
        print('[guard]', json.dumps(guard, ensure_ascii=False))
        assert_true(not guard['res']['ok'] and guard['res']['reason'] == 'last_staff' and guard['left'] == 1, guard)
        assert_true(guard['listPrice'] is None and guard['guardBox'] and guard['btns'] and all(guard['btns']), guard)
        report['lastStaffGuard'] = guard

        # --- 스카우트 2단계 (3~5★ 경력직) ---
        sc0 = pg.evaluate("() => { __HA.G.cash = 5000; __HA_M38__.openFA(); const c = __HA_M38__.board()[0]; return { c, cash: __HA.G.cash, staff: __HA.G.staff.length, boardN: __HA_M38__.board().length }; }")
        pg.wait_for_timeout(250)
        jsclick(pg, f'[data-scout="{sc0["c"]["id"]}"]')
        pg.wait_for_timeout(200)
        sc1 = pg.evaluate("""(id) => { const b = document.querySelector('[data-scout="' + id + '"]'); return { txt: b ? b.textContent : '', confirm: b ? b.dataset.confirm : '', staff: __HA.G.staff.length, cash: __HA.G.cash }; }""", sc0['c']['id'])
        print('[scout step1]', json.dumps(sc1, ensure_ascii=False))
        assert_true(sc1['confirm'] == '1' and '정말 영입' in sc1['txt'] and sc1['staff'] == sc0['staff'] and sc1['cash'] == sc0['cash'], sc1)
        jsclick(pg, f'[data-scout="{sc0["c"]["id"]}"]')
        pg.wait_for_timeout(450)
        sc2 = pg.evaluate("""() => {
          const s = __HA.G.staff[__HA.G.staff.length - 1];
          return { id: s.id, role: s.role, nick: s.nick, xp: s.xp, level: __HA_M34__.level(s), stats: s.stats, wage: s.wagePerDay, skill: s.skill,
                   staff: __HA.G.staff.length, cash: __HA.G.cash, hired: __HA_M38__.fa().hired.slice(), boardN: __HA_M38__.board().length,
                   ledger: __HA_M38__.fa().ledger, last: window.__HA_M38_LAST_SCOUT__ || null, toast: document.getElementById('toast').textContent };
        }""")
        c0 = sc0['c']
        print('[scout step2]', json.dumps({k: sc2[k] for k in ('id', 'role', 'nick', 'level', 'cash', 'staff', 'boardN', 'hired', 'ledger')}, ensure_ascii=False))
        assert_true(sc2['staff'] == sc0['staff'] + 1 and sc2['cash'] == sc0['cash'] - c0['price'], sc2)
        assert_true(sc2['role'] == c0['role'] and sc2['nick'] == c0['nick'] and sc2['level'] == c0['star'] and sc2['skill'] == c0['star'], (sc2, c0))
        assert_true(json.dumps(sc2['stats'], sort_keys=True) == json.dumps(c0['stats'], sort_keys=True), (sc2['stats'], c0['stats']))
        assert_true(c0['id'] in sc2['hired'] and sc2['boardN'] == sc0['boardN'] - 1 and sc2['ledger']['bought'] == 1 and sc2['ledger']['spent'] == c0['price'], sc2)
        assert_true(sc2['last'] and sc2['last']['staffId'] == sc2['id'] and '영입' in sc2['toast'], sc2['toast'])
        report['scout'] = {'cand': c0, 'staff': sc2}

        # --- FA 등록 → 제안 수락 2단계 ---
        sid_a = sc2['id']
        jsclick(pg, f'[data-list="{sid_a}"]')
        pg.wait_for_timeout(400)
        ls1 = pg.evaluate("""(id) => { const L = __HA_M38__.fa().listed.find(x => x.staffId === id); const row = document.querySelector('.m38-listed-row[data-listed="' + id + '"]');
            return { listed: L || null, row: row ? row.innerText.replace(/\\n/g, ' | ') : '', badge: !!document.querySelector('.m38-staff-row[data-staff="' + id + '"] .m38-listed-badge'), acceptPrice: row ? Number(row.querySelector('[data-accept]').dataset.price) : 0, earn0: __HA_M38__.fa().ledger.earned };
        }""", sid_a)
        print('[list]', json.dumps(ls1, ensure_ascii=False))
        assert_true(ls1['listed'] and ls1['listed']['price'] > 0 and ls1['row'] and '등록' in ls1['row'] and ls1['badge'], ls1)
        jsclick(pg, f'[data-accept="{sid_a}"]')
        pg.wait_for_timeout(200)
        ac1 = pg.evaluate("(id) => { const b = document.querySelector('[data-accept=\"' + id + '\"]'); return { txt: b ? b.textContent : '', confirm: b ? b.dataset.confirm : '' }; }", sid_a)
        assert_true(ac1['confirm'] == '1' and '확인' in ac1['txt'], ac1)
        jsclick(pg, f'[data-accept="{sid_a}"]')
        pg.wait_for_timeout(400)
        ac2 = pg.evaluate("""(id) => ({ has: __HA.G.staff.some(x => x.id === id), listed: __HA_M38__.fa().listed.length, earn: __HA_M38__.fa().ledger.earned, sold: __HA_M38__.fa().ledger.sold, toast: document.getElementById('toast').textContent })""", sid_a)
        print('[accept listing]', json.dumps(ac2, ensure_ascii=False))
        assert_true(not ac2['has'] and ac2['listed'] == 0 and ac2['earn'] == ls1['earn0'] + ls1['acceptPrice'] and ac2['sold'] == 3, (ac2, ls1))
        report['listingAccept'] = {'price': ls1['acceptPrice'], 'ask': ls1['listed']['price'], 'after': ac2}

        # --- FA 등록 → 다음 정산(rollDay) 때 가상 호텔 자동 매입 ---
        dr = pg.evaluate("""() => {
          __HA.G.cash = 50000;
          const s = __HA.hireStaff('server');
          const p = __HA_M38__.list(s.id);
          const earn0 = __HA_M38__.fa().ledger.earned;
          let days = 0, sold = false;
          for (let i = 0; i < 20 && !sold; i++) { __HA.rollDay(); days++; sold = !__HA.G.staff.some(x => x.id === s.id); }
          return { hired: s.id, listedPrice: p, days, sold, listedLeft: __HA_M38__.fa().listed.length, earn0, earn1: __HA_M38__.fa().ledger.earned, staff: __HA.G.staff.length, day: __HA.G.day };
        }""")
        print('[day-roll auto sale]', json.dumps(dr, ensure_ascii=False))
        assert_true(dr['sold'] and dr['days'] <= 20 and dr['listedLeft'] == 0 and dr['earn1'] == dr['earn0'] + dr['listedPrice'], dr)
        report['dayRollSale'] = dr

        # --- 리로드 후 FA 원장 유지 ---
        pre = pg.evaluate("() => ({ ledger: __HA_M38__.fa().ledger, staff: __HA.G.staff.map(s => ({ id: s.id, nick: s.nick || '', xp: s.xp || 0, awards: (s.awards || []).length })) })")
        pg.evaluate("() => { __HA.saveState(true); }")
        pg.wait_for_timeout(350)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        enter_play(pg)
        post = pg.evaluate("() => ({ ledger: __HA_M38__.fa().ledger, staff: __HA.G.staff.map(s => ({ id: s.id, nick: s.nick || '', xp: s.xp || 0, awards: (s.awards || []).length })) })")
        print('[reload persist]', json.dumps({'pre': pre['ledger'], 'post': post['ledger']}, ensure_ascii=False))
        assert_true(json.dumps(pre['ledger'], sort_keys=True) == json.dumps(post['ledger'], sort_keys=True), (pre, post))
        assert_true(json.dumps(pre['staff'], sort_keys=True) == json.dumps(post['staff'], sort_keys=True), (pre['staff'], post['staff']))
        report['reloadFA'] = post['ledger']

        # =====================================================================
        # B. 지점 이적 — 기존 슬롯 이적 · 새 제2지점(테마) · A/B 체크섬 · 중복/소실 0
        # =====================================================================
        bsetup = pg.evaluate("""() => {
          const M34 = __HA_M34__;
          const src = M34.activeSlot();
          __HA.G.cash = 50000; __HA.saveState(true);
          const t2 = M34.createSlot('보조 지점');
          __HA.G.cash = 4321; __HA.saveState(true);
          M34.switchSlot(src.id);
          return { srcId: src.id, srcName: src.name, t2Id: t2.id, active: M34.activeSlot().id, staff: __HA.G.staff.length, slots: M34.slots().map(x => x.name) };
        }""")
        print('[branch setup]', json.dumps(bsetup, ensure_ascii=False))
        assert_true(bsetup['active'] == bsetup['srcId'] and len(bsetup['slots']) == 2, bsetup)

        # 아직 잠김 상태 확인 (목표 0단계 · 누적 수익 < 5000)
        locked = pg.evaluate("() => ({ unlocked: __HA_M38__.branchUnlocked(), progress: __HA_M38__.branchProgress() })")
        assert_true(locked['unlocked'] is False, locked)

        # 이적 준비: 수상 기록·스탯·애칭·레벨이 있는 직원
        prep = pg.evaluate("""() => {
          const s = __HA.G.staff.find(x => x.role === 'reception');
          s.nick = '번개'; s.xp = 130; s.gifts = 3; s.tips = 40;
          s.stats = { cook: 33, kind: 88, clean: 41, repair: 22, manage: 55 };
          __HA_M38__.syncAwards(s);
          __HA.G.goals.completed = 2;
          __HA.saveState(true);
          return { id: s.id, role: s.role, name: s.name, skill: s.skill, wagePerDay: s.wagePerDay, profile: s.profile,
                   nick: s.nick, xp: s.xp, level: __HA_M34__.level(s), gifts: s.gifts, tips: s.tips, stats: s.stats,
                   awards: __HA_M38__.awards(s), unlocked: __HA_M38__.branchUnlocked(), progress: __HA_M38__.branchProgress(), staffBefore: __HA.G.staff.length };
        }""")
        print('[prep staff]', json.dumps({k: prep[k] for k in ('id', 'nick', 'level', 'awards', 'unlocked', 'progress', 'staffBefore')}, ensure_ascii=False))
        assert_true(prep['unlocked'] and prep['level'] == 4 and len(prep['awards']) >= 2, prep)

        # 운영 탭 → ✈️ 지점 이적
        jsclick(pg, '.mode-btn[data-mode="ops"]')
        pg.wait_for_timeout(350)
        ops = pg.evaluate("() => [...document.querySelectorAll('#toolStrip .tool-card')].map(c => ({ tool: c.dataset.tool, txt: c.innerText.replace(/\\n/g, ' | ') }))")
        br_card = [c for c in ops if c['tool'] == 'ops:branch']
        print('[ops branch card]', json.dumps(br_card, ensure_ascii=False))
        assert_true(len(ops) == 10 and len(br_card) == 1 and '지점 이적' in br_card[0]['txt'] and '2지점 가능' in br_card[0]['txt'], (ops, br_card))
        jsclick(pg, '#toolStrip .tool-card[data-tool="ops:branch"]')
        pg.wait_for_timeout(450)
        bm = pg.evaluate(r"""() => {
          const m = document.querySelector('.modal').getBoundingClientRect();
          return { title: document.getElementById('modalTitle').textContent, ok: !!document.querySelector('.m38-ok'), lock: !!document.querySelector('.m38-lock'),
                   tsel: document.querySelectorAll('.m38-tsel').length, themes: document.querySelectorAll('.m38-theme').length,
                   targets: [...document.querySelectorAll('.m38-target')].map(r => r.innerText.replace(/\n/g, ' | ')),
                   modal: [Math.round(m.top), Math.round(m.bottom), innerHeight] };
        }""")
        print('[branch modal]', json.dumps(bm, ensure_ascii=False))
        assert_true('지점 이적' in bm['title'] and bm['ok'] and not bm['lock'] and bm['tsel'] == prep['staffBefore'] and bm['themes'] == 3, bm)
        assert_true(len(bm['targets']) == 1 and '보조 지점' in bm['targets'][0], bm['targets'])
        assert_true(bm['modal'][0] >= 0 and bm['modal'][1] <= bm['modal'][2] + 1, bm['modal'])

        # 직원 선택 → 테마 선택 → 스크린샷
        jsclick(pg, f'[data-tsel="{prep["id"]}"]')
        pg.wait_for_timeout(300)
        jsclick(pg, '[data-theme="city"]')
        pg.wait_for_timeout(300)
        shot_state = pg.evaluate("""(tmpl) => ({ sel: !!document.querySelector('.m38-tsel.on'), themeOn: (document.querySelector('.m38-theme.on') || {}).dataset ? document.querySelector('.m38-theme.on').dataset.theme : '',
                   tgoEnabled: [...document.querySelectorAll('[data-tgo]')].map(b => !b.disabled), newEnabled: !document.getElementById('m38NewBranchBtn').disabled })""", None)
        print('[branch selected]', json.dumps(shot_state, ensure_ascii=False))
        assert_true(shot_state['sel'] and shot_state['themeOn'] == 'city' and all(shot_state['tgoEnabled']) and shot_state['newEnabled'], shot_state)
        pg.screenshot(path=f'{SHOTS}/m38_branch_transfer.png')
        report['branchModal'] = {'title': bm['title'], 'targets': bm['targets'], 'selected': shot_state}
        # 이적 직전 실시간 값(대기 중 체크인으로 xp/팁이 조금 늘 수 있어 이적 시점 값을 기준으로 비교)
        prep_live = pg.evaluate("""(sid) => { const s = __HA.G.staff.find(x => x.id === sid); return { id: s.id, nick: s.nick || '', xp: s.xp, gifts: s.gifts, tips: s.tips, stats: s.stats, awards: __HA_M38__.awards(s), level: __HA_M34__.level(s), name: s.name, role: s.role, skill: s.skill, wagePerDay: s.wagePerDay, profile: s.profile }; }""", prep['id'])

        # 기존 슬롯(보조 지점 · 1스테이지)으로 이적 — 2단계 확인
        jsclick(pg, f'[data-tgo="{bsetup["t2Id"]}"]')
        pg.wait_for_timeout(200)
        tg1 = pg.evaluate("(id) => { const b = document.querySelector('[data-tgo=\"' + id + '\"]'); return { txt: b ? b.textContent : '', confirm: b ? b.dataset.confirm : '', staff: __HA.G.staff.length }; }", bsetup['t2Id'])
        assert_true(tg1['confirm'] == '1' and '확인' in tg1['txt'] and tg1['staff'] == prep['staffBefore'], tg1)
        jsclick(pg, f'[data-tgo="{bsetup["t2Id"]}"]')
        pg.wait_for_timeout(600)
        tr1 = pg.evaluate("""(args) => {
          const M38 = __HA_M38__, M34 = __HA_M34__;
          const src = M34.activeSlot();
          const v = M38.verifySlot(args.t2);
          const vsrc = M38.verifySlot(src.id);
          return { srcStaff: __HA.G.staff.map(x => x.id), srcHas: __HA.G.staff.some(x => x.id === args.sid),
                   target: v, srcBufOk: vsrc.bufOk[vsrc.buf], keys: M38.slotKeys(args.t2), last: window.__HA_M38_LAST_TRANSFER__ || null,
                   srcTransfersOut: M38.branch().transfersOut, modalOpen: document.getElementById('modalBg').classList.contains('show'), toast: document.getElementById('toast').textContent };
        }""", {'t2': bsetup['t2Id'], 'sid': prep['id']})
        tgt = tr1['target']
        clone = [s for s in tgt['staff'] if s['nick'] == '번개']
        print('[transfer -> existing slot]', json.dumps({'srcHas': tr1['srcHas'], 'targetStaffN': len(tgt['staff']), 'cloneN': len(clone), 'srcBufOk': tr1['srcBufOk'], 'targetBufOk': tgt['bufOk'], 'buf': tgt['buf'], 'keys': tr1['keys'], 'srcOut': tr1['srcTransfersOut']}, ensure_ascii=False))
        assert_true(tr1['srcHas'] is False and len(tr1['srcStaff']) == prep['staffBefore'] - 1, tr1)
        assert_true(len(clone) == 1 and len(tgt['staff']) == 4, tgt['staff'])
        cl = clone[0]
        assert_true(cl['role'] == prep_live['role'] and cl['name'] == prep_live['name'] and cl['skill'] == prep_live['skill'] and cl['wagePerDay'] == prep_live['wagePerDay'], (cl, prep_live))
        assert_true(cl['xp'] == prep_live['xp'] and cl['gifts'] == prep_live['gifts'] and cl['tips'] == prep_live['tips'], (cl, prep_live))
        assert_true(json.dumps(cl['stats'], sort_keys=True) == json.dumps(prep_live['stats'], sort_keys=True), (cl['stats'], prep_live['stats']))
        assert_true(cl['awards'] and [a['key'] for a in cl['awards']] == [a['key'] for a in prep_live['awards']], (cl['awards'], prep_live['awards']))
        assert_true(json.dumps(cl['profile'], sort_keys=True) == json.dumps(prep_live['profile'], sort_keys=True), cl['profile'])
        assert_true(tgt['bufOk'][tgt['buf']] and tr1['srcBufOk'], (tgt['bufOk'], tr1['srcBufOk']))
        assert_true(tr1['keys']['A'] and tr1['keys']['B'], tr1['keys'])
        assert_true(tgt['cash'] == 4321 and tgt['day'] == 1 and tgt['branch']['stage'] == 1 and tgt['branch']['transfersIn'] == 1, tgt)
        assert_true(tr1['srcTransfersOut'] == 1 and tr1['last'] and tr1['last']['ok'] and tr1['last']['verifiedSourceGone'], tr1)
        report['transferExisting'] = {'clone': cl, 'targetStaffN': len(tgt['staff']), 'buf': tgt['buf'], 'keys': tr1['keys'], 'branch': tgt['branch'], 'srcTransfersOut': tr1['srcTransfersOut']}

        # --- 새 제2지점(리조트 테마) 만들고 이적 ---
        prep2 = pg.evaluate("""() => {
          const s = __HA.hireStaff('cleaner');
          s.nick = '반짝'; s.xp = 85; s.gifts = 1; s.tips = 12;
          s.stats = { cook: 12, kind: 30, clean: 81, repair: 18, manage: 15 };
          __HA_M38__.syncAwards(s);
          __HA.saveState(true);
          return { id: s.id, role: s.role, name: s.name, skill: s.skill, wagePerDay: s.wagePerDay, profile: s.profile, nick: s.nick, xp: s.xp,
                   level: __HA_M34__.level(s), gifts: s.gifts, tips: s.tips, stats: s.stats, awards: __HA_M38__.awards(s), staffBefore: __HA.G.staff.length, cash: __HA.G.cash };
        }""")
        print('[prep2]', json.dumps({k: prep2[k] for k in ('id', 'nick', 'level', 'awards', 'staffBefore')}, ensure_ascii=False))
        pg.evaluate("() => { __HA_M38__.openBranch(); }")
        pg.wait_for_timeout(350)
        jsclick(pg, f'[data-tsel="{prep2["id"]}"]')
        pg.wait_for_timeout(250)
        jsclick(pg, '[data-theme="resort"]')
        pg.wait_for_timeout(250)
        pg.fill('#m38BranchName', '제2지점 리조트')
        nb1 = pg.evaluate("() => ({ enabled: !document.getElementById('m38NewBranchBtn').disabled, themeOn: (document.querySelector('.m38-theme.on') || {}).dataset.theme, slots: __HA_M34__.slots().length })")
        assert_true(nb1['enabled'] and nb1['themeOn'] == 'resort' and nb1['slots'] == 2, nb1)
        jsclick(pg, '#m38NewBranchBtn')
        pg.wait_for_timeout(200)
        nb2 = pg.evaluate("() => { const b = document.getElementById('m38NewBranchBtn'); return { txt: b ? b.textContent : '', confirm: b ? b.dataset.confirm : '' }; }")
        assert_true(nb2['confirm'] == '1' and '확인' in nb2['txt'], nb2)
        prep2_live = pg.evaluate("""(sid) => { const s = __HA.G.staff.find(x => x.id === sid); return { id: s.id, nick: s.nick || '', xp: s.xp, gifts: s.gifts, tips: s.tips, stats: s.stats, awards: __HA_M38__.awards(s), level: __HA_M34__.level(s), name: s.name, role: s.role, skill: s.skill, wagePerDay: s.wagePerDay, profile: s.profile }; }""", prep2['id'])
        jsclick(pg, '#m38NewBranchBtn')
        pg.wait_for_timeout(700)
        tr2 = pg.evaluate("""(args) => {
          const M38 = __HA_M38__, M34 = __HA_M34__;
          const slots = M34.slots();
          const br = slots.find(x => x.name === '제2지점 리조트');
          const v = br ? M38.verifySlot(br.id) : null;
          return { slots: slots.map(x => ({ id: x.id, name: x.name, active: x.active })), brId: br ? br.id : null, v,
                   srcHas: __HA.G.staff.some(x => x.id === args.sid), srcStaff: __HA.G.staff.length, srcActive: M34.activeSlot().id,
                   created: window.__HA_M38_LAST_BRANCH_CREATE__ || null, last: window.__HA_M38_LAST_TRANSFER__ || null, toast: document.getElementById('toast').textContent };
        }""", {'sid': prep2['id']})
        v2 = tr2['v']
        cl2 = [s for s in v2['staff'] if s['nick'] == '반짝']
        print('[new branch resort]', json.dumps({'slots': tr2['slots'], 'brId': tr2['brId'], 'cash': v2['cash'], 'branch': v2['branch'], 'staffN': len(v2['staff']), 'cloneN': len(cl2), 'bufOk': v2['bufOk'], 'buf': v2['buf'], 'srcHas': tr2['srcHas'], 'srcStaff': tr2['srcStaff']}, ensure_ascii=False))
        assert_true(tr2['brId'] is not None and len(tr2['slots']) == 3, tr2['slots'])
        assert_true(tr2['srcHas'] is False and tr2['srcStaff'] == prep2['staffBefore'] - 1, tr2)
        assert_true(v2['cash'] == 3000 and v2['branch']['stage'] == 2 and v2['branch']['theme'] == 'resort' and v2['branch']['transfersIn'] == 1, v2)
        assert_true(len(cl2) == 1 and len(v2['staff']) == 4, v2['staff'])
        c2 = cl2[0]
        assert_true(c2['nick'] == prep2_live['nick'] and c2['xp'] == prep2_live['xp'] and c2['gifts'] == prep2_live['gifts'] and c2['tips'] == prep2_live['tips'] and c2['role'] == prep2_live['role'], (c2, prep2_live))
        assert_true(json.dumps(c2['stats'], sort_keys=True) == json.dumps(prep2_live['stats'], sort_keys=True), (c2['stats'], prep2_live['stats']))
        assert_true([a['key'] for a in c2['awards']] == [a['key'] for a in prep2_live['awards']], (c2['awards'], prep2_live['awards']))
        assert_true(v2['bufOk'][v2['buf']] and tr2['last'] and tr2['last']['ok'] and tr2['last']['targetName'] == '제2지점 리조트', (v2['bufOk'], tr2['last']))
        report['newBranchResort'] = {'slotId': tr2['brId'], 'name': '제2지점 리조트', 'cash': v2['cash'], 'branch': v2['branch'], 'clone': c2, 'buf': v2['buf'], 'bufOk': v2['bufOk']}

        # --- 테마 보너스 검증: 리조트(+8% 시설) · 시티(+5% 객실) · 한옥(+600원 · +8% 속도) ---
        theme = pg.evaluate("""(brId) => {
          const M38 = __HA_M38__, M34 = __HA_M34__;
          const src = M34.activeSlot();
          M34.switchSlot(brId);
          const zRoom = __HA.G.zones.find(z => z.type === 'room');
          const fakeRest = { type: 'restaurant', grade: 1 };
          const fakeDef = { tier: 1 };
          const resortFee = M38.serviceFeeNow(fakeRest, fakeDef);
          __HA.G.branch.theme = null; const baseFee = M38.serviceFeeNow(fakeRest, fakeDef); __HA.G.branch.theme = 'resort';
          __HA.G.branch.theme = null; const baseRoom = M38.roomRateNow(zRoom); __HA.G.branch.theme = 'city'; const cityRoom = M38.roomRateNow(zRoom);
          __HA.G.branch.theme = 'resort';
          __HA.saveState(true);
          const hanokSlot = M38.createBranch('hanok', '제2지점 한옥');
          const hv = hanokSlot ? M38.verifySlot(hanokSlot.id) : null;
          return { resortFee, baseFee, baseRoom, cityRoom, hanok: hv ? { id: hanokSlot.id, cash: hv.cash, branch: hv.branch, staffN: hv.staff.length, day: hv.day } : null, active: M34.activeSlot().name };
        }""", tr2['brId'])
        print('[theme bonus]', json.dumps(theme, ensure_ascii=False))
        assert_true(theme['resortFee'] == round(theme['baseFee'] * 1.08) and theme['baseFee'] > 0, theme)
        assert_true(theme['cityRoom'] == round(theme['baseRoom'] * 1.05) and theme['baseRoom'] > 0, theme)
        assert_true(theme['hanok'] and theme['hanok']['cash'] == 3600 and theme['hanok']['branch']['stage'] == 2 and theme['hanok']['branch']['theme'] == 'hanok', theme['hanok'])

        # 한옥 지점: 직원 작업 속도 +8%
        hanok_spd = pg.evaluate("""(hanokId) => {
          const M38 = __HA_M38__, M34 = __HA_M34__;
          M34.switchSlot(hanokId);
          const s = __HA.G.staff[0];
          const base = M38.staffSpeedBase(s, { kind: 'clean' });
          const now = M38.staffSpeedNow(s, { kind: 'clean' });
          return { base, now, ratio: Math.round((now / base) * 1000) / 1000, active: M34.activeSlot().name };
        }""", theme['hanok']['id'])
        print('[hanok speed]', json.dumps(hanok_spd, ensure_ascii=False))
        assert_true(abs(hanok_spd['ratio'] - 1.08) < 0.001, hanok_spd)
        report['themeBonus'] = {'resortServiceFee': [theme['baseFee'], theme['resortFee']], 'cityRoomRate': [theme['baseRoom'], theme['cityRoom']], 'hanok': theme['hanok'], 'hanokSpeedRatio': hanok_spd['ratio']}

        # --- API 가드: 같은 슬롯 · 없는 직원 ---
        guards = pg.evaluate("""(srcId) => {
          const M38 = __HA_M38__, M34 = __HA_M34__;
          M34.switchSlot(srcId);
          if (!__HA.G.staff.length) __HA.hireStaff('builder');
          const s = __HA.G.staff[0];
          const same = M38.transfer(s.id, srcId);
          const none = M38.transfer('s_none', srcId);
          return { same, none, srcStaff: __HA.G.staff.length };
        }""", bsetup['srcId'])
        assert_true(not guards['same']['ok'] and guards['same']['reason'] in ('same_slot', 'no_target_save'), guards)
        assert_true(not guards['none']['ok'] and guards['none']['reason'] == 'staff_not_found', guards)
        report['apiGuards'] = guards

        # --- 리로드 후 이적된 직원(애칭·스탯·레벨·수상) 유지 ---
        pg.evaluate("() => { __HA.saveState(true); }")
        pg.wait_for_timeout(350)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        enter_play(pg)
        persist2 = pg.evaluate("""(args) => {
          const M34 = __HA_M34__, M38 = __HA_M38__;
          const slots = M34.slots();
          const b1 = slots.find(x => x.name === '보조 지점');
          const b2 = slots.find(x => x.name === '제2지점 리조트');
          M34.switchSlot(b1.id);
          const s1 = __HA.G.staff.find(x => x.nick === '번개');
          const out1 = s1 ? { nick: s1.nick, xp: s1.xp, level: M34.level(s1), stats: s1.stats, awards: s1.awards, gifts: s1.gifts, tips: s1.tips, role: s1.role, staffN: __HA.G.staff.length, branch: M38.branch() } : null;
          M34.switchSlot(b2.id);
          const s2 = __HA.G.staff.find(x => x.nick === '반짝');
          const out2 = s2 ? { nick: s2.nick, xp: s2.xp, level: M34.level(s2), stats: s2.stats, awards: s2.awards, role: s2.role, staffN: __HA.G.staff.length, branch: M38.branch() } : null;
          const roomZone = __HA.G.zones.find(z => z.type === 'room');
          const resortFee = M38.serviceFeeNow({ type: 'restaurant', grade: 1 }, { tier: 1 });
          M34.switchSlot(args.src);
          return { out1, out2, resortFee, srcStaff: __HA.G.staff.length, srcActive: M34.activeSlot().name };
        }""", {'src': bsetup['srcId']})
        print('[reload transfer persist]', json.dumps({'out1': persist2['out1'] and {k: persist2['out1'][k] for k in ('nick', 'level', 'awards', 'staffN')}, 'out2': persist2['out2'] and {k: persist2['out2'][k] for k in ('nick', 'level', 'awards', 'staffN')}, 'resortFee': persist2['resortFee'], 'srcStaff': persist2['srcStaff']}, ensure_ascii=False))
        o1, o2 = persist2['out1'], persist2['out2']
        assert_true(o1 and o1['nick'] == '번개' and o1['level'] == prep_live['level'] and [a['key'] for a in o1['awards']] == [a['key'] for a in prep_live['awards']], o1)
        assert_true(json.dumps(o1['stats'], sort_keys=True) == json.dumps(prep_live['stats'], sort_keys=True) and o1['gifts'] == prep_live['gifts'] and o1['tips'] == prep_live['tips'], o1)
        assert_true(o2 and o2['nick'] == '반짝' and o2['level'] == prep2_live['level'] and [a['key'] for a in o2['awards']] == [a['key'] for a in prep2_live['awards']], o2)
        assert_true(json.dumps(o2['stats'], sort_keys=True) == json.dumps(prep2_live['stats'], sort_keys=True) and o2['branch']['theme'] == 'resort' and o2['branch']['stage'] == 2, o2)
        assert_true(persist2['resortFee'] == theme['resortFee'] and persist2['srcStaff'] == tr2['srcStaff'] + 1, persist2)  # +1 = 가드 테스트에서 고용한 인부
        report['reloadTransfer'] = {'b1': o1, 'b2': o2, 'resortFee': persist2['resortFee']}

        # 인트로: 2지점 뱃지 + ✈️ 지점 이적 버튼
        intro = pg.evaluate("""() => {
          __HA.saveState(true);
          __HA_M34__.showIntro();
          const badges = [...document.querySelectorAll('.m38-slot-stage')].map(x => x.textContent);
          const btn = !!document.getElementById('m38IntroBranchBtn');
          return { badges, btn, introOpen: __HA_M34__.isIntroOpen() };
        }""")
        print('[intro badges]', json.dumps(intro, ensure_ascii=False))
        assert_true(intro['btn'] and any('2지점' in x for x in intro['badges']), intro)
        # 인트로 ‘✈️ 지점 이적’ 버튼 → 게임 진입 + 지점 이적 모달
        pg.evaluate("() => { document.getElementById('m38IntroBranchBtn').click(); }")
        intro_btn = None
        t_ib = time.time()
        while time.time() - t_ib < 5:
            pg.wait_for_timeout(300)
            intro_btn = pg.evaluate("() => ({ title: document.getElementById('modalTitle').textContent, open: document.getElementById('modalBg').classList.contains('show'), introHidden: document.getElementById('m34Intro').hidden, sel: document.querySelectorAll('.m38-tsel').length })")
            if intro_btn['open'] and '지점 이적' in intro_btn['title']:
                break
        print('[intro branch btn]', json.dumps(intro_btn, ensure_ascii=False))
        assert_true(intro_btn['open'] and '지점 이적' in intro_btn['title'] and intro_btn['introHidden'] and intro_btn['sel'] >= 1, intro_btn)
        jsclick(pg, '#modalClose')
        pg.wait_for_timeout(200)
        report['introBadges'] = {'intro': intro, 'btnClick': intro_btn}

        report['errors390'] = errs
        assert_true(len(errs) == 0, errs)
        ctx.close()

        # =====================================================================
        # C. 384×369 — 도크 2행 유지 · 모달 화면 안 · 가로 스크롤 0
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
        pg2.wait_for_timeout(300)
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg2, '#modalClose')
            pg2.wait_for_timeout(150)
        jsclick(pg2, '.mode-btn[data-mode="staff"]')
        pg2.wait_for_timeout(350)
        v384 = pg2.evaluate(r"""() => {
          const vp = document.getElementById('viewport').getBoundingClientRect();
          const cards = [...document.querySelectorAll('#toolStrip .tool-card')];
          const rows = new Set(cards.map(c => Math.round(c.getBoundingClientRect().top)));
          return { viewH: Math.round(vp.height), rows: rows.size, cards: cards.length, docW: document.documentElement.scrollWidth, vw: innerWidth,
                   dockBottom: Math.round(document.querySelector('.dock').getBoundingClientRect().bottom) };
        }""")
        print('[384 staff]', json.dumps(v384, ensure_ascii=False))
        assert_true(v384['rows'] == 2 and v384['cards'] == 7 and v384['viewH'] >= 170 and v384['docW'] <= 384 and v384['dockBottom'] <= 369 + 1, v384)
        jsclick(pg2, '#toolStrip .tool-card[data-tool="staff:fa"]')
        pg2.wait_for_timeout(450)
        m384 = pg2.evaluate("() => { const m = document.querySelector('.modal').getBoundingClientRect(); const b = document.getElementById('modalBody'); return { top: Math.round(m.top), bottom: Math.round(m.bottom), vh: innerHeight, scrollable: b.scrollHeight > b.clientHeight, scouts: document.querySelectorAll('.m38-scout-card').length }; }")
        print('[384 fa modal]', json.dumps(m384, ensure_ascii=False))
        assert_true(m384['top'] >= 0 and m384['bottom'] <= m384['vh'] + 1 and m384['scouts'] == 3, m384)
        jsclick(pg2, '#modalClose')
        pg2.wait_for_timeout(200)
        jsclick(pg2, '.mode-btn[data-mode="ops"]')
        pg2.wait_for_timeout(350)
        o384 = pg2.evaluate("() => { const cards = [...document.querySelectorAll('#toolStrip .tool-card')]; const rows = new Set(cards.map(c => Math.round(c.getBoundingClientRect().top))); const vp = document.getElementById('viewport').getBoundingClientRect(); return { cards: cards.length, rows: rows.size, viewH: Math.round(vp.height) }; }")
        print('[384 ops]', json.dumps(o384, ensure_ascii=False))
        assert_true(o384['cards'] == 10 and o384['rows'] == 2 and o384['viewH'] >= 170, o384)
        jsclick(pg2, '#toolStrip .tool-card[data-tool="ops:branch"]')
        pg2.wait_for_timeout(450)
        mb384 = pg2.evaluate("() => { const m = document.querySelector('.modal').getBoundingClientRect(); return { top: Math.round(m.top), bottom: Math.round(m.bottom), vh: innerHeight, lock: !!document.querySelector('.m38-lock') }; }")
        print('[384 branch modal]', json.dumps(mb384, ensure_ascii=False))
        assert_true(mb384['top'] >= 0 and mb384['bottom'] <= mb384['vh'] + 1 and mb384['lock'], mb384)
        report['viewport384'] = {'staff': v384, 'faModal': m384, 'ops': o384, 'branchModal': mb384}
        report['errors384'] = errs2
        assert_true(len(errs2) == 0, errs2)
        ctx2.close()

        # =====================================================================
        # D. 첫 5분 감정 곡선 (뮤즈 #338 Top 1): 첫 손님+매출 → 가구 반응 → 직원 애칭/칭찬 → 다음 목표 예고
        # =====================================================================
        ctx3 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg3 = ctx3.new_page()
        errs3 = []
        pg3.on('console', lambda m: errs3.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg3.on('pageerror', lambda e: errs3.append('pageerror:' + str(e)[:600]))
        pg3.goto(URL, wait_until='load')
        pg3.wait_for_timeout(1600)
        enter_play(pg3)
        pg3.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.cash = 3000; __HA.saveState(true); }")
        pg3.wait_for_timeout(200)
        if pg3.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg3, '#modalClose')
            pg3.wait_for_timeout(120)

        # 1) 0~30초: 첫 손님 입장 + 첫 매출
        first = pg3.evaluate(r"""() => {
          const G = __HA.G;
          const t0 = G.gameTime; const step0 = __HA_M38__.tutorialStep();
          let i = 0;
          for (; i < 200 && (G.stats.checkins || 0) < 1; i++) __HA.simulateSeconds(0.25);
          return { step0, checkins: G.stats.checkins, roomRev: G.daily.rev.room || 0, gameTime: Math.round(G.gameTime * 10) / 10, elapsed: Math.round((G.gameTime - t0) * 10) / 10,
                   stepAfter: __HA_M38__.tutorialStep() };
        }""")
        print('[first 5min] 1) first guest+rev', json.dumps(first, ensure_ascii=False))
        assert_true(first['step0'] and first['step0']['n'] == 1 and '/6' in first['step0']['msg'], first['step0'])
        assert_true(first['checkins'] >= 1 and first['roomRev'] > 0 and first['elapsed'] <= 30, first)
        assert_true(first['stepAfter'] and first['stepAfter']['n'] == 2 and '2/6' in first['stepAfter']['msg'], first['stepAfter'])

        # 2) 1분: 가구 1개(원목 침대) 놓기 + 방 변화 → 손님 반응(생각 말풍선)
        build = pg3.evaluate(r"""() => {
          const G = __HA.G;
          const st1 = __HA_M38__.tutorialStep();
          // M3.9: 빛나는 자리는 중앙 복도 바로 위 3×3(6..8, 4..6) — 둘레 벽은 이미 세워져 있고 복도 쪽 문(7,7)만 달면 된다
          const rec = window.__HA_M32__.rec;
          const z = __HA.paintZone('room', rec.x1, rec.y1, rec.x2, rec.y2);
          // M4.1 — 문 자동 설치: 사방 벽이 이미 둘러싼 '빛나는 자리'는 구역을 칠하는 순간 문(7,7)이 자동으로 달린다
          const autoDoor = !!(G.tiles[rec.door.y][rec.door.x] && G.tiles[rec.door.y][rec.door.x].door);
          const st2 = __HA_M38__.tutorialStep();
          let door = null, doorOk = false;
          if (autoDoor) {
            door = { x: rec.door.x, y: rec.door.y }; doorOk = true;
            for (const c of (st2.ex && st2.ex.missingRing) || []) __HA.paintTile(c[0], c[1], 'wall');
          } else {
            for (const c of (st2.ex && st2.ex.missingRing) || []) __HA.paintTile(c[0], c[1], 'wall');
            const st3 = __HA_M38__.tutorialStep();
            door = st3.ex && st3.ex.doorSpot;
            doorOk = door ? __HA.paintTile(door.x, door.y, 'door') : false;
          }
          const st3 = __HA_M38__.tutorialStep();
          const st4 = __HA_M38__.tutorialStep();
          const bed = __HA.tryPlaceItem('bed_007', rec.x1, rec.y1, 0);
          let waited = 0;
          for (let i = 0; i < 160 && bed && bed.state !== 'ready'; i++) { __HA.simulateSeconds(0.25); waited += 0.25; }
          const zz = z ? G.zones.find(x => x.id === z.id) : null;
          return { s1: st1 && st1.act, zone: z ? z.id : null, autoDoor, s2: st2 && st2.act, s3: st3 && st3.act, door, doorOk, s4: st4 && st4.act, rec: rec,
                   bedState: bed && bed.state, bedWaited: waited, zoneStatus: zz && zz.status, reasons: zz && zz.reasonCodes, gameTime: Math.round(G.gameTime * 10) / 10,
                   stepAfter: __HA_M38__.tutorialStep() };
        }""")
        print('[first 5min] 2) furniture', json.dumps(build, ensure_ascii=False))
        if build['autoDoor']:   # M4.1 — 자동 문이 달리면 문 단계를 건너뛰고 바로 침대 단계
            assert_true(build['s2'] in ('bed', 'roomwall', 'roomdoor') and build['doorOk'], build)
        else:
            assert_true(build['s1'] == 'roomzone' and build['s2'] in ('roomwall', 'roomdoor') and build['s3'] == 'roomdoor' and build['doorOk'], build)
        assert_true(build['door'] == {'x': 7, 'y': 7}, build)
        assert_true(build['s4'] == 'bed' and build['bedState'] == 'ready' and build['zoneStatus'] == 'valid', build)
        assert_true(build['stepAfter'] and build['stepAfter']['n'] == 4 and build['stepAfter']['act'] == 'prop', build['stepAfter'])
        assert_true(build['gameTime'] <= 120, build)

        # 손님 반응(방 안 생각 말풍선) — 새 원목 침대 방(z=새 객실)에 들어간 손님이 반응
        react = pg3.evaluate(r"""(zoneId) => {
          const G = __HA.G;
          let found = null, anyFound = null, t0 = G.gameTime;
          for (let i = 0; i < 640 && !found; i++) {
            __HA.simulateSeconds(0.25);
            for (const g of G.guests) {
              if ((g.thoughts || []).length && (g.m34ThoughtT || 0) > 0) {
                const last = g.thoughts[g.thoughts.length - 1].text;
                if (!anyFound) anyFound = { text: last, zoneId: g.zoneId, state: g.state };
                if (g.zoneId === zoneId) { found = { text: last, zoneId: g.zoneId, state: g.state, bedTier: (g.zoneId && (G.zones.find(z => z.id === g.zoneId) || {}).bestBedTier) || 0 }; break; }
              }
            }
          }
          return { found: found || anyFound, inNewRoom: !!found, elapsed: Math.round((G.gameTime - t0) * 10) / 10, gameTime: Math.round(G.gameTime * 10) / 10, newRoomZone: zoneId };
        }""", build['zone'])
        print('[first 5min] guest reaction', json.dumps(react, ensure_ascii=False))
        assert_true(react['found'] is not None and react['inNewRoom'], react)
        assert_true(react['found']['bedTier'] >= 2, react)
        assert_true(react['gameTime'] <= 240, react)

        # 3) ~3분: 로비 화분 → 직원 애칭/칭찬(상 주기) 단계
        praise = pg3.evaluate(r"""() => {
          const G = __HA.G;
          const prop = __HA.tryPlaceItem('LOB06', 6, 11, 0);
          for (let i = 0; i < 120 && prop && prop.state !== 'ready'; i++) __HA.simulateSeconds(0.25);
          const st5 = __HA_M38__.tutorialStep();
          const s = G.staff.find(x => x.role === 'reception') || G.staff[0];
          const cash0 = G.cash;
          const rewarded = __HA_M34__.giveReward(s);
          const st6 = __HA_M38__.tutorialStep();
          return { propState: prop && prop.state, st5, rewarded, cash0, cash1: G.cash, gifts: s.gifts, awards: __HA_M38__.awards(s).map(a => a.key),
                   praiseDone: __HA_M38__.praiseDone(), st6, gameTime: Math.round(G.gameTime * 10) / 10 };
        }""")
        print('[first 5min] 3) praise', json.dumps({k: praise[k] for k in ('propState', 'rewarded', 'gifts', 'awards', 'praiseDone', 'gameTime')}, ensure_ascii=False), '| st5', praise['st5'] and praise['st5']['msg'], '| st6', praise['st6'] and praise['st6']['msg'])
        assert_true(praise['propState'] == 'ready', praise)
        assert_true(praise['st5'] and praise['st5']['n'] == 5 and praise['st5']['act'] == 'praise' and '5/6' in praise['st5']['msg'] and '칭찬' in praise['st5']['msg'], praise['st5'])
        assert_true(praise['rewarded'] and praise['gifts'] == 1 and 'first' in praise['awards'] and praise['praiseDone'], praise)
        assert_true(praise['st6'] and praise['st6']['n'] == 6 and '6/6' in praise['st6']['msg'], praise['st6'])
        assert_true(praise['gameTime'] <= 240, praise)

        # 4) ~5분: 직원 추가 고용 → 튜토리얼 완료 → 다음 목표 예고
        finish = pg3.evaluate(r"""() => {
          const G = __HA.G;
          const hired = __HA.hireStaff('builder');
          return { hired: hired ? hired.name : null, staff: G.staff.length, gameTime: Math.round(G.gameTime * 10) / 10, cash: Math.round(G.cash) };
        }""")
        pg3.wait_for_timeout(300)
        after_tut = None
        t_tut = time.time()
        while time.time() - t_tut < 12:
            pg3.wait_for_timeout(300)
            after_tut = pg3.evaluate(r"""() => ({ tutDone: __HA.G.tutDone, step: __HA_M38__.tutorialStep(), nextGoal: (window.__HA_M35__.nextGoal() ? { msg: window.__HA_M35__.nextGoal().msg, btn: window.__HA_M35__.nextGoal().btn } : null), guideShown: document.getElementById('guidePill').classList.contains('show'), guideText: document.getElementById('guideText').textContent, gameTime: Math.round(__HA.G.gameTime * 10) / 10 })""")
            if after_tut['tutDone'] and after_tut['guideShown'] and not after_tut['guideText'].startswith('6/6'):
                break
        print('[first 5min] 4) finish', json.dumps({'hired': finish['hired'], 'tutDone': after_tut['tutDone'], 'step': after_tut['step'], 'nextGoal': after_tut['nextGoal'], 'guide': after_tut['guideText'], 'guideShown': after_tut['guideShown'], 'gameTime': after_tut['gameTime']}, ensure_ascii=False))
        assert_true(finish['hired'] is not None and after_tut['tutDone'] and after_tut['step'] is None, (finish, after_tut))
        assert_true(after_tut['nextGoal'] is not None and after_tut['guideShown'] and after_tut['guideText'] == after_tut['nextGoal']['msg'], after_tut)
        # 다음 목표 예고 토스트 (튜토리얼 완료 뒤 HUD 틱 → 2.6초 뒤)
        toast_txt = ''
        t_start = time.time()
        while time.time() - t_start < 9:
            pg3.wait_for_timeout(300)
            tt = pg3.evaluate("() => document.getElementById('toast').textContent")
            if '다음 목표' in tt:
                toast_txt = tt
                break
        print('[first 5min] next-goal toast', repr(toast_txt), '| gameTime', after_tut['gameTime'])
        assert_true('다음 목표' in toast_txt, toast_txt)
        assert_true(after_tut['gameTime'] <= 300, after_tut)

        report['first5min'] = {
            'firstGuestRevenue': {'gameTime': first['gameTime'], 'elapsed': first['elapsed'], 'roomRev': first['roomRev'], 'checkins': first['checkins'], 'tutorial': first['stepAfter']['msg']},
            'furniture': {'gameTime': build['gameTime'], 'bed': 'bed_007', 'waited': build['bedWaited'], 'zoneStatus': build['zoneStatus'], 'nextStep': build['stepAfter']['msg']},
            'guestReaction': react,
            'praise': {'gameTime': praise['gameTime'], 'step': praise['st5']['msg'], 'awards': praise['awards'], 'nextStep': praise['st6']['msg']},
            'nextGoal': {'gameTime': after_tut['gameTime'], 'goal': after_tut['nextGoal'], 'guide': after_tut['guideText'], 'toast': toast_txt}
        }
        report['errorsFirst5'] = errs3
        assert_true(len(errs3) == 0, errs3)
        ctx3.close()
        b.close()

    report['ok'] = True
    (PROJ / 'data' / 'm38_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M3.8 QA — report:', str(PROJ / 'data' / 'm38_qa_report.json'))


if __name__ == '__main__':
    main()
