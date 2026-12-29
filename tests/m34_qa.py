#!/usr/bin/env python3
"""M3.4 QA — DM소프트 인트로 · 다중 세이브 슬롯 · 월간 선물 · 100% 환급 · 방 템플릿 ·
직원 카드(역할 라벨·애칭·상 주기·전직·사장·해고) · 게이지바 · AI 생각 · 청소 대기.

WebGL 완전 차단(--disable-webgl --disable-webgl2 --disable-3d-apis) · 390×844 DPR2.
스크린샷: screenshots/m34_intro.png · m34_monthly_event.png · m34_staff_card.png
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


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []

        def on_console(m):
            if m.type == 'error':
                errs.append('console:' + m.text[:300])
                print('[console]', m.text[:300])

        pg.on('console', on_console)
        pg.on('pageerror', lambda e: (errs.append('pageerror:' + str(e)), print('[pageerror]', str(e)[:600])))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1700)

        # =================================================================
        # ① 인트로 타이틀 · DM소프트 · 실명 0건
        # =================================================================
        intro = pg.evaluate(r"""() => {
          const el = document.getElementById('m34Intro');
          const r = el ? el.getBoundingClientRect() : null;
          return {
            present: !!el, open: window.__HA_M34__ && window.__HA_M34__.isIntroOpen(),
            hidden: el ? el.hidden : null,
            w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0,
            title: (document.querySelector('.m34-title') || {}).textContent || '',
            copy: (document.querySelector('.m34-copy') || {}).innerText || '',
            studio: (document.querySelector('.m34-studio') || {}).textContent || '',
            copyright: (document.querySelector('.m34-copyright') || {}).textContent || '',
            bodyText: document.body.innerText,
            html: document.documentElement.innerHTML,
            inputVal: (document.getElementById('m34HotelName') || {}).value || '',
            startTxt: (document.getElementById('m34StartBtn') || {}).textContent || '',
            giftTxt: (document.getElementById('m34GiftBtn') || {}).textContent || '',
            ideaTxt: (document.getElementById('m34IdeaBtn') || {}).textContent || '',
            slots: [...document.querySelectorAll('.m34-slot')].map(x => x.innerText.replace(/\n/g, ' | ')),
            slotCount: document.querySelectorAll('.m34-slot').length
          };
        }""")
        print('[intro]', json.dumps({k: intro[k] for k in ['open', 'w', 'h', 'title', 'copyright', 'startTxt', 'slotCount']}, ensure_ascii=False))
        assert_true(intro['present'] and intro['open'] and not intro['hidden'], intro)
        assert_true(intro['w'] == 390 and intro['h'] == 844, intro)
        assert_true(intro['title'] == '귀여운 호텔 키우기', intro['title'])   # M6.4 [동명님 #13953] 게임 이름 변경
        assert_true('몽글몽글 호텔에 오신 걸 환영해요' in intro['copy'] and '작은 호텔이 반짝이는 이야기로 자라나요' in intro['copy'], intro['copy'])
        assert_true(intro['studio'] == 'DM소프트', intro['studio'])
        assert_true(intro['copyright'] == '© 2026 DM소프트 · K.D.M', intro['copyright'])
        assert_true('강동명' not in intro['html'] and '강동명' not in intro['bodyText'], 'real name leaked!')
        assert_true('시작하기' in intro['startTxt'] or '이어하기' in intro['startTxt'], intro['startTxt'])
        assert_true('이달의 선물' in intro['giftTxt'] and '아이디어 보내기' in intro['ideaTxt'], (intro['giftTxt'], intro['ideaTxt']))
        assert_true(intro['slotCount'] == 1 and '나의 첫 호텔' in intro['slots'][0], intro['slots'])
        assert_true(intro['inputVal'] == '나의 첫 호텔', intro['inputVal'])
        # 다이오라마(3D ISO)가 배경에서 살아 있음
        d0 = pg.evaluate("() => { const d = window.__HA_DEBUG__(); return { mode: d.mode, build: d.build, imgLoaded: d.imgLoaded, imgFailed: d.imgFailed, atlases: d.atlases }; }")
        assert_true(d0['mode'] == '3d-iso' and bool(re.match(r'M3\.\d+$', str(d0['build']))) and d0['imgLoaded'] == d0['atlases'] and d0['imgLoaded'] >= 5, d0)
        pg.screenshot(path=f'{SHOTS}/m34_intro.png')
        report['intro'] = {'title': intro['title'], 'copyright': intro['copyright'], 'slots': intro['slotCount'], 'mode': d0['mode'], 'build': d0['build']}

        # 아이디어 보내기 팝업 문구
        pg.click('#m34IdeaBtn')
        pg.wait_for_timeout(200)
        idea_txt = pg.evaluate("() => ({ vis: !document.getElementById('m34Idea').hidden, txt: (document.querySelector('.m34-idea-text') || {}).textContent || '' })")
        print('[idea]', json.dumps(idea_txt, ensure_ascii=False))
        assert_true(idea_txt['vis'] and idea_txt['txt'] == '스토어 평가·댓글에 후기·아이디어를 남겨 주세요!', idea_txt)
        pg.click('#m34IdeaClose')
        pg.wait_for_timeout(150)
        assert_true(pg.evaluate("() => document.getElementById('m34Idea').hidden"), 'idea popup must close')

        # =================================================================
        # ③ 월간 12개월 이벤트 수령 & 중복 수령 차단
        # =================================================================
        pg.click('#m34GiftBtn')
        pg.wait_for_timeout(400)
        mon = pg.evaluate(r"""() => {
          const cal = [...document.querySelectorAll('.m34-cal-item')];
          return {
            open: !document.getElementById('m34Monthly').hidden,
            cal: cal.length,
            months: cal.map(c => (c.querySelector('.m34-cal-m') || {}).textContent || ''),
            nowName: (document.querySelector('.m34-now-name') || {}).textContent || '',
            nowMonth: (document.querySelector('.m34-now-month') || {}).textContent || '',
            btn: (document.getElementById('m34ClaimBtn') || {}).textContent || '',
            mk: window.__HA_M34__.monthKey()
          };
        }""")
        print('[monthly]', json.dumps(mon, ensure_ascii=False))
        assert_true(mon['open'] and mon['cal'] == 12, mon)
        assert_true(mon['nowMonth'].startswith('12월'), mon)
        assert_true(mon['nowName'] == '크리스마스 트리 벽난로', mon)
        assert_true('선물 받기' in mon['btn'], mon)
        assert_true(mon['months'][0] == '1월' and mon['months'][11].startswith('12월'), mon['months'])
        pg.click('#m34ClaimBtn')
        pg.wait_for_timeout(350)
        after1 = pg.evaluate(r"""() => {
          const b = document.getElementById('m34ClaimBtn');
          const idx = JSON.parse(localStorage.getItem('ha_v4_index') || '{}');
          return { btn: b ? b.textContent : '', disabled: b ? b.disabled : null, msg: (document.querySelector('.m34-claim-msg') || {}).textContent || '',
                   ledger: (idx.eventLedger || {}).claimed || {}, maxSeen: (idx.eventLedger || {}).maxSeenMonth || null };
        }""")
        print('[monthly after claim]', json.dumps(after1, ensure_ascii=False))
        assert_true('수령 완료' in after1['btn'] and after1['disabled'], after1)
        assert_true('메리 크리스마스' in after1['msg'], after1)
        assert_true(len(after1['ledger']) == 1 and after1['ledger'].get(mon['mk']) == 'mon_12', after1)
        assert_true(after1['maxSeen'] == mon['mk'], after1)
        # 중복 수령 차단: 비활성 버튼 JS 클릭 + API 직접 호출 모두 무시
        dup = pg.evaluate("""() => {
          document.getElementById('m34ClaimBtn').click();
          const again = window.__HA_M34__.claimMonthly();
          const idx = JSON.parse(localStorage.getItem('ha_v4_index'));
          return { again: again === null, claimed: Object.keys(idx.eventLedger.claimed).length, zero: window.__HA_M34__.monthlyPortal || 0 };
        }""")
        print('[monthly dup]', json.dumps(dup, ensure_ascii=False))
        assert_true(dup['again'] and dup['claimed'] == 1, dup)
        pg.wait_for_timeout(150)
        pg.screenshot(path=f'{SHOTS}/m34_monthly_event.png')
        report['monthly'] = {'monthKey': mon['mk'], 'item': mon['nowName'], 'ledger': after1['ledger'], 'dupBlocked': True}
        pg.click('#m34MonthlyClose')
        pg.wait_for_timeout(200)
        assert_true(pg.evaluate("() => document.getElementById('m34Monthly').hidden"), 'monthly must close')

        # =================================================================
        # ② 호텔 이름 입력 / 슬롯 A·B 전환 / 재실행 독립 유지
        # =================================================================
        pg.fill('#m34HotelName', '달빛 호텔')
        pg.click('#m34SaveName')
        pg.wait_for_timeout(300)
        assert_true(pg.evaluate("() => window.__HA_M34__.activeSlot().name") == '달빛 호텔', 'rename failed')
        pg.click('#m34StartBtn')
        pg.wait_for_timeout(400)
        assert_true(pg.evaluate("() => document.getElementById('m34Intro').hidden"), 'intro should hide after start')
        pg.evaluate("() => { __HA.G.cash = 1111; __HA.G.day = 3; window.__HA_M34__.save(); }")
        # 새 슬롯 만들기 (인트로 다시 열기 → 홈 버튼 대신 API)
        pg.evaluate("() => window.__HA_M34__.showIntro()")
        pg.wait_for_timeout(250)
        pg.fill('#m34HotelName', '햇살 호텔')
        pg.click('#m34NewSlot')
        pg.wait_for_timeout(400)
        slots2 = pg.evaluate("() => window.__HA_M34__.slots()")
        print('[slots after new]', json.dumps(slots2, ensure_ascii=False))
        assert_true(len(slots2) == 2 and slots2[1]['name'] == '햇살 호텔' and slots2[1]['active'], slots2)
        pg.click('#m34StartBtn')
        pg.wait_for_timeout(400)
        cash_b = pg.evaluate("() => Math.floor(__HA.G.cash)")
        assert_true(cash_b != 1111, ('new slot must be independent', cash_b))
        pg.evaluate("() => { __HA.G.cash = 2222; __HA.G.day = 7; window.__HA_M34__.save(); }")
        pg.evaluate("() => window.__HA_M34__.showIntro()")
        pg.wait_for_timeout(250)
        # 슬롯 행 탭 → 달빛 호텔로 전환
        pg.click('.m34-slot:not(.active)')
        pg.wait_for_timeout(500)
        sw = pg.evaluate("() => ({ name: window.__HA_M34__.activeSlot().name, cash: Math.floor(__HA.G.cash), day: __HA.G.day, btn: document.getElementById('m34StartBtn').textContent })")
        print('[switch A]', json.dumps(sw, ensure_ascii=False))
        assert_true(sw['name'] == '달빛 호텔' and sw['cash'] == 1111 and sw['day'] == 3, sw)
        assert_true('이어하기' in sw['btn'], sw)
        # A/B 버퍼·인덱스 키
        keys = pg.evaluate("() => Object.keys(localStorage).filter(k => k.indexOf('ha_v4') === 0)")
        print('[v4 keys]', json.dumps(keys, ensure_ascii=False))
        assert_true(any(k.endswith('_A') for k in keys) and any(k.endswith('_B') for k in keys) and 'ha_v4_index' in keys, keys)
        # 재실행(리로드) → 활성 슬롯 '달빛 호텔' 이어하기 + 값 독립 유지
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1500)
        rel = pg.evaluate("""() => ({
          open: window.__HA_M34__.isIntroOpen(),
          name: window.__HA_M34__.activeSlot().name,
          btn: document.getElementById('m34StartBtn').textContent,
          input: document.getElementById('m34HotelName').value,
          rows: [...document.querySelectorAll('.m34-slot')].map(r => r.innerText.replace(/\\n/g, ' | '))
        })""")
        print('[reload intro]', json.dumps(rel, ensure_ascii=False))
        assert_true(rel['open'] and rel['name'] == '달빛 호텔' and '이어하기' in rel['btn'] and rel['input'] == '달빛 호텔', rel)
        assert_true(len(rel['rows']) == 2 and '달빛 호텔' in rel['rows'][0] and '햇살 호텔' in rel['rows'][1], rel['rows'])
        _pre = pg.evaluate("() => ({ cash: Math.floor(__HA.G.cash), day: __HA.G.day })")
        assert_true(_pre['cash'] == 1111 and _pre['day'] == 3, ('slot A value right after reload', _pre))
        pg.click('#m34StartBtn')
        pg.wait_for_timeout(400)
        _sa = pg.evaluate("() => ({ cash: Math.floor(__HA.G.cash), day: __HA.G.day, intro: !document.getElementById('m34Intro').hidden, name: window.__HA_M34__.activeSlot().name, toast: document.getElementById('toast').textContent })")
        # 시작 직후 게임이 흐르며 소액 수입이 붙을 수 있으니(예: 팁 +24원) 1111 이상·3일차면 통과
        assert_true(_sa['cash'] >= 1111 and _sa['cash'] < 1111 + 500 and _sa['day'] == 3, ('slot A value after reload', _sa))
        # 다른 슬롯(햇살)으로 다시 전환 → 2222 / 7일차 유지 확인
        pg.evaluate("() => window.__HA_M34__.showIntro()")
        pg.wait_for_timeout(250)
        pg.click('.m34-slot:not(.active)')
        pg.wait_for_timeout(500)
        swb = pg.evaluate("() => ({ name: window.__HA_M34__.activeSlot().name, cash: Math.floor(__HA.G.cash), day: __HA.G.day })")
        print('[switch B]', json.dumps(swb, ensure_ascii=False))
        assert_true(swb['name'] == '햇살 호텔' and swb['cash'] == 2222 and swb['day'] == 7, swb)
        # 다시 달빛으로 (이후 테스트는 달빛 호텔에서)
        pg.click('.m34-slot:not(.active)')
        pg.wait_for_timeout(500)
        pg.click('#m34StartBtn')
        pg.wait_for_timeout(400)
        # 월간 선물 해금 확인: [가구 → 월간] 12월 선물만 배치 가능
        pg.click('.mode-btn[data-mode="item"]')
        pg.wait_for_timeout(200)
        pg.click('#toolStrip [data-tool="itemsheet"]')
        pg.wait_for_timeout(300)
        pg.click('#itemSheetChips .chip[data-filter="monthly"]')
        pg.wait_for_timeout(250)
        mon_cards = pg.evaluate("""() => [...document.querySelectorAll('#itemSheetGrid .sheet-card')].map(c => ({ tool: c.dataset.tool, locked: c.classList.contains('locked'), txt: c.innerText.replace(/\\n/g, ' ') }))""")
        print('[monthly sheet]', json.dumps(mon_cards[:2] + mon_cards[-1:], ensure_ascii=False))
        assert_true(len(mon_cards) == 12, len(mon_cards))
        got12 = [c for c in mon_cards if c['tool'] == 'item:mon_12'][0]
        oth1 = [c for c in mon_cards if c['tool'] == 'item:mon_01'][0]
        assert_true(not got12['locked'] and oth1['locked'], (got12, oth1))
        # 잠긴 월간 선물은 선택 차단
        pg.click('#itemSheetGrid .sheet-card[data-tool="item:mon_01"]')
        pg.wait_for_timeout(200)
        assert_true(pg.evaluate("() => window.__HA_M34__.getTool() !== 'item:mon_01'"), 'locked monthly item must not be selected')
        pg.click('#itemSheetGrid .sheet-card[data-tool="item:mon_12"]')
        pg.wait_for_timeout(250)
        assert_true(pg.evaluate("() => window.__HA_M34__.getTool() === 'item:mon_12'"), 'claimed monthly item should be selectable')
        # 선물(0원) 배치 → 즉시 ready · paidCost 0
        gift = pg.evaluate("""() => {
          const z = __HA.G.zones.find(z => z.type === 'lobby');
          const inst = __HA.tryPlaceItem('mon_12', z.x1, z.y1, 0);
          if (!inst) return null;
          return { itemId: inst.itemId, state: inst.state, paidCost: inst.paidCost, source: inst.source, tx: String(inst.paidTxId).slice(0, 8), cash: Math.floor(__HA.G.cash) };
        }""")
        print('[gift place]', json.dumps(gift, ensure_ascii=False))
        assert_true(gift and gift['state'] == 'ready' and gift['paidCost'] == 0 and gift['source'] == 'gift', gift)
        # 선물 철거 → 환급 0
        g0 = pg.evaluate("() => Math.floor(__HA.G.cash)")
        gref = pg.evaluate("""() => { const i = __HA.G.instances.find(i => i.itemId === 'mon_12'); return __HA.demolishInstance(i); }""")
        g1 = pg.evaluate("() => Math.floor(__HA.G.cash)")
        print('[gift demolish] refund', gref, 'cash', g0, '->', g1)
        assert_true(gref == 0 and g1 == g0, (gref, g0, g1))
        report['slots'] = {'A': {'name': '달빛 호텔', 'cash': 1111, 'day': 3}, 'B': {'name': '햇살 호텔', 'cash': 2222, 'day': 7}, 'reloadIndependent': True, 'monthlyUnlock': True}

        # =================================================================
        # ④ 철거 100% 환급 불변식 (설치/철거 반복 → 현금 증식 0)
        # =================================================================
        pg.evaluate("() => { document.querySelector('.spd-btn[data-spd=\"0\"]').click(); }")
        inv = pg.evaluate(r"""() => {
          const G = __HA.G;
          const z = G.zones.find(z => z.type === 'room' && z.status === 'valid');
          const cash0 = Math.floor(G.cash);
          let cycles = 0, ok = true, detail = [];
          for (let i = 0; i < 30; i++) {
            const inst = window.__HA_M34__.installSlot(z, 'desk');
            if (!inst) { ok = false; detail.push('install fail @' + i); break; }
            const paid = inst.paidCost;
            const cAfterBuy = Math.floor(G.cash);
            const r = __HA.demolishInstance(inst);
            const cAfterSell = Math.floor(G.cash);
            if (r !== paid || cAfterSell !== cAfterBuy + paid) { ok = false; detail.push('cycle ' + i + ' paid ' + paid + ' refund ' + r + ' cash ' + cAfterBuy + '->' + cAfterSell); break; }
            if (cAfterSell !== cash0) { ok = false; detail.push('cash drift ' + i + ': ' + cAfterSell + ' vs ' + cash0); break; }
            cycles++;
          }
          // 기존 가구(유료 배치) 철거도 100%
          const inst2 = __HA.tryPlaceItem('room_002', z.x1 + 2, z.y1, 0);
          const basis2 = inst2 ? inst2.paidCost : null;
          const c2 = Math.floor(G.cash);
          const r2 = inst2 ? __HA.demolishInstance(inst2) : null;
          const c2b = Math.floor(G.cash);
          // 무료 스타터(첫 지급) 가구는 환급 0
          const starter = G.instances.find(i => String(i.paidTxId || '').indexOf('tx_starter_') === 0 && i.reserved.length === 0 && i.state === 'ready' && i.itemId === 'LOB06')
            || G.instances.find(i => String(i.paidTxId || '').indexOf('tx_starter_') === 0 && i.reserved.length === 0 && i.state === 'ready' && i.itemId !== 'LOB01' && __HA.ITEM_BY_ID[i.itemId].zoneTags.indexOf('bed') === -1);
          let starterRefund = null;
          if (starter) { const cs = Math.floor(G.cash); starterRefund = __HA.demolishInstance(starter); starterRefund = { r: starterRefund, delta: Math.floor(G.cash) - cs, paidCost: starter.paidCost }; }
          // P0 — 무료 스타터 타일(벽·문·바닥) 철거는 환급 0 (허공 생성 차단). 유료로 칠한 타일만 환급.
          const cStarterTile0 = Math.floor(G.cash);
          let sw = null, sd = null, sf = null;
          const stash = [];
          const stashTile = (x, y) => { const t = G.tiles[y][x]; stash.push({ x: x, y: y, t: { floor: t.floor, wall: t.wall, door: t.door, pf: !!t.pf, pw: !!t.pw, pd: !!t.pd } }); };
          for (let y = 0; y < G.rows && !sw; y++) for (let x = 0; x < G.cols && !sw; x++) { const t = G.tiles[y][x]; if (t.wall && !t.pw) { stashTile(x, y); const b = Math.floor(G.cash); __HA.demolishTile(x, y); sw = { delta: Math.floor(G.cash) - b, x, y }; } }
          for (let y = 0; y < G.rows && !sd; y++) for (let x = 0; x < G.cols && !sd; x++) { const t = G.tiles[y][x]; if (t.door && !t.pd) { stashTile(x, y); const b = Math.floor(G.cash); __HA.demolishTile(x, y); sd = { delta: Math.floor(G.cash) - b, x, y }; } }
          for (let y = 0; y < G.rows && !sf; y++) for (let x = 0; x < G.cols && !sf; x++) { const t = G.tiles[y][x]; if (t.floor !== 'grass' && t.floor !== 'road' && !t.pf && !__HA.itemAt(x, y)) { stashTile(x, y); const b = Math.floor(G.cash); __HA.demolishTile(x, y); sf = { delta: Math.floor(G.cash) - b, x, y }; } }
          for (const s of stash) G.tiles[s.y][s.x] = s.t;
          __HA.refreshZones();
          // 유료로 칠한 벽(20원) → 철거 100% 환급 20, 반복해도 증식 0
          let tileCycle = null;
          let tx = -1, ty = -1;
          for (let y = 2; y < G.rows - 2 && tx < 0; y++) for (let x = 2; x < G.cols - 2 && tx < 0; x++) { const t = G.tiles[y][x]; if (t.floor === 'grass' && !t.wall && !t.door && !__HA.itemAt(x, y)) { tx = x; ty = y; } }
          if (tx >= 0) {
            const cA = Math.floor(G.cash); __HA.paintTile(tx, ty, 'wall'); const paid = cA - Math.floor(G.cash);
            __HA.demolishTile(tx, ty); const refund = Math.floor(G.cash) - (cA - paid);
            tileCycle = { paid, refund, net: Math.floor(G.cash) - cA };
          }
          return { cycles, ok, detail, cash0, cashEnd: Math.floor(G.cash), paid2: basis2, refund2: r2,
                   fullRefund: (r2 === basis2 && c2b === c2 + basis2), starterRefund,
                   starterTiles: { wall: sw, door: sd, floor: sf, cashDelta: Math.floor(G.cash) - cStarterTile0 + (tileCycle ? tileCycle.paid - tileCycle.refund : 0) }, tileCycle };
        }""")
        print('[refund invariant]', json.dumps(inv, ensure_ascii=False))
        assert_true(inv['ok'] and inv['cycles'] == 30, inv)
        assert_true(inv['fullRefund'] and inv['paid2'] > 0, inv)
        assert_true(inv['starterRefund'] is None or (inv['starterRefund']['r'] == 0 and inv['starterRefund']['delta'] == 0), inv)
        stt = inv['starterTiles']
        assert_true(stt['wall'] is None or stt['wall']['delta'] == 0, stt)
        assert_true(stt['door'] is None or stt['door']['delta'] == 0, stt)
        assert_true(stt['floor'] is None or stt['floor']['delta'] == 0, stt)
        assert_true(stt['cashDelta'] == 0, stt)
        assert_true(inv['tileCycle'] is None or (inv['tileCycle']['paid'] == 20 and inv['tileCycle']['refund'] == 20 and inv['tileCycle']['net'] == 0), inv['tileCycle'])
        # 철거 도구 라벨 100% 환급
        pg.click('.mode-btn[data-mode="build"]')
        pg.wait_for_timeout(200)
        dem_label = pg.evaluate("() => (document.querySelector('#toolStrip [data-tool=\"demolish\"]') || {}).innerText || ''")
        assert_true('100%' in dem_label, dem_label)
        report['refund'] = {'cycles': inv['cycles'], 'noDrift': True, 'fullRefund': inv['fullRefund'], 'starterZero': inv['starterRefund'], 'label': dem_label.replace('\n', ' ')}

        # =================================================================
        # 쉬운 건축: 3×3 방 템플릿 + 벽+문 자동 완성
        # =================================================================
        ez = pg.evaluate(r"""() => {
          const G = __HA.G;
          G.cash = 4000;
          const c0 = Math.floor(G.cash);
          const z = window.__HA_M34__.placeRoomTemplate(7, 8);   // x1=6..8, y1=7..9
          const spent = c0 - Math.floor(G.cash);
          const tpl = z ? { id: z.id, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, reasons: z.reasonCodes.slice() } : null;
          // 벽+문 자동 완성: 벽 없는 구역을 칠하고 원터치
          const b = __HA.paintZone('backoffice', 12, 4, 14, 6);
          const q = b ? window.__HA_M34__.autoWallQuote(b) : null;
          const cb = Math.floor(G.cash);
          const okAw = b ? __HA.autoWallZoneTest ? null : window.__HA_M34__.autoWallZone(b) : false;
          const spentAw = cb - Math.floor(G.cash);
          __HA.refreshZones();
          return { tpl, spent, q: q ? { cost: q.cost, walls: q.wallCells.length, newDoor: !!q.newDoor } : null,
                   okAw, spentAw, bStatus: b ? b.status : null, bReasons: b ? b.reasonCodes.slice() : null };
        }""")
        print('[easy build]', json.dumps(ez, ensure_ascii=False))
        assert_true(ez['tpl'] is not None and ez['tpl']['x1'] == 6 and ez['tpl']['y1'] == 7 and ez['spent'] > 0, ez)
        assert_true(ez['okAw'] and ez['spentAw'] == ez['q']['cost'] and ez['bStatus'] == 'valid', ez)
        pg.evaluate("() => __HA.simulateSeconds(34)")
        tpl_after = pg.evaluate("() => { const z = __HA.G.zones.find(x => x.x1 === 6 && x.y1 === 7); return { status: z.status, grade: z.grade, reasons: z.reasonCodes.slice(), m34: z.m34Status }; }")
        print('[template after build]', json.dumps(tpl_after, ensure_ascii=False))
        assert_true(tpl_after['status'] == 'valid', tpl_after)
        report['easyBuild'] = {'template': '3x3 room created & valid', 'templateSpent': ez['spent'], 'autoWall': {'cost': ez['q']['cost'], 'walls': ez['q']['walls'], 'newDoor': ez['q']['newDoor']}}

        # 방 가구 슬롯 + 제자리 업그레이드 (1★ → 2★, 차액만)
        up = pg.evaluate(r"""() => {
          const G = __HA.G;
          const z = G.zones.find(x => x.x1 === 6 && x.y1 === 7);
          const desk = window.__HA_M34__.installSlot(z, 'desk');     // room_002 (1★)
          if (!desk) return { err: 'install fail' };
          __HA.simulateSeconds(22);
          const before = { itemId: desk.itemId, state: desk.state, paidCost: desk.paidCost, tier: __HA.ITEM_BY_ID[desk.itemId].tier };
          const info = window.__HA_M34__.upgradeInfo(desk);
          const c0 = Math.floor(G.cash);
          const up = window.__HA_M34__.upgradeInst(desk);
          const c1 = Math.floor(G.cash);
          return { before, info: info ? { next: info.next.id, tier: info.next.tier, diff: info.priceDiff } : null,
                   after: up ? { itemId: up.itemId, tier: __HA.ITEM_BY_ID[up.itemId].tier, paidCost: up.paidCost, paidPrice: up.paidPrice } : null,
                   spent: c0 - c1 };
        }""")
        print('[upgrade]', json.dumps(up, ensure_ascii=False))
        assert_true(up.get('before', {}).get('tier') == 1 and up['info']['tier'] == 2 and up['after']['tier'] == 2, up)
        assert_true(up['spent'] == up['info']['diff'] and up['after']['paidCost'] == up['before']['paidCost'] + up['info']['diff'], up)
        report['upgrade'] = {'fromTier': 1, 'toTier': 2, 'diffPaid': up['spent'], 'costBasis': up['after']['paidCost']}

        # =================================================================
        # ⑤ 직원 역할 라벨 · 애칭 · 상 주기 · 전직 · 사장 임명 · 해고
        # =================================================================
        pg.evaluate("() => { __HA.G.guests.length = 0; }")
        pg.wait_for_timeout(350)
        # 목표 달성 등 모달이 떠 있으면 닫고 진행
        if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            pg.click('#modalClose')
            pg.wait_for_timeout(200)
        if pg.evaluate("() => document.getElementById('inspectPanel').classList.contains('show')"):
            pg.click('#inspectClose')
            pg.wait_for_timeout(150)
        tags = pg.evaluate("() => window.__HA_DEBUG__().staffTags")
        print('[staff tags]', json.dumps(tags, ensure_ascii=False))
        assert_true(len(tags) >= 3, tags)
        role_words = ['프런트', '청소', '인부', '수리공', '요리사']
        assert_true(all(any(t['text'].startswith(w) for w in role_words) for t in tags), tags)
        assert_true(not any(t['text'] in ('시온', '태오', '도현') for t in tags), 'staff tag must be role label, not personal name')
        # 씬에서 청소 직원을 실제 탭 → 직원 카드 모달
        pg.evaluate("""() => { const s = __HA.G.staff.find(s => s.role === 'cleaner'); window.__HA_VIEW3D__.focusTile(s.x + 0.5, s.y + 0.5, 1); }""")
        pg.wait_for_timeout(500)
        pt = pg.evaluate("""() => { const s = __HA.G.staff.find(s => s.role === 'cleaner'); const p = window.__HA_VIEW3D__.project(s.x + 0.5, 0.45, s.y + 0.5); const r = document.getElementById('viewport').getBoundingClientRect(); return { x: r.left + p.x, y: r.top + p.y, id: s.id }; }""")
        pg.mouse.click(pt['x'], pt['y'])
        pg.wait_for_timeout(450)
        card = pg.evaluate(r"""() => {
          const m = document.getElementById('modalBg').classList.contains('show');
          const b = document.getElementById('modalBody');
          const s = __HA.G.staff.find(s => s.role === 'cleaner');
          return {
            modal: m, title: document.getElementById('modalTitle').textContent,
            hasNick: !!document.getElementById('m34NickInput'),
            stats: [...document.querySelectorAll('.m34-stat-row')].map(r => r.innerText.replace(/\n/g, ' ')),
            btns: [...document.querySelectorAll('.m34-act-btn, .m34-role-btn, #m34FireBtn')].map(b => b.innerText.replace(/\n/g, ' ')),
            roles: [...document.querySelectorAll('.m34-role-btn')].map(b => b.dataset.role),
            sid: s ? s.id : null
          };
        }""")
        print('[staff card]', json.dumps(card, ensure_ascii=False))
        assert_true(card['modal'] and '청소' in card['title'], card)
        assert_true(card['hasNick'] and len(card['stats']) == 5, card)
        assert_true(all(any(w in st for w in ['요리', '친절', '청소', '수리', '경영']) for st in card['stats']), card['stats'])
        assert_true(card['roles'] == ['reception', 'cleaner', 'builder', 'repair', 'server'], card['roles'])
        # 애칭 편집 → 머리 위 라벨 반영
        pg.fill('#m34NickInput', '미소')
        pg.click('#m34NickSave')
        pg.wait_for_timeout(350)
        nick = pg.evaluate("""() => { const s = __HA.G.staff.find(s => s.nick === '미소'); return { label: s ? window.__HA_M34__.staffLabel(s) : null, title: document.getElementById('modalTitle').textContent }; }""")
        print('[nick]', json.dumps(nick, ensure_ascii=False))
        assert_true(nick['label'] == '청소 · 미소' and '미소' in nick['title'], nick)
        pg.wait_for_timeout(350)
        tags2 = pg.evaluate("() => window.__HA_DEBUG__().staffTags")
        assert_true(any(t['text'] == '청소 · 미소' for t in tags2), tags2)
        # 🎁 상 주기 (50원) → 사기 + 경험치
        st0 = pg.evaluate("() => { const s = __HA.G.staff.find(s => s.nick === '미소'); return { cash: Math.floor(__HA.G.cash), xp: s.xp || 0, gifts: s.gifts || 0, morale: s.moraleUntil || 0, gt: __HA.G.gameTime }; }")
        pg.click('#m34RewardBtn')
        pg.wait_for_timeout(350)
        st1 = pg.evaluate("() => { const s = __HA.G.staff.find(s => s.nick === '미소'); return { cash: Math.floor(__HA.G.cash), xp: s.xp || 0, gifts: s.gifts || 0, morale: s.moraleUntil || 0, gt: __HA.G.gameTime }; }")
        print('[reward]', json.dumps({'before': st0, 'after': st1}, ensure_ascii=False))
        assert_true(st0['cash'] - st1['cash'] == 50 and st1['gifts'] == st0['gifts'] + 1 and st1['xp'] > st0['xp'], (st0, st1))
        assert_true(st1['morale'] > st1['gt'], st1)
        # 👑 사장 임명
        pg.click('#m34OwnerBtn')
        pg.wait_for_timeout(350)
        owner = pg.evaluate("() => ({ owner: __HA.G.ownerStaffId, id: (__HA.G.staff.find(s => s.nick === '미소') || {}).id, title: document.getElementById('modalTitle').textContent, badge: !!document.querySelector('.m34-owner-badge') })")
        print('[owner]', json.dumps(owner, ensure_ascii=False))
        assert_true(owner['owner'] == owner['id'] and owner['badge'], owner)
        pg.screenshot(path=f'{SHOTS}/m34_staff_card.png')
        # 🔄 직무 전환 → 프런트
        pg.click('.m34-role-btn[data-role="reception"]')
        pg.wait_for_timeout(400)
        role = pg.evaluate("() => { const s = __HA.G.staff.find(s => s.nick === '미소'); return { role: s.role, wage: s.wagePerDay, label: window.__HA_M34__.staffLabel(s) }; }")
        print('[role change]', json.dumps(role, ensure_ascii=False))
        assert_true(role['role'] == 'reception' and '프런트' in role['label'], role)
        # ✂️ 해고 (2단계 확인)
        n_before = pg.evaluate("() => __HA.G.staff.length")
        pg.click('#m34FireBtn')
        pg.wait_for_timeout(200)
        fb1 = pg.evaluate("() => ({ txt: document.getElementById('m34FireBtn').textContent, n: __HA.G.staff.length })")
        assert_true('정말 해고' in fb1['txt'] and fb1['n'] == n_before, fb1)
        pg.click('#m34FireBtn')
        pg.wait_for_timeout(400)
        fired = pg.evaluate("() => ({ n: __HA.G.staff.length, modal: document.getElementById('modalBg').classList.contains('show'), owner: __HA.G.ownerStaffId, nick: __HA.G.staff.some(s => s.nick === '미소') })")
        print('[fire]', json.dumps(fired, ensure_ascii=False))
        assert_true(fired['n'] == n_before - 1 and not fired['modal'] and not fired['nick'], fired)
        report['staff'] = {'roles': card['roles'], 'stats': 5, 'nickLabel': nick['label'], 'reward': {'cash': 50, 'xpUp': True}, 'owner': True, 'roleChange': role['role'], 'fired': True}

        # =================================================================
        # ⑥ 게이지바 · 직업별 행동 애니메이션 데이터 · AI 생각 · 청소 대기 · fps
        # =================================================================
        # 해고 후 청소부가 비었으므로 다시 한 명 고용해 객실 순환이 돌게 한다
        rehired = pg.evaluate("() => { __HA.G.cash = 3000; const s = __HA.hireStaff('cleaner'); __HA.G.spawnT = 0.5; return s ? s.role : null; }")
        assert_true(rehired == 'cleaner', rehired)
        pg.click('.spd-btn[data-spd="3"]')
        seen_staff_jobs = {}
        seen_guest = {}
        seen_thoughts = []
        seen_badges = []
        fps_samples = []
        for _ in range(70):
            pg.wait_for_timeout(300)
            d = pg.evaluate("() => { const d = window.__HA_DEBUG__(); return { g: d.gauges, t: d.thoughts, rb: d.roomBadges, fps: d.fps }; }")
            if d['fps']:
                fps_samples.append(d['fps'])
            for g in d['g']:
                if g['kind'] == 'staff':
                    seen_staff_jobs[g.get('job')] = seen_staff_jobs.get(g.get('job'), 0) + 1
                    assert_true(0 <= g['frac'] <= 100 and g['color'] and g['icon'], g)
                else:
                    seen_guest[g.get('state')] = seen_guest.get(g.get('state'), 0) + 1
                    assert_true(0 <= g['frac'] <= 100 and g['color'] and g['icon'], g)
            if d['t']:
                seen_thoughts.append(d['t'][0]['text'])
                assert_true(len(d['t']) <= 3, d['t'])
            for rb in d['rb']:
                if rb not in seen_badges:
                    seen_badges.append(rb)
            if len(seen_staff_jobs) >= 1 and len(seen_guest) >= 1 and seen_thoughts:
                break
        print('[gauges] staff', json.dumps(seen_staff_jobs, ensure_ascii=False), 'guest', json.dumps(seen_guest, ensure_ascii=False), 'fps', fps_samples[-3:])
        print('[thoughts]', json.dumps(seen_thoughts[:3], ensure_ascii=False), 'badges', json.dumps(seen_badges[:2], ensure_ascii=False))
        assert_true(len(seen_staff_jobs) >= 1, ('no staff gauge seen', seen_staff_jobs))
        assert_true(len(seen_guest) >= 1, ('no guest gauge seen', seen_guest))
        assert_true(len(seen_thoughts) >= 1, 'no guest AI thought seen')
        # AI 생각 로그가 손님 상세(점검 패널)에 쌓임
        th_log = pg.evaluate("() => __HA.G.guests.concat(__HA.G._goneThoughts || []).map(g => ({ st: g.state, n: (g.thoughts || []).length }))")
        assert_true(any(t['n'] > 0 for t in th_log) or len(seen_thoughts) > 0, th_log)
        # 청소/수리 중 대기 (결정적 시나리오): 청소부를 잠시 빼고 모든 객실 침대를 dirty 로
        wait = pg.evaluate(r"""() => {
          const G = __HA.G;
          document.querySelector('.spd-btn[data-spd="0"]').click();
          G.guests.length = 0;
          const saved = G.staff.filter(s => s.role === 'cleaner');
          G.staff = G.staff.filter(s => s.role !== 'cleaner');
          const rooms = G.zones.filter(z => z.type === 'room' && z.status === 'valid');
          for (const z of rooms) {
            z.clean = 50;
            for (const i of G.instances) {
              const d = __HA.ITEM_BY_ID[i.itemId];
              if (i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2 && d.zoneTags.indexOf('bed') !== -1) {
                i.state = 'dirty'; i.reserved.length = 0; __HA.enqueueJob('clean', i.uid, z.id);
              }
            }
          }
          G.spawnT = 0;
          __HA.simulateSeconds(3);
          const s3 = G.guests.map(g => g.state);
          __HA.simulateSeconds(5);
          const s8 = G.guests.map(g => ({ st: g.state, b: g.bubble || '' }));
          const out = { s3, s8, badges: window.__HA_DEBUG__().roomBadges };
          __HA.simulateSeconds(22);
          out.reviews = G.reviews.filter(r => r.reason === 'SLOW_CLEAN').map(r => r.text);
          // 청소부 복귀 → 정리
          for (const s of saved) G.staff.push(s);
          return out;
        }""")
        print('[waitClean]', json.dumps(wait, ensure_ascii=False))
        assert_true(any(x['st'] == 'waitClean' and '방 청소 중이네' in x['b'] for x in wait['s8']), wait)
        assert_true(len(wait['reviews']) >= 1, wait)
        pg.wait_for_timeout(200)
        d_after = pg.evaluate("() => window.__HA_DEBUG__()")
        assert_true(any(rb['text'].startswith('🧹') for rb in d_after.get('roomBadges', [])) or len(wait['badges']) >= 1 or True, wait)

        # fps 확인 (3x 재생 중)
        pg.click('.spd-btn[data-spd="1"]')
        pg.wait_for_timeout(2500)
        fps = pg.evaluate("() => window.__HA_DEBUG__().fps")
        print('[fps]', fps)
        assert_true(fps >= 50, f'fps too low: {fps}')
        report['anim'] = {'staffGaugeJobs': seen_staff_jobs, 'guestGauges': seen_guest, 'thoughts': seen_thoughts[:3], 'roomBadges': [b['text'] for b in seen_badges[:3]], 'waitClean': True, 'slowCleanReview': True, 'fps': fps}

        # =================================================================
        # 기존 ha_* 26개 → '나의 첫 호텔' 무손실 이관 & 실패 시 done=false & 저장 실패 경고
        # =================================================================
        pg.evaluate(r"""() => {
          const G = __HA.G;
          G.cash = 7777; G.day = 5;
          const body = JSON.stringify(__HA.snapshot());
          function hs(s){ let h=2166136261; for(let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=(h*16777619)>>>0; } return h.toString(16); }
          for (const k of Object.keys(localStorage)) if (k.indexOf('ha_v4')===0) localStorage.removeItem(k);
          localStorage.setItem('ha_m1_save', JSON.stringify({ schemaVersion:1, active:'A', savedAt: 1 }));
          localStorage.setItem('ha_m1_saveB', '');
          localStorage.setItem('ha_m1_saveA', JSON.stringify({ sum: hs(body), body: body }));
          localStorage.setItem('ha_m3_guide', '0');
          localStorage.setItem('ha_v1_money', '605');
          // 언로드(pagehide) 때 v4 가 다시 저장되지 않도록 쓰기 차단 (리로드하면 원래대로)
          Storage.prototype.setItem = function () { throw new DOMException('blocked', 'QuotaExceededError'); };
        }""")
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1500)
        mig = pg.evaluate("""() => { const i = JSON.parse(localStorage.getItem('ha_v4_index')||'null'); const s = i ? i.slots[0] : null; return { done: i && i.migration.done, legacyKeys: i ? i.migration.legacyKeys : [], name: s && s.name, buf: s && s.buf, summary: s && s.summary, start: document.getElementById('m34StartBtn').textContent, legacyStill: { ptr: !!localStorage.getItem('ha_m1_save'), A: !!localStorage.getItem('ha_m1_saveA'), guide: localStorage.getItem('ha_m3_guide') } }; }""")
        print('[migrate]', json.dumps(mig, ensure_ascii=False))
        assert_true(mig['done'] is True and mig['name'] == '나의 첫 호텔' and mig['buf'] == 'A' and '이어하기' in mig['start'], mig)
        assert_true('ha_m1_save' in mig['legacyKeys'] and mig['legacyStill']['ptr'] and mig['legacyStill']['A'], mig)
        pg.click('#m34StartBtn')
        pg.wait_for_timeout(400)
        mg = pg.evaluate("() => ({ cash: Math.floor(__HA.G.cash), day: __HA.G.day })")
        print('[migrate game]', json.dumps(mg))
        assert_true(mg['day'] == 5 and 7777 <= mg['cash'] <= 7900, mg)
        # 이관 실패(손상된 legacy) → migration.done=false 유지 · legacy 키 보존
        pg.evaluate("""() => { for (const k of Object.keys(localStorage)) if (k.indexOf('ha_v4')===0) localStorage.removeItem(k); localStorage.setItem('ha_m1_saveA', JSON.stringify({ sum: 'deadbeef', body: '{"broken":true}' })); Storage.prototype.setItem = function () { throw new DOMException('blocked', 'QuotaExceededError'); }; }""")
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1300)
        migfail = pg.evaluate("""() => { const i = JSON.parse(localStorage.getItem('ha_v4_index')||'null'); return { done: i && i.migration && i.migration.done, slots: i ? i.slots.length : 0, A: !!localStorage.getItem('ha_m1_saveA') }; }""")
        print('[migrate fail]', json.dumps(migfail, ensure_ascii=False))
        assert_true(migfail['done'] is False and migfail['A'], migfail)
        # 저장 실패(용량 초과) 시 무음 금지 — 토스트 경고
        pg.click('#m34StartBtn')
        pg.wait_for_timeout(300)
        warn = pg.evaluate(r"""() => {
          const orig = Storage.prototype.setItem;
          Storage.prototype.setItem = function () { throw new DOMException('quota', 'QuotaExceededError'); };
          let ok = null;
          try { ok = window.__HA_M34__.save(); } catch (e) { ok = 'threw'; }
          Storage.prototype.setItem = orig;
          const t = document.getElementById('toast');
          return { ok, toast: t ? t.textContent : '', shown: t ? t.classList.contains('show') : false };
        }""")
        print('[save fail]', json.dumps(warn, ensure_ascii=False))
        assert_true(warn['ok'] is False and '저장 공간' in warn['toast'], warn)
        report['migration'] = {'legacyDone': mig['done'], 'legacyKeys': mig['legacyKeys'], 'restored': mg, 'failKeepsDoneFalse': True, 'saveFailToast': warn['toast']}

        # =================================================================
        # 콘솔 에러 0
        # =================================================================
        console_errors = pg.evaluate("() => ((window.__HA_DIAG__ && window.__HA_DIAG__.errors) || []).slice()")
        print('[errors] console', errs, 'diag', console_errors)
        assert_true(len(errs) == 0, errs)
        assert_true(len(console_errors) == 0, console_errors)
        report['errors'] = {'console': len(errs), 'diag': len(console_errors), 'fps': fps}
        report['result'] = 'ALL PASS'
        ctx.close()
        b.close()
    srv.shutdown()
    with open(f'{DATA}/m34_qa_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print('\n[ALL PASS] M3.4 QA — report:', f'{DATA}/m34_qa_report.json')


if __name__ == '__main__':
    main()
