#!/usr/bin/env python3
"""M3.3 QA 회귀 테스트 (WebGL 완전 차단 · 390×844 / 360×780 · Chromium).

M3.3 — Android 피클 미니앱 제스처 충돌 원천 차단 & 슬라이드 없는 컴팩트 툴바:
  A. 부트: `M3.3 · 3D ISO` 배지 · BUILD=M3.3 · MODE=iso-baked · 고시원 튜토리얼 1/5 유지
  B. 390×844 · 360×780 두 폭에서:
     - 건설(10) / 구역(8) / 가구(6) / 직원(5) / 운영(8) 탭 툴스트립 전부 가로 스크롤 0
       (scrollWidth <= clientWidth) · 모든 카드가 화면 안(좌우 여백 >= 12px)에 한눈에
     - 건설·구역 핵심 버튼을 실제로 클릭해 도구 전환 확인
     - 가구: 인기 바로가기 5 + '전체 가구' → 세로 스크롤 시트(가로 스크롤 0) · 카테고리 칩 줄바꿈
       · 칩 탭 → 목록 갱신 · 아이템 탭 → 도구 선택 + 시트 닫힘
     - touch-action · overscroll-behavior 적용 (html/body/viewport/canvas/sheet-grid/modal-body)
     - 하단 독 좌우 여백 >= 12px · 우측 버튼(side-tools) 우측 여백 >= 12px · 문서 가로 스크롤 0
  C. 터치 탭(has_touch)으로 탭 전환·도구 선택·전체 가구·시트 아이템·가이드 버튼 동작 확인
     + 합성 touch 이벤트로 호스트 전파 차단/가로 스와이프 차단/세로 스크롤 허용 확인
  D. 콘솔/페이지 에러 0
스크린샷: screenshots/m33_build_tab.png · screenshots/m33_zone_tab.png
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


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


BASE_JS = r"""() => {
  const cs = el => getComputedStyle(el);
  const html = document.documentElement, body = document.body;
  const vp = document.getElementById('viewport');
  const canvas = document.getElementById('m3Canvas') || document.getElementById('mapCanvas');
  const insp = document.getElementById('inspectPanel');
  return {
    htmlTA: cs(html).touchAction, bodyTA: cs(body).touchAction,
    htmlOSX: cs(html).overscrollBehaviorX, htmlOSY: cs(html).overscrollBehaviorY,
    bodyOSX: cs(body).overscrollBehaviorX, bodyOSY: cs(body).overscrollBehaviorY,
    vpTA: cs(vp).touchAction, vpOSX: cs(vp).overscrollBehaviorX, vpOSY: cs(vp).overscrollBehaviorY,
    cvTA: cs(canvas).touchAction, cvOSX: cs(canvas).overscrollBehaviorX,
    inspTA: cs(insp).touchAction, inspOSY: cs(insp).overscrollBehaviorY
  };
}"""

MEASURE_JS = r"""() => {
  const q = s => document.querySelector(s);
  const R = el => { const b = el.getBoundingClientRect(); return { x: Math.round(b.x * 10) / 10, y: Math.round(b.y * 10) / 10, w: Math.round(b.width * 10) / 10, h: Math.round(b.height * 10) / 10, right: Math.round(b.right * 10) / 10, bottom: Math.round(b.bottom * 10) / 10 }; };
  const strip = q('#toolStrip');
  const dock = q('.dock');
  const side = q('.side-tools');
  const stats = q('.toprow .stats');
  const alertS = q('#alertStrip');
  const sr = strip.getBoundingClientRect();
  return {
    vw: window.innerWidth, vh: window.innerHeight,
    mode: (q('.mode-btn.active') || { dataset: {} }).dataset.mode,
    stripSW: strip.scrollWidth, stripCW: strip.clientWidth,
    stripSH: strip.scrollHeight, stripCH: strip.clientHeight,
    stripBox: R(strip), cols: strip.dataset.cols,
    cards: [...strip.querySelectorAll('.tool-card')].map(c => Object.assign({ tool: c.dataset.tool, cls: c.className, clipped: (c.scrollWidth > c.clientWidth + 1) }, R(c))),
    dockBox: R(dock), dockSW: dock.scrollWidth, dockCW: dock.clientWidth,
    dockPadL: parseFloat(getComputedStyle(dock).paddingLeft), dockPadR: parseFloat(getComputedStyle(dock).paddingRight),
    tabs: [...document.querySelectorAll('.mode-btn')].map(b => R(b)),
    sideRight: side.getBoundingClientRect().right,
    statsSW: stats.scrollWidth, statsCW: stats.clientWidth,
    alertSW: alertS.scrollWidth, alertCW: alertS.clientWidth, alertOvX: getComputedStyle(alertS).overflowX,
    docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth,
    bodySW: document.body.scrollWidth,
    stripRightWithin: [...strip.querySelectorAll('.tool-card')].every(c => { const b = c.getBoundingClientRect(); return b.left >= sr.left - 0.6 && b.right <= sr.right + 0.6; })
  };
}"""


def check_layout(m, W, Hh, mode, expected_tools, tag):
    assert_true(m['vw'] == W and m['vh'] == Hh, (m['vw'], m['vh']))
    assert_true(m['mode'] == mode, m)
    assert_true(m['stripSW'] <= m['stripCW'], f"{tag}/{mode}: strip 가로 스크롤 {m['stripSW']} > {m['stripCW']}")
    assert_true(m['dockSW'] <= m['dockCW'], f"{tag}/{mode}: dock 가로 스크롤 {m['dockSW']} > {m['dockCW']}")
    assert_true(m['docSW'] <= m['docCW'] and m['bodySW'] <= m['docCW'], f"{tag}/{mode}: 문서 가로 스크롤 {m['docSW']}/{m['bodySW']} > {m['docCW']}")
    got = [c['tool'] for c in m['cards']]
    assert_true(got == expected_tools, f"{tag}/{mode}: tools {got} != {expected_tools}")
    assert_true(len(m['cards']) <= 12, f"{tag}/{mode}: cards too many {len(m['cards'])}")
    for c in m['cards']:
        assert_true(c['w'] >= 44 and c['h'] >= 40, f"{tag}/{mode}: card too small {c}")
        assert_true(c['x'] >= 12 - 0.6, f"{tag}/{mode}: card left margin < 12 {c}")
        assert_true(c['right'] <= W - 12 + 0.6, f"{tag}/{mode}: card right margin < 12 {c}")
        assert_true(c['y'] >= 0 and c['bottom'] <= Hh + 0.6, f"{tag}/{mode}: card off-screen {c}")
        assert_true(not c['clipped'], f"{tag}/{mode}: card text clipped {c}")
    assert_true(m['stripRightWithin'], f"{tag}/{mode}: card outside strip")
    assert_true(m['dockPadL'] >= 12 and m['dockPadR'] >= 12, f"{tag}/{mode}: dock padding {m['dockPadL']}/{m['dockPadR']}")
    assert_true(min(t['x'] for t in m['tabs']) >= 12 - 0.6, f"{tag}/{mode}: tab left < 12 {m['tabs'][0]}")
    assert_true(max(t['right'] for t in m['tabs']) <= W - 12 + 0.6, f"{tag}/{mode}: tab right margin {m['tabs'][-1]}")
    assert_true(m['sideRight'] <= W - 12 + 0.6, f"{tag}/{mode}: side-tools right margin {m['sideRight']}")
    assert_true(m['statsSW'] <= m['statsCW'], f"{tag}/{mode}: top stats overflow {m['statsSW']} > {m['statsCW']}")
    assert_true(m['alertSW'] <= m['alertCW'] and m['alertOvX'] != 'auto', f"{tag}/{mode}: alert strip horizontal scroll {m['alertSW']}/{m['alertCW']} {m['alertOvX']}")
    assert_true(m['stripSH'] <= 140, f"{tag}/{mode}: strip too tall (rows>2?) {m['stripSH']}")


def active_tool(pg):
    return pg.evaluate("() => { const a = document.querySelector('#toolStrip .tool-card.active'); return a ? a.dataset.tool : null; }")


def sheet_state(pg):
    return pg.evaluate(r"""() => {
      const g = document.getElementById('itemSheetGrid'), c = document.getElementById('itemSheetChips'), bg = document.getElementById('itemSheetBg');
      const gcs = getComputedStyle(g), ccs = getComputedStyle(c);
      const chipRects = [...c.children].map(x => x.getBoundingClientRect());
      return {
        hidden: bg.hidden, open: !bg.hidden,
        n: g.children.length, first: g.children[0] ? g.children[0].dataset.tool : null,
        sw: g.scrollWidth, cw: g.clientWidth, sh: g.scrollHeight, ch: g.clientHeight,
        ta: gcs.touchAction, osy: gcs.overscrollBehaviorY,
        chips: c.children.length, chipSW: c.scrollWidth, chipCW: c.clientWidth, chipOv: ccs.overflowX,
        chipRows: new Set(chipRects.map(r => Math.round(r.top))).size,
        activeChip: (c.querySelector('.chip.active') || { dataset: {} }).dataset.filter,
        title: document.getElementById('itemSheetTitle').textContent
      };
    }""")


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {'viewports': {}}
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
        # A. 부트 · 배지 · 진단 · 튜토리얼 유지
        # =====================================================================
        d0 = pg.evaluate("() => window.__HA_DEBUG__()")
        badge = pg.evaluate("() => document.getElementById('haDiagBadge').innerText.trim()")
        guide0 = pg.evaluate("() => ({txt: document.getElementById('guideText').textContent, show: document.getElementById('guidePill').classList.contains('show')})")
        print('[boot]', json.dumps({'mode': d0['mode'], 'build': d0['build'], 'imgLoaded': d0['imgLoaded'], 'fps': d0['fps'], 'badge': badge}, ensure_ascii=False))
        assert_true(d0['mode'] == '3d-iso' and bool(re.match(r'M3\.\d+$', str(d0['build']))), d0)
        assert_true(d0['imgLoaded'] == 5 and d0['imgFailed'] == 0, d0)
        assert_true(bool(re.match(r'M3\.\d+ · 3D ISO', badge)), badge)
        pg.click('#haDiagBadge')
        pg.wait_for_timeout(200)
        diag_txt = pg.evaluate("() => document.getElementById('haDiagText').textContent")
        pg.click('#haDiagClose')
        pg.wait_for_timeout(120)
        assert_true(re.search(r'BUILD=M3\.\d+', diag_txt) and 'MODE=iso-baked' in diag_txt, diag_txt[:240])
        print('[diag line]', diag_txt.splitlines()[0])
        assert_true(guide0['show'] and guide0['txt'].startswith('1/5'), guide0)
        be = pg.evaluate("() => document.getElementById('haBuildEnd').getAttribute('data-build-end')")
        assert_true(bool(re.match(r'M3\.\d+$', str(be))), be)
        report['boot'] = {'build': d0['build'], 'badge': badge, 'fps': d0['fps'], 'guide': guide0['txt']}

        # =====================================================================
        # B. 두 폭(390×844 · 360×780) 레이아웃 · 제스처 설정 · 상호작용
        # =====================================================================
        for (W, Hh, tag) in [(390, 844, '390'), (360, 780, '360')]:
            pg.set_viewport_size({"width": W, "height": Hh})
            pg.wait_for_timeout(600)
            base = pg.evaluate(BASE_JS)
            print(f'[{tag} base]', json.dumps(base, ensure_ascii=False))
            assert_true(base['htmlTA'] == 'manipulation' and base['bodyTA'] == 'manipulation', base)
            assert_true(base['htmlOSX'] == 'none' and base['htmlOSY'] == 'none', base)
            assert_true(base['bodyOSX'] == 'none' and base['bodyOSY'] == 'none', base)
            assert_true(base['vpTA'] == 'none' and base['vpOSX'] == 'none' and base['vpOSY'] == 'none', base)
            assert_true(base['cvTA'] == 'none' and base['cvOSX'] == 'none', base)
            assert_true(base['inspTA'] == 'pan-y' and base['inspOSY'] == 'contain', base)

            vp_rep = {'base': base}

            # --- 건설 탭 ---
            pg.click('.mode-btn[data-mode="build"]')
            pg.wait_for_timeout(200)
            m_build = pg.evaluate(MEASURE_JS)
            check_layout(m_build, W, Hh, 'build',
                         ['pan', 'wall', 'door', 'floor:wood', 'floor:carpet', 'floor:marble', 'floor:spa', 'floor:grass', 'demolish', 'autowall'], tag)
            print(f'[{tag} build] cols', m_build['cols'], 'strip', m_build['stripSW'], '/', m_build['stripCW'], 'h', m_build['stripSH'], 'dockPad', m_build['dockPadL'], m_build['dockPadR'], 'sideR', m_build['sideRight'], 'cards', [(c['tool'], c['x'], c['w'], c['h']) for c in m_build['cards']])
            # 실제 클릭으로 도구 전환 (한눈에 보이는 카드가 진짜 눌리는지)
            for tid in ['wall', 'door', 'floor:wood', 'demolish', 'pan']:
                pg.click(f'#toolStrip [data-tool="{tid}"]')
                pg.wait_for_timeout(90)
                assert_true(active_tool(pg) == tid, (tid, active_tool(pg)))
            aw0 = pg.evaluate("() => !!__HA.G.autoWall")
            pg.click('#toolStrip [data-tool="autowall"]')
            pg.wait_for_timeout(100)
            aw1 = pg.evaluate("() => ({aw: !!__HA.G.autoWall, cost: document.querySelector('#toolStrip [data-tool=\\\"autowall\\\"]').innerText})")
            assert_true(aw1['aw'] != aw0 and ('ON' in aw1['cost'] or 'OFF' in aw1['cost']), aw1)
            pg.click('#toolStrip [data-tool="autowall"]')
            pg.wait_for_timeout(100)
            assert_true(pg.evaluate("() => !!__HA.G.autoWall") == aw0, 'autowall not restored')
            vp_rep['build'] = {'stripSW': m_build['stripSW'], 'stripCW': m_build['stripCW'], 'cols': m_build['cols'],
                               'cards': [[c['tool'], c['x'], c['w'], c['h']] for c in m_build['cards']], 'dockPad': [m_build['dockPadL'], m_build['dockPadR']]}

            # --- 구역 탭 ---
            pg.click('.mode-btn[data-mode="zone"]')
            pg.wait_for_timeout(200)
            m_zone = pg.evaluate(MEASURE_JS)
            check_layout(m_zone, W, Hh, 'zone',
                         ['zone:room', 'zone:lobby', 'zone:restaurant', 'zone:bar', 'zone:spa', 'zone:gym', 'zone:backoffice', 'zoneerase'], tag)
            print(f'[{tag} zone] cols', m_zone['cols'], 'strip', m_zone['stripSW'], '/', m_zone['stripCW'], 'h', m_zone['stripSH'], 'cards', [(c['tool'], c['x'], c['w'], c['h']) for c in m_zone['cards']])
            for tid in ['zone:lobby', 'zone:room', 'zoneerase']:
                pg.click(f'#toolStrip [data-tool="{tid}"]')
                pg.wait_for_timeout(90)
                assert_true(active_tool(pg) == tid, (tid, active_tool(pg)))
            locked = [c['tool'] for c in m_zone['cards'] if 'locked' in c['cls']]
            assert_true('zone:restaurant' in locked and 'zone:bar' in locked, locked)
            vp_rep['zone'] = {'stripSW': m_zone['stripSW'], 'stripCW': m_zone['stripCW'], 'cols': m_zone['cols'], 'locked': locked,
                              'cards': [[c['tool'], c['x'], c['w'], c['h']] for c in m_zone['cards']]}

            # --- 가구 탭 + 전체 가구 세로 시트 ---
            pg.click('.mode-btn[data-mode="item"]')
            pg.wait_for_timeout(200)
            m_item = pg.evaluate(MEASURE_JS)
            check_layout(m_item, W, Hh, 'item',
                         ['item:bed_001', 'item:bed_007', 'item:LOB01', 'item:LOB06', 'item:room_009', 'itemsheet'], tag)
            print(f'[{tag} item] cols', m_item['cols'], 'strip', m_item['stripSW'], '/', m_item['stripCW'], 'cards', [(c['tool'], c['x'], c['w'], c['h']) for c in m_item['cards']])
            pg.click('#toolStrip [data-tool="itemsheet"]')
            pg.wait_for_timeout(300)
            sh = sheet_state(pg)
            print(f'[{tag} sheet]', json.dumps(sh, ensure_ascii=False))
            assert_true(sh['open'] and sh['n'] == 108 and sh['first'] == 'item:bed_001', sh)
            assert_true(sh['sw'] <= sh['cw'], f'{tag}: sheet 가로 스크롤 {sh["sw"]}/{sh["cw"]}')
            assert_true(sh['sh'] > sh['ch'] + 50, f'{tag}: sheet 세로 스크롤 없음 {sh["sh"]}/{sh["ch"]}')
            assert_true(sh['ta'] == 'pan-y' and sh['osy'] == 'contain', sh)
            assert_true(sh['chips'] == 9 and sh['chipSW'] <= sh['chipCW'] and sh['chipOv'] != 'auto' and sh['chipRows'] >= 2, sh)
            assert_true('108종' in sh['title'], sh['title'])
            # 카테고리 칩(침대) → 30종 · 여전히 가로 스크롤 0
            pg.click('#itemSheetChips [data-filter="bed"]')
            pg.wait_for_timeout(250)
            sh_bed = sheet_state(pg)
            print(f'[{tag} sheet bed]', json.dumps(sh_bed, ensure_ascii=False))
            assert_true(sh_bed['n'] == 30 and sh_bed['activeChip'] == 'bed' and sh_bed['sw'] <= sh_bed['cw'] and sh_bed['sh'] > sh_bed['ch'] + 30, sh_bed)
            assert_true('30종' in sh_bed['title'], sh_bed['title'])
            # 세로 스크롤 실제 동작
            pg.evaluate("() => { document.getElementById('itemSheetGrid').scrollTop = 320; }")
            pg.wait_for_timeout(120)
            st_top = pg.evaluate("() => document.getElementById('itemSheetGrid').scrollTop")
            assert_true(st_top >= 250, st_top)
            pg.evaluate("() => { document.getElementById('itemSheetGrid').scrollTop = 0; }")
            # 아이템 선택 → 시트 닫힘 + 도구 선택 + 인기 자리에 현재 선택 표시
            pg.click('#itemSheetGrid [data-tool="item:bed_013"]')
            pg.wait_for_timeout(300)
            sh_after = sheet_state(pg)
            assert_true(sh_after['hidden'] is True, sh_after)
            assert_true(active_tool(pg) == 'item:bed_013', active_tool(pg))
            m_item2 = pg.evaluate(MEASURE_JS)
            check_layout(m_item2, W, Hh, 'item',
                         ['item:bed_001', 'item:bed_007', 'item:LOB01', 'item:LOB06', 'item:bed_013', 'itemsheet'], tag)
            # 다시 열어 칩 '전체' · 닫기 버튼 · 바깥 탭 닫기
            pg.click('#toolStrip [data-tool="itemsheet"]')
            pg.wait_for_timeout(250)
            assert_true(sheet_state(pg)['n'] == 30 and sheet_state(pg)['activeChip'] == 'bed', 'sheet keeps bed filter')
            pg.click('#itemSheetChips [data-filter="all"]')
            pg.wait_for_timeout(250)
            assert_true(sheet_state(pg)['n'] == 108, sheet_state(pg))
            pg.click('#itemSheetClose')
            pg.wait_for_timeout(200)
            assert_true(sheet_state(pg)['hidden'] is True, 'close btn')
            pg.click('#toolStrip [data-tool="itemsheet"]')
            pg.wait_for_timeout(250)
            pg.mouse.click(W / 2, 60)   # 시트 바깥(어두운 배경) 탭 → 닫힘
            pg.wait_for_timeout(200)
            assert_true(sheet_state(pg)['hidden'] is True, 'backdrop closes')
            vp_rep['item'] = {'stripSW': m_item['stripSW'], 'stripCW': m_item['stripCW'],
                              'cards': [[c['tool'], c['x'], c['w'], c['h']] for c in m_item['cards']],
                              'sheet': {k: sh[k] for k in ('n', 'sw', 'cw', 'sh', 'ch', 'ta', 'osy', 'chips', 'chipRows')},
                              'sheet_bed_n': sh_bed['n']}

            # --- 직원 탭 ---
            pg.click('.mode-btn[data-mode="staff"]')
            pg.wait_for_timeout(200)
            m_staff = pg.evaluate(MEASURE_JS)
            check_layout(m_staff, W, Hh, 'staff', ['hire:reception', 'hire:cleaner', 'hire:builder', 'hire:repair', 'hire:server'], tag)
            print(f'[{tag} staff] cols', m_staff['cols'], 'strip', m_staff['stripSW'], '/', m_staff['stripCW'], 'h', m_staff['stripSH'])
            vp_rep['staff'] = {'stripSW': m_staff['stripSW'], 'stripCW': m_staff['stripCW'], 'cards': [[c['tool'], c['x'], c['w'], c['h']] for c in m_staff['cards']]}

            # --- 운영 탭 + 모달(세로 스크롤 패널) ---
            pg.click('.mode-btn[data-mode="ops"]')
            pg.wait_for_timeout(200)
            m_ops = pg.evaluate(MEASURE_JS)
            check_layout(m_ops, W, Hh, 'ops',
                         ['ops:daily', 'ops:reviews', 'ops:goals', 'ops:rep', 'ops:stafflist', 'ops:save', 'ops:reset', 'ops:empty'], tag)
            print(f'[{tag} ops] cols', m_ops['cols'], 'strip', m_ops['stripSW'], '/', m_ops['stripCW'], 'h', m_ops['stripSH'])
            ops_txt = pg.evaluate("""() => ({reset: document.querySelector('[data-tool=\\"ops:reset\\"]').innerText.replace(/\\n/g, ' | '), empty: document.querySelector('[data-tool=\\"ops:empty\\"]').innerText.replace(/\\n/g, ' | ')})""")
            assert_true('작은 고시원' in ops_txt['reset'] and '추천' in ops_txt['reset'], ops_txt)
            assert_true('빈 부지' in ops_txt['empty'], ops_txt)
            pg.click('#toolStrip [data-tool="ops:goals"]')
            pg.wait_for_timeout(300)
            modal = pg.evaluate("""() => { const b = document.querySelector('#modalBg .modal-body'); const cs = getComputedStyle(b); return {shown: document.getElementById('modalBg').classList.contains('show'), title: document.getElementById('modalTitle').textContent, ta: cs.touchAction, osy: cs.overscrollBehaviorY, sw: b.scrollWidth, cw: b.clientWidth}; }""")
            print(f'[{tag} modal]', json.dumps(modal, ensure_ascii=False))
            assert_true(modal['shown'] and modal['ta'] == 'pan-y' and modal['osy'] == 'contain' and modal['sw'] <= modal['cw'], modal)
            pg.click('#modalClose')
            pg.wait_for_timeout(200)
            assert_true(pg.evaluate("() => !document.getElementById('modalBg').classList.contains('show')"), 'modal closes')
            vp_rep['ops'] = {'stripSW': m_ops['stripSW'], 'stripCW': m_ops['stripCW'], 'modal': modal,
                             'cards': [[c['tool'], c['x'], c['w'], c['h']] for c in m_ops['cards']]}

            report['viewports'][tag] = vp_rep
            if tag == '360':
                pg.click('.mode-btn[data-mode="build"]'); pg.wait_for_timeout(200)
                pg.screenshot(path=TMP + '/m33_360_build.png')
                pg.click('.mode-btn[data-mode="zone"]'); pg.wait_for_timeout(200)
                pg.screenshot(path=TMP + '/m33_360_zone.png')

        # =====================================================================
        # C1. 합성 touch 이벤트: 호스트 전파 차단 · 가로 스와이프 차단 · 세로 스크롤 허용
        # =====================================================================
        pg.set_viewport_size({"width": 390, "height": 844})
        pg.wait_for_timeout(500)
        pg.click('.mode-btn[data-mode="item"]')
        pg.wait_for_timeout(200)
        pg.click('#toolStrip [data-tool="itemsheet"]')
        pg.wait_for_timeout(300)
        guard = pg.evaluate(r"""() => {
          const mk = (el, type, x, y, id) => {
            const t = new Touch({ identifier: id, target: el, clientX: x, clientY: y, pageX: x, pageY: y });
            const ended = (type === 'touchend' || type === 'touchcancel');
            return new TouchEvent(type, { bubbles: true, cancelable: true, composed: true, touches: ended ? [] : [t], targetTouches: ended ? [] : [t], changedTouches: [t] });
          };
          let bubbled = 0, reachedCard = 0;
          const onDocBubble = () => { bubbled++; };
          document.addEventListener('touchmove', onDocBubble, false);
          const card = document.querySelector('#toolStrip .tool-card');
          const onCard = () => { reachedCard++; };
          card.addEventListener('touchmove', onCard, false);
          card.dispatchEvent(mk(card, 'touchstart', 60, 800, 61));
          const hMove = mk(card, 'touchmove', 120, 801, 61);
          const hNotCanceled = card.dispatchEvent(hMove);
          const hPrevented = hMove.defaultPrevented;
          const vMove = mk(card, 'touchmove', 61, 804, 61);
          card.dispatchEvent(vMove);
          const vPrevented = vMove.defaultPrevented;
          card.dispatchEvent(mk(card, 'touchend', 61, 804, 61));

          // 세로 스크롤 패널(전체 가구 시트): 세로 이동은 허용, 가로 이동은 차단
          const sc = document.querySelector('#itemSheetGrid .sheet-card');
          sc.dispatchEvent(mk(sc, 'touchstart', 100, 500, 62));
          const sV = mk(sc, 'touchmove', 101, 560, 62);
          sc.dispatchEvent(sV);
          const sVPrevented = sV.defaultPrevented;
          const sH = mk(sc, 'touchmove', 160, 502, 62);
          sc.dispatchEvent(sH);
          const sHPrevented = sH.defaultPrevented;
          sc.dispatchEvent(mk(sc, 'touchend', 160, 502, 62));

          document.removeEventListener('touchmove', onDocBubble, false);
          return { bubbled, reachedCard, hPrevented, hCancel: hNotCanceled, vPrevented, sVPrevented, sHPrevented };
        }""")
        print('[touch guard]', json.dumps(guard, ensure_ascii=False))
        assert_true(guard['bubbled'] == 0 and guard['reachedCard'] == 0, f"host 전파 차단 실패 {guard}")
        assert_true(guard['hPrevented'] is True and guard['vPrevented'] is True, f"도크 가로/세로 기본동작 차단 실패 {guard}")
        assert_true(guard['sVPrevented'] is False and guard['sHPrevented'] is True, f"시트 세로 허용/가로 차단 실패 {guard}")
        report['touch_guard'] = guard
        pg.click('#itemSheetClose')
        pg.wait_for_timeout(200)

        # =====================================================================
        # D. 에러 0 · 성능 (첫 컨텍스트 마지막 상태)
        # =====================================================================
        d_end = pg.evaluate("() => window.__HA_DEBUG__()")
        print('[fps]', d_end['fps'], 'frameCount', d_end['frameCount'], 'errs', len(errs), errs[:3])
        assert_true(d_end['mode'] == '3d-iso' and bool(re.match(r'M3\.\d+$', str(d_end['build']))), d_end)
        assert_true(len(errs) == 0, errs[:3])
        report['perf'] = {'fps': d_end['fps'], 'frameCount': d_end['frameCount'], 'console_errors': len(errs)}
        # 다른 페이지가 함께 열려 있으면 Chromium 이 백그라운드 페이지의 rAF 를 멈춰 Playwright tap 이 대기하므로,
        # 터치 탭 전용 컨텍스트를 열기 전에 첫 컨텍스트를 닫는다.
        ctx.close()

        # =====================================================================
        # C2. 터치 탭(has_touch)으로 실제 탭 조작 확인
        # =====================================================================
        ctx2 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR", has_touch=True)
        pg2 = ctx2.new_page()
        pg2.bring_to_front()
        errs2 = []
        pg2.on('console', lambda m: (errs2.append(m.text), print('[console2]', m.type, m.text[:300])) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: (errs2.append(str(e)), print('[pageerror2]', str(e)[:500])))
        pg2.goto(URL, wait_until='load')
        pg2.wait_for_timeout(1500)
        tap_log = []
        pg2.tap('.mode-btn[data-mode="zone"]')
        pg2.wait_for_timeout(250)
        assert_true(pg2.evaluate("() => document.querySelector('.mode-btn.active').dataset.mode") == 'zone', 'tap mode zone')
        pg2.tap('#toolStrip [data-tool="zone:lobby"]')
        pg2.wait_for_timeout(200)
        assert_true(active_tool(pg2) == 'zone:lobby', 'tap zone:lobby -> ' + str(active_tool(pg2)))
        pg2.tap('.mode-btn[data-mode="build"]')
        pg2.wait_for_timeout(250)
        pg2.tap('#toolStrip [data-tool="wall"]')
        pg2.wait_for_timeout(200)
        assert_true(active_tool(pg2) == 'wall', 'tap wall -> ' + str(active_tool(pg2)))
        pg2.tap('.mode-btn[data-mode="item"]')
        pg2.wait_for_timeout(250)
        pg2.tap('#toolStrip [data-tool="itemsheet"]')
        pg2.wait_for_timeout(300)
        assert_true(sheet_state(pg2)['open'] is True, 'tap itemsheet')
        pg2.tap('#itemSheetChips [data-filter="bed"]')
        pg2.wait_for_timeout(250)
        assert_true(sheet_state(pg2)['n'] == 30, 'tap chip bed')
        pg2.tap('#itemSheetGrid [data-tool="item:bed_007"]')
        pg2.wait_for_timeout(300)
        assert_true(sheet_state(pg2)['hidden'] is True, 'tap sheet item closes')
        assert_true(active_tool(pg2) == 'item:bed_007', 'tap item select -> ' + str(active_tool(pg2)))
        # 가이드 버튼(입구 보기) 탭도 그대로 동작
        pg2.tap('.mode-btn[data-mode="build"]')
        pg2.wait_for_timeout(200)
        pg2.tap('#guideGo')
        pg2.wait_for_timeout(300)
        toast = pg2.evaluate("() => document.getElementById('toast').textContent")
        tap_log.append({'toast_after_guide': toast})
        assert_true(('입구' in toast) or ('빛나는 자리' in toast) or ('벽' in toast) or ('문' in toast), toast)
        # 캔버스 탭(팬 도구)으로 선택/이동이 여전히 동작 — 탭 후 에러 없음, 포인터 이벤트 정상
        pg2.tap('#viewport', position={"x": 195, "y": 300})
        pg2.wait_for_timeout(300)
        assert_true(len(errs2) == 0, errs2[:3])
        print('[touch taps]', json.dumps(tap_log, ensure_ascii=False))
        report['touch_taps'] = {'ok': True, 'toast': toast, 'errors': len(errs2)}
        ctx2.close()

        # =====================================================================
        # 스크린샷 (새 상태 · 390×844 DPR2)
        # =====================================================================
        ctx3 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg3 = ctx3.new_page()
        pg3.bring_to_front()
        pg3.goto(URL, wait_until='load')
        pg3.wait_for_timeout(1300)
        pg3.click('.mode-btn[data-mode="build"]')
        pg3.wait_for_timeout(250)
        pg3.screenshot(path=SHOTS + '/m33_build_tab.png')
        print('[shot] m33_build_tab.png')
        pg3.click('.mode-btn[data-mode="zone"]')
        pg3.wait_for_timeout(250)
        pg3.screenshot(path=SHOTS + '/m33_zone_tab.png')
        print('[shot] m33_zone_tab.png')
        pg3.click('.mode-btn[data-mode="item"]')
        pg3.wait_for_timeout(200)
        pg3.click('#toolStrip [data-tool="itemsheet"]')
        pg3.wait_for_timeout(350)
        pg3.screenshot(path=TMP + '/m33_item_sheet.png')
        pg3.click('#itemSheetClose')
        pg3.wait_for_timeout(150)
        ctx3.close()

        ctx3.close()
        b.close()
    srv.shutdown()
    with open(os.path.join(DATA, 'm33_qa_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print('[m33_qa] ALL PASS')


if __name__ == '__main__':
    main()
