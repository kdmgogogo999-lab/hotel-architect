#!/usr/bin/env python3
"""M4.0 QA — 초간단 쉬운 모드 · 오프라인 방치 수익 · 단계별 UI 해금.

검증 항목
 A. 390×844 (WebGL 완전 차단 헤드리스 Chromium)
   A1  부팅 BUILD=M4.0 · 진단 모달 · 쉬운 모드 기본 ON(큰 버튼 4개 + 🛠️ 직접 꾸미기 · 5탭 숨김)
   A2  ＋ 방 붙이기 1탭 → 빛나는 자리(6..8,4..6)에 3×3 객실+문(7,7)+간이 매트 · 시공 후 valid → 1단계 목표 달성 → 2단계(m40 칩 등장)
   A3  ⬆ 객실 업그레이드 1탭 → 가장 낮은 등급 객실 침대 1★→2★ (기존 5★ 계보 · 차액 79원)
   A4  ＋ 복도 확장 1탭 → 중앙 복도 (2..17, 8..9) +5칸 · valid · 시공비 490원 → 새 방 자리 생김
   A5  👷 직원 1탭 → 직원 빠른 고용 모달 · 즉시 고용(수리공 180원) · 모달 갱신
   A6  🛠️ 직접 꾸미기 → 5탭 자유 건축 모드 · 🪄 버튼으로 쉬운 모드 복귀
   A7  자금 부족 → 가격 유지 + 회색(short) · 클릭 시 '코인이 부족해요' · 구역 생성 0
   A8  단계별 해금: 1단계 칩 없음 → 2단계 ✨ 새 시설·⭐ 리뷰 → 3단계 🤝 FA·✈️ 지점 → 새 시설 모달 → 구역 탭 이동
   A9  오프라인 방치 수익: 3분(임계 미만) 무보상 · 2시간 → 🌙 '쉬는 동안 호텔이 648원 벌었어요!' 팝업 → 💰 수령 → 중복 수령 0 · 9시간 → 8시간 캡(2,592원) · 나중에 받기 유지 · 리로드 후 재접속 팝업
   A10 레거시(복도 없는 호텔): ＋ 방 붙이기(로비 옆) · ＋ 복도 확장(로비 옆 새 복도 5×2 + 문 자동) 동작
 B. 384×369
   B1 쉬운 모드 바 레이아웃: 화면 안 · 가로 스크롤 0 · 버튼 글자 넘침 0 · 캔버스 높이
   B2 실시간 12초 라벨·말풍선 겹침 0 (쉬운 모드 그대로)
스크린샷: screenshots/m40_easy_mode_384x369.png · screenshots/m40_offline_reward.png
출력: data/m40_easy_report.json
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

        # ---------- A1 부팅 · 쉬운 모드 기본 노출 ----------
        a1 = pg.evaluate("""() => {
          const d = __HA_DEBUG__(); const bar = document.getElementById('m40Easy');
          const dock = document.querySelector('.dock');
          const btns = [...bar.querySelectorAll('.m40-ebtn')].map(x => ({ k: x.dataset.m40, t: x.innerText.replace(/\\n/g, ' | '), h: Math.round(x.getBoundingClientRect().height) }));
          const chips = [...bar.querySelectorAll('.m40-chip')].map(x => ({ k: x.dataset.m40, t: x.innerText }));
          const tabs = document.getElementById('modeTabs');
          const strip = document.getElementById('toolStrip');
          return { mode: d.mode, build: d.build, diagBuild: window.__HA_DIAG__.build, easy: window.__HA_M40__.isEasy(),
                   barHidden: bar.hidden, dockCls: dock.className, btns, chips,
                   tabsDisplay: getComputedStyle(tabs).display, stripDisplay: getComputedStyle(strip).display,
                   barW: Math.round(bar.getBoundingClientRect().width), docW: document.documentElement.scrollWidth };
        }""")
        print('[A1 boot/easy]', json.dumps(a1, ensure_ascii=False))
        assert_true(a1['mode'] == '3d-iso' and BUILD_RE.match(a1['build']) and build_ver(a1['build']) >= (4, 0) and BUILD_RE.match(a1['diagBuild']), a1)  # M4.1: 버전 단언 유연화
        assert_true(a1['easy'] is True and a1['barHidden'] is False and 'm40-easy-on' in a1['dockCls'], a1)
        assert_true(a1['tabsDisplay'] == 'none' and a1['stripDisplay'] == 'none', a1)
        assert_true(len(a1['btns']) == 4 and [x['k'] for x in a1['btns']] == ['room', 'up', 'cor', 'staff'], a1['btns'])
        assert_true('방 붙이기' in a1['btns'][0]['t'] and '객실 업그레이드' in a1['btns'][1]['t'] and '복도 확장' in a1['btns'][2]['t'] and '직원' in a1['btns'][3]['t'], a1['btns'])
        assert_true(all(x['h'] >= 48 for x in a1['btns']), a1['btns'])   # 초보자용 큰 버튼
        assert_true(any('직접 꾸미기' in c['t'] for c in a1['chips']), a1['chips'])
        assert_true(not any(c['k'] in ('fac', 'fa', 'branch') for c in a1['chips']), a1['chips'])   # 1단계엔 안 보임
        diag = pg.evaluate("() => { window.__HA_DIAG_OPEN__(); const t = document.getElementById('haDiagText').textContent; const h = document.querySelector('#haDiagModal h3').textContent; document.getElementById('haDiagClose').click(); return { h, t: t.slice(0, 600), hasPhrase: t.indexOf('3D 모델 기반 2.5D 아이소메트릭') >= 0 }; }")
        assert_true(re.search(r'BUILD=M\d+\.\d+', diag['t']) is not None and diag['hasPhrase'] and BUILD_RE.search(diag['h']) is not None, diag)
        report['A1_boot'] = a1

        # ---------- A2 ＋ 방 붙이기 1탭 건설 ----------
        pg.evaluate("() => { __HA.newGoshiwonGame(); __HA.saveState(true); }")
        pg.wait_for_timeout(350)
        q0 = pg.evaluate("() => { const q = window.__HA_M40__.quoteRoom(); return q ? { x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, door: q.door, cost: q.cost, side: q.side, tutorial: !!q.tutorial } : null; }")
        print('[A2 quote]', json.dumps(q0, ensure_ascii=False))
        assert_true(q0 and (q0['x1'], q0['y1'], q0['x2'], q0['y2']) == (6, 4, 8, 6) and q0['door'] == {'x': 7, 'y': 7} and q0['cost'] == 237, q0)
        bar1 = pg.evaluate("() => ({ roomBtn: document.querySelector('#m40Easy [data-m40=\"room\"]').innerText.replace(/\\n/g, ' | '), chips: [...document.querySelectorAll('#m40Easy .m40-chip')].map(x => x.dataset.m40), stage: window.__HA_M40__.stage() })")
        assert_true('237원' in bar1['roomBtn'] and bar1['stage'] == 1 and 'fac' not in bar1['chips'] and 'fa' not in bar1['chips'], bar1)   # 1단계: 핵심 버튼만

        pg.evaluate("() => { window.__M40_CASH_BEFORE__ = Math.round(__HA.G.cash); window.__M40_ZONES_BEFORE__ = __HA.G.zones.length; }")
        jsclick(pg, '#m40Easy [data-m40="room"]')
        pg.wait_for_timeout(450)
        a2 = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'room' && z.x1 === 6 && z.y1 === 4);
          const beds = G.instances.filter(i => i.itemId === 'bed_001' && i.x >= 6 && i.x <= 8 && i.y >= 4 && i.y <= 6).map(i => ({ x: i.x, y: i.y, rot: i.rot, st: i.state, cost: i.paidCost }));
          return { cash: Math.round(G.cash), cashBefore: window.__M40_CASH_BEFORE__, zonesBefore: window.__M40_ZONES_BEFORE__, zones: G.zones.length,
                   zone: z ? { id: z.id, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice() } : null,
                   door77: G.tiles[7][7].door, door77pd: !!G.tiles[7][7].pd, beds, toast: document.getElementById('toast').textContent,
                   inspectorOpen: document.getElementById('inspectPanel').classList.contains('show') }; }""")
        print('[A2 addRoom]', json.dumps(a2, ensure_ascii=False))
        assert_true(a2['zone'] is not None and a2['zone']['r'] == [6, 4, 8, 6] and a2['zones'] == a2['zonesBefore'] + 1, a2)
        assert_true(a2['cash'] == a2['cashBefore'] - 237, (a2['cash'], a2['cashBefore']))
        assert_true(a2['door77'] is True and a2['door77pd'] is True, a2)
        assert_true(len(a2['beds']) == 1 and a2['beds'][0]['rot'] == 1 and a2['beds'][0]['st'] == 'pending_build' and a2['beds'][0]['cost'] == 67, a2['beds'])
        assert_true(a2['inspectorOpen'] is False, '쉬운 모드에선 점검 패널 자동으로 안 열림')
        # 시공 완료 + 첫 손님 체크인 → 1단계 목표 달성
        a2b = pg.evaluate("""() => { const G = __HA.G; let i = 0;
          for (; i < 240 && !(G.goals.completed >= 1); i++) __HA.simulateSeconds(0.25);
          const z = G.zones.find(z => z.type === 'room' && z.x1 === 6 && z.y1 === 4);
          const bed = G.instances.find(i2 => i2.itemId === 'bed_001' && i2.x >= 6 && i2.x <= 8 && i2.y >= 4 && i2.y <= 6);
          return { goals: G.goals.completed, checkins: G.stats.checkins, zoneSt: z.status, bedSt: bed.state, elapsed: Math.round(i * 0.25 * 10) / 10,
                   modal: document.getElementById('modalBg').classList.contains('show'), modalTitle: document.getElementById('modalTitle').textContent }; }""")
        print('[A2 built→goal]', json.dumps(a2b, ensure_ascii=False))
        assert_true(a2b['zoneSt'] == 'valid' and a2b['bedSt'] == 'ready' and a2b['goals'] >= 1 and a2b['checkins'] >= 1, a2b)
        assert_true(a2b['modal'] is True and '목표 달성' in a2b['modalTitle'], a2b)
        close_modal(pg)
        pg.wait_for_timeout(250)
        report['A2_addRoom'] = {'quote': q0, 'after': a2, 'built': a2b}

        # 2단계: ✨ 새 시설 · ⭐ 리뷰 등장, 🤝 FA · ✈️ 지점은 아직
        ch2 = pg.evaluate("() => ({ stage: window.__HA_M40__.stage(), chips: [...document.querySelectorAll('#m40Easy .m40-chip')].map(x => x.dataset.m40), txt: document.getElementById('m40Easy').innerText.replace(/\\n/g, ' | ') })")
        print('[A2 stage2 chips]', json.dumps(ch2, ensure_ascii=False))
        assert_true(ch2['stage'] == 2 and 'fac' in ch2['chips'] and 'rev' in ch2['chips'] and 'fa' not in ch2['chips'] and 'branch' not in ch2['chips'], ch2)

        # ---------- A3 ⬆ 객실 업그레이드 1탭 성장 ----------
        up0 = pg.evaluate("() => { const s = window.__HA_M40__.upgradeState(); return s && !s.none ? { item: s.inst.itemId, x: s.inst.x, y: s.inst.y, tier: s.curTier, next: s.info.next.id, nextTier: s.info.next.tier, diff: s.priceDiff, locked: s.locked, cash: Math.round(__HA.G.cash) } : null; }")
        print('[A3 before]', json.dumps(up0, ensure_ascii=False))
        assert_true(up0 and up0['item'] == 'bed_001' and up0['next'] == 'bed_007' and up0['nextTier'] == 2 and up0['diff'] == 79 and up0['locked'] is False, up0)
        jsclick(pg, '#m40Easy [data-m40="up"]')
        pg.wait_for_timeout(150)
        pg.evaluate("() => { const b = document.querySelector('[data-m62upconfirm]'); if (b) b.click(); }")
        pg.wait_for_timeout(450)
        up1 = pg.evaluate("""() => { const G = __HA.G; const inst = G.instances.find(i => i.x === 2 && i.y === 4 && i.itemId.indexOf('bed_') === 0);
          return { item: inst ? inst.itemId : null, cash: Math.round(G.cash), toast: document.getElementById('toast').textContent, st: window.__HA_M40__.stats() }; }""")
        print('[A3 after]', json.dumps(up1, ensure_ascii=False))
        assert_true(up1['item'] == 'bed_007' and up1['cash'] == up0['cash'] - 79 and up1['st']['upgrades'] == 1, up1)
        assert_true('2★' in up1['toast'], up1['toast'])
        # 한 번 더 → 다른 1★ 침대가 2★로 (가장 낮은 등급 순서)
        jsclick(pg, '#m40Easy [data-m40="up"]')
        pg.wait_for_timeout(150)
        pg.evaluate("() => { const b = document.querySelector('[data-m62upconfirm]'); if (b) b.click(); }")
        pg.wait_for_timeout(400)
        up2 = pg.evaluate("() => { const G = __HA.G; return { beds: G.instances.filter(i => i.itemId.indexOf('bed_') === 0).map(i => i.itemId + '@' + i.x + ',' + i.y), upgrades: window.__HA_M40__.stats().upgrades }; }")
        print('[A3 second]', json.dumps(up2, ensure_ascii=False))
        assert_true(up2['upgrades'] == 2 and sum(1 for x in up2['beds'] if x.startswith('bed_007')) == 2, up2)
        report['A3_upgrade'] = {'before': up0, 'after': up1, 'second': up2}

        # ---------- A4 ＋ 복도 확장 1탭 ----------
        cor0 = pg.evaluate("() => { const q = window.__HA_M40__.corridorQuote(); return q ? { x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, cost: q.cost, dir: q.dir, walls: q.wallCells.length } : null; }")
        print('[A4 quote]', json.dumps(cor0, ensure_ascii=False))
        assert_true(cor0 and (cor0['x1'], cor0['y1'], cor0['x2'], cor0['y2']) == (13, 8, 17, 9) and cor0['dir'] == 'right' and cor0['cost'] == 490, cor0)
        pg.evaluate("() => { window.__M40_CASH4__ = Math.round(__HA.G.cash); }")
        jsclick(pg, '#m40Easy [data-m40="cor"]')
        pg.wait_for_timeout(500)
        a4 = pg.evaluate("""() => { const G = __HA.G; const cz = G.zones.filter(z => z.type === 'corridor').map(z => ({ id: z.id, r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice(), cells: z.cells.length }));
          let carpet = 0; for (let y = 8; y <= 9; y++) for (let x = 13; x <= 17; x++) if (G.tiles[y][x].floor === 'carpet' && G.tiles[y][x].pf) carpet++;
          const q2 = window.__HA_M40__.quoteRoom();
          return { cash: Math.round(G.cash), cashBefore: window.__M40_CASH4__, corridors: cz, carpet, wall13: G.tiles[8][13].wall, wall1313: G.tiles[8][13].wall,
                   newQuote: q2 ? { x1: q2.x1, y1: q2.y1, x2: q2.x2, y2: q2.y2, cost: q2.cost, door: q2.door } : null,
                   zones: G.zones.length, toast: document.getElementById('toast').textContent, inspectorOpen: document.getElementById('inspectPanel').classList.contains('show') }; }""")
        print('[A4 expand]', json.dumps(a4, ensure_ascii=False))
        assert_true(len(a4['corridors']) == 1 and a4['corridors'][0]['r'] == [2, 8, 17, 9] and a4['corridors'][0]['st'] == 'valid', a4['corridors'])
        assert_true(a4['carpet'] == 10 and a4['wall13'] is False, (a4['carpet'], a4['wall13']))
        assert_true(a4['cash'] == a4['cashBefore'] - 490, (a4['cash'], a4['cashBefore']))
        assert_true(a4['zones'] == 5 and a4['newQuote'] is not None, a4)   # 복도 연장 = 새 자리 생김 (구역 수 그대로)
        assert_true(a4['inspectorOpen'] is False, a4)
        report['A4_corridor'] = {'quote': cor0, 'after': a4}

        # ---------- A5 👷 직원 1탭 빠른 고용 ----------
        jsclick(pg, '#m40Easy [data-m40="staff"]')
        pg.wait_for_timeout(400)
        s0 = pg.evaluate("() => ({ title: document.getElementById('modalTitle').textContent, open: document.getElementById('modalBg').classList.contains('show'), rows: [...document.querySelectorAll('#modalBody .m40-sq-row')].map(r => r.innerText.replace(/\\n/g, ' ')), extra: [...document.querySelectorAll('#modalBody .m40-sq-extra-btn')].map(x => x.dataset.m40staff), staff: __HA.G.staff.length, cash: Math.round(__HA.G.cash) })")
        print('[A5 modal]', json.dumps(s0, ensure_ascii=False))
        assert_true(s0['open'] and '직원' in s0['title'] and len(s0['rows']) == 5 and 'recruit' in s0['extra'], s0)
        jsclick(pg, '#modalBody [data-m40hire="repair"]')
        pg.wait_for_timeout(450)
        s1 = pg.evaluate("() => ({ staff: __HA.G.staff.length, repair: __HA.G.staff.filter(s => s.role === 'repair').length, cash: Math.round(__HA.G.cash), open: document.getElementById('modalBg').classList.contains('show'), title: document.getElementById('modalTitle').textContent, txt: document.getElementById('modalBody').innerText.replace(/\\n/g, ' ') })")
        print('[A5 hired]', json.dumps({k: s1[k] for k in ('staff', 'repair', 'cash', 'open', 'title')}, ensure_ascii=False))
        assert_true(s1['staff'] == s0['staff'] + 1 and s1['repair'] == 1 and s1['cash'] == s0['cash'] - 180, (s1, s0))
        assert_true(s1['open'] and '직원' in s1['title'] and '수리공 1명' in s1['txt'], s1['txt'][:200])
        close_modal(pg)
        report['A5_staff'] = {'modal': s0, 'hired': {k: s1[k] for k in ('staff', 'repair', 'cash', 'title')}}

        # ---------- A6 🛠️ 직접 꾸미기 전환 / 🪄 복귀 ----------
        jsclick(pg, '#m40Easy [data-m40="edit"]')
        pg.wait_for_timeout(450)
        e1 = pg.evaluate("""() => { const bk = document.getElementById('m40EasyBack'); return { easy: window.__HA_M40__.isEasy(), barHidden: document.getElementById('m40Easy').hidden,
          tabs: getComputedStyle(document.getElementById('modeTabs')).display, strip: getComputedStyle(document.getElementById('toolStrip')).display,
          cards: [...document.querySelectorAll('#toolStrip .tool-card')].map(c => c.dataset.tool), dockCls: document.querySelector('.dock').className,
          back: !!bk, backVisible: bk ? getComputedStyle(bk).display : 'none', toast: document.getElementById('toast').textContent }; }""")
        print('[A6 edit]', json.dumps(e1, ensure_ascii=False))
        assert_true(e1['easy'] is False and e1['barHidden'] is True and e1['tabs'] == 'flex' and e1['strip'] == 'grid', e1)
        assert_true(len(e1['cards']) >= 5 and 'm40-easy-on' not in e1['dockCls'] and e1['back'] and e1['backVisible'] != 'none', e1)
        # 5탭 동작 확인 (기존 자유 건축 모드 그대로)
        jsclick(pg, '.mode-btn[data-mode="zone"]')
        pg.wait_for_timeout(350)
        e2 = pg.evaluate("() => ({ cards: document.querySelectorAll('#toolStrip .tool-card').length, easy: window.__HA_M40__.isEasy(), hasCorridorCard: !!document.querySelector('#toolStrip .tool-card[data-tool=\"zone:corridor\"]') })")
        assert_true(e2['cards'] == 11 and e2['hasCorridorCard'] and e2['easy'] is False, e2)
        jsclick(pg, '#m40EasyBack')
        pg.wait_for_timeout(400)
        e3 = pg.evaluate("() => ({ easy: window.__HA_M40__.isEasy(), barHidden: document.getElementById('m40Easy').hidden, tabs: getComputedStyle(document.getElementById('modeTabs')).display, btn: document.querySelector('#m40Easy [data-m40=\"room\"]').innerText.replace(/\\n/g, ' | '), dockCls: document.querySelector('.dock').className })")
        print('[A6 back]', json.dumps(e3, ensure_ascii=False))
        assert_true(e3['easy'] is True and e3['barHidden'] is False and e3['tabs'] == 'none' and 'm40-easy-on' in e3['dockCls'], e3)
        report['A6_toggle'] = {'edit': e1, 'freeZoneTab': e2, 'back': e3}

        # ---------- A7 자금 부족 → 가격 표시 + 회색 처리 ----------
        pg.evaluate("() => { window.__M40_CASH_SAVE__ = __HA.G.cash; __HA.G.cash = 10; }")
        pg.wait_for_timeout(450)
        short = pg.evaluate("""() => { const rb = document.querySelector('#m40Easy [data-m40="room"]'); const ub = document.querySelector('#m40Easy [data-m40="up"]'); const cb = document.querySelector('#m40Easy [data-m40="cor"]');
          return { roomCls: rb.className, roomTxt: rb.innerText.replace(/\\n/g, ' | '), upCls: ub.className, upTxt: ub.innerText.replace(/\\n/g, ' | '), corCls: cb.className, corTxt: cb.innerText.replace(/\\n/g, ' | ') }; }""")
        print('[A7 short]', json.dumps(short, ensure_ascii=False))
        assert_true('short' in short['roomCls'] and '원' in short['roomTxt'], short)
        assert_true('short' in short['upCls'] and '차액' in short['upTxt'], short)
        z0 = pg.evaluate("() => __HA.G.zones.length")
        jsclick(pg, '#m40Easy [data-m40="room"]')
        pg.wait_for_timeout(250)
        s2 = pg.evaluate("() => ({ zones: __HA.G.zones.length, toast: document.getElementById('toast').textContent, cash: Math.round(__HA.G.cash) })")
        assert_true(s2['zones'] == z0 and '코인이 부족' in s2['toast'] and s2['cash'] == 10, s2)
        pg.evaluate("() => { __HA.G.cash = window.__M40_CASH_SAVE__; }")
        pg.wait_for_timeout(350)
        report['A7_short'] = {'short': short, 'clicked': s2}

        # ---------- A8 단계별 해금: 2단계 → 3단계 + 새 시설 모달 ----------
        pg.evaluate("() => { __HA.G.goals.completed = 2; }")
        pg.wait_for_timeout(600)
        st3 = pg.evaluate("() => ({ stage: window.__HA_M40__.stage(), chips: [...document.querySelectorAll('#m40Easy .m40-chip')].map(x => x.dataset.m40) })")
        print('[A8 stage3]', json.dumps(st3, ensure_ascii=False))
        assert_true(st3['stage'] == 3 and all(k in st3['chips'] for k in ('fac', 'rev', 'fa', 'branch', 'edit')), st3)
        jsclick(pg, '#m40Easy [data-m40="fac"]')
        pg.wait_for_timeout(400)
        fac = pg.evaluate("() => ({ title: document.getElementById('modalTitle').textContent, rows: [...document.querySelectorAll('#modalBody .m40-fac-row')].map(r => r.innerText.replace(/\\n/g, ' ')), locked: document.querySelectorAll('#modalBody .m40-fac-row.locked').length, btns: [...document.querySelectorAll('#modalBody [data-m40zone]')].map(x => x.dataset.m40zone) })")
        print('[A8 facilities]', json.dumps(fac, ensure_ascii=False))
        assert_true('새 시설' in fac['title'] and len(fac['rows']) >= 5 and fac['locked'] >= 1 and 'restaurant' in fac['btns'], fac)
        jsclick(pg, '#modalBody [data-m40zone="restaurant"]')
        pg.wait_for_timeout(450)
        a8 = pg.evaluate("() => ({ modal: document.getElementById('modalBg').classList.contains('show'), easy: window.__HA_M40__.isEasy(), mode: [...document.querySelectorAll('.mode-btn.active')].map(b => b.dataset.mode), tool: (window.__HA_M40__ && window.__HA_M39__.tool()), toast: document.getElementById('toast').textContent, cards: document.querySelectorAll('#toolStrip .tool-card').length })")
        print('[A8 startZone]', json.dumps(a8, ensure_ascii=False))
        assert_true(a8['modal'] is False and a8['easy'] is False and a8['mode'] == ['zone'] and a8['tool'] == 'zone:restaurant' and a8['cards'] == 11, a8)
        # 쉬운 모드로 복귀 + 단계 원복
        pg.evaluate("() => { __HA.G.goals.completed = 1; window.__HA_M40__.setEasy(true); }")
        pg.wait_for_timeout(350)
        report['A8_stage'] = {'stage3': st3, 'facilities': fac, 'startZone': a8}

        # ---------- A9 오프라인 방치 수익 ----------
        pg.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.saveState(true); }")
        pg.wait_for_timeout(400)
        close_modal(pg)
        off0 = pg.evaluate("() => ({ hourly: window.__HA_M40__.offlineHourly(), state: window.__HA_M40__.offlineState(), calc2h: window.__HA_M40__.offlineCalc(7200 * 1000), calc9h: window.__HA_M40__.offlineCalc(9 * 3600 * 1000) })")
        print('[A9 rates]', json.dumps(off0, ensure_ascii=False))
        assert_true(off0['hourly'] == 324 and off0['calc2h']['amt'] == 648 and off0['calc9h']['amt'] == 2592 and off0['calc9h']['cappedOut'] is True, off0)
        # 3분(임계 5분 미만) → 팝업 없음
        pg.evaluate("() => { window.__HA_M40__.simulateOffline(180); window.__HA_M40__.checkOffline(); }")
        pg.wait_for_timeout(200)
        short_off = pg.evaluate("() => ({ modal: document.getElementById('modalBg').classList.contains('show'), pending: window.__HA_M40__.offlineState().pending })")
        assert_true(short_off['modal'] is False and short_off['pending'] == 0, short_off)
        # 2시간 → 팝업
        pg.evaluate("() => { window.__HA_M40__.simulateOffline(7200); window.__HA_M40__.checkOffline(); }")
        pg.wait_for_timeout(350)
        a9 = pg.evaluate("""() => { const rec = window.__HA_M40__.offlineState(); const b = document.getElementById('modalBody');
          return { modal: document.getElementById('modalBg').classList.contains('show'), title: document.getElementById('modalTitle').textContent,
                   txt: b.innerText.replace(/\\n/g, ' | '), claimBtn: (document.getElementById('m40OffClaim') || {}).innerText || '',
                   later: !!document.getElementById('m40OffLater'), pending: rec.pending, lastSeen: rec.lastSeenAt, now: Date.now(), cash: Math.round(__HA.G.cash) }; }""")
        print('[A9 popup 2h]', json.dumps(a9, ensure_ascii=False))
        assert_true(a9['modal'] and '쉬는 동안 호텔이' in a9['txt'] and '648원' in a9['txt'] and '벌었어요' in a9['txt'], a9)
        assert_true('수익 받기' in a9['claimBtn'] and a9['later'] and a9['pending'] == 648, a9)
        assert_true(abs(a9['now'] - a9['lastSeen']) < 60000, 'lastSeenAt 즉시 갱신')
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const el = document.getElementById('toast'); if (el) el.classList.remove('show'); }")
        pg.screenshot(path=f'{SHOTS}/m40_offline_reward.png')
        # 수령 → 잔액 +648 · 중복 수령 0
        jsclick(pg, '#m40OffClaim')
        pg.wait_for_timeout(450)
        c1 = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash), pending: window.__HA_M40__.offlineState().pending, modal: document.getElementById('modalBg').classList.contains('show'), toast: document.getElementById('toast').textContent, total: __HA.G.stats.totalRevenue, off: __HA.G.stats.offlineEarned })")
        print('[A9 claimed]', json.dumps(c1, ensure_ascii=False))
        assert_true(c1['cash'] == a9['cash'] + 648 and c1['pending'] == 0 and c1['modal'] is False and c1['off'] == 648, c1)
        dup = pg.evaluate("() => { const r = window.__HA_M40__.claimOffline(); return { ret: r, cash: Math.round(__HA.G.cash), modal: document.getElementById('modalBg').classList.contains('show') }; }")
        assert_true(dup['ret'] == 0 and dup['cash'] == c1['cash'] and dup['modal'] is False, dup)
        # 9시간 방치 → 8시간 캡 2,592원 · '나중에 받기' → pending 유지 → 다시 뜸 → 수령
        pg.evaluate("() => { window.__HA_M40__.simulateOffline(9 * 3600); window.__HA_M40__.checkOffline(); }")
        pg.wait_for_timeout(350)
        cap = pg.evaluate("() => ({ pending: window.__HA_M40__.offlineState().pending, txt: document.getElementById('modalBody').innerText.replace(/\\n/g, ' | '), modal: document.getElementById('modalBg').classList.contains('show') })")
        print('[A9 cap 9h]', json.dumps(cap, ensure_ascii=False))
        assert_true(cap['modal'] and cap['pending'] == 2592 and '최대 8시간' in cap['txt'] and '2,592원' in cap['txt'], cap)
        jsclick(pg, '#m40OffLater')
        pg.wait_for_timeout(300)
        later = pg.evaluate("() => ({ modal: document.getElementById('modalBg').classList.contains('show'), pending: window.__HA_M40__.offlineState().pending, cash: Math.round(__HA.G.cash) })")
        assert_true(later['modal'] is False and later['pending'] == 2592 and later['cash'] == c1['cash'], later)
        pg.evaluate("() => window.__HA_M40__.showOffline()")
        pg.wait_for_timeout(300)
        again = pg.evaluate("() => ({ modal: document.getElementById('modalBg').classList.contains('show'), pending: window.__HA_M40__.offlineState().pending })")
        assert_true(again['modal'] is True and again['pending'] == 2592, again)
        jsclick(pg, '#m40OffClaim')
        pg.wait_for_timeout(400)
        c2 = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash), pending: window.__HA_M40__.offlineState().pending })")
        assert_true(c2['cash'] == c1['cash'] + 2592 and c2['pending'] == 0, c2)
        report['A9_offline'] = {'rates': off0, 'short3min': short_off, 'popup2h': a9, 'claimed': c1, 'dup': dup, 'cap9h': cap, 'later': later, 'again': again, 'claimedCap': c2}

        # 리로드 후 재접속 팝업: 2시간 방치 원장을 기록하고 새로고침 → 타이틀에선 안 뜸 → 이어하기 → 팝업 → 수령
        pg.evaluate("() => { const r = window.__HA_M40__.prepareOffline(7200); window.__M40_REC__ = r; window.__M40_CASH_R__ = Math.round(__HA.G.cash); }")
        pg.wait_for_timeout(200)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        intro = pg.evaluate("() => ({ intro: window.__HA_M34__.isIntroOpen(), modal: document.getElementById('modalBg').classList.contains('show'), pending: window.__HA_M40__.offlineState().pending })")
        print('[A9 reload intro]', json.dumps(intro, ensure_ascii=False))
        assert_true(intro['intro'] is True and intro['modal'] is False and intro['pending'] == 648, intro)
        jsclick(pg, '#m34StartBtn')
        pg.wait_for_timeout(1100)
        re1 = pg.evaluate("() => ({ modal: document.getElementById('modalBg').classList.contains('show'), title: document.getElementById('modalTitle').textContent, txt: document.getElementById('modalBody').innerText.replace(/\\n/g, ' | '), cash: Math.round(__HA.G.cash), pending: window.__HA_M40__.offlineState().pending })")
        print('[A9 reload enter]', json.dumps(re1, ensure_ascii=False))
        assert_true(re1['modal'] is True and '648원' in re1['txt'] and re1['pending'] == 648, re1)
        jsclick(pg, '#m40OffClaim')
        pg.wait_for_timeout(400)
        re2 = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash), pending: window.__HA_M40__.offlineState().pending, modal: document.getElementById('modalBg').classList.contains('show') })")
        print('[A9 reload claimed]', json.dumps(re2, ensure_ascii=False))
        assert_true(abs((re2['cash'] - re1['cash']) - 648) <= 5 and re2['pending'] == 0 and re2['modal'] is False, (re1, re2))
        # 소프트 리로드(대기 없음) → 팝업 없음
        pg.wait_for_timeout(300)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        jsclick(pg, '#m34StartBtn')
        pg.wait_for_timeout(900)
        re3 = pg.evaluate("() => ({ modal: document.getElementById('modalBg').classList.contains('show'), pending: window.__HA_M40__.offlineState().pending })")
        assert_true(re3['modal'] is False and re3['pending'] == 0, re3)
        report['A9_reload'] = {'intro': intro, 'enter': re1, 'claimed': re2, 'noPending': re3}

        # ---------- A10 레거시(복도 없는 호텔)에서도 원터치 동작 ----------
        leg = pg.evaluate("""() => {
          __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = 3000;
          const cz = G.zones.find(z => z.type === 'corridor'); __HA.eraseZone(cz.id); __HA.saveState(true);
          window.__HA_M40__.setEasy(true);
          const q = window.__HA_M40__.quoteRoom(); const cq = window.__HA_M40__.corridorQuote();
          return { hasCorr: G.zones.some(z => z.type === 'corridor'), q: q ? { x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, door: q.door, cost: q.cost, side: q.side } : null, cq: cq ? { cost: cq.cost, x1: cq.x1, y1: cq.y1 } : null };
        }""")
        print('[A10 legacy quote]', json.dumps(leg, ensure_ascii=False))
        assert_true(leg['hasCorr'] is False and leg['q'] is not None and leg['q']['side'] in ('left', 'right', 'up', 'down'), leg)
        leg1 = pg.evaluate("() => { window.__M40_L1__ = Math.round(__HA.G.cash); const cq = window.__HA_M40__.corridorQuote(); window.__M40_CQ__ = cq ? cq.cost : null; const r = window.__HA_M40__.expandCorridor(); const G = __HA.G; return r ? { cq: window.__M40_CQ__, corridors: G.zones.filter(z => z.type === 'corridor').map(z => ({ r: [z.x1, z.y1, z.x2, z.y2], st: z.status, rc: z.reasonCodes.slice() })), cash: Math.round(G.cash), toast: document.getElementById('toast').textContent } : { fail: document.getElementById('toast').textContent }; }")
        print('[A10 legacy corridor]', json.dumps(leg1, ensure_ascii=False))
        assert_true('corridors' in leg1 and len(leg1['corridors']) == 1 and leg1['corridors'][0]['st'] == 'valid', leg1)
        assert_true(leg1['cq'] is not None and abs((leg1['cq'] + leg1['cash'] - 3000) - 0) <= 40, leg1)   # 견적가(+문 자동 35까지 허용)와 실제 지출 일치
        leg2 = pg.evaluate("() => { const r = window.__HA_M40__.addRoom(); const G = __HA.G; return r ? { r: [r.x1, r.y1, r.x2, r.y2], cost: r.cost, zones: G.zones.length } : null; }")
        print('[A10 legacy addRoom]', json.dumps(leg2, ensure_ascii=False))
        assert_true(leg2 is not None and leg2['zones'] == 5, leg2)
        report['A10_legacy'] = {'quote': leg, 'corridor': leg1, 'addRoom': leg2}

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
        pg2.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.G.cash = 3000; __HA.saveState(true); }")
        pg2.wait_for_timeout(400)
        close_modal(pg2)

        # ---------- B1 쉬운 모드 바 레이아웃 ----------
        b1 = pg2.evaluate("""() => {
          const bar = document.getElementById('m40Easy'); const vp = document.getElementById('viewport').getBoundingClientRect();
          const dk = document.querySelector('.dock').getBoundingClientRect();
          const btns = [...bar.querySelectorAll('.m40-ebtn')].map(x => { const r = x.getBoundingClientRect(); return { k: x.dataset.m40, w: Math.round(r.width), h: Math.round(r.height), l: Math.round(r.left), r: Math.round(r.right), sw: x.scrollWidth, cw: x.clientWidth, sh: x.scrollHeight, ch: x.clientHeight }; });
          const foot = bar.querySelector('.m40-easy-foot'); const chips = [...bar.querySelectorAll('.m40-chip')].map(x => { const r = x.getBoundingClientRect(); return { k: x.dataset.m40, w: Math.round(r.width), r: Math.round(r.right) }; });
          return { vpH: Math.round(vp.height), dockTop: Math.round(dk.top), dockBottom: Math.round(dk.bottom), dockH: Math.round(dk.height),
                   docW: document.documentElement.scrollWidth, docH: document.documentElement.scrollHeight, innerW: innerWidth, innerH: innerHeight,
                   easy: window.__HA_M40__.isEasy(), barHidden: bar.hidden, btns, footSW: foot.scrollWidth, footCW: foot.clientWidth, chips,
                   tabs: getComputedStyle(document.getElementById('modeTabs')).display, strip: getComputedStyle(document.getElementById('toolStrip')).display };
        }""")
        print('[B1 384 easy mode]', json.dumps(b1, ensure_ascii=False))
        assert_true(b1['easy'] is True and b1['barHidden'] is False and b1['tabs'] == 'none' and b1['strip'] == 'none', b1)
        assert_true(b1['dockBottom'] <= 369 + 1 and b1['docW'] <= 384 and b1['docH'] <= 369 + 1 and b1['vpH'] >= 200, b1)
        assert_true(len(b1['btns']) == 4 and all(x['h'] >= 36 and x['l'] >= 0 and x['r'] <= 384 for x in b1['btns']), b1['btns'])
        assert_true(all(x['sw'] <= x['cw'] + 1 and x['sh'] <= x['ch'] + 1 for x in b1['btns']), b1['btns'])   # 글자 넘침 0
        assert_true(b1['footSW'] <= b1['footCW'] + 1 and all(c['r'] <= 384 for c in b1['chips']), b1['chips'])
        report['B1_layout384'] = b1

        # ---------- B2 실시간 12초 라벨·말풍선 겹침 0 (쉬운 모드) ----------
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
        print('[B2 384 labels easy]', json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in w1.items()}, ensure_ascii=False))
        assert_true(w1['frames'] >= 15, w1)
        assert_true(len(w1['pairOverlaps']) == 0, str(w1['pairOverlaps'][:2])[:400])
        assert_true(len(w1['outOfSafe']) == 0, str(w1['outOfSafe'][:3])[:400])
        assert_true(len(w1['obstacleHits']) == 0, str(w1['obstacleHits'][:3])[:400])
        assert_true(w1['overlapsFlag'] == 0 and w1['maxBubbles'] <= 2, w1)
        report['B2_labels384'] = {k: (len(v) if isinstance(v, list) else v) for k, v in w1.items()}

        # ---------- B3 스크린샷: 쉬운 모드 384×369 ----------
        pg2.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.G.cash = 3000; __HA.G.spawnT = 99; __HA.saveState(true); window.__HA_VIEW3D__.centerCamera(); }")
        pg2.wait_for_timeout(600)
        pg2.evaluate("() => { const el = document.getElementById('toast'); if (el) el.classList.remove('show'); const hp = document.getElementById('hireHint'); if (hp) hp.classList.remove('show'); }")
        pg2.wait_for_timeout(1200)
        pg2.evaluate("() => { const el = document.getElementById('toast'); if (el) el.classList.remove('show'); }")
        pg2.wait_for_timeout(200)
        pg2.screenshot(path=f'{SHOTS}/m40_easy_mode_384x369.png')
        shot = pg2.evaluate("() => ({ easy: window.__HA_M40__.isEasy(), bar: document.getElementById('m40Easy').innerText.replace(/\\n/g, ' | ') })")
        print('[B3 shot]', json.dumps(shot, ensure_ascii=False))
        report['B3_shot'] = shot
        report['errors384'] = errs2
        assert_true(len(errs2) == 0, errs2)
        ctx2.close()
        b.close()

    report['ok'] = True
    (PROJ / 'data' / 'm40_easy_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M4.0 EASY QA — report:', str(PROJ / 'data' / 'm40_easy_report.json'))


if __name__ == '__main__':
    main()
